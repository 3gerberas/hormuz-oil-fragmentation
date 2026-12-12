"""Further arms of the alpha reconciliation (THS-36 review).

The reconciliation runs dollar prices with the series as the panels give them. Three
things it left untested are run here, each as rows of the companion table.

- **`logarithms`**: the model in logs, as T9 ran it. A negative price has no logarithm,
  so only the cells without 2020-04-20 are run: the padded weekdays and our panel
  without the day. Before 2020 the second is the same rows as our panel.
- **`yuan`**: Shanghai in yuan with Brent and WTI still in dollars, on the ten cells
  of T10. The likelihood-ratio statistic does not depend on the unit of a series, so
  its verdict is comparable; the coefficients are not, and a model that mixes
  currencies is one the trace test mostly finds full-rank.
- **`order three`**: three lagged differences, which Di et al. use, for the weekly cell
  that holds the negative day, with and without it. T10 stops at two for it.
"""

from __future__ import annotations

from itertools import product

import numpy as np
import polars as pl

from src.cointegration import alpha_rows, johansen, reconcile, vecm

LOGS, YUAN, ORDER_THREE = "logarithms", "yuan", "order three"
LOG_CALENDARS = (reconcile.FILLED, reconcile.TRIMMED)
YUAN_SERIES = ("brent", "sc_cny", "wti")
YUAN_LABELS = (vecm.LABELS["brent"], "Shanghai SC, CNY", vecm.LABELS["wti"])
KEPT = (reconcile.WEEKLY, reconcile.REPLICATION, reconcile.PRESERVED)
DROPPED = (reconcile.WEEKLY, reconcile.REPLICATION, reconcile.TRIMMED)
ORDER = 3


def cells(calendars: tuple[str, ...]) -> list[tuple]:
    """Every cell over `calendars`, once.

    Our panel without the day is our panel before 2020, so when both are asked for
    the short sample's second is left out.
    """
    out = []
    for frequency, sample, calendar in product(
        reconcile.FACTORS["frequency"], reconcile.FACTORS["sample"], calendars
    ):
        repeat = (
            sample == reconcile.EARLY
            and calendar == reconcile.TRIMMED
            and reconcile.PRESERVED in calendars
        )
        if not repeat:
            out.append((frequency, sample, calendar))
    return out


def log_arm(panels: dict) -> list[dict]:
    """The model in logarithms, at the fixed orders, on the cells without the day."""
    rows = []
    for cell in cells(LOG_CALENDARS):
        y = np.log(alpha_rows.cell_levels(panels, cell)[0])
        for k in johansen.LAGS:
            rows += alpha_rows.all_series_rows(LOGS, cell, y, k)
    return rows


def yuan_arm(panels: dict) -> list[dict]:
    """Shanghai in yuan, at the fixed orders, on the ten cells of T10."""
    rows = []
    for cell in cells(tuple(reconcile.FACTORS["calendar"])):
        y = alpha_rows.cell_levels(panels, cell, YUAN_SERIES)[0]
        for k in johansen.LAGS:
            rows += alpha_rows.all_series_rows(YUAN, cell, y, k, YUAN_LABELS)
    return rows


def order_three(panels: dict) -> list[dict]:
    """The weekly cell that holds the day, with and without it, at three lagged differences."""
    rows = []
    for cell in (KEPT, DROPPED):
        y = alpha_rows.cell_levels(panels, cell)[0]
        rows += alpha_rows.all_series_rows(ORDER_THREE, cell, y, ORDER)
    return rows


def build(panels: dict) -> list[dict]:
    """All three arms."""
    return log_arm(panels) + yuan_arm(panels) + order_three(panels)


def runs(table: pl.DataFrame, check: str, label: str) -> pl.DataFrame:
    """The rows of one arm for the series `label`."""
    return table.filter((pl.col("check") == check) & (pl.col("series") == label))


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes about the arms.

    `reconcile_logs_runs` and `reconcile_yuan_runs` count the runs of each arm and
    `_sc` those where Shanghai is significant at 5 per cent (the likelihood-ratio
    test); `reconcile_k3_*` are the p-values at three lagged differences of
    Shanghai and WTI in the cell that holds the day (`kept`) and without it
    (`dropped`).
    """
    level = reconcile.LEVEL
    sc = vecm.LABELS["sc_usd"]
    logs, yuan = runs(table, LOGS, sc), runs(table, YUAN, YUAN_LABELS[1])
    out = {
        "reconcile_logs_runs": logs.height,
        "reconcile_logs_sc": int((logs["lr_p"] < level).sum()),
        "reconcile_yuan_runs": yuan.height,
        "reconcile_yuan_sc": int((yuan["lr_p"] < level).sum()),
    }
    for tag, cell in (("kept", KEPT), ("dropped", DROPPED)):
        part = table.filter(
            (pl.col("check") == ORDER_THREE) & (pl.col("calendar") == cell[2])
        )
        for short, label in (("sc", sc), ("wti", vecm.LABELS["wti"])):
            out[f"reconcile_k3_p_{short}_{tag}"] = float(
                part.filter(pl.col("series") == label)["lr_p"][0]
            )
    return out
