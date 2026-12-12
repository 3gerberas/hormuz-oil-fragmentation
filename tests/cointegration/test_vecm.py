"""Tests for the error-correction stage (src.cointegration.vecm), THS-35 / REP-03.

No test here reads `data/processed/`, which is gitignored:
the structure is checked on a synthetic panel written to a temporary directory.
The method is proved on simulated data in `test_cointegration.py`; these pin what
the stage adds: that the planted answer comes through the grid, that the
published values sit on the headline rows only, that the rank column agrees with
the rank stage, and that each count the thesis quotes means what its key says.
"""

from __future__ import annotations

import json

import numpy as np
import polars as pl
import pytest
from scipy.stats import chi2, norm

import config
from src.cointegration import johansen, vecm
from tests.simulated import N_WEEKS, adjusting_system, as_panel

LEVELS, LOGS, FULL, TRAINING = (
    johansen.LEVELS,
    johansen.LOGS,
    johansen.FULL,
    johansen.TRAINING,
)
BRENT, SHANGHAI, WTI = (vecm.LABELS[c] for c in johansen.SERIES)


def planted_panel() -> pl.DataFrame:
    """Brent and SC share a relation they both adjust to (alpha -0.3 and 0.2);
    WTI is a random walk that does not adjust: weakly exogenous."""
    rng = np.random.default_rng(config.SEED)
    return as_panel(adjusting_system(rng, N_WEEKS))


def build_from(panel: pl.DataFrame, folder):
    mp = pytest.MonkeyPatch()
    panel.write_parquet(folder / johansen.PANEL)
    mp.setattr(config, "DATA_PROCESSED", folder)
    try:
        return vecm.build()
    finally:
        mp.undo()


@pytest.fixture(scope="module")
def panel() -> pl.DataFrame:
    return planted_panel()


@pytest.fixture(scope="module")
def table(panel, tmp_path_factory) -> pl.DataFrame:
    return build_from(panel, tmp_path_factory.mktemp("processed"))


def test_t9_has_every_series_in_every_cell_in_the_order_of_the_panel(table):
    cells = table.select("transform", "window", "k_ar_diff").unique()
    assert table.height == cells.height * 3
    assert set(johansen.LAGS) <= set(cells["k_ar_diff"])
    for _, cell in table.group_by(["transform", "window", "k_ar_diff"]):
        assert cell["series"].to_list() == [BRENT, SHANGHAI, WTI]


def test_t9_runs_the_orders_the_criteria_select_as_the_rank_stage_does(
    panel, tmp_path, monkeypatch
):
    """On these walks both criteria pick no lagged difference, so with the fixed
    orders reduced to one and two, order zero is run only because they picked it.
    The cells are the rank stage's: a table that left one out would report the
    published pattern from a subset."""
    monkeypatch.setattr(johansen, "LAGS", (1, 2))
    table = build_from(panel, tmp_path)

    for (transform, window), group in table.group_by(["transform", "window"]):
        y = johansen.TRANSFORMS[transform](
            johansen.window_rows(panel, window).select(johansen.SERIES).to_numpy()
        )
        expected = johansen.orders(johansen.lag_rows(transform, window, y))
        assert set(group["k_ar_diff"]) == set(expected)
        assert 0 in set(group["k_ar_diff"])


def test_the_planted_adjustment_comes_through_the_levels_cells(table):
    """WTI is planted weakly exogenous and the other two adjust: on dollar prices
    the LR test keeps the first and rejects the others, with the right signs."""
    for _, cell in table.filter(pl.col("transform") == LEVELS).group_by(
        ["window", "k_ar_diff"]
    ):
        by = {r["series"]: r for r in cell.iter_rows(named=True)}
        assert by[WTI]["lr_p"] > 0.05
        assert by[BRENT]["lr_p"] < 0.05 and by[BRENT]["alpha"] < 0
        assert by[SHANGHAI]["lr_p"] < 0.05 and by[SHANGHAI]["alpha"] > 0


def test_the_published_values_sit_on_the_headline_rows_only(table):
    headline = table.filter(pl.col("headline"))
    assert headline.height == 2 * 3
    assert set(headline["transform"]) == {LEVELS}
    assert set(headline["k_ar_diff"]) == {johansen.HEADLINE_LAGS}
    assert headline["ffr_alpha"].null_count() == 0
    others = table.filter(~pl.col("headline"))
    for column in (
        "ffr_alpha",
        "ffr_alpha_se",
        "ffr_beta",
        "ffr_sum_beta",
        "ffr_constant",
    ):
        assert others[column].null_count() == others.height
    first = headline.filter(pl.col("window") == FULL)
    assert first["ffr_alpha"].to_list() == list(vecm.FFR_ALPHA)
    assert first["ffr_alpha_se"].to_list() == list(vecm.FFR_ALPHA_SE)
    assert first["ffr_beta"].to_list() == list(vecm.FFR_BETA)
    assert first["ffr_constant"].unique().to_list() == [vecm.FFR_CONSTANT]


def test_the_rank_column_is_the_rank_stages_rank_for_the_same_cell(table, panel):
    y = panel.select(johansen.SERIES).to_numpy()
    for k in johansen.LAGS:
        want = johansen.trace_rows(LEVELS, FULL, y, (k,))[0]["rank"]
        got = table.filter(
            (pl.col("transform") == LEVELS)
            & (pl.col("window") == FULL)
            & (pl.col("k_ar_diff") == k)
        )["johansen_rank"]
        assert set(got) == {want}


def test_the_rank_column_takes_its_lag_order_from_the_cell(panel, monkeypatch):
    """A stand-in trace test whose rank is the lag order it was given, so a rank
    read at the wrong order shows. The planted panel cannot show it: its rank is
    the same at every order."""

    def fake_trace(y, k):
        return {
            "trace": np.array([1000.0] * k + [0.0] * (3 - k)),
            "trace_cv": np.full((3, 3), 10.0),
        }

    monkeypatch.setattr(vecm.cointegration, "johansen_trace", fake_trace)
    y = panel.select(johansen.SERIES).to_numpy()
    for k in johansen.LAGS:
        rows = vecm.rows_for(LEVELS, FULL, y, k)
        assert {r["johansen_rank"] for r in rows} == {k}


def test_each_cells_summary_columns_follow_from_its_own_beta(table, panel):
    """`sum_beta` is the sum of the cell's betas and the spread constant is minus
    the mean of the spread they define, the convention the module states."""
    y = panel.select(johansen.SERIES).to_numpy()
    cell = table.filter(
        (pl.col("transform") == LEVELS)
        & (pl.col("window") == FULL)
        & (pl.col("k_ar_diff") == 2)
    )
    beta = cell["beta"].to_numpy()
    np.testing.assert_allclose(cell["sum_beta"].to_numpy(), beta.sum())
    assert cell["spread_constant"].unique().item() == pytest.approx(-(y @ beta).mean())
    assert cell["beta"][0] == 1.0 and cell["beta_se"][0] == 0.0


def test_the_two_tests_of_alpha_equal_zero_are_each_the_distribution_they_claim(table):
    for row in table.iter_rows(named=True):
        assert row["lr"] >= 0
        assert row["lr_p"] == pytest.approx(chi2.sf(row["lr"], 1))
        assert row["alpha_p"] == pytest.approx(
            2 * norm.sf(abs(row["alpha_t"])), rel=1e-6, abs=1e-12
        )


def test_the_stage_writes_t9_and_every_key_it_publishes(panel, tmp_path, monkeypatch):
    processed = tmp_path / "processed"
    processed.mkdir()
    panel.write_parquet(processed / johansen.PANEL)
    monkeypatch.setattr(config, "DATA_PROCESSED", processed)
    monkeypatch.setattr(config, "TABLES", tmp_path / "tables")

    vecm.main()

    written = pl.read_csv(
        tmp_path / "tables" / "T09_vecm_replication.csv", infer_schema_length=None
    )
    keys = json.loads((tmp_path / "tables" / "numbers.json").read_text())
    assert (
        written.height
        == written.select("transform", "window", "k_ar_diff").unique().height * 3
    )
    assert set(keys) == set(vecm.scalars(written))
    assert all(k.startswith("vecm_") for k in keys)


def hand_row(transform, window, k, series, **extra):
    """One T9 row carrying only the columns `gate_cells` and `scalars` read."""
    return {
        "transform": transform,
        "window": window,
        "k_ar_diff": k,
        "series": series,
        "alpha": 0.01,
        "alpha_se": 0.1,
        "alpha_p": 0.5,
        "lr": 0.1,
        "beta": -0.5,
        "sum_beta": 0.0,
        "spread_constant": 0.0,
    } | extra


@pytest.fixture
def hand_built_table():
    """Thirty-six rows whose every count is known by construction.

    Among the six USD-levels cells, alpha for Shanghai is inside the gate band
    and significant in three (the zero-lag cells are not significant, 0.9 is
    outside the band in the one-lag full-window cell) and Brent is significant
    in one, so those counts differ from the number of cells. Among the six
    logarithm cells Brent and WTI are significant in none, so that count is six;
    one has Shanghai significant, and it must not be counted among the dollar
    cells.
    """
    rows = []
    for transform in (LEVELS, LOGS):
        for window in (FULL, TRAINING):
            for k in johansen.LAGS:
                rows += [
                    hand_row(transform, window, k, s) for s in (BRENT, SHANGHAI, WTI)
                ]

    def put(transform, window, k, series, **values):
        for i, r in enumerate(rows):
            if (r["transform"], r["window"], r["k_ar_diff"], r["series"]) == (
                transform,
                window,
                k,
                series,
            ):
                rows[i] = r | values

    put(LEVELS, FULL, 1, SHANGHAI, alpha=0.9, alpha_p=0.0001)
    put(
        LEVELS,
        FULL,
        2,
        SHANGHAI,
        alpha=0.42,
        alpha_se=0.11,
        alpha_p=0.001,
        lr=10.0,
        beta=-0.68,
    )
    put(
        LEVELS, FULL, 2, BRENT, alpha=0.06, alpha_se=0.12, alpha_p=0.6, lr=0.4, beta=1.0
    )
    put(
        LEVELS, FULL, 2, WTI, alpha=0.08, alpha_se=0.13, alpha_p=0.5, lr=0.3, beta=-0.35
    )
    for series in (BRENT, SHANGHAI, WTI):
        put(LEVELS, FULL, 2, series, sum_beta=-0.03, spread_constant=-0.75)
    put(LEVELS, TRAINING, 1, SHANGHAI, alpha=0.3, alpha_p=0.04)
    put(LEVELS, TRAINING, 1, BRENT, alpha_p=0.03)
    put(
        LEVELS,
        TRAINING,
        2,
        SHANGHAI,
        alpha=0.4,
        alpha_se=0.12,
        alpha_p=0.0003,
        lr=10.1,
        beta=-0.72,
    )
    put(
        LEVELS,
        TRAINING,
        2,
        BRENT,
        alpha=0.09,
        alpha_se=0.15,
        alpha_p=0.5,
        lr=0.33,
        beta=1.0,
    )
    put(
        LEVELS,
        TRAINING,
        2,
        WTI,
        alpha=0.07,
        alpha_se=0.14,
        alpha_p=0.6,
        lr=0.27,
        beta=-0.32,
    )
    for series in (BRENT, SHANGHAI, WTI):
        put(LEVELS, TRAINING, 2, series, sum_beta=-0.04, spread_constant=-0.2)
    put(LOGS, FULL, 2, SHANGHAI, alpha=0.4, alpha_p=0.0001)
    return pl.DataFrame(rows)


def test_the_gate_counts_are_over_the_levels_cells_and_mean_what_they_say(
    hand_built_table,
):
    assert vecm.gate_cells(hand_built_table) == (3, 5)
    assert vecm.log_cells(hand_built_table) == (6, 1, 6)


def test_each_published_count_means_what_its_key_says(hand_built_table):
    got = vecm.scalars(hand_built_table)

    assert got == {
        "vecm_specs": 12,
        "vecm_levels_specs": 6,
        "vecm_logs_specs": 6,
        "vecm_lr_cv5": pytest.approx(3.8415, abs=1e-4),
        "vecm_gate_alpha_lo": pytest.approx(0.177),
        "vecm_gate_alpha_hi": pytest.approx(0.661),
        # The published adjustment coefficients, their standard errors, betas,
        # sum of betas and spread constant.
        "vecm_ffr_alpha_brent": 0.059,
        "vecm_ffr_alpha_sc": 0.419,
        "vecm_ffr_alpha_wti": 0.063,
        "vecm_ffr_se_brent": 0.151,
        "vecm_ffr_se_sc": 0.121,
        "vecm_ffr_se_wti": 0.149,
        "vecm_ffr_beta_sc": -0.6982,
        "vecm_ffr_beta_wti": -0.3402,
        "vecm_ffr_sum_beta": pytest.approx(1 - 0.6982 - 0.3402),
        "vecm_ffr_constant": 0.4322,
        # USD-levels cells with Shanghai in the band and significant, and with
        # neither Brent nor WTI significant.
        "vecm_sc_cells": 3,
        "vecm_others_cells": 5,
        # Logarithm cells: one with Shanghai significant, six with the others not.
        "vecm_logs_sc_cells": 1,
        "vecm_logs_others_cells": 6,
        # The headline cell (USD levels, two lagged differences), per window.
        "vecm_alpha_brent_full": 0.06,
        "vecm_se_brent_full": 0.12,
        "vecm_lr_brent_full": 0.4,
        "vecm_alpha_sc_full": 0.42,
        "vecm_se_sc_full": 0.11,
        "vecm_lr_sc_full": 10.0,
        "vecm_alpha_wti_full": 0.08,
        "vecm_se_wti_full": 0.13,
        "vecm_lr_wti_full": 0.3,
        "vecm_beta_sc_full": -0.68,
        "vecm_beta_wti_full": -0.35,
        "vecm_sum_beta_full": -0.03,
        "vecm_constant_full": -0.75,
        "vecm_alpha_brent_train": 0.09,
        "vecm_se_brent_train": 0.15,
        "vecm_lr_brent_train": 0.33,
        "vecm_alpha_sc_train": 0.4,
        "vecm_se_sc_train": 0.12,
        "vecm_lr_sc_train": 10.1,
        "vecm_alpha_wti_train": 0.07,
        "vecm_se_wti_train": 0.14,
        "vecm_lr_wti_train": 0.27,
        "vecm_beta_sc_train": -0.72,
        "vecm_beta_wti_train": -0.32,
        "vecm_sum_beta_train": -0.04,
        "vecm_constant_train": -0.2,
    }
