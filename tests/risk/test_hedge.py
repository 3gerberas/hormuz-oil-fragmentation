"""Tests for the hedge stage (src.risk.hedge): T18, F7 and the `hedge_*` keys, THS-59.

The method is proved in `tests/core_lib/test_hedging.py`; these pin what the stage adds, on a
synthetic panel whose Shanghai return is a planted multiple of Brent's (`test_returns.panel`): that
the ratio is recovered in both windows, that roll gaps bias the unadjusted arm and not the one that
drops roll days, that the last rolling window is the post-break sample, that the seeds are this
table's own, and that every key the stage publishes is a `hedge_*` key read from the table.
"""

from __future__ import annotations

import numpy as np
import polars as pl
import pytest

import config
from core_lib import hedging
from src.cointegration import reconcile, rolling
from src.risk import hedge, returns
from tests.simulated import HEDGE_START, weekdays
from tests.simulated import daily_panels as panels_of
from tests.simulated import hedged_panel as panel
from tests.simulated import roll_table as t2

REPS = 49


def calendar():
    return weekdays(HEDGE_START, config.CUTOFF)


def row(table: pl.DataFrame, which: str, sample: str, arm: str = returns.DROPPED):
    return table.filter(
        (pl.col("hedge") == which)
        & (pl.col("sample") == sample)
        & (pl.col("arm") == arm)
    ).row(0, named=True)


@pytest.fixture(scope="module")
def planted():
    """No rolls: both arms are the same rows, and Brent's ratio is the planted 0.7."""
    return hedge.build(panels_of(panel(seed=3)), t2(), reps=REPS)


@pytest.fixture(scope="module")
def rolled():
    """Brent's price steps by 0.15 in logs on each of its roll days, the shape of a roll gap."""
    dates = calendar()
    days = dates[5::21]
    frame = panel(seed=4, jumps={"brent": days})
    return hedge.build(panels_of(frame), t2(brent=days), reps=REPS)


def test_the_table_has_a_row_for_each_hedge_arm_and_window_and_the_rolling_windows(
    planted,
):
    frame = reconcile.cell_rows(
        panels_of(panel(seed=3)), reconcile.DAILY, reconcile.FULL, reconcile.PRESERVED
    )
    n_post = len(rolling.windows(frame.height, rolling.width_of(frame)))
    n_year = len(rolling.windows(frame.height, hedge.year_width(frame)))
    for which in returns.HEDGES:
        for arm in returns.ARMS:
            cell = planted.filter((pl.col("hedge") == which) & (pl.col("arm") == arm))
            assert cell.filter(pl.col("sample") == returns.PRE).height == 1
            assert cell.filter(pl.col("sample") == returns.POST).height == 1
            assert cell.filter(pl.col("sample") == hedge.ROLLING).height == n_post
            assert cell.filter(pl.col("sample") == hedge.ROLLING_YEAR).height == n_year
    assert planted.height == len(returns.HEDGES) * len(returns.ARMS) * (
        2 + n_post + n_year
    )


def test_a_planted_ratio_is_recovered_before_and_after_the_closure(planted):
    for sample in (returns.PRE, returns.POST):
        r = row(planted, "Brent", sample)
        assert abs(r["ratio"] - 0.7) < 4 * r["se"], sample
        assert r["ratio_lo"] < 0.7 < r["ratio_hi"], sample
        assert r["he_lo"] <= r["effectiveness"] <= r["he_hi"], sample
        assert r["effectiveness"] == pytest.approx(
            1 - r["var_hedged"] / r["var_unhedged"], abs=1e-9
        )


def test_roll_gaps_bias_the_unadjusted_arm_and_not_the_one_that_drops_roll_days(rolled):
    """The step on a roll day inflates the variance of the hedge return and not its covariance with
    Shanghai's, so the unadjusted ratio is pulled towards zero (knowledge base F5, trap 1). Guards the
    drop: if roll rows were kept in the headline arm, its ratio would be the biased one."""
    for sample in (returns.PRE, returns.POST):
        kept = row(rolled, "Brent", sample, returns.UNADJUSTED)
        dropped = row(rolled, "Brent", sample, returns.DROPPED)
        assert abs(dropped["ratio"] - 0.7) < 4 * dropped["se"], sample
        assert kept["ratio"] < 0.5, sample
        assert dropped["dropped_rolls"] > 0
        assert kept["dropped_rolls"] == 0
        assert kept["nobs"] == dropped["nobs"] + dropped["dropped_rolls"]


def test_the_last_rolling_window_is_the_post_break_sample(planted):
    """The window is as long as the sample after the closure (`rolling.width_of`), so its last
    estimate is the post-break row, as the last window of the rolling adjustment is the headline's."""
    for which in returns.HEDGES:
        post = row(planted, which, returns.POST)
        last = (
            planted.filter(
                (pl.col("hedge") == which)
                & (pl.col("sample") == hedge.ROLLING)
                & (pl.col("arm") == returns.DROPPED)
            )
            .sort("window")
            .row(-1, named=True)
        )
        assert last["after_break"] and not last["straddles_break"]
        assert last["nobs"] == post["nobs"]
        assert last["ratio"] == pytest.approx(post["ratio"], abs=1e-12)
        assert last["start"] == post["start"] and last["end"] == post["end"]


def test_the_pre_war_ratio_is_applied_to_the_post_break_rows(planted):
    """The out-of-sample effectiveness: the ratio a refiner would have carried into the closure."""
    frame = reconcile.cell_rows(
        panels_of(panel(seed=3)), reconcile.DAILY, reconcile.FULL, reconcile.PRESERVED
    )
    out = returns.returns(frame, t2(), "Brent")
    post = returns.sample(out, returns.DROPPED, returns.POST)
    pre = row(planted, "Brent", returns.PRE)
    expected = hedging.effectiveness(
        post["exposure"].to_numpy(), post["hedge"].to_numpy(), pre["ratio"]
    )
    assert row(planted, "Brent", returns.POST)["he_prewar_ratio"] == pytest.approx(
        expected, abs=1e-9
    )
    assert row(planted, "Brent", returns.PRE)["he_prewar_ratio"] is None


def test_the_seeds_are_this_tables_own_and_differ_by_row():
    """`SEED_TAG` 36: 17, 32, 34 and 35 are taken by other tables, so no stream is shared."""
    assert hedge.SEED_TAG == 36
    assert hedge.SEED_TAG != rolling.SEED_TAG
    seeds = {
        tuple(hedge.seed(which, arm, place))
        for which in returns.HEDGES
        for arm in returns.ARMS
        for place in range(5)
    }
    assert len(seeds) == len(returns.HEDGES) * len(returns.ARMS) * 5
    assert all(s[:2] == (config.SEED, 36) for s in seeds)


def test_the_build_is_reproducible(planted):
    again = hedge.build(panels_of(panel(seed=3)), t2(), reps=REPS)
    assert again.equals(planted)


def test_every_key_is_a_hedge_key_read_from_the_table(planted):
    keys = hedge.scalars(planted)
    assert keys and all(k.startswith("hedge_") for k in keys)
    pre = row(planted, "Brent", returns.PRE)
    post = row(planted, "WTI", returns.POST, returns.UNADJUSTED)
    assert keys["hedge_brent_pre_ratio"] == pre["ratio"]
    assert keys["hedge_brent_pre_he"] == pre["effectiveness"]
    assert keys["hedge_wti_post_he_unadj"] == post["effectiveness"]
    assert keys["hedge_window"] == rolling.width_of(
        reconcile.cell_rows(
            panels_of(panel(seed=3)),
            reconcile.DAILY,
            reconcile.FULL,
            reconcile.PRESERVED,
        )
    )
    assert keys["hedge_brent_he_diff"] == pytest.approx(
        pre["effectiveness"] - row(planted, "Brent", returns.POST)["effectiveness"]
    )
    assert keys["hedge_brent_he_diff_lo"] <= keys["hedge_brent_he_diff_hi"]
    assert 0 <= keys["hedge_brent_he_diff_share_le0"] <= 1
    for name in ("sc", "brent", "wti"):
        assert 0 < keys[f"hedge_di_he_{name}"] < 1


def test_the_figure_draws_both_hedges_and_both_kinds_of_window(planted):
    import matplotlib

    matplotlib.use("Agg")
    fig = hedge.figure_ratio(planted)
    assert len(fig.axes) == 2 * len(returns.HEDGES)
    import matplotlib.pyplot as plt

    plt.close(fig)


def test_the_effectiveness_difference_draws_are_pre_minus_post():
    """The interval of the fall in effectiveness is read from the pre-war draws minus the post-break
    ones, so a fall is positive. Guards the sign the hypothesis is stated in."""
    pre = np.array([0.5, 0.6, 0.7])
    post = np.array([0.1, 0.2, 0.3])
    out = hedge.difference(pre, post)
    assert out["share_le0"] == 0.0
    assert out["lo"] > 0


LONG_START = "2024-01-01"


@pytest.fixture(scope="module")
def longer():
    """A calendar long enough for several 52-week windows: 2024 to the cutoff, no rolls."""
    dates = weekdays(LONG_START, config.CUTOFF)
    return hedge.build(panels_of(panel(dates=dates, seed=5)), t2(), reps=REPS), dates


def year_rows(table: pl.DataFrame, which: str, arm: str = returns.DROPPED):
    return table.filter(
        (pl.col("hedge") == which)
        & (pl.col("arm") == arm)
        & (pl.col("sample") == hedge.ROLLING_YEAR)
    ).sort("window")


def test_a_year_is_52_weeks_of_rows_to_the_last_day():
    """On a weekday calendar the 364 days to the last row hold 260 rows, whatever the start. Guards
    the width: 365 days, 52 rows or the post-break length would each give another number."""
    frame = reconcile.cell_rows(
        panels_of(panel(seed=3)), reconcile.DAILY, reconcile.FULL, reconcile.PRESERVED
    )
    assert hedge.WEEKS == 52
    assert hedge.year_width(frame) == 260


def test_the_52_week_windows_are_laid_back_from_the_last_row_by_half_a_window(longer):
    table, dates = longer
    frame = reconcile.cell_rows(
        panels_of(panel(dates=dates, seed=5)),
        reconcile.DAILY,
        reconcile.FULL,
        reconcile.PRESERVED,
    )
    spans = rolling.windows(frame.height, 260)
    assert len(spans) >= 4
    for which in returns.HEDGES:
        for arm in returns.ARMS:
            cell = year_rows(table, which, arm)
            assert cell.height == len(spans)
            assert cell["end"][-1] == dates[-1]
            assert cell["end"].is_sorted()
            assert (cell["nobs"] == 259).all()


def test_the_last_52_week_window_is_the_regression_on_the_last_259_returns(longer):
    table, dates = longer
    frame = reconcile.cell_rows(
        panels_of(panel(dates=dates, seed=5)),
        reconcile.DAILY,
        reconcile.FULL,
        reconcile.PRESERVED,
    )
    out = returns.returns(frame, t2(), "Brent").tail(259)
    expected = hedging.hedge_regression(
        out["exposure"].to_numpy(), out["hedge"].to_numpy()
    )
    last = year_rows(table, "Brent").row(-1, named=True)
    assert last["ratio"] == pytest.approx(expected["ratio"], abs=1e-12)
    assert last["effectiveness"] == pytest.approx(expected["effectiveness"], abs=1e-12)
    assert last["straddles_break"] and not last["after_break"]


def test_the_52_week_windows_have_their_own_seeds_and_the_old_stream_is_unchanged():
    """The post-break-length windows keep the seeds of D-073, so T18's earlier rows do not move;
    the 52-week windows add a kind to the seed, so no stream is shared with them."""
    assert hedge.seed("Brent", returns.DROPPED, 3) == [config.SEED, 36, 0, 0, 3]
    old = {
        tuple(hedge.seed(which, arm, 2 + i))
        for which in returns.HEDGES
        for arm in returns.ARMS
        for i in range(30)
    }
    new = {
        tuple(hedge.seed(which, arm, 2 + i, hedge.YEAR))
        for which in returns.HEDGES
        for arm in returns.ARMS
        for i in range(30)
    }
    assert len(new) == len(old) == 2 * 2 * 30
    assert not old & new


def test_the_52_week_keys_are_read_from_the_table(longer):
    table, _ = longer
    keys = hedge.scalars(table)
    brent = year_rows(table, "Brent")
    wti = year_rows(table, "WTI", returns.UNADJUSTED)
    assert keys["hedge_brent_year_ratio_min"] == brent["ratio"].min()
    assert keys["hedge_brent_year_ratio_max"] == brent["ratio"].max()
    assert keys["hedge_brent_year_last_ratio"] == brent["ratio"][-1]
    assert keys["hedge_brent_year_last_he"] == brent["effectiveness"][-1]
    assert keys["hedge_wti_year_last_ratio_unadj"] == wti["ratio"][-1]
    assert keys["hedge_year_windows"] == brent.height
    assert keys["hedge_year_window"] == 260
    assert all(k.startswith("hedge_") for k in keys)


def test_each_family_of_rolling_window_draws_from_the_stream_of_its_own_seed(longer):
    """Rebuilds the interval of the last window of each kind from the seed the table names for it, so
    the stream each kind uses is pinned: the 52-week windows must not reuse the post-break-length
    ones, and the post-break-length ones keep the stream of D-073."""
    table, dates = longer
    frame = reconcile.cell_rows(
        panels_of(panel(dates=dates, seed=5)),
        reconcile.DAILY,
        reconcile.FULL,
        reconcile.PRESERVED,
    )
    out = returns.returns(frame, t2(), "Brent")
    for sample, kind, width in (
        (hedge.ROLLING, 0, rolling.width_of(frame)),
        (hedge.ROLLING_YEAR, hedge.YEAR, hedge.year_width(frame)),
    ):
        spans = rolling.windows(frame.height, width)
        a, b = spans[-1]
        inside = out.filter((pl.col("index") > a) & (pl.col("index") < b))
        draws = hedging.bootstrap_hedge(
            inside["exposure"].to_numpy(),
            inside["hedge"].to_numpy(),
            config.BLOCK,
            REPS,
            np.random.default_rng(
                hedge.seed("Brent", returns.DROPPED, 2 + len(spans) - 1, kind)
            ),
        )
        row = table.filter(
            (pl.col("hedge") == "Brent")
            & (pl.col("arm") == returns.DROPPED)
            & (pl.col("sample") == sample)
            & (pl.col("window") == len(spans) - 1)
        ).row(0, named=True)
        lo, hi = hedge.band(draws["ratio"])
        assert row["ratio_lo"] == pytest.approx(lo, rel=1e-9), sample
        assert row["ratio_hi"] == pytest.approx(hi, rel=1e-9), sample


def test_the_figure_puts_each_kind_of_window_in_its_own_column(planted):
    """The left column plots the windows as long as the post-break sample and the right the 52-week
    ones, each with as many points as the table has windows of that kind."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = hedge.figure_ratio(planted)
    first = planted.filter(
        (pl.col("hedge") == "Brent") & (pl.col("arm") == returns.DROPPED)
    )
    counts = {
        sample: first.filter(pl.col("sample") == sample).height
        for sample in (hedge.ROLLING, hedge.ROLLING_YEAR)
    }
    left, right = fig.axes[0], fig.axes[1]
    assert "post-break length" in left.get_title()
    assert "52 weeks" in right.get_title()
    assert len(left.lines[0].get_xdata()) == counts[hedge.ROLLING]
    assert len(right.lines[0].get_xdata()) == counts[hedge.ROLLING_YEAR]
    plt.close(fig)
