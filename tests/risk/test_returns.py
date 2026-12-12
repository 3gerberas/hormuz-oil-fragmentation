"""Tests for the returns of the hedging problem (src.risk.returns), THS-59.

No test reads `data/processed/` or `data/raw/`: the panel is synthetic, a
business-day calendar to the cutoff, and the roll table is a frame of its own. These pin the decisions
of D-073: a roll day of either leg drops its row, a roll on a day Shanghai did not trade drops the
next row, the unadjusted arm keeps every row, the return across the closure is in neither window, and
a price at or below zero leaves its returns undefined rather than wrong.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from src.cointegration import reconcile, rolling
from src.risk import returns
from tests.simulated import HEDGE_START, weekdays
from tests.simulated import daily_panels as panels_of
from tests.simulated import hedged_panel as panel
from tests.simulated import roll_table as t2

CLOSURE = dt.date.fromisoformat(config.BREAK)
PREWAR_END = dt.date.fromisoformat(config.PREWAR_END)


def calendar() -> list[dt.date]:
    """The business days of the hedging panel, the shape of the Shanghai calendar."""
    return weekdays(HEDGE_START, config.CUTOFF)


def dated(frame: pl.DataFrame, day: dt.date) -> dict:
    return frame.filter(pl.col("date") == day).row(0, named=True)


def test_a_roll_day_of_either_leg_drops_its_row_and_another_hedges_does_not():
    """Both legs: a row is dropped when Shanghai rolled on it or the hedge instrument did.

    Guards the leg that is easy to forget: dropping only the hedge's roll days keeps the Shanghai
    splices, whose gaps are measured and are a median of 1.75 per cent (D-013), in the regression.
    WTI's roll day is not a roll of the Brent hedge, so it is kept when Brent is the hedge.
    """
    dates = calendar()
    sc_day, brent_day, wti_day = dates[40], dates[60], dates[80]
    table = t2(sc=[sc_day], brent=[brent_day], wti=[wti_day])
    frame = reconcile.cell_rows(
        panels_of(panel(dates)), reconcile.DAILY, reconcile.FULL, reconcile.PRESERVED
    )
    brent = returns.returns(frame, table, "Brent")
    wti = returns.returns(frame, table, "WTI")
    assert dated(brent, sc_day)["rolled"] and dated(brent, brent_day)["rolled"]
    assert not dated(brent, wti_day)["rolled"]
    assert dated(wti, sc_day)["rolled"] and dated(wti, wti_day)["rolled"]
    assert not dated(wti, brent_day)["rolled"]
    assert brent["rolled"].sum() == 2 and wti["rolled"].sum() == 2


def test_a_roll_on_a_day_shanghai_did_not_trade_drops_the_next_row():
    """Brent and WTI roll on Shanghai's holidays too; the step is then in the next row's return,
    which spans that day, as the review's roll-day dummies place it (D-072)."""
    dates = calendar()
    holiday = dates[50]
    kept = [d for d in dates if d != holiday]
    frame = panel(kept)
    out = returns.returns(frame, t2(brent=[holiday]), "Brent")
    assert dated(out, dates[51])["rolled"]
    assert dated(out, dates[51])["previous"] == dates[49]
    assert out["rolled"].sum() == 1


def test_the_unadjusted_arm_keeps_the_roll_rows_and_the_headline_drops_them():
    dates = calendar()
    table = t2(sc=dates[10:200:20], brent=dates[15:300:21])
    out = returns.returns(panel(dates), table, "Brent")
    rolled = int(out["rolled"].sum())
    assert rolled > 0
    assert returns.sample(out, returns.UNADJUSTED).height == out.height
    assert returns.sample(out, returns.DROPPED).height == out.height - rolled
    assert not returns.sample(out, returns.DROPPED)["rolled"].any()


def test_the_return_across_the_closure_is_in_neither_window():
    """Each window is differenced within itself, as the split-sample models are: the return from the
    last pre-war day to the first post-break one spans the closure and belongs to neither, so the
    post-break window holds one return fewer than the post-break rows, the length of the rolling
    window."""
    frame = panel()
    out = returns.returns(frame, t2(), "Brent")
    across = dated(out, CLOSURE)
    assert across["previous"] == PREWAR_END and across["window"] is None
    pre = returns.sample(out, returns.DROPPED, returns.PRE)
    post = returns.sample(out, returns.DROPPED, returns.POST)
    assert pre["date"].max() <= PREWAR_END
    assert post["previous"].min() >= CLOSURE
    assert post.height == rolling.width_of(frame) - 1
    assert pre.height + post.height == out.height - 1


def test_the_returns_are_log_returns_of_shanghai_in_dollars_and_the_hedge():
    frame = panel()
    out = returns.returns(frame, t2(), "WTI")
    np.testing.assert_allclose(
        out["exposure"].to_numpy(), np.diff(np.log(frame["sc_usd"].to_numpy()))
    )
    np.testing.assert_allclose(
        out["hedge"].to_numpy(), np.diff(np.log(frame["wti"].to_numpy()))
    )
    assert returns.EXPOSURE == "sc_usd"
    assert returns.HEDGES == {"Brent": ("brent", "BZ=F"), "WTI": ("wti", "CL=F")}


def test_a_price_at_or_below_zero_leaves_both_of_its_returns_undefined():
    """WTI settled below zero on `config.WTI_NEGATIVE_SETTLEMENT`; a log return into or out of that
    day is undefined, and both are dropped in both arms rather than returned as NaN."""
    frame = panel()
    day = frame["date"][30]
    frame = frame.with_columns(
        pl.when(pl.col("date") == day)
        .then(-37.63)
        .otherwise(pl.col("wti"))
        .alias("wti")
    )
    out = returns.returns(frame, t2(), "WTI")
    assert int((~out["defined"]).sum()) == 2
    for arm in returns.ARMS:
        kept = returns.sample(out, arm)
        assert kept.height == out.height - 2
        assert np.isfinite(kept["hedge"].to_numpy()).all()
    assert out.filter(~pl.col("defined"))["date"].to_list() == [day, frame["date"][31]]


@pytest.mark.parametrize("hedge", ["Brent", "WTI"])
def test_the_roll_days_are_the_two_legs_series_in_the_table(hedge):
    dates = calendar()
    table = t2(sc=[dates[1]], brent=[dates[2]], wti=[dates[3]])
    wanted = {dates[1], dates[2] if hedge == "Brent" else dates[3]}
    assert returns.roll_days(table, hedge) == wanted


def test_the_price_rise_side_is_the_series_reflected_and_the_price_fall_side_is_it_as_it_is():
    """A holder of barrels loses when the price falls, a refiner when it rises: the loss tail of the
    second is that of the negated returns (D-078)."""
    assert returns.SIDES == ("price fall", "price rise")
    r = np.array([0.02, -0.01, 0.03])
    assert np.array_equal(returns.oriented(r, 0), r)
    assert np.array_equal(returns.oriented(r, 1), -r)


def test_a_seed_is_the_project_seed_the_tag_the_hedge_and_arm_indices_and_the_cell():
    """The prefix every risk table's seeds share: pinned so that moving it moves no table's draws."""
    assert returns.seed(37, "WTI", returns.UNADJUSTED, 1, 0, 1) == [
        config.SEED,
        37,
        1,
        1,
        1,
        0,
        1,
    ]
    assert returns.seed(36, "Brent", returns.DROPPED, 3) == [config.SEED, 36, 0, 0, 3]


def test_the_pre_war_ratio_is_the_planted_one_of_the_arm_s_own_pre_war_rows():
    """The ratio the risk stages carry through the closure: the minimum-variance ratio of the arm's
    own pre-war rows, 0.7 on the planted panel. Brent steps on 21-day rolls pull the unadjusted
    arm's ratio towards zero while the headline arm, which drops those rows, keeps it, so a ratio
    taken from the wrong arm is seen."""
    rows = returns.returns(returns.panel_rows(panels_of(panel(seed=3))), t2(), "Brent")
    assert returns.pre_war_ratio(rows, returns.DROPPED) == pytest.approx(0.7, abs=0.05)
    days = weekdays(HEDGE_START, config.CUTOFF)[5::21]
    stepped = returns.returns(
        returns.panel_rows(panels_of(panel(seed=4, jumps={"brent": days}))),
        t2(brent=days),
        "Brent",
    )
    kept = returns.pre_war_ratio(stepped, returns.UNADJUSTED)
    dropped = returns.pre_war_ratio(stepped, returns.DROPPED)
    assert kept < 0.5 < dropped
    pre = returns.sample(stepped, returns.DROPPED, returns.PRE)
    slope = np.polyfit(pre["hedge"].to_numpy(), pre["exposure"].to_numpy(), 1)[0]
    assert dropped == pytest.approx(slope, abs=1e-9)


def test_the_hedged_position_is_the_exposure_less_the_ratio_times_the_hedge():
    """`positions` names the two positions of a window: the exposure alone and the exposure hedged
    with a given ratio, on the same rows."""
    rows = returns.returns(returns.panel_rows(panels_of(panel(seed=3))), t2(), "Brent")
    used = returns.sample(rows, returns.DROPPED, returns.POST)
    held = returns.positions(used, 0.4)
    assert tuple(held) == returns.POSITIONS == ("unhedged", "hedged")
    assert np.array_equal(held["unhedged"], used["exposure"].to_numpy())
    assert held["hedged"] == pytest.approx(
        used["exposure"].to_numpy() - 0.4 * used["hedge"].to_numpy(), abs=1e-15
    )
