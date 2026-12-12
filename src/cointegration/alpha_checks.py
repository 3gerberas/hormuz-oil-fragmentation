"""Checks on the alpha reconciliation: T23 and F9 (THS-36 review).

T10 finds that Shanghai adjusts in nearly every cell and that the one cell where
it does not holds 20 April 2020. Two reviewers asked whether that reading survives
the model being closer to Di, Zhang and Farnoosh's, and whether one row can really
decide a cell. This stage answers both, and draws the forest plot of Shanghai's
coefficient. It reads T10 and the panels, so it follows `reconcile` in the registry.
Its other rows come from `alpha_arms` (logarithms, yuan, order three) and
`alpha_inference` (residual tests and a bootstrap), which share the row schema of
`alpha_rows`.

- **`Di setting`**: the 461 padded daily rows of the short sample, which is Di et
  al.'s sample size, at zero to three lagged differences (they use a VAR(4)) and at
  rank one and rank two. The statistic is the likelihood-ratio test that a series'
  row of `alpha` is zero, with `rank` degrees of freedom: at rank two it is their
  hypothesis, a zero row across both relations. It is reported for all three series.
- **`leave one out`**: the weekly cell on the replication sample that holds the
  negative day, re-estimated 248 times with one week left out each time, at the
  headline order. It shows whether that day is special or the cell is fragile.
- **`impulse dummy`**: the same cell with impulse dummies for that week and the
  weeks that carry it (`cointegration.impulse_dummies`, Nielsen 2004), which take
  the outlier out without dropping a row and so without leaving a two-week step
  that the model reads as one.

**F9** is the forest plot: alpha for Shanghai with its 95 per cent interval for
each cell at the headline order, daily and weekly on separate scales because they
are speeds per day and per week.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import polars as pl

import config
from core_lib import cointegration
from src.cointegration import alpha_arms, alpha_inference, johansen, reconcile, vecm
from src.cointegration.alpha_rows import (  # noqa: F401
    COLUMNS,
    cell_levels,
    estimates_row,
    row,
)
from src.common import outputs, style

DI, LEAVE_ONE_OUT, DUMMY = "Di setting", "leave one out", "impulse dummy"
DI_CELL = (reconcile.DAILY, reconcile.EARLY, reconcile.FILLED)
DAY_CELL = (reconcile.WEEKLY, reconcile.REPLICATION, reconcile.PRESERVED)
#: Di et al.'s VAR(4) is three lagged differences, one more than T10 fixes.
DI_ORDERS = (*johansen.LAGS, 3)
DI_RANKS = (1, 2)

LEVEL = reconcile.LEVEL
SC = johansen.SERIES.index("sc_usd")


def di_setting(panels: dict) -> list[dict]:
    """The rank-one and rank-two weak-exogeneity tests on the 461 padded rows."""
    y, _ = cell_levels(panels, DI_CELL)
    rows = []
    for k in DI_ORDERS:
        trace = cointegration.johansen_trace(y, k)
        found = cointegration.rank_from_trace(
            trace["trace"], trace["trace_cv"][:, cointegration.CV_5]
        )
        for rank in DI_RANKS:
            for i, name in enumerate(johansen.SERIES):
                test = cointegration.lr_weak_exogeneity(y, k, i, rank=rank)
                rows.append(
                    row(
                        DI,
                        DI_CELL,
                        k,
                        rank,
                        vecm.LABELS[name],
                        nobs=len(y),
                        johansen_rank=found,
                        lr=test["lr"],
                        lr_p=test["p"],
                        df=test["df"],
                    )
                )
    return rows


def leave_one_out(panels: dict) -> list[dict]:
    """Shanghai in the day-bearing cell with each week left out in turn."""
    y, dates = cell_levels(panels, DAY_CELL)
    k = johansen.HEADLINE_LAGS
    return [
        estimates_row(
            LEAVE_ONE_OUT,
            DAY_CELL,
            np.delete(y, i, axis=0),
            k,
            SC,
            dropped_date=dates[i],
        )
        for i in range(len(y))
    ]


def impulse_dummy(panels: dict) -> list[dict]:
    """The day-bearing cell with impulse dummies for the negative day's week."""
    y, dates = cell_levels(panels, DAY_CELL)
    start = dates.index(reconcile.NEGATIVE_DAY)
    rows = []
    for k in johansen.LAGS:
        exog = cointegration.impulse_dummies(len(y), start, k + 2)
        rows += [
            estimates_row(DUMMY, DAY_CELL, y, k, i, exog=exog)
            for i in range(len(johansen.SERIES))
        ]
    return rows


def build(panels: dict) -> pl.DataFrame:
    """The companion table as a frame."""
    rows = (
        di_setting(panels)
        + leave_one_out(panels)
        + impulse_dummy(panels)
        + alpha_arms.build(panels)
        + alpha_inference.build(panels)
    )
    return pl.DataFrame(rows, infer_schema_length=None)


def part(table: pl.DataFrame, check: str, **where) -> pl.DataFrame:
    """The rows of one check, further filtered by column equals value."""
    keep = pl.col("check") == check
    for column, value in where.items():
        keep &= pl.col(column) == value
    return table.filter(keep)


def own_scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes about Di et al.'s setting, leave one out and the dummies.

    `reconcile_di_*`: the rank-two test in Di et al.'s setting, over zero to three
    lagged differences: the sample size, the largest p-value for Shanghai and the
    smallest for Brent and WTI. `reconcile_loo_*`: the number of weeks left out,
    how many of those leave Shanghai significant, and the largest coefficient when
    the week left out is not the negative day. `reconcile_dummy_*`: Shanghai's
    coefficient, standard error and p-value with the dummies at the headline order,
    its largest p-value over the three fixed orders, and the smallest p-value of
    Brent and WTI.
    """
    sc, others = vecm.LABELS["sc_usd"], (vecm.LABELS["brent"], vecm.LABELS["wti"])
    di = part(table, DI, rank=2)
    loo = part(table, LEAVE_ONE_OUT)
    day = pl.col("dropped_date") == reconcile.NEGATIVE_DAY
    dummy = part(table, DUMMY)
    head = dummy.filter(
        (pl.col("k_ar_diff") == johansen.HEADLINE_LAGS) & (pl.col("series") == sc)
    ).row(0, named=True)
    return {
        "reconcile_di_n": int(di["nobs"][0]),
        "reconcile_di_sc_p_max": float(di.filter(pl.col("series") == sc)["lr_p"].max()),
        "reconcile_di_others_p_min": float(
            di.filter(pl.col("series").is_in(others))["lr_p"].min()
        ),
        "reconcile_loo_n": loo.height,
        "reconcile_loo_sig": int((loo["lr_p"] < LEVEL).sum()),
        "reconcile_loo_alpha_other_max": float(loo.filter(~day)["alpha"].max()),
        "reconcile_dummy_alpha_sc": head["alpha"],
        "reconcile_dummy_se_sc": head["alpha_se"],
        "reconcile_dummy_p_sc": head["lr_p"],
        "reconcile_dummy_p_sc_max": float(
            dummy.filter(pl.col("series") == sc)["lr_p"].max()
        ),
        "reconcile_dummy_p_others_min": float(
            dummy.filter(pl.col("series").is_in(others))["lr_p"].min()
        ),
    }


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """Every number the prose quotes from the companion table."""
    return {
        **own_scalars(table),
        **alpha_arms.scalars(table),
        **alpha_inference.scalars(table),
    }


def forest(t10: pl.DataFrame):
    """F9: alpha for Shanghai with its 95 per cent interval, cell by cell."""
    early_repeat = (pl.col("sample") == reconcile.EARLY) & (
        pl.col("calendar") == reconcile.TRIMMED
    )
    sc = t10.filter(
        (pl.col("series") == vecm.LABELS["sc_usd"]) & pl.col("headline") & ~early_repeat
    )
    fig, axes = plt.subplots(1, 2, figsize=style.FIGSIZE, layout="constrained")
    for ax, frequency in zip(axes, reconcile.FACTORS["frequency"]):
        cells = list(
            sc.filter(pl.col("frequency") == frequency).reverse().iter_rows(named=True)
        )
        for y, r in enumerate(cells):
            colour = (
                style.NEGATIVE_DAY_COLOUR
                if r["has_negative_day"]
                else style.NO_NEGATIVE_DAY_COLOUR
            )
            ax.errorbar(
                r["alpha"],
                y,
                xerr=1.96 * r["alpha_se"],
                fmt="o",
                color=colour,
                capsize=3,
            )
        ax.axvline(0, color=style.EVENT_COLOUR, lw=0.8)
        ax.set_yticks(
            range(len(cells)),
            [f"{r['sample']}, {r['calendar']}" for r in cells],
            fontsize=7,
        )
        ax.set_title(frequency, fontsize=8)
    fig.supxlabel("alpha for Shanghai, with its 95 per cent interval", fontsize=8)
    return fig


def main() -> None:
    style.apply()
    table = build(reconcile.load_panels())
    outputs.write_table(23, "alpha_robustness", table)
    outputs.update_numbers(scalars(table))
    t10 = pl.read_csv(
        config.TABLES / "T10_alpha_reconciliation.csv", infer_schema_length=None
    )
    outputs.write_figure(9, "alpha_forest", forest(t10))


if __name__ == "__main__":
    main()
