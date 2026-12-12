"""Tests for the minimum-variance hedge ratio and hedge effectiveness (core_lib.hedging), THS-59.

The method is proved on planted answers (`ARCHITECTURE.md` §9): a small case worked by hand, a long
simulated series with a known slope and a known R squared, and a bootstrap that must resample the
two legs together. Each test names the defect it guards.
"""

from __future__ import annotations

import numpy as np
import pytest

from core_lib import hedging

#: The hand-computed case: f = 0, 1, 2, 3 and e = 1, 3, 2, 5. Sxy = 5.5, Sxx = 5, so the slope is
#: 1.1 and the intercept 1.1; the residuals are -0.1, 0.8, -1.3, 0.6, so SSR = 2.7 against SST = 8.75,
#: R squared = 1 - 2.7 / 8.75 = 121 / 175, and s^2 = 2.7 / (4 - 2) = 1.35, se = sqrt(1.35 / 5).
SMALL_F = np.array([0.0, 1.0, 2.0, 3.0])
SMALL_E = np.array([1.0, 3.0, 2.0, 5.0])

#: The planted series: e = SLOPE * f + u with sd(f) = SD_F and sd(u) = SD_U, so the population
#: R squared is SLOPE^2 SD_F^2 / (SLOPE^2 SD_F^2 + SD_U^2).
SLOPE, SD_F, SD_U, N = 0.6, 0.02, 0.01, 20_000
PLANTED_R2 = SLOPE**2 * SD_F**2 / (SLOPE**2 * SD_F**2 + SD_U**2)


def planted(n: int = N, seed: int = 1):
    rng = np.random.default_rng(seed)
    f = rng.normal(0.0, SD_F, n)
    return SLOPE * f + rng.normal(0.0, SD_U, n), f


def test_the_hand_computed_case():
    """Slope, intercept, standard error and R squared of a case worked on paper.

    Guards the degrees of freedom of the residual variance (n - 2, a slope and a constant): with n - 1
    the standard error is sqrt(0.9 / 5), not sqrt(1.35 / 5), and this case is small enough to tell.
    """
    fit = hedging.hedge_regression(SMALL_E, SMALL_F)
    assert fit["ratio"] == pytest.approx(1.1, abs=1e-12)
    assert fit["intercept"] == pytest.approx(1.1, abs=1e-12)
    assert fit["se"] == pytest.approx(np.sqrt(1.35 / 5), abs=1e-12)
    assert fit["r_squared"] == pytest.approx(121 / 175, abs=1e-12)
    assert fit["effectiveness"] == pytest.approx(121 / 175, abs=1e-12)
    assert fit["nobs"] == 4


def test_the_ratio_is_the_slope_of_the_exposure_on_the_hedge_not_the_reverse():
    """Swapping the legs gives Cov / Var(e), a different number unless the variances are equal.

    Here Var(e) = 8.75 / 3 and Var(f) = 5 / 3, so the reverse slope is 5.5 / 8.75, not 1.1.
    """
    assert hedging.hedge_regression(SMALL_E, SMALL_F)["ratio"] != pytest.approx(
        hedging.hedge_regression(SMALL_F, SMALL_E)["ratio"], abs=1e-6
    )
    assert hedging.hedge_regression(SMALL_F, SMALL_E)["ratio"] == pytest.approx(
        5.5 / 8.75, abs=1e-12
    )


def test_a_planted_slope_and_r_squared_are_recovered():
    """On a long series the slope is the planted one within its standard error, the standard error
    is the textbook one, and the effectiveness is the planted R squared."""
    e, f = planted()
    fit = hedging.hedge_regression(e, f)
    assert abs(fit["ratio"] - SLOPE) < 4 * fit["se"]
    assert fit["se"] == pytest.approx(SD_U / (SD_F * np.sqrt(N)), rel=0.05)
    assert fit["effectiveness"] == pytest.approx(PLANTED_R2, abs=0.02)


def test_effectiveness_is_r_squared_and_the_squared_correlation():
    """At the minimum-variance ratio, one minus the ratio of hedged to unhedged variance is the R
    squared of the regression and the squared correlation of the legs (knowledge base F6)."""
    e, f = planted(n=500, seed=7)
    fit = hedging.hedge_regression(e, f)
    assert fit["effectiveness"] == pytest.approx(fit["r_squared"], abs=1e-12)
    assert fit["effectiveness"] == pytest.approx(
        np.corrcoef(e, f)[0, 1] ** 2, abs=1e-12
    )
    assert fit["effectiveness"] == pytest.approx(
        1 - fit["var_hedged"] / fit["var_unhedged"], abs=1e-12
    )
    assert hedging.effectiveness(e, f, fit["ratio"]) == pytest.approx(
        fit["effectiveness"], abs=1e-12
    )


def test_the_minimum_variance_ratio_minimises_the_hedged_variance():
    """Any other ratio leaves more variance, so its effectiveness is lower; a ratio far enough from
    the optimum makes it negative, which is a result and not an error (out of sample)."""
    e, f = planted(n=500, seed=3)
    best = hedging.hedge_regression(e, f)
    for other in (best["ratio"] - 0.1, best["ratio"] + 0.1, 0.0):
        assert hedging.effectiveness(e, f, other) < best["effectiveness"]
    assert hedging.effectiveness(e, f, 0.0) == pytest.approx(0.0, abs=1e-12)
    assert hedging.effectiveness(e, f, 4 * best["ratio"]) < 0


def test_the_inputs_are_checked():
    with pytest.raises(ValueError, match="same length"):
        hedging.hedge_regression(SMALL_E, SMALL_F[:3])
    with pytest.raises(ValueError, match="three"):
        hedging.hedge_regression(SMALL_E[:2], SMALL_F[:2])
    with pytest.raises(ValueError, match="finite"):
        hedging.hedge_regression(np.array([1.0, np.nan, 2.0, 3.0]), SMALL_F)


def test_the_bootstrap_resamples_the_two_legs_together():
    """The draws of the ratio centre on the planted slope.

    Guards the pairing: resampling each leg on its own breaks the covariance, and the draws then centre
    on zero, far outside a band that covers the planted slope.
    """
    e, f = planted(n=400, seed=11)
    draws = hedging.bootstrap_hedge(
        e, f, block=20, reps=199, seed=np.random.default_rng(5)
    )
    assert draws["ratio"].shape == (199,)
    assert draws["effectiveness"].shape == (199,)
    lo, hi = np.quantile(draws["ratio"], [0.05, 0.95])
    assert lo < SLOPE < hi
    assert lo > 0.4
    assert np.all((draws["effectiveness"] >= 0) & (draws["effectiveness"] <= 1))


def test_the_bootstrap_is_reproducible_from_its_seed():
    e, f = planted(n=200, seed=2)
    one = hedging.bootstrap_hedge(
        e, f, block=20, reps=50, seed=np.random.default_rng(9)
    )
    two = hedging.bootstrap_hedge(
        e, f, block=20, reps=50, seed=np.random.default_rng(9)
    )
    other = hedging.bootstrap_hedge(
        e, f, block=20, reps=50, seed=np.random.default_rng(10)
    )
    np.testing.assert_array_equal(one["ratio"], two["ratio"])
    assert not np.array_equal(one["ratio"], other["ratio"])


def test_a_block_length_of_one_is_the_independent_bootstrap():
    """Block 1 draws rows one at a time, so its draws differ from those of long blocks on a series
    whose errors are persistent: the long blocks keep the persistence and spread the draws wider."""
    rng = np.random.default_rng(4)
    n = 600
    f = rng.normal(0, 1, n)
    u = np.zeros(n)
    shocks = rng.normal(0, 1, n)
    for t in range(1, n):
        u[t] = 0.9 * u[t - 1] + shocks[t]
    f_persistent = np.zeros(n)
    for t in range(1, n):
        f_persistent[t] = 0.9 * f_persistent[t - 1] + f[t]
    e = 0.5 * f_persistent + u
    iid = hedging.bootstrap_hedge(e, f_persistent, 1, 499, np.random.default_rng(1))
    blocks = hedging.bootstrap_hedge(e, f_persistent, 50, 499, np.random.default_rng(1))
    assert np.std(blocks["ratio"]) > 1.2 * np.std(iid["ratio"])
