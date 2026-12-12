"""Tests for the value-at-risk stage (src.risk.var): T19 and the `var_*` keys, THS-60.

The method is proved in `tests/core_lib/test_coverage.py`; these pin what the stage adds, on the
synthetic panel of `test_hedge` whose Shanghai return is a planted 0.7 of Brent's plus noise of 0.01:
that the hedged return is the exposure minus the pre-war ratio of the same arm times the hedge's, in
both windows and both arms, that its VaR is the planted noise's and well below the unhedged one, that
a dollar loss is the return loss times one reference price, that the seeds are this table's own, and
that every key the stage publishes is a `var_*` key read from the table.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from core_lib import coverage, hedging
from src.risk import hedge, returns, var
from tests.simulated import HEDGE_START, weekdays
from tests.simulated import daily_panels as panels_of
from tests.simulated import hedged_panel as panel
from tests.simulated import roll_table as t2

REPS = 49


def row(
    table: pl.DataFrame,
    which: str,
    sample: str,
    position: str,
    level: int,
    arm: str = returns.DROPPED,
    side: str = returns.SIDES[0],
) -> dict:
    return table.filter(
        (pl.col("side") == side)
        & (pl.col("hedge") == which)
        & (pl.col("sample") == sample)
        & (pl.col("position") == position)
        & (pl.col("level") == level)
        & (pl.col("arm") == arm)
    ).row(0, named=True)


@pytest.fixture(scope="module")
def planted():
    return var.build(panels_of(panel(seed=3)), t2(), reps=REPS)


def window_returns(
    which: str, arm: str, sample: str, frame: pl.DataFrame | None = None, **rolls
) -> pl.DataFrame:
    """The returns of one window as the stage reads them, from the planted panel or `frame`, with
    the roll days `rolls` (Brent's, as `roll_table` takes them)."""
    frame = panel(seed=3) if frame is None else frame
    rows = returns.returns(returns.panel_rows(panels_of(frame)), t2(**rolls), which)
    return returns.sample(rows, arm, sample)


def pre_war_ratio(which: str, arm: str, **kwargs) -> float:
    pre = window_returns(which, arm, returns.PRE, **kwargs)
    return hedging.hedge_regression(
        pre["exposure"].to_numpy(), pre["hedge"].to_numpy()
    )["ratio"]


def hedged_return(which: str, arm: str, sample: str, **kwargs) -> np.ndarray:
    """The hedged return the stage should score: the exposure minus the pre-war ratio of the same
    arm times the hedge, on the rows of `sample`."""
    h = pre_war_ratio(which, arm, **kwargs)
    used = window_returns(which, arm, sample, **kwargs)
    return used["exposure"].to_numpy() - h * used["hedge"].to_numpy()


def test_the_table_has_a_row_for_each_hedge_arm_window_position_and_level(planted):
    n = (
        len(returns.HEDGES)
        * len(returns.ARMS)
        * 2
        * len(var.POSITIONS)
        * len(var.LEVELS)
        * len(returns.SIDES)
    )
    assert planted.height == n
    assert set(planted["side"]) == set(returns.SIDES)
    assert set(planted["level"]) == {round(100 * lv) for lv in var.LEVELS}
    assert set(planted["position"]) == set(var.POSITIONS)
    assert set(planted["sample"]) == {returns.PRE, returns.POST}


def test_the_hedged_return_uses_the_pre_war_ratio_of_the_same_arm_in_both_windows(
    planted,
):
    """The refiner fixes the ratio before the war and carries it through the closure, so the
    post-break hedged return must be built with the pre-war ratio, not its own. Guards the
    look-ahead of estimating the ratio on the window it is then scored on."""
    for which in returns.HEDGES:
        h = pre_war_ratio(which, returns.DROPPED)
        for sample in (returns.PRE, returns.POST):
            hedged = hedged_return(which, returns.DROPPED, sample)
            r = row(planted, which, sample, "hedged", 95)
            assert r["h"] == pytest.approx(h, abs=1e-9)
            assert r["var"] == pytest.approx(
                coverage.value_at_risk(hedged, 0.95), abs=1e-9
            )
            assert r["es"] == pytest.approx(
                coverage.expected_shortfall(hedged, 0.95), abs=1e-9
            )
            assert r["tail"] == int(
                np.sum(hedged <= -coverage.value_at_risk(hedged, 0.95))
            )


def test_the_unhedged_row_is_the_exposure_alone_on_the_same_rows(planted):
    used = window_returns("Brent", returns.DROPPED, returns.POST)
    r = row(planted, "Brent", returns.POST, "unhedged", 99)
    assert r["h"] is None
    assert r["nobs"] == used.height
    assert r["start"] == used["previous"].min() and r["end"] == used["date"].max()
    assert r["var"] == pytest.approx(
        coverage.value_at_risk(used["exposure"].to_numpy(), 0.99), abs=1e-9
    )
    assert r["nobs"] == row(planted, "Brent", returns.POST, "hedged", 99)["nobs"]


def test_a_planted_hedge_removes_most_of_the_risk(planted):
    """Shanghai is 0.7 of Brent plus noise of 0.01, so the hedged return is that noise (VaR at 95 per
    cent 1.645 times 0.01) and the unhedged one has a standard deviation of about 0.0172."""
    hedged = row(planted, "Brent", returns.PRE, "hedged", 95)
    unhedged = row(planted, "Brent", returns.PRE, "unhedged", 95)
    assert hedged["var"] == pytest.approx(1.645 * 0.01, rel=0.2)
    assert hedged["var"] < 0.75 * unhedged["var"]
    assert hedged["es"] < unhedged["es"]


def test_expected_shortfall_is_at_least_the_var_and_every_interval_is_ordered(planted):
    for r in planted.iter_rows(named=True):
        assert r["es"] >= r["var"] > 0
        assert r["var_lo"] <= r["var_hi"] and r["es_lo"] <= r["es_hi"], r
        assert r["var_se"] > 0 and r["es_se"] > 0
        assert r["tail"] >= 1


def test_a_dollar_loss_is_the_return_loss_times_the_last_pre_war_price(planted):
    """One reference price for every row, the last pre-war Shanghai price in dollars, so a pre-war and
    a post-break loss are in the same unit and the conversion cannot move with the window."""
    frame = returns.panel_rows(panels_of(panel(seed=3)))
    last = frame.filter(pl.col("date") <= dt.date.fromisoformat(config.PREWAR_END))
    price = last.sort("date")["sc_usd"][-1]
    assert planted["ref_price"].n_unique() == 1
    for r in planted.iter_rows(named=True):
        assert r["ref_price"] == pytest.approx(price)
        assert r["var_usd"] == pytest.approx(r["var"] * price)
        assert r["es_usd_hi"] == pytest.approx(r["es_hi"] * price)
        assert r["var_usd_lo"] == pytest.approx(r["var_lo"] * price)


def test_the_seeds_are_this_tables_own_and_differ_by_row():
    """`SEED_TAG` 37: 17, 32, 34, 35 and 36 are taken by other tables, so no stream is shared."""
    assert var.SEED_TAG == 37
    assert var.SEED_TAG not in {17, 32, 34, 35, hedge.SEED_TAG}
    cells = len(returns.HEDGES) * len(returns.ARMS) * 2
    seeds = {
        tuple(var.seed(which, arm, w, p, lv, side))
        for which in returns.HEDGES
        for arm in returns.ARMS
        for w in range(2)
        for p in range(len(var.POSITIONS))
        for lv in range(len(var.LEVELS))
        for side in range(len(returns.SIDES))
    }
    assert len(seeds) == cells * len(var.POSITIONS) * len(var.LEVELS) * len(
        returns.SIDES
    )
    assert all(s[:2] == (config.SEED, 37) for s in seeds)


def test_the_build_is_reproducible(planted):
    again = var.build(panels_of(panel(seed=3)), t2(), reps=REPS)
    assert again.equals(planted)


def test_every_key_is_a_var_key_read_from_the_table(planted):
    keys = var.scalars(planted)
    assert keys and all(k.startswith("var_") for k in keys)
    r = row(planted, "Brent", returns.POST, "hedged", 99)
    assert keys["var_brent_post_hedged_99_var_usd"] == r["var_usd"]
    assert keys["var_brent_post_hedged_99_es_usd_hi"] == r["es_usd_hi"]
    wti = row(planted, "WTI", returns.PRE, "unhedged", 95, returns.UNADJUSTED)
    assert keys["var_wti_pre_unhedged_95_var_usd_unadj"] == wti["var_usd"]
    assert keys["var_ref_price"] == r["ref_price"]
    assert keys["var_reps"] == config.N_BOOT
    assert keys["var_block"] == config.BLOCK
    assert keys["var_level_pct"] == 90


def test_the_unadjusted_arm_keeps_the_roll_rows_and_the_headline_drops_them():
    """Brent steps by 0.15 in logs on each roll day. The headline arm drops those rows, the
    unadjusted one keeps them, estimates its own pre-war ratio on them (biased towards zero by the
    steps) and carries it through the closure, so its hedged measures are larger. Guards the arm
    filter and the ratio of the same arm: the planted panel has no rolls, so there both arms are the
    same rows and a ratio taken from the wrong arm would go unseen."""
    days = weekdays(HEDGE_START, config.CUTOFF)[5::21]
    frame = panel(seed=4, jumps={"brent": days})
    table = var.build(panels_of(frame), t2(brent=days), reps=REPS)
    own = {"frame": frame, "brent": days}
    h_kept = pre_war_ratio("Brent", returns.UNADJUSTED, **own)
    h_dropped = pre_war_ratio("Brent", returns.DROPPED, **own)
    assert h_kept < 0.5 < h_dropped
    for sample in (returns.PRE, returns.POST):
        kept = row(table, "Brent", sample, "hedged", 95, returns.UNADJUSTED)
        dropped = row(table, "Brent", sample, "hedged", 95, returns.DROPPED)
        used = window_returns("Brent", returns.UNADJUSTED, sample, **own)
        assert kept["nobs"] == used.height
        assert (
            dropped["nobs"]
            == window_returns("Brent", returns.DROPPED, sample, **own).height
        )
        assert kept["nobs"] > dropped["nobs"]
        assert kept["h"] == pytest.approx(h_kept, abs=1e-9)
        assert dropped["h"] == pytest.approx(h_dropped, abs=1e-9)
        hedged = hedged_return("Brent", returns.UNADJUSTED, sample, **own)
        assert kept["es"] == pytest.approx(
            coverage.expected_shortfall(hedged, 0.95), abs=1e-9
        )
        assert kept["es"] > dropped["es"]


def test_the_tail_counts_the_returns_at_or_below_the_cutoff_the_shortfall_averages():
    """On 21 returns the 25 per cent quantile (exact in binary, unlike 1 - 0.95) falls on the sixth
    smallest, so the tail is six returns, not five. Guards `<=`: the tail count is the set the
    expected shortfall averages."""
    series = np.arange(-10, 11, dtype=float) / 100
    out = var.risk_row(series, 0.75, [1], price=50.0, reps=REPS)
    assert out["var"] == pytest.approx(0.05)
    assert out["tail"] == 6
    assert out["es"] == pytest.approx(0.075)
    assert out["var_usd"] == pytest.approx(0.05 * 50.0)


def test_the_interval_is_the_ninety_per_cent_one_of_the_stream_of_its_seed(planted):
    """Rebuilds one row's interval from the seed the table names for it, so the level of the interval
    and the stream are both pinned."""
    hedged = hedged_return("WTI", returns.DROPPED, returns.POST)
    seed = var.seed("WTI", returns.DROPPED, 1, 1, 1)
    out = coverage.bootstrap_risk(hedged, 0.99, config.BLOCK, REPS, seed, 0.90)
    r = row(planted, "WTI", returns.POST, "hedged", 99)
    assert r["var_lo"] == pytest.approx(out["var_low"], rel=1e-9)
    assert r["es_hi"] == pytest.approx(out["es_high"], rel=1e-9)
    assert r["var_se"] == pytest.approx(out["var_se"], rel=1e-9)


def test_the_price_fall_streams_are_those_of_d_075_and_the_price_rise_ones_are_their_own():
    """The side offsets the position index by the number of positions, so the seeds of the rows that
    existed before the refiner's tail was added are the same lists and every new one is another
    stream (D-078): pinned on one old seed and one new."""
    assert var.seed("Brent", returns.DROPPED, 1, 1, 0) == [
        config.SEED,
        37,
        0,
        0,
        1,
        1,
        0,
    ]
    assert var.seed("Brent", returns.DROPPED, 1, 1, 0, 1) == [
        config.SEED,
        37,
        0,
        0,
        1,
        3,
        0,
    ]


def test_the_price_rise_rows_score_the_negated_returns_with_the_same_ratio(planted):
    """A refiner buys crude, so its loss is a price rise: the same returns negated, the same ratio.
    The value at risk of the price-rise side is that of the negated hedged return, the expected
    shortfall the mean of the returns at or below its cutoff, and the hedged ratio is the one of the
    price-fall row. Guards the sign: with symmetric planted noise a missing negation would go
    unseen, so the planted-spike test beside it pins the sign against a known answer."""
    for which in returns.HEDGES:
        for sample in (returns.PRE, returns.POST):
            hedged = hedged_return(which, returns.DROPPED, sample)
            used = window_returns(which, returns.DROPPED, sample)["exposure"].to_numpy()
            for position, series in (("hedged", hedged), ("unhedged", used)):
                for lv in (95, 99):
                    r = row(planted, which, sample, position, lv, side=returns.SIDES[1])
                    assert r["var"] == pytest.approx(
                        coverage.value_at_risk(-series, lv / 100), abs=1e-9
                    )
                    assert r["es"] == pytest.approx(
                        coverage.expected_shortfall(-series, lv / 100), abs=1e-9
                    )
                    assert r["nobs"] == series.size
    fall = row(planted, "Brent", returns.PRE, "hedged", 95)
    rise = row(planted, "Brent", returns.PRE, "hedged", 95, side=returns.SIDES[1])
    assert rise["h"] == fall["h"] and rise["var"] != fall["var"]


def test_a_planted_upward_spike_raises_the_price_rise_measures_far_more_than_the_price_fall_ones():
    """Three post-break days with a step of 0.15 in Shanghai's log price are three returns of 15 per
    cent: a refiner's loss, a holder's gain. The price-rise expected shortfall after the closure
    rises by at least 0.03, and the price-fall one, which only sees the lower quantile move as three
    returns leave the middle of the sample, by less than a third of that."""
    post = [
        d
        for d in weekdays(HEDGE_START, config.CUTOFF)
        if d > dt.date.fromisoformat(config.BREAK)
    ]
    days = [post[10], post[40], post[70]]
    plain = var.build(panels_of(panel(seed=3)), t2(), reps=REPS)
    spiked = var.build(
        panels_of(panel(seed=3, jumps={"sc_usd": days})), t2(), reps=REPS
    )
    fall, rise = returns.SIDES

    def es(table, side):
        return row(table, "Brent", returns.POST, "unhedged", 95, side=side)["es"]

    assert es(spiked, rise) - es(plain, rise) > 0.03
    assert abs(es(spiked, fall) - es(plain, fall)) < 0.01


def test_the_price_rise_keys_carry_rise_and_the_price_fall_keys_are_unchanged(planted):
    keys = var.scalars(planted)
    r = row(planted, "Brent", returns.POST, "hedged", 99, side=returns.SIDES[1])
    assert keys["var_brent_post_hedged_99_rise_var_usd"] == r["var_usd"]
    assert keys["var_brent_post_hedged_99_rise_es_usd_hi"] == r["es_usd_hi"]
    u = row(
        planted,
        "WTI",
        returns.PRE,
        "unhedged",
        95,
        returns.UNADJUSTED,
        returns.SIDES[1],
    )
    assert keys["var_wti_pre_unhedged_95_rise_var_usd_unadj"] == u["var_usd"]
    assert "var_brent_post_hedged_99_var_usd" in keys
    assert not any(k.endswith("_rise") for k in keys)


def test_a_price_rise_interval_is_the_one_of_the_stream_of_its_seed(planted):
    hedged = hedged_return("WTI", returns.DROPPED, returns.POST)
    seed = var.seed("WTI", returns.DROPPED, 1, 1, 1, 1)
    out = coverage.bootstrap_risk(-hedged, 0.99, config.BLOCK, REPS, seed, 0.90)
    r = row(planted, "WTI", returns.POST, "hedged", 99, side=returns.SIDES[1])
    assert r["var_lo"] == pytest.approx(out["var_low"], rel=1e-9)
    assert r["es_hi"] == pytest.approx(out["es_high"], rel=1e-9)
