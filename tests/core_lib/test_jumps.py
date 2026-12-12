"""Tests for the generic jump detector (core_lib.jumps).

`core_lib` holds methods that must work on any time series, so every test here
runs on SIMULATED data with a planted answer (`ARCHITECTURE.md` §9): an outlier the
detector has to find, and pure noise it must not flag. Nothing here knows about
oil, contracts or exchanges -- the roll calendar that does is `src.ingest.rolls`, whose
tests live in `tests/ingest/test_rolls.py`.

Split out of `tests/ingest/test_rolls.py` on 2026-10-06, when `core_lib/rolls.py` was
renamed `core_lib/jumps.py` to stop it colliding with `src/ingest/rolls.py`. One test
file covering two packages was part of the same confusion.
"""

from __future__ import annotations

import datetime as dt

import numpy as np

from core_lib.jumps import detect_jump_near, modified_z_scores


def test_modified_z_scores_flags_a_planted_outlier():
    rng = np.random.default_rng(0)
    values = rng.normal(0, 0.01, size=200)
    values[100] = 0.5  # a planted, obvious outlier
    z = modified_z_scores(values)
    assert np.abs(z[100]) > 10
    assert np.abs(z).argmax() == 100


def test_detect_jump_near_finds_a_planted_roll_gap():
    rng = np.random.default_rng(1)
    n = 300
    dates = [dt.date(2020, 1, 1) + dt.timedelta(days=i) for i in range(n)]
    returns = rng.normal(0, 0.005, size=n)
    returns[150] = 0.08  # a planted roll gap, far larger than the ambient noise
    result = detect_jump_near(
        dates, returns, candidate=dates[150], window=5, z_thresh=4.0
    )
    assert result["detected"]
    assert result["flagged_date"] == dates[150]


def test_detect_jump_near_does_not_flag_pure_noise():
    rng = np.random.default_rng(2)
    n = 300
    dates = [dt.date(2020, 1, 1) + dt.timedelta(days=i) for i in range(n)]
    returns = rng.normal(0, 0.01, size=n)
    result = detect_jump_near(
        dates, returns, candidate=dates[150], window=5, z_thresh=4.0
    )
    assert not result["detected"]
