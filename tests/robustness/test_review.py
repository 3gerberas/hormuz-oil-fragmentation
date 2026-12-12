"""Tests for the review stage (src.robustness.review): T35 and the `review_*` keys, THS-57.

The panels, the roll table and the main-contract file are built here, none read from `data/`. The
checks are proved in `test_arms.py` and `test_roll_days.py`; these pin what the stage adds: that the
table has every column and every check, that each key is what its name says (recomputed from the
table by another route), that a lookup that matches no row or two fails loudly, and that the stage
needs no estimate of the headline that T15 and T31 do not already carry.
"""

from __future__ import annotations

import numpy as np
import polars as pl
import pytest

import config
from src.cointegration import headline, reconcile, split_sample
from src.robustness import arms, review, roll_days
from tests import simulated
from tests.simulated import planted_panels

KEPT = split_sample.PRESERVED


def keyed(panels):
    return simulated.keyed(panels, reconcile.PANELS)


def ours(panels):
    return {k: v for k, v in keyed(panels).items() if k[1] == reconcile.PRESERVED}


def roll_table() -> pl.DataFrame:
    days = simulated.weekdays(config.START, config.CUTOFF)
    rows = [i for i in range(30, len(days), 15) if i % 11 != 0]
    kinds = [
        ("SC", "observed_switch"),
        ("BZ=F", "assumed_expiry"),
        ("CL=F", "jump_detected"),
    ]
    return pl.DataFrame(
        {
            "series": [kinds[j % 3][0] for j in range(len(rows))],
            "roll_date": [days[i] for i in rows],
            "method": [kinds[j % 3][1] for j in range(len(rows))],
            "roll_gap_pct": [1.5 if j % 3 == 0 else None for j in range(len(rows))],
        },
        schema_overrides={"roll_gap_pct": pl.Float64},
    )


@pytest.fixture(scope="module")
def panels():
    return planted_panels(end=config.CUTOFF)


@pytest.fixture(scope="module")
def table(panels, tmp_path_factory):
    """T35 on planted panels, with the main contract the nearest one in yuan and 10 placebo draws."""
    frame = arms.full_sample(ours(panels))
    root = tmp_path_factory.mktemp("review")
    raw, processed = root / "raw", root / "processed"
    raw.mkdir()
    processed.mkdir()
    pl.DataFrame(
        {
            "日期": [d.isoformat() for d in frame["date"]],
            "动态结算价": (frame["sc_usd"] * 7.0).to_list(),
        }
    ).write_csv(raw / "sc_main.csv")
    pl.DataFrame({"date": frame["date"], "fx": [7.0] * frame.height}).write_parquet(
        processed / "sc_usd.parquet"
    )
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "raw_dir", lambda d: raw)
        mp.setattr(config, "DATA_PROCESSED", processed)
        mp.setattr(roll_days, "PLACEBO_DRAWS", 10)
        return review.build(ours(panels), roll_table(), "2026-10-19")


def test_the_table_has_every_column_and_each_check_once_over(panels, table):
    assert table.columns == list(arms.ROW_FIELDS)
    counts = dict(table.group_by("check").len().iter_rows())
    t31 = headline.currency_z_rows(keyed(panels), "Daily", "USD", with_bootstrap=False)
    assert counts == {
        "residuals": len(t31),
        "roll_days": 8,
        "roll_share": len(roll_days.SHARED),
        "main_contract": 2 * len(arms.MAIN_ORDERS),
        "split_date": len(arms.SHIFTS) * len(arms.SPLIT_ORDERS),
    }


def test_the_lookup_fails_on_no_row_and_on_two():
    t = pl.DataFrame({"check": ["a", "b", "b"], "n": [1, 2, 3]})
    assert review.one(t, check="a")["n"] == 1
    with pytest.raises(AssertionError):
        review.one(t, check="c")
    with pytest.raises(AssertionError):
        review.one(t, check="b")


def test_the_residual_keys_are_counts_and_values_of_the_residual_rows(table):
    rows = table.filter(pl.col("check") == "residuals")
    s = review.residual_scalars(table)
    head = rows.filter(
        (pl.col("arm") == "USD levels")
        & (pl.col("calendar") == KEPT)
        & (pl.col("k_ar_diff") == arms.K)
    )
    assert s["review_lb_pre_headline"] == head["lb_p_pre"][0]
    assert s["review_z_white_headline"] == head["z_white"][0]
    assert s["review_resid_specs"] == rows.height
    rejects = [r for r in rows.iter_rows(named=True) if r["reject"]]
    assert s["review_resid_rejects"] == len(rejects)
    assert s["review_resid_rejects_unclean"] == sum(
        r["lb_p_pre"] <= 0.05 for r in rejects
    )
    assert s["review_resid_rejects_white"] == sum(
        r["z_white"] > arms.Z_CRITICAL for r in rejects
    )
    clean = [
        r
        for r in rows.iter_rows(named=True)
        if min(r["lb_p_pre"], r["lb_p_post"]) > 0.05
    ]
    assert s["review_resid_clean"] == len(clean)
    assert s["review_resid_clean_rejects"] == sum(r["reject"] for r in clean)
    kept = rows.filter((pl.col("arm") == "USD levels") & (pl.col("calendar") == KEPT))
    top = kept.sort("k_ar_diff").row(-1, named=True)
    assert s["review_highest_order"] == top["k_ar_diff"] == kept["k_ar_diff"].max()
    assert s["review_highest_z"] == top["z"]


def test_the_roll_keys_are_the_arms_and_the_placebo(table):
    rows = {
        r["arm"]: r
        for r in table.filter(pl.col("check") == "roll_days").iter_rows(named=True)
    }
    s = review.roll_scalars(table)
    a = rows["A every roll day"]
    assert s["review_roll_a_alpha_pre"] == a["alpha_pre"]
    assert s["review_roll_a_beta_pre"] == a["beta_sc_pre"]
    assert s["review_roll_none_z"] == rows["none (headline)"]["z"]
    assert (
        s["review_roll_held_alpha_pre"]
        == rows["A, vector held at the headline's"]["alpha_pre"]
    )
    assert (
        s["review_roll_gaps_alpha_pre"]
        == rows["SC measured gaps removed from its level"]["alpha_pre"]
    )
    p = rows[roll_days.PLACEBO_ARM]
    assert s["review_placebo_draws"] == 10 == p["draws"]
    assert s["review_placebo_share_at_or_below"] == p["share_at_or_below"]
    assert s["review_roll_a_dummies_pre"] == a["n_dummy_pre"] == p["n_dummy_pre"]


def test_the_share_keys_are_the_pre_war_shares(table):
    rows = {
        r["arm"]: r
        for r in table.filter(pl.col("check") == "roll_share").iter_rows(named=True)
    }
    s = review.share_scalars(table)
    assert s["review_share_rows_any"] == rows["any series"]["row_share"]
    assert s["review_share_num_sc"] == rows["SC"]["numerator_share"]
    assert set(s) == {
        "review_share_rows_sc",
        "review_share_num_sc",
        "review_share_rows_any",
        "review_share_num_any",
    }


def test_the_main_contract_and_split_keys_count_what_they_say(table):
    s = review.contract_scalars(table) | review.split_scalars(table)
    main = table.filter(
        (pl.col("check") == "main_contract") & (pl.col("arm") == "main contract SC0")
    )
    assert s["review_main_orders"] == main.height == len(arms.MAIN_ORDERS)
    assert s["review_main_z"] == main.filter(pl.col("k_ar_diff") == arms.K)["z"][0]
    assert s["review_main_rejects"] == main["reject"].sum()
    cells = table.filter(pl.col("check") == "split_date")
    assert s["review_split_cells"] == cells.height
    assert s["review_split_rejects"] == cells["reject"].sum()
    head = cells.filter(pl.col("k_ar_diff") == arms.K)
    assert s["review_split_z_max"] == head["z"].max()
    assert s["review_split_post_rows_min"] == cells["n_post"].min()
    assert (
        s["review_split_shift_min"]
        == min(arms.SHIFTS)
        < 0
        < max(arms.SHIFTS)
        == s["review_split_shift_max"]
    )
    for k in arms.SPLIT_ORDERS[1:]:
        at = cells.filter(pl.col("k_ar_diff") == k)
        assert s[f"review_split_k{k}_rejects"] == at["reject"].sum()


def test_every_scalar_is_a_number_and_the_names_are_prefixed(table):
    s = review.scalars(table)
    assert all(k.startswith("review_") for k in s)
    assert all(isinstance(v, (int, float, np.integer, np.floating)) for v in s.values())
    assert all(np.isfinite(v) for v in s.values())


def test_the_residual_counts_are_those_of_a_table_with_known_answers():
    """On the planted data no specification rejects, which would leave every count at zero and
    every direction untested; here five rows with known residual tests and statistics fix them."""

    def r(k, reject, pre, post, z_white):
        return arms.blank(
            "residuals",
            "USD levels",
            calendar=KEPT,
            k_ar_diff=k,
            reject=reject,
            lb_p_pre=pre,
            lb_p_post=post,
            z=3.0 if reject else 1.0,
            p=0.01,
            z_white=z_white,
            se_pre_white=0.02,
            se_post_white=0.09,
        )

    table = pl.DataFrame(
        [
            r(2, False, 0.0001, 0.5, 0.8),
            r(0, True, 0.001, 0.02, 3.0),
            r(1, True, 0.2, 0.5, 1.0),
            r(3, False, 0.9, 0.9, 0.5),
            r(4, True, 0.002, 0.3, 2.0),
        ],
        infer_schema_length=None,
    )
    s = review.residual_scalars(table)
    assert s["review_resid_specs"] == 5
    assert s["review_resid_rejects"] == 3
    assert s["review_resid_rejects_unclean"] == 2
    assert s["review_resid_rejects_white"] == 2
    assert s["review_resid_clean"] == 2
    assert s["review_resid_clean_rejects"] == 1
    assert s["review_highest_order"] == 4
    assert s["review_lb_pre_headline"] == 0.0001
