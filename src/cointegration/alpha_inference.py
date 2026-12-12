"""Inference checks on the alpha reconciliation: residuals and a bootstrap (THS-36 review).

T10 judges Shanghai by the likelihood-ratio test of `alpha_SC = 0` with its asymptotic
chi-squared distribution and standard errors that are conditional on the cointegrating
vector, on samples that run from 85 weeks to 1,373 days. Two rows of evidence on how far
that can be trusted:

- **`residuals`**: for each of the ten cells at the headline order, Ljung and Box's test
  for serial correlation (ten lags) and Engle's test for ARCH (five lags) on the residual
  of each equation. A small p-value in a model whose residuals are serially correlated or
  heteroskedastic is not read as strength.
- **`bootstrap`**: the p-value of the test for Shanghai from the bootstrap of the
  restricted model (`cointegration.bootstrap_lr_weak_exogeneity`), with `config.N_BOOT`
  draws and `config.SEED`, on the ten cells, twice: with `config.BLOCK` as the mean
  block length, as `PROPOSAL.md` §10 prescribes (`boot_p`), and with independent
  resampling, a block length of one (`boot_p_iid`). The median of the bootstrap
  statistics is in `boot_med` and `boot_med_iid`, against 0.455 for a chi-squared
  variable with one degree of freedom.

**Why both.** On a planted system in which the null is true and the innovations are
independent, a mean block length of 20 inflates the bootstrap distribution on average (a median
of 1.1 to 1.5 at 90 to 270 rows over eight draws, against 0.47 to 0.59 without blocks), so its p-values are conservative at these sample sizes,
and independent resampling does not (`tests/core_lib/test_cointegration.py`). The block length is
a pre-registered parameter and is reported, not replaced. The restricted bootstrap is also
less powerful when the null is false, so a p-value above 5 per cent does not show that
Shanghai does not adjust.
"""

from __future__ import annotations

import warnings

import numpy as np
import polars as pl
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch

import config
from core_lib import cointegration
from src.cointegration import alpha_arms, alpha_rows, johansen, reconcile

RESIDUALS, BOOTSTRAP = "residuals", "bootstrap"
IID_BLOCK = 1
LJUNG_BOX_LAGS, ARCH_LAGS = 10, 5
SC = johansen.SERIES.index("sc_usd")
CELLS = alpha_arms.cells(tuple(reconcile.FACTORS["calendar"]))


def residual_rows(panels: dict) -> list[dict]:
    """Serial-correlation and ARCH tests on the residuals of each cell at the headline order."""
    k = johansen.HEADLINE_LAGS
    rows = []
    for cell in CELLS:
        y = alpha_rows.cell_levels(panels, cell)[0]
        resid = cointegration.vecm_rank_one(y, k)["resid"]
        for i, label in enumerate(alpha_rows.LABELS):
            lb = acorr_ljungbox(resid[:, i], lags=[LJUNG_BOX_LAGS])["lb_pvalue"].iloc[0]
            with warnings.catch_warnings():
                # statsmodels 0.15 warns that the tuple `het_arch` returns will change.
                warnings.simplefilter("ignore", FutureWarning)
                arch = het_arch(resid[:, i], nlags=ARCH_LAGS)[1]
            rows.append(
                alpha_rows.row(
                    RESIDUALS,
                    cell,
                    k,
                    1,
                    label,
                    nobs=len(resid),
                    lb_p=float(lb),
                    arch_p=float(arch),
                )
            )
    return rows


def bootstrap_rows(panels: dict) -> list[dict]:
    """The bootstrap p-value of the test for Shanghai, cell by cell, at the headline order."""
    k = johansen.HEADLINE_LAGS
    rows = []
    for cell in CELLS:
        y = alpha_rows.cell_levels(panels, cell)[0]
        test, iid = (
            cointegration.bootstrap_lr_weak_exogeneity(
                y, k, SC, n_boot=config.N_BOOT, block=block, seed=config.SEED
            )
            for block in (config.BLOCK, IID_BLOCK)
        )
        asymptotic = cointegration.lr_weak_exogeneity(y, k, SC)
        rows.append(
            alpha_rows.row(
                BOOTSTRAP,
                cell,
                k,
                1,
                alpha_rows.LABELS[SC],
                nobs=len(y),
                lr=test["lr"],
                lr_p=asymptotic["p"],
                df=1,
                boot_p=test["p"],
                boot_p_iid=iid["p"],
                boot_med=float(np.median(test["lr_boot"])),
                boot_med_iid=float(np.median(iid["lr_boot"])),
            )
        )
    return rows


def build(panels: dict) -> list[dict]:
    """Both checks."""
    return residual_rows(panels) + bootstrap_rows(panels)


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes about the inference checks.

    `reconcile_resid_series` counts the series in the residual tests, and
    `reconcile_resid_lb` and `reconcile_resid_arch` those with p below 5 per cent.
    `reconcile_boot_draws` is the number of bootstrap draws, `reconcile_boot_block` the
    pre-registered mean block length and `reconcile_boot_cells`
    the cells. `reconcile_boot_sig` and `reconcile_boot_iid_sig` count the cells where the
    bootstrap p-value of Shanghai is below 5 per cent at the pre-registered block length
    and with independent resampling, and `reconcile_boot_iid_max_sig` is the largest
    independent-resampling p-value among the cells the chi-squared test finds
    significant. `reconcile_boot_p_kept` and `reconcile_boot_p_dropped` (and `_iid_`)
    are those of the weekly replication cell with the negative day and without it.
    `reconcile_boot_med_*` are the smallest and largest median bootstrap statistics
    over the cells, at the block length (`block`) and independent (`iid`).
    """
    level = reconcile.LEVEL
    res = table.filter(pl.col("check") == RESIDUALS)
    boot = table.filter(pl.col("check") == BOOTSTRAP)
    weekly = boot.filter(
        (pl.col("frequency") == reconcile.WEEKLY)
        & (pl.col("sample") == reconcile.REPLICATION)
    )
    by = {r["calendar"]: r for r in weekly.iter_rows(named=True)}
    significant = boot.filter(pl.col("lr_p") < level)
    out = {
        "reconcile_resid_series": res.height,
        "reconcile_resid_lb": int((res["lb_p"] < level).sum()),
        "reconcile_resid_arch": int((res["arch_p"] < level).sum()),
        "reconcile_boot_draws": config.N_BOOT,
        "reconcile_boot_block": config.BLOCK,
        "reconcile_boot_cells": boot.height,
        "reconcile_boot_sig": int((boot["boot_p"] < level).sum()),
        "reconcile_boot_iid_sig": int((boot["boot_p_iid"] < level).sum()),
        "reconcile_boot_iid_max_sig": float(significant["boot_p_iid"].max()),
    }
    for tag, calendar in (
        ("kept", reconcile.PRESERVED),
        ("dropped", reconcile.TRIMMED),
    ):
        out[f"reconcile_boot_p_{tag}"] = float(by[calendar]["boot_p"])
        out[f"reconcile_boot_iid_p_{tag}"] = float(by[calendar]["boot_p_iid"])
    for tag, column in (("block", "boot_med"), ("iid", "boot_med_iid")):
        out[f"reconcile_boot_med_{tag}_min"] = float(boot[column].min())
        out[f"reconcile_boot_med_{tag}_max"] = float(boot[column].max())
    return out
