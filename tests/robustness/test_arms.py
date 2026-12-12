"""Tests for the review checks that need no roll table (src.robustness.arms), THS-57.

No test reads `data/processed/` or `data/raw/`, which are gitignored: the panels
are synthetic, run to the cutoff, and the main contract is a file written to a temporary directory.
The model is proved in `tests/core_lib/test_vecm_tests.py`; these pin what the checks add: that the
headline row of each check is T31's, that `z` is the pre-registered formula, that a displaced split
moves the windows by the rows it says, that a planted fall is found at the true split, and that the
main-contract arm is the nearest-contract arm when the two are the same series.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest
from scipy.stats import norm

import config
from core_lib import vecm_tests
from src.cointegration import headline, reconcile, split_sample
from src.robustness import arms
from tests import simulated
from tests.simulated import ALPHA, BETA, planted_panels

SC = arms.SC


def keyed(panels):
    return simulated.keyed(panels, reconcile.PANELS)


def ours(panels):
    """The panels as `prewar.load_panels` returns them: the thesis's own two."""
    return {k: v for k, v in keyed(panels).items() if k[1] == reconcile.PRESERVED}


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


@pytest.fixture(scope="module")
def panels():
    return planted_panels(end=config.CUTOFF)


@pytest.fixture(scope="module")
def falling():
    """A planted fall in Shanghai's adjustment, 0.4 to 0, on the closure date."""
    return planted_panels(end=config.CUTOFF, make=breaking(0.4, 0.0))


def test_fit_is_the_error_correction_model_at_the_windows_own_vector(panels):
    y = arms.headline_levels(
        split_sample.window_rows(
            ours(panels), "Daily", split_sample.PRE, split_sample.PRESERVED
        )
    )
    f = arms.fit(y, arms.K)
    beta = vecm_tests.reduced_rank_beta(y, arms.K)
    model = vecm_tests.ecm_given_beta(y, arms.K, beta)
    assert f["alpha"] == model["alpha"][SC]
    assert f["se"] == model["alpha_se"][SC]
    assert f["beta_sc"] == beta[SC]
    assert f["se_white"] == vecm_tests.robust_alpha_se(y, arms.K, beta)[SC]
    held = arms.fit(y, arms.K, beta=BETA)
    assert held["beta_sc"] == BETA[SC]
    assert held["alpha"] == vecm_tests.ecm_given_beta(y, arms.K, BETA)["alpha"][SC]


def test_the_ljung_box_p_is_small_for_serial_correlation_and_not_for_noise():
    rng = np.random.default_rng(3)
    noise = rng.normal(size=1500)
    ar = np.zeros(1500)
    for t in range(1, 1500):
        ar[t] = 0.3 * ar[t - 1] + noise[t]
    assert arms.ljung_box_p(noise) > 0.01
    assert arms.ljung_box_p(ar) < 1e-6


def test_a_row_is_the_pre_registered_z_with_both_errors_and_every_column(panels):
    pre = {
        "alpha": 0.25,
        "se": 0.04,
        "se_white": 0.05,
        "beta_sc": -0.5,
        "lb_p": 0.4,
        "n": 90,
        "n_dummy": 0,
    }
    post = {
        "alpha": 0.1,
        "se": 0.1,
        "se_white": 0.2,
        "beta_sc": 0.1,
        "lb_p": 0.7,
        "n": 30,
        "n_dummy": 2,
    }
    r = arms.row("check", "arm", 2, pre, post, calendar="c")
    assert list(r) == list(arms.ROW_FIELDS)
    assert r["z"] == pytest.approx(0.15 / np.hypot(0.04, 0.1))
    assert r["p"] == pytest.approx(norm.sf(r["z"]))
    assert r["z_white"] == pytest.approx(0.15 / np.hypot(0.05, 0.2))
    assert r["reject"] is False
    assert r["n_dummy_post"] == 2 and r["calendar"] == "c" and r["draws"] is None
    big = arms.row("check", "arm", 2, pre | {"alpha": 0.9}, post)
    assert big["reject"] is True
    assert arms.blank("c", "a", window="w")["window"] == "w"


def test_the_residual_rows_are_the_rows_of_t31_refitted(panels):
    """The review's headline row must be the headline test of T31, or it attacks something else."""
    rows = arms.residual_rows(ours(panels))
    t31 = headline.currency_z_rows(keyed(panels), "Daily", "USD", with_bootstrap=False)
    want = {(r["pre_calendar"], r["transform"], r["k_ar_diff"]): r for r in t31}
    assert len(rows) == len(want)
    for r in rows:
        w = want[r["calendar"], r["arm"], r["k_ar_diff"]]
        assert r["z"] == pytest.approx(w["z"], rel=1e-9)
        assert r["alpha_post"] == pytest.approx(w["alpha_post"], rel=1e-9)
        assert r["reject"] == w["reject"]
        assert 0 <= r["lb_p_pre"] <= 1 and 0 <= r["lb_p_post"] <= 1


def test_a_displaced_split_moves_the_windows_by_the_rows_it_says_and_zero_is_the_break(
    panels,
):
    rows = [r for r in arms.split_rows(ours(panels)) if r["k_ar_diff"] == arms.K]
    frame = arms.full_sample(ours(panels))
    first = arms.break_row(frame)
    assert first == int((frame["date"] < dt.date.fromisoformat(config.BREAK)).sum())
    by_shift = {int(r["arm"].split()[1]): r for r in rows}
    assert sorted(by_shift) == sorted(arms.SHIFTS)
    for shift, r in by_shift.items():
        assert r["n_pre"] == first + shift
        assert r["n_pre"] + r["n_post"] == frame.height
        assert r["split_date"] == frame["date"][first + shift].isoformat()
    t31 = headline.currency_z_rows(keyed(panels), "Daily", "USD", with_bootstrap=False)
    head = next(
        r for r in t31 if r["headline"] and r["pre_calendar"] == split_sample.PRESERVED
    )
    assert by_shift[0]["z"] == pytest.approx(head["z"], rel=1e-9)


def test_a_planted_fall_is_found_at_the_true_split_and_less_so_when_the_split_is_early(
    falling,
):
    rows = {
        int(r["arm"].split()[1]): r
        for r in arms.split_rows(ours(falling))
        if r["k_ar_diff"] == arms.K
    }
    assert rows[0]["reject"] and rows[0]["z"] > 3
    assert rows[-60]["z"] < rows[0]["z"]
    assert rows[40]["z"] > 1.645


@pytest.fixture
def main_file(panels, tmp_path, monkeypatch):
    """A `sc_main.csv` whose settlement is the panel's Shanghai price at an exchange rate of 7,
    and a `sc_usd.parquet` with that rate, so the main contract is the nearest one in yuan."""
    frame = arms.full_sample(ours(panels))
    day = "2026-10-19"
    folder = tmp_path / "raw"
    folder.mkdir()
    main = pl.DataFrame(
        {
            "日期": [d.isoformat() for d in frame["date"]],
            "动态结算价": (frame["sc_usd"] * 7.0).to_list(),
        }
    )
    main.write_csv(folder / "sc_main.csv")
    processed = tmp_path / "processed"
    processed.mkdir()
    pl.DataFrame({"date": frame["date"], "fx": [7.0] * frame.height}).write_parquet(
        processed / "sc_usd.parquet"
    )
    monkeypatch.setattr(config, "raw_dir", lambda d: folder)
    monkeypatch.setattr(config, "DATA_PROCESSED", processed)
    return day, folder, frame


def test_the_main_contract_is_the_settlement_over_the_rate_and_drops_what_has_no_price(
    main_file,
):
    day, folder, frame = main_file
    raw = pl.read_csv(folder / "sc_main.csv")
    raw = raw.with_columns(
        pl.when(pl.col("日期") == frame["date"][10].isoformat())
        .then(0.0)
        .when(pl.col("日期") == frame["date"][20].isoformat())
        .then(None)
        .otherwise(pl.col("动态结算价"))
        .alias("动态结算价")
    ).filter(pl.col("日期") != frame["date"][30].isoformat())
    raw.write_csv(folder / "sc_main.csv")
    got = arms.main_contract_frame(frame, day)
    gone = {frame["date"][i] for i in (10, 20, 30)}
    assert set(frame["date"]) - set(got["date"]) == gone
    kept = frame.filter(~pl.col("date").is_in(list(gone)))
    np.testing.assert_allclose(got["sc_usd"].to_numpy(), kept["sc_usd"].to_numpy())
    np.testing.assert_array_equal(got["brent"].to_numpy(), kept["brent"].to_numpy())


def test_the_main_contract_arm_is_the_nearest_arm_when_the_two_are_one_series(
    panels, main_file
):
    day, _, _ = main_file
    rows = arms.main_contract_rows(ours(panels), day)
    nearest = {r["k_ar_diff"]: r for r in rows if r["arm"].startswith("nearest")}
    main = {r["k_ar_diff"]: r for r in rows if r["arm"].startswith("main")}
    assert sorted(nearest) == sorted(main) == sorted(arms.MAIN_ORDERS)
    for k in arms.MAIN_ORDERS:
        assert main[k]["z"] == pytest.approx(nearest[k]["z"], rel=1e-9)
        assert main[k]["alpha_pre"] == pytest.approx(nearest[k]["alpha_pre"], rel=1e-9)


def test_the_ljung_box_helper_and_the_fit_use_ten_lags(panels):
    """Ten lags is the choice the review states; a different count gives a different p."""
    from statsmodels.stats.diagnostic import acorr_ljungbox

    rng = np.random.default_rng(8)
    noise = rng.normal(size=800)
    ar = np.zeros(800)
    for t in range(1, 800):
        ar[t] = 0.12 * ar[t - 1] + noise[t]
    ten = float(acorr_ljungbox(ar, lags=[10])["lb_pvalue"].iloc[0])
    three = float(acorr_ljungbox(ar, lags=[3])["lb_pvalue"].iloc[0])
    assert ten != pytest.approx(three, rel=1e-3)
    assert arms.ljung_box_p(ar) == pytest.approx(ten)
    y = arms.headline_levels(
        split_sample.window_rows(
            ours(panels), "Daily", split_sample.PRE, split_sample.PRESERVED
        )
    )
    beta = vecm_tests.reduced_rank_beta(y, arms.K)
    resid = vecm_tests.ecm_given_beta(y, arms.K, beta)["resid"][:, SC]
    assert arms.fit(y, arms.K)["lb_p"] == pytest.approx(
        float(acorr_ljungbox(resid, lags=[10])["lb_pvalue"].iloc[0])
    )
