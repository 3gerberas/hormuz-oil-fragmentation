"""Tests for the Gregory-Hansen results (src.breaks.breaks), THS-43 / BRK-02.

No test here reads `data/processed/`, which is gitignored: the
panels are synthetic and written to a temporary directory. The method is proved in
`test_gregory_hansen.py`; these pin what the stage adds: that the sample runs to the
cutoff and no further, that Brent is the series the others are regressed on and the
yuan arm swaps only Shanghai, that a logarithm is taken only where every price is
positive, that the search range is the trimmed middle of the cell's own rows and so
cannot hold 2 March 2026, that a planted break is dated near where it was put, and
that each number the thesis quotes means what its key says.

Every estimation test runs a reduced grid, because the real one is sixty runs for each
frequency, each a search over about 1,450 breaks daily and 280 weekly.
"""

from __future__ import annotations

import datetime as dt
import itertools

import numpy as np
import polars as pl
import pytest

import config
from core_lib import bai_perron, gregory_hansen, mean_shift
from src.breaks import breaks
from src.cointegration import johansen, reconcile
from src.common import spread
from src.run_all import STAGES
from tests import simulated
from tests.simulated import NEGATIVE_DAY as DAY
from tests.simulated import planted_panels, shifted_system

CUTOFF = dt.date.fromisoformat(config.CUTOFF)
CLOSURE = dt.date.fromisoformat(config.BREAK)
DAILY, WEEKLY = reconcile.DAILY, reconcile.WEEKLY
PRESERVED, TRIMMED = reconcile.PRESERVED, reconcile.TRIMMED
SHORT_END = "2020-12-31"
PLANTED_ROW = 300
FAST = {"frequencies": (WEEKLY,), "models": ("CS",), "rules": (2,)}


def regime_break(rng, size):
    return shifted_system(rng, size, PLANTED_ROW, level=8.0, slope=(-1.5, 1.0))


def unrelated(rng, size):
    return np.cumsum(rng.normal(size=(size, 3)), axis=0)


def build_from(panels, folder, **grid) -> pl.DataFrame:
    return simulated.build_from(lambda: breaks.build(**grid), panels, folder)


def keyed(panels: dict[str, pl.DataFrame]) -> dict:
    return simulated.keyed(panels, reconcile.PANELS)


def row(table: pl.DataFrame, **where) -> dict:
    """The one row of `table` with every given value, so a test that expects one
    cell cannot be answered by another."""
    part = table
    for column, value in where.items():
        part = part.filter(pl.col(column) == value)
    assert part.height == 1, f"{part.height} rows for {where}"
    return part.row(0, named=True)


@pytest.fixture(scope="module")
def long_panels() -> dict[str, pl.DataFrame]:
    """Past the cutoff, so a window that ignored it would show."""
    return planted_panels(end="2026-10-15", make=regime_break)


@pytest.fixture(scope="module")
def short_panels() -> dict[str, pl.DataFrame]:
    """To the end of 2020, so that it holds the negative day and a few hundred rows."""
    return planted_panels(end=SHORT_END, make=regime_break)


@pytest.fixture(scope="module")
def planted_date() -> dt.date:
    return simulated.weekdays(config.START, SHORT_END)[PLANTED_ROW]


def test_the_sample_runs_to_the_cutoff_and_no_further(long_panels):
    for frequency in (DAILY, WEEKLY):
        got = breaks.window_rows(keyed(long_panels), frequency, PRESERVED)
        panel = long_panels[
            "panel_daily.parquet" if frequency == DAILY else "panel_weekly.parquet"
        ]
        assert panel["date"].max() > CUTOFF
        assert got["date"].max() <= CUTOFF
        assert got["date"].max() > CUTOFF - dt.timedelta(days=8)
        assert got["date"].min() == panel.filter(pl.col("complete"))["date"].min()


def test_dropping_the_day_removes_exactly_that_row_and_nothing_else(short_panels):
    for frequency in (DAILY, WEEKLY):
        kept = breaks.window_rows(keyed(short_panels), frequency, PRESERVED)
        dropped = breaks.window_rows(keyed(short_panels), frequency, TRIMMED)
        assert DAY in kept["date"].to_list()
        assert dropped["date"].to_list() == [d for d in kept["date"] if d != DAY]


def test_the_stage_needs_only_the_thesis_panels(short_panels, tmp_path):
    """The replication pair is not read: with its files absent the stage runs."""
    ours = {name: frame for name, frame in short_panels.items() if "ffr" not in name}
    table = build_from(ours, tmp_path, **FAST)
    assert table.height > 0


def test_a_row_is_the_test_on_its_rows_with_brent_first(short_panels, tmp_path):
    """Weekly, day dropped, a fixed lag of two: the statistic is `gregory_hansen` on
    Brent, Shanghai in dollars, WTI, in that order. The yuan row swaps Shanghai for
    its yuan series and nothing else, and differs from the dollar row."""
    table = build_from(short_panels, tmp_path, **FAST)
    frame = breaks.window_rows(keyed(short_panels), WEEKLY, TRIMMED)
    for currency, column in (("USD", "sc_usd"), ("CNY", "sc_cny")):
        want = gregory_hansen.gregory_hansen(
            frame.select("brent", column, "wti").to_numpy(), "CS", lags=2
        )
        got = row(
            table,
            frequency=WEEKLY,
            calendar=TRIMMED,
            currency=currency,
            transform=breaks.LEVELS,
        )
        assert got["adf_star"] == pytest.approx(want["adf_star"])
        assert got["zt_star"] == pytest.approx(want["zt_star"])
        assert got["adf_break_date"] == frame["date"][want["adf_break"]]
    usd = row(
        table,
        frequency=WEEKLY,
        calendar=TRIMMED,
        currency="USD",
        transform=breaks.LEVELS,
    )
    cny = row(
        table,
        frequency=WEEKLY,
        calendar=TRIMMED,
        currency="CNY",
        transform=breaks.LEVELS,
    )
    assert usd["adf_star"] != cny["adf_star"]


def test_a_logarithm_is_taken_only_where_every_price_is_positive(
    short_panels, tmp_path
):
    """The cell that keeps 20 April 2020, when WTI is negative, has no logarithm
    row; the cell that drops it does, and only in dollars."""
    table = build_from(short_panels, tmp_path, **FAST)
    logs = table.filter(pl.col("transform") == breaks.LOGS)
    assert set(logs["calendar"]) == {TRIMMED}
    assert set(logs["currency"]) == {"USD"}
    kept = table.filter(pl.col("calendar") == PRESERVED)
    assert kept.filter(pl.col("transform") == breaks.LOGS).height == 0
    assert kept.height > 0


def test_a_planted_break_is_dated_where_it_was_put(
    short_panels, planted_date, tmp_path
):
    """The regime shift is planted at row 300; C/S finds the relation and dates the
    break within a month of it, on both statistics."""
    table = build_from(
        short_panels, tmp_path, frequencies=(DAILY,), models=("CS",), rules=(2,)
    )
    got = row(
        table, calendar=TRIMMED, currency="USD", transform=breaks.LEVELS, model="CS"
    )
    assert got["reject_5_adf"] and got["reject_5_zt"]
    month = dt.timedelta(days=30)
    assert abs(got["adf_break_date"] - planted_date) <= month
    assert abs(got["zt_break_date"] - planted_date) <= month


def test_unrelated_walks_are_not_called_cointegrated(tmp_path):
    panels = planted_panels(end=SHORT_END, make=unrelated)
    table = build_from(
        panels, tmp_path, frequencies=(DAILY,), models=("CS",), rules=(2,)
    )
    got = row(
        table, calendar=TRIMMED, currency="USD", transform=breaks.LEVELS, model="CS"
    )
    assert not got["reject_5_adf"]


def test_the_search_range_is_the_trimmed_middle_of_the_cells_own_rows(short_panels):
    """Rows 15 to 85 per cent of the cell, whatever the dates. Real data end at the
    cutoff, so the last 15 per cent of rows is where the closure falls, outside."""
    for frequency in (DAILY, WEEKLY):
        frame = breaks.window_rows(keyed(short_panels), frequency, TRIMMED)
        first, last = breaks.search_range(frame)
        assert first == frame["date"][int(0.15 * frame.height)]
        assert last == frame["date"][int(0.85 * frame.height)]


def test_the_closure_lies_after_the_search_range(long_panels, tmp_path):
    """On a panel that runs to the cutoff the cell's range ends before 2 March 2026
    and the rows after it are counted, so the table says what the test cannot see."""
    table = build_from(long_panels, tmp_path, **FAST)
    got = row(table, calendar=PRESERVED, currency="USD", transform=breaks.LEVELS)
    frame = breaks.window_rows(keyed(long_panels), WEEKLY, PRESERVED)
    assert got["range_last"] < CLOSURE
    assert got["last_date"] > CLOSURE
    assert got["post_rows"] == frame.filter(pl.col("date") >= CLOSURE).height
    assert got["post_rows"] / got["nobs"] < 0.15


def test_the_lag_rules_report_the_lag_used(short_panels, tmp_path):
    table = build_from(
        short_panels,
        tmp_path,
        frequencies=(WEEKLY,),
        models=("CS",),
        rules=(None, 1, 4),
    )
    cell = {"calendar": TRIMMED, "currency": "USD", "transform": breaks.LEVELS}
    assert row(table, lag_rule="1", **cell)["adf_lag"] == 1
    assert row(table, lag_rule="4", **cell)["adf_lag"] == 4
    chosen = row(table, lag_rule="BIC", **cell)
    assert isinstance(chosen["adf_lag"], int)
    assert set(table["lag_rule"]) == {"BIC", "1", "4"}


def test_the_headline_is_dollars_bic_with_the_day_kept(short_panels, tmp_path):
    """One headline row for each frequency and model, and no other row is flagged."""
    table = build_from(
        short_panels,
        tmp_path,
        frequencies=(WEEKLY,),
        models=("C", "CS"),
        rules=(None, 2),
    )
    flagged = table.filter(pl.col("headline"))
    assert flagged.height == 2
    assert set(flagged["model"]) == {"C", "CS"}
    assert set(flagged["calendar"]) == {PRESERVED}
    assert set(flagged["currency"]) == {"USD"}
    assert set(flagged["transform"]) == {breaks.LEVELS}
    assert set(flagged["lag_rule"]) == {"BIC"}


def test_the_verdicts_and_critical_values_are_those_of_the_model(
    short_panels, tmp_path
):
    table = build_from(
        short_panels,
        tmp_path,
        frequencies=(WEEKLY,),
        models=("C", "CT", "CS"),
        rules=(2,),
    )
    for r in table.iter_rows(named=True):
        cv = gregory_hansen.CRITICAL_VALUES[r["model"]]
        assert (r["cv_01"], r["cv_05"], r["cv_10"]) == (cv[0.01], cv[0.05], cv[0.10])
        assert r["reject_5_adf"] == (r["adf_star"] < r["cv_05"])
        assert r["reject_5_zt"] == (r["zt_star"] < r["cv_05"])
        assert 0 <= r["share_adf_below_cv5"] <= 1
        assert (r["share_adf_below_cv5"] > 0) == r["reject_5_adf"]
        assert 0 <= r["share_zt_below_cv5"] <= 1
        assert (r["share_zt_below_cv5"] > 0) == r["reject_5_zt"]


def test_each_row_describes_its_own_cell(short_panels, tmp_path):
    """A row's sample size, dates, negative-day flag and number of breaks tried are
    those of the rows it ran on: the table is read by cell and not by position."""
    table = build_from(
        short_panels, tmp_path, frequencies=(WEEKLY,), models=("CS",), rules=(2,)
    )
    for r in table.iter_rows(named=True):
        frame = breaks.window_rows(keyed(short_panels), r["frequency"], r["calendar"])
        n = frame.height
        assert r["nobs"] == n
        assert r["first_date"] == frame["date"].min()
        assert r["last_date"] == frame["date"].max()
        assert r["has_negative_day"] == (DAY in frame["date"].to_list())
        assert r["n_breaks"] == int(0.85 * n) - int(0.15 * n) + 1
        assert r["post_rows"] == frame.filter(pl.col("date") >= CLOSURE).height
    assert set(table["has_negative_day"]) == {True, False}


def test_the_scalars_mean_what_their_keys_say(long_panels, tmp_path):
    table = build_from(
        long_panels, tmp_path, frequencies=(WEEKLY,), models=("CS",), rules=(None,)
    )
    got = breaks.scalars(table)
    frame = breaks.window_rows(keyed(long_panels), WEEKLY, PRESERVED)
    first, last = breaks.search_range(frame)
    assert got["gh_n_weekly"] == frame.height
    assert got["gh_range_first_weekly"] == str(first)
    assert got["gh_range_last_weekly"] == str(last)
    assert got["gh_post_rows_weekly"] == frame.filter(pl.col("date") >= CLOSURE).height
    assert got["gh_post_share_weekly"] == pytest.approx(
        got["gh_post_rows_weekly"] / frame.height
    )
    assert got["gh_specs"] == table.height
    assert got["gh_cs_specs"] == table.filter(pl.col("model") == "CS").height
    assert got["gh_cs_reject_adf"] == int(table["reject_5_adf"].sum())
    assert got["gh_cs_reject_zt"] == int(table["reject_5_zt"].sum())
    assert got["gh_specs_reject_adf"] == int(table["reject_5_adf"].sum())
    assert got["gh_specs_reject_zt"] == int(table["reject_5_zt"].sum())
    assert got["gh_c_specs"] == 0
    head = row(
        table, headline=True, frequency=WEEKLY, model="CS", transform=breaks.LEVELS
    )
    assert got["gh_head_weekly_cs_adf"] == head["adf_star"]
    assert got["gh_head_weekly_cs_adf_date"] == str(head["adf_break_date"])
    assert got["gh_head_weekly_cs_adf_lag"] == head["adf_lag"]
    assert got["gh_head_weekly_cs_zt"] == head["zt_star"]
    assert got["gh_head_weekly_cs_zt_date"] == str(head["zt_break_date"])
    assert got["gh_cv5_cs"] == gregory_hansen.CRITICAL_VALUES["CS"][0.05]


def test_the_stage_is_registered_after_the_estimation_stages_it_follows():
    names = list(STAGES)
    assert "breaks" in names
    assert names.index("breaks") > names.index("prewar") > names.index("panels")


def test_the_series_order_is_the_one_every_other_stage_uses():
    """Brent is the series the others are regressed on because the replication's
    spread is Brent less the others; a different first column would be a different
    test (the statistic is not invariant to it)."""
    assert johansen.SERIES == ("brent", "sc_usd", "wti")
    assert breaks.series("sc_usd") == ("brent", "sc_usd", "wti")
    assert breaks.series("sc_cny") == ("brent", "sc_cny", "wti")


# --- T12 and T24: Bai-Perron on the mean of the pre-war spread (THS-44) ----------------

LONG_END = "2026-10-15"
BP_FAST = {
    "frequencies": (WEEKLY,),
    "trims": (0.15, 0.05),
    "n_sim": 150,
    "ar_draws": 30,
}
CELL = ["frequency", "calendar", "currency", "trim"]


def closure_shift(rng, size):
    """The pre-war relation holds, and from 2 March 2026 Brent is 8 higher than it
    gives: a shift in the spread's mean of the size and the date of the closure."""
    days = simulated.weekdays(config.START, LONG_END)
    return shifted_system(rng, size, days.index(CLOSURE), level=8.0)


@pytest.fixture(scope="module")
def closure_panels() -> dict[str, pl.DataFrame]:
    return planted_panels(end=LONG_END, make=closure_shift)


@pytest.fixture(scope="module")
def mean_tables(closure_panels, tmp_path_factory) -> tuple[pl.DataFrame, pl.DataFrame]:
    folder = tmp_path_factory.mktemp("processed")
    simulated.write_panels(closure_panels, folder)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", folder)
        return breaks.build_mean_breaks(**BP_FAST)


def one_cell(table, trim, calendar=TRIMMED, currency="USD", **extra):
    part = table.filter(
        (pl.col("trim") == trim)
        & (pl.col("calendar") == calendar)
        & (pl.col("currency") == currency)
    )
    for column, value in extra.items():
        part = part.filter(pl.col(column) == value)
    return part


def test_the_sequence_has_a_row_for_every_number_of_breaks_in_every_cell(mean_tables):
    _, sequence = mean_tables
    cells = sequence.select(CELL).unique()
    assert cells.height == 8
    for cell in cells.iter_rows(named=True):
        part = sequence.filter(
            pl.all_horizontal(pl.col(k) == v for k, v in cell.items())
        ).sort("m")
        assert part["m"].to_list() == [0, 1, 2, 3, 4, 5]
        assert part["selected_bic"].sum() == 1
        assert part["selected_bic"].to_list() == [
            m == int(np.argmin(part["bic"].to_numpy())) for m in range(6)
        ]
        assert part["sup_f"].is_null().to_list() == [
            True,
            False,
            False,
            False,
            False,
            False,
        ]
        n_dates = [len(d.split(";")) if d else 0 for d in part["dates"].fill_null("")]
        assert n_dates == [0, 1, 2, 3, 4, 5]


def test_the_minimum_regime_is_the_trimmed_share_of_the_cells_own_rows(
    mean_tables, closure_panels
):
    _, sequence = mean_tables
    for r in sequence.iter_rows(named=True):
        assert r["min_len"] == int(r["trim"] * r["nobs"])
    frame = breaks.window_rows(keyed(closure_panels), WEEKLY, TRIMMED)
    dates = frame["date"].to_list()
    for r in one_cell(sequence, 0.05, currency="USD", m=3).iter_rows(named=True):
        rows = [dates.index(dt.date.fromisoformat(d)) for d in r["dates"].split(";")]
        edges = [0, *rows, frame.height]
        assert min(b - a for a, b in itertools.pairwise(edges)) >= r["min_len"]
        assert r["latest_break_date"] == dates[frame.height - r["min_len"]]


def test_a_closure_sized_shift_is_dated_where_it_was_planted_by_small_trimming(
    mean_tables,
):
    """With a minimum regime of 20 weeks (5 per cent), the 29 weeks after 2 March 2026 can
    be a regime: BIC finds the one break, within three weeks of the planted date, its 90
    per cent interval holds the date, and sup-F rejects."""
    breaks_t, sequence = mean_tables
    got = one_cell(breaks_t, 0.05)
    assert got.height == 1
    row = got.row(0, named=True)
    assert abs((row["break_date"] - CLOSURE).days) <= 21
    assert row["ci_lo_date"] <= CLOSURE <= row["ci_hi_date"]
    assert row["ci_contains_closure"]
    assert row["delta"] > 5
    seq = one_cell(sequence, 0.05, m=1).row(0, named=True)
    assert seq["reject_5"] and seq["sup_f"] > seq["cv_05"]


def test_the_pre_registered_trimming_cannot_place_a_break_at_the_closure(mean_tables):
    """The same shift with a minimum regime of 60 weeks (15 per cent): the 29 weeks after
    the closure cannot be a regime, so no break can sit near it, and the table says how
    far a break can reach (`latest_break_date`)."""
    breaks_t, sequence = mean_tables
    last = one_cell(sequence, 0.15, m=0)["latest_break_date"][0]
    assert last < CLOSURE - dt.timedelta(days=100)
    assert (one_cell(breaks_t, 0.15)["break_date"] <= last).all()


def test_each_interval_holds_its_break_and_each_shift_is_the_difference_of_means(
    mean_tables,
):
    breaks_t, _ = mean_tables
    assert breaks_t.height > 0
    for r in breaks_t.iter_rows(named=True):
        assert r["ci_lo_date"] <= r["break_date"] <= r["ci_hi_date"]
        assert r["delta"] == pytest.approx(r["mean_after"] - r["mean_before"])
        assert r["ci_level"] == 0.90


def test_a_selected_partition_is_the_method_on_the_spread(mean_tables, closure_panels):
    """Weekly, day dropped, dollars, 5 per cent: rebuild the spread and the search with
    `core_lib` and the table's dates are the break rows of the BIC-selected partition."""
    breaks_t, _ = mean_tables
    frame = breaks.window_rows(keyed(closure_panels), WEEKLY, TRIMMED)
    y = spread.values(frame, "sc_usd", spread.fit(frame, "sc_usd"))
    parts = bai_perron.partitions(y, 5, 0.05)
    chosen = int(np.argmin(bai_perron.bic(parts["ssr"], len(y))))
    want = [frame["date"][int(b)] for b in parts["breaks"][chosen]]
    got = one_cell(breaks_t, 0.05).sort("rank")["break_date"].to_list()
    assert got == want


def test_the_critical_values_are_the_simulated_ones_for_the_trimming(mean_tables):
    _, sequence = mean_tables
    for trim in (0.15, 0.05):
        want = bai_perron.sup_f_critical_values(
            trim, 5, breaks.BP_SIM_OBS, 150, config.SEED
        )
        got = one_cell(sequence, trim).filter(pl.col("m") > 0).sort("m")
        assert got["cv_05"].to_list() == pytest.approx(list(want[0.05]))
        assert got["cv_01"].to_list() == pytest.approx(list(want[0.01]))
        assert got["cv_10"].to_list() == pytest.approx(list(want[0.10]))


def test_the_spread_is_fitted_on_the_pre_war_rows_and_carried_in_the_table(
    mean_tables, closure_panels
):
    _, sequence = mean_tables
    frame = breaks.window_rows(keyed(closure_panels), WEEKLY, TRIMMED)
    coef = spread.fit(frame, "sc_usd")
    r = one_cell(sequence, 0.05, m=0).row(0, named=True)
    assert (r["coef_const"], r["coef_sc"], r["coef_wti"]) == pytest.approx(tuple(coef))


TAGS = {0.15: "t15", 0.05: "t05"}


@pytest.fixture(scope="module")
def both_tables(short_panels, tmp_path_factory):
    """Daily and weekly, trimmings 15 and 5 per cent, on the short panels."""
    folder = tmp_path_factory.mktemp("processed")
    simulated.write_panels(short_panels, folder)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", folder)
        return breaks.build_mean_breaks(
            frequencies=(DAILY, WEEKLY), trims=tuple(TAGS), n_sim=100, ar_draws=20
        )


def cells_of(table):
    return {tuple(r[k] for k in CELL) for r in table.iter_rows(named=True)}


def test_every_documented_scalar_key_is_published_and_no_other(both_tables):
    """The key families the `mean_break_scalars` docstring lists, built here from the
    grid and compared as a set: a key lost or renamed, or one published and not
    documented, fails."""
    breaks_t, sequence = both_tables
    got = breaks.mean_break_scalars(breaks_t, sequence)
    want = {"bp_cells", "bp_bic_at_cap", "bp_ar_draws"}
    for tag in TAGS.values():
        want |= {f"bp_cells_{tag}", f"bp_closure_ci_{tag}"}
        want |= {f"bp_cv5_{tag}_l{ell}" for ell in range(1, 6)}
        for freq in ("daily", "weekly"):
            want |= {f"bp_min_len_{freq}_{tag}", f"bp_head_{freq}_{tag}_m_bic"}
            want |= {
                f"bp_head_{freq}_{tag}_dates",
                f"bp_head_{freq}_{tag}_supf_rejects",
            }
            want |= {
                f"bp_ar_sum_{freq}_{tag}",
                f"bp_ar_cv5_{freq}_{tag}_l1",
                f"bp_ar_supf_rejects_{freq}_{tag}",
            }
    for freq in ("daily", "weekly"):
        want |= {f"bp_spread_{freq}_{name}" for name in ("const", "sc", "wti")}
    assert set(got) == want


def test_the_scalars_are_counted_from_the_tables_by_hand(both_tables):
    """Each family recomputed by plain loops over the rows, not by the filters the
    stage uses: the number of cells, the critical values, the headline cell's minimum
    regime, BIC count, dates (comma-separated), number of sup-F rejections and spread
    coefficients, and the cells where BIC takes every break it may."""
    breaks_t, sequence = both_tables
    got = breaks.mean_break_scalars(breaks_t, sequence)
    rows = list(sequence.iter_rows(named=True))
    assert got["bp_cells"] == len({tuple(r[k] for k in CELL) for r in rows}) == 16
    assert got["bp_bic_at_cap"] == sum(
        1 for r in rows if r["selected_bic"] and r["m"] == breaks.BP_MAX_BREAKS
    )
    for trim, tag in TAGS.items():
        mine = [r for r in rows if r["trim"] == trim]
        assert got[f"bp_cells_{tag}"] == len({tuple(r[k] for k in CELL) for r in mine})
        for ell in range(1, 6):
            cv = next(r["cv_05"] for r in mine if r["m"] == ell)
            assert got[f"bp_cv5_{tag}_l{ell}"] == pytest.approx(cv)
        for freq in (DAILY, WEEKLY):
            cell = [
                r
                for r in mine
                if r["frequency"] == freq
                and r["calendar"] == PRESERVED
                and r["currency"] == "USD"
            ]
            key = f"bp_head_{freq.lower()}_{tag}"
            chosen = next(r for r in cell if r["selected_bic"])
            assert got[f"bp_min_len_{freq.lower()}_{tag}"] == cell[0]["min_len"]
            assert got[f"{key}_m_bic"] == chosen["m"]
            assert got[f"{key}_dates"] == (chosen["dates"] or "").replace(";", ",")
            assert got[f"{key}_supf_rejects"] == sum(
                1 for r in cell if r["m"] > 0 and r["reject_5"]
            )
    for freq in (DAILY, WEEKLY):
        r = next(
            r
            for r in rows
            if r["frequency"] == freq
            and r["calendar"] == PRESERVED
            and r["currency"] == "USD"
        )
        for name, column in (
            ("const", "coef_const"),
            ("sc", "coef_sc"),
            ("wti", "coef_wti"),
        ):
            assert got[f"bp_spread_{freq.lower()}_{name}"] == pytest.approx(r[column])


def test_the_closure_count_is_made_by_hand_from_the_flags(mean_tables):
    """A cell counts when one of its breaks has an interval that holds 2 March 2026 and
    is neither pressed against the minimum regime nor clipped by the sample; counted here
    with a loop over the rows and not with the stage's filter."""
    breaks_t, sequence = mean_tables
    got = breaks.mean_break_scalars(breaks_t, sequence)
    for trim, tag in TAGS.items():
        counted = set()
        for r in breaks_t.iter_rows(named=True):
            if r["trim"] != trim:
                continue
            holds = r["ci_lo_date"] <= CLOSURE <= r["ci_hi_date"]
            if holds and not r["at_range_edge"] and not r["ci_clipped"]:
                counted.add(tuple(r[k] for k in CELL))
        assert got[f"bp_closure_ci_{tag}"] == len(counted)
    assert got["bp_closure_ci_t05"] > 0


def test_the_sequence_carries_the_long_run_variance_and_its_order(
    mean_tables, closure_panels
):
    """Weekly, day dropped, dollars, 5 per cent: for each number of breaks the table's
    long-run variance and autoregressive order are those of the residuals of that
    partition, rebuilt here with `core_lib`."""
    _, sequence = mean_tables
    frame = breaks.window_rows(keyed(closure_panels), WEEKLY, TRIMMED)
    y = spread.values(frame, "sc_usd", spread.fit(frame, "sc_usd"))
    parts = bai_perron.partitions(y, 5, 0.05)
    for r in one_cell(sequence, 0.05).sort("m").iter_rows(named=True):
        lrv, order = bai_perron.long_run_variance_order(
            bai_perron.residuals(y, parts["breaks"][r["m"]])
        )
        assert r["lrv"] == pytest.approx(lrv)
        assert r["lrv_lags"] == order


def test_the_cap_flag_marks_only_a_selected_partition_that_uses_every_break_allowed(
    mean_tables, tmp_path
):
    """`bic_at_cap` is true on the selected row exactly when BIC chose the maximum, so
    the count there is censored. Checked on the closure panel and on one whose spread is a
    random walk (it breaks wherever it is split), and the scalar counts the flagged cells."""
    _, sequence = mean_tables
    for r in sequence.iter_rows(named=True):
        assert r["bic_at_cap"] == (r["selected_bic"] and r["m"] == breaks.BP_MAX_BREAKS)
    panels = planted_panels(end=SHORT_END, make=unrelated)
    table, seq = build_from_both(panels, tmp_path)
    flagged = seq.filter(pl.col("bic_at_cap"))
    assert flagged.height > 0
    assert (flagged["m"] == breaks.BP_MAX_BREAKS).all() and flagged[
        "selected_bic"
    ].all()
    for r in seq.iter_rows(named=True):
        assert r["bic_at_cap"] == (r["selected_bic"] and r["m"] == breaks.BP_MAX_BREAKS)
    assert breaks.mean_break_scalars(table, seq)["bp_bic_at_cap"] == flagged.height


def build_from_both(panels, folder):
    simulated.write_panels(panels, folder)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", folder)
        return breaks.build_mean_breaks(frequencies=(WEEKLY,), trims=(0.05,), n_sim=50)


def test_a_break_pressed_against_the_minimum_regime_is_flagged_and_not_counted(
    mean_tables,
):
    """Planted at 2 March 2026, the shift is found at the planted date by the 5 per cent
    search, which is not constrained. With 15 per cent the best a search can do is a
    break at the last date allowed, which the table flags: its interval is not a
    confidence interval, and the closure count leaves it out."""
    breaks_t, sequence = mean_tables
    free = one_cell(breaks_t, 0.05).row(0, named=True)
    assert not free["at_range_edge"]
    forced = one_cell(breaks_t, 0.15).row(0, named=True)
    assert forced["at_range_edge"]
    assert forced["break_date"] == one_cell(sequence, 0.15, m=0)["latest_break_date"][0]
    got = breaks.mean_break_scalars(breaks_t, sequence)
    assert got["bp_closure_ci_t15"] == 0


def test_an_interval_that_fills_the_sample_is_flagged_and_not_counted(mean_tables):
    """With the day kept the WTI spike gives breaks whose interval runs from the first week
    to the last: it contains 2 March 2026 and tells nothing about it."""
    breaks_t, sequence = mean_tables
    wide = breaks_t.filter((pl.col("trim") == 0.15) & (pl.col("calendar") == PRESERVED))
    assert wide["ci_clipped"].any()
    assert (wide.filter(pl.col("ci_clipped"))["ci_contains_closure"]).all()
    assert breaks.mean_break_scalars(breaks_t, sequence)["bp_closure_ci_t15"] == 0


# --- the sup-F critical values for a persistent spread (THS-44 audit follow-up) ----------


def test_the_persistent_critical_values_are_given_for_the_headline_cells_only(
    mean_tables,
):
    _, sequence = mean_tables
    headline = sequence.filter(
        (pl.col("calendar") == PRESERVED) & (pl.col("currency") == "USD")
    )
    other = sequence.filter(
        (pl.col("calendar") != PRESERVED) | (pl.col("currency") != "USD")
    )
    assert headline.height > 0 and other.height > 0
    for column in breaks.AR_COLUMNS:
        assert other[column].is_null().all(), column
    have = headline.filter(pl.col("m") > 0)
    for column in breaks.AR_COLUMNS:
        assert have[column].is_not_null().all(), column
    assert headline.filter(pl.col("m") == 0)["cv_05_ar"].is_null().all()
    assert have["ar_draws"].unique().to_list() == [BP_FAST["ar_draws"]]


def test_the_persistent_critical_value_is_the_simulation_for_the_fitted_autoregression(
    mean_tables, closure_panels
):
    """Rebuild the weekly dollar day-kept spread, fit the autoregression to the residuals of the
    BIC-selected partition and simulate: the table's value is that critical value, and its verdict
    is the statistic against it."""
    _, sequence = mean_tables
    frame = breaks.window_rows(keyed(closure_panels), WEEKLY, PRESERVED)
    y = spread.values(frame, "sc_usd", spread.fit(frame, "sc_usd"))
    parts = bai_perron.partitions(y, 5, 0.05)
    chosen = int(np.argmin(bai_perron.bic(parts["ssr"], len(y))))
    phi, _ = mean_shift.fit_ar(bai_perron.residuals(y, parts["breaks"][chosen]))
    want = bai_perron.sup_f_critical_values_ar(
        0.05, 5, breaks.BP_SIM_OBS, BP_FAST["ar_draws"], config.SEED, phi
    )[0.05]
    got = one_cell(sequence, 0.05, calendar=PRESERVED).filter(pl.col("m") > 0).sort("m")
    assert got["cv_05_ar"].to_list() == pytest.approx(list(want))
    assert got["ar_sum"].to_list() == pytest.approx([phi.sum()] * 5)
    assert got["reject_5_ar"].to_list() == [
        bool(s > c)
        for s, c in zip(got["sup_f"].to_list(), got["cv_05_ar"].to_list(), strict=True)
    ]


def test_without_the_draws_the_persistent_columns_are_empty(short_panels, tmp_path):
    simulated.write_panels(short_panels, tmp_path)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", tmp_path)
        _, sequence = breaks.build_mean_breaks(
            frequencies=(WEEKLY,), trims=(0.05,), n_sim=40, ar_draws=0
        )
    for column in breaks.AR_COLUMNS:
        assert sequence[column].is_null().all(), column


def persistent_spread(rng, size):
    """Brent on two random walks with a persistent error (AR(0.9)) and no break at all."""
    walks = np.cumsum(rng.normal(size=(size, 2)), axis=0)
    shocks, error = rng.normal(size=size), np.zeros(size)
    for t in range(1, size):
        error[t] = 0.9 * error[t - 1] + shocks[t]
    return np.column_stack([2.0 + walks[:, 0] + 0.5 * walks[:, 1] + error, walks])


@pytest.fixture(scope="module")
def persistent_sequence(tmp_path_factory) -> pl.DataFrame:
    folder = tmp_path_factory.mktemp("persistent")
    simulated.write_panels(planted_panels(end=LONG_END, make=persistent_spread), folder)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", folder)
        return breaks.build_mean_breaks(
            frequencies=(WEEKLY,), trims=(0.15,), n_sim=150, ar_draws=60
        )[1]


def test_the_persistent_verdict_is_the_statistic_against_the_persistent_value_and_differs_from_the_white_noise_one(
    persistent_sequence,
):
    """With a persistent spread and no break the white-noise value calls the statistic significant where the
    persistent one does not: the oversizing the persistent values are there to correct. Where the two verdicts
    agree a test could not tell them apart, so the case is planted where they do not."""
    rows = persistent_sequence.filter(
        (pl.col("calendar") == PRESERVED)
        & (pl.col("currency") == "USD")
        & (pl.col("m") > 0)
    )
    assert rows.height == 5
    for r in rows.iter_rows(named=True):
        assert r["reject_5_ar"] == (r["sup_f"] > r["cv_05_ar"])
        assert r["reject_5"] == (r["sup_f"] > r["cv_05"])
    assert any(
        r["reject_5"] and not r["reject_5_ar"] for r in rows.iter_rows(named=True)
    )
    assert (rows["cv_05_ar"] > rows["cv_05"]).all()
