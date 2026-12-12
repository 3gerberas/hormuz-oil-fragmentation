"""Historical-simulation value at risk and expected shortfall, and the coverage backtests of a
value-at-risk forecast: Kupiec's (1995) unconditional coverage, Christoffersen's (1998)
independence and his conditional coverage, and the exact one-sided binomial test of too many hits.

General-purpose: takes a return series or a hit sequence and knows nothing about what it is.
Named for the method.

**Conventions, fixed once.** `level` is the confidence level, 0.95 or 0.99, everywhere in this
module, so the nominal exceedance rate is `p = 1 - level`. Value at risk and expected shortfall are
returned as **positive losses**: a VaR of 0.03 is a 3 per cent loss. A return is a **hit** when it
is strictly below minus the VaR; a return equal to it is not one.

**Value at risk** is the empirical `1 - level` quantile of the returns, negated, read with
`numpy.quantile`'s linear interpolation by default (Hyndman and Fan's type 7). **Expected
shortfall** is the mean of the returns at or below that quantile, negated, so it is never smaller
than the VaR. On a short window the tail holds very few rows (at 99 per cent on 147 rows, one or
two), which is why `bootstrap_risk` gives each a stationary-bootstrap standard error and interval
(`arch`; Politis and Romano 1994).

**The backtests** work on the 0/1 hit sequence alone. Kupiec's statistic compares the binomial
likelihood at the nominal rate with the likelihood at the observed rate and is read against
chi-squared with one degree of freedom. Christoffersen's independence statistic compares a
first-order Markov chain for the hits with an independent one, on the `T - 1` transitions, with one
degree of freedom. The conditional-coverage statistic is their sum, with two. Every `n log q` term
is `scipy.special.xlogy`, which is zero when `n` is zero, so no hit, every day a hit, or no
transition out of a hit gives a finite statistic and no warning. Kupiec's statistic is taken on all
`T` observations, as it is reported on its own; the sum then equals the likelihood ratio of the
joint Markov test to first order only (the identity is exact with Kupiec's on the `T - 1`
transitions), which is the usual practice and moves the joint statistic by a small fraction of a
unit on the fixtures of this module's test.

The exact binomial test reads the same hit count as `P(X >= x)` for `X ~ Binomial(T, p)`, one
tail only, so it needs no asymptotics and cannot reject too few hits.

The chi-squared references are asymptotic. With few expected hits they are poor: on 147 rows at 99
per cent Kupiec's test rejects only for five or more hits, cannot reject zero, and has a true size
under 2 per cent (the test of this module records it by exact enumeration).
"""

from __future__ import annotations

import numpy as np
from arch.bootstrap import StationaryBootstrap
from scipy.special import xlogy
from scipy.stats import binom, chi2


def _tail(level: float) -> float:
    """The nominal exceedance rate `1 - level`, after checking that `level` is a probability."""
    if not 0 < level < 1:
        raise ValueError(f"level must lie strictly between 0 and 1, got {level!r}")
    return 1.0 - level


def value_at_risk(returns: np.ndarray, level: float, method: str = "linear") -> float:
    """Historical-simulation value at risk at confidence `level`, as a positive loss: minus the
    `1 - level` quantile of `returns` (knowledge base F7).

    `method` is passed to `numpy.quantile`; the default is its linear interpolation.
    """
    a = _tail(level)
    return float(-np.quantile(np.asarray(returns, dtype=float), a, method=method))


def expected_shortfall(
    returns: np.ndarray, level: float, method: str = "linear"
) -> float:
    """Historical-simulation expected shortfall at confidence `level`, as a positive loss: minus
    the mean of the returns at or below the `1 - level` quantile (Artzner et al. 1999; knowledge
    base F8). The tail is never empty, since the smallest return is always in it."""
    r = np.asarray(returns, dtype=float)
    cutoff = np.quantile(r, _tail(level), method=method)
    return float(-r[r <= cutoff].mean())


def risk_draws(
    returns: np.ndarray,
    level: float,
    block: float,
    reps: int,
    seed,
    method: str = "linear",
) -> np.ndarray:
    """`reps` stationary-bootstrap draws of the value at risk and the expected shortfall at `level`.

    The returns are resampled by `arch`'s stationary bootstrap with mean block length `block`
    (Politis and Romano 1994) and both measures are recomputed on each draw. `seed` is anything
    `numpy.random.default_rng` takes, a seed or a generator.

    Returns
    -------
    An array of shape `(reps, 2)`: the value at risk in the first column and the shortfall in the
    second.
    """
    r = np.asarray(returns, dtype=float)

    def both(x: np.ndarray) -> np.ndarray:
        return np.array(
            [value_at_risk(x, level, method), expected_shortfall(x, level, method)]
        )

    bootstrap = StationaryBootstrap(block, r, seed=np.random.default_rng(seed))
    return bootstrap.apply(both, reps)


def bootstrap_risk(
    returns: np.ndarray,
    level: float,
    block: float,
    reps: int,
    seed,
    interval: float = 0.90,
    method: str = "linear",
) -> dict:
    """Value at risk and expected shortfall at `level` with stationary-bootstrap errors.

    The estimates on the sample itself, with the standard deviation and the percentile interval at
    `interval` of the `reps` draws of `risk_draws`.

    Returns
    -------
    A dict: `var` and `es`, the estimates on the sample itself; `var_se` and `es_se`, the standard
    deviations of the draws; `var_low`, `var_high`, `es_low` and `es_high`, the percentile interval
    at `interval`; and `reps` and `block`.
    """
    r = np.asarray(returns, dtype=float)
    draws = risk_draws(r, level, block, reps, seed, method)
    q = [(1 - interval) / 2, (1 + interval) / 2]
    (var_low, es_low), (var_high, es_high) = np.quantile(draws, q, axis=0)
    return {
        "var": value_at_risk(r, level, method),
        "es": expected_shortfall(r, level, method),
        "var_se": float(draws[:, 0].std(ddof=1)),
        "es_se": float(draws[:, 1].std(ddof=1)),
        "var_low": float(var_low),
        "var_high": float(var_high),
        "es_low": float(es_low),
        "es_high": float(es_high),
        "reps": int(reps),
        "block": block,
    }


def exceedances(returns: np.ndarray, var) -> np.ndarray:
    """The hit sequence: 1 where the return is strictly below minus the VaR, 0 elsewhere
    (Christoffersen 1998, the indicator of section 2). `var` is a positive loss, one number or one
    forecast per return."""
    r = np.asarray(returns, dtype=float)
    return (r < -np.asarray(var, dtype=float)).astype(int)


def _hits(hits: np.ndarray) -> np.ndarray:
    h = np.asarray(hits).astype(int).ravel()
    if not np.isin(h, (0, 1)).all():
        raise ValueError("a hit sequence holds only 0 and 1")
    return h


def kupiec(hits: np.ndarray, level: float) -> dict:
    """Kupiec's (1995) unconditional-coverage likelihood-ratio test of a VaR at `level`.

    With `T` days, `x` hits and the nominal rate `p = 1 - level`,

        LR_uc = -2 [ (T - x) ln(1 - p) + x ln p - (T - x) ln(1 - x/T) - x ln(x/T) ],

    read against chi-squared(1). It is two-sided: too many hits and too few are both rejected.

    Returns
    -------
    A dict: `stat`, `p_value`, `n` (T), `exceedances` (x), `expected` (pT) and `rate` (x/T).
    """
    h = _hits(hits)
    p = _tail(level)
    n, x = h.size, int(h.sum())
    rate = x / n
    null = xlogy(n - x, 1 - p) + xlogy(x, p)
    alt = xlogy(n - x, 1 - rate) + xlogy(x, rate)
    stat = max(-2.0 * (null - alt), 0.0)
    return {
        "stat": float(stat),
        "p_value": float(chi2.sf(stat, 1)),
        "n": n,
        "exceedances": x,
        "expected": n * p,
        "rate": rate,
    }


def binomial_excess(hits: np.ndarray, level: float) -> dict:
    """The exact one-sided binomial test that a VaR at `level` is exceeded too often (the exact
    tail of the count that Kupiec's 1995 test reads against a chi-squared): with `x` hits
    in `T` days and the nominal rate `p = 1 - level`, the p-value is `P(X >= x)` for
    `X ~ Binomial(T, p)`.

    It reads the same count as Kupiec's test against its exact distribution rather than a
    chi-squared one, and looks at one tail only: too few hits is not a rejection. The two-sided
    chi-squared reference is poor with few expected hits (module docstring), which is where this one
    is exact.

    Returns
    -------
    A dict: `p_value`, `n` (T), `exceedances` (x) and `expected` (pT).
    """
    h = _hits(hits)
    p = _tail(level)
    n, x = h.size, int(h.sum())
    return {
        "p_value": float(binom.sf(x - 1, n, p)),
        "n": n,
        "exceedances": x,
        "expected": n * p,
    }


def independence(hits: np.ndarray) -> dict:
    """Christoffersen's (1998) likelihood-ratio test of independence of the hits against a
    first-order Markov chain.

    With `n_ij` the number of days in state `j` after a day in state `i`, `pi01 = n01/(n00 + n01)`,
    `pi11 = n11/(n10 + n11)` and the pooled `pi = (n01 + n11)/(T - 1)`,

        LR_ind = -2 [ (n00 + n10) ln(1 - pi) + (n01 + n11) ln pi
                      - n00 ln(1 - pi01) - n01 ln pi01 - n10 ln(1 - pi11) - n11 ln pi11 ],

    read against chi-squared(1). `pi11 > pi01` is clustering: a hit makes the next one likelier. A
    probability whose row has no transitions is reported as nan and contributes nothing.

    Returns
    -------
    A dict: `stat`, `p_value`, the four counts `n00`, `n01`, `n10`, `n11`, and `pi01`, `pi11`.
    """
    h = _hits(hits)
    if h.size < 2:
        raise ValueError("the independence test needs at least two days")
    prev, curr = h[:-1], h[1:]
    n00 = int(((prev == 0) & (curr == 0)).sum())
    n01 = int(((prev == 0) & (curr == 1)).sum())
    n10 = int(((prev == 1) & (curr == 0)).sum())
    n11 = int(((prev == 1) & (curr == 1)).sum())
    pi01 = n01 / (n00 + n01) if n00 + n01 else np.nan
    pi11 = n11 / (n10 + n11) if n10 + n11 else np.nan
    pi = (n01 + n11) / (h.size - 1)
    null = xlogy(n00 + n10, 1 - pi) + xlogy(n01 + n11, pi)
    alt = sum(
        xlogy(count, q)
        for count, q in (
            (n00, 1 - pi01),
            (n01, pi01),
            (n10, 1 - pi11),
            (n11, pi11),
        )
        if count
    )
    stat = max(-2.0 * (null - alt), 0.0)
    return {
        "stat": float(stat),
        "p_value": float(chi2.sf(stat, 1)),
        "n00": n00,
        "n01": n01,
        "n10": n10,
        "n11": n11,
        "pi01": float(pi01),
        "pi11": float(pi11),
    }


def conditional_coverage(hits: np.ndarray, level: float) -> dict:
    """Christoffersen's (1998) conditional-coverage test: `LR_cc = LR_uc + LR_ind`, read against
    chi-squared(2). Report it beside its two halves, since a rejection says nothing about which
    of the rate and the clustering failed.

    Returns
    -------
    A dict: `stat`, `p_value`, `uc` and `ind` (the two statistics), and the counts of both tests
    (`n`, `exceedances`, `expected`, `n00`, `n01`, `n10`, `n11`).
    """
    uc, ind = kupiec(hits, level), independence(hits)
    stat = uc["stat"] + ind["stat"]
    return {
        "stat": stat,
        "p_value": float(chi2.sf(stat, 2)),
        "uc": uc["stat"],
        "ind": ind["stat"],
        "n": uc["n"],
        "exceedances": uc["exceedances"],
        "expected": uc["expected"],
        **{k: ind[k] for k in ("n00", "n01", "n10", "n11")},
    }
