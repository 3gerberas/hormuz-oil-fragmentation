"""Tests for the pre-war VECM (src.cointegration.prewar), THS-38 / REP-05.

No test here reads `data/processed/`, which is gitignored: the
panels are synthetic, run past the pre-war cutoff, and written to a temporary
directory. The method is proved in `test_cointegration.py` and the model is
`vecm.estimates`; these pin what the stage adds: that the window ends at
`config.PREWAR_END` and not before or after it, that it reads the thesis's own
panels and needs nothing else, that the two calendars differ by exactly the
negative day, that a logarithm is taken only where every price is positive, that
the Schwarz and Akaike picks and the corrected trace ranks sit beside the
estimates, and that each number the thesis quotes means what its key says.
"""

from __future__ import annotations

import datetime as dt

import polars as pl
import pytest

import config
from src.cointegration import johansen, prewar, reconcile, vecm
from tests import simulated
from tests.simulated import NEGATIVE_DAY as DAY
from tests.simulated import planted_panels

END = dt.date.fromisoformat(config.PREWAR_END)
FFR_END = dt.date.fromisoformat(config.FFR_END)
DAILY, WEEKLY = reconcile.DAILY, reconcile.WEEKLY
PRESERVED, TRIMMED = reconcile.PRESERVED, reconcile.TRIMMED
SC = prewar.SC


def build_from(panels: dict[str, pl.DataFrame], folder) -> pl.DataFrame:
    return simulated.build_from(prewar.build, panels, folder)


def keyed(panels: dict[str, pl.DataFrame]) -> dict:
    return simulated.keyed(panels, reconcile.PANELS)


@pytest.fixture(scope="module")
def panels() -> dict[str, pl.DataFrame]:
    return planted_panels(end=config.CUTOFF)


@pytest.fixture(scope="module")
def table(panels, tmp_path_factory) -> pl.DataFrame:
    return build_from(panels, tmp_path_factory.mktemp("processed"))


def cell_array(panels, frequency: str, calendar: str):
    frame = prewar.window_rows(keyed(panels), frequency, calendar)
    return frame.select(johansen.SERIES).to_numpy()


def test_the_window_runs_to_the_last_complete_row_on_or_before_the_cutoff(panels):
    got = prewar.window_rows(keyed(panels), DAILY, PRESERVED)
    ours = panels["panel_daily.parquet"]
    want = ours.filter(pl.col("complete") & (pl.col("date") <= END))
    assert got["date"].to_list() == want["date"].to_list()
    assert got["date"].max() <= END
    assert got["date"].max() > END - dt.timedelta(days=5)


def test_a_row_after_the_cutoff_changes_no_estimate(panels, table, tmp_path):
    """The post-break rows are planted with a huge shift: if the window leaked past
    the cutoff, every coefficient would move."""
    shifted = {
        name: frame.with_columns(
            pl.when(pl.col("date") > END)
            .then(pl.col("brent") * 50)
            .otherwise(pl.col("brent"))
            .alias("brent")
        )
        for name, frame in panels.items()
    }
    other = build_from(shifted, tmp_path)
    assert other["alpha"].to_list() == table["alpha"].to_list()
    assert other["nobs"].to_list() == table["nobs"].to_list()


def test_every_cell_reads_past_the_end_of_the_replication_pair(table):
    """The planted replication panels end in June 2023, as the real ones do, so a
    cell that read them would stop there: every cell must reach past it."""
    assert table["last_date"].min() > FFR_END
    assert set(table["frequency"]) == {DAILY, WEEKLY}
    assert set(table["calendar"]) == {PRESERVED, TRIMMED}


def test_the_stage_needs_only_the_thesis_panels(panels, table, tmp_path):
    """The replication pair is not read: with its files absent the stage still runs
    and gives the same table."""
    ours = {name: frame for name, frame in panels.items() if "ffr" not in name}
    other = build_from(ours, tmp_path)
    assert other["alpha"].to_list() == table["alpha"].to_list()


def test_dropping_the_day_removes_exactly_that_row_and_nothing_else(panels):
    for frequency in (DAILY, WEEKLY):
        kept = prewar.window_rows(keyed(panels), frequency, PRESERVED)
        dropped = prewar.window_rows(keyed(panels), frequency, TRIMMED)
        assert DAY in kept["date"].to_list()
        assert dropped["date"].to_list() == [d for d in kept["date"] if d != DAY]


def test_a_cell_is_the_model_on_its_rows(table, panels):
    """Weekly, our calendar, USD levels, two lagged differences: the table's row is
    `vecm.estimates` on the same array."""
    want = vecm.estimates(cell_array(panels, WEEKLY, PRESERVED), 2)
    got = table.filter(
        (pl.col("frequency") == WEEKLY)
        & (pl.col("calendar") == PRESERVED)
        & (pl.col("transform") == johansen.LEVELS)
        & (pl.col("k_ar_diff") == 2)
    )
    assert got["alpha"].to_list() == pytest.approx([r["alpha"] for r in want])
    assert got["lr"].to_list() == pytest.approx([r["lr"] for r in want])
    assert got["nobs"].to_list() == [r["nobs"] for r in want]


def test_the_schwarz_and_akaike_picks_are_flagged_in_every_cell(table, panels):
    """The headline order is the replication's, not a pick: the table says which
    order each criterion picks in each cell, so a reader can see it."""
    for frequency in (DAILY, WEEKLY):
        for calendar in (PRESERVED, TRIMMED):
            lags = johansen.lag_rows(
                johansen.LEVELS, "x", cell_array(panels, frequency, calendar)
            )
            cell = table.filter(
                (pl.col("transform") == johansen.LEVELS)
                & (pl.col("frequency") == frequency)
                & (pl.col("calendar") == calendar)
            )
            for column, flag in (("sic_selected", "sic"), ("aic_selected", "aic")):
                picked = cell.filter(pl.col(column))["k_ar_diff"].unique().to_list()
                assert picked == [r["k_ar_diff"] for r in lags if r[flag + "_selected"]]


def test_the_corrected_trace_ranks_sit_beside_the_uncorrected_one(table, panels):
    """Both readings of the Reinsel-Ahn lag count are carried, as T8 carries them."""
    y = cell_array(panels, WEEKLY, TRIMMED)
    for k in (0, 1, 2):
        want = johansen.trace_rows(johansen.LEVELS, "x", y, (k,))[0]
        got = table.filter(
            (pl.col("transform") == johansen.LEVELS)
            & (pl.col("frequency") == WEEKLY)
            & (pl.col("calendar") == TRIMMED)
            & (pl.col("k_ar_diff") == k)
        ).row(0, named=True)
        assert got["johansen_rank"] == want["rank"]
        assert got["rank_ra"] == want["rank_ra"]
        assert got["rank_ra_hr"] == want["rank_ra_hr"]


def test_each_corrected_rank_lands_in_its_own_column(panels, monkeypatch):
    """The planted systems give the same rank corrected or not, so the wiring is
    pinned with a stand-in whose three ranks differ."""
    stand_in = [{"rank": 3, "rank_ra": 2, "rank_ra_hr": 1}]
    monkeypatch.setattr(johansen, "trace_rows", lambda *args, **kwargs: stand_in)
    frame = prewar.window_rows(keyed(panels), WEEKLY, TRIMMED)
    rows = prewar.rows_for(WEEKLY, TRIMMED, frame)
    assert {(r["rank_ra"], r["rank_ra_hr"]) for r in rows} == {(2, 1)}


def test_a_cell_says_which_rows_it_holds(table, panels):
    for frequency in (DAILY, WEEKLY):
        for calendar in (PRESERVED, TRIMMED):
            frame = prewar.window_rows(keyed(panels), frequency, calendar)
            cell = table.filter(
                (pl.col("frequency") == frequency) & (pl.col("calendar") == calendar)
            )
            assert set(cell["first_date"]) == {frame["date"].min()}
            assert set(cell["last_date"]) == {frame["date"].max()}
            assert set(cell["has_negative_day"]) == {DAY in frame["date"].to_list()}


def test_a_logarithm_is_taken_only_where_every_price_is_positive(table):
    """WTI settled at -$37.63 on the day, so the cell that keeps it has no
    logarithm rows, and the cell that drops it has them."""
    logs = table.filter(pl.col("transform") == johansen.LOGS)
    assert set(logs["calendar"]) == {TRIMMED}
    levels = table.filter(pl.col("transform") == johansen.LEVELS)
    assert set(levels["calendar"]) == {PRESERVED, TRIMMED}


def test_every_cell_has_every_series_at_every_order_and_the_headline_is_marked(table):
    keys = ["transform", "frequency", "calendar", "k_ar_diff"]
    for _, cell in table.group_by(keys):
        assert cell["series"].to_list() == [vecm.LABELS[c] for c in johansen.SERIES]
    for _, cell in table.group_by(["transform", "frequency", "calendar"]):
        assert set(johansen.LAGS) <= set(cell["k_ar_diff"])
    head = table.filter(pl.col("headline"))
    assert set(head["transform"]) == {johansen.LEVELS}
    assert set(head["k_ar_diff"]) == {johansen.HEADLINE_LAGS}


def test_the_pre_war_window_is_not_a_factor_of_the_reconciliation():
    """T10 crosses `FACTORS`; the pre-war window is borrowed, not added to it."""
    assert reconcile.PREWAR not in reconcile.FACTORS["sample"]
    assert reconcile.ENDS[reconcile.PREWAR] == config.PREWAR_END


#: The specifications of `hand_table`, in the order the docstring describes them.
SPECS = [
    # transform, frequency, calendar, k, Shanghai p, Brent p, rank, ra, hr, SIC pick
    (johansen.LEVELS, DAILY, PRESERVED, 0, 0.01, 0.5, 1, 1, 1, False),
    (johansen.LEVELS, DAILY, PRESERVED, 2, 0.20, 0.04, 3, 3, 3, True),
    (johansen.LEVELS, WEEKLY, PRESERVED, 0, 0.01, 0.5, 3, 2, 3, True),
    (johansen.LEVELS, WEEKLY, PRESERVED, 2, 0.30, 0.5, 3, 3, 3, False),
    (johansen.LEVELS, DAILY, TRIMMED, 0, 0.01, 0.5, 1, 1, 1, False),
    (johansen.LEVELS, DAILY, TRIMMED, 2, 0.01, 0.5, 1, 1, 1, True),
    (johansen.LEVELS, WEEKLY, TRIMMED, 2, 0.30, 0.5, 2, 1, 2, True),
    (johansen.LOGS, DAILY, TRIMMED, 0, 0.01, 0.5, 1, 1, 1, True),
    (johansen.LOGS, DAILY, TRIMMED, 2, 0.30, 0.5, 1, 1, 1, False),
]


def hand_table() -> pl.DataFrame:
    """A table whose counts are known by construction, one row per series.

    `SPECS` lists each specification. Levels, our calendar: daily at orders 0 and 2
    and weekly at 0 and 2, Shanghai adjusting in the first and third, Brent or WTI
    in the second only. Levels, day dropped: daily at 0 and 2 and weekly at 2,
    Shanghai adjusting in the first two, no other series. Logarithms, day dropped:
    daily at 0 and 2, Shanghai adjusting in the first. The Schwarz pick is flagged
    once per cell, and the weekly cell that drops the day ends a week earlier.
    """
    rows = []
    for transform, frequency, calendar, k, sc_p, other_p, *ranks, sic in SPECS:
        nobs = {DAILY: 100, WEEKLY: 20}[frequency] - (calendar == TRIMMED)
        weekly_end = dt.date(2026, 2, 2 if calendar == TRIMMED else 9)
        for series, p in zip(
            (vecm.LABELS[c] for c in johansen.SERIES), (other_p, sc_p, 0.9), strict=True
        ):
            rows.append(
                {
                    "transform": transform,
                    "frequency": frequency,
                    "calendar": calendar,
                    "k_ar_diff": k,
                    "nobs": nobs,
                    "series": series,
                    "lr_p": p,
                    "johansen_rank": ranks[0],
                    "rank_ra": ranks[1],
                    "rank_ra_hr": ranks[2],
                    "sic_selected": sic,
                    "headline": transform == johansen.LEVELS and k == 2,
                    "last_date": weekly_end if frequency == WEEKLY else END,
                }
            )
    return pl.DataFrame(rows)


def test_each_published_number_means_what_its_key_says():
    got = prewar.scalars(hand_table())
    assert got == {
        "prewar_n_daily": 100,
        "prewar_n_weekly": 20,
        "prewar_last_weekly": "2026-02-09",
        "prewar_weeks_after": 2,
        "prewar_kept_specs": 4,
        "prewar_dropped_specs": 3,
        "prewar_kept_sc_sig": 2,
        "prewar_dropped_sc_sig": 2,
        "prewar_kept_others_sig": 1,
        "prewar_dropped_others_sig": 0,
        "prewar_levels_cells": 4,
        "prewar_headline_sic_cells": 3,
        "prewar_rank1_specs": 3,
        "prewar_rank3_specs": 3,
        "prewar_rank1_specs_ra": 4,
        "prewar_rank3_specs_ra": 2,
        "prewar_rank1_specs_hr": 3,
        "prewar_rank3_specs_hr": 3,
        "prewar_logs_specs": 2,
        "prewar_logs_sc_sig": 1,
    }


def recount(table: pl.DataFrame, calendar: str) -> tuple[int, int, int]:
    """Specifications, Shanghai adjusting and Brent or WTI adjusting, by plain loops."""
    rows = [
        r
        for r in table.iter_rows(named=True)
        if r["transform"] == johansen.LEVELS and r["calendar"] == calendar
    ]
    specs = {(r["frequency"], r["k_ar_diff"]) for r in rows}
    sc = {
        (r["frequency"], r["k_ar_diff"])
        for r in rows
        if r["series"] == SC and r["lr_p"] < 0.05
    }
    others = {
        (r["frequency"], r["k_ar_diff"])
        for r in rows
        if r["series"] != SC and r["lr_p"] < 0.05
    }
    return len(specs), len(sc), len(others)


def test_the_scalars_of_the_real_stage_match_a_recount_by_plain_loops(table):
    got = prewar.scalars(table)
    for tag, calendar in (("kept", PRESERVED), ("dropped", TRIMMED)):
        specs, sc, others = recount(table, calendar)
        assert got[f"prewar_{tag}_specs"] == specs
        assert got[f"prewar_{tag}_sc_sig"] == sc
        assert got[f"prewar_{tag}_others_sig"] == others
    cells = {
        (r["frequency"], r["calendar"], r["k_ar_diff"]): r
        for r in table.iter_rows(named=True)
        if r["transform"] == johansen.LEVELS and r["series"] == SC
    }
    for key, suffix in (
        ("johansen_rank", ""),
        ("rank_ra", "_ra"),
        ("rank_ra_hr", "_hr"),
    ):
        for rank in (1, 3):
            want = sum(r[key] == rank for r in cells.values())
            assert got[f"prewar_rank{rank}_specs{suffix}"] == want
    assert got["prewar_n_daily"] == max(
        r["nobs"] for r in cells.values() if r["frequency"] == DAILY
    )
    assert got["prewar_levels_cells"] == len({(f, c) for f, c, _ in cells})
    assert (
        got["prewar_weeks_after"]
        == (END - dt.date.fromisoformat(got["prewar_last_weekly"])).days // 7
    )
