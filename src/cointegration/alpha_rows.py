"""The schema and the helpers that the checks on the alpha reconciliation share.

Every check writes rows of one long table, `T23_alpha_robustness.csv`, so each row has
every column and a check leaves empty the ones it does not use. The checks live in
`alpha_checks` (Di et al.'s setting, leave one out, impulse dummies), `alpha_arms`
(logarithms, yuan, order three) and `alpha_inference` (residual diagnostics, bootstrap).
"""

from __future__ import annotations

import numpy as np

from core_lib import cointegration
from src.cointegration import johansen, reconcile, vecm

COLUMNS = (
    "check",
    "frequency",
    "sample",
    "calendar",
    "k_ar_diff",
    "rank",
    "dropped_date",
    "series",
    "nobs",
    "johansen_rank",
    "alpha",
    "alpha_se",
    "lr",
    "lr_p",
    "df",
    "boot_p",
    "boot_p_iid",
    "boot_med",
    "boot_med_iid",
    "lb_p",
    "arch_p",
)
#: The labels of the three series in `johansen.SERIES` order.
LABELS = tuple(vecm.LABELS[name] for name in johansen.SERIES)


def row(check: str, cell: tuple, k: int, rank: int, series: str, **values) -> dict:
    """One table row: every column present, empty unless `values` fills it."""
    named = dict(zip(("frequency", "sample", "calendar"), cell))
    base = {c: None for c in COLUMNS}
    return (
        base
        | {"check": check, **named, "k_ar_diff": k, "rank": rank, "series": series}
        | values
    )


def cell_levels(
    panels: dict, cell: tuple, columns: tuple[str, ...] = johansen.SERIES
) -> tuple[np.ndarray, list]:
    """The levels of one cell in `columns`, and the dates of its rows."""
    frame = reconcile.cell_rows(panels, *cell)
    return frame.select(columns).to_numpy(), frame["date"].to_list()


def trace_rank(y: np.ndarray, k: int) -> int:
    """The rank the trace test finds at 5 per cent."""
    trace = cointegration.johansen_trace(y, k)
    return cointegration.rank_from_trace(
        trace["trace"], trace["trace_cv"][:, cointegration.CV_5]
    )


def estimates_row(
    check: str,
    cell: tuple,
    y: np.ndarray,
    k: int,
    series: int,
    labels: tuple[str, ...] = LABELS,
    exog=None,
    **extra,
) -> dict:
    """A rank-one row for one series: the estimate and the likelihood-ratio test."""
    fit = cointegration.vecm_rank_one(y, k, exog=exog)
    test = cointegration.lr_weak_exogeneity(y, k, series, exog=exog)
    return row(
        check,
        cell,
        k,
        1,
        labels[series],
        nobs=len(y),
        alpha=float(fit["alpha"][series]),
        alpha_se=float(fit["alpha_se"][series]),
        lr=test["lr"],
        lr_p=test["p"],
        df=test["df"],
        **extra,
    )


def all_series_rows(
    check: str,
    cell: tuple,
    y: np.ndarray,
    k: int,
    labels: tuple[str, ...] = LABELS,
    **extra,
) -> list[dict]:
    """`estimates_row` for each series of one cell and order, with its trace rank."""
    found = trace_rank(y, k)
    return [
        estimates_row(check, cell, y, k, i, labels, johansen_rank=found, **extra)
        for i in range(y.shape[1])
    ]
