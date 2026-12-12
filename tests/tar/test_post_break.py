"""Tests for the post-break band threshold stage (src.tar.post_break), THS-52.

No test reads `data/processed/` or the committed tables. The panels are synthetic
with a planted answer: Brent is a fixed combination of Shanghai and WTI plus a band process whose band
is `BAND_PRE` up to the closure and `BAND_POST` after it, so the post-break spread the stage builds
(the pre-war relation, out of sample) is the wider band and the direction of the comparison is known.
The comparison itself is tested on crafted interval tables, where the answer is exact.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from core_lib import threshold
from src.cointegration import reconcile
from src.common import spread
from src.tar import inference, post_break, tar
from tests import simulated
from tests.simulated import planted_panels

BAND_PRE, BAND_POST = 1.5, 6.0
RHO = -0.4
BREAK = dt.date.fromisoformat(config.BREAK)
REPS = 40


def widening(rng, size):
    """Shanghai and WTI independent random walks and Brent their mean plus a band process that
    reverts to the edge of `[-band, band]`, the band `BAND_PRE` before the closure and `BAND_POST`
    from it."""
    at = len(simulated.weekdays(config.START, config.PREWAR_END))
    walks = np.cumsum(rng.normal(size=(size, 2)), axis=0)
    spread_ = np.zeros(size)
    for t in range(1, size):
        band = BAND_PRE if t < at else BAND_POST
        g = spread_[t - 1]
        spread_[t] = g + RHO * (g - np.clip(g, -band, band)) + rng.normal()
    brent = 0.5 * walks[:, 0] + 0.5 * walks[:, 1] + spread_
    return np.column_stack([brent, walks[:, 0], walks[:, 1]])


@pytest.fixture(scope="module")
def panels() -> dict:
    raw = planted_panels(outlier=30.0, end=config.CUTOFF, make=widening)
    return {
        key: frame.with_columns(
            (pl.col("sc_usd") * (7 + 0.5 * np.sin(np.arange(frame.height) / 40))).alias(
                "sc_cny"
            )
        )
        for key, frame in simulated.keyed(raw, reconcile.PANELS).items()
    }


@pytest.fixture(scope="module")
def points(panels) -> pl.DataFrame:
    return post_break.build(panels, reps=0)


@pytest.fixture(scope="module")
def small(panels) -> pl.DataFrame:
    return post_break.build(panels, reps=REPS, workers=1)


def test_the_post_break_spread_is_the_pre_war_relation_on_the_rows_from_the_break(
    panels,
):
    """The window opens on the first complete row on or after `config.BREAK`, and the relation is
    the one fitted on the rows up to `config.PREWAR_END`, not on the post-break rows."""
    z, price = post_break.post_spread(panels)
    full = (
        panels[tar.DAILY, reconcile.PRESERVED].filter(pl.col("complete")).sort("date")
    )
    post = full.filter(pl.col("date") >= BREAK)
    assert len(z) == post.height
    coef = spread.fit(full, "sc_usd")
    np.testing.assert_allclose(z, spread.values(post, "sc_usd", coef))
    assert price == pytest.approx(post["brent"].mean())
    refit = spread.fit(
        post.with_columns(pl.lit(dt.date(2000, 1, 1)).alias("date")), "sc_usd"
    )
    assert not np.allclose(coef, refit)


def test_the_yuan_spread_is_the_pre_war_relation_in_yuan_and_is_not_the_dollar_one(
    panels,
):
    """The relation is fitted with Shanghai in yuan on the rows up to `config.PREWAR_END`, and the
    exchange rate moves, so the yuan spread is not the dollar one."""
    z_usd, price_usd = post_break.post_spread(panels)
    z_cny, price_cny = post_break.post_spread(panels, currency="CNY")
    full = (
        panels[tar.DAILY, reconcile.PRESERVED].filter(pl.col("complete")).sort("date")
    )
    post = full.filter(pl.col("date") >= BREAK)
    coef = spread.fit(full, "sc_cny")
    np.testing.assert_allclose(z_cny, spread.values(post, "sc_cny", coef))
    assert price_cny == price_usd
    assert not np.allclose(z_cny, z_usd)
    assert post_break.prewar_sd(panels, "CNY") != post_break.prewar_sd(panels)


def test_there_are_forty_rows_two_currencies_two_arms_at_every_daily_delay(points):
    assert points.height == 40
    assert set(points["arm"]) == set(post_break.ARMS)
    assert set(points["currency"]) == {"USD", "CNY"}
    for currency in ("USD", "CNY"):
        for arm in post_break.ARMS:
            rows = points.filter(
                (pl.col("arm") == arm) & (pl.col("currency") == currency)
            )
            assert sorted(rows["m"]) == list(range(1, 11))
    assert set(points["frequency"]) == {tar.DAILY}
    assert set(points["calendar"]) == {reconcile.PRESERVED}
    assert points.filter(pl.col("headline_cell"))["currency"].unique().to_list() == [
        "USD"
    ]


def test_each_arm_is_the_band_model_on_its_own_series(panels, points):
    """The headline arm is the model on the spread, the re-centred arm on the spread less its
    mean; the lag is the Akaike choice of the series, the same at every delay."""
    for currency in ("USD", "CNY"):
        z, _ = post_break.post_spread(panels, currency=currency)
        for arm, series in (
            (post_break.HEADLINE_ARM, z),
            (post_break.RECENTRED_ARM, z - z.mean()),
        ):
            k = threshold.select_lag(series, tar.KMAX[tar.DAILY])["aic"]
            rows = points.filter(
                (pl.col("arm") == arm) & (pl.col("currency") == currency)
            )
            assert set(rows["k"]) == {k}
            for m in (1, 4):
                want = threshold.statistics(series, k, m, tar.TRIM, tar.GRID)["fit"][
                    "lam"
                ]
                got = rows.filter(pl.col("m") == m)["lam"][0]
                assert got == pytest.approx(want, rel=1e-9)


def test_the_planted_wider_band_shows_in_the_spread_the_stage_builds(panels):
    """The pre-war band is 1.5 and the post-break one 6, on the same relation: the post-break spread
    is much more dispersed than the pre-war one, and `prewar_sd` is the spread of the pre-war rows
    only. (The threshold of 137 rows is too noisy to be a known answer; the spread is.)"""
    z, _ = post_break.post_spread(panels)
    pre_sd = post_break.prewar_sd(panels)
    full = (
        panels[tar.DAILY, reconcile.PRESERVED].filter(pl.col("complete")).sort("date")
    )
    before = full.filter(pl.col("date") <= dt.date.fromisoformat(config.PREWAR_END))
    coef = spread.fit(full, "sc_usd")
    assert pre_sd == pytest.approx(
        np.std(spread.values(before, "sc_usd", coef), ddof=1)
    )
    assert np.std(z, ddof=1) > 1.5 * pre_sd


def test_only_the_headline_arm_has_the_bootstrap_and_it_has_its_own_seed_tag(small):
    head = small.filter(pl.col("arm") == post_break.HEADLINE_ARM)
    other = small.filter(pl.col("arm") == post_break.RECENTRED_ARM)
    assert head["lam_lo"].null_count() == 0 and head["p_sup_wald"].null_count() == 0
    assert other["lam_lo"].null_count() == other.height
    assert post_break.SEED_TAG != inference.SEED_TAG
    assert inference.seed(0, 1, "iid", 0, post_break.SEED_TAG) != inference.seed(
        0, 1, "iid", 0
    )


def test_each_currency_has_its_own_stream(panels, monkeypatch):
    """The dollar bootstrap keeps stream 0, the one T32 had before the yuan was added, and the yuan
    has stream 1 under the same tag, so the two never draw the same numbers."""
    calls = []

    def fake(z, k, ms, cell_index, reps, workers, trim, grid, block, tag):
        calls.append((cell_index, tag))
        return {m: {} for m in ms}

    monkeypatch.setattr(post_break.inference, "run", fake)
    post_break.build(panels, reps=3, workers=1)
    assert calls == [(0, post_break.SEED_TAG), (1, post_break.SEED_TAG)]


def test_the_draws_do_not_depend_on_the_number_of_workers(panels, small):
    two = post_break.build(panels, reps=REPS, workers=2)
    assert two.equals(small)


def test_no_draws_means_no_bootstrap_columns(points):
    assert "lam_lo" not in points.columns


def test_an_interval_overlaps_or_not_and_an_undefined_one_is_neither():
    assert post_break.overlap(1.0, 2.0, 1.5, 3.0) is True
    assert post_break.overlap(1.0, 2.0, 2.0, 3.0) is True
    assert post_break.overlap(1.0, 2.0, 2.1, 3.0) is False
    assert post_break.overlap(float("nan"), float("nan"), 2.1, 3.0) is None


def test_the_band_widened_only_if_higher_and_the_intervals_do_not_overlap():
    assert post_break.widened(1.0, 3.0, False) is True
    assert post_break.widened(1.0, 3.0, True) is False
    assert post_break.widened(3.0, 1.0, False) is False
    assert post_break.widened(1.0, 3.0, None) is False


def t17_row(m, lam, lo, hi, lo_b=None, hi_b=None, unreliable=False, **extra):
    """A T17 or T32 row; `extra` overrides any column (the currency, the calendar)."""
    return {
        "headline_cell": True,
        "frequency": tar.DAILY,
        "calendar": reconcile.PRESERVED,
        "currency": "USD",
        "m": m,
        "lam": lam,
        "lam_lo": lo,
        "lam_hi": hi,
        "lam_lo_block": lo if lo_b is None else lo_b,
        "lam_hi_block": hi if hi_b is None else hi_b,
        "lam_unreliable": unreliable,
        "at_bound": False,
        "n_low": 10,
        "n_in": 100,
        "n_high": 10,
    } | extra


def crafted():
    """Pre-war rows (T17) with an other calendar that must be ignored, and post-break rows (T32) with
    each case in a delay of its own, in dollars, and one delay in yuan, which must be set against the
    yuan row of T17 and not the dollar one."""
    pre = [
        t17_row(1, 99.0, 98.0, 99.5, calendar=reconcile.TRIMMED),
        t17_row(1, 2.0, 1.9, 2.1, currency="CNY", headline_cell=False),
        t17_row(1, 1.0, 0.9, 1.1),
        t17_row(2, 1.0, 0.9, 1.1),
        t17_row(3, 1.0, 0.9, 1.1),
        t17_row(4, 3.0, 2.9, 3.1),
        t17_row(5, 1.0, 0.9, 1.1),
    ]
    post = [
        {"arm": post_break.HEADLINE_ARM, "headline_m": True}
        | t17_row(1, 4.0, 3.5, 4.5),
        {"arm": post_break.HEADLINE_ARM, "headline_m": False}
        | t17_row(2, 1.2, 0.8, 1.3),
        {"arm": post_break.HEADLINE_ARM, "headline_m": False}
        | t17_row(3, 4.0, 3.5, 4.5, lo_b=0.5, hi_b=4.5, unreliable=True),
        {"arm": post_break.HEADLINE_ARM, "headline_m": False}
        | t17_row(4, 1.0, 0.9, 1.1),
        {"arm": post_break.HEADLINE_ARM, "headline_m": False}
        | t17_row(5, 4.0, float("nan"), float("nan")),
        {"arm": post_break.HEADLINE_ARM, "headline_m": True}
        | t17_row(1, 5.0, 4.5, 5.5, currency="CNY", headline_cell=False),
        {"arm": post_break.RECENTRED_ARM, "headline_m": True}
        | t17_row(1, 50.0, 49.0, 51.0),
    ]
    return pl.DataFrame(pre, infer_schema_length=None), pl.DataFrame(
        post, infer_schema_length=None
    )


def test_the_comparison_reads_each_case_at_its_own_delay():
    table = (
        post_break.comparison(*crafted()).filter(pl.col("currency") == "USD").sort("m")
    )
    assert table["m"].to_list() == [1, 2, 3, 4, 5]
    row = {m: table.filter(pl.col("m") == m).row(0, named=True) for m in range(1, 6)}
    assert (
        row[1]["widened"]
        and row[1]["claim"]
        and row[1]["headline_m"]
        and row[1]["reliable"]
    )
    assert row[1]["diff"] == pytest.approx(3.0) and row[1]["ratio"] == pytest.approx(
        4.0
    )
    assert row[2]["overlap"] is True and not row[2]["widened"] and not row[2]["claim"]
    assert row[3]["widened"] and not row[3]["reliable"] and not row[3]["claim"]
    assert row[3]["overlap_block"] is True and not row[3]["widened_block"]
    assert row[4]["diff"] < 0 and not row[4]["widened"]
    assert row[5]["overlap"] is None and not row[5]["widened"] and not row[5]["claim"]


def test_the_comparison_ignores_other_cells_and_the_other_arm():
    table = post_break.comparison(*crafted()).filter(pl.col("currency") == "USD")
    assert table["lam_pre"].max() == 3.0 and table["lam_post"].max() == 4.0


def test_a_currency_is_only_set_against_itself():
    """The yuan threshold before the war is 2 and after it 5, the dollar's are 1 and 4: each currency
    reads its own side of T17 and T32, and the table says which row is which."""
    table = post_break.comparison(*crafted())
    row = {
        c: table.filter((pl.col("currency") == c) & (pl.col("m") == 1)).row(
            0, named=True
        )
        for c in ("USD", "CNY")
    }
    assert (row["USD"]["lam_pre"], row["USD"]["lam_post"]) == (1.0, 4.0)
    assert (row["CNY"]["lam_pre"], row["CNY"]["lam_post"]) == (2.0, 5.0)
    assert table.filter(pl.col("currency") == "CNY").height == 1


def test_the_published_keys_are_the_headline_row_and_the_counts(small):
    pre = pl.DataFrame(
        [t17_row(m, 0.5, 0.4, 0.6) for m in range(1, 11)]
        + [
            t17_row(m, 0.7, 0.6, 0.8, currency="CNY", headline_cell=False)
            for m in range(1, 11)
        ],
        infer_schema_length=None,
    )
    compared = post_break.comparison(pre, small)
    z = np.arange(10.0)
    spreads = {"USD": (z, 1.9), "CNY": (z + 1, 2.1)}
    got = post_break.scalars(small, compared, spreads, (29, 1, 5))
    head = small.filter(
        (pl.col("arm") == post_break.HEADLINE_ARM)
        & pl.col("headline_m")
        & (pl.col("currency") == "USD")
    ).row(0, named=True)
    for key, column in tar.KEYS.items():
        assert got[f"tarpost_{key}"] == head[column]
    assert got["tarpost_delays"] == 10
    assert got["tarpost_dropped_pct"] == pytest.approx(100 * head["lam_dropped"])
    assert (
        got["tarpost_lam_min"]
        == small.filter(
            (pl.col("arm") == post_break.HEADLINE_ARM) & (pl.col("currency") == "USD")
        )["lam"].min()
    )
    assert got["tarpost_lam_pre"] == 0.5
    assert got["tarpost_widened"] == int(
        compared.filter(pl.col("currency") == "USD")["widened"].sum()
    )
    forced = compared.with_columns(
        pl.when(pl.col("headline_m"))
        .then(True)
        .otherwise(pl.col("widened"))
        .alias("widened"),
        pl.when(pl.col("headline_m"))
        .then(False)
        .otherwise(pl.col("claim"))
        .alias("claim"),
    )
    held = post_break.scalars(small, forced, spreads, (29, 1, 5))
    assert held["tarpost_widened_headline"] == 1 and held["tarpost_claim_headline"] == 0
    usd = compared.filter(pl.col("currency") == "USD")
    at = usd.filter(pl.col("headline_m")).row(0, named=True)
    assert got["tarpost_widened_headline"] == int(at["widened"])
    assert got["tarpost_widened_headline_block"] == int(at["widened_block"])
    assert got["tarpost_claim_headline"] == int(at["claim"])
    assert got["tarpost_claim_headline_block"] == int(at["claim_block"])
    assert got["tarpost_diff"] == at["diff"] and got["tarpost_ratio"] == at["ratio"]
    assert got["tarpost_mean_brent"] == head["mean_brent"]
    assert got["tarpost_claim"] == int(usd["claim"].sum())
    assert got["tarpost_claim_block"] == int(usd["claim_block"].sum())
    assert got["tarpost_overlap"] == int(usd["overlap"].fill_null(False).sum())
    assert got["tarpost_reliable"] == int(usd["reliable"].sum())
    assert got["tarpost_spread_mean"] == pytest.approx(4.5)
    assert got["tarpost_spread_sd"] == pytest.approx(np.std(z, ddof=1))
    assert got["tarpost_prewar_spread_sd"] == 1.9
    assert (
        got["tarpost_weekly_nobs"],
        got["tarpost_weekly_outer_min"],
        got["tarpost_weekly_outer_max"],
    ) == (29, 1, 5)
    rc = small.filter(
        (pl.col("arm") == post_break.RECENTRED_ARM) & (pl.col("currency") == "USD")
    )
    assert got["tarpost_rc_lam"] == rc.filter(pl.col("headline_m"))["lam"][0]
    assert got["tarpost_rc_lam_max"] == rc["lam"].max()


def test_the_yuan_keys_are_read_from_the_yuan_rows_and_leave_the_dollar_keys_alone(
    small,
):
    """`tarpost_cny_*` are the yuan headline arm and the yuan comparison, with the yuan spread's own
    moments; the dollar keys are the same whichever currencies are published."""
    pre = pl.DataFrame(
        [t17_row(m, 0.5, 0.4, 0.6) for m in range(1, 11)]
        + [
            t17_row(m, 0.7, 0.6, 0.8, currency="CNY", headline_cell=False)
            for m in range(1, 11)
        ],
        infer_schema_length=None,
    )
    compared = post_break.comparison(pre, small)
    z = np.arange(10.0)
    both = post_break.scalars(
        small, compared, {"USD": (z, 1.9), "CNY": (z + 1, 2.1)}, (29, 1, 5)
    )
    alone = post_break.scalars(small, compared, {"USD": (z, 1.9)}, (29, 1, 5))
    assert {k: v for k, v in both.items() if not k.startswith("tarpost_cny_")} == alone
    head = small.filter(
        (pl.col("arm") == post_break.HEADLINE_ARM)
        & pl.col("headline_m")
        & (pl.col("currency") == "CNY")
    ).row(0, named=True)
    for key, column in tar.KEYS.items():
        assert both[f"tarpost_cny_{key}"] == head[column]
    assert both["tarpost_cny_dropped_pct"] == pytest.approx(100 * head["lam_dropped"])
    assert both["tarpost_cny_lam_pre"] == 0.7
    assert both["tarpost_cny_prewar_spread_sd"] == 2.1
    assert both["tarpost_cny_spread_mean"] == pytest.approx(5.5)


def test_the_share_of_dropped_draws_is_published_in_per_cent_for_each_currency(small):
    """The small bootstrap drops no draw, so a factor of 100 or the wrong kind of draw would not show
    on it. With shares that differ by currency and by kind (independent 0.25 and 0.125, blocks 0.5),
    the key is the independent share of the right currency times 100."""
    pre = pl.DataFrame(
        [t17_row(m, 0.5, 0.4, 0.6) for m in range(1, 11)]
        + [
            t17_row(m, 0.7, 0.6, 0.8, currency="CNY", headline_cell=False)
            for m in range(1, 11)
        ],
        infer_schema_length=None,
    )
    forced = small.with_columns(
        pl.when(pl.col("currency") == "CNY")
        .then(0.125)
        .otherwise(0.25)
        .alias("lam_dropped"),
        pl.lit(0.5).alias("lam_dropped_block"),
    )
    compared = post_break.comparison(pre, forced)
    z = np.arange(10.0)
    got = post_break.scalars(
        forced, compared, {"USD": (z, 1.9), "CNY": (z + 1, 2.1)}, (29, 1, 5)
    )
    assert got["tarpost_dropped_pct"] == pytest.approx(25.0)
    assert got["tarpost_cny_dropped_pct"] == pytest.approx(12.5)


def test_the_weekly_window_is_counted_and_not_estimated(panels, small):
    nobs, smallest, largest = post_break.weekly_outer(panels)
    weekly = panels[tar.WEEKLY, reconcile.PRESERVED].filter(
        pl.col("complete") & (pl.col("date") >= BREAK)
    )
    assert nobs == weekly.height
    z, _ = post_break.post_spread(panels, tar.WEEKLY)
    k = threshold.select_lag(z, tar.KMAX[tar.WEEKLY])["aic"]
    fits = [
        threshold.statistics(z, k, m, tar.TRIM, tar.GRID)["fit"]
        for m in tar.DELAYS[tar.WEEKLY]
    ]
    assert smallest == min(min(f["n_low"], f["n_high"]) for f in fits)
    assert largest == max(min(f["n_low"], f["n_high"]) for f in fits)
    assert set(small["frequency"]) == {tar.DAILY}
