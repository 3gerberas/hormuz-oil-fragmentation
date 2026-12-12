"""Tests for the unit-root suite and its verdict (core_lib.integration), THS-33.

Every series here is simulated with a known answer, so these prove the method
and not today's output (`ARCHITECTURE.md` §9). The suite is not deterministic in
its verdict on a single draw: ADF and KPSS have a 5 per cent size and finite
power, so the tests ask for the right answer in most draws and for the wrong
extreme in none, which is what the rule promises.
"""

from __future__ import annotations

import numpy as np
import pytest

import config
from core_lib import integration

N = 500
DRAWS = 30


def draws(make):
    """`DRAWS` independent series, seeded from the project seed."""
    rng = np.random.default_rng(config.SEED)
    return [make(rng) for _ in range(DRAWS)]


def random_walk(rng):
    return np.cumsum(rng.normal(size=N))


def stationary(rng, phi=0.5):
    y = np.zeros(N)
    shocks = rng.normal(size=N)
    for t in range(1, N):
        y[t] = phi * y[t - 1] + shocks[t]
    return y


def reading(y, method="bic"):
    t = integration.unit_root_tests(y, trend="c", method=method, zivot_andrews=False)
    return integration.verdict(t["adf_p"], t["pp_p"], t["dfgls_p"], t["kpss_p"])


@pytest.mark.parametrize("method", ["bic", "aic"])
def test_random_walks_are_read_as_i1_and_never_as_i0(method):
    out = [reading(y, method) for y in draws(random_walk)]
    assert out.count("I(1)") >= 0.6 * DRAWS
    assert "I(0)" not in out


@pytest.mark.parametrize("method", ["bic", "aic"])
def test_a_stationary_ar1_is_read_as_i0_and_never_as_i1(method):
    out = [reading(y, method) for y in draws(stationary)]
    assert out.count("I(0)") >= 0.8 * DRAWS
    assert "I(1)" not in out


def test_a_random_walks_first_difference_is_stationary():
    """The I(2) check the table reports: differences of an I(1) are I(0)."""
    out = [reading(np.diff(y)) for y in draws(random_walk)]
    assert out.count("I(0)") >= 0.8 * DRAWS
    assert "I(1)" not in out


@pytest.mark.parametrize(
    ("p", "expected"),
    [
        # All three unit-root tests fail to reject, KPSS rejects.
        ((0.40, 0.55, 0.30, 0.01), "I(1)"),
        # All three reject, KPSS does not.
        ((0.01, 0.01, 0.02, 0.10), "I(0)"),
        # Nothing rejects anywhere: the data are uninformative.
        ((0.40, 0.55, 0.30, 0.10), "ambiguous"),
        # Everything rejects: stationarity and a unit root both ruled out.
        ((0.01, 0.01, 0.02, 0.01), "ambiguous"),
        # One unit-root test out of three rejects, so no majority is allowed.
        ((0.40, 0.55, 0.03, 0.01), "ambiguous"),
    ],
)
def test_the_four_outcomes_of_the_pre_registered_rule(p, expected):
    assert integration.verdict(*p) == expected


def test_a_dfgls_p_of_0_0496_is_a_rejection():
    """Zanatta's Table 3.2 reports DF-GLS p of 0.0496 and the text says no
    rejection. The rule is written so that this cannot be read as I(1).
    """
    assert integration.verdict(0.40, 0.55, 0.0496, 0.01) == "ambiguous"


@pytest.mark.parametrize("method", ["bic", "aic"])
def test_zivot_andrews_places_a_planted_break_exactly(method):
    """A level shift of 100 shock standard deviations at observation 300 of a
    stationary series. The estimated break must be observation 300 itself, not
    near it: that pins what `za_break` indexes, the first observation of the new
    regime, and an off-by-one in reading arch's private statistics would fail.
    """
    rng = np.random.default_rng(config.SEED)
    y = np.zeros(N)
    shocks = rng.normal(scale=0.1, size=N)
    for t in range(1, N):
        y[t] = 0.3 * y[t - 1] + shocks[t]
    y += np.where(np.arange(N) >= 300, 10.0, 0.0)

    t = integration.unit_root_tests(y, trend="c", method=method)

    assert t["za_p"] < 0.05
    assert t["za_break"] == 300


def test_every_test_reports_a_statistic_a_p_value_a_critical_value_and_a_lag():
    """`PROPOSAL.md` §10: every reported number has a critical value."""
    t = integration.unit_root_tests(random_walk(np.random.default_rng(config.SEED)))
    for prefix in ("adf", "pp", "dfgls", "kpss", "za"):
        for field in ("stat", "p", "cv5", "lag"):
            assert f"{prefix}_{field}" in t
    assert "za_break" in t


def test_fixed_lag_tests_agree_with_an_independent_implementation():
    """`fixed_lag_tests` at a given lag gives statsmodels' ADF and KPSS at that lag.

    The replication of Liao and Wang (2026) rests on this: their level statistics are reproduced to the
    third decimal only with a lag of 7 in all three tests, and a different regression or bandwidth would
    miss them without any error.
    """
    from statsmodels.tsa.stattools import adfuller, kpss

    for y in draws(random_walk)[:5]:
        out = integration.fixed_lag_tests(y, lags=7)
        assert out["adf_stat"] == pytest.approx(
            adfuller(y, maxlag=7, regression="c", autolag=None)[0], abs=1e-8
        )
        assert out["kpss_stat"] == pytest.approx(
            kpss(y, regression="c", nlags=7, result_object=False)[0], abs=1e-8
        )
        assert out["adf_lag"] == out["pp_lag"] == out["kpss_lag"] == 7


def test_fixed_lag_tests_tell_a_random_walk_from_a_stationary_series():
    """A planted unit root is not rejected by ADF and is rejected by KPSS, and a planted AR(1) the reverse."""
    walk = [integration.fixed_lag_tests(y, 7) for y in draws(random_walk)]
    ar1 = [integration.fixed_lag_tests(y, 7) for y in draws(stationary)]
    assert np.mean([r["adf_stat"] > -2.86 for r in walk]) > 0.8
    assert np.mean([r["kpss_stat"] > 0.463 for r in walk]) > 0.8
    assert all(r["adf_stat"] < -2.86 and r["pp_stat"] < -2.86 for r in ar1)
    assert np.mean([r["kpss_stat"] < 0.463 for r in ar1]) > 0.8
