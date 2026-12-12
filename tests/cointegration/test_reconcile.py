"""Tests for the alpha reconciliation (src.cointegration.reconcile), THS-36 / REP-04.

No test here reads `data/processed/`, which is gitignored:
the four panels the stage reads are synthetic and written to a temporary
directory. The method is proved in `test_cointegration.py` and the model is
`vecm.estimates`; these pin what the stage adds: which rows each cell
estimates on, that dropping the negative day removes exactly that row, how a
factor is judged to flip the verdict, and that each count the thesis quotes means
what its key says.
"""

from __future__ import annotations

import datetime as dt
import json
from itertools import product

import numpy as np
import polars as pl
import pytest

import config
from src.cointegration import johansen, reconcile, vecm
from tests import simulated
from tests.simulated import NEGATIVE_DAY as DAY
from tests.simulated import planted_panels, write_panels

SC = reconcile.LABEL
DAILY, WEEKLY = reconcile.DAILY, reconcile.WEEKLY
EARLY, REPLICATION = reconcile.EARLY, reconcile.REPLICATION
PRESERVED, FILLED, TRIMMED = reconcile.PRESERVED, reconcile.FILLED, reconcile.TRIMMED


def build_from(panels: dict[str, pl.DataFrame], folder) -> pl.DataFrame:
    return simulated.build_from(reconcile.build, panels, folder)


@pytest.fixture(scope="module")
def panels() -> dict[str, pl.DataFrame]:
    return planted_panels()


@pytest.fixture(scope="module")
def table(panels, tmp_path_factory) -> pl.DataFrame:
    return build_from(panels, tmp_path_factory.mktemp("processed"))


def keyed(panels: dict[str, pl.DataFrame]) -> dict:
    return simulated.keyed(panels, reconcile.PANELS)


def test_a_nulls_preserved_cell_estimates_on_the_complete_rows_of_our_panel_to_the_end_of_its_sample(
    panels,
):
    got = reconcile.cell_rows(keyed(panels), DAILY, EARLY, PRESERVED)
    ours = panels["panel_daily.parquet"]
    want = ours.filter(
        pl.col("complete") & (pl.col("date") <= dt.date.fromisoformat(config.RECON_END))
    )
    assert got["date"].to_list() == want["date"].to_list()
    assert got["date"].max() <= dt.date.fromisoformat(config.RECON_END)


def test_the_forward_filled_cell_reads_the_ffr_panel_and_ignores_the_flag(panels):
    got = reconcile.cell_rows(keyed(panels), DAILY, REPLICATION, FILLED)
    assert got["date"].to_list() == panels["panel_ffr_daily.parquet"]["date"].to_list()
    assert DAY not in got["date"].to_list()


def test_dropping_the_day_removes_exactly_that_row_and_nothing_else(panels):
    kept = reconcile.cell_rows(keyed(panels), WEEKLY, REPLICATION, PRESERVED)
    dropped = reconcile.cell_rows(keyed(panels), WEEKLY, REPLICATION, TRIMMED)
    assert DAY in kept["date"].to_list()
    assert dropped["date"].to_list() == [d for d in kept["date"] if d != DAY]


def test_t10_has_every_series_for_every_order_of_every_cell(table):
    assert set(table["frequency"]) == {DAILY, WEEKLY}
    assert set(table["sample"]) == {EARLY, REPLICATION}
    assert set(table["calendar"]) == {FILLED, PRESERVED, TRIMMED}
    cells = table.select("frequency", "sample", "calendar", "k_ar_diff").unique()
    assert table.select("frequency", "sample", "calendar").unique().height == 12
    assert table.height == cells.height * 3
    for _, cell in table.group_by(["frequency", "sample", "calendar", "k_ar_diff"]):
        assert cell["series"].to_list() == [vecm.LABELS[c] for c in johansen.SERIES]
    for _, cell in table.group_by(["frequency", "sample", "calendar"]):
        assert set(johansen.LAGS) <= set(cell["k_ar_diff"])


def test_only_the_cells_that_keep_the_day_say_so(table):
    holds = table.group_by("sample", "calendar").agg(pl.col("has_negative_day").any())
    got = {
        (r["sample"], r["calendar"]): r["has_negative_day"]
        for r in holds.iter_rows(named=True)
    }
    assert got[(REPLICATION, PRESERVED)] is True
    assert [v for k, v in got.items() if k != (REPLICATION, PRESERVED)] == [False] * 5
    assert table["last_date"].max() <= dt.date.fromisoformat(config.FFR_END)


def test_before_the_negative_day_the_trimmed_cell_is_the_preserved_one(table):
    early = table.filter(pl.col("sample") == EARLY)
    for frequency in (DAILY, WEEKLY):
        a = early.filter(
            (pl.col("frequency") == frequency) & (pl.col("calendar") == PRESERVED)
        ).sort("k_ar_diff", "series")
        b = early.filter(
            (pl.col("frequency") == frequency) & (pl.col("calendar") == TRIMMED)
        ).sort("k_ar_diff", "series")
        assert a["alpha"].to_list() == b["alpha"].to_list()
        assert a["nobs"].to_list() == b["nobs"].to_list()


def test_the_trimmed_cell_is_the_model_on_the_preserved_rows_less_the_day(
    table, panels
):
    """Weekly, replication sample, two lagged differences, estimated here from the
    synthetic panel directly. The same call on the rows with the day is the
    PRESERVED cell, so the two cells differ by that one row and nothing else."""
    frame = panels["panel_weekly.parquet"].filter(pl.col("complete"))
    for calendar, rows in (
        (PRESERVED, frame),
        (TRIMMED, frame.filter(pl.col("date") != DAY)),
    ):
        y = rows.select(johansen.SERIES).to_numpy()
        want = vecm.estimates(y, johansen.HEADLINE_LAGS)
        got = table.filter(
            (pl.col("frequency") == WEEKLY)
            & (pl.col("sample") == REPLICATION)
            & (pl.col("calendar") == calendar)
            & (pl.col("k_ar_diff") == johansen.HEADLINE_LAGS)
        )
        assert got["nobs"].to_list() == [len(y)] * 3
        np.testing.assert_allclose(got["alpha"].to_numpy(), [r["alpha"] for r in want])


def test_the_planted_adjustment_comes_through_the_day_free_replication_cells(table):
    """Shanghai is planted to adjust (alpha 0.2) and WTI not (0). The cells that keep
    the planted outlier are left out: that is the point of the third calendar level.
    A single draw rejects a true null about one test in twenty, so WTI is judged on
    the size of its coefficient and the order of the two p-values, not on 5 per cent."""
    day_free = table.filter(
        (pl.col("sample") == REPLICATION) & (pl.col("calendar") != PRESERVED)
    )
    for _, cell in day_free.group_by(["frequency", "calendar", "k_ar_diff"]):
        by = {r["series"]: r for r in cell.iter_rows(named=True)}
        assert by[SC]["lr_p"] < 0.05 and by[SC]["alpha"] > 0
        assert abs(by["WTI"]["alpha"]) < by[SC]["alpha"] / 2
        assert by["WTI"]["lr_p"] > by[SC]["lr_p"]


def hand_row(frequency, sample, calendar, k, series, **extra):
    """One T10 row carrying only the columns the verdicts and scalars read."""
    return {
        "frequency": frequency,
        "sample": sample,
        "calendar": calendar,
        "k_ar_diff": k,
        "series": series,
        "has_negative_day": sample == REPLICATION and calendar == PRESERVED,
        "nobs": 100,
        "johansen_rank": 3 if k == 0 else 2 if k == 1 else 1,
        "alpha": 0.4,
        "alpha_se": 0.1,
        "beta": -0.5,
        "lr_p": 0.001 if series == SC else 0.5,
    } | extra


#: Where the hand-built table departs from "everything adjusts, nothing else does".
OVERRIDES = {
    (WEEKLY, REPLICATION, PRESERVED, 0, SC): {"lr_p": 0.3},
    (WEEKLY, REPLICATION, PRESERVED, 1, SC): {"lr_p": 0.3},
    (WEEKLY, REPLICATION, PRESERVED, 2, SC): {
        "lr_p": 0.33,
        "alpha": 0.17,
        "alpha_se": 0.14,
    },
    (WEEKLY, REPLICATION, PRESERVED, 2, "WTI"): {
        "lr_p": 1e-6,
        "alpha": 1.1,
        "alpha_se": 0.2,
        "beta": -0.63,
    },
    (WEEKLY, REPLICATION, TRIMMED, 2, SC): {
        "lr_p": 0.0036,
        "alpha": 0.48,
        "alpha_se": 0.13,
        "nobs": 247,
    },
    (DAILY, REPLICATION, FILLED, 5, SC): {"lr_p": 0.3},
}


@pytest.fixture
def hand_built_table():
    """Twelve cells at orders 0, 1 and 2, whose every count is known.

    Shanghai adjusts everywhere except weekly, replication sample, `Nulls
    preserved` (the cell that holds the day), where it does not at any order and
    WTI adjusts instead. One extra order, 5, is run in one cell only, with Shanghai
    not adjusting: the counts that use the fixed orders must not see it.
    """
    specs = [
        (*cell, k)
        for cell in product(*reconcile.FACTORS.values())
        for k in johansen.LAGS
    ]
    specs.append((DAILY, REPLICATION, FILLED, 5))
    return pl.DataFrame(
        [
            hand_row(*spec, series, **OVERRIDES.get((*spec, series), {}))
            for spec in specs
            for series in ("Brent", SC, "WTI")
        ]
    )


def test_verdicts_are_the_lr_test_of_shanghai_by_cell_and_order(hand_built_table):
    got = reconcile.verdicts(hand_built_table)
    assert got[(WEEKLY, REPLICATION, PRESERVED, 2)] == (False, True)
    assert got[(WEEKLY, REPLICATION, TRIMMED, 2)] == (True, False)
    assert got[(DAILY, REPLICATION, FILLED, 5)] == (False, False)
    assert len(got) == 12 * 3 + 1


def test_distinct_drops_the_trimmed_cells_that_repeat_the_preserved_ones(
    hand_built_table,
):
    kept = reconcile.distinct(reconcile.verdicts(hand_built_table))
    cells = {k[:3] for k in kept}
    assert len(cells) == 10
    assert not any(k[1] == EARLY and k[2] == TRIMMED for k in kept)
    assert (WEEKLY, REPLICATION, TRIMMED) in cells


def test_only_the_day_flips_the_verdict_and_the_other_contrasts_are_judged_without_it(
    hand_built_table,
):
    """The weekly cell that keeps the day is the only one that disagrees. Counted
    naively it would flip frequency, sample and calendar three times each; the
    contrasts other than `day` are judged on the cells without the day, so it
    flips only `day`."""
    assert reconcile.flips(hand_built_table) == {
        "frequency": (12, 0),
        "sample": (12, 0),
        "padding": (12, 0),
        "day": (6, 3),
    }


def test_a_flip_in_a_day_free_cell_is_counted_against_its_contrast(hand_built_table):
    """Make the weekly day-free replication cell disagree with its daily twin."""
    mask = (
        (pl.col("frequency") == WEEKLY)
        & (pl.col("sample") == REPLICATION)
        & (pl.col("calendar") == FILLED)
        & (pl.col("series") == SC)
    )
    table = hand_built_table.with_columns(
        pl.when(mask).then(0.4).otherwise(pl.col("lr_p")).alias("lr_p")
    )
    got = reconcile.flips(table)
    assert got["frequency"] == (12, 3)
    assert got["padding"] == (12, 3)
    assert got["sample"] == (12, 3)


def test_each_published_count_means_what_its_key_says(hand_built_table):
    got = reconcile.scalars(hand_built_table)

    assert got == {
        # Ten distinct cells, three fixed orders each, plus the one extra order.
        "reconcile_cells": 10,
        "reconcile_specs": 31,
        "reconcile_fixed_cells": 30,
        "reconcile_sc_fixed": 27,
        # The short sample: two frequencies, two calendars, three orders.
        "reconcile_early_fixed": 12,
        "reconcile_early_sc": 12,
        "reconcile_pairs_frequency": 12,
        "reconcile_flips_frequency": 0,
        "reconcile_pairs_sample": 12,
        "reconcile_flips_sample": 0,
        "reconcile_pairs_padding": 12,
        "reconcile_flips_padding": 0,
        "reconcile_pairs_day": 6,
        "reconcile_flips_day": 3,
        # Neither Brent nor WTI adjusts at the headline order in nine of ten.
        "reconcile_others_cells": 9,
        "reconcile_alpha_sc_wk_kept": 0.17,
        "reconcile_se_sc_wk_kept": 0.14,
        "reconcile_p_sc_wk_kept": 0.33,
        "reconcile_p_wti_wk_kept": 1e-6,
        "reconcile_n_wk_kept": 100,
        "reconcile_alpha_sc_wk_dropped": 0.48,
        "reconcile_se_sc_wk_dropped": 0.13,
        "reconcile_p_sc_wk_dropped": 0.0036,
        "reconcile_p_wti_wk_dropped": 0.5,
        "reconcile_n_wk_dropped": 247,
        # WTI in the day-bearing cell with and without the day.
        "reconcile_alpha_wti_wk_kept": 1.1,
        "reconcile_se_wti_wk_kept": 0.2,
        "reconcile_beta_wti_wk_kept": -0.63,
        "reconcile_alpha_wti_wk_dropped": 0.4,
        "reconcile_se_wti_wk_dropped": 0.1,
        "reconcile_beta_wti_wk_dropped": -0.5,
        # Trace rank is 3 at order zero, 2 at order one and 1 at two and five lagged
        # differences in every cell: 10 cells at three orders and one cell at five.
        "reconcile_rank_1_pairs": 11,
        "reconcile_rank_2_pairs": 10,
        "reconcile_rank_3_pairs": 10,
        "reconcile_rank1_fixed": 10,
        # The failing cell is at order two, which is rank one, so it is not counted.
        "reconcile_rank1_fixed_sc": 9,
        "reconcile_cells_sc_all": 9,
        "reconcile_rank1_cells": 10,
        "reconcile_end_early": config.RECON_END,
        "reconcile_end_replication": config.FFR_END,
    }


def test_the_stage_writes_t10_and_every_key_it_publishes(panels, tmp_path, monkeypatch):
    processed = tmp_path / "processed"
    processed.mkdir()
    write_panels(panels, processed)
    monkeypatch.setattr(config, "DATA_PROCESSED", processed)
    monkeypatch.setattr(config, "TABLES", tmp_path / "tables")

    reconcile.main()

    written = pl.read_csv(
        tmp_path / "tables" / "T10_alpha_reconciliation.csv", infer_schema_length=None
    )
    keys = json.loads((tmp_path / "tables" / "numbers.json").read_text())
    assert written.select("frequency", "sample", "calendar").unique().height == 12
    assert set(keys) == set(reconcile.scalars(written))
    assert all(k.startswith("reconcile_") for k in keys)
