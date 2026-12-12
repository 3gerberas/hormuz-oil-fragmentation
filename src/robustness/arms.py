"""The checks of the adversarial review that need no roll table (THS-57, D-072).

D-003 instructs an attack on the headline test of Shanghai's adjustment. Each check here refits the
headline model, the rank-one error-correction model on the daily dollar levels with the 2020-04-20 day
kept and two lagged differences, and sets the new z beside the headline's:

- `residual_rows`: every daily specification of T31 with Ljung and Box's test (ten lags) on the
  Shanghai equation's residuals in both windows and a z with White's standard errors. The five
  specifications that reject are the ones to read against the whiteness of their residuals.
- `split_rows`: the headline z at splits displaced from `config.BREAK` by a number of trading rows,
  at three orders. A displaced split is a sensitivity, never a replacement for the pre-registered date.
- `main_contract_rows`: Shanghai taken from the main (most active) contract, `SC0`, instead of the
  nearest, at the same four orders. D-009 shows the two are different series.

Every row carries the same columns (`ROW_FIELDS`), so one long table (T35) holds the lot and a
column that does not apply is empty. `fit` and `row` are shared with `roll_days`.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
from scipy.stats import norm
from statsmodels.stats.diagnostic import acorr_ljungbox

import config
from core_lib import vecm_tests
from src.cointegration import headline, johansen, reconcile, split_sample

SC = headline.SC
K = johansen.HEADLINE_LAGS
LB_LAGS = 10
Z_CRITICAL = headline.Z_CRITICAL

#: Trading rows from `config.BREAK`; negative is earlier. Zero is the pre-registered split.
SHIFTS = (-60, -40, -20, -10, -5, 0, 5, 10, 20, 40)
SPLIT_ORDERS = (2, 7, 1)
MAIN_ORDERS = (0, 1, 2, 7)

ROW_FIELDS = (
    "check",
    "arm",
    "window",
    "calendar",
    "k_ar_diff",
    "n_pre",
    "n_post",
    "n_dummy_pre",
    "n_dummy_post",
    "split_date",
    "alpha_pre",
    "se_pre",
    "se_pre_white",
    "alpha_post",
    "se_post",
    "se_post_white",
    "beta_sc_pre",
    "beta_sc_post",
    "z",
    "p",
    "reject",
    "z_white",
    "lb_p_pre",
    "lb_p_post",
    "draws",
    "alpha_pre_p05",
    "alpha_pre_p95",
    "share_at_or_below",
    "row_share",
    "numerator_share",
)


def ljung_box_p(resid: np.ndarray, lags: int = LB_LAGS) -> float:
    """The p-value of Ljung and Box's test that the first `lags` autocorrelations are zero."""
    return float(acorr_ljungbox(resid, lags=[lags])["lb_pvalue"].iloc[0])


def fit(
    y: np.ndarray,
    k: int,
    exog: np.ndarray | None = None,
    beta: np.ndarray | None = None,
) -> dict:
    """Shanghai's adjustment in one window: the estimate with its usual and White errors, its weight
    in the vector, and Ljung and Box's p for its residuals. The vector is the window's own Johansen
    estimate, with `exog` taken out, unless `beta` is given."""
    if beta is None:
        beta = vecm_tests.reduced_rank_beta(y, k, exog)
    f = vecm_tests.ecm_given_beta(y, k, beta, exog)
    return {
        "alpha": float(f["alpha"][SC]),
        "se": float(f["alpha_se"][SC]),
        "se_white": float(vecm_tests.robust_alpha_se(y, k, beta, exog)[SC]),
        "beta_sc": float(beta[SC]),
        "lb_p": ljung_box_p(f["resid"][:, SC]),
        "n": len(y),
        "n_dummy": 0 if exog is None else exog.shape[1],
    }


def blank(check: str, arm: str, **fields) -> dict:
    """A row of T35 with every column empty but `check`, `arm` and the `fields` given."""
    return dict.fromkeys(ROW_FIELDS) | {"check": check, "arm": arm} | fields


def row(check: str, arm: str, k: int, pre: dict, post: dict, **extra) -> dict:
    """One row of T35: the contrast of two windows' fits, with the z of a fall in adjustment."""
    diff = pre["alpha"] - post["alpha"]
    z = diff / np.hypot(pre["se"], post["se"])
    out = blank(check, arm)
    out |= {
        "k_ar_diff": k,
        "n_pre": pre["n"],
        "n_post": post["n"],
        "n_dummy_pre": pre["n_dummy"],
        "n_dummy_post": post["n_dummy"],
        "alpha_pre": pre["alpha"],
        "se_pre": pre["se"],
        "se_pre_white": pre["se_white"],
        "alpha_post": post["alpha"],
        "se_post": post["se"],
        "se_post_white": post["se_white"],
        "beta_sc_pre": pre["beta_sc"],
        "beta_sc_post": post["beta_sc"],
        "z": float(z),
        "p": float(norm.sf(z)),
        "reject": bool(z > Z_CRITICAL),
        "z_white": float(diff / np.hypot(pre["se_white"], post["se_white"])),
        "lb_p_pre": pre["lb_p"],
        "lb_p_post": post["lb_p"],
    }
    return out | extra


def headline_levels(frame: pl.DataFrame) -> np.ndarray:
    """The headline cell's series: Brent, Shanghai in dollars, WTI, in levels."""
    return frame.select(johansen.series_of("USD")).to_numpy()


def residual_rows(panels: dict) -> list[dict]:
    """Every daily specification of T31, with the residual test and the White z beside it."""
    post_frame = split_sample.window_rows(
        panels, "Daily", split_sample.POST, split_sample.PRESERVED
    )
    post = {
        (t, k): y
        for t, y, k, _ in split_sample.specifications(
            split_sample.POST, post_frame, "USD"
        )
    }
    rows = []
    for calendar in (split_sample.PRESERVED, split_sample.TRIMMED):
        frame = split_sample.window_rows(panels, "Daily", split_sample.PRE, calendar)
        for t, y, k, _ in split_sample.specifications(split_sample.PRE, frame, "USD"):
            if (t, k) in post:
                arm = split_sample.label(t, "USD")
                rows.append(
                    row(
                        "residuals",
                        arm,
                        k,
                        fit(y, k),
                        fit(post[t, k], k),
                        calendar=calendar,
                    )
                )
    return rows


def full_sample(panels: dict) -> pl.DataFrame:
    """The complete daily rows of our panel from the start of the sample to the cutoff."""
    frame = reconcile.cell_rows(panels, "Daily", reconcile.FULL, reconcile.PRESERVED)
    return frame.filter(pl.col("date") >= dt.date.fromisoformat(config.START))


def break_row(frame: pl.DataFrame) -> int:
    """The index of the first row on or after `config.BREAK`."""
    after = frame["date"] >= dt.date.fromisoformat(config.BREAK)
    return int(after.arg_true().min())


def split_rows(panels: dict) -> list[dict]:
    """The headline z at each displaced split, at each order of `SPLIT_ORDERS`."""
    frame = full_sample(panels)
    levels, first = headline_levels(frame), break_row(frame)
    dates = frame["date"].to_list()
    rows = []
    for shift in SHIFTS:
        i = first + shift
        for k in SPLIT_ORDERS:
            rows.append(
                row(
                    "split_date",
                    f"shift {shift:+d}",
                    k,
                    fit(levels[:i], k),
                    fit(levels[i:], k),
                    calendar=split_sample.PRESERVED,
                    split_date=dates[i].isoformat(),
                )
            )
    return rows


def main_contract_frame(frame: pl.DataFrame, day: str) -> pl.DataFrame:
    """`frame` with Shanghai in dollars taken from the main contract, `SC0`, of the vintage `day`.

    The settlement column, as the nearest-contract series uses, with its zero settlements nulled
    (D-013), converted at the panel's own exchange rate. Days with no main-contract price are dropped.
    """
    raw = pl.read_csv(config.raw_dir(day) / "sc_main.csv")
    main = raw.select(
        pl.col("日期").str.to_date().alias("date"),
        pl.when(pl.col("动态结算价") > 0).then(pl.col("动态结算价")).alias("settle"),
    )
    fx = pl.read_parquet(config.DATA_PROCESSED / "sc_usd.parquet").select("date", "fx")
    joined = frame.join(main, on="date", how="left").join(fx, on="date", how="left")
    column = johansen.series_of("USD")[SC]
    return joined.with_columns(
        (pl.col("settle") / pl.col("fx")).alias(column)
    ).drop_nulls(column)


def main_contract_rows(panels: dict, day: str) -> list[dict]:
    """The headline z with the nearest contract and with the main contract, at each order."""
    nearest = full_sample(panels)
    arms = {
        "nearest contract (thesis)": nearest,
        "main contract SC0": main_contract_frame(nearest, day),
    }
    rows = []
    for arm, frame in arms.items():
        levels, first = headline_levels(frame), break_row(frame)
        for k in MAIN_ORDERS:
            rows.append(
                row(
                    "main_contract",
                    arm,
                    k,
                    fit(levels[:first], k),
                    fit(levels[first:], k),
                    calendar=split_sample.PRESERVED,
                )
            )
    return rows
