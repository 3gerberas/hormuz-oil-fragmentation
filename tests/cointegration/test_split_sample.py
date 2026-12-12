"""Tests for the split-sample Johansen (src.cointegration.split_sample), THS-50 / CORE-02.

No test here reads `data/processed/`, which is gitignored: the
panels are synthetic, run to the cutoff, and written to a temporary directory. The
trace test is proved in `test_johansen.py` and the pre-war window in `test_prewar.py`;
these pin what the stage adds: that the two windows split at `config.BREAK` and do not
overlap, that the post-break window is one calendar and every row of it is labelled
descriptive, that the Reinsel-Ahn columns are the raw statistic times
`(T - N p) / T`, that the pre-war rows are the ones `prewar` reports, that a shift after
the closure moves no pre-war row, and that a thin order is flagged and kept.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from core_lib import cointegration
from src.cointegration import johansen, prewar, reconcile, split_sample
from tests import simulated
from tests.simulated import planted_panels

BREAK = dt.date.fromisoformat(config.BREAK)
PREWAR_END = dt.date.fromisoformat(config.PREWAR_END)
CUTOFF = dt.date.fromisoformat(config.CUTOFF)
DAILY, WEEKLY = reconcile.DAILY, reconcile.WEEKLY
PRESERVED, TRIMMED = reconcile.PRESERVED, reconcile.TRIMMED
PRE, POST = split_sample.PRE, split_sample.POST


def build_from(panels: dict[str, pl.DataFrame], folder) -> pl.DataFrame:
    return simulated.build_from(split_sample.build, panels, folder)


def keyed(panels: dict[str, pl.DataFrame]) -> dict:
    return simulated.keyed(panels, reconcile.PANELS)


@pytest.fixture(scope="module")
def panels() -> dict[str, pl.DataFrame]:
    return planted_panels(end=config.CUTOFF)


@pytest.fixture(scope="module")
def table(panels, tmp_path_factory) -> pl.DataFrame:
    return build_from(panels, tmp_path_factory.mktemp("processed"))


def first_null(table: pl.DataFrame, currency: str = "USD", **equals) -> pl.DataFrame:
    """One row per estimated specification of one currency: the rows of the first null."""
    rows = table.filter(
        (pl.col("null") == johansen.NULLS[0]) & (pl.col("currency") == currency)
    )
    for column, value in equals.items():
        rows = rows.filter(pl.col(column) == value)
    return rows


def test_the_windows_split_at_the_closure_and_do_not_overlap(panels):
    ours = panels["panel_daily.parquet"]
    complete = ours.filter(pl.col("complete"))
    pre = split_sample.window_rows(keyed(panels), DAILY, PRE, PRESERVED)
    post = split_sample.window_rows(keyed(panels), DAILY, POST, PRESERVED)
    assert pre["date"].to_list() == (
        complete.filter(pl.col("date") <= PREWAR_END)["date"].to_list()
    )
    assert post["date"].to_list() == (
        complete.filter(pl.col("date") >= BREAK)["date"].to_list()
    )
    assert pre["date"].max() < post["date"].min()
    assert post["date"].max() <= CUTOFF


def test_the_first_post_break_row_is_the_first_complete_row_from_the_break(panels):
    """Mondays: the weekly post window opens on the first complete Monday on or after
    2 March, which is 2 March itself when that row is complete."""
    weekly = panels["panel_weekly.parquet"].filter(pl.col("complete"))
    post = split_sample.window_rows(keyed(panels), WEEKLY, POST, PRESERVED)
    assert post["date"].min() == weekly.filter(pl.col("date") >= BREAK)["date"].min()
    assert post["date"].min() >= BREAK


def test_the_post_break_window_has_one_calendar_and_the_pre_war_window_two():
    cells = split_sample.cells()
    assert {c for f, w, c in cells if w == POST} == {PRESERVED}
    assert {c for f, w, c in cells if w == PRE} == {PRESERVED, TRIMMED}
    assert len(cells) == 6


def test_every_post_break_row_is_descriptive_and_no_pre_war_row_is(table):
    assert table.filter(pl.col("window") == POST)["descriptive"].all()
    assert not table.filter(pl.col("window") == PRE)["descriptive"].any()


def test_the_corrected_trace_is_the_raw_trace_times_the_reinsel_ahn_factor(table):
    n = len(johansen.SERIES)
    for row in table.iter_rows(named=True):
        raw = row["trace"]
        assert row["trace_ra"] == pytest.approx(
            raw * (row["nobs"] - n * (row["k_ar_diff"] + 1)) / row["nobs"]
        )
        assert row["trace_ra_hr"] == pytest.approx(
            raw * (row["nobs"] - n * row["k_ar_diff"]) / row["nobs"]
        )


def test_a_row_is_the_johansen_trace_of_its_own_window(panels, table):
    for frequency in (DAILY, WEEKLY):
        frame = split_sample.window_rows(keyed(panels), frequency, POST, PRESERVED)
        y = frame.select(johansen.SERIES).to_numpy()
        rows = first_null(
            table,
            window=POST,
            frequency=frequency,
            transform=johansen.LEVELS,
            k_ar_diff=2,
        )
        assert rows.height == 1
        want = cointegration.johansen_trace(y, 2)
        assert rows["trace"][0] == pytest.approx(want["trace"][0])
        assert rows["nobs"][0] == len(y)


def test_the_pre_war_rows_are_the_ones_prewar_reports(panels, table, tmp_path):
    """The same cell, order and null in T22 and T14 give the same rank, so T14's pre
    half is the baseline the post half is compared with and not a third estimate."""
    simulated.write_panels(panels, tmp_path)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", tmp_path)
        t22 = prewar.build()
    t22 = t22.filter(pl.col("series") == prewar.SC).filter(
        pl.col("transform") == johansen.LEVELS
    )
    mine = first_null(table, window=PRE, transform=johansen.LEVELS)
    assert mine.height == t22.height
    keys = ["frequency", "calendar", "k_ar_diff"]
    joined = mine.join(t22, on=keys, suffix="_t22")
    assert joined.height == mine.height
    assert (joined["rank"] == joined["johansen_rank"]).all()
    assert (joined["rank_ra"] == joined["rank_ra_t22"]).all()
    assert (joined["rank_ra_hr"] == joined["rank_ra_hr_t22"]).all()


def test_every_cell_runs_in_both_currencies_on_the_same_rows_and_names_its_currency(
    table,
):
    """The CNY system is T14 again with Shanghai in yuan: the same cells, specifications and
    rows, and a `CNY levels` label where USD has `USD levels`. A CNY row labelled `USD levels`
    would read as the USD result."""
    assert set(table["currency"]) == set(split_sample.CURRENCIES) == {"USD", "CNY"}
    cell = ["frequency", "calendar", "window", "k_ar_diff", "null", "nobs"]
    usd = table.filter(pl.col("currency") == "USD")
    cny = table.filter(pl.col("currency") == "CNY")
    assert usd.height == cny.height
    assert usd.select(cell).equals(cny.select(cell))
    assert set(usd["transform"]) == {"USD levels", "Log levels"}
    assert set(cny["transform"]) == {"CNY levels", "Log levels"}


def test_the_yuan_trace_is_the_dollar_trace_of_a_price_in_other_units(panels, table):
    """The planted `sc_cny` is `sc_usd` times a constant, and the trace statistic of the levels
    VAR does not depend on the units of a series, so the two currencies must give the same
    statistic in every row. A CNY arm that read `sc_usd` would also pass this, so the next
    test is the one that separates them."""
    fx = (
        panels["panel_daily.parquet"]
        .select((pl.col("sc_cny") / pl.col("sc_usd")).mean())
        .item()
    )
    assert fx == pytest.approx(7)
    keys = ["frequency", "calendar", "window", "transform", "k_ar_diff"]

    def aligned(currency: str) -> pl.DataFrame:
        rows = first_null(table, currency)
        return rows.with_columns(pl.col("transform").str.replace(currency, "USD")).sort(
            keys
        )

    usd, cny = aligned("USD"), aligned("CNY")
    assert usd.height == cny.height
    for column in ("trace", "trace_ra", "max_eig", "rank", "thin"):
        assert cny[column].to_list() == pytest.approx(usd[column].to_list()), column


def test_each_currency_reads_its_own_column(panels, table, tmp_path):
    """A trend from 2 March on, in `sc_cny` only: the CNY post-break rows must move, and the
    CNY pre-war rows and every USD row must not. A CNY arm that read `sc_usd`, or a USD
    arm that read `sc_cny`, fails one half of this."""
    days = (pl.col("date") - pl.lit(BREAK)).dt.total_days()
    shifted = {
        name: frame.with_columns(
            pl.when(pl.col("date") >= BREAK)
            .then(pl.col("sc_cny") + days * 0.7)
            .otherwise(pl.col("sc_cny"))
            .alias("sc_cny")
        )
        for name, frame in panels.items()
    }
    other = build_from(shifted, tmp_path)
    for currency in split_sample.CURRENCIES:
        for window in (PRE, POST):
            a = first_null(table, currency, window=window)["trace"].to_numpy()
            b = first_null(other, currency, window=window)["trace"].to_numpy()
            unchanged = a.shape == b.shape and np.allclose(a, b)
            assert unchanged is not (currency == "CNY" and window == POST), (
                currency,
                window,
            )


def test_a_trend_after_the_closure_moves_no_pre_war_row_and_does_move_the_post_rows(
    panels, table, tmp_path
):
    """A different trend in each series from 2 March on: a window that leaked across
    that date would move the pre-war statistics, and one that ignored it would leave the
    post-break ones. A constant would not do: the unrestricted constant absorbs it."""
    days = (pl.col("date") - pl.lit(BREAK)).dt.total_days()
    shifted = {
        name: frame.with_columns(
            pl.when(pl.col("date") >= BREAK)
            .then(pl.col(col) + days * slope)
            .otherwise(pl.col(col))
            .alias(col)
            for col, slope in (("brent", 0.05), ("wti", -0.02), ("sc_usd", 0.1))
        )
        for name, frame in panels.items()
    }
    other = build_from(shifted, tmp_path)
    for window in (PRE, POST):
        a = first_null(table, window=window)["trace"].to_numpy()
        b = first_null(other, window=window)["trace"].to_numpy()
        unchanged = a.shape == b.shape and np.allclose(a, b)
        assert unchanged is (window == PRE), window


def test_a_logarithm_is_taken_only_where_every_price_is_positive(table):
    logs = table.filter(pl.col("transform") == johansen.LOGS)
    cells = logs.select("window", "calendar").unique().rows()
    assert (PRE, PRESERVED) not in cells
    assert {(PRE, TRIMMED), (POST, PRESERVED)} <= set(cells)


@pytest.mark.parametrize(
    ("k_ar_diff", "t_eff", "thin"),
    [
        (5, 23, True),
        (2, 26, False),
        (2, 13, True),
        (2, 14, False),
        (0, 1, True),
        (0, 2, False),
    ],
)
def test_an_order_is_thin_when_its_regressors_pass_half_the_rows(
    k_ar_diff, t_eff, thin
):
    """Three lagged differences a lag and a constant: seven regressors at two lags,
    which half of 14 rows does not exceed and half of 13 does. The constant alone, at no
    lags, is one regressor, which half of two rows does not exceed."""
    assert split_sample.is_thin(k_ar_diff, t_eff) is thin


def test_a_thin_row_is_flagged_and_kept(table):
    flagged = table["thin"].to_list()
    assert flagged == [
        split_sample.is_thin(k, t)
        for k, t in zip(table["k_ar_diff"], table["t_eff"], strict=True)
    ]
    weekly_post = first_null(table, window=POST, frequency=WEEKLY)
    assert weekly_post.height == weekly_post.select("transform", "k_ar_diff").n_unique()
    assert weekly_post["k_ar_diff"].max() >= 2


def test_every_order_the_criteria_pick_is_run_beside_the_fixed_ones(panels, table):
    """The search is to `johansen.MAXLAGS`, so the order SIC or AIC picks in a short
    sample is reported even when it is thin, beside orders 0, 1 and 2."""
    for frequency in (DAILY, WEEKLY):
        frame = split_sample.window_rows(keyed(panels), frequency, POST, PRESERVED)
        y = frame.select(johansen.SERIES).to_numpy()
        picked = johansen.orders(johansen.lag_rows(johansen.LEVELS, POST, y))
        want = {k for k in picked if split_sample.is_estimable(k, len(y) - 1 - k)}
        rows = first_null(
            table, window=POST, frequency=frequency, transform=johansen.LEVELS
        )
        assert set(rows["k_ar_diff"]) == want
        assert {0, 1, 2} <= want


def test_the_yuan_scalars_are_the_dollar_keys_with_cny_before_the_frequency(table):
    """24 keys for USD, as before the CNY arm, and the same 24 for CNY under `cny_<frequency>`;
    each CNY key is that of the CNY headline row."""
    got = split_sample.scalars(table)
    usd = {k for k in got if "cny" not in k}
    cny = {k for k in got if "cny" in k}
    assert len(usd) == len(cny) == 24
    assert cny == {
        k.replace("daily", "cny_daily").replace("weekly", "cny_weekly") for k in usd
    }
    head = first_null(
        table,
        "CNY",
        window=POST,
        frequency=DAILY,
        calendar=PRESERVED,
        transform="CNY levels",
        k_ar_diff=johansen.HEADLINE_LAGS,
    )
    assert head.height == 1
    assert got["split_n_post_cny_daily"] == head["nobs"][0]
    assert got["split_rank_post_cny_daily"] == head["rank"][0]


def test_the_scalars_say_what_their_keys_say(table):
    got = split_sample.scalars(table)
    for window, tag in ((PRE, "pre"), (POST, "post")):
        for frequency in (DAILY, WEEKLY):
            suffix = f"{tag}_{frequency.lower()}"
            head = first_null(
                table,
                window=window,
                frequency=frequency,
                calendar=PRESERVED,
                transform=johansen.LEVELS,
                k_ar_diff=johansen.HEADLINE_LAGS,
            )
            assert head.height == 1
            assert got[f"split_n_{suffix}"] == head["nobs"][0]
            for column in ("rank", "rank_ra", "rank_ra_hr"):
                assert got[f"split_{column}_{suffix}"] == head[column][0]
            part = first_null(table, window=window, frequency=frequency)
            assert got[f"split_specs_{suffix}"] == part.height
            assert got[f"split_thin_{suffix}"] == int(part["thin"].sum())


@pytest.mark.parametrize(
    ("k_ar_diff", "t_eff", "estimable"),
    [
        (5, 23, True),
        (6, 21, False),
        (2, 11, True),
        (2, 10, False),
        (0, 5, True),
        (0, 4, False),
    ],
)
def test_an_order_the_weak_exogeneity_test_cannot_run_is_not_estimable(
    k_ar_diff, t_eff, estimable
):
    """Three series: `3 k + 2` regressors leave `t_eff - 3 k - 2` rows, which must reach 3.
    Six lagged differences on a 28-row window (21 rows used) once crashed the weekly
    post-break cell of a planted system with a singular matrix; five on 29 rows is the real one."""
    assert split_sample.is_estimable(k_ar_diff, t_eff) is estimable


def test_no_specification_is_one_the_weak_exogeneity_test_cannot_run(panels):
    for frequency, window, calendar in split_sample.cells():
        frame = split_sample.window_rows(keyed(panels), frequency, window, calendar)
        for _, y, k, _ in split_sample.specifications(window, frame):
            assert split_sample.is_estimable(k, len(y) - 1 - k)
            cointegration.lr_weak_exogeneity(y, k, 0)
