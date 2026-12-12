"""Unit-root tests on one series, and the pre-registered verdict on them.

General-purpose: takes a one-dimensional array and knows nothing about which
series it is (`ARCHITECTURE.md`). Which series, which sample and which
deterministic term are the caller's choices; the verdict rule is the one thing
fixed here, because it is a decision about how to read four tests together and
not a property of any one of them.

Named for the method's subject, the order of integration, rather than for the
`unitroot` stage that calls it, so that `core_lib` and `src` do not share a
module name (`ARCHITECTURE.md` §9).

Nothing is re-implemented. All five tests are `arch.unitroot`'s, ADF and KPSS
included (D-033): one API and one lag-selection convention serve the whole
suite, and statsmodels' tuple-to-object change in 0.16 never reaches it. This
module only collects the output in one flat row and applies the rule.
"""

from __future__ import annotations

import warnings

import numpy as np
from arch.unitroot import ADF, DFGLS, KPSS, PhillipsPerron, ZivotAndrews

#: The size of every test in the suite, and the level the 5 per cent critical
#: values in `unit_root_tests` are taken at. A constant and not a free parameter
#: for that reason: a different size would disagree with the critical values
#: reported beside the p-values.
ALPHA = 0.05


def _summary(test: ADF | PhillipsPerron | DFGLS | KPSS | ZivotAndrews, prefix: str):
    """One test's statistic, p-value, 5 per cent critical value and lag count."""
    return {
        f"{prefix}_stat": float(test.stat),
        f"{prefix}_p": float(test.pvalue),
        f"{prefix}_cv5": float(test.critical_values["5%"]),
        f"{prefix}_lag": int(test.lags),
    }


def unit_root_tests(
    y: np.ndarray,
    trend: str = "c",
    method: str = "bic",
    zivot_andrews: bool = True,
) -> dict[str, float | int]:
    """ADF, Phillips-Perron, DF-GLS, KPSS and Zivot-Andrews on one series.

    ADF is Dickey and Fuller (1979) in its augmented form, Phillips-Perron is
    Phillips and Perron (1988), DF-GLS is Elliott, Rothenberg and Stock (1996),
    KPSS is Kwiatkowski et al. (1992) and Zivot-Andrews is Zivot and Andrews
    (1992). The first three take a unit root as the null and KPSS takes
    stationarity, which is why a verdict needs all four (`verdict`).

    Parameters
    ----------
    y : array of the series, no missing values.
    trend : `"c"` for a constant, `"ct"` for a constant and a linear trend.
        The same term goes to every test, and to Zivot-Andrews as the form of
        its break (`"c"` a level shift, `"ct"` a level and a trend shift).
    method : information criterion for the lag of ADF, DF-GLS and
        Zivot-Andrews, `"bic"` (the SIC of the pre-registered rule) or `"aic"`.
        Phillips-Perron and KPSS take no lag choice and use `arch`'s automatic
        bandwidth.
    zivot_andrews : set False to skip it, for series where it is not reported.
        It is also the slow one: it fits one regression per candidate break.

    Returns
    -------
    A flat dict: `{adf,pp,dfgls,kpss,za}_{stat,p,cv5,lag}`, plus `za_break`,
    the position in `y` of the first observation of the new regime.
    """
    y = np.asarray(y, dtype=float)
    out: dict[str, float | int] = {}
    out |= _summary(ADF(y, trend=trend, method=method), "adf")
    out |= _summary(PhillipsPerron(y, trend=trend), "pp")
    out |= _summary(DFGLS(y, trend=trend, method=method), "dfgls")
    with warnings.catch_warnings():
        # arch announces that KPSS's lag is now data-dependent. That is the
        # behaviour wanted here, and the notice would print once per call.
        warnings.simplefilter("ignore", DeprecationWarning)
        out |= _summary(KPSS(y, trend=trend), "kpss")
    if zivot_andrews:
        za = ZivotAndrews(y, trend=trend, method=method)
        out |= _summary(za, "za")
        # arch keeps the statistic at every candidate break and reports only
        # the minimum; the position of that minimum is the estimated break.
        out["za_break"] = int(np.nanargmin(za._all_stats))
    return out


def fixed_lag_tests(
    y: np.ndarray, lags: int, trend: str = "c"
) -> dict[str, float | int]:
    """ADF, Phillips-Perron and KPSS with the same lag or bandwidth `lags`, chosen by the caller.

    The three tests are those of `unit_root_tests` (Dickey and Fuller 1979; Phillips and Perron 1988;
    Kwiatkowski et al. 1992, all from `arch`), but with the lag fixed and not selected by a criterion
    or by `arch`'s automatic bandwidth. A published study that fixes it can only be reproduced this
    way: Liao and Wang (2026) report statistics that match to the third decimal at a lag of 7 for all
    three tests, and match no criterion's choice.

    Returns
    -------
    A flat dict `{adf,pp,kpss}_{stat,p,cv5,lag}`, as `unit_root_tests`.
    """
    y = np.asarray(y, dtype=float)
    out: dict[str, float | int] = {}
    out |= _summary(ADF(y, lags=lags, trend=trend), "adf")
    out |= _summary(PhillipsPerron(y, lags=lags, trend=trend), "pp")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        out |= _summary(KPSS(y, lags=lags, trend=trend), "kpss")
    return out


def verdict(adf_p: float, pp_p: float, dfgls_p: float, kpss_p: float) -> str:
    """The pre-registered reading of the four tests (`PROPOSAL.md` §10).

    `I(1)` only if ADF, PP and DF-GLS all fail to reject a unit root and KPSS
    rejects stationarity. `I(0)` is the mirror image: all three reject and KPSS
    does not. Every other combination is `ambiguous` and is never settled by
    counting which way most tests lean. A test rejects when its p-value is
    below `ALPHA`.

    The rule for reading the four together is the project's own, not a
    published procedure; the tests it reads are the originals: ADF (Dickey and
    Fuller, 1979), Phillips-Perron (Phillips and Perron, 1988), DF-GLS (Elliott,
    Rothenberg and Stock, 1996) and KPSS (Kwiatkowski, Phillips, Schmidt and
    Shin, 1992).

    D-008 and `PROPOSAL.md` §10 state only the `I(1)` rule and "any other
    combination is ambiguous". The `I(0)` case is the mirror image tabulated in
    docs/learning/knowledge_base.md A5, which D-008 adopts in full. It is
    reported as the knowledge base has it and flagged for the author in D-033.
    """
    unit_root_rejected = [p < ALPHA for p in (adf_p, pp_p, dfgls_p)]
    stationarity_rejected = kpss_p < ALPHA
    if not any(unit_root_rejected) and stationarity_rejected:
        return "I(1)"
    if all(unit_root_rejected) and not stationarity_rejected:
        return "I(0)"
    return "ambiguous"
