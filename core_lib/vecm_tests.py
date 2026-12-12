"""Tests on the rank-one error-correction model that `cointegration` does not hold.

General-purpose: takes arrays of series in levels (`ARCHITECTURE.md`). `cointegration`
estimates the model and tests weak exogeneity; this module adds what the comparison of
two windows needs:

- `reduced_rank_beta` and `ecm_given_beta`: the model with the cointegrating vector
  given. With `beta` fixed the maximum-likelihood estimates of the rest are ordinary
  least squares, so `ecm_given_beta` at the package's `beta` returns the package's
  `alpha` and its (conditional) standard errors to the digit, which a test checks; it
  is the estimator the bootstrap runs, a few milliseconds a draw.
- `impulse_columns` and the `exog` argument of both: one-day dummies for chosen rows, such as
  the days a contract rolled, in the Johansen step and in the regression, so that a check can
  say what an estimate is without those rows (a dummy on a row fits it exactly).
- `alpha_contributions`: what each row adds to one series' adjustment coefficient, so that a
  check can say how much of an estimate the rows of chosen days carry.
- `robust_alpha_se`: White's heteroskedasticity-consistent standard error of the adjustment,
  beside the usual one `ecm_given_beta` returns.
- `lr_beta_restriction`: the likelihood-ratio test that the cointegrating vector is a
  given one, such as the law of one price `(1, -1, 0)` (Johansen 1995, ch. 7).
- `bootstrap_alpha_z`: the studentised bootstrap of the difference of one adjustment
  coefficient between two windows (the headline test).
- `alpha_band`: the studentised bootstrap interval of one adjustment coefficient in one
  window, with the cointegrating vector re-estimated in every draw or held at a given
  one, so that an estimate can be drawn window by window with its band.

Lag orders are lagged differences, `k_ar_diff`, as in `cointegration`.
"""

from __future__ import annotations

import numpy as np
from arch.bootstrap import StationaryBootstrap
from scipy.stats import chi2, norm

from core_lib import cointegration as coint


def impulse_columns(n_rows: int, rows, k_ar_diff: int) -> np.ndarray:
    """One-day dummies for the level rows `rows`, as the `exog` of the functions here.

    Row `r` enters the change that ends on it, so a one on row `r` takes that day's change out
    of the equations (it is fitted exactly, the same as leaving the day's equation out). Rows
    among the first `k_ar_diff + 1`, which no estimated change ends on, and repeated rows get
    no column. Returns an array with one row per level and one column per day kept.
    """
    kept = sorted({int(r) for r in rows if r > k_ar_diff})
    columns = np.zeros((n_rows, len(kept)))
    columns[kept, np.arange(len(kept))] = 1.0
    return columns


def reduced_rank_beta(
    levels: np.ndarray, k_ar_diff: int, exog: np.ndarray | None = None
) -> np.ndarray:
    """The Johansen estimate of the cointegrating vector at rank one, its first element 1.

    The first canonical vector of the lagged levels against the changes once a constant
    and `k_ar_diff` lagged changes are taken out (Johansen 1991), the same vector as the
    package's `VECM` and normalised on the first series as it is. `exog`, one row per level
    (`impulse_columns`), is taken out with them.
    """
    levels = np.asarray(levels, dtype=float)
    changes = np.diff(levels, axis=0)
    k = k_ar_diff
    controls = coint._controls(changes, k, exog)
    vectors = coint._canonical(changes[k:], levels[k:-1], controls)[1]
    return vectors[:, 0] / vectors[0, 0]


def ecm_given_beta(
    levels: np.ndarray,
    k_ar_diff: int,
    beta: np.ndarray,
    exog: np.ndarray | None = None,
) -> dict:
    """The error-correction model with `beta` given: least squares equation by equation.

    `dX_t = alpha beta' X_{t-1} + c + Gamma_1 dX_{t-1} + ... + e_t`, the constant and the
    lagged changes unrestricted, and `exog` (one row per level, `impulse_columns`) when
    given. The standard errors of `alpha` are the usual ones with
    the variance divided by the rows used, which is the package's (conditional on `beta`).

    Returns
    -------
    dict with `nobs`, `t_eff`, `alpha`, `alpha_se`, `alpha_t`, `alpha_p` (normal,
    two-sided), `rho` (`beta' alpha`, the speed at which the spread corrects) and its
    standard error `rho_se` (conditional on `beta`, like those of `alpha`), `coef` (the error-correction term, the constant and the lagged changes by
    row, one column for each series) and `resid`.
    """
    levels = np.asarray(levels, dtype=float)
    changes = np.diff(levels, axis=0)
    k = k_ar_diff
    t = len(changes) - k
    x = np.column_stack([levels[k:-1] @ beta, coint._controls(changes, k, exog)])
    coef = np.linalg.lstsq(x, changes[k:], rcond=None)[0]
    resid = changes[k:] - x @ coef
    sigma = resid.T @ resid / t
    scale = np.linalg.inv(x.T @ x)[0, 0]
    se = np.sqrt(np.diag(sigma) * scale)
    b = np.asarray(beta, dtype=float)
    return {
        "nobs": len(levels),
        "t_eff": t,
        "alpha": coef[0],
        "alpha_se": se,
        "alpha_t": coef[0] / se,
        "alpha_p": 2 * norm.sf(np.abs(coef[0] / se)),
        "rho": float(b @ coef[0]),
        "rho_se": float(np.sqrt(scale * b @ sigma @ b)),
        "coef": coef,
        "resid": resid,
    }


def robust_alpha_se(
    levels: np.ndarray,
    k_ar_diff: int,
    beta: np.ndarray,
    exog: np.ndarray | None = None,
) -> np.ndarray:
    """White's (1980) standard error of the adjustment coefficient of each series, `beta` given.

    The sandwich of the same least-squares fit as `ecm_given_beta`, `(X'X)^-1 X' diag(e^2) X
    (X'X)^-1`, taken at the error-correction term, so it allows the variance of the shock to move
    with the regressors. It does not allow for serial correlation of the residuals.
    """
    levels = np.asarray(levels, dtype=float)
    changes = np.diff(levels, axis=0)
    k = k_ar_diff
    x = np.column_stack([levels[k:-1] @ beta, coint._controls(changes, k, exog)])
    resid = changes[k:] - x @ np.linalg.lstsq(x, changes[k:], rcond=None)[0]
    inverse = np.linalg.inv(x.T @ x)
    out = []
    for i in range(resid.shape[1]):
        weighted = x * resid[:, [i]]
        out.append(np.sqrt((inverse @ (weighted.T @ weighted) @ inverse)[0, 0]))
    return np.array(out)


def alpha_contributions(
    levels: np.ndarray,
    k_ar_diff: int,
    beta: np.ndarray,
    series: int,
    exog: np.ndarray | None = None,
) -> tuple[np.ndarray, float]:
    """What each row adds to one series' adjustment coefficient, `beta` given.

    By Frisch and Waugh the coefficient is `sum(e * d) / sum(e ** 2)`, with `e` the error-correction
    term and `d` the change of the series, each with the constant, the lagged changes and `exog`
    taken out. Returns the products `e * d`, one for each row the model estimates on (the row that
    ends on level `k_ar_diff + 1 + j` is `j`), and the denominator, so `contributions.sum() /
    scale` is `alpha` of `ecm_given_beta` and a row's share of it is its product over the sum.
    """
    levels = np.asarray(levels, dtype=float)
    changes = np.diff(levels, axis=0)
    k = k_ar_diff
    controls = coint._controls(changes, k, exog)
    term, change = levels[k:-1] @ beta, changes[k:, series]
    out = []
    for v in (term, change):
        out.append(v - controls @ np.linalg.lstsq(controls, v, rcond=None)[0])
    return out[0] * out[1], float((out[0] ** 2).sum())


def half_life(rho: float) -> float | None:
    """Periods in which half a deviation of the spread is gone, `ln 2 / |ln|1 + rho||`.

    The exact discrete form: the spread is multiplied by `1 + rho` each period once the
    constant and the lagged changes are set aside (`rho = beta' alpha`). It decays only
    when `1 + rho` lies strictly between -1 and 1, and the value is `None` otherwise.
    """
    m = abs(1 + rho)
    return float(np.log(2) / abs(np.log(m))) if 0 < m < 1 else (0.0 if m == 0 else None)


def half_life_interval(
    rho: float, se: float, level: float = 0.90
) -> tuple[float | None, float | None]:
    """The half-life of the two-sided interval for `rho`, `rho` plus or minus `z se`.

    The half-life grows with `|1 + rho|` between 0 and 1, so the ends are those of the
    interval's smallest and largest `|1 + rho|`. The upper end is `None` (unbounded) when the
    interval reaches a `rho` at which the spread does not decay (`|1 + rho| >= 1`).
    """
    z = norm.ppf(0.5 + level / 2)
    lo, hi = rho - z * se, rho + z * se
    spans = lo <= -1 <= hi
    near = 0.0 if spans else min(abs(1 + lo), abs(1 + hi))
    far = max(abs(1 + lo), abs(1 + hi))
    return half_life(near - 1), half_life(far - 1)


def lr_beta_restriction(levels: np.ndarray, k_ar_diff: int, beta: np.ndarray) -> dict:
    """Likelihood-ratio test that the cointegrating vector is `beta`, at rank one.

    Johansen (1995, ch. 7), a fully specified vector. With `beta` given, the error
    correction term `beta' X_{t-1}` is one regressor, the restricted fit is least squares
    on it, and the statistic is `T [ln(1 - l_b) - ln(1 - l_1)]`, where `l_1` is the
    largest squared canonical correlation of the unrestricted problem and `l_b` the
    squared canonical correlation of the changes with `beta' X_{t-1}`. It is asymptotically
    chi-squared with `N - 1` degrees of freedom, the free elements of a vector fixed up to
    scale. The null is rejected when the relation is not the given one.

    Returns
    -------
    dict with `lr`, `p` and `df`.
    """
    levels = np.asarray(levels, dtype=float)
    changes = np.diff(levels, axis=0)
    k = k_ar_diff
    controls = coint._controls(changes, k)
    r0 = coint._residuals(changes[k:], controls)
    r1 = coint._residuals(levels[k:-1], controls)
    t = len(r0)
    s00, s11, s01 = r0.T @ r0 / t, r1.T @ r1 / t, r0.T @ r1 / t
    b = np.asarray(beta, dtype=float)
    restricted = float(b @ s01.T @ np.linalg.solve(s00, s01) @ b / (b @ s11 @ b))
    largest = float(coint._squared_correlations(changes[k:], levels[k:-1], controls)[0])
    lr = float(t * (np.log(1 - restricted) - np.log(1 - largest)))
    df = levels.shape[1] - 1
    return {"lr": lr, "p": float(chi2.sf(lr, df)), "df": df}


def simulate_ecm(
    levels: np.ndarray, k_ar_diff: int, beta: np.ndarray, coef: np.ndarray, draws
) -> np.ndarray:
    """Data sets generated recursively from a fitted `ecm_given_beta`, one for each of `draws`.

    `draws` has shape `(n_paths, rows, series)`, residual rows laid out as `resid` of the
    fit. The first `k_ar_diff + 1` observations are the data's. Fed the fit's own residuals
    in order, the recursion returns the data.
    """
    levels = np.asarray(levels, dtype=float)
    n, m = levels.shape
    k = k_ar_diff
    n_paths = len(draws)
    paths = np.empty((n_paths, n, m))
    paths[:, : k + 1] = levels[: k + 1]
    steps = np.empty((n_paths, n - 1, m))
    steps[:, :k] = np.diff(levels, axis=0)[:k]
    for j in range(k, n - 1):
        lags = steps[:, j - k : j][:, ::-1].reshape(n_paths, -1)
        x = np.column_stack([paths[:, j] @ beta, np.ones(n_paths), lags])
        steps[:, j] = x @ coef + draws[:, j - k]
        paths[:, j + 1] = paths[:, j] + steps[:, j]
    return paths


def johansen_alpha(
    levels: np.ndarray, k_ar_diff: int, series: int
) -> tuple[float, float]:
    """`alpha` of one series and its standard error at the Johansen `beta`."""
    fit = ecm_given_beta(levels, k_ar_diff, reduced_rank_beta(levels, k_ar_diff))
    return float(fit["alpha"][series]), float(fit["alpha_se"][series])


def _alpha_draws(
    levels: np.ndarray,
    k: int,
    series: int,
    n_boot: int,
    block: int,
    seed,
    beta: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """`alpha` of `series` and its standard error in each of `n_boot` residual-bootstrap data
    sets from the window's own fitted model, `beta` re-estimated in every one, or, if `beta`
    is given, held at it in the fit and in every draw. `seed` is anything `arch`'s
    stationary bootstrap takes, an integer or a `numpy` generator."""
    fixed = beta is not None
    beta = np.asarray(beta, dtype=float) if fixed else reduced_rank_beta(levels, k)
    fit = ecm_given_beta(levels, k, beta)
    resamples = np.stack(
        [
            draw[0][0]
            for draw in StationaryBootstrap(block, fit["resid"], seed=seed).bootstrap(
                n_boot
            )
        ]
    )
    paths = simulate_ecm(levels, k, beta, fit["coef"], resamples)
    alpha, se = np.empty(n_boot), np.empty(n_boot)
    for i, path in enumerate(paths):
        refit = ecm_given_beta(path, k, beta if fixed else reduced_rank_beta(path, k))
        alpha[i], se[i] = refit["alpha"][series], refit["alpha_se"][series]
    return alpha, se


def alpha_band(
    levels: np.ndarray,
    k_ar_diff: int,
    series: int,
    n_boot: int,
    block: int,
    seed,
    beta: np.ndarray | None = None,
    level: float = 0.90,
) -> dict:
    """The studentised bootstrap interval of one window's adjustment coefficient.

    The window is fitted at rank one (`ecm_given_beta`), at its own Johansen `beta` or at the
    `beta` given. Its residuals are resampled in rows by the stationary bootstrap (mean block
    length `block`; `block = 1` is the independent draw), `n_boot` data sets are generated
    recursively from the fit, and `alpha` and its standard error are re-estimated in every
    one, `beta` too unless it is given. With `t* = (alpha* - alpha) / se*` the interval is
    `alpha - q_hi se` to `alpha - q_lo se`, `q_lo` and `q_hi` the `(1 - level) / 2` and
    `(1 + level) / 2` quantiles of the finite `t*`, so it is centred on the estimate and not on
    the draws, which sit off it when `beta` is re-estimated (Davison and Hinkley 1997,
    section 5.2). `se` is the estimate's own, conditional on `beta`.

    Returns
    -------
    dict with `alpha`, `se`, `lo`, `hi`, `n_valid` (the finite `t*`) and `beta` (the one used).
    """
    given = beta
    beta = reduced_rank_beta(levels, k_ar_diff) if given is None else np.asarray(given)
    fit = ecm_given_beta(levels, k_ar_diff, beta)
    alpha, se = float(fit["alpha"][series]), float(fit["alpha_se"][series])
    draws, errors = _alpha_draws(
        levels, k_ar_diff, series, n_boot, block, seed, beta=given
    )
    t = (draws - alpha) / errors
    t = t[np.isfinite(t)]
    tail = 100 * (1 - level) / 2
    q_lo, q_hi = np.percentile(t, [tail, 100 - tail])
    return {
        "alpha": alpha,
        "se": se,
        "lo": float(alpha - q_hi * se),
        "hi": float(alpha - q_lo * se),
        "n_valid": len(t),
        "beta": beta,
    }


def bootstrap_alpha_z(
    pre: np.ndarray,
    post: np.ndarray,
    k_ar_diff: int,
    series: int,
    n_boot: int,
    block: int,
    seed: int,
) -> dict:
    """Studentised bootstrap of `z = (alpha_pre - alpha_post) / sqrt(se_pre^2 + se_post^2)`.

    Each window is fitted at rank one with its own `beta` (`ecm_given_beta` at
    `reduced_rank_beta`), its residuals are resampled in rows by the stationary bootstrap
    (the windows independently, seeds `seed` and `seed + 1`), `n_boot` data sets are
    generated recursively from each fitted model, and `alpha` and its standard error are
    re-estimated in every one, `beta` too. The bootstrap statistic is the draw's
    difference, centred on the estimate, over the draw's own standard error, so the
    statistic is read against its own distribution and not against the normal. The
    one-sided p-value of `alpha_post < alpha_pre` is `(1 + #{z* >= z}) / (n_boot + 1)`
    (Davison and Hinkley 1997, section 4.4) over the draws whose statistic is finite.

    Returns
    -------
    dict with `z`, `diff` (the estimate `alpha_pre - alpha_post`), `p`, `p_normal` (the
    one-sided p-value from the normal), `diff_se` and `diff_lo`, `diff_hi` (the standard
    deviation and the 90 per cent percentile interval of the draws' difference),
    `n_valid`, `z_boot`, `diff_boot` (the draws' differences) and `se_boot` (their standard
    errors, the denominator of `z_boot`).
    """
    a_pre, s_pre = johansen_alpha(pre, k_ar_diff, series)
    a_post, s_post = johansen_alpha(post, k_ar_diff, series)
    diff = a_pre - a_post
    z = diff / np.hypot(s_pre, s_post)
    ap, sp = _alpha_draws(pre, k_ar_diff, series, n_boot, block, seed)
    aq, sq = _alpha_draws(post, k_ar_diff, series, n_boot, block, seed + 1)
    draws = ap - aq
    z_boot = (draws - diff) / np.hypot(sp, sq)
    finite = np.isfinite(z_boot)
    return {
        "z": float(z),
        "diff": float(diff),
        "p": float((1 + np.sum(z_boot[finite] >= z)) / (finite.sum() + 1)),
        "p_normal": float(norm.sf(z)),
        "diff_se": float(np.std(draws[finite], ddof=1)),
        "diff_lo": float(np.percentile(draws[finite], 5)),
        "diff_hi": float(np.percentile(draws[finite], 95)),
        "n_valid": int(finite.sum()),
        "z_boot": z_boot,
        "diff_boot": draws,
        "se_boot": np.hypot(sp, sq),
    }
