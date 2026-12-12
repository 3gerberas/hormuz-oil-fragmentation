"""The adversarial review of the headline test as a stage: T35 and the `review_*` keys (THS-57, D-072).

D-003 and D-004 schedule an attack on the main result before it is written up. `arms` and
`roll_days` hold the five checks; this stage runs them on the thesis's own panels and publishes one
long table, **T35**, and the scalars the Results text and the limitations quote. It changes no
estimate of T15 or T31: the headline row of each check is those tables' headline, refitted, and a
test pins that they agree.

Nothing here changes a pre-registered rule. The headline model keeps its own vector in each window,
the pre-registered split date and unadjusted front-line levels; the arms say what the headline
would be without a feature of the data, and every one is reported beside it, none instead of it.

The main-contract arm reads `sc_main.csv` of the vintage the panels were built from, through
`src.ingest.snapshot`, as `validation_2022` reads its files: it is the one input of this stage that
is not a panel or a table.
"""

from __future__ import annotations

import polars as pl

from src.breaks import break_compare
from src.cointegration import prewar, split_sample
from src.common import outputs
from src.ingest import currency, snapshot
from src.ingest import panels as ingest_panels
from src.robustness import arms, roll_days

TABLE = 35
ALPHA = 0.05
KEPT = split_sample.PRESERVED


def vintage() -> str:
    """The download day the panels were built from, which also carries `SC0`."""
    ids = [
        "SC0",
        currency.SC_SERIES_ID,
        currency.FX_SERIES_ID,
        *(t for _, t in ingest_panels.FUTURES.values()),
    ]
    resolution = snapshot.resolve(ids)
    print(snapshot.describe(resolution))
    return resolution["date"]


def build(panels: dict, t2: pl.DataFrame, day: str) -> pl.DataFrame:
    rows = (
        arms.residual_rows(panels)
        + roll_days.roll_rows(panels, t2)
        + arms.main_contract_rows(panels, day)
        + arms.split_rows(panels)
    )
    return pl.DataFrame(rows, infer_schema_length=None).select(arms.ROW_FIELDS)


def one(table: pl.DataFrame, **where) -> dict:
    """The single row of `table` that matches every column in `where`."""
    found = table.filter(pl.all_horizontal(pl.col(c) == v for c, v in where.items()))
    assert found.height == 1, (where, found.height)
    return found.row(0, named=True)


def residual_scalars(table: pl.DataFrame) -> dict:
    rows = table.filter(pl.col("check") == "residuals")
    head = one(rows, arm="USD levels", calendar=KEPT, k_ar_diff=arms.K)
    kept = rows.filter((pl.col("arm") == "USD levels") & (pl.col("calendar") == KEPT))
    highest = one(kept, k_ar_diff=kept["k_ar_diff"].max())
    rejects = rows.filter(pl.col("reject"))
    clean = rows.filter((pl.col("lb_p_pre") > ALPHA) & (pl.col("lb_p_post") > ALPHA))
    return {
        "review_lb_pre_headline": head["lb_p_pre"],
        "review_lb_post_headline": head["lb_p_post"],
        "review_se_pre_white": head["se_pre_white"],
        "review_se_post_white": head["se_post_white"],
        "review_z_white_headline": head["z_white"],
        "review_resid_specs": rows.height,
        "review_resid_rejects": rejects.height,
        "review_resid_rejects_unclean": rejects.filter(
            pl.col("lb_p_pre") <= ALPHA
        ).height,
        "review_resid_rejects_white": rejects.filter(
            pl.col("z_white") > arms.Z_CRITICAL
        ).height,
        "review_resid_clean": clean.height,
        "review_resid_clean_rejects": clean.filter(pl.col("reject")).height,
        "review_highest_order": highest["k_ar_diff"],
        "review_highest_z": highest["z"],
        "review_highest_p": highest["p"],
        "review_highest_z_white": highest["z_white"],
        "review_highest_lb_pre": highest["lb_p_pre"],
    }


def roll_scalars(table: pl.DataFrame) -> dict:
    rows = table.filter(pl.col("check") == "roll_days")
    out = {}
    for tag, arm in (
        ("none", "none (headline)"),
        ("a", "A every roll day"),
        ("b", "B SC rolls and detected Brent and WTI rolls"),
        ("c", "C SC rolls only"),
        ("d", "D Brent and WTI rolls only"),
        ("held", "A, vector held at the headline's"),
        ("gaps", "SC measured gaps removed from its level"),
    ):
        r = one(rows, arm=arm)
        out |= {
            f"review_roll_{tag}_alpha_pre": r["alpha_pre"],
            f"review_roll_{tag}_alpha_post": r["alpha_post"],
            f"review_roll_{tag}_z": r["z"],
            f"review_roll_{tag}_beta_pre": r["beta_sc_pre"],
            f"review_roll_{tag}_beta_post": r["beta_sc_post"],
        }
    a = one(rows, arm="A every roll day")
    p = one(rows, arm=roll_days.PLACEBO_ARM)
    out |= {
        "review_roll_a_dummies_pre": a["n_dummy_pre"],
        "review_roll_a_dummies_post": a["n_dummy_post"],
        "review_placebo_alpha_pre": p["alpha_pre"],
        "review_placebo_alpha_pre_p05": p["alpha_pre_p05"],
        "review_placebo_alpha_pre_p95": p["alpha_pre_p95"],
        "review_placebo_share_at_or_below": p["share_at_or_below"],
        "review_placebo_draws": p["draws"],
    }
    return out


def share_scalars(table: pl.DataFrame) -> dict:
    rows = table.filter(pl.col("check") == "roll_share")
    out = {}
    for group, name in (("SC", "sc"), ("any series", "any")):
        r = one(rows, window=split_sample.PRE, arm=group)
        out[f"review_share_rows_{name}"] = r["row_share"]
        out[f"review_share_num_{name}"] = r["numerator_share"]
    return out


def contract_scalars(table: pl.DataFrame) -> dict:
    rows = table.filter(pl.col("check") == "main_contract")
    main = rows.filter(pl.col("arm") == "main contract SC0")
    head = one(main, k_ar_diff=arms.K)
    return {
        "review_main_alpha_pre": head["alpha_pre"],
        "review_main_alpha_post": head["alpha_post"],
        "review_main_z": head["z"],
        "review_main_rejects": main.filter(pl.col("reject")).height,
        "review_main_orders": main.height,
        "review_main_z_max_after_k0": main.filter(pl.col("k_ar_diff") > 0)["z"].max(),
    }


def split_scalars(table: pl.DataFrame) -> dict:
    rows = table.filter(pl.col("check") == "split_date")
    head = rows.filter(pl.col("k_ar_diff") == arms.K)
    out = {
        "review_split_cells": rows.height,
        "review_split_rejects": rows.filter(pl.col("reject")).height,
        "review_split_z_min": head["z"].min(),
        "review_split_z_max": head["z"].max(),
        "review_split_post_rows_min": rows["n_post"].min(),
        "review_split_shift_min": min(arms.SHIFTS),
        "review_split_shift_max": max(arms.SHIFTS),
    }
    for k in arms.SPLIT_ORDERS[1:]:
        cells = rows.filter(pl.col("k_ar_diff") == k)
        out[f"review_split_k{k}_rejects"] = cells.filter(pl.col("reject")).height
        out[f"review_split_k{k}_z_max"] = cells["z"].max()
    return out


def scalars(table: pl.DataFrame) -> dict:
    return (
        residual_scalars(table)
        | roll_scalars(table)
        | share_scalars(table)
        | contract_scalars(table)
        | split_scalars(table)
    )


def main() -> None:
    panels = prewar.load_panels()
    t2 = break_compare.read("T02_roll_dates.csv")
    table = build(panels, t2, vintage())
    outputs.write_table(TABLE, "review_checks", table)
    outputs.update_numbers(scalars(table))


if __name__ == "__main__":
    main()
