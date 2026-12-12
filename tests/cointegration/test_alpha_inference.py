"""Tests for the inference checks on the alpha reconciliation (src.cointegration.alpha_inference).

The panels are the synthetic ones of `tests/simulated.py` and the bootstrap runs with 19
draws, enough to exercise the code; its distribution is proved on planted systems in
`test_cointegration.py`. These pin what the stage adds: which cells, that the p-value is
the one the method returns, that both block lengths are reported, and what each count
means.
"""

from __future__ import annotations

import warnings

import numpy as np
import polars as pl
import pytest
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch

import config
from core_lib import cointegration
from src.cointegration import alpha_inference, alpha_rows, johansen, reconcile
from tests.simulated import planted_panels, write_panels

DRAWS = 19


@pytest.fixture(scope="module")
def panels(tmp_path_factory) -> dict:
    folder = tmp_path_factory.mktemp("processed")
    write_panels(planted_panels(), folder)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", folder)
        return reconcile.load_panels()


@pytest.fixture(scope="module")
def table(panels) -> pl.DataFrame:
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "N_BOOT", DRAWS)
        return pl.DataFrame(alpha_inference.build(panels), infer_schema_length=None)


def test_the_residual_tests_cover_every_series_of_every_cell_at_the_headline_order(
    table,
):
    res = table.filter(pl.col("check") == alpha_inference.RESIDUALS)
    assert res.height == len(alpha_inference.CELLS) * 3
    assert set(res["k_ar_diff"]) == {johansen.HEADLINE_LAGS}
    for column in ("lb_p", "arch_p"):
        assert ((res[column] > 0) & (res[column] <= 1)).all()


def test_the_residual_tests_are_ljung_and_box_on_the_residuals_of_the_independent_fit(
    table, panels
):
    cell = alpha_inference.CELLS[0]
    y = alpha_rows.cell_levels(panels, cell)[0]
    resid = cointegration.vecm_rank_one(y, johansen.HEADLINE_LAGS)["resid"]
    # The stage's choices, written out: ten lags for Ljung and Box, five for ARCH.
    want_lb = acorr_ljungbox(resid[:, 1], lags=[10])["lb_pvalue"].iloc[0]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning)
        want_arch = het_arch(resid[:, 1], nlags=5)[1]
    got = table.filter(
        (pl.col("check") == alpha_inference.RESIDUALS)
        & (pl.col("frequency") == cell[0])
        & (pl.col("sample") == cell[1])
        & (pl.col("calendar") == cell[2])
        & (pl.col("series") == alpha_rows.LABELS[1])
    )
    assert got["lb_p"][0] == pytest.approx(want_lb)
    assert got["arch_p"][0] == pytest.approx(want_arch)
    assert got["nobs"][0] == len(resid)


def test_the_bootstrap_rows_carry_the_method_s_p_value_at_both_block_lengths(
    table, panels
):
    boot = table.filter(pl.col("check") == alpha_inference.BOOTSTRAP)
    assert boot.height == len(alpha_inference.CELLS)
    cell = alpha_inference.CELLS[-1]
    y = alpha_rows.cell_levels(panels, cell)[0]
    got = boot.filter(
        (pl.col("frequency") == cell[0])
        & (pl.col("sample") == cell[1])
        & (pl.col("calendar") == cell[2])
    ).row(0, named=True)
    k, series = johansen.HEADLINE_LAGS, johansen.SERIES.index("sc_usd")
    assert got["series"] == "Shanghai SC, USD"
    for block, column in (
        (config.BLOCK, "boot_p"),
        (alpha_inference.IID_BLOCK, "boot_p_iid"),
    ):
        want = cointegration.bootstrap_lr_weak_exogeneity(
            y, k, series, n_boot=DRAWS, block=block, seed=config.SEED
        )
        assert got[column] == pytest.approx(want["p"])
    assert got["lr"] == pytest.approx(
        cointegration.lr_weak_exogeneity(y, k, series)["lr"]
    )
    assert got["lr_p"] == pytest.approx(
        cointegration.lr_weak_exogeneity(y, k, series)["p"]
    )
    assert (got["boot_p"] * (DRAWS + 1)) == pytest.approx(
        round(got["boot_p"] * (DRAWS + 1))
    )


def test_the_block_length_is_the_projects_and_independent_resampling_is_block_one():
    assert alpha_inference.IID_BLOCK == 1
    assert config.BLOCK > 1


def hand_table() -> pl.DataFrame:
    rows = []
    for i, cell in enumerate(alpha_inference.CELLS):
        significant = i < 9
        rows.append(
            alpha_rows.row(
                alpha_inference.BOOTSTRAP,
                cell,
                2,
                1,
                "Shanghai SC, USD",
                lr_p=0.001 if significant else 0.3,
                boot_p=0.04 if i < 3 else 0.2,
                boot_p_iid=0.01 + 0.001 * i if significant else 0.34,
                boot_med=2.0 + i,
                boot_med_iid=0.5 + 0.01 * i,
            )
        )
    for i in range(30):
        rows.append(
            alpha_rows.row(
                alpha_inference.RESIDUALS,
                alpha_inference.CELLS[i % 10],
                2,
                1,
                "x",
                lb_p=0.01 if i < 11 else 0.5,
                arch_p=0.01 if i < 19 else 0.5,
            )
        )
    return pl.DataFrame(rows, infer_schema_length=None)


def test_each_published_number_means_what_its_key_says():
    got = alpha_inference.scalars(hand_table())
    weekly_replication = {
        c: i
        for i, c in enumerate(alpha_inference.CELLS)
        if c[:2] == (reconcile.WEEKLY, reconcile.REPLICATION)
    }
    kept = weekly_replication[
        (reconcile.WEEKLY, reconcile.REPLICATION, reconcile.PRESERVED)
    ]
    dropped = weekly_replication[
        (reconcile.WEEKLY, reconcile.REPLICATION, reconcile.TRIMMED)
    ]
    assert got == {
        "reconcile_resid_series": 30,
        "reconcile_resid_lb": 11,
        "reconcile_resid_arch": 19,
        "reconcile_boot_draws": config.N_BOOT,
        "reconcile_boot_block": config.BLOCK,
        "reconcile_boot_cells": 10,
        "reconcile_boot_sig": 3,
        "reconcile_boot_iid_sig": 9,
        # Of the nine cells the chi-squared test finds significant (indices 0 to 8).
        "reconcile_boot_iid_max_sig": pytest.approx(0.01 + 0.001 * 8),
        "reconcile_boot_p_kept": pytest.approx(0.04 if kept < 3 else 0.2),
        "reconcile_boot_iid_p_kept": pytest.approx(
            0.01 + 0.001 * kept if kept < 9 else 0.34
        ),
        "reconcile_boot_p_dropped": pytest.approx(0.04 if dropped < 3 else 0.2),
        "reconcile_boot_iid_p_dropped": pytest.approx(
            0.01 + 0.001 * dropped if dropped < 9 else 0.34
        ),
        "reconcile_boot_med_block_min": pytest.approx(2.0),
        "reconcile_boot_med_block_max": pytest.approx(11.0),
        "reconcile_boot_med_iid_min": pytest.approx(0.5),
        "reconcile_boot_med_iid_max": pytest.approx(0.59),
    }
    assert np.isfinite(list(got.values())).all()
