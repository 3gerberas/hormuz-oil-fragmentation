"""Tests for the rolling adjustment of Shanghai crude and its figure (src.cointegration.rolling), THS-55.

No test reads `data/processed/` or the committed tables. The panels are synthetic
with a planted answer: three series with one relation, Shanghai adjusting to it (0.2) up to the
closure and not after it, so the rolling estimate must fall and the last window, which is the
sample after the closure, must be the headline model's estimate on those rows. The bootstrap tests
are small (few draws).
"""

from __future__ import annotations

import datetime as dt
from itertools import pairwise

import matplotlib
import numpy as np
import polars as pl
import pytest

import config
from core_lib import vecm_tests
from src.cointegration import headline, johansen, reconcile, rolling, split_sample
from src.common import style
from tests import simulated
from tests.simulated import ALPHA, BETA, planted_panels

matplotlib.use("Agg")

REPS = 15
BREAK = dt.date.fromisoformat(config.BREAK)
SPIKE = dt.date.fromisoformat(config.WTI_NEGATIVE_SETTLEMENT)
SC = johansen.SERIES.index("sc_usd")
AFTER = ALPHA * np.array([1.0, 0.0, 1.0])


def falling(rng, size):
    """Three series, one relation `x1 - x2`: Shanghai (the second) adjusts to it at 0.2 up to the
    end of the pre-war window and not after it, Brent at -0.3 throughout."""
    at = len(simulated.weekdays(config.START, config.PREWAR_END))
    x = np.zeros((size, 3))
    shocks = rng.normal(size=(size, 3))
    for t in range(1, size):
        alpha = ALPHA if t < at else AFTER
        x[t] = x[t - 1] + alpha * (BETA @ x[t - 1]) + shocks[t]
    return x


@pytest.fixture(scope="module")
def panels() -> dict:
    raw = planted_panels(outlier=30.0, end=config.CUTOFF, make=falling)
    return simulated.keyed(raw, reconcile.PANELS)


@pytest.fixture(scope="module")
def frame(panels) -> pl.DataFrame:
    return reconcile.cell_rows(
        panels, reconcile.DAILY, reconcile.FULL, reconcile.PRESERVED
    )


@pytest.fixture(scope="module")
def table(panels) -> pl.DataFrame:
    return rolling.build(panels, reps=REPS, workers=1)


def test_the_window_is_the_sample_after_the_closure_and_the_step_is_half_of_it(frame):
    width = rolling.width_of(frame)
    assert width == sum(d >= BREAK for d in frame["date"].to_list())
    assert rolling.step_of(width) == width // 2 and rolling.step_of(147) == 73


def test_the_windows_are_laid_back_from_the_last_row_at_half_a_window(frame):
    """Every window has the width, the last ends at the last row, consecutive ends are a half
    window apart, and there is no room for another window before the first."""
    width = rolling.width_of(frame)
    spans = rolling.windows(frame.height, width)
    step = rolling.step_of(width)
    assert all(end - start == width for start, end in spans)
    assert spans[-1][1] == frame.height
    ends = [end for _, end in spans]
    assert all(b - a == step for a, b in pairwise(ends))
    assert spans[0][0] >= 0 and spans[0][0] - step < 0
    assert len(spans) == (frame.height - width) // step + 1


def test_the_last_window_is_the_sample_after_the_closure_and_no_other_is(frame, table):
    dates = frame["date"].to_list()
    first_after = next(d for d in dates if d >= BREAK)
    last = table.row(table.height - 1, named=True)
    assert last["start"] == first_after and last["end"] == dates[-1]
    assert last["nobs"] == rolling.width_of(frame)
    assert table["after_break"].to_list() == [False] * (table.height - 1) + [True]
    assert not last["straddles_break"]


def test_a_window_is_flagged_as_straddling_the_closure_and_as_holding_the_negative_day(
    table,
):
    for row in table.iter_rows(named=True):
        assert row["straddles_break"] == (row["start"] < BREAK <= row["end"])
        assert row["negative_day"] == (row["start"] <= SPIKE <= row["end"])
    assert table["straddles_break"].sum() >= 1 and table["negative_day"].sum() >= 1


def test_the_flags_are_right_on_the_days_that_bound_a_window():
    """The closure day belongs to the sample after it, so a window ending on it straddles and one
    starting on it lies wholly after; a window that starts or ends on the negative day holds it."""
    day = dt.timedelta(days=1)
    assert rolling.flags(BREAK - 5 * day, BREAK)["straddles_break"]
    assert not rolling.flags(BREAK - 5 * day, BREAK - day)["straddles_break"]
    assert not rolling.flags(BREAK, BREAK + 5 * day)["straddles_break"]
    assert rolling.flags(BREAK, BREAK + 5 * day)["after_break"]
    assert not rolling.flags(BREAK - day, BREAK + 5 * day)["after_break"]
    assert rolling.flags(SPIKE - 5 * day, SPIKE)["negative_day"]
    assert rolling.flags(SPIKE, SPIKE + 5 * day)["negative_day"]
    assert not rolling.flags(SPIKE - 5 * day, SPIKE - day)["negative_day"]
    assert not rolling.flags(SPIKE + day, SPIKE + 5 * day)["negative_day"]


def test_the_last_window_reproduces_the_headline_estimate_in_both_arms(panels, table):
    """The sample after the closure is a window, so its estimate is the headline model's on
    those rows; with the vector held it is the common-vector arm of the headline test."""
    post = split_sample.window_rows(
        panels, reconcile.DAILY, split_sample.POST, split_sample.PRESERVED
    )
    pre = split_sample.window_rows(
        panels, reconcile.DAILY, split_sample.PRE, split_sample.PRESERVED
    )
    y_post = post.select(johansen.series_of("USD")).to_numpy()
    y_pre = pre.select(johansen.series_of("USD")).to_numpy()
    own = headline.estimate(y_post, rolling.K)
    beta_pre = headline.estimate(y_pre, rolling.K)["beta"]
    common = vecm_tests.ecm_given_beta(y_post, rolling.K, beta_pre)
    last = table.row(table.height - 1, named=True)
    assert last["alpha_own"] == pytest.approx(own["alpha"][SC], rel=1e-9)
    assert last["se_own"] == pytest.approx(own["alpha_se"][SC], rel=1e-9)
    assert last["alpha_fixed"] == pytest.approx(common["alpha"][SC], rel=1e-9)
    assert last["beta_sc_own"] == pytest.approx(own["beta"][SC], rel=1e-9)


def test_the_own_arm_re_estimates_the_vector_in_every_draw_and_the_fixed_arm_never_does(
    panels, frame, monkeypatch
):
    """With 6 draws a band that re-estimates the vector runs the reduced-rank regression in each, so
    the two bands of the own arm run it at least 12 times and the fixed arm adds none: an own arm that
    held the vector would run it a handful of times, a fixed arm that re-estimated it would add as
    many again."""
    pre = split_sample.window_rows(
        panels, reconcile.DAILY, split_sample.PRE, split_sample.PRESERVED
    )
    beta_pre = headline.estimate(
        pre.select(johansen.series_of("USD")).to_numpy(), rolling.K
    )["beta"]
    levels = frame.select(johansen.series_of("USD")).to_numpy()[
        -rolling.width_of(frame) :
    ]
    real = vecm_tests.reduced_rank_beta
    calls = []

    def counting(*args, **kwargs):
        calls.append(1)
        return real(*args, **kwargs)

    monkeypatch.setattr(vecm_tests, "reduced_rank_beta", counting)
    reps = 6
    rolling.estimate_window((0, levels, beta_pre), reps=reps, block=5)
    assert 2 * reps <= len(calls) < 4 * reps


def test_every_band_surrounds_its_estimate_and_the_two_kinds_of_draw_differ(table):
    for arm in rolling.ARMS:
        alpha = table[f"alpha_{arm}"]
        assert (table[f"lo_{arm}"] < alpha).all() and (alpha < table[f"hi_{arm}"]).all()
        assert (table[f"lo_{arm}_iid"] < alpha).all()
        assert (alpha < table[f"hi_{arm}_iid"]).all()
        assert (table[f"lo_{arm}"] != table[f"lo_{arm}_iid"]).any()
        assert (table[f"valid_{arm}"] > 0).all()


def test_a_planted_fall_in_adjustment_shows_in_both_arms(table):
    """Shanghai adjusts at 0.2 until the closure and at 0 after it: the windows before the
    closure average well above the last window, in the arm that re-estimates the vector and in
    the one that holds it."""
    before = table.filter(~pl.col("straddles_break") & ~pl.col("after_break"))
    last = table.row(table.height - 1, named=True)
    for arm in rolling.ARMS:
        assert before[f"alpha_{arm}"].mean() > last[f"alpha_{arm}"] + 0.08
        assert before[f"alpha_{arm}"].mean() == pytest.approx(ALPHA[SC], abs=0.1)


def test_the_table_does_not_depend_on_the_number_of_workers(panels, table):
    """Each window, arm and kind of draw has its own seed, so one process or two give one table."""
    two = rolling.build(panels, reps=REPS, workers=2)
    assert two.equals(table)


def test_every_window_arm_and_kind_has_its_own_stream_in_this_tables_namespace():
    seeds = {
        tuple(rolling.seed(i, arm, kind))
        for i in range(30)
        for arm in rolling.ARMS
        for kind in rolling.KINDS
    }
    assert len(seeds) == 30 * len(rolling.ARMS) * len(rolling.KINDS)
    assert rolling.SEED_TAG not in (17, 32)
    assert all(s[:2] == (config.SEED, rolling.SEED_TAG) for s in seeds)


def test_the_published_keys_are_read_from_the_table(table):
    keys = rolling.scalars(table)
    last = table.row(table.height - 1, named=True)
    before = table.filter(~pl.col("straddles_break") & ~pl.col("after_break"))
    assert keys["rolling_windows"] == table.height
    assert keys["rolling_width"] == table["nobs"][0]
    assert keys["rolling_step"] == rolling.step_of(keys["rolling_width"])
    assert keys["rolling_straddling"] == table["straddles_break"].sum()
    assert keys["rolling_negative_day"] == table["negative_day"].sum()
    assert keys["rolling_prewar_windows"] == before.height
    assert keys["rolling_last_alpha"] == last["alpha_own"]
    assert keys["rolling_last_lo"] == last["lo_own"]
    assert keys["rolling_last_hi_iid"] == last["hi_own_iid"]
    assert keys["rolling_last_alpha_fixed"] == last["alpha_fixed"]
    assert keys["rolling_last_lo_iid_fixed"] == last["lo_fixed_iid"]
    assert keys["rolling_last_beta_sc"] == last["beta_sc_own"]
    assert keys["rolling_prewar_alpha_min"] == before["alpha_own"].min()
    assert keys["rolling_prewar_alpha_max_fixed"] == before["alpha_fixed"].max()
    assert keys["rolling_prewar_positive"] == (before["lo_own"] > 0).sum()
    assert keys["rolling_prewar_positive_fixed"] == (before["lo_fixed"] > 0).sum()
    assert (
        keys["rolling_prewar_below_last"]
        == (before["alpha_own"] <= last["alpha_own"]).sum()
    )
    assert (
        keys["rolling_prewar_below_last_fixed"]
        == (before["alpha_fixed"] <= last["alpha_fixed"]).sum()
    )
    assert (
        keys["rolling_reps"] == config.N_BOOT and keys["rolling_block"] == config.BLOCK
    )
    assert (
        keys["rolling_k"] == johansen.HEADLINE_LAGS and keys["rolling_level_pct"] == 90
    )


@pytest.fixture(scope="module")
def figure(table):
    style.apply()
    fig = rolling.figure_alpha(table)
    yield fig
    matplotlib.pyplot.close(fig)


def hollow(ax):
    return [
        line
        for line in ax.lines
        if line.get_marker() == "o" and line.get_markerfacecolor() == "white"
    ]


def purple(ax):
    return [
        line
        for line in ax.lines
        if line.get_markerfacecolor() == style.NEGATIVE_DAY_COLOUR
    ]


def test_the_figure_has_a_panel_for_each_arm_with_a_shaded_band_and_the_break_marked(
    figure,
):
    assert len(figure.axes) == 2
    for ax in figure.axes:
        assert len(ax.collections) == 1
        assert ax.get_ylabel()
        assert any(line.get_linestyle() == "--" for line in ax.lines)


def test_the_figure_marks_each_kind_of_window_and_derives_its_legend_from_the_settings(
    table, figure
):
    straddle = table["straddles_break"].to_numpy()
    spike = table["negative_day"].to_numpy()
    for ax in figure.axes:
        assert len(hollow(ax)) == int((straddle & ~spike).sum())
        assert len(purple(ax)) == int(spike.sum())
        squares = [line for line in ax.lines if line.get_marker() == "s"]
        assert len(squares) == int(not spike[-1])
    assert len(figure.legends) == 1
    legend = [t.get_text() for t in figure.legends[0].get_texts()]
    assert any(f"mean length {config.BLOCK}" in text for text in legend)
    assert any("independent draws" in text for text in legend)
    assert any("straddles" in text for text in legend)
