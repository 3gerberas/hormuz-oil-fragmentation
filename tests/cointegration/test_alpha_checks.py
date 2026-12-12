"""Tests for the checks on the alpha reconciliation (src.cointegration.alpha_checks), THS-36 review.

No test here reads `data/processed/`: the four panels are the synthetic ones of
`tests/simulated.py`, written to a temporary directory, and the stage's table
is checked against calls of `core_lib` made here independently. The methods are
proved on planted systems in `test_cointegration.py`; these pin what the stage adds:
which rows each check estimates on, that a left-out week is exactly that week, that
the dummies keep the spacing, and that each number the thesis quotes means what its
key says.
"""

from __future__ import annotations

import json

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import polars as pl
import pytest

import config
from core_lib import cointegration
from src.cointegration import alpha_checks, johansen, reconcile, vecm
from tests.simulated import NEGATIVE_DAY, planted_panels, write_panels

matplotlib.use("Agg")

SC = vecm.LABELS["sc_usd"]
BRENT, WTI = vecm.LABELS["brent"], vecm.LABELS["wti"]


@pytest.fixture(scope="module")
def panels(tmp_path_factory) -> dict:
    folder = tmp_path_factory.mktemp("processed")
    write_panels(planted_panels(), folder)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", folder)
        return reconcile.load_panels()


@pytest.fixture(scope="module")
def table(panels) -> pl.DataFrame:
    """Built with 19 bootstrap draws, enough to exercise the code and quick to run."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "N_BOOT", 19)
        return alpha_checks.build(panels)


def test_the_di_setting_runs_zero_to_three_lags_at_rank_one_and_two_for_every_series(
    table,
):
    di = alpha_checks.part(table, alpha_checks.DI)
    assert di.height == len(alpha_checks.DI_ORDERS) * len(alpha_checks.DI_RANKS) * 3
    assert set(di["k_ar_diff"]) == {0, 1, 2, 3}
    assert di["df"].to_list() == di["rank"].to_list()


def test_the_di_setting_estimates_on_the_padded_daily_rows_of_the_short_sample(
    table, panels
):
    rows = reconcile.cell_rows(panels, *alpha_checks.DI_CELL)
    di = alpha_checks.part(table, alpha_checks.DI)
    assert set(di["nobs"]) == {rows.height}
    assert (di["frequency"][0], di["sample"][0], di["calendar"][0]) == (
        alpha_checks.DI_CELL
    )


def test_the_rank_one_rows_of_the_di_setting_are_the_reconciliation_test(table, panels):
    y = reconcile.cell_rows(panels, *alpha_checks.DI_CELL)
    y = y.select(johansen.SERIES).to_numpy()
    for k in johansen.LAGS:
        want = vecm.estimates(y, k)
        got = alpha_checks.part(table, alpha_checks.DI, rank=1, k_ar_diff=k)
        assert got["lr"].to_list() == pytest.approx([r["lr"] for r in want])
        assert got["lr_p"].to_list() == pytest.approx([r["lr_p"] for r in want])


def test_the_trace_rank_is_carried_by_order_and_does_not_depend_on_the_tested_rank(
    table,
):
    di = alpha_checks.part(table, alpha_checks.DI)
    for _, group in di.group_by("k_ar_diff"):
        assert group["johansen_rank"].n_unique() == 1


def test_leaving_one_week_out_removes_exactly_that_week(table, panels):
    loo = alpha_checks.part(table, alpha_checks.LEAVE_ONE_OUT)
    rows = reconcile.cell_rows(panels, *alpha_checks.DAY_CELL)
    assert loo.height == rows.height
    assert loo["dropped_date"].to_list() == rows["date"].to_list()
    assert set(loo["nobs"]) == {rows.height - 1}
    kept = rows.filter(pl.col("date") != NEGATIVE_DAY)
    want = vecm.estimates(
        kept.select(johansen.SERIES).to_numpy(), johansen.HEADLINE_LAGS
    )[johansen.SERIES.index("sc_usd")]
    got = loo.filter(pl.col("dropped_date") == NEGATIVE_DAY).row(0, named=True)
    assert got["alpha"] == pytest.approx(want["alpha"])
    assert got["lr_p"] == pytest.approx(want["lr_p"])


def test_leaving_out_the_planted_outlier_week_moves_alpha_more_than_any_other_week(
    table,
):
    """The synthetic panel has a huge negative WTI on the day. Leaving that week
    out is the only deletion that changes the estimate by a lot."""
    loo = alpha_checks.part(table, alpha_checks.LEAVE_ONE_OUT)
    median = loo["alpha"].median()
    moved = loo.with_columns((pl.col("alpha") - median).abs().alias("moved"))
    assert moved.sort("moved", descending=True)["dropped_date"][0] == NEGATIVE_DAY


def test_the_impulse_dummies_keep_every_week(table, panels):
    rows = reconcile.cell_rows(panels, *alpha_checks.DAY_CELL)
    dummy = alpha_checks.part(table, alpha_checks.DUMMY)
    assert set(dummy["nobs"]) == {rows.height}
    assert dummy.height == len(johansen.LAGS) * 3
    y = rows.select(johansen.SERIES).to_numpy()
    start = rows["date"].to_list().index(NEGATIVE_DAY)
    k = johansen.HEADLINE_LAGS
    exog = cointegration.impulse_dummies(len(y), start, k + 2)
    want = cointegration.vecm_rank_one(y, k, exog=exog)["alpha"]
    got = alpha_checks.part(table, alpha_checks.DUMMY, k_ar_diff=k)
    assert got["alpha"].to_list() == pytest.approx(want.tolist())


def test_with_a_large_outlier_the_dummies_agree_with_dropping_the_week_and_the_bare_estimate_does_not(
    tmp_path,
):
    write_panels(planted_panels(outlier=-400.0), tmp_path)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", tmp_path)
        panels = reconcile.load_panels()
    rows = reconcile.cell_rows(panels, *alpha_checks.DAY_CELL)
    y = rows.select(johansen.SERIES).to_numpy()
    start = rows["date"].to_list().index(NEGATIVE_DAY)
    k = johansen.HEADLINE_LAGS
    dropped = cointegration.vecm_rank_one(np.delete(y, start, axis=0), k)["alpha"]
    bare = cointegration.vecm_rank_one(y, k)["alpha"]
    dummied = alpha_checks.part(
        pl.DataFrame(alpha_checks.impulse_dummy(panels), infer_schema_length=None),
        alpha_checks.DUMMY,
        k_ar_diff=k,
    )["alpha"].to_numpy()
    assert np.abs(dummied - dropped).max() < 0.5 * np.abs(bare - dropped).max()


def test_the_dummy_estimate_is_close_to_the_estimate_with_the_week_dropped(table):
    """Dropping the week and dummying it out are two treatments of one outlier, and
    on a planted system they should agree on Shanghai to a few hundredths."""
    k = johansen.HEADLINE_LAGS
    dummy = alpha_checks.part(table, alpha_checks.DUMMY, k_ar_diff=k, series=SC)
    loo = alpha_checks.part(
        table, alpha_checks.LEAVE_ONE_OUT, dropped_date=NEGATIVE_DAY
    )
    assert dummy["alpha"][0] == pytest.approx(loo["alpha"][0], abs=0.1)


def hand_row(check, k, rank, series, **values):
    return alpha_checks.row(check, alpha_checks.DAY_CELL, k, rank, series, **values)


@pytest.fixture
def hand_built_table() -> pl.DataFrame:
    """Every count known by construction: Shanghai's rank-two p-values are 1e-6
    and 4e-4 and the others' smallest is 0.06; three weeks left out, one significant,
    with the day's coefficient 0.5 and the largest other 0.2; dummy rows with
    Shanghai 0.4 (0.1), p 0.01 at the headline order and 0.03 at order zero."""
    rows = []
    for k, p in ((0, 1e-6), (3, 4e-4)):
        rows += [
            hand_row(alpha_checks.DI, k, 2, SC, lr_p=p, nobs=461),
            hand_row(alpha_checks.DI, k, 2, BRENT, lr_p=0.2, nobs=461),
            hand_row(
                alpha_checks.DI, k, 2, WTI, lr_p=0.06 if k == 3 else 0.5, nobs=461
            ),
            hand_row(alpha_checks.DI, k, 1, SC, lr_p=0.5, nobs=461),
        ]
    rows += [
        hand_row(
            alpha_checks.LEAVE_ONE_OUT,
            2,
            1,
            SC,
            dropped_date=NEGATIVE_DAY,
            alpha=0.5,
            lr_p=0.004,
        ),
        hand_row(
            alpha_checks.LEAVE_ONE_OUT,
            2,
            1,
            SC,
            dropped_date=NEGATIVE_DAY.replace(year=2021),
            alpha=0.2,
            lr_p=0.3,
        ),
        hand_row(
            alpha_checks.LEAVE_ONE_OUT,
            2,
            1,
            SC,
            dropped_date=NEGATIVE_DAY.replace(year=2022),
            alpha=0.1,
            lr_p=0.4,
        ),
    ]
    for k, p in ((0, 0.03), (1, 0.02), (2, 0.01)):
        rows += [
            hand_row(alpha_checks.DUMMY, k, 1, SC, alpha=0.4, alpha_se=0.1, lr_p=p),
            hand_row(
                alpha_checks.DUMMY, k, 1, BRENT, alpha=0.0, alpha_se=0.1, lr_p=0.7
            ),
            hand_row(
                alpha_checks.DUMMY,
                k,
                1,
                WTI,
                alpha=0.0,
                alpha_se=0.1,
                lr_p=0.4 if k else 0.35,
            ),
        ]
    return pl.DataFrame(rows, infer_schema_length=None)


def test_each_published_number_means_what_its_key_says(hand_built_table):
    assert alpha_checks.own_scalars(hand_built_table) == {
        # Rank two only, Shanghai: the larger p-value; Brent and WTI: the smallest.
        "reconcile_di_n": 461,
        "reconcile_di_sc_p_max": pytest.approx(4e-4),
        "reconcile_di_others_p_min": pytest.approx(0.06),
        "reconcile_loo_n": 3,
        "reconcile_loo_sig": 1,
        # The day's own 0.5 is left out of the maximum.
        "reconcile_loo_alpha_other_max": pytest.approx(0.2),
        "reconcile_dummy_alpha_sc": pytest.approx(0.4),
        "reconcile_dummy_se_sc": pytest.approx(0.1),
        "reconcile_dummy_p_sc": pytest.approx(0.01),
        "reconcile_dummy_p_sc_max": pytest.approx(0.03),
        "reconcile_dummy_p_others_min": pytest.approx(0.35),
    }


def test_the_forest_plot_has_one_interval_per_distinct_cell_in_each_panel(tmp_path):
    with pytest.MonkeyPatch.context() as mp:
        folder = tmp_path / "processed"
        folder.mkdir()
        write_panels(planted_panels(), folder)
        mp.setattr(config, "DATA_PROCESSED", folder)
        t10 = reconcile.build()
    fig = alpha_checks.forest(t10)
    try:
        daily, weekly = fig.axes
        assert len(daily.get_yticks()) == len(weekly.get_yticks()) == 5
        assert daily.get_title() == "Daily" and weekly.get_title() == "Weekly"
    finally:
        plt.close(fig)


def test_the_stage_writes_the_table_the_figure_and_every_key_it_publishes(
    tmp_path, monkeypatch
):
    processed = tmp_path / "processed"
    processed.mkdir()
    write_panels(planted_panels(), processed)
    monkeypatch.setattr(config, "DATA_PROCESSED", processed)
    monkeypatch.setattr(config, "TABLES", tmp_path / "tables")
    monkeypatch.setattr(config, "FIGURES", tmp_path / "figures")
    monkeypatch.setattr(config, "N_BOOT", 19)
    reconcile.main()

    alpha_checks.main()

    written = pl.read_csv(
        tmp_path / "tables" / "T23_alpha_robustness.csv",
        infer_schema_length=None,
        try_parse_dates=True,
    )
    keys = json.loads((tmp_path / "tables" / "numbers.json").read_text())
    assert (tmp_path / "figures" / "F09_alpha_forest.svg").exists()
    t10 = pl.read_csv(
        tmp_path / "tables" / "T10_alpha_reconciliation.csv", infer_schema_length=None
    )
    assert set(keys) == set(reconcile.scalars(t10)) | set(alpha_checks.scalars(written))
    assert np.isfinite(written["lr"].drop_nulls().to_numpy()).all()
