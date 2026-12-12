"""A shift in a mean at a known date, and how often the break search finds one that is not there.

General-purpose: takes series and knows nothing about what they are. Two things live here, both
companions to `bai_perron`, whose search for breaks at unknown dates says where a mean moved but not
how much that is evidence of a real move:

1. **The shift at a known date.** When the date is given in advance, the question is a plain
   comparison of two means, with a standard error that allows for serial correlation (`shift_at`,
   with a Bartlett-weighted Newey-West long-run variance, Newey and West 1987). It needs no search
   and so has none of its multiple-testing problem. **Its z is not normal in a short window.** With
   a bandwidth that is a large share of the window and persistent noise, a z read against 1.96
   rejects far too often (Kiefer and Vogelsang 2005 give the limit theory for that case), so the
   reference is simulated instead (`null_z`, `critical_value`, `calibrated_p`) and, without the
   noise model, by the same statistic at dates where nothing is known to have happened
   (`placebo_shifts`).
2. **The calibration of the search.** The 90 per cent intervals and the sup-F tests of `bai_perron`
   say what the data would do if the noise were as modelled; what they do not say is how often the
   search *puts a break near a date* when nothing changed there, which is what makes a break near
   an event evidence or not. `replicate` simulates one series (a planted mean path, autoregressive
   noise, optionally a different noise level after the date), runs the search and the BIC choice on
   it and reports whether a break fell near the date; `summarise` turns many into rates.

The noise is an autoregression fitted to the data (`fit_ar`, Schwarz criterion) and simulated by
`simulate_ar`; it is gaussian, so a heavy tail or a volatility cluster that the autoregression
does not capture is not reproduced.
"""

from __future__ import annotations

import numpy as np
from arch.bootstrap import StationaryBootstrap
from scipy import stats
from scipy.signal import lfilter

from core_lib import bai_perron


def newey_west_variance(u: np.ndarray, lags: int) -> float:
    """The long-run variance of `u` about its mean: the variance plus Bartlett-weighted autocovariances.

    `sum over k of w_k gamma_k` with `w_k = 1 - |k| / (lags + 1)` (Newey and West 1987), so it
    is never negative. With no lags it is the sample variance.
    """
    u = np.asarray(u, dtype=float)
    u = u - u.mean()
    n = len(u)
    total = u @ u / n
    for k in range(1, lags + 1):
        total += 2 * (1 - k / (lags + 1)) * (u[k:] @ u[: n - k] / n)
    return float(total)


def shift_at(
    y: np.ndarray,
    split: int,
    baseline: int | None,
    lags: int,
    stop: int | None = None,
) -> dict:
    """The shift in the mean of `y` from the rows before `split` to the rows from it, with its test.

    `baseline` is how many rows before `split` it is compared with, or `None` for all of them.
    The rows compared are those from `split` up to `stop` (all the rest if `None`), so a sub-window
    of the rows after the split can be tested on its own. The standard error is that of a
    difference of two means, each with a Newey-West long-run variance with `lags` lags (Newey and
    West 1987), so that it allows for serial correlation and for a different variance on either
    side. `z` is the shift over it and `p_normal` the two-sided normal probability, **which is only
    a guide**: it is too small when `lags` is a large share of the window (see `null_z`).

    Returns
    -------
    dict with `shift`, `se`, `z`, `p_normal`, `n_base` and `n_post`.
    """
    y = np.asarray(y, dtype=float)
    pre = y[:split] if baseline is None else y[max(split - baseline, 0) : split]
    post = y[split:stop]
    shift = float(post.mean() - pre.mean())
    se = float(
        np.sqrt(
            newey_west_variance(pre, lags) / len(pre)
            + newey_west_variance(post, lags) / len(post)
        )
    )
    z = shift / se
    return {
        "shift": shift,
        "se": se,
        "z": z,
        "p_normal": float(2 * stats.norm.sf(abs(z))),
        "n_base": len(pre),
        "n_post": len(post),
    }


def _nw_rows(u: np.ndarray, lags: int) -> np.ndarray:
    """`newey_west_variance` (Newey and West 1987) of every row of `u`."""
    u = u - u.mean(axis=1, keepdims=True)
    n = u.shape[1]
    total = (u * u).sum(axis=1) / n
    for k in range(1, lags + 1):
        total += 2 * (1 - k / (lags + 1)) * (u[:, k:] * u[:, : n - k]).sum(axis=1) / n
    return total


def shift_z(rows: np.ndarray, n_base: int, lags: int) -> np.ndarray:
    """The z of `shift_at` for each row of `rows`, the first `n_base` columns being the baseline.

    The same statistic as `shift_at(row, n_base, n_base, lags)["z"]`, computed for many series at once:
    the difference of the two means over its Newey-West standard error (Newey and West 1987).
    """
    rows = np.atleast_2d(np.asarray(rows, dtype=float))
    base, post = rows[:, :n_base], rows[:, n_base:]
    variance = (
        _nw_rows(base, lags) / base.shape[1] + _nw_rows(post, lags) / post.shape[1]
    )
    return (post.mean(axis=1) - base.mean(axis=1)) / np.sqrt(variance)


def simulate_rows(
    phi: np.ndarray,
    variance: float,
    n: int,
    reps: int,
    rng: np.random.Generator,
    burn: int = 300,
) -> np.ndarray:
    """`reps` series of `n` values of a gaussian autoregression, one per row (`simulate_ar` for many).

    The recursion `u_t = phi_1 u_(t-1) + ... + phi_p u_(t-p) + e_t` (Hamilton 1994, chapter 3), run as a
    linear filter of the shocks.
    """
    e = rng.normal(scale=np.sqrt(variance), size=(reps, n + burn))
    u = lfilter(
        [1.0], np.concatenate([[1.0], -np.asarray(phi, dtype=float)]), e, axis=1
    )
    return u[:, burn:]


def null_z(
    *,
    phi: np.ndarray,
    variance: float,
    scale: float,
    n_base: int,
    n_post: int,
    lags: int,
    reps: int,
    seed,
    base_mean: np.ndarray | None = None,
    chunk: int = 500,
) -> np.ndarray:
    """The z of `shift_at` on `reps` simulated series in which nothing moved at the split.

    Each series is autoregressive noise (`phi`, `variance`), multiplied by `scale` after the split,
    around a baseline mean path `base_mean` (zero if `None`; regimes are allowed) and a post-split
    mean equal to the baseline's own average, which is what "no shift" means for a baseline that
    averages over regimes. The draws are the reference distribution for the z of the data: its
    quantile is the critical value, and its tail beyond the observed z the p-value, in samples where
    the normal approximation is poor. `seed` is anything `numpy.random.default_rng` takes.
    """
    rng = np.random.default_rng(seed)
    mean = np.zeros(n_base) if base_mean is None else np.asarray(base_mean, dtype=float)
    out = []
    for lo in range(0, reps, chunk):
        u = simulate_rows(phi, variance, n_base + n_post, min(chunk, reps - lo), rng)
        u[:, n_base:] *= scale
        u[:, :n_base] += mean
        u[:, n_base:] += mean.mean()
        out.append(shift_z(u, n_base, lags))
    return np.concatenate(out)


def critical_value(null: np.ndarray, level: float = 0.05) -> float:
    """The `1 - level` quantile of `|null|`: a two-sided test rejects when `|z|` exceeds it.

    The critical value of a Monte Carlo test, read from the reference `null` in place of the normal one
    (see `null_z` and Kiefer and Vogelsang 2005).
    """
    return float(np.quantile(np.abs(null), 1 - level))


def calibrated_p(z: float, null: np.ndarray) -> float:
    """The share of `null` draws at least as far from zero as `z`, counting `z` itself as one draw.

    The Monte Carlo p-value with the observed statistic added to the draws, which keeps it from being
    exactly zero and the test exact in size (North, Curtis and Sham 2002; Davison and Hinkley 1997).
    """
    null = np.abs(np.asarray(null, dtype=float))
    return float((1 + (null >= abs(z)).sum()) / (1 + len(null)))


def placebo_shifts(
    y: np.ndarray, n_base: int, n_post: int, lags: int
) -> tuple[np.ndarray, np.ndarray]:
    """The shift and its z at every split of `y` with `n_base` rows before it and `n_post` after.

    The same statistic as the one tested at a known date, at every date where nothing is known to
    have happened: the real value's rank among them says how unusual it is without any model of the
    noise. This is a placebo test in time, in the sense of Abadie, Diamond and Hainmueller (2010): the
    effect is taken as unusual only if it is large among dates with no event. The windows overlap, so
    there are few independent ones, and a real shift in `y` is in the reference, which makes the
    comparison conservative.

    Returns
    -------
    `(shift, z)`, each with one entry per split, the first at row `n_base`.
    """
    rows = np.lib.stride_tricks.sliding_window_view(
        np.asarray(y, dtype=float), n_base + n_post
    )
    shift = rows[:, n_base:].mean(axis=1) - rows[:, :n_base].mean(axis=1)
    return shift, shift_z(rows, n_base, lags)


def sd_ratio_interval(
    post: np.ndarray,
    pre: np.ndarray,
    block: int,
    reps: int,
    seed,
    level: float = 0.90,
) -> tuple[float, float]:
    """A percentile interval for the ratio of the standard deviation of `post` to that of `pre`.

    Each sample is resampled by the stationary bootstrap with mean block length `block` (arch;
    Politis and Romano 1994), independently of the other, and the ratio of the two standard
    deviations taken on each of `reps` draws. The two windows are treated as independent, so each
    has its own stream: `seed` is anything `numpy.random.default_rng` takes and the two streams are
    spawned from it.
    """

    def spread(x: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        bootstrap = StationaryBootstrap(block, np.asarray(x, dtype=float), seed=rng)
        return bootstrap.apply(lambda a: a.std(ddof=1), reps).ravel()

    rng_post, rng_pre = np.random.default_rng(seed).spawn(2)
    ratio = spread(post, rng_post) / spread(pre, rng_pre)
    return tuple(
        float(q) for q in np.quantile(ratio, [(1 - level) / 2, (1 + level) / 2])
    )


def fit_ar(u: np.ndarray, max_lags: int = 8) -> tuple[np.ndarray, float]:
    """An autoregression of `u` by least squares, its order chosen by the Schwarz criterion.

    The orders 1 to `max_lags` are compared on one sample (the rows after the first
    `max_lags`), so the criteria are comparable (Schwarz 1978; the criterion is
    `ln(variance) + p ln(n) / n`).

    Returns
    -------
    `(phi, variance)`: the coefficients and the variance of the innovations.
    """
    u = np.asarray(u, dtype=float)
    n = len(u)
    target = u[max_lags:]
    best = None
    for p in range(1, max_lags + 1):
        lags = np.column_stack([u[max_lags - j : n - j] for j in range(1, p + 1)])
        phi = np.linalg.lstsq(lags, target, rcond=None)[0]
        e = target - lags @ phi
        variance = float(e @ e / len(target))
        score = np.log(variance) + p * np.log(len(target)) / len(target)
        if best is None or score < best[0]:
            best = (score, phi, variance)
    return best[1], best[2]


def simulate_ar(
    phi: np.ndarray, variance: float, n: int, rng: np.random.Generator, burn: int = 300
) -> np.ndarray:
    """`n` values of a gaussian autoregression with coefficients `phi` and innovation `variance`.

    The recursion `u_t = phi_1 u_(t-1) + ... + phi_p u_(t-p) + e_t` (Hamilton 1994, chapter 3).
    The first `burn` values are discarded so that the start does not show.
    """
    phi = np.asarray(phi, dtype=float)
    p = len(phi)
    e = rng.normal(scale=np.sqrt(variance), size=n + burn)
    u = np.zeros(n + burn)
    for t in range(p, n + burn):
        u[t] = phi @ u[t - p : t][::-1] + e[t]
    return u[burn:]


def replicate(
    *,
    seed,
    mean_path: np.ndarray,
    phi: np.ndarray,
    variance: float,
    scale: float,
    split: int,
    days: np.ndarray,
    at_day: float,
    window: float,
    trim: float,
    max_breaks: int,
    level: float = 0.90,
) -> dict:
    """One simulated series put through the break search: did a break fall near `at_day`?

    The series is `mean_path` plus autoregressive noise, multiplied by `scale` from row `split`
    on (1 for no change in the noise level). The search and the BIC choice are those of
    `bai_perron` with `trim` and `max_breaks`. A break is *near* if its row's value in `days`
    (any time unit) is within `window` of `at_day`.

    `seed` is anything `numpy.random.default_rng` takes, so a replication is reproducible from
    its seed whatever else runs beside it. A function of plain arguments and a plain result, so
    that replications can be spread over processes.

    Returns
    -------
    dict with `near`; if near, `error` (the nearest break less `at_day`, in the units of `days`),
    `holds` (whether the `level` interval of that break holds row `split`) and `width` (of the
    interval, in those units), else `None` for each; `m`, the number of breaks chosen; and `near_m2`,
    whether the best partition with two breaks has one near `at_day`, the order in which the search
    puts a break near a date before the criterion has chosen how many to keep.
    """
    rng = np.random.default_rng(seed)
    noise = simulate_ar(phi, variance, len(mean_path), rng)
    noise[split:] *= scale
    y = np.asarray(mean_path, dtype=float) + noise
    parts = bai_perron.partitions(y, max_breaks, trim)
    m = int(np.argmin(bai_perron.bic(parts["ssr"], len(y))))
    rows = parts["breaks"][m]
    close = [b for b in rows if abs(days[b] - at_day) <= window]
    near_m2 = any(abs(days[b] - at_day) <= window for b in parts["breaks"][2])
    if not close:
        return {
            "near": False,
            "error": None,
            "holds": None,
            "width": None,
            "m": m,
            "near_m2": near_m2,
        }
    nearest = min(close, key=lambda b: abs(days[b] - at_day))
    lo, hi, _ = bai_perron.break_date_intervals(y, rows, level)
    j = list(rows).index(nearest)
    return {
        "near": True,
        "error": float(days[nearest] - at_day),
        "holds": bool(lo[j] <= split <= hi[j]),
        "width": float(days[hi[j]] - days[lo[j]]),
        "m": m,
        "near_m2": near_m2,
    }


def summarise(runs: list[dict]) -> dict:
    """Rates from many `replicate` results.

    `near_share` is the share with a break near the date and `near_se` its binomial standard
    error; `median_abs_error`, `holds_share` and `median_width` are over the replications that were
    near (`None` if none was); `mean_breaks` is the mean number of breaks the BIC chose; and
    `near_m2_share` the share in which the best two-break partition has a break near the date.
    """
    reps = len(runs)
    near = [r for r in runs if r["near"]]
    share = len(near) / reps
    return {
        "reps": reps,
        "near_share": share,
        "near_se": float(np.sqrt(share * (1 - share) / reps)),
        "median_abs_error": float(np.median([abs(r["error"]) for r in near]))
        if near
        else None,
        "holds_share": float(np.mean([r["holds"] for r in near])) if near else None,
        "median_width": float(np.median([r["width"] for r in near])) if near else None,
        "mean_breaks": float(np.mean([r["m"] for r in runs])),
        "near_m2_share": float(np.mean([r["near_m2"] for r in runs])),
    }
