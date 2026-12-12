"""Tests for the law-of-one-price test (src.cointegration.lop), THS-51 / CORE-03.

No test here reads `data/processed/`, which is gitignored: the panels are
synthetic, run to the cutoff, and written to a temporary directory. The restriction test is
proved in `tests/core_lib/test_vecm_tests.py`; these pin what the stage adds: that the pairs
are the vectors they are named for, that the cells and orders are T14's, that each row is the
test of its own window, that the planted pair is the one not rejected, and that each number
the thesis quotes means what its key says.
"""

from __future__ import annotations

import numpy as np
import polars as pl
import pytest

import config
from core_lib import vecm_tests
from src.cointegration import johansen, lop, reconcile, split_sample
from tests import simulated
from tests.simulated import planted_panels

PRESERVED = reconcile.PRESERVED
PRE, POST = split_sample.PRE, split_sample.POST
BRENT, SHANGHAI, WTI = (johansen.SERIES.index(s) for s in ("brent", "sc_usd", "wti"))


def keyed(panels):
    return simulated.keyed(panels, reconcile.PANELS)


@pytest.fixture(scope="module")
def panels():
    return planted_panels(end=config.CUTOFF)


@pytest.fixture(scope="module")
def table(panels, tmp_path_factory):
    return simulated.build_from(lop.build, panels, tmp_path_factory.mktemp("processed"))


def test_each_pair_is_the_vector_it_is_named_for():
    """One plus one, one minus one, the third series at zero, in `johansen.SERIES` order."""
    nonzero = {
        "Brent and Shanghai": {BRENT: 1.0, SHANGHAI: -1.0},
        "Brent and WTI": {BRENT: 1.0, WTI: -1.0},
        "Shanghai and WTI": {SHANGHAI: 1.0, WTI: -1.0},
    }
    assert set(lop.PAIRS) == set(nonzero)
    for pair, beta in lop.PAIRS.items():
        want = np.zeros(3)
        for index, value in nonzero[pair].items():
            want[index] = value
        np.testing.assert_array_equal(beta, want)


def test_the_cells_and_orders_are_t14s(panels, table):
    """Every specification T14 estimates has its three pairs here, and no other."""
    for frequency, window, calendar in split_sample.cells():
        frame = split_sample.window_rows(keyed(panels), frequency, window, calendar)
        want = {(t, k) for t, _, k, _ in split_sample.specifications(window, frame)}
        rows = table.filter(
            (pl.col("frequency") == frequency)
            & (pl.col("window") == window)
            & (pl.col("calendar") == calendar)
        )
        assert set(rows.select("transform", "k_ar_diff").rows()) == want
        assert rows.height == 3 * len(want)


def test_a_row_is_the_restriction_test_of_its_own_window(panels, table):
    for window in (PRE, POST):
        frame = split_sample.window_rows(keyed(panels), "Daily", window, PRESERVED)
        y = frame.select(johansen.SERIES).to_numpy()
        row = table.filter(
            (pl.col("window") == window)
            & (pl.col("frequency") == "Daily")
            & (pl.col("calendar") == PRESERVED)
            & (pl.col("transform") == johansen.LEVELS)
            & (pl.col("k_ar_diff") == 2)
            & (pl.col("pair") == "Brent and WTI")
        )
        assert row.height == 1
        want = vecm_tests.lr_beta_restriction(
            y, 2, np.array(lop.PAIRS["Brent and WTI"])
        )
        assert row["lr"][0] == pytest.approx(want["lr"])
        assert row["p"][0] == pytest.approx(want["p"])
        assert row["df"][0] == 2 and row["nobs"][0] == len(y)
        free = vecm_tests.reduced_rank_beta(y, 2)
        assert row["beta_shanghai"][0] == pytest.approx(free[SHANGHAI])


def test_the_planted_pair_is_the_one_not_rejected(table):
    """The planted relation is Brent less Shanghai, so on the pre-war window at the headline
    that pair is not rejected at 1 per cent and the two pairs that involve WTI are."""
    head = table.filter(
        pl.col("headline")
        & (pl.col("window") == PRE)
        & (pl.col("calendar") == PRESERVED)
        & (pl.col("transform") == johansen.LEVELS)
    )
    for frequency in ("Daily", "Weekly"):
        p = dict(
            head.filter(pl.col("frequency") == frequency).select("pair", "p").rows()
        )
        assert p["Brent and Shanghai"] > 0.01
        assert p["Brent and WTI"] < 1e-4 and p["Shanghai and WTI"] < 1e-4


def test_the_effective_rows_are_the_rows_less_one_less_the_lagged_differences(table):
    assert table["t_eff"].to_list() == [
        n - 1 - k for n, k in zip(table["nobs"], table["k_ar_diff"])
    ]


def test_the_keys_are_spelled_as_the_thesis_will_quote_them(table):
    """Written out, not built with `slug`: a key the prose names must not move with it."""
    got = lop.scalars(table)
    for key in (
        "lop_p_brent_shanghai_pre_daily",
        "lop_lr_brent_wti_post_weekly",
        "lop_p_shanghai_wti_post_daily",
        "lop_rejected_brent_shanghai_pre",
        "lop_specs_post",
    ):
        assert key in got, key
    assert not any("_and_" in key for key in got)


def test_the_reject_flag_is_the_five_per_cent_rule(table):
    assert table["reject"].to_list() == [p < 0.05 for p in table["p"]]


def test_post_break_rows_are_descriptive_and_thin_rows_are_flagged(table):
    assert table.filter(pl.col("window") == POST)["descriptive"].all()
    assert not table.filter(pl.col("window") == PRE)["descriptive"].any()
    assert table["thin"].to_list() == [
        split_sample.is_thin(k, t) for k, t in zip(table["k_ar_diff"], table["t_eff"])
    ]


def test_the_scalars_say_what_their_keys_say(table):
    got = lop.scalars(table)
    for window, when in ((PRE, "pre"), (POST, "post")):
        for frequency in ("Daily", "Weekly"):
            for pair in lop.PAIRS:
                row = table.filter(
                    (pl.col("window") == window)
                    & (pl.col("frequency") == frequency)
                    & (pl.col("calendar") == PRESERVED)
                    & (pl.col("transform") == johansen.LEVELS)
                    & (pl.col("k_ar_diff") == johansen.HEADLINE_LAGS)
                    & (pl.col("pair") == pair)
                )
                tag = f"{lop.slug(pair)}_{when}_{frequency.lower()}"
                assert got[f"lop_lr_{tag}"] == row["lr"][0]
                assert got[f"lop_p_{tag}"] == row["p"][0]
        solid = table.filter((pl.col("window") == window) & ~pl.col("thin"))
        for pair in lop.PAIRS:
            part = solid.filter(pl.col("pair") == pair)
            assert got[f"lop_rejected_{lop.slug(pair)}_{when}"] == part["reject"].sum()
            assert got[f"lop_specs_{when}"] == part.height
