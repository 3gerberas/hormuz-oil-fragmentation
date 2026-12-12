"""Outlier and jump detection in a price series.

General-purpose: works on any (dates, prices) pair and a candidate date to
check, with no knowledge of which contract, exchange or commodity it came from
(`ARCHITECTURE.md` -- oil- and thesis-specific logic, such as expiry rules,
lives in `src`).

Named `jumps` rather than `rolls` since 2026-10-06. It was `core_lib/rolls.py`,
which collided with `src/ingest/rolls.py` -- a thesis-specific module that imports from
it -- so two files shared a name and one depended on the other. What lives here
is the generic detector; the roll CALENDAR, which knows about NYMEX and ICE
contract rules, is `src.ingest.rolls`.
"""

from __future__ import annotations

from datetime import date

import numpy as np
from scipy.stats import median_abs_deviation


def modified_z_scores(values: np.ndarray) -> np.ndarray:
    """Iglewicz & Hoaglin's (1993) robust z-score, `(x - median) / MAD_n`, where
    `MAD_n` is the median absolute deviation scaled to be a consistent
    estimator of sigma under normality (`scipy.stats.median_abs_deviation`'s
    `scale="normal"`, equivalent to the classic `0.6745 * MAD` formulation).

    Median absolute deviation is unaffected by the handful of extreme days
    (2020, 2022, 2026) that would otherwise inflate an ordinary standard
    deviation and mask a genuine roll jump sitting inside a volatile stretch.
    Returns all zeros when `values` has no dispersion (MAD == 0).
    """
    values = np.asarray(values, dtype=float)
    scale = median_abs_deviation(values, scale="normal")
    if scale == 0:
        return np.zeros_like(values)
    return (values - np.median(values)) / scale


def detect_jump_near(
    dates: list[date],
    returns: np.ndarray,
    candidate: date,
    window: int,
    z_thresh: float,
    reference: int = 60,
) -> dict:
    """Test for an anomalous one-day move within `window` trading days of
    `candidate`, scored against a local baseline rather than the whole history.

    The baseline is the `reference` trading days immediately before and after
    the search window (pooled, excluding the window itself), so a stretch that
    is already volatile for reasons unrelated to a roll -- a war, a pandemic --
    does not raise the bar for detecting the roll jump sitting inside it, and a
    genuinely calm stretch does not manufacture one out of ordinary noise.

    `returns` should be a sign-safe return (e.g. `diff(price) / abs(price[:-1])`),
    not a log return: a series that can cross zero (WTI settled at -$37.63 on
    2020-04-20) makes `log` of a negative price NaN, which silently poisons the
    median/MAD and any window overlapping it -- confirmed by running this
    function on the real 2020 WTI series with log returns before this fix.

    `dates` and `returns` must be the same length and sorted ascending, with
    `returns[i]` the return arriving ON `dates[i]`. Returns a dict with the
    window searched, the flagged date and its |z|, and whether it cleared
    `z_thresh`; when too few reference days exist (candidate near a data
    boundary), `detected` is False and `note` explains why.
    """
    idx = next((i for i, d in enumerate(dates) if d >= candidate), len(dates))
    lo, hi = max(0, idx - window), min(len(dates), idx + window + 1)
    if lo >= hi:
        return {"detected": False, "note": "candidate outside data range"}

    returns = np.asarray(returns, dtype=float)
    ref_returns = np.concatenate(
        [returns[max(0, lo - reference) : lo], returns[hi : hi + reference]]
    )
    if ref_returns.size < 10:
        return {"detected": False, "note": "too few reference days near data boundary"}

    scale = median_abs_deviation(ref_returns, scale="normal")
    window_returns = returns[lo:hi]
    z = (
        np.zeros_like(window_returns)
        if scale == 0
        else (window_returns - np.median(ref_returns)) / scale
    )
    best = int(np.argmax(np.abs(z)))
    return {
        "detected": bool(np.abs(z[best]) >= z_thresh),
        "window_start": dates[lo],
        "window_end": dates[hi - 1],
        "flagged_date": dates[lo + best],
        "abs_z": float(np.abs(z[best])),
        "note": "",
    }
