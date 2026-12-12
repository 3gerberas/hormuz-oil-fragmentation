"""Tests for the coverage-backtest stage (src.risk.backtest): T20, F8 and the `bt_*` keys, THS-61.

The tests of the coverage methods are in `tests/core_lib/test_coverage.py`; these pin what the stage
adds. The forecast is the value at risk of the pre-war window, fixed before the war, and the test is
the post-break returns scored against it, so a hit is a post-break return strictly below minus the
pre-war VaR of the same position, hedged with the pre-war ratio of the same arm. A planted pair of
volatilities gives rows that must reject and a control that must not, on the same sample sizes; the
extra shortfall is the post-break shortfall less the pre-war one, from two separate bootstrap streams
whose seeds are rebuilt here.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from core_lib import coverage, hedging
from src.risk import backtest, hedge, returns, var
from tests.simulated import HEDGE_START, weekdays
from tests.simulated import daily_panels as panels_of
from tests.simulated import hedged_panel as panel
from tests.simulated import roll_table as t2

REPS = 49


def row(
    table: pl.DataFrame,
    which: str,
    position: str,
    level: int,
    arm: str = returns.DROPPED,
    side: str = returns.SIDES[0],
) -> dict:
    return table.filter(
        (pl.col("side") == side)
        & (pl.col("hedge") == which)
        & (pl.col("position") == position)
        & (pl.col("level") == level)
        & (pl.col("arm") == arm)
    ).row(0, named=True)


@pytest.fixture(scope="module")
def planted():
    return backtest.build(panels_of(panel(seed=3)), t2(), reps=REPS)


def window_returns(
    which: str, arm: str, sample: str, frame: pl.DataFrame | None = None, **rolls
) -> pl.DataFrame:
    """The returns of one window as the stage reads them, from the planted panel or `frame`."""
    frame = panel(seed=3) if frame is None else frame
    rows = returns.returns(returns.panel_rows(panels_of(frame)), t2(**rolls), which)
    return returns.sample(rows, arm, sample)


def held(which: str, arm: str, **kwargs) -> tuple[float, np.ndarray, np.ndarray]:
    """The pre-war ratio of `arm` and the hedged returns of the pre-war and post-break windows,
    rebuilt here from the regression itself, not from the stage's helpers."""
    pre = window_returns(which, arm, returns.PRE, **kwargs)
    post = window_returns(which, arm, returns.POST, **kwargs)
    h = hedging.hedge_regression(pre["exposure"].to_numpy(), pre["hedge"].to_numpy())[
        "ratio"
    ]
    out = [x["exposure"].to_numpy() - h * x["hedge"].to_numpy() for x in (pre, post)]
    return h, out[0], out[1]


def normal(n: int, sd: float, seed: int) -> np.ndarray:
    return np.random.default_rng(seed).normal(0, sd, n)


def test_the_table_has_a_row_for_each_hedge_arm_position_and_level(planted):
    n = (
        len(returns.HEDGES)
        * len(returns.ARMS)
        * len(returns.POSITIONS)
        * len(backtest.LEVELS)
        * len(returns.SIDES)
    )
    assert planted.height == n == 32
    assert set(planted["side"]) == set(returns.SIDES)
    assert set(planted["level"]) == {95, 99}
    assert set(planted["position"]) == set(returns.POSITIONS)


def test_the_return_across_the_closure_is_scored_in_no_window(
    planted,
):
    """The return from the last pre-war day to the first post-break one belongs to neither window
    (`returns`), so it is neither in the pre-war sample that fixes the forecast nor among the
    returns scored, whose first starts on or after the break. The stage's docstring and D-077 state
    this and record that on the real data that return is a gain and a roll row: no price-fall hit,
    but a price-rise hit at both levels, so in the unadjusted arm the refiner's counts are one short (D-078). This pins
    the choice, so that reversing it is seen."""
    assert all(
        r["post_start"] >= dt.date.fromisoformat(config.BREAK)
        for r in planted.iter_rows(named=True)
    )
    for which in returns.HEDGES:
        rows = returns.returns(
            returns.panel_rows(panels_of(panel(seed=3))), t2(), which
        )
        crossing = rows.filter(pl.col("window").is_null())
        assert crossing.height == 1
        scored = returns.sample(rows, returns.DROPPED, returns.POST)
        assert crossing["date"][0] not in scored["date"].to_list()
        assert scored["previous"].min() >= dt.date.fromisoformat(config.BREAK)


def test_a_hit_is_a_post_break_return_below_minus_the_pre_war_var(planted):
    """The forecast is the pre-war window's VaR of the same position, fixed before the war, and the
    post-break returns are scored against it. Guards the two easy errors: scoring the window against
    its own VaR (about the nominal share of hits by construction) and a ratio estimated on the
    post-break rows."""
    for which in returns.HEDGES:
        h, pre, post = held(which, returns.DROPPED)
        for position, (before, after) in {
            "unhedged": (
                window_returns(which, returns.DROPPED, returns.PRE)["exposure"],
                window_returns(which, returns.DROPPED, returns.POST)["exposure"],
            ),
            "hedged": (pre, post),
        }.items():
            before, after = np.asarray(before), np.asarray(after)
            for lv in (95, 99):
                r = row(planted, which, position, lv)
                cutoff = coverage.value_at_risk(before, lv / 100)
                assert r["var_pre"] == pytest.approx(cutoff, abs=1e-9)
                assert r["hits"] == int(np.sum(after < -cutoff))
                assert r["nobs_pre"] == before.size and r["nobs_post"] == after.size
                assert r["h"] == (
                    pytest.approx(h, abs=1e-9) if position == "hedged" else None
                )


def test_the_tests_are_those_of_the_post_break_hit_sequence_in_time_order(planted):
    """Every statistic is the `core_lib` one of the hit sequence, in the order of the days: the
    independence test reads neighbours, so a sorted or shuffled sequence would change it."""
    _, pre, post = held("Brent", returns.DROPPED)
    r = row(planted, "Brent", "hedged", 95)
    hits = coverage.exceedances(post, coverage.value_at_risk(pre, 0.95))
    k, i = coverage.kupiec(hits, 0.95), coverage.independence(hits)
    cc, b = (
        coverage.conditional_coverage(hits, 0.95),
        coverage.binomial_excess(hits, 0.95),
    )
    assert r["hits"] == k["exceedances"] and r["expected"] == pytest.approx(
        k["expected"]
    )
    assert r["kupiec_stat"] == pytest.approx(k["stat"]) and r[
        "kupiec_p"
    ] == pytest.approx(k["p_value"])
    assert r["binom_p"] == pytest.approx(b["p_value"])
    assert r["ind_stat"] == pytest.approx(i["stat"]) and r["ind_p"] == pytest.approx(
        i["p_value"]
    )
    assert r["cc_stat"] == pytest.approx(cc["stat"]) and r["cc_p"] == pytest.approx(
        cc["p_value"]
    )
    assert [r[c] for c in ("n00", "n01", "n10", "n11")] == [
        i[c] for c in ("n00", "n01", "n10", "n11")
    ]


def test_a_wider_post_break_rejects_and_the_same_width_does_not():
    """Pre-war volatility 1 per cent. A post-break volatility of 2 per cent puts about 21 per cent of
    returns below the pre-war 95 per cent VaR (7.5 of 150 expected), so every test of the rate
    rejects and the shortfall rises; at 1 per cent the same sample sizes give none."""
    pre = normal(400, 0.01, 1)
    seed = [1]
    wide = backtest.backtest_row(pre, normal(150, 0.02, 2), 0.95, seed, 50.0, REPS)
    same = backtest.backtest_row(pre, normal(150, 0.01, 2), 0.95, seed, 50.0, REPS)
    assert wide["hits"] > 20 and wide["kupiec_p"] < 0.001 and wide["binom_p"] < 0.001
    assert same["hits"] < 15 and same["kupiec_p"] > 0.05 and same["binom_p"] > 0.05
    assert wide["es_extra_usd_lo"] > 0 > same["es_extra_usd_lo"]
    assert wide["es_extra_usd"] == pytest.approx(0.0206 * 50.0, rel=0.3)
    assert wide["es_extra_share_le0"] == 0.0 < same["es_extra_share_le0"]


def test_a_return_equal_to_the_var_is_not_a_hit_and_consecutive_hits_are_counted():
    """Pre-war returns -0.10 to 0.10 in steps of 0.01 (21 of them): the 25 per cent quantile is
    exactly -0.05, so the VaR at 75 per cent is 0.05. A post-break return of exactly -0.05 is not a
    hit and one of -0.0501 is; the two consecutive hits make one `n11` pair."""
    pre = np.arange(-10, 11, dtype=float) / 100
    post = np.array([0.0, -0.0501, -0.06, 0.01, -0.05, 0.02])
    out = backtest.backtest_row(pre, post, 0.75, [1], 50.0, REPS)
    assert out["var_pre"] == pytest.approx(0.05)
    assert out["hits"] == 2 and out["n11"] == 1 and out["n01"] == 1
    assert out["nobs_pre"] == 21 and out["nobs_post"] == 6


def test_the_extra_shortfall_is_the_difference_of_the_two_windows_draws(planted):
    """Rebuilds one row's interval from the streams the table names: the post-break draws less the
    pre-war draws, each window from its own seed, at the interval's level, times the price."""
    _, pre, post = held("WTI", returns.DROPPED)
    level = 0.99
    draws = [
        coverage.risk_draws(
            x,
            level,
            config.BLOCK,
            REPS,
            [*backtest.seed("WTI", returns.DROPPED, 1, 1), w],
        )[:, 1]
        for w, x in enumerate((pre, post))
    ]
    diff = draws[1] - draws[0]
    lo, hi = np.quantile(diff, [0.05, 0.95])
    r = row(planted, "WTI", "hedged", 99)
    assert r["es_extra_usd_lo"] == pytest.approx(lo * r["ref_price"], rel=1e-9)
    assert r["es_extra_usd_hi"] == pytest.approx(hi * r["ref_price"], rel=1e-9)
    assert r["es_extra_share_le0"] == pytest.approx(float(np.mean(diff <= 0)))
    point = coverage.expected_shortfall(post, level) - coverage.expected_shortfall(
        pre, level
    )
    assert r["es_extra_usd"] == pytest.approx(point * r["ref_price"], rel=1e-9)
    rise = row(planted, "WTI", "hedged", 99, side=returns.SIDES[1])
    up = [
        coverage.risk_draws(
            -x,
            level,
            config.BLOCK,
            REPS,
            [*backtest.seed("WTI", returns.DROPPED, 1, 1, 1), w],
        )[:, 1]
        for w, x in enumerate((pre, post))
    ]
    lo, hi = np.quantile(up[1] - up[0], [0.05, 0.95])
    assert rise["es_extra_usd_lo"] == pytest.approx(lo * rise["ref_price"], rel=1e-9)
    assert rise["es_extra_usd_hi"] == pytest.approx(hi * rise["ref_price"], rel=1e-9)
    shortfall = coverage.expected_shortfall(-post, level) - coverage.expected_shortfall(
        -pre, level
    )
    assert rise["es_extra_usd"] == pytest.approx(
        shortfall * rise["ref_price"], rel=1e-9
    )
    assert r["es_post_usd"] - r["es_pre_usd"] == pytest.approx(
        r["es_extra_usd"], rel=1e-9
    )


def test_the_dollar_columns_use_the_one_reference_price_of_the_var_table(planted):
    price = var.reference_price(returns.panel_rows(panels_of(panel(seed=3))))
    assert planted["ref_price"].n_unique() == 1
    for r in planted.iter_rows(named=True):
        assert r["ref_price"] == pytest.approx(price)
        assert r["var_pre_usd"] == pytest.approx(r["var_pre"] * price)
        assert r["es_extra_usd_hi"] >= r["es_extra_usd_lo"]
        assert 0 <= r["es_extra_share_le0"] <= 1


def test_the_seeds_are_this_tables_own_and_differ_by_row():
    """`SEED_TAG` 38: 17, 32, 34, 35, 36 and 37 belong to other tables."""
    assert backtest.SEED_TAG == 38
    assert backtest.SEED_TAG not in {17, 32, 34, 35, hedge.SEED_TAG, var.SEED_TAG}
    seeds = {
        tuple(backtest.seed(which, arm, p, lv, side))
        for which in returns.HEDGES
        for arm in returns.ARMS
        for p in range(len(returns.POSITIONS))
        for lv in range(len(backtest.LEVELS))
        for side in range(len(returns.SIDES))
    }
    assert len(seeds) == 2 * 2 * 2 * 2 * 2
    assert backtest.seed("Brent", returns.DROPPED, 1, 1) == [
        config.SEED,
        38,
        0,
        0,
        1,
        1,
    ]
    assert backtest.seed("Brent", returns.DROPPED, 1, 1, 1) == [
        config.SEED,
        38,
        0,
        0,
        3,
        1,
    ]
    assert all(s[:2] == (config.SEED, 38) for s in seeds)


def test_the_build_is_reproducible(planted):
    assert backtest.build(panels_of(panel(seed=3)), t2(), reps=REPS).equals(planted)


def test_the_unadjusted_arm_keeps_roll_rows_and_its_own_pre_war_ratio():
    """Brent steps by 0.15 in logs on each roll day: the headline arm drops those rows, the
    unadjusted one keeps them, and carries a ratio estimated on them (biased towards zero by the
    steps) into the post-break window. The planted panel has no rolls, so there both arms are the
    same rows and a wrong arm would go unseen."""
    days = weekdays(HEDGE_START, config.CUTOFF)[5::21]
    frame = panel(seed=4, jumps={"brent": days})
    table = backtest.build(panels_of(frame), t2(brent=days), reps=REPS)
    own = {"frame": frame, "brent": days}
    for arm in returns.ARMS:
        h, pre, post = held("Brent", arm, **own)
        r = row(table, "Brent", "hedged", 95, arm)
        assert r["h"] == pytest.approx(h, abs=1e-9)
        assert (r["nobs_pre"], r["nobs_post"]) == (pre.size, post.size)
        assert r["hits"] == int(np.sum(post < -coverage.value_at_risk(pre, 0.95)))
    kept = row(table, "Brent", "hedged", 95, returns.UNADJUSTED)
    dropped = row(table, "Brent", "hedged", 95, returns.DROPPED)
    assert kept["nobs_post"] > dropped["nobs_post"] and kept["h"] < 0.5 < dropped["h"]


def test_every_key_is_a_bt_key_read_from_the_table(planted):
    keys = backtest.scalars(planted)
    assert keys and all(k.startswith("bt_") for k in keys)
    r = row(planted, "Brent", "hedged", 99)
    assert keys["bt_brent_hedged_99_hits"] == r["hits"]
    assert keys["bt_brent_hedged_99_kupiec_p"] == r["kupiec_p"]
    assert keys["bt_brent_hedged_99_binom_p"] == r["binom_p"]
    assert keys["bt_brent_hedged_99_es_extra_usd_hi"] == r["es_extra_usd_hi"]
    wti = row(planted, "WTI", "unhedged", 95, returns.UNADJUSTED)
    assert keys["bt_wti_unhedged_95_cc_p_unadj"] == wti["cc_p"]
    up = row(planted, "Brent", "hedged", 99, side=returns.SIDES[1])
    assert keys["bt_brent_hedged_99_rise_hits"] == up["hits"]
    assert keys["bt_brent_hedged_99_rise_es_extra_usd_lo"] == up["es_extra_usd_lo"]
    wu = row(planted, "WTI", "unhedged", 95, returns.UNADJUSTED, returns.SIDES[1])
    assert keys["bt_wti_unhedged_95_rise_cc_p_unadj"] == wu["cc_p"]
    assert not any(k.endswith("_rise") for k in keys)
    assert keys["bt_reps"] == config.N_BOOT and keys["bt_block"] == config.BLOCK
    assert keys["bt_level_pct"] == 90


def test_the_figure_marks_each_cell_s_hits_in_both_tails_and_draws_the_var_lines(
    planted,
):
    """Two hedges by two positions. In each panel the points drawn as hits are exactly the
    headline rows' hits at 95 per cent, one set for each side, and there is a line at minus each
    price-fall VaR and at each price-rise VaR."""
    series = backtest.post_series(panels_of(panel(seed=3)), t2())
    fig = backtest.figure_hits(planted, series)
    axes = fig.axes
    assert len(axes) == 4
    cells = [(h, p) for h in returns.HEDGES for p in returns.POSITIONS]
    for ax, (which, position) in zip(axes, cells, strict=True):
        levels = {round(float(y), 9) for line in ax.lines for y in line.get_ydata()[:1]}
        rows = [row(planted, which, position, 95, side=side) for side in returns.SIDES]
        quiet = [c for c in ax.collections if c.get_label().startswith("_")]
        assert len(quiet) == 1
        assert len(quiet[0].get_offsets()) == rows[0]["nobs_post"] - sum(
            r["hits"] for r in rows
        )
        for label, side, sign in (
            (backtest.HIT_LABELS[0], returns.SIDES[0], -1),
            (backtest.HIT_LABELS[1], returns.SIDES[1], 1),
        ):
            marked = [c for c in ax.collections if c.get_label() == label]
            assert len(marked) == 1
            hits = row(planted, which, position, 95, side=side)["hits"]
            assert len(marked[0].get_offsets()) == hits
            for lv in (95, 99):
                cut = row(planted, which, position, lv, side=side)["var_pre"]
                assert round(sign * cut, 9) in levels
    fig.clf()


def test_a_price_rise_hit_is_a_post_break_return_above_the_pre_war_var_of_the_negated_returns(
    planted,
):
    """The refiner's side: the forecast is the VaR of the negated pre-war returns, a hit a post-break
    return whose negation is strictly below minus it, that is a return above that VaR. Guards the
    sign of both the forecast and the hit, rebuilt here from the regression."""
    rise = returns.SIDES[1]
    for which in returns.HEDGES:
        h, pre, post = held(which, returns.DROPPED)
        for position, (before, after) in {
            "unhedged": (
                np.asarray(
                    window_returns(which, returns.DROPPED, returns.PRE)["exposure"]
                ),
                np.asarray(
                    window_returns(which, returns.DROPPED, returns.POST)["exposure"]
                ),
            ),
            "hedged": (pre, post),
        }.items():
            for lv in (95, 99):
                r = row(planted, which, position, lv, side=rise)
                cutoff = coverage.value_at_risk(-before, lv / 100)
                assert r["var_pre"] == pytest.approx(cutoff, abs=1e-9)
                assert r["hits"] == int(np.sum(after > cutoff))
                assert r["h"] == (
                    pytest.approx(h, abs=1e-9) if position == "hedged" else None
                )


def test_upward_spikes_after_the_break_are_price_rise_hits_and_never_price_fall_ones():
    """Five post-break days with a step of 0.15 in Shanghai's log price are five returns of 15 per
    cent, above any pre-war VaR: they are hits for the refiner and gains for the holder, so the
    price-rise hit count rises by about five and the price-fall count cannot rise (it falls by the
    spiked days that were a loss before). The planted answer of the sign."""
    post = [
        d
        for d in weekdays(HEDGE_START, config.CUTOFF)
        if d > dt.date.fromisoformat(config.BREAK)
    ]
    days = [post[i] for i in (10, 30, 50, 70, 90)]
    plain = backtest.build(panels_of(panel(seed=3)), t2(), reps=REPS)
    spiked = backtest.build(
        panels_of(panel(seed=3, jumps={"sc_usd": days})), t2(), reps=REPS
    )
    fall, rise = returns.SIDES

    def hits(table, side, lv):
        return row(table, "Brent", "unhedged", lv, side=side)["hits"]

    for lv in (95, 99):
        assert hits(plain, fall, lv) - len(days) <= hits(spiked, fall, lv)
        assert hits(spiked, fall, lv) <= hits(plain, fall, lv)
        assert 3 <= hits(spiked, rise, lv) - hits(plain, rise, lv) <= len(days)
    assert (
        row(spiked, "Brent", "unhedged", 95, side=rise)["kupiec_p"]
        < row(plain, "Brent", "unhedged", 95, side=rise)["kupiec_p"]
    )


def closing_returns(which: str, arm: str, **kwargs) -> tuple[float, float, float]:
    """The ratio of `arm` and the exposure and hedge returns across the closure, rebuilt from the
    regression and the returns themselves: the one return that belongs to neither window."""
    frame = kwargs.pop("frame", None)
    frame = panel(seed=3) if frame is None else frame
    rows = returns.returns(returns.panel_rows(panels_of(frame)), t2(**kwargs), which)
    crossing = rows.filter(pl.col("window").is_null())
    assert crossing.height == 1
    h, _, _ = held(which, arm, frame=frame, **kwargs)
    return h, crossing["exposure"][0], crossing["hedge"][0]


def test_every_row_carries_the_return_across_the_closure_of_its_own_position(planted):
    """Each row names the return across the closure for the position it tests, the exposure alone or
    the exposure less the arm's ratio times the hedge, in the position's own sign (not the side's)."""
    for which in returns.HEDGES:
        for arm in returns.ARMS:
            h, e, f = closing_returns(which, arm)
            for position, expected in (("unhedged", e), ("hedged", e - h * f)):
                for side in returns.SIDES:
                    for lv in (95, 99):
                        r = row(planted, which, position, lv, arm, side)
                        assert r["closure_return"] == pytest.approx(expected, abs=1e-9)


def test_a_closure_return_beyond_the_forecast_is_flagged_on_the_side_it_hurts():
    """A step of 0.15 in Shanghai's log price on the first day after the closure is the return across
    it: beyond the pre-war VaR of the refiner's side in every row and of the holder's in none. A step
    of -0.15 is the mirror image: beyond the holder's side in every row and the refiner's in none. The
    flag is `closure_beyond`, the hit rule applied to that return."""
    first = dt.date.fromisoformat(config.BREAK)
    fall, rise = returns.SIDES
    for step, hurt, spared in ((0.15, rise, fall), (-0.15, fall, rise)):
        frame = panel(seed=3, jumps={"sc_usd": [first]})
        if step < 0:
            frame = frame.with_columns(
                pl.when(pl.col("date") >= first)
                .then(pl.col("sc_usd") * np.exp(-2 * 0.15))
                .otherwise(pl.col("sc_usd"))
                .alias("sc_usd")
            )
        table = backtest.build(panels_of(frame), t2(), reps=REPS)
        assert table.filter(pl.col("side") == hurt)["closure_beyond"].all()
        assert not table.filter(pl.col("side") == spared)["closure_beyond"].any()
        for r in table.iter_rows(named=True):
            sign = 1 if r["side"] == fall else -1
            assert r["closure_beyond"] == (sign * r["closure_return"] < -r["var_pre"])


def test_the_closure_keys_are_read_from_the_table(planted):
    keys = backtest.scalars(planted)
    unhedged = row(planted, "Brent", "unhedged", 95)
    assert keys["bt_closure_return"] == unhedged["closure_return"]
    per_side = planted.filter(pl.col("side") == returns.SIDES[0]).height
    assert keys["bt_closure_cells"] == per_side == 16
    assert (
        keys["bt_closure_fall_beyond"]
        == planted.filter(
            (pl.col("side") == returns.SIDES[0]) & pl.col("closure_beyond")
        ).height
    )
    assert (
        keys["bt_closure_rise_beyond"]
        == planted.filter(
            (pl.col("side") == returns.SIDES[1]) & pl.col("closure_beyond")
        ).height
    )


def test_the_flag_is_the_hit_rule_on_every_row_including_a_return_inside_the_forecast(
    planted,
):
    """On the plain panel the return across the closure is an ordinary day, inside the forecast on most
    rows: the flag must be false there and true only where the hit rule is, strictly below minus the
    pre-war VaR of the row's side. A threshold with the wrong sign, which a spike of 0.15 cannot tell
    from the right one, flags almost every row."""
    flags = []
    for r in planted.iter_rows(named=True):
        sign = 1 if r["side"] == returns.SIDES[0] else -1
        assert r["closure_beyond"] == (sign * r["closure_return"] < -r["var_pre"])
        flags.append(r["closure_beyond"])
    assert not all(flags)


def test_the_closure_return_of_the_hedged_position_uses_the_ratio_of_its_own_arm():
    """Brent steps by 0.15 in logs on each roll day: the headline arm drops those rows and keeps a ratio of
    about 0.7, the unadjusted arm keeps them and has a ratio below 0.5. The planted panel has no rolls,
    so there both arms are the same rows and a ratio taken from the wrong arm would go unseen; here the
    hedged return across the closure must be the exposure less the arm's own ratio times the hedge."""
    days = weekdays(HEDGE_START, config.CUTOFF)[5::21]
    frame = panel(seed=4, jumps={"brent": days})
    table = backtest.build(panels_of(frame), t2(brent=days), reps=REPS)
    seen = {}
    for arm in returns.ARMS:
        h, e, f = closing_returns("Brent", arm, frame=frame, brent=days)
        seen[arm] = h
        for side in returns.SIDES:
            r = row(table, "Brent", "hedged", 95, arm, side)
            assert r["closure_return"] == pytest.approx(e - h * f, abs=1e-9)
    assert seen[returns.UNADJUSTED] < 0.5 < seen[returns.DROPPED]
