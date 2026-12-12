"""Tests for the bootstrap of the headline cells' band model (src.tar.inference), THS-48.

Series are simulated with a planted band or none, so these prove the inference and not today's output
(`ARCHITECTURE.md` §9). The tests are small (few draws, a coarse grid, a short series): they check that the
bootstrap separates a band from a linear series, that its draws do not depend on how many processes run
them, and that every draw has its own stream.
"""

from __future__ import annotations

import numpy as np
import pytest

import config
from src.tar import inference

SIZE = 400
GRID = 40
REPS = 49
BLOCK = 20


def band(rng, size=SIZE, edge=2.0, rho=-0.4):
    """A random walk inside `[-edge, edge]` that reverts to the nearest edge outside."""
    z = np.zeros(size)
    for t in range(1, size):
        g = z[t - 1]
        z[t] = g + rho * (g - np.clip(g, -edge, edge)) + rng.normal()
    return z


def linear(rng, size=SIZE, phi=0.9):
    z = np.zeros(size)
    for t in range(1, size):
        z[t] = phi * z[t - 1] + rng.normal()
    return z


def run(z, ms=(1,), reps=REPS, workers=1, cell_index=0, **extra):
    return inference.run(
        z,
        k=1,
        ms=ms,
        cell_index=cell_index,
        reps=reps,
        workers=workers,
        trim=0.10,
        grid=GRID,
        block=BLOCK,
        **extra,
    )


def test_a_planted_band_rejects_linearity_and_the_unit_root_outside():
    """A band from -2 to 2 reverting at -0.4: the linearity p-value (the larger of the two schemes)
    and the p-value of the outside t statistic are under 5 per cent."""
    row = run(band(np.random.default_rng(config.SEED)))[1]
    assert row["p_sup_wald"] < 0.05
    assert row["p_t_out"] < 0.05


def test_a_linear_series_is_not_called_a_band_in_most_draws():
    """A persistent autoregression has no band: linearity is rejected in at most 2 of 6 draws (a
    5 per cent test, so three or more would be a one per cent event)."""
    rng = np.random.default_rng(config.SEED + 1)
    rejected = [run(linear(rng))[1]["p_sup_wald"] < 0.05 for _ in range(6)]
    assert sum(rejected) <= 2


def test_the_larger_of_the_two_schemes_is_the_linearity_p_value():
    row = run(band(np.random.default_rng(config.SEED + 2)))[1]
    assert row["p_sup_wald"] == max(
        row["p_sup_wald_stationary"], row["p_sup_wald_unit_root"]
    )
    for name in ("level", "lags", "intercept"):
        assert 0 < row[f"p_wald_{name}"] <= 1


def test_the_intervals_are_ordered_and_the_block_one_is_reported_beside_the_independent_one():
    row = run(band(np.random.default_rng(config.SEED + 3)))[1]
    assert row["lam_lo"] < row["lam_hi"]
    assert row["lam_lo_block"] < row["lam_hi_block"]


def test_the_draws_do_not_depend_on_the_number_of_workers():
    """Each draw is seeded by its own stream, so one worker (in process) and two give the same
    table to the last bit."""
    z = band(np.random.default_rng(config.SEED + 4))
    assert run(z, ms=(1, 2), reps=20, workers=1) == run(
        z, ms=(1, 2), reps=20, workers=2
    )


def test_every_cell_delay_kind_and_chunk_has_its_own_seed():
    """No two draws share a stream: the seeds of two cells, ten delays, the four kinds of draw and
    forty chunks are all distinct, and all begin with `config.SEED`."""
    seeds = [
        tuple(inference.seed(cell, m, kind, chunk))
        for cell in (0, 1)
        for m in range(1, 11)
        for kind in inference.KINDS
        for chunk in range(40)
    ]
    assert len(set(seeds)) == len(seeds) == 2 * 10 * 4 * 40
    assert {s[0] for s in seeds} == {config.SEED}


def test_the_interval_drops_runaway_draws_and_reports_their_share():
    """Draws that came back as nan (the simulated series ran away) are left out of the interval,
    and the share left out is reported; with no draw left there is no interval."""
    draws = [1.0, 2.0, 3.0, 4.0, np.nan, np.nan]
    low, high, dropped = inference.interval_of(draws)
    assert (low, high) == pytest.approx((1.15, 3.85))
    assert dropped == pytest.approx(2 / 6)
    low, high, dropped = inference.interval_of([np.nan, np.nan])
    assert np.isnan(low) and np.isnan(high) and dropped == 1.0


def test_the_interval_is_marked_unreliable_above_five_per_cent_dropped():
    assert not inference.unreliable(0.05, 0.0)
    assert inference.unreliable(0.0, 0.06)
    assert inference.unreliable(0.5, 0.5)


def test_a_row_carries_the_dropped_shares_and_the_reliability_flag():
    row = run(band(np.random.default_rng(config.SEED + 6)))[1]
    assert 0 <= row["lam_dropped"] <= 1 and 0 <= row["lam_dropped_block"] <= 1
    assert isinstance(row["lam_unreliable"], bool)


def stat(sup_wald=0.0, r2=0.0, t_in=0.0, t_out=0.0, level=0.0, lags=0.0, intercept=0.0):
    return {
        "sup_wald": sup_wald,
        "r2": r2,
        "t_in": t_in,
        "t_out": t_out,
        "wald": {"level": level, "lags": lags, "intercept": intercept},
    }


def test_each_statistic_is_read_against_the_null_it_belongs_to():
    """With hand-made draws every p-value is known. Linearity and the decomposition use both nulls (the
    larger p-value); the unit-root statistics (`r2`, `t_in`, `t_out`) only the unit-root one, where their
    null holds; a t statistic is a left-tail one, so a more negative draw is the extreme."""
    observed = stat(sup_wald=5, r2=5, t_in=-1, t_out=-3, level=5, lags=5, intercept=5)
    stationary = [
        stat(sup_wald=9, r2=9, t_in=-9, t_out=-9, level=9, lags=1, intercept=1)
    ] * 9
    unit_root = [
        stat(sup_wald=1, r2=1, t_in=-0.5, t_out=-5, level=1, lags=9, intercept=1)
    ] * 9
    draws = [1.0] * 9
    row = inference.summarise(
        observed,
        {
            "stationary": stationary,
            "unit_root": unit_root,
            "iid": draws,
            "block": draws,
        },
    )
    assert row["p_sup_wald_stationary"] == pytest.approx(1.0)
    assert row["p_sup_wald_unit_root"] == pytest.approx(1 / 10)
    assert row["p_sup_wald"] == pytest.approx(1.0)
    assert row["p_r2"] == pytest.approx(1 / 10)
    assert row["p_t_in"] == pytest.approx(1 / 10)
    assert row["p_t_out"] == pytest.approx(1.0)
    assert row["p_wald_level"] == pytest.approx(1.0)
    assert row["p_wald_lags"] == pytest.approx(1.0)
    assert row["p_wald_intercept"] == pytest.approx(1 / 10)


def test_the_independent_and_the_blocked_draws_hand_the_right_block_to_the_threshold(
    monkeypatch,
):
    """An `iid` chunk resamples one residual at a time and a `block` chunk in blocks of the length asked."""
    seen = []

    def fake(z, fitted, rng, trim, grid, block=1, limit=None):
        seen.append(block)
        return 1.0

    monkeypatch.setattr(inference.threshold, "lam_draw", fake)
    fitted = {"k": 1, "m": 1}
    for kind in ("iid", "block"):
        inference.draw((kind, None, fitted, [1], 2), trim=0.1, grid=40, block=BLOCK)
    assert seen == [1, 1, BLOCK, BLOCK]


def test_a_table_tag_gives_its_own_streams_and_the_default_is_the_first_tables():
    """T17's draws are seeded under `SEED_TAG`; another table passes its own tag, so the same cell and
    delay draw from different streams, and leaving the tag out changes nothing for T17 (THS-52)."""
    assert inference.seed(0, 1, "iid", 0) == inference.seed(
        0, 1, "iid", 0, inference.SEED_TAG
    )
    assert inference.seed(0, 1, "iid", 0, 32) != inference.seed(0, 1, "iid", 0)
    z = band(np.random.default_rng(config.SEED + 5))
    default = run(z, reps=20)
    assert run(z, reps=20, tag=inference.SEED_TAG) == default
    assert run(z, reps=20, tag=32) != default
