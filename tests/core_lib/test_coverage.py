"""Tests for value at risk, expected shortfall and the coverage backtests (core_lib.coverage).

Every test runs on simulated or hand-built data with a planted answer (`ARCHITECTURE.md` §9): a
quantile known in closed form, a statistic computed by hand, a hit stream drawn at a known rate or
from a Markov chain with known transition probabilities. Nothing here knows about oil.

Two traps shaped the fixtures. A transition table of a binary stream is nearly symmetric (`n01` and
`n10` differ by at most one), so a test that only asks "does it reject" lets swapped counts and
flipped comparisons survive; the small hand-built stream below has `n01 != n10` and `n00 != n11`
and its counts are asserted exactly. And a planted stream on which nothing rejects makes a
rejection test vacuous, so every "rejects" fixture is paired with a "does not reject" one on the
same sample size.
"""

from __future__ import annotations

import warnings

import numpy as np
import pytest
from scipy.stats import binom, norm

from core_lib.coverage import (
    binomial_excess,
    bootstrap_risk,
    conditional_coverage,
    exceedances,
    expected_shortfall,
    independence,
    kupiec,
    risk_draws,
    value_at_risk,
)


def bernoulli(n: int, rate: float, seed: int) -> np.ndarray:
    """Independent hits at `rate`."""
    return (np.random.default_rng(seed).random(n) < rate).astype(int)


def markov(n: int, p01: float, p11: float, seed: int) -> np.ndarray:
    """A first-order Markov hit stream: a hit after a quiet day with probability `p01`, a hit
    after a hit with probability `p11`. With `p11 > p01` the hits cluster."""
    u = np.random.default_rng(seed).random(n)
    h = np.zeros(n, dtype=int)
    for t in range(1, n):
        h[t] = int(u[t] < (p11 if h[t - 1] else p01))
    return h


# --- historical-simulation VaR and expected shortfall ------------------------------------------


def test_value_at_risk_and_shortfall_on_a_hand_built_sample():
    """On -10, -9, ..., 10 the 5 per cent quantile sits exactly on the second-smallest value
    (position 0.05 * 20 = 1 under linear interpolation), so VaR95 is 9 and the tail is {-10, -9},
    whose mean loss is 9.5. The tail includes the value equal to the cut-off: with a strict
    comparison it would be {-10} alone and ES would be 10."""
    r = np.arange(-10.0, 11.0)
    assert value_at_risk(r, 0.95) == pytest.approx(9.0)
    assert expected_shortfall(r, 0.95) == pytest.approx(9.5)


def test_value_at_risk_and_shortfall_match_the_normal_closed_form():
    """For N(mu, sigma^2) at level 1 - a, VaR = -(mu + z_a sigma) and ES = -mu + sigma phi(z_a)/a.
    A non-zero mean makes a quantile read from the wrong tail land far from the answer."""
    mu, sigma = 0.002, 0.02
    r = np.random.default_rng(1).normal(mu, sigma, 200_000)
    for level in (0.95, 0.99):
        a = 1 - level
        z = norm.ppf(a)
        assert value_at_risk(r, level) == pytest.approx(-(mu + z * sigma), rel=0.02)
        assert expected_shortfall(r, level) == pytest.approx(
            -mu + sigma * norm.pdf(z) / a, rel=0.02
        )
        assert expected_shortfall(r, level) >= value_at_risk(r, level)


def test_value_at_risk_rejects_a_level_outside_zero_and_one():
    with pytest.raises(ValueError):
        value_at_risk(np.zeros(10), 95)


def test_bootstrap_risk_matches_the_quantile_standard_error_and_covers_the_truth():
    """On 2,000 normal draws the bootstrap standard error of VaR95 is close to the asymptotic one
    of a sample quantile, sqrt(a(1 - a)/n) / f(q); over 40 independent samples the 90 per cent
    intervals of VaR and ES cover the closed-form values in about nine cases in ten; and the same
    seed, or a generator made from it, gives the same draws."""
    sigma, level, n = 0.02, 0.95, 2000
    a = 1 - level
    z = norm.ppf(a)
    true_var, true_es = -z * sigma, sigma * norm.pdf(z) / a
    r = np.random.default_rng(2).normal(0, sigma, n)
    out = bootstrap_risk(r, level, block=20, reps=1000, seed=7)
    assert out["var"] == value_at_risk(r, level)
    assert out["es"] == expected_shortfall(r, level)
    assert out["var_low"] < out["var"] < out["var_high"]
    assert out["es_low"] < out["es"] < out["es_high"]
    asymptotic = np.sqrt(a * (1 - a) / n) / (norm.pdf(z) / sigma)
    assert out["var_se"] == pytest.approx(asymptotic, rel=0.3)
    assert out["reps"] == 1000
    again = bootstrap_risk(r, level, block=20, reps=1000, seed=np.random.default_rng(7))
    assert again == out
    other = bootstrap_risk(r, level, block=20, reps=1000, seed=8)
    assert other["var_se"] != out["var_se"]
    covered = np.zeros(2, dtype=int)
    for s in range(40):
        b = bootstrap_risk(
            np.random.default_rng(100 + s).normal(0, sigma, n), level, 20, 200, s
        )
        covered += [
            b["var_low"] < true_var < b["var_high"],
            b["es_low"] < true_es < b["es_high"],
        ]
    assert (covered >= 28).all() and (covered <= 40).all()


def test_risk_draws_are_the_draws_the_standard_errors_come_from():
    """`bootstrap_risk` is the point estimate and the summary of these draws, so its standard errors
    are their standard deviations, and a stage that needs the draws themselves (the difference of
    two windows' shortfalls) takes the same stream. One column is the VaR and one the shortfall."""
    r = np.random.default_rng(3).normal(0, 0.02, 300)
    draws = risk_draws(r, 0.95, block=20, reps=200, seed=5)
    out = bootstrap_risk(r, 0.95, block=20, reps=200, seed=5)
    assert draws.shape == (200, 2)
    assert draws[:, 0].std(ddof=1) == out["var_se"]
    assert draws[:, 1].std(ddof=1) == out["es_se"]
    assert (draws[:, 1] >= draws[:, 0]).all()
    assert np.array_equal(draws, risk_draws(r, 0.95, 20, 200, np.random.default_rng(5)))
    assert not np.array_equal(draws, risk_draws(r, 0.95, 20, 200, 6))


# --- the hit sequence --------------------------------------------------------------------------


def test_exceedances_count_only_losses_beyond_the_var():
    """A hit is a return below minus the VaR. A return equal to it is not a hit, and a large gain
    is not one either."""
    r = np.array([-0.03, -0.02, -0.01, 0.05, -0.0201])
    assert exceedances(r, 0.02).tolist() == [1, 0, 0, 0, 1]
    assert exceedances(r, np.array([0.04, 0.01, 0.02, 0.01, 0.03])).tolist() == [
        0,
        1,
        0,
        0,
        0,
    ]


# --- Kupiec ------------------------------------------------------------------------------------


def test_kupiec_matches_a_hand_computed_statistic():
    """T = 20, x = 3, nominal rate 0.05 (level 0.95), observed rate 0.15. By hand, with
    ln 0.95 = -0.051293, ln 0.05 = -2.995732, ln 0.85 = -0.162519, ln 0.15 = -1.897120:

        null  = 17(-0.051293) + 3(-2.995732) = -0.871989 - 8.987197 = -9.859186
        alt   = 17(-0.162519) + 3(-1.897120) = -2.762823 - 5.691360 = -8.454183
        LR_uc = -2(null - alt) = 2.810006 with the logarithms above, 2.810002 at full precision

    and its chi-squared(1) p-value is 0.0937. The rate is not 0.5, so swapping the hit and
    no-hit counts gives a different number."""
    hits = np.zeros(20, dtype=int)
    hits[[2, 9, 15]] = 1
    out = kupiec(hits, 0.95)
    assert out["stat"] == pytest.approx(2.810002, abs=1e-6)
    assert out["p_value"] == pytest.approx(0.0937, abs=1e-4)
    assert (out["n"], out["exceedances"]) == (20, 3)
    assert out["expected"] == pytest.approx(1.0)
    assert out["rate"] == pytest.approx(0.15)


def test_kupiec_rejects_a_wrong_rate_in_either_direction_and_not_the_right_one():
    """Hits at twice and at a fifth of the nominal 5 per cent on 1,000 days are rejected; hits at
    the nominal rate are not, and over 400 such streams the test rejects close to 5 per cent of
    the time."""
    assert kupiec(bernoulli(1000, 0.10, 3), 0.95)["p_value"] < 0.001
    assert kupiec(bernoulli(1000, 0.01, 4), 0.95)["p_value"] < 0.001
    assert kupiec(bernoulli(1000, 0.05, 5), 0.95)["p_value"] > 0.05
    size = np.mean(
        [kupiec(bernoulli(1000, 0.05, s), 0.95)["p_value"] < 0.05 for s in range(400)]
    )
    assert 0.02 < size < 0.09


def test_kupiec_handles_zero_and_all_exceedances_without_a_division_by_zero():
    """With no hit LR_uc = -2T ln(1 - p) (51.29 at T = 500, p = 0.05); with every day a hit it is
    -2T ln p. Neither may warn."""
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        none = kupiec(np.zeros(500, dtype=int), 0.95)
        every = kupiec(np.ones(500, dtype=int), 0.95)
    assert none["stat"] == pytest.approx(-2 * 500 * np.log(0.95))
    assert none["stat"] == pytest.approx(51.29, abs=0.01)
    assert none["exceedances"] == 0
    assert every["stat"] == pytest.approx(-2 * 500 * np.log(0.05))


def test_kupiec_has_almost_no_power_on_147_days_at_99_per_cent():
    """Records, by exact enumeration over the binomial, how little the test can see on a window of
    147 trading days at 99 per cent, where 1.47 exceedances are expected.

    It rejects at 5 per cent only for 5 or more exceedances. Zero exceedances, a model far too
    cautious, cannot be rejected (p of 0.086). The true size is 1.7 per cent, and against a model
    whose true rate is twice the nominal (2 per cent) the test rejects 17 per cent of the time, and
    against three times it (3 per cent) 45 per cent of the time."""
    n, level = 147, 0.99
    out = kupiec(np.zeros(n, dtype=int), level)
    assert out["expected"] == pytest.approx(1.47)
    assert out["p_value"] == pytest.approx(0.0856, abs=1e-3)

    def stream(x: int) -> np.ndarray:
        h = np.zeros(n, dtype=int)
        h[:x] = 1
        return h

    reject = [x for x in range(n + 1) if kupiec(stream(x), level)["p_value"] < 0.05]
    assert reject == list(range(5, n + 1))
    power = {q: binom.pmf(reject, n, q).sum() for q in (0.01, 0.02, 0.03, 0.05)}
    assert power[0.01] == pytest.approx(0.0166, abs=1e-3)
    assert power[0.02] == pytest.approx(0.1730, abs=1e-3)
    assert power[0.03] == pytest.approx(0.4519, abs=1e-3)
    assert power[0.05] == pytest.approx(0.8633, abs=1e-3)


# --- Christoffersen ----------------------------------------------------------------------------


def test_independence_counts_and_statistic_on_a_hand_built_stream():
    """0 0 1 1 0 0 0 1 has the transitions 00, 01, 11, 10, 00, 00, 01: n00 = 3, n01 = 2, n10 = 1,
    n11 = 1, so pi01 = 2/5, pi11 = 1/2 and the pooled rate 3/7. The statistic is written out from
    those fractions here, not from the module."""
    h = np.array([0, 0, 1, 1, 0, 0, 0, 1])
    out = independence(h)
    assert (out["n00"], out["n01"], out["n10"], out["n11"]) == (3, 2, 1, 1)
    assert out["pi01"] == pytest.approx(2 / 5)
    assert out["pi11"] == pytest.approx(1 / 2)
    null = 4 * np.log(4 / 7) + 3 * np.log(3 / 7)
    alt = 3 * np.log(3 / 5) + 2 * np.log(2 / 5) + np.log(1 / 2) + np.log(1 / 2)
    assert out["stat"] == pytest.approx(-2 * (null - alt))


def test_independence_rejects_a_clustered_markov_stream_and_not_a_bernoulli_one():
    """A Markov stream with pi01 = 0.02 and pi11 = 0.5 is rejected in every one of 50 draws of
    2,000 days, and its estimated pi11 exceeds pi01. Independent hits at 5 per cent on the same
    length are rejected in no more than about 5 per cent of 400 draws (the test is somewhat
    conservative in small counts)."""
    clustered = [independence(markov(2000, 0.02, 0.5, s)) for s in range(50)]
    assert all(c["p_value"] < 0.01 for c in clustered)
    assert all(c["pi11"] > c["pi01"] for c in clustered)
    size = np.mean(
        [independence(bernoulli(2000, 0.05, s))["p_value"] < 0.05 for s in range(400)]
    )
    assert size < 0.09


def test_independence_handles_zero_exceedances_without_a_division_by_zero():
    """No hit at all: no transition out of a hit exists, so pi11 is undefined and reported as
    nan, and the statistic is zero with a p-value of one, without a warning."""
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        out = independence(np.zeros(300, dtype=int))
        last = independence(np.r_[np.zeros(299, dtype=int), 1])
    assert out["stat"] == 0.0 and out["p_value"] == 1.0
    assert out["n00"] == 299 and out["n01"] == out["n10"] == out["n11"] == 0
    assert np.isnan(out["pi11"])
    assert last["n01"] == 1 and np.isnan(last["pi11"])
    assert last["p_value"] == pytest.approx(1.0)


def test_conditional_coverage_is_the_sum_and_catches_a_burst_kupiec_misses():
    """100 hits on 2,000 days at 95 per cent is the nominal count exactly, so Kupiec's statistic is
    zero; all 100 in one run is rejected by independence and by the joint test, whose statistic is
    the sum of the two and is read against chi-squared with two degrees of freedom."""
    h = np.zeros(2000, dtype=int)
    h[500:600] = 1
    uc, ind, cc = kupiec(h, 0.95), independence(h), conditional_coverage(h, 0.95)
    assert uc["stat"] == pytest.approx(0.0, abs=1e-9) and uc["p_value"] > 0.99
    assert ind["p_value"] < 1e-10
    assert cc["stat"] == pytest.approx(uc["stat"] + ind["stat"])
    assert cc["uc"] == uc["stat"] and cc["ind"] == ind["stat"]
    assert cc["p_value"] < 1e-10
    assert (cc["exceedances"], cc["n"]) == (100, 2000)
    assert (cc["n01"], cc["n10"], cc["n11"]) == (1, 1, 99)
    calm = conditional_coverage(bernoulli(2000, 0.05, 7), 0.95)
    assert calm["exceedances"] == 93
    assert (calm["uc"], calm["ind"]) == pytest.approx((0.53, 0.03), abs=0.005)
    assert calm["p_value"] == pytest.approx(0.758, abs=0.001)
    assert np.exp(-calm["stat"] / 2) == pytest.approx(calm["p_value"])


# --- the exact one-sided binomial test ----------------------------------------------------------


def test_binomial_excess_matches_a_hand_computed_tail():
    """Three hits in 20 days at 90 per cent: P(X >= 3) for X ~ Binomial(20, 0.1) is
    1 - (0.9^20 + 20 * 0.1 * 0.9^19 + 190 * 0.01 * 0.9^18) = 0.32307, by hand."""
    hits = np.zeros(20, dtype=int)
    hits[[2, 9, 15]] = 1
    out = binomial_excess(hits, 0.90)
    by_hand = 1 - (0.9**20 + 20 * 0.1 * 0.9**19 + 190 * 0.01 * 0.9**18)
    assert out["p_value"] == pytest.approx(by_hand, abs=1e-12)
    assert out["p_value"] == pytest.approx(binom.sf(2, 20, 0.1), abs=1e-12)
    assert (out["n"], out["exceedances"]) == (20, 3)
    assert out["expected"] == pytest.approx(2.0)


def test_binomial_excess_is_one_sided_where_kupiec_is_two_sided():
    """Too few hits is not evidence of too many: on 200 days at 95 per cent, no hit at all gives a
    p-value of one here and a rejection by Kupiec, and the same number of hits above the expected
    ten is rejected by both."""
    none = np.zeros(200, dtype=int)
    assert binomial_excess(none, 0.95)["p_value"] == 1.0
    assert kupiec(none, 0.95)["p_value"] < 0.01
    many = np.zeros(200, dtype=int)
    many[:20] = 1
    assert binomial_excess(many, 0.95)["p_value"] < 0.01
    assert kupiec(many, 0.95)["p_value"] < 0.01


def test_binomial_excess_is_exact_so_its_size_never_exceeds_the_level():
    """By enumeration over every possible count on 147 days at 99 per cent: the chance of a p-value
    at or below 5 per cent under the null is at most 5 per cent (Kupiec's chi-squared reference
    has no such guarantee) and, with the rejection region a tail, is not far below it."""
    n, p = 147, 0.01
    reject = [
        x
        for x in range(n + 1)
        if binomial_excess(np.r_[np.ones(x), np.zeros(n - x)], 0.99)["p_value"] <= 0.05
    ]
    size = binom.pmf(reject, n, p).sum()
    assert reject and min(reject) == 5
    assert size <= 0.05
    assert size > 0.015


def test_binomial_excess_counts_every_hit_whatever_the_order():
    hits = bernoulli(150, 0.1, seed=4)
    shuffled = np.random.default_rng(1).permutation(hits)
    assert binomial_excess(hits, 0.95) == binomial_excess(shuffled, 0.95)
