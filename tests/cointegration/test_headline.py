"""Tests for the pre/post error-correction model and the headline test (src.cointegration.headline), THS-51.

No test here reads `data/processed/`, which is gitignored: the panels are
synthetic, run to the cutoff, and written to a temporary directory, with the bootstrap cut to a
few draws. The model is proved in `test_vecm.py` and `tests/core_lib/test_vecm_tests.py`; these pin
what the stage adds: that T15 is T9's model on T14's cells, that `rho` and the half-life are what
the methodology chapter says, that `z` is the pre-registered formula on the matched
specifications, that the common-beta arm holds the pre-war vector, that the bootstrap sits only
on the headline cells, that a planted fall in Shanghai's adjustment at the closure is found and an
unchanged one is not, and that each number the thesis quotes means what its key says.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest
from scipy.stats import norm

import config
from core_lib import vecm_tests
from src.cointegration import headline, johansen, reconcile, split_sample, vecm
from tests import simulated
from tests.simulated import ALPHA, BETA, planted_panels

PRESERVED, TRIMMED = reconcile.PRESERVED, reconcile.TRIMMED
PRE, POST = split_sample.PRE, split_sample.POST
SC = headline.SC
N_BOOT = 49


def keyed(panels):
    return simulated.keyed(panels, reconcile.PANELS)


def simulated_break():
    return dt.date.fromisoformat(config.BREAK)


def breaking(alpha_sc_pre: float, alpha_sc_post: float):
    """A planted system whose Shanghai adjustment changes on the first day of the closure."""
    at = len(simulated.weekdays(config.START, config.PREWAR_END))

    def make(rng, size: int) -> np.ndarray:
        x = np.zeros((size, 3))
        shocks = rng.normal(size=(size, 3))
        for t in range(1, size):
            alpha = ALPHA.copy()
            alpha[SC] = alpha_sc_pre if t < at else alpha_sc_post
            x[t] = x[t - 1] + alpha * (BETA @ x[t - 1]) + shocks[t]
        return x

    return make


def build_both(panels, folder):
    simulated.write_panels(panels, folder)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", folder)
        mp.setattr(config, "N_BOOT", N_BOOT)
        return headline.build()


@pytest.fixture(scope="module")
def panels():
    return planted_panels(end=config.CUTOFF)


@pytest.fixture(scope="module")
def built(panels, tmp_path_factory):
    return build_both(panels, tmp_path_factory.mktemp("processed"))


def test_t15_has_t14s_specifications_and_three_series_each(panels, built):
    t15, _ = built
    for currency in split_sample.CURRENCIES:
        for frequency, window, calendar in split_sample.cells():
            frame = split_sample.window_rows(keyed(panels), frequency, window, calendar)
            want = {
                (split_sample.label(t, currency), k)
                for t, _, k, _ in split_sample.specifications(window, frame, currency)
            }
            rows = t15.filter(
                (pl.col("currency") == currency)
                & (pl.col("frequency") == frequency)
                & (pl.col("window") == window)
                & (pl.col("calendar") == calendar)
            )
            assert set(rows.select("transform", "k_ar_diff").rows()) == want
            assert rows.height == 3 * len(want)


def test_t15_is_t9s_model_on_the_cell(panels, built):
    """The estimates, tests and `beta` of a cell are `vecm.estimates`', the model of T9."""
    t15, _ = built
    frame = split_sample.window_rows(keyed(panels), "Daily", POST, PRESERVED)
    y = frame.select(johansen.SERIES).to_numpy()
    for k in (0, 2):
        want = vecm.estimates(y, k)
        rows = t15.filter(
            (pl.col("window") == POST)
            & (pl.col("frequency") == "Daily")
            & (pl.col("transform") == johansen.LEVELS)
            & (pl.col("k_ar_diff") == k)
        ).sort("series")
        for row, ref in zip(
            rows.iter_rows(named=True), sorted(want, key=lambda r: r["series"])
        ):
            assert row["series"] == ref["series"]
            for column in (
                "alpha",
                "alpha_se",
                "alpha_p",
                "lr",
                "lr_p",
                "beta",
                "johansen_rank",
            ):
                assert row[column] == pytest.approx(ref[column], rel=1e-5, abs=1e-8)


def test_rho_and_the_half_life_are_the_methodology_chapters(built):
    t15, _ = built
    for cell in t15.partition_by(
        "currency", "window", "frequency", "calendar", "transform", "k_ar_diff"
    ):
        rho = float((cell["beta"] * cell["alpha"]).sum())
        assert cell["rho"].unique().to_list() == [pytest.approx(rho)]
        want = vecm_tests.half_life(rho)
        got = cell["half_life"].unique().to_list()
        assert got == [None if want is None else pytest.approx(want)]
        lo, hi = cell["half_life_lo"][0], cell["half_life_hi"][0]
        if want is not None and hi is not None:
            assert lo <= want <= hi


def test_z_is_the_pre_registered_formula_on_every_matched_specification(panels, built):
    _, t31 = built
    t15, _ = built
    for row in t31.iter_rows(named=True):
        shanghai = vecm.LABELS[johansen.SHANGHAI[row["currency"]]]
        pre = t15.filter(
            (pl.col("currency") == row["currency"])
            & (pl.col("window") == PRE)
            & (pl.col("frequency") == row["frequency"])
            & (pl.col("calendar") == row["pre_calendar"])
            & (pl.col("transform") == row["transform"])
            & (pl.col("k_ar_diff") == row["k_ar_diff"])
            & (pl.col("series") == shanghai)
        )
        post = t15.filter(
            (pl.col("currency") == row["currency"])
            & (pl.col("window") == POST)
            & (pl.col("frequency") == row["frequency"])
            & (pl.col("transform") == row["transform"])
            & (pl.col("k_ar_diff") == row["k_ar_diff"])
            & (pl.col("series") == shanghai)
        )
        assert pre.height == 1 and post.height == 1
        assert row["alpha_pre"] == pytest.approx(pre["alpha"][0])
        assert row["alpha_post"] == pytest.approx(post["alpha"][0])
        z = (pre["alpha"][0] - post["alpha"][0]) / np.hypot(
            pre["alpha_se"][0], post["alpha_se"][0]
        )
        assert row["z"] == pytest.approx(z)
        assert row["p"] == pytest.approx(norm.sf(z))
        assert row["reject"] == (z > norm.ppf(0.95))
    pairs = t31.select(
        "currency", "frequency", "pre_calendar", "transform", "k_ar_diff"
    )
    assert pairs.n_unique() == t31.height


def test_the_common_beta_arm_holds_the_pre_war_vector(panels, built):
    _, t31 = built
    row = t31.filter(
        pl.col("headline")
        & (pl.col("currency") == "USD")
        & (pl.col("pre_calendar") == PRESERVED)
        & (pl.col("frequency") == "Daily")
    )
    assert row.height == 1
    pre = (
        split_sample.window_rows(keyed(panels), "Daily", PRE, PRESERVED)
        .select(johansen.SERIES)
        .to_numpy()
    )
    post = (
        split_sample.window_rows(keyed(panels), "Daily", POST, PRESERVED)
        .select(johansen.SERIES)
        .to_numpy()
    )
    beta = vecm_tests.reduced_rank_beta(pre, johansen.HEADLINE_LAGS)
    fit = vecm_tests.ecm_given_beta(post, johansen.HEADLINE_LAGS, beta)
    assert row["alpha_post_c"][0] == pytest.approx(fit["alpha"][SC])
    assert row["se_post_c"][0] == pytest.approx(fit["alpha_se"][SC])
    assert row["beta_sc_pre"][0] == pytest.approx(beta[SC])
    z_c = (row["alpha_pre"][0] - fit["alpha"][SC]) / np.hypot(
        row["se_pre"][0], fit["alpha_se"][SC]
    )
    assert row["z_c"][0] == pytest.approx(z_c)


def test_the_bootstrap_sits_on_the_headline_cells_only_and_is_the_cores(panels, built):
    _, t31 = built
    marked = t31.filter(pl.col("boot_p").is_not_null())
    assert marked.height == 4
    assert marked["headline"].all() and set(marked["pre_calendar"]) == {PRESERVED}
    assert set(marked["frequency"]) == {"Daily", "Weekly"}
    assert set(marked["currency"]) == {"USD", "CNY"}
    marked = marked.filter(pl.col("currency") == "USD")
    assert (marked["boot_valid"] == N_BOOT).all() and (
        marked["boot_valid_iid"] == N_BOOT
    ).all()
    row = marked.filter(pl.col("frequency") == "Daily")
    pre = (
        split_sample.window_rows(keyed(panels), "Daily", PRE, PRESERVED)
        .select(johansen.SERIES)
        .to_numpy()
    )
    post = (
        split_sample.window_rows(keyed(panels), "Daily", POST, PRESERVED)
        .select(johansen.SERIES)
        .to_numpy()
    )
    want = vecm_tests.bootstrap_alpha_z(
        pre, post, johansen.HEADLINE_LAGS, SC, N_BOOT, config.BLOCK, config.SEED
    )
    assert row["boot_p"][0] == pytest.approx(want["p"])
    assert row["boot_diff_lo"][0] == pytest.approx(want["diff_lo"])
    iid = vecm_tests.bootstrap_alpha_z(
        pre, post, johansen.HEADLINE_LAGS, SC, N_BOOT, 1, config.SEED
    )
    assert row["boot_p_iid"][0] == pytest.approx(iid["p"])
    assert (
        not np.isclose(row["boot_p"][0], row["boot_p_iid"][0]) or want["p"] == iid["p"]
    )


def test_a_planted_fall_in_shanghais_adjustment_is_found_and_an_unchanged_one_is_not(
    tmp_path_factory,
):
    """Shanghai adjusts at 0.2 before the closure and at 0 after it (the day dropped, order 0,
    where the planted model is exactly specified): the daily z rejects, and the common-beta arm
    agrees in sign. With 0.2 on both sides it does not."""
    for after, rejects in ((0.0, True), (0.2, False)):
        panels = planted_panels(end=config.CUTOFF, make=breaking(0.2, after))
        _, t31 = build_both(panels, tmp_path_factory.mktemp("planted"))
        for currency in split_sample.CURRENCIES:
            row = t31.filter(
                (pl.col("currency") == currency)
                & (pl.col("frequency") == "Daily")
                & (pl.col("pre_calendar") == TRIMMED)
                & (pl.col("transform") == split_sample.label(johansen.LEVELS, currency))
                & (pl.col("k_ar_diff") == 0)
            )
            assert row.height == 1
            assert bool(row["reject"][0]) is rejects, (currency, after, row["z"][0])
            if rejects:
                assert row["z"][0] > 2 and row["z_c"][0] > 0
                assert row["alpha_post"][0] < row["alpha_pre"][0]


def test_the_yuan_test_is_the_same_test_on_a_price_in_other_units(panels, built):
    """The planted `sc_cny` is `sc_usd` times 7. Brent is normalised to one, so Shanghai's
    `alpha` and its standard error are 7 times larger and its `beta` a seventh, while `z`, its
    p-value, `rho` and the half-life are ratios and do not move: the test does not depend on the
    units of the price. In logarithms the factor is an additive constant, which the unrestricted
    constant absorbs, so there `alpha` and `beta` are the same in both currencies."""
    fx = (
        panels["panel_daily.parquet"]
        .select((pl.col("sc_cny") / pl.col("sc_usd")).mean())
        .item()
    )
    _, t31 = built
    key = ["frequency", "pre_calendar", "k_ar_diff"]
    cut = t31.with_columns(pl.col("transform").str.replace("CNY", "USD"))
    usd = cut.filter(pl.col("currency") == "USD").sort(key + ["transform"])
    cny = cut.filter(pl.col("currency") == "CNY").sort(key + ["transform"])
    assert usd.height == cny.height > 0
    for column in ("z", "p", "z_c", "reject", "thin_post", "headline"):
        assert cny[column].to_list() == pytest.approx(usd[column].to_list()), column
    levels = usd["transform"] == "USD levels"
    scale = np.where(levels.to_numpy(), fx, 1.0)
    for column in ("alpha_pre", "se_pre", "alpha_post", "se_post"):
        assert cny[column].to_numpy() == pytest.approx(scale * usd[column].to_numpy())
    ratio = (
        cny.filter(levels)["beta_sc_pre"].to_numpy()
        / usd.filter(levels)["beta_sc_pre"].to_numpy()
    )
    assert ratio == pytest.approx(1 / fx)


def test_the_yuan_half_life_is_the_dollar_one(built):
    t15, _ = built
    key = ["frequency", "calendar", "window", "k_ar_diff", "series"]
    levels = t15.filter(
        pl.col("transform").str.ends_with("levels")
        & (pl.col("transform") != "Log levels")
    )
    usd = levels.filter(pl.col("currency") == "USD").with_columns(
        pl.col("series").str.replace(", USD", "")
    )
    cny = levels.filter(pl.col("currency") == "CNY").with_columns(
        pl.col("series").str.replace(", CNY", "")
    )
    joined = usd.join(cny, on=key, suffix="_cny")
    assert joined.height == usd.height > 0
    for column in ("rho", "rho_se", "johansen_rank"):
        assert joined[column + "_cny"].to_list() == pytest.approx(
            joined[column].to_list()
        )


def test_each_currency_reads_its_own_column(panels, built, tmp_path_factory):
    """A fall in Shanghai's adjustment planted in `sc_cny` only, from 2 March on: the CNY
    post-break `alpha` must move and every USD row must not. A CNY arm that read `sc_usd` (or the
    reverse) fails one half. The shift is the one the headline test is for, a change after the
    closure in the speed of the yuan price toward the spread."""
    days = (pl.col("date") - pl.lit(simulated_break())).dt.total_days()
    shifted = {
        name: frame.with_columns(
            pl.when(pl.col("date") >= simulated_break())
            .then(pl.col("sc_cny") + days * 0.7)
            .otherwise(pl.col("sc_cny"))
            .alias("sc_cny")
        )
        for name, frame in panels.items()
    }
    _, base = built
    _, other = build_both(shifted, tmp_path_factory.mktemp("cny_only"))
    key = ["currency", "frequency", "pre_calendar", "transform", "k_ar_diff"]
    a, b = base.sort(key), other.sort(key)
    usd = pl.col("currency") == "USD"
    for column in ("alpha_pre", "alpha_post", "z"):
        assert b.filter(usd)[column].to_list() == pytest.approx(
            a.filter(usd)[column].to_list()
        ), column
    cny = ~usd
    assert not np.allclose(
        a.filter(cny)["alpha_post"].to_numpy(), b.filter(cny)["alpha_post"].to_numpy()
    )
    assert np.allclose(
        a.filter(cny)["alpha_pre"].to_numpy(), b.filter(cny)["alpha_pre"].to_numpy()
    )


def test_the_yuan_headline_has_its_own_bootstrap_and_its_own_keys(panels, built):
    """The CNY headline cell carries the same bootstrap as the USD one, run on the yuan system,
    and its numbers are under `cny_` keys beside the USD ones, which the CNY arm does not touch."""
    t15, t31 = built
    row = t31.filter(
        pl.col("headline")
        & (pl.col("currency") == "CNY")
        & (pl.col("pre_calendar") == PRESERVED)
        & (pl.col("frequency") == "Daily")
    )
    assert row.height == 1 and row["boot_p"][0] is not None
    pre, post = (
        split_sample.window_rows(keyed(panels), "Daily", w, PRESERVED)
        .select(johansen.series_of("CNY"))
        .to_numpy()
        for w in (PRE, POST)
    )
    want = vecm_tests.bootstrap_alpha_z(
        pre, post, johansen.HEADLINE_LAGS, SC, N_BOOT, config.BLOCK, config.SEED
    )
    assert row["boot_p"][0] == pytest.approx(want["p"])
    got = headline.scalars(t15, t31)
    usd = {k for k in got if "cny" not in k}
    cny = {k for k in got if "cny" in k}
    assert len(usd) == len(cny) > 0
    assert cny == {
        k.replace("_daily", "_cny_daily").replace("_weekly", "_cny_weekly") for k in usd
    }
    assert got["head_z_cny_daily"] == row["z"][0]


def test_the_scalars_say_what_their_keys_say(built):
    t15, t31 = built
    got = headline.scalars(t15, t31)
    t15, t31 = (t.filter(pl.col("currency") == "USD") for t in (t15, t31))
    for frequency, f in headline.FREQUENCIES.items():
        row = t31.filter(
            pl.col("headline")
            & (pl.col("pre_calendar") == PRESERVED)
            & (pl.col("frequency") == frequency)
        ).row(0, named=True)
        assert got[f"head_z_{f}"] == row["z"]
        assert got[f"head_p_{f}"] == row["p"]
        assert got[f"head_boot_p_{f}"] == row["boot_p"]
        assert got[f"head_alpha_post_boot_p_iid_{f}"] == row["lr_boot_p_iid"]
        assert got[f"head_common_z_{f}"] == row["z_c"]
        assert got[f"head_n_post_{f}"] == row["n_post"]
        solid = t31.filter((pl.col("frequency") == frequency) & ~pl.col("thin_post"))
        assert got[f"head_specs_{f}"] == solid.height
        assert got[f"head_rejected_{f}"] == solid["reject"].sum()
        for when, window in (("pre", PRE), ("post", POST)):
            r = t15.filter(
                pl.col("headline")
                & (pl.col("window") == window)
                & (pl.col("frequency") == frequency)
                & (pl.col("calendar") == PRESERVED)
                & (pl.col("series") == vecm.LABELS["sc_usd"])
            ).row(0, named=True)
            assert got[f"head_rho_{when}_{f}"] == r["rho"]
            assert got.get(f"head_half_life_{when}_{f}") == r["half_life"]
    assert all(v is not None for v in got.values())


def test_a_half_life_that_is_undefined_is_left_out_of_the_keys(built):
    t15, t31 = built
    flat = t15.with_columns(
        pl.when(pl.col("window") == POST)
        .then(None)
        .otherwise(pl.col("half_life"))
        .alias("half_life"),
        pl.when(pl.col("window") == POST)
        .then(None)
        .otherwise(pl.col("half_life_hi"))
        .alias("half_life_hi"),
    )
    got = headline.scalars(flat, t31)
    assert not any(k.startswith("head_half_life_post") for k in got)
    assert not any(k.startswith("head_half_life_hi_post") for k in got)
    assert any(k.startswith("head_half_life_pre") for k in got)


def test_the_critical_value_is_the_one_sided_five_per_cent_normal_one():
    """Pre-registered: one-sided at 5 per cent, so 1.6449 and not the two-sided 1.96."""
    assert headline.Z_CRITICAL == pytest.approx(1.6448536)


def test_a_post_break_row_is_thin_by_the_rows_its_own_window_uses(built):
    _, t31 = built
    assert t31["thin_post"].to_list() == [
        split_sample.is_thin(k, n - 1 - k)
        for k, n in zip(t31["k_ar_diff"], t31["n_post"], strict=True)
    ]


def test_the_rejection_counts_leave_thin_rows_out(built):
    """Mark every order-two row thin: the counts that the thesis quotes must then be those of the
    other rows only."""
    t15, t31 = built
    marked = t31.with_columns((pl.col("k_ar_diff") == 2).alias("thin_post"))
    got = headline.scalars(t15, marked)
    marked = marked.filter(pl.col("currency") == "USD")
    t31 = t31.filter(pl.col("currency") == "USD")
    for frequency, f in headline.FREQUENCIES.items():
        part = marked.filter((pl.col("frequency") == frequency) & ~pl.col("thin_post"))
        assert (
            got[f"head_specs_{f}"]
            == part.height
            < t31.filter(pl.col("frequency") == frequency).height
        )
        assert got[f"head_rejected_{f}"] == part["reject"].sum()


def test_a_window_too_short_for_its_order_is_thin(panels):
    """Two lagged differences on 14 rows leave 11 to estimate on and 7 regressors, over half:
    thin. The same order on 20 rows is not."""
    y = panels["panel_daily.parquet"].select("brent", "sc_usd", "wti").to_numpy()
    pre = y[:300]
    short = headline.z_row("Weekly", PRESERVED, johansen.LEVELS, 2, pre, y[400:414])
    longer = headline.z_row("Weekly", PRESERVED, johansen.LEVELS, 2, pre, y[400:420])
    assert short["thin_post"] is True and longer["thin_post"] is False
