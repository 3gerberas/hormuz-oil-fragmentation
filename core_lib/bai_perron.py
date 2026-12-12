"""Bai and Perron's search for several breaks in the mean of a series.

General-purpose: takes one series and knows nothing about what it is. Named for the
method. The model is the pure mean-shift one, `y_t = mu_j
+ u_t` in regime `j`, which is what a stationary spread needs (the cointegrating
regression itself is not covered: with integrated regressors the theory differs).

No package supplies this search, so it is written out here, by dynamic programming
(Bai and Perron 2003, section 3): the sum of squared residuals of every admissible
regime is tabulated once from cumulative sums, and the best way of cutting the sample
into `m + 1` regimes of at least `h` rows follows from the best way of cutting a shorter
prefix into `m`. That makes the cost quadratic in the sample length whatever the number
of breaks, where trying every partition is not feasible.

On top of the search sit the Schwarz criterion, the sup-F statistic of no break against
`l` breaks scaled by a long-run variance (so that serial correlation does not make it
over-reject, as it does the criterion), and critical values for it simulated here,
because the published tables are not part of this repository.

Rows are 0-based. A break at row `b` means the new regime starts at row `b`, so the
regimes are `[0, b_1)`, `[b_1, b_2)` and so on.
"""

from __future__ import annotations

import itertools

import numpy as np
from scipy import integrate, optimize, special
from scipy.signal import lfilter


def partitions(y: np.ndarray, max_breaks: int, trim: float) -> dict:
    """The best partition for every number of breaks from 0 to `max_breaks`.

    Each regime has at least `h = int(trim * n)` rows, so `trim` plays the part of
    Bai and Perron's `epsilon`. For each number of breaks `m` the breaks minimise the
    total sum of squared residuals about the regime means (Bai and Perron 1998,
    equation 5), found by their dynamic programme (2003, section 3).

    Parameters
    ----------
    y : the series.
    max_breaks : the largest number of breaks, 5 as pre-registered.
    trim : the minimum regime length as a share of the sample.

    Returns
    -------
    dict with `n`, `min_len` (`h`), `ssr` (an array indexed by the number of breaks)
    and `breaks` (a list of integer arrays, the rows at which new regimes start,
    ascending, indexed the same way).
    """
    y = np.asarray(y, dtype=float)
    n = len(y)
    h = max(int(trim * n), 1)
    if (max_breaks + 1) * h > n:
        raise ValueError(
            f"{max_breaks + 1} regimes of at least {h} rows do not fit in {n} rows"
        )
    s1 = np.concatenate([[0.0], np.cumsum(y)])
    s2 = np.concatenate([[0.0], np.cumsum(y * y)])
    start = np.arange(n + 1)[None, :]
    stop = np.arange(n + 1)[:, None]
    length = stop - start
    admissible = length >= h
    safe = np.where(admissible, length, 1)
    # ssr[stop, start]: stored so that the minimum over `start` runs along contiguous memory.
    ssr = np.where(
        admissible, s2[stop] - s2[start] - (s1[stop] - s1[start]) ** 2 / safe, np.inf
    )
    best = np.full((max_breaks + 1, n + 1), np.inf)
    origin = np.zeros((max_breaks + 1, n + 1), dtype=int)
    best[0] = ssr[:, 0]
    for k in range(1, max_breaks + 1):
        total = best[k - 1][None, :] + ssr
        origin[k] = np.argmin(total, axis=1)
        best[k] = total[np.arange(n + 1), origin[k]]
    breaks = []
    for k in range(max_breaks + 1):
        rows, j = [], n
        for step in range(k, 0, -1):
            j = origin[step, j]
            rows.append(j)
        breaks.append(np.array(rows[::-1], dtype=int))
    return {"n": n, "min_len": h, "ssr": best[:, n].copy(), "breaks": breaks}


def bic(ssr: np.ndarray, n: int) -> np.ndarray:
    """The Schwarz criterion for each number of breaks, from the SSR of each.

    `ln(SSR / n) + p ln(n) / n` with `p = 2m + 1` parameters for `m` breaks: the
    `m + 1` regime means and the `m` break dates (Bai and Perron 2003, section 5).
    The criterion assumes uncorrelated errors; with a persistent series it picks too
    many breaks, which is why the sup-F tests are reported beside it.
    """
    m = np.arange(len(ssr))
    return np.log(np.asarray(ssr) / n) + (2 * m + 1) * np.log(n) / n


def residuals(y: np.ndarray, breaks: np.ndarray) -> np.ndarray:
    """What is left of `y` once each regime's mean is removed."""
    y = np.asarray(y, dtype=float)
    out = np.empty_like(y)
    edges = [0, *map(int, breaks), len(y)]
    for a, b in itertools.pairwise(edges):
        out[a:b] = y[a:b] - y[a:b].mean()
    return out


def long_run_variance_order(
    u: np.ndarray, max_lags: int | None = None
) -> tuple[float, int]:
    """The long-run variance of a mean-zero series, from an autoregression, and its order.

    An AR(p) is fitted by least squares, `p` from 0 to `max_lags` chosen by the Schwarz
    criterion on a common sample, and the long-run variance is `sigma^2 / (1 - sum phi)^2`
    (the parametric estimator behind Andrews and Monahan's prewhitening, 1992). For white
    noise it is the variance; for an AR(1) with coefficient 0.8 it is 25 times the shock
    variance, which is the correction a test on a persistent series needs. The default
    `max_lags` is `int(12 (n / 100)^(1/4))`.

    Returns
    -------
    `(variance, p)`: the long-run variance and the order the criterion chose, which sets
    how much of the serial correlation the sup-F statistic and the intervals allow for.
    """
    u = np.asarray(u, dtype=float)
    n = len(u)
    p_max = int(12 * (n / 100) ** 0.25) if max_lags is None else max_lags
    target = u[p_max:]
    best = (np.inf, 0.0, 0.0, 0)
    for p in range(p_max + 1):
        if p:
            lags = np.column_stack([u[p_max - j : n - j] for j in range(1, p + 1)])
            phi = np.linalg.lstsq(lags, target, rcond=None)[0]
            e = target - lags @ phi
        else:
            phi, e = np.zeros(0), target
        sigma2 = float(e @ e / len(target))
        score = np.log(sigma2) + p * np.log(len(target)) / len(target)
        if score < best[0]:
            best = (score, sigma2, float(phi.sum()), p)
    return best[1] / (1 - best[2]) ** 2, best[3]


def long_run_variance(u: np.ndarray, max_lags: int | None = None) -> float:
    """The long-run variance of a mean-zero series (see `long_run_variance_order`)."""
    return long_run_variance_order(u, max_lags)[0]


def sup_f(y: np.ndarray, parts: dict) -> np.ndarray:
    """The sup-F statistic of no break against `l` breaks, for `l = 1` to the maximum.

    Bai and Perron (1998, 2003): the fall in the sum of squares from allowing the `l`
    best breaks, divided by `l` and by the long-run variance of the residuals of that
    `l`-break fit (so that serial correlation is allowed for, section 4 of the 2003
    paper). The statistic is evaluated at the partition that minimises the sum of
    squares, as Bai and Perron's is. That is the supremum over every admissible partition
    when the variance is the same for all of them; the variance is re-estimated for each
    partition's residuals here, so it is the supremum only approximately.
    """
    ssr = parts["ssr"]
    return np.array(
        [
            (ssr[0] - ssr[ell])
            / (ell * long_run_variance(residuals(y, parts["breaks"][ell])))
            for ell in range(1, len(ssr))
        ]
    )


def sup_f_critical_values(
    trim: float,
    max_breaks: int,
    n_obs: int,
    n_sim: int,
    seed: int,
    levels: tuple[float, ...] = (0.10, 0.05, 0.01),
) -> dict[float, np.ndarray]:
    """Critical values of the sup-F statistics, by simulation.

    Under the null the statistic's limit depends only on the trimming and on the number
    of breaks, not on the series, so it is simulated from standard normal noise of
    `n_obs` rows (whose long-run variance is 1) with the same search and the same
    trimming: `n_sim` series, and the upper `level` quantile of `(SSR0 - SSRl) / l` for
    each `l`. This stands in for Bai and Perron's tables (2003, Table 1), which are
    not held here; `n_obs` finite makes it an approximation to the asymptotic values.

    Returns
    -------
    dict from each level (0.05 is the 5 per cent value) to an array of the critical
    values for `l = 1 .. max_breaks`.
    """
    rng = np.random.default_rng(seed)
    stats = np.empty((n_sim, max_breaks))
    for r in range(n_sim):
        parts = partitions(rng.normal(size=n_obs), max_breaks, trim)
        stats[r] = (parts["ssr"][0] - parts["ssr"][1:]) / np.arange(1, max_breaks + 1)
    return {level: np.quantile(stats, 1 - level, axis=0) for level in levels}


def sup_f_critical_values_ar(
    trim: float,
    max_breaks: int,
    n_obs: int,
    n_sim: int,
    seed: int,
    phi: np.ndarray,
    levels: tuple[float, ...] = (0.10, 0.05, 0.01),
    burn: int = 300,
) -> dict[float, np.ndarray]:
    """Critical values of the sup-F statistics for a persistent series, by simulation.

    `sup_f_critical_values` simulates white noise, for which the scaling by the long-run variance
    is the identity and the statistic's limit depends on the trimming alone. In a finite sample of
    a persistent series the long-run variance is itself estimated, and with noise, so the statistic
    over-rejects (6 and 8 rejections in 60 draws with no break were measured, 3 being nominal at
    5 per cent). Here the series are autoregressive noise with coefficients `phi` (a fit to the
    data) and the statistic is the one `sup_f` computes on the data, scaled by the long-run variance
    estimated from the `l`-break residuals of each replication (Bai and Perron 1998, 2003, who
    allow for serial correlation in this way), so the critical values carry that cost. `n_obs` finite makes it an approximation to the asymptotic values, and one that is
    conservative for a longer sample, whose long-run variance is better estimated.

    Returns
    -------
    dict from each level to an array of the critical values for `l = 1 .. max_breaks`.
    """
    rng = np.random.default_rng(seed)
    a = np.concatenate([[1.0], -np.asarray(phi, dtype=float)])
    stats = np.empty((n_sim, max_breaks))
    for r in range(n_sim):
        y = lfilter([1.0], a, rng.normal(size=n_obs + burn))[burn:]
        stats[r] = sup_f(y, partitions(y, max_breaks, trim))
    return {level: np.quantile(stats, 1 - level, axis=0) for level in levels}


def _argmax_density(x: float) -> float:
    """The density of the argmax of `W(s) - |s| / 2` for a two-sided Brownian motion
    `W` (Yao 1987; Bai 1997, equation 2.4), at `x >= 0`, computed in logarithms so that
    `exp(x) * Phi(-1.5 sqrt(x))` does not overflow for large `x`."""
    root = np.sqrt(x)
    first = 1.5 * np.exp(x + special.log_ndtr(-1.5 * root))
    second = 0.5 * np.exp(special.log_ndtr(-0.5 * root))
    return float(first - second)


def break_date_halfwidth(level: float = 0.90) -> float:
    """The quantile `q` with `P(|xi| <= q) = level` of the argmax `xi` of a two-sided
    Brownian motion with drift (the limit law of a break date, Bai 1997).

    A break at `T` with a shift `delta` in a mean whose errors have long-run variance
    `sigma^2` is estimated with `(delta^2 / sigma^2) (T_hat - T)` converging to `xi`, so
    a `level` interval is `T_hat +- q sigma^2 / delta^2`. The density has a closed form
    that is integrated here; the quantile for 90 per cent is about 7.7.
    """

    def inside(q: float) -> float:
        return 2 * integrate.quad(_argmax_density, 0, q)[0] - level

    return float(optimize.brentq(inside, 1e-6, 500.0))


def break_date_intervals(
    y: np.ndarray, breaks: np.ndarray, level: float = 0.90
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Confidence intervals for the break rows, and the shift at each.

    Bai (1997) and Bai and Perron (1998): each break `b` has the interval
    `b +- q sigma^2 / delta^2`, `delta` the change in the mean across it and `sigma^2`
    the long-run variance of the residuals of the fit (one value for all regimes, so a
    different variance on either side of a break is not allowed for). The interval is
    rounded outward to whole rows and kept inside the sample.

    A break row is the first row of the new regime, which is Bai's break date (the last
    row of the old one) plus one, so it has the same limit law shifted by one and the
    interval is centred on the row itself.

    Returns
    -------
    `(lo, hi, delta)`: the first and last row of each interval, and the shift, one
    value for each break.
    """
    y = np.asarray(y, dtype=float)
    n = len(y)
    breaks = np.asarray(breaks, dtype=int)
    edges = [0, *map(int, breaks), n]
    means = np.array([y[a:b].mean() for a, b in itertools.pairwise(edges)])
    delta = np.diff(means)
    sigma2 = long_run_variance(residuals(y, breaks))
    half = break_date_halfwidth(level) * sigma2 / delta**2
    lo = np.clip(np.floor(breaks - half), 0, n - 1).astype(int)
    hi = np.clip(np.ceil(breaks + half), 0, n - 1).astype(int)
    return lo, hi, delta
