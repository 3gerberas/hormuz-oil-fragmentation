"""The Gregory-Hansen residual-based test of cointegration with one unknown break.

General-purpose: takes an array of three series in levels, the first the one the
others are regressed on, and knows nothing about which series they are. Named for
the method.

The unit-root statistics on the residuals are `arch`'s (`ADF`, `PhillipsPerron`).
What no package supplies, and this module does, is the search over the break, the
three regressor sets, the infimum over the trimmed breaks and the test's own
critical values: they are Gregory and Hansen's Table 1, not Dickey and Fuller's.

Rows are 0-based. A break at row `b` means the dummy is 0 before row `b` and 1
from row `b` on.
"""

from __future__ import annotations

import warnings

import numpy as np
from arch.unitroot import ADF, PhillipsPerron

#: Table 1 of Gregory and Hansen (1996, p. 109) for two regressors (three series,
#: one normalised on), by model: C a level shift, CT a level shift with a trend,
#: CS a regime shift in the intercept and the slopes. The same values serve
#: `ADF*` and `Zt*`; the paper derives the limit theory for `Zt*` and expects
#: `ADF*` to share it. Checked on 22 October 2026 by local OCR of page 109 of
#: the journal reprint: the "m=2 ADF*, Z*" panel carries all nine, in the rows of
#: the three models. The column headings were not recovered, so the 1, 5 and 10
#: per cent columns are taken as the first, third and fourth value of each row.
CRITICAL_VALUES = {
    "C": {0.01: -5.44, 0.05: -4.92, 0.10: -4.69},
    "CT": {0.01: -5.80, 0.05: -5.29, 0.10: -5.03},
    "CS": {0.01: -5.97, 0.05: -5.50, 0.10: -5.23},
}


def _design(y2: np.ndarray, model: str, dummy: np.ndarray) -> np.ndarray:
    """The regressors of `y1` for `model` at one break, a constant first."""
    n = len(y2)
    const = np.ones((n, 1))
    shift = dummy[:, None]
    if model == "C":
        return np.hstack([const, shift, y2])
    if model == "CT":
        return np.hstack([const, shift, np.arange(n, dtype=float)[:, None], y2])
    return np.hstack([const, shift, y2, y2 * shift])


def _residuals(y1: np.ndarray, x: np.ndarray) -> np.ndarray:
    return y1 - x @ np.linalg.lstsq(x, y1, rcond=None)[0]


def gregory_hansen(
    data: np.ndarray, model: str, lags: int | None = None, trim: float = 0.15
) -> dict:
    """Test the null of no cointegration against cointegration with one break.

    Gregory and Hansen (1996, section 2 and Table 1). `y1` is regressed on a
    constant, a break dummy `D_t` and the other two series, and the model says what
    else breaks: `C` the intercept only, `CT` the intercept with a trend that does
    not break, `CS` the intercept and the slopes. For each break from `trim` to
    `1 - trim` of the sample, the residual is tested for a unit root with an ADF
    regression with no deterministic terms and with the Phillips-Perron `Zt`
    statistic. The test statistics are the infima over the breaks, `ADF*` and `Zt*`,
    because rejection is a very negative value; the break at the infimum is the
    estimate of the break. Each is compared with its own model's critical value,
    which allows for the search, and a rejection means cointegration with a break
    at that row. Failing to reject means neither cointegration nor a break, which
    in a short sample is low power and not evidence against a relation.

    Only three series are supported, because Table 1's values are held here for
    two regressors and no other number.

    Parameters
    ----------
    data : (T, 3) array of levels, `y1` in the first column.
    model : `"C"`, `"CT"` or `"CS"`.
    lags : lagged differences in each ADF regression; `None` picks them by BIC at
        every break.
    trim : the share of the sample kept clear of each end, 0.15 as in the paper.

    Returns
    -------
    dict with `adf_star`, `adf_break`, `zt_star`, `zt_break` (the infimum of each
    statistic and the row it is at), `adf_lag` (the lagged differences in the ADF
    regression at that row), `critical_values` (1, 5 and 10 per cent),
    `reject_5_adf` and `reject_5_zt`, and the whole search: `breaks`, `adf`,
    `adf_lags` and `zt`, one value for each break tried.
    """
    levels = np.asarray(data, dtype=float)
    if levels.shape[1] != 3:
        raise ValueError("Table 1 is held for three series: y1 and two regressors")
    if model not in CRITICAL_VALUES:
        raise ValueError(f"model must be one of {sorted(CRITICAL_VALUES)}, not {model}")
    n = len(levels)
    y1, y2 = levels[:, 0], levels[:, 1:]
    breaks = np.arange(int(trim * n), int((1 - trim) * n) + 1)
    adf, zt = np.empty(len(breaks)), np.empty(len(breaks))
    used = np.empty(len(breaks), dtype=int)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for i, b in enumerate(breaks):
            dummy = (np.arange(n) >= b).astype(float)
            resid = _residuals(y1, _design(y2, model, dummy))
            test = ADF(resid, lags=lags, trend="n", method="bic")
            adf[i], used[i] = test.stat, test.lags
            zt[i] = PhillipsPerron(resid, trend="n", test_type="tau").stat
    critical = CRITICAL_VALUES[model]
    return {
        "adf_star": float(adf.min()),
        "adf_break": int(breaks[np.argmin(adf)]),
        "adf_lag": int(used[np.argmin(adf)]),
        "zt_star": float(zt.min()),
        "zt_break": int(breaks[np.argmin(zt)]),
        "critical_values": critical,
        "reject_5_adf": bool(adf.min() < critical[0.05]),
        "reject_5_zt": bool(zt.min() < critical[0.05]),
        "breaks": breaks,
        "adf": adf,
        "adf_lags": used,
        "zt": zt,
    }
