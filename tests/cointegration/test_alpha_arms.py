"""Tests for the further arms of the alpha reconciliation (src.cointegration.alpha_arms), THS-36 review.

The panels are the synthetic ones of `tests/simulated.py`; the rows of each arm are
checked against `core_lib` called here on the same cell, and the counts the thesis quotes
against a hand-built table whose every count is known.
"""

from __future__ import annotations

import numpy as np
import polars as pl
import pytest

import config
from core_lib import cointegration
from src.cointegration import alpha_arms, alpha_rows, johansen, reconcile, vecm
from tests.simulated import planted_panels, write_panels

SC = vecm.LABELS["sc_usd"]
SC_CNY = alpha_arms.YUAN_LABELS[1]
WTI = vecm.LABELS["wti"]
ALL = tuple(reconcile.FACTORS["calendar"])


@pytest.fixture(scope="module")
def panels(tmp_path_factory) -> dict:
    folder = tmp_path_factory.mktemp("processed")
    write_panels(planted_panels(), folder)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", folder)
        return reconcile.load_panels()


@pytest.fixture(scope="module")
def table(panels) -> pl.DataFrame:
    return pl.DataFrame(alpha_arms.build(panels), infer_schema_length=None)


def test_the_cells_leave_out_the_short_sample_repeat_only_when_both_calendars_are_asked_for():
    day_free = alpha_arms.cells(alpha_arms.LOG_CALENDARS)
    everything = alpha_arms.cells(ALL)
    assert len(day_free) == 8 and len(everything) == 10
    assert (reconcile.DAILY, reconcile.EARLY, reconcile.TRIMMED) in day_free
    assert (reconcile.DAILY, reconcile.EARLY, reconcile.TRIMMED) not in everything
    assert not any(c[2] == reconcile.PRESERVED for c in day_free)


def test_the_log_arm_is_the_model_in_logs_on_the_cells_without_the_day(table, panels):
    logs = table.filter(pl.col("check") == alpha_arms.LOGS)
    assert logs.height == 8 * len(johansen.LAGS) * 3
    assert set(logs["calendar"]) == set(alpha_arms.LOG_CALENDARS)
    cell = (reconcile.WEEKLY, reconcile.REPLICATION, reconcile.TRIMMED)
    y = np.log(alpha_rows.cell_levels(panels, cell)[0])
    for k in johansen.LAGS:
        got = logs.filter(
            (pl.col("frequency") == cell[0])
            & (pl.col("sample") == cell[1])
            & (pl.col("calendar") == cell[2])
            & (pl.col("k_ar_diff") == k)
        )
        want = [cointegration.lr_weak_exogeneity(y, k, i)["p"] for i in range(3)]
        assert got["lr_p"].to_list() == pytest.approx(want)


def test_the_yuan_arm_uses_the_yuan_column_and_the_likelihood_ratio_does_not_depend_on_the_unit(
    table, panels
):
    yuan = table.filter(pl.col("check") == alpha_arms.YUAN)
    assert yuan.height == 10 * len(johansen.LAGS) * 3
    assert set(yuan["series"]) == set(alpha_arms.YUAN_LABELS)
    cell = (reconcile.DAILY, reconcile.EARLY, reconcile.FILLED)
    y = alpha_rows.cell_levels(panels, cell, alpha_arms.YUAN_SERIES)[0]
    usd = alpha_rows.cell_levels(panels, cell)[0]
    got = yuan.filter(
        (pl.col("frequency") == cell[0])
        & (pl.col("sample") == cell[1])
        & (pl.col("calendar") == cell[2])
        & (pl.col("k_ar_diff") == 1)
    ).sort("series")
    want = [cointegration.lr_weak_exogeneity(y, 1, i)["p"] for i in range(3)]
    in_usd = [cointegration.lr_weak_exogeneity(usd, 1, i)["p"] for i in range(3)]
    order = [alpha_arms.YUAN_LABELS.index(s) for s in got["series"]]
    assert got["lr_p"].to_list() == pytest.approx([want[i] for i in order])
    fitted = cointegration.vecm_rank_one(y, 1)["alpha"]
    assert got["alpha"].to_list() == pytest.approx([fitted[i] for i in order])
    dollars = cointegration.vecm_rank_one(usd, 1)["alpha"]
    assert got.filter(pl.col("series") == SC_CNY)["alpha"][0] != pytest.approx(
        dollars[1]
    )
    # The synthetic yuan column is seven times the dollar one, so the verdicts agree.
    assert want == pytest.approx(in_usd, rel=1e-6)


def test_the_order_three_arm_runs_the_day_cell_with_and_without_the_day_at_three_lags(
    table, panels
):
    rows = table.filter(pl.col("check") == alpha_arms.ORDER_THREE)
    assert rows.height == 6 and set(rows["k_ar_diff"]) == {3}
    assert set(rows["calendar"]) == {reconcile.PRESERVED, reconcile.TRIMMED}
    y = alpha_rows.cell_levels(panels, alpha_arms.DROPPED)[0]
    got = rows.filter(pl.col("calendar") == reconcile.TRIMMED)["alpha"].to_list()
    want = cointegration.vecm_rank_one(y, 3)["alpha"].tolist()
    assert got == pytest.approx(want)


def hand_row(check, calendar, k, series, p, **extra):
    return alpha_rows.row(
        check,
        (reconcile.WEEKLY, reconcile.REPLICATION, calendar),
        k,
        1,
        series,
        lr_p=p,
        **extra,
    )


def test_each_published_count_means_what_its_key_says():
    rows = []
    # 24 log runs, 20 of them significant for Shanghai.
    for i in range(24):
        rows.append(
            hand_row(
                alpha_arms.LOGS, reconcile.FILLED, i % 3, SC, 0.01 if i < 20 else 0.4
            )
        )
        rows.append(hand_row(alpha_arms.LOGS, reconcile.FILLED, i % 3, WTI, 0.9))
    # 30 yuan runs, 25 significant.
    for i in range(30):
        rows.append(
            hand_row(
                alpha_arms.YUAN,
                reconcile.FILLED,
                i % 3,
                SC_CNY,
                0.01 if i < 25 else 0.2,
            )
        )
    rows += [
        hand_row(alpha_arms.ORDER_THREE, reconcile.PRESERVED, 3, SC, 0.78),
        hand_row(alpha_arms.ORDER_THREE, reconcile.PRESERVED, 3, WTI, 0.0001),
        hand_row(alpha_arms.ORDER_THREE, reconcile.TRIMMED, 3, SC, 0.03),
        hand_row(alpha_arms.ORDER_THREE, reconcile.TRIMMED, 3, WTI, 0.8),
    ]
    got = alpha_arms.scalars(pl.DataFrame(rows, infer_schema_length=None))
    assert got == {
        "reconcile_logs_runs": 24,
        "reconcile_logs_sc": 20,
        "reconcile_yuan_runs": 30,
        "reconcile_yuan_sc": 25,
        "reconcile_k3_p_sc_kept": pytest.approx(0.78),
        "reconcile_k3_p_wti_kept": pytest.approx(0.0001),
        "reconcile_k3_p_sc_dropped": pytest.approx(0.03),
        "reconcile_k3_p_wti_dropped": pytest.approx(0.8),
    }
