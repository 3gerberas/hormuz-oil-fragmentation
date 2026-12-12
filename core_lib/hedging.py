"""The minimum-variance hedge ratio and hedge effectiveness, with a stationary bootstrap.

A position long one unit of an exposure and short `h` units of a hedge earns `e - h f`, where `e` and
`f` are the two returns. The `h` that minimises the variance of that return is

    h* = Cov(e, f) / Var(f),

which is the slope of the least-squares regression of `e` on a constant and `f` (Ederington, 1979,
"The hedging performance of the new futures markets", Journal of Finance 34(1), 157-170, eq. 4;
Di et al., 2021, eq. 9, with the conditioning dropped). Its standard error is the regression's,
`sqrt(s^2 / Sxx)` with `s^2` the residual variance on `n - 2` degrees of freedom.

Hedge effectiveness is the share of the unhedged variance the hedge removes,

    HE = 1 - Var(e - h f) / Var(e)

(Ederington, 1979, eq. 5; Di et al., 2021, eq. 10). At `h = h*` estimated on the same rows it equals
the R squared of the regression and the squared correlation of the two returns, so it lies in
[0, 1]. At any other ratio, such as one estimated on an earlier sample, it can be negative: the hedge
then adds variance, which is a result and not an error.

The bootstrap resamples the pairs `(e_t, f_t)` together in the stationary blocks of Politis and
Romano (1994, "The stationary bootstrap", JASA 89(428), 1303-1313), through
`arch.bootstrap.StationaryBootstrap`, and refits the regression on each draw. Resampling the legs
apart would break the covariance the ratio estimates. A block length of one is the independent
bootstrap.

Pure NumPy: arrays in, floats and arrays out, no I/O and no `config` (`ARCHITECTURE.md` §9).
"""

from __future__ import annotations

import numpy as np
from arch.bootstrap import StationaryBootstrap


def _checked(exposure: np.ndarray, hedge: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    e = np.asarray(exposure, dtype=float)
    f = np.asarray(hedge, dtype=float)
    if e.ndim != 1 or e.shape != f.shape:
        raise ValueError("the exposure and the hedge must be 1-d and the same length")
    if len(e) < 3:
        raise ValueError("a slope with a standard error needs at least three rows")
    if not (np.isfinite(e).all() and np.isfinite(f).all()):
        raise ValueError("every return must be finite")
    return e, f


def _slope(e: np.ndarray, f: np.ndarray) -> tuple[float, float, float, float]:
    """The slope, intercept, residual sum of squares and Sxx of `e` on a constant and `f`."""
    fd = f - f.mean()
    ed = e - e.mean()
    sxx = float(fd @ fd)
    ratio = float(fd @ ed) / sxx
    resid = ed - ratio * fd
    return ratio, float(e.mean() - ratio * f.mean()), float(resid @ resid), sxx


def hedge_regression(exposure: np.ndarray, hedge: np.ndarray) -> dict[str, float]:
    """The minimum-variance hedge ratio of `exposure` on `hedge`, its standard error and the hedge
    effectiveness (Ederington, 1979, eqs. 4 and 5).

    Parameters
    ----------
    exposure, hedge
        The two returns on the same rows, 1-d, finite, at least three rows.

    Returns
    -------
    dict
        `ratio` (the OLS slope, h*), `se` (its standard error, residual variance on n - 2 degrees
        of freedom), `intercept`, `r_squared`, `effectiveness` (1 - Var(e - h* f) / Var(e), equal
        to `r_squared`), `var_unhedged` and `var_hedged` (sample variances, n - 1), and `nobs`.
    """
    e, f = _checked(exposure, hedge)
    n = len(e)
    ratio, intercept, ssr, sxx = _slope(e, f)
    ed = e - e.mean()
    sst = float(ed @ ed)
    var_unhedged = sst / (n - 1)
    var_hedged = float(np.var(e - ratio * f, ddof=1))
    return {
        "ratio": ratio,
        "se": float(np.sqrt(ssr / (n - 2) / sxx)),
        "intercept": intercept,
        "r_squared": 1.0 - ssr / sst,
        "effectiveness": 1.0 - var_hedged / var_unhedged,
        "var_unhedged": var_unhedged,
        "var_hedged": var_hedged,
        "nobs": n,
    }


def effectiveness(exposure: np.ndarray, hedge: np.ndarray, ratio: float) -> float:
    """Hedge effectiveness of a given `ratio` on these rows, 1 - Var(e - ratio f) / Var(e)
    (Ederington, 1979, eq. 5). Negative when the ratio adds variance, as a stale one can."""
    e, f = _checked(exposure, hedge)
    return 1.0 - float(np.var(e - ratio * f, ddof=1) / np.var(e, ddof=1))


def bootstrap_hedge(
    exposure: np.ndarray,
    hedge: np.ndarray,
    block: int,
    reps: int,
    seed: np.random.Generator | int,
) -> dict[str, np.ndarray]:
    """`reps` stationary-bootstrap draws of the hedge ratio and the hedge effectiveness.

    The pairs are resampled together in blocks of mean length `block` (Politis and Romano, 1994;
    `arch.bootstrap.StationaryBootstrap`); `block = 1` is the independent bootstrap. Each draw refits
    `hedge_regression`, so each effectiveness is the in-sample one of its own ratio.

    Returns
    -------
    dict
        `ratio` and `effectiveness`, each an array of `reps` draws.
    """
    e, f = _checked(exposure, hedge)
    bs = StationaryBootstrap(block, e, f, seed=seed)

    def statistic(e_draw: np.ndarray, f_draw: np.ndarray) -> np.ndarray:
        ratio, _, ssr, _ = _slope(e_draw, f_draw)
        ed = e_draw - e_draw.mean()
        return np.array([ratio, 1.0 - ssr / float(ed @ ed)])

    draws = bs.apply(statistic, reps)
    return {"ratio": draws[:, 0], "effectiveness": draws[:, 1]}
