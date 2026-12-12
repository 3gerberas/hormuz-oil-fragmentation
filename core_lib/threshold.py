"""Band threshold autoregression: an inside regime in which a series may be a random walk
and an outside in which it reverts (Balke and Fomby 1997; Fattouh 2010; Caner and Hansen 2001).

General-purpose: takes one series and knows nothing about what it is. Named for the method.

**The model.** For a series `z`, a lag count `k` and a delay `m`, the change `dz_t` is regressed
on a constant, the lagged level `z_{t-1}` and `k` lagged changes, and the regression is allowed
to differ with the switching variable `z_{t-m}`, which lies `m` periods behind `z_t`, so for
`m = 1` it is the lagged level itself and in general `m - 1` rows before it. Two thresholds `-lam` and `+lam` cut it into three regimes, below the band, inside it
and above it. **Inside**, the constant, the slope `rho_in` on the level and the lagged changes
have their own values. **Outside**, the two sides (below and above) have each their own constant
and share the slope `rho_out` and the lagged changes. The separate constants are what let a
series that reverts to the *edge* of the band, not to zero, be fitted: with one constant for both
sides the estimated threshold is biased upward (3.28 against a true 2.5 on the draws of this
module's test, 2.55 with a constant each; the knowledge base I8 reports 3.5 when the outside also
pools its slope), and the test of this module plants exactly that case. The slopes are the
partial unit root: `rho_in = 0` is a random walk inside the band, `rho_out < 0` is reversion
outside it.

**The threshold** is the `lam` that minimises the residual sum of squares over the distinct
values of `|z_{t-m}|` between the `trim` and `1 - trim` quantiles (the pre-registered 10/90
trimming), so each of the inside and the outside holds at least a tenth of the rows. A candidate
that leaves the inside or the outside with fewer than `min_obs` rows is skipped. One *side* of the
outside may be empty: a random walk wanders to one side of zero, and half of the series drawn
under the unit-root null do, so the constant of an empty side is left at zero and the covariance
is a pseudo-inverse.

`select_lag` chooses the lag count by the Akaike or Schwarz criterion, and `unrestricted` fits the
band with a threshold of its own on each side, as a descriptive reading beside the symmetric one.

Rows are 0-based and every fit drops the first `max(k, m)` rows, so delays up to the lag count
share one sample and a longer delay loses a row: a table over delays should say how many rows each
used (`nobs`).
"""

from __future__ import annotations

from operator import mul

import numpy as np
from arch.bootstrap import StationaryBootstrap

#: The fewest rows a regime may hold for a candidate threshold to be tried.
MIN_OBS = 10


def rows(z: np.ndarray, k: int, m: int):
    """The regression rows for lags `k` and delay `m`: the change, the lagged level,
    the `k` lagged changes (an empty block when `k` is 0) and the switching variable."""
    dz = np.diff(z)
    start = max(k, m)
    y = dz[start:]
    lags = (
        np.column_stack([dz[start - j : len(dz) - j] for j in range(1, k + 1)])
        if k
        else np.empty((len(y), 0))
    )
    return y, z[start:-1], lags, z[start + 1 - m : len(z) - m]


def regimes(switch: np.ndarray, lam: float):
    """The masks below the band, inside it and above it for threshold `lam`."""
    return switch < -lam, np.abs(switch) <= lam, switch > lam


def design(level: np.ndarray, lags: np.ndarray, switch: np.ndarray, lam: float):
    """The regressors at threshold `lam`, in the order three constants (below, inside,
    above), `rho_in`, `rho_out`, the inside lagged changes, the outside ones."""
    low, inside, high = regimes(switch, lam)
    outside = low | high
    return np.column_stack(
        [low, inside, high, level * inside, level * outside]
        + [lags * inside[:, None], lags * outside[:, None]]
    ).astype(float)


def _ols(x: np.ndarray, y: np.ndarray):
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    resid = y - x @ coef
    return coef, float(resid @ resid)


def candidates(switch: np.ndarray, trim: float, grid: int | None) -> np.ndarray:
    """The thresholds tried: every distinct `|switch|` value from the `trim` to the `1 - trim`
    quantile, or `grid` quantiles of it when `grid` is given and is fewer."""
    size = np.abs(switch)
    low, high = np.quantile(size, [trim, 1 - trim])
    values = np.unique(size[(size >= low) & (size <= high)])
    if grid is not None and len(values) > grid:
        return np.unique(np.quantile(size, np.linspace(trim, 1 - trim, grid)))
    return values


def _running(terms: np.ndarray) -> np.ndarray:
    """Sums of `terms` over its first i rows, for i from 0 to the number of rows."""
    return np.concatenate([np.zeros((1,) + terms.shape[1:]), np.cumsum(terms, axis=0)])


def profile(
    z: np.ndarray,
    k: int,
    m: int,
    trim: float = 0.10,
    grid: int | None = None,
    min_obs: int = MIN_OBS,
):
    """The candidate thresholds and the residual sum of squares at each of them: the grid search
    of Balke and Fomby (1997) and Caner and Hansen (2001), the regression for a fixed threshold
    being linear.

    A regression at every threshold costs as many fits as there are thresholds, and the bootstrap
    makes thousands of searches. The rows are sorted by `|z_{t-m}|`, so the inside of any threshold
    is a prefix of them and each outside side is what is left of the rows below or above zero; the
    cross-products of each regime are then differences of running sums, the normal equations of every
    threshold are assembled from them together, and `pinv` solves the lot (it also takes an empty
    side, whose constant has no rows). The residual sum of squares is `y'y - b'X'y`, which is exact
    here because the change is nearly unpredictable, so it is close to `y'y` and nothing cancels.
    """
    y, level, lags, switch = rows(z, k, m)
    n = len(y)
    thresholds = candidates(switch, trim, grid)
    inside = np.searchsorted(np.sort(np.abs(switch)), thresholds, side="right")
    kept = (inside >= min_obs) & (n - inside >= min_obs)
    order = np.argsort(np.abs(switch), kind="stable")
    v = np.column_stack([np.ones(n), level, lags])[order]
    sign = np.sign(switch[order])
    products = np.einsum("ni,nj->nij", v, v)
    cross = v * y[order, None]
    cut = inside[kept]
    parts = {}
    for name, mask in (("all", np.ones(n)), ("neg", sign <= 0)):
        parts[name] = (
            _running(products * mask[:, None, None]),
            _running(cross * mask[:, None]),
        )
    lag_cols = 5 + np.arange(k)
    where = {
        "in": np.concatenate([[1, 3], lag_cols]),
        "low": np.concatenate([[0, 4], lag_cols + k]),
        "high": np.concatenate([[2, 4], lag_cols + k]),
    }
    normal = np.zeros((len(cut), 5 + 2 * k, 5 + 2 * k))
    moment = np.zeros((len(cut), 5 + 2 * k))
    totals = {name: (sums[0][-1], sums[1][-1]) for name, sums in parts.items()}
    blocks = {"in": (parts["all"][0][cut], parts["all"][1][cut])}
    blocks["low"] = (
        totals["neg"][0] - parts["neg"][0][cut],
        totals["neg"][1] - parts["neg"][1][cut],
    )
    blocks["high"] = (
        totals["all"][0] - blocks["in"][0] - blocks["low"][0],
        totals["all"][1] - blocks["in"][1] - blocks["low"][1],
    )
    for regime, (block, vector) in blocks.items():
        cols = where[regime]
        normal[:, cols[:, None], cols[None, :]] += block
        moment[:, cols] += vector
    solved = np.linalg.pinv(normal, hermitian=True) @ moment[..., None]
    fitted = np.einsum("gi,gi->g", solved[..., 0], moment)
    return thresholds[kept], float(y @ y) - fitted


def fit(z: np.ndarray, k: int, m: int, lam: float) -> dict:
    """The regression at threshold `lam` (Fattouh 2010, equation 2, with three regimes):
    coefficients, standard errors and covariance
    (ordinary, from the residual variance), the regime counts, `rho_in`, `rho_out` and their
    t statistics."""
    y, level, lags, switch = rows(z, k, m)
    x = design(level, lags, switch, lam)
    coef, ssr = _ols(x, y)
    free = np.linalg.matrix_rank(x)
    cov = ssr / (len(y) - free) * np.linalg.pinv(x.T @ x)
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    low, inside, high = regimes(switch, lam)
    return {
        "k": k,
        "m": m,
        "lam": float(lam),
        "nobs": len(y),
        "n_low": int(low.sum()),
        "n_in": int(inside.sum()),
        "n_high": int(high.sum()),
        "ssr": ssr,
        "coef": coef,
        "se": se,
        "cov": cov,
        "rho_in": float(coef[3]),
        "rho_out": float(coef[4]),
        "t_in": float(coef[3] / se[3]),
        "t_out": float(coef[4] / se[4]),
    }


def search(
    z: np.ndarray,
    k: int,
    m: int,
    trim: float = 0.10,
    grid: int | None = None,
    min_obs: int = MIN_OBS,
) -> dict:
    """The fit at the threshold that minimises the residual sum of squares, the least-squares
    estimator of the threshold (Hansen 1997; Caner and Hansen 2001)."""
    tried, sums = profile(z, k, m, trim, grid, min_obs)
    return fit(z, k, m, tried[np.argmin(sums)])


def _wald(restricted: float, unrestricted: float, n: int) -> float:
    """The Wald statistic from the two residual sums of squares, `n (r - u) / u`."""
    return n * (restricted - unrestricted) / unrestricted


def statistics(
    z: np.ndarray,
    k: int,
    m: int,
    trim: float = 0.10,
    grid: int | None = None,
    min_obs: int = MIN_OBS,
) -> dict:
    """The tests of Caner and Hansen (2001) at the estimated threshold, for one `k` and `m`.

    `sup_wald` is the supremum over the thresholds of the Wald statistic for linearity, the null
    that no coefficient differs between the regimes (every constant, slope and lagged change the
    same everywhere); the threshold is not identified under that null, so the statistic has no
    standard distribution and is read against `null_statistics`. `r2` is the Wald statistic of
    `rho_in = rho_out = 0` (the unit root in both regimes) and `t_in`, `t_out` the t statistics of
    the two slopes, whose pair is the partial unit root: a unit root not rejected inside the band
    and rejected outside it. `fit` is the fit at the threshold.
    """
    y, level, lags, switch = rows(z, k, m)
    tried, sums = profile(z, k, m, trim, grid, min_obs)
    best = int(np.argmin(sums))
    linear = _ols(np.column_stack([np.ones(len(y)), level, lags]), y)[1]
    fitted = fit(z, k, m, tried[best])
    x = design(level, lags, switch, fitted["lam"])
    keep = [i for i in range(x.shape[1]) if i not in (3, 4)]
    return {
        "sup_wald": _wald(linear, sums[best], len(y)),
        "r2": _wald(_ols(x[:, keep], y)[1], sums[best], len(y)),
        "lam": fitted["lam"],
        "t_in": fitted["t_in"],
        "t_out": fitted["t_out"],
        "wald": decomposition(fitted),
        "fit": fitted,
    }


def _recurse(
    z: np.ndarray, k: int, start: int, intercept, rho, alphas, shocks
) -> np.ndarray:
    """A series that starts as `z` for `start + 1` rows and then follows
    `dz = intercept + rho z_{-1} + sum alphas dz_{-j} + shock`.

    The latest `k` changes are kept in a list, newest first, so a step is one dot product of lists
    and not `k` look-ups in an array: the loop runs thousands of times per bootstrap draw."""
    path = z[: start + 1].tolist()
    recent = [path[start - j] - path[start - j - 1] for j in range(k)]
    weights = list(alphas)
    for shock in shocks:
        last = path[-1]
        step = intercept + rho * last + sum(map(mul, weights, recent)) + shock
        path.append(last + step)
        if k:
            recent = [step, *recent[:-1]]
    return np.array(path)


def resample(
    residuals: np.ndarray, rng: np.random.Generator, block: int = 1
) -> np.ndarray:
    """The residuals drawn with replacement, one at a time (`block` of 1) or in blocks of mean
    length `block` by the stationary bootstrap of Politis and Romano (1994), `arch`'s.

    The residuals of a fitted model are resampled and fed back through it, which `arch`'s
    resampling of observations does not do, so the independent draw is `rng.choice`; blocks are
    `arch`'s, so that a stage can lead at `config.BLOCK` and report `block = 1` beside it.
    """
    if block == 1:
        return rng.choice(residuals, size=len(residuals))
    return next(StationaryBootstrap(block, residuals, seed=rng).bootstrap(1))[0][0]


def null_statistics(
    z: np.ndarray,
    k: int,
    m: int,
    scheme: str,
    rng: np.random.Generator,
    trim: float = 0.10,
    grid: int | None = None,
    min_obs: int = MIN_OBS,
    block: int = 1,
) -> dict:
    """`statistics` on one series drawn under a null that holds no threshold, by residual bootstrap.

    The two schemes are Caner and Hansen's (2001): `stationary`, the linear autoregression fitted
    to `z` (constant, lagged level, `k` lagged changes), valid when the series is stationary, and
    `unit_root`, the same with the lagged level left out, so that `z` is a random walk with drift
    and the series is built by summing. Each resamples the residuals (`resample`, in blocks of mean
    length `block`) and keeps the first rows of `z` as the start. When the order of integration is unknown the larger of the two
    p-values is the one to use. Where the threshold variable is a level, as here, the unit-root
    scheme is the analogue of theirs and not their own, whose switch is a lagged change.
    """
    y, level, lags, _ = rows(z, k, m)
    leveled = scheme == "stationary"
    x = np.column_stack([np.ones(len(y))] + ([level] if leveled else []) + [lags])
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    shocks = resample(y - x @ coef, rng, block)
    start = max(k, m)
    star = _recurse(
        z, k, start, coef[0], coef[1] if leveled else 0.0, coef[1 + leveled :], shocks
    )
    return statistics(star, k, m, trim, grid, min_obs)


def p_value(observed: float, nulls) -> float:
    """The share of the bootstrap statistics at least as large as `observed`, counting the
    observed one among them so that it is never zero (Davison and Hinkley 1997, chapter 4). A
    left-tail statistic (the t's) is passed negated."""
    nulls = np.asarray(nulls)
    return float((1 + (nulls >= observed).sum()) / (1 + len(nulls)))


def decomposition(fitted: dict) -> dict:
    """Which coefficients differ between the inside and the outside: Fattouh's fourth step.

    The Wald statistics, at the estimated threshold, that the slope on the level (`level`), the
    lagged changes (`lags`) and the constants (`intercept`, the three regimes' constants all
    equal) are the same in the two regimes. A side of the outside with no rows has no constant to
    compare and is left out of the constants' restriction. A threshold effect that shows only in the constants
    is a shift in the level of the series, not a change in how it adjusts. The threshold was
    chosen to make the regimes differ, so a chi-squared reference over-rejects (16 to 24 per cent
    at a nominal 5 on a linear series, 300 draws); read them against `null_statistics`.
    """
    k = (len(fitted["coef"]) - 5) // 2
    eye = np.eye(len(fitted["coef"]))
    sides = [
        eye[[side]] - eye[[1]]
        for side, count in ((0, fitted["n_low"]), (2, fitted["n_high"]))
        if count
    ]
    tests = {
        "level": eye[[3]] - eye[[4]],
        "lags": eye[5 : 5 + k] - eye[5 + k : 5 + 2 * k],
        "intercept": np.vstack(sides),
    }
    out = {}
    for name, r in tests.items():
        diff = r @ fitted["coef"]
        out[name] = float(diff @ np.linalg.pinv(r @ fitted["cov"] @ r.T) @ diff)
    return out


def simulate_band(z: np.ndarray, fitted: dict, shocks: np.ndarray) -> np.ndarray:
    """A series that starts as `z` for `max(k, m) + 1` rows and then follows the fitted band
    model, each regime with its own constant, slope and lagged changes, driven by `shocks`."""
    k, m, lam = fitted["k"], fitted["m"], fitted["lam"]
    c, rho, alphas = fitted["coef"][:3], fitted["coef"][3:5], fitted["coef"][5:]
    start = max(k, m)
    path = z[: start + 1].tolist()
    recent = [path[start - j] - path[start - j - 1] for j in range(k)]
    inside, outside = list(alphas[:k]), list(alphas[k:])
    for shock in shocks:
        last, gate = path[-1], path[-m]
        side = 0 if gate < -lam else (2 if gate > lam else 1)
        if side == 1:
            step = c[1] + rho[0] * last + sum(map(mul, inside, recent)) + shock
        else:
            step = c[side] + rho[1] * last + sum(map(mul, outside, recent)) + shock
        path.append(last + step)
        if k:
            recent = [step, *recent[:-1]]
    return np.array(path)


def lam_draw(
    z: np.ndarray,
    fitted: dict,
    rng: np.random.Generator,
    trim: float = 0.10,
    grid: int | None = None,
    min_obs: int = MIN_OBS,
    block: int = 1,
    limit: float = 10.0,
) -> float:
    """One bootstrap draw of the threshold, after Hansen (1996, 1997): a series is simulated from
    the fitted band model with its residuals resampled (`resample`), and the threshold is the one
    that minimises the residual sum of squares of that series. Only the threshold is wanted, so the
    regression is not fitted: on a series that has run away its standard errors are zero.

    A fitted model can be unstable, most often when few rows lie outside the band and the outside
    slope is badly estimated, and its simulated series then leaves any range the data had (by
    twenty orders of magnitude, in the weekly pre-war spread at one delay). A series that passes
    `limit` times the range of `z` returns nan, for the caller to drop and count.
    """
    y, level, lags, switch = rows(z, fitted["k"], fitted["m"])
    x = design(level, lags, switch, fitted["lam"])
    shocks = resample(y - x @ fitted["coef"], rng, block)
    star = simulate_band(z, fitted, shocks)
    if np.abs(star).max() > limit * np.ptp(z):
        return float("nan")
    tried, sums = profile(star, fitted["k"], fitted["m"], trim, grid, min_obs)
    return float(tried[np.argmin(sums)])


def interval(draws, level: float = 0.90) -> tuple[float, float]:
    """The percentile interval of bootstrap draws, `level` of them between the two ends
    (Davison and Hinkley 1997, section 5.3)."""
    tail = (1 - level) / 2
    low, high = np.quantile(draws, [tail, 1 - tail])
    return float(low), float(high)


def select_lag(z: np.ndarray, kmax: int) -> dict:
    """The number of lagged changes, from 0 to `kmax`, that minimises the Akaike criterion
    (`aic`, Akaike 1974) and the Schwarz criterion (`bic`, Schwarz 1978).

    The criteria are those of the linear regression of the change on a constant, the lagged level
    and `k` lagged changes, `n ln(ssr / n)` plus 2 or `ln n` per parameter, and every count is
    fitted on the rows the largest can use (from `kmax` on), so they compare like with like. The
    linear model is used because the band model's regimes, and so its rows and parameters, move
    with the threshold.
    """
    y, level, lags, _ = rows(z, kmax, 1)
    n = len(y)
    aic, bic = [], []
    for k in range(kmax + 1):
        x = np.column_stack([np.ones(n), level, lags[:, :k]])
        fit = n * np.log(_ols(x, y)[1] / n)
        aic.append(fit + 2 * x.shape[1])
        bic.append(fit + np.log(n) * x.shape[1])
    return {"aic": int(np.argmin(aic)), "bic": int(np.argmin(bic))}


def unrestricted(
    z: np.ndarray,
    k: int,
    m: int,
    trim: float = 0.10,
    grid: int = 30,
    min_obs: int = MIN_OBS,
) -> dict:
    """The band model with a threshold of its own on each side and every coefficient free in all
    three regimes (Balke and Fomby 1997), by least squares over pairs of thresholds.

    The thresholds are drawn from `grid` quantiles of the switching variable between the `trim`
    and `1 - trim` quantiles (the pre-registered 10/90) and a pair that leaves a regime with fewer
    than `min_obs` rows is skipped. It is a descriptive point estimate: the lower and upper
    thresholds are not separately identified under the null of no band, and it carries no
    standard error or interval. `search` is the symmetric, inferential reading.
    """
    y, level, lags, switch = rows(z, k, m)
    points = np.unique(np.quantile(switch, np.linspace(trim, 1 - trim, grid)))
    best = (np.inf,)
    for i, low in enumerate(points):
        for high in points[i + 1 :]:
            masks = (switch < low, (switch >= low) & (switch <= high), switch > high)
            if min(mask.sum() for mask in masks) < min_obs:
                continue
            fits = [
                _ols(
                    np.column_stack([np.ones(mask.sum()), level[mask], lags[mask]]),
                    y[mask],
                )
                for mask in masks
            ]
            total = sum(f[1] for f in fits)
            if total < best[0]:
                best = (total, low, high, masks, fits)
    ssr, low, high, masks, fits = best
    return {
        "k": k,
        "m": m,
        "lam1": float(low),
        "lam2": float(high),
        "width": float(high - low),
        "nobs": len(y),
        "n_low": int(masks[0].sum()),
        "n_mid": int(masks[1].sum()),
        "n_high": int(masks[2].sum()),
        "rho_low": float(fits[0][0][1]),
        "rho_mid": float(fits[1][0][1]),
        "rho_high": float(fits[2][0][1]),
        "ssr": ssr,
    }
