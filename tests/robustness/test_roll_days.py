"""Tests for the roll-day checks of the review (src.robustness.roll_days), THS-57.

The panels are synthetic and the roll table is built here, with known roll days: every fifteenth row of
a planted system, shared out among Shanghai, the Brent and WTI rolls that were assumed from the expiry
rule and those the jump detector found. In the contaminated system the jump on a roll day loads on the
lagged spread, which fakes an adjustment faster than the planted one (the planted answer of the dummies
in `tests/core_lib/test_vecm_tests.py`). These tests pin what the stage adds: that each arm marks the
days its name says, that with no roll days every arm is the headline, that the held-vector arm
recovers the planted adjustment where the headline does not, that the placebo uses as many dummies and
never a roll day, and that the shares are shares.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from src.cointegration import reconcile, split_sample
from src.robustness import arms, roll_days
from tests import simulated
from tests.simulated import ALPHA, BETA, planted_panels

DAYS = simulated.weekdays(config.START, config.CUTOFF)
ROWS = [i for i in range(30, len(DAYS), 15) if i % 11 != 0]
BREAK = dt.date.fromisoformat(config.BREAK)
K = arms.K


def keyed(panels):
    return simulated.keyed(panels, reconcile.PANELS)


def ours(panels):
    return {k: v for k, v in keyed(panels).items() if k[1] == reconcile.PRESERVED}


def roll_table(gap: float = 0.0, rows=ROWS) -> pl.DataFrame:
    """A roll table in the shape of T2: the rows are shared out among three kinds in turn."""
    kinds = [
        ("SC", "observed_switch"),
        ("BZ=F", "assumed_expiry"),
        ("CL=F", "jump_detected"),
    ]
    return pl.DataFrame(
        {
            "series": [kinds[j % 3][0] for j in range(len(rows))],
            "roll_date": [DAYS[i] for i in rows],
            "method": [kinds[j % 3][1] for j in range(len(rows))],
            "roll_gap_pct": [gap if j % 3 == 0 else None for j in range(len(rows))],
        },
        schema_overrides={"roll_gap_pct": pl.Float64},
    )


def contaminated(rng, size: int) -> np.ndarray:
    """The planted system with a jump on each roll row that moves the two adjusting series against
    the lagged spread."""
    jump = np.zeros(size, dtype=bool)
    jump[ROWS] = True
    x = np.zeros((size, 3))
    shocks = rng.normal(size=(size, 3))
    for t in range(1, size):
        step = ALPHA * (BETA @ x[t - 1]) + shocks[t]
        if jump[t]:
            step = step + np.array([-1.0, 1.0, 0.0]) * 1.5 * (BETA @ x[t - 1])
        x[t] = x[t - 1] + step
    return x


@pytest.fixture(scope="module")
def clean():
    return ours(planted_panels(end=config.CUTOFF))


@pytest.fixture(scope="module")
def dirty():
    return ours(planted_panels(end=config.CUTOFF, make=contaminated))


def by_arm(rows):
    return {r["arm"]: r for r in rows}


def test_each_arm_marks_the_days_its_name_says():
    t2 = roll_table()
    counts = {a: len(roll_days.days_of(t2, s)) for a, s in roll_days.GROUPS.items()}
    third = len(ROWS) // 3
    assert counts["A every roll day"] == len(ROWS)
    assert counts["C SC rolls only"] == len(range(0, len(ROWS), 3))
    assert counts["D Brent and WTI rolls only"] == len(ROWS) - counts["C SC rolls only"]
    assert counts["B SC rolls and detected Brent and WTI rolls"] == counts[
        "C SC rolls only"
    ] + len(range(2, len(ROWS), 3))
    assert third > 10


def test_the_dummies_are_one_for_each_roll_day_in_the_window_and_none_before_the_lags():
    dates = DAYS[:200]
    days = {DAYS[30], DAYS[31], DAYS[100], dt.date(2099, 1, 1), DAYS[1]}
    d = roll_days.dummies(dates, days)
    assert d.shape == (200, 3)
    assert np.flatnonzero(d.sum(axis=1)).tolist() == [30, 31, 100]


def test_the_counts_of_dummies_are_the_rows_the_roll_days_step_on_after_the_first_lags(
    clean,
):
    """A roll day among the first `k + 1` rows of a window reaches no change the model estimates
    on, so it gets no dummy (`vecm_tests.impulse_columns`); every other roll day in the window
    has one, on its own row or, when the day is not a row, on the next."""
    t2 = roll_table()
    rows = by_arm(roll_days.arm_rows(clean, t2))
    windows = roll_days.window_pair(clean)
    for arm, selector in roll_days.GROUPS.items():
        days = roll_days.days_of(t2, selector)
        for window, field in (
            (split_sample.PRE, "n_dummy_pre"),
            (split_sample.POST, "n_dummy_post"),
        ):
            dates, _ = windows[window]
            stepped = {
                next(i for i, x in enumerate(dates) if x >= d)
                for d in days
                if dates[0] <= d <= dates[-1]
            }
            want = sum(i > K for i in stepped)
            assert rows[arm][field] == want, (arm, window)


def test_a_roll_day_that_is_not_a_row_steps_on_the_next_row():
    """Shanghai's calendar lacks some days that Brent and WTI roll on (its holidays); the step is then
    in the change that ends on the next row, so that is where the dummy goes, and a day outside the
    window has none."""
    dates = [d for d in DAYS[:60] if d != DAYS[33]]
    assert roll_days.stepped_rows(dates, {DAYS[33]}) == [33]
    assert dates[33] == DAYS[34]
    assert roll_days.stepped_rows(dates, {DAYS[33], DAYS[34]}) == [33]
    assert roll_days.stepped_rows(dates, {DAYS[59], DAYS[200], DAYS[-1]}) == [58]
    assert roll_days.stepped_rows(dates, {dt.date(2000, 1, 1)}) == []
    d = roll_days.dummies(dates, {DAYS[33], DAYS[40]})
    assert d.shape == (59, 2)
    assert np.flatnonzero(d[:, 0]).tolist() == [33]
    assert np.flatnonzero(d[:, 1]).tolist() == [39]


def test_with_no_roll_days_every_arm_is_the_headline(clean):
    t2 = roll_table().head(0)
    rows = by_arm(roll_days.arm_rows(clean, t2))
    head = rows["none (headline)"]
    for arm, r in rows.items():
        assert r["z"] == pytest.approx(head["z"], rel=1e-9), arm
        assert r["alpha_pre"] == pytest.approx(head["alpha_pre"], rel=1e-9), arm
        assert r["n_dummy_pre"] == 0 and r["n_dummy_post"] == 0


def test_the_headline_row_is_the_headline_cell_refitted(clean):
    row = by_arm(roll_days.arm_rows(clean, roll_table()))["none (headline)"]
    pre, post = (
        arms.headline_levels(
            split_sample.window_rows(clean, "Daily", w, split_sample.PRESERVED)
        )
        for w in (split_sample.PRE, split_sample.POST)
    )
    assert row["alpha_pre"] == arms.fit(pre, K)["alpha"]
    assert row["alpha_post"] == arms.fit(post, K)["alpha"]
    assert row["k_ar_diff"] == K


def test_removing_zero_gaps_changes_nothing_and_removing_real_ones_does(clean):
    zero = by_arm(roll_days.arm_rows(clean, roll_table(gap=0.0)))
    arm = "SC measured gaps removed from its level"
    assert zero[arm]["z"] == pytest.approx(zero["none (headline)"]["z"], rel=1e-9)
    real = by_arm(roll_days.arm_rows(clean, roll_table(gap=3.0)))
    assert real[arm]["alpha_pre"] != pytest.approx(
        real["none (headline)"]["alpha_pre"], rel=1e-3
    )


def test_holding_the_vector_recovers_the_planted_adjustment_where_the_headline_does_not(
    dirty,
):
    """The roll jumps load on the lagged spread, so the headline's alpha_SC before the closure is
    pulled away from the planted 0.2; with a dummy on each jump day and the vector held, it is not."""
    rows = by_arm(roll_days.arm_rows(dirty, roll_table()))
    planted = ALPHA[arms.SC]
    assert abs(rows["none (headline)"]["alpha_pre"] - planted) > 0.05
    for arm in ("A, vector held at the headline's", "A every roll day"):
        assert abs(rows[arm]["alpha_pre"] - planted) < 0.02, arm


def test_the_placebo_uses_as_many_dummies_as_arm_a_and_never_a_roll_day(
    clean, monkeypatch
):
    monkeypatch.setattr(roll_days, "PLACEBO_DRAWS", 12)
    t2 = roll_table()
    seen = []
    real = roll_days.fit

    def spy(y, k, exog=None, beta=None):
        seen.append(exog)
        return real(y, k, exog, beta)

    monkeypatch.setattr(roll_days, "fit", spy)
    reference = by_arm(roll_days.arm_rows(clean, t2))["A every roll day"]
    seen.clear()
    placebo = roll_days.placebo_row(clean, t2, reference)
    assert placebo["draws"] == 12 and len(seen) == 24
    assert placebo["n_dummy_pre"] == reference["n_dummy_pre"]
    assert placebo["n_dummy_post"] == reference["n_dummy_post"]
    dates = {w: arms.full_sample(clean)["date"].to_list() for w in (split_sample.PRE,)}
    every = roll_days.days_of(t2, roll_days.GROUPS["A every roll day"])
    frame_pre = split_sample.window_rows(
        clean, "Daily", split_sample.PRE, split_sample.PRESERVED
    )["date"].to_list()
    roll_rows_pre = set(roll_days.stepped_rows(frame_pre, every))
    for exog in seen[::2]:
        assert not roll_rows_pre & set(np.flatnonzero(exog.sum(axis=1)).tolist())
        assert exog.shape[1] == reference["n_dummy_pre"]
    assert dates
    assert placebo["alpha_pre_p05"] <= placebo["alpha_pre"] <= placebo["alpha_pre_p95"]
    assert 0 <= placebo["share_at_or_below"] <= 1


def test_the_placebo_is_reproducible_and_leaves_a_clean_adjustment_where_it_was(
    clean, monkeypatch
):
    monkeypatch.setattr(roll_days, "PLACEBO_DRAWS", 15)
    t2 = roll_table()
    ref = by_arm(roll_days.arm_rows(clean, t2))
    a = roll_days.placebo_row(clean, t2, ref["A every roll day"])
    b = roll_days.placebo_row(clean, t2, ref["A every roll day"])
    assert a == b
    assert abs(a["alpha_pre"] - ref["none (headline)"]["alpha_pre"]) < 0.06


def test_the_shares_are_shares_of_the_rows_and_of_the_numerator_before_the_war_only(
    clean,
):
    t2 = roll_table()
    rows = roll_days.share_rows(clean, t2)
    assert {r["arm"] for r in rows} == set(roll_days.SHARED)
    assert {r["window"] for r in rows} == {split_sample.PRE}
    every = pl.DataFrame(
        {
            "series": "SC",
            "roll_date": arms.full_sample(clean)["date"],
            "method": "observed_switch",
        }
    )
    full = {r["arm"]: r for r in roll_days.share_rows(clean, every)}
    assert full["any series"]["row_share"] == pytest.approx(1.0)
    assert full["any series"]["numerator_share"] == pytest.approx(1.0)
    assert full["Brent and WTI"]["row_share"] == 0.0
    none = {r["arm"]: r for r in roll_days.share_rows(clean, every.head(0))}
    assert none["any series"]["row_share"] == 0.0
    assert none["any series"]["numerator_share"] == 0.0


def test_the_placebo_share_counts_the_draws_at_or_below_the_reference(
    clean, monkeypatch
):
    """A reference above every placebo estimate has all of them at or below it, one below every
    estimate has none: the share is the fraction of draws no higher than the roll-day arm's."""
    monkeypatch.setattr(roll_days, "PLACEBO_DRAWS", 8)
    t2 = roll_table()
    above = roll_days.placebo_row(clean, t2, {"alpha_pre": 10.0})
    below = roll_days.placebo_row(clean, t2, {"alpha_pre": -10.0})
    assert above["share_at_or_below"] == 1.0
    assert below["share_at_or_below"] == 0.0


def test_the_held_arm_keeps_the_headline_vector_and_the_others_re_estimate_it(dirty):
    rows = by_arm(roll_days.arm_rows(dirty, roll_table()))
    head = rows["none (headline)"]["beta_sc_pre"]
    held = rows["A, vector held at the headline's"]
    assert (
        held["beta_sc_pre"] == head
        and held["beta_sc_post"] == rows["none (headline)"]["beta_sc_post"]
    )
    for arm in ("A every roll day", "C SC rolls only"):
        assert rows[arm]["beta_sc_pre"] != pytest.approx(head, abs=1e-9), arm


def test_the_share_of_rows_counts_a_roll_day_that_is_not_a_row_on_the_next_row(clean):
    """A roll day on a day Shanghai did not trade marks the next row, so the share of rows is the
    share of distinct rows marked, not of roll days that happen to be rows."""
    dates = roll_days.window_pair(clean)[split_sample.PRE][0]
    gone = next(d for d in DAYS if d not in set(dates) and dates[0] < d < dates[-1])
    one = pl.DataFrame(
        {"series": ["SC"], "roll_date": [gone], "method": ["observed_switch"]}
    )
    got = {r["arm"]: r for r in roll_days.share_rows(clean, one)}
    assert got["SC"]["row_share"] == pytest.approx(1 / (len(dates) - K - 1))
