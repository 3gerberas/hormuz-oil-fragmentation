"""The error-correction model before and after the closure, and the headline test, T15 and T31 (THS-51 / CORE-03).

**T15** is T9's model on the two windows of T14: rank one imposed, an unrestricted
constant, the same cells and every order T14 runs (`split_sample.specifications`). For
each series, `alpha` with its standard error (conditional on `beta`), the likelihood-ratio
test of `alpha = 0`, the free `beta` normalised on Brent, and for the cell the speed
`rho = beta' alpha` with its standard error and the half-life of D-040,
`ln 2 / |ln|1 + rho||`, with the interval that rests on it. Rank one is imposed whatever the
trace test says (T14 carries what it says), and every post-break row is descriptive.

**T31** is the headline test, for Shanghai. In every specification that both windows
estimate (the same frequency, transform and order, the pre-war window on each of its
calendars), `z = (alpha_pre - alpha_post) / sqrt(se_pre^2 + se_post^2)`, one-sided at 5 per
cent (`PROPOSAL.md` §10): a fall in Shanghai's adjustment after the closure. Each window
has its own `beta`, as T14 estimates them apart. Beside it, **a common-`beta` arm** holds
the pre-war vector and estimates `alpha_post` on the post-break rows at it, so that the two
are the adjustment to the same spread (`alpha_post_c`, `z_c`). On the headline cells
(USD levels, two lagged differences, 2020-04-20 kept, at each frequency) three bootstrap
checks, each read with `config.BLOCK` as the mean block length and with independent
resampling beside it (D-038): the studentised bootstrap of `z` (`boot_p`), the interval of
the difference, and the bootstrap of the likelihood-ratio test of `alpha_post = 0`
(`lr_boot_p`). The daily cell is the headline of the thesis and the weekly one is reported
beside it (the post-break weekly sample is 29 rows, and its orders that leave too little to estimate on carry the `thin` flag).

The p-values of the other cells are asymptotic and the rows are not corrected for the
number tried: every specification is reported, none is picked.

**Both currencies** (THS-53). Every cell and every specification runs again with Shanghai in
yuan (`johansen.series_of`), on the same rows, and the rows carry `currency`. The USD system is
the thesis's and the CNY one is a robustness arm: its headline cell has its own bootstrap, but
it never replaces the USD one. Brent is normalised to one and `alpha_SC` is the adjustment of
the Shanghai equation, so `z` is a ratio and does not depend on the units of the price; a
`beta` and an `alpha` are in the units of their currency.
"""

from __future__ import annotations

import numpy as np
import polars as pl
from scipy.stats import norm

import config
from core_lib import cointegration, vecm_tests
from src.cointegration import johansen, prewar, split_sample, vecm
from src.common import outputs

SC = johansen.SERIES.index("sc_usd")  #: Shanghai's position, in either currency.
LEVEL = 0.05
Z_CRITICAL = float(norm.ppf(1 - LEVEL))
IID_BLOCK = 1
FREQUENCIES = {"Daily": "daily", "Weekly": "weekly"}


def estimate(y: np.ndarray, k: int) -> dict:
    """One cell's model at rank one: the Johansen `beta`, and the fit at it."""
    beta = vecm_tests.reduced_rank_beta(y, k)
    return {"beta": beta, **vecm_tests.ecm_given_beta(y, k, beta)}


def rows_for(
    frequency: str,
    window: str,
    calendar: str,
    frame: pl.DataFrame,
    currency: str = "USD",
) -> list[dict]:
    """T15 rows for one cell: one per specification and series."""
    cell = split_sample.cell_columns(frequency, window, calendar, frame, currency)
    rows = []
    for transform, y, k, pick in split_sample.specifications(window, frame, currency):
        fit = estimate(y, k)
        trace = cointegration.johansen_trace(y, k)
        rank = cointegration.rank_from_trace(
            trace["trace"], trace["trace_cv"][:, cointegration.CV_5]
        )
        lo, hi = vecm_tests.half_life_interval(fit["rho"], fit["rho_se"])
        for i, series in enumerate(johansen.series_of(currency)):
            lr = cointegration.lr_weak_exogeneity(y, k, i)
            rows.append(
                {
                    **cell,
                    "transform": split_sample.label(transform, currency),
                    "k_ar_diff": k,
                    "nobs": fit["nobs"],
                    "t_eff": fit["t_eff"],
                    "johansen_rank": rank,
                    "series": vecm.LABELS[series],
                    "alpha": float(fit["alpha"][i]),
                    "alpha_se": float(fit["alpha_se"][i]),
                    "alpha_t": float(fit["alpha_t"][i]),
                    "alpha_p": float(fit["alpha_p"][i]),
                    "lr": lr["lr"],
                    "lr_p": lr["p"],
                    "beta": float(fit["beta"][i]),
                    "rho": fit["rho"],
                    "rho_se": fit["rho_se"],
                    "half_life": vecm_tests.half_life(fit["rho"]),
                    "half_life_lo": lo,
                    "half_life_hi": hi,
                    "sic_selected": pick["sic_selected"],
                    "aic_selected": pick["aic_selected"],
                    "thin": split_sample.is_thin(k, fit["t_eff"]),
                    "headline": transform == johansen.HEADLINE_TRANSFORM
                    and k == johansen.HEADLINE_LAGS,
                }
            )
    return rows


def is_headline(transform: str, k: int, calendar: str) -> bool:
    return (
        transform == johansen.HEADLINE_TRANSFORM
        and k == johansen.HEADLINE_LAGS
        and calendar == split_sample.PRESERVED
    )


def z_row(
    frequency: str,
    calendar: str,
    transform: str,
    k: int,
    pre: np.ndarray,
    post: np.ndarray,
    currency: str = "USD",
) -> dict:
    """The T31 row of one specification: the asymptotic test, the common-beta arm and the
    likelihood-ratio test of `alpha_post = 0`."""
    a, b = estimate(pre, k), estimate(post, k)
    common = vecm_tests.ecm_given_beta(post, k, a["beta"])
    diff = a["alpha"][SC] - b["alpha"][SC]
    z = diff / np.hypot(a["alpha_se"][SC], b["alpha_se"][SC])
    diff_c = a["alpha"][SC] - common["alpha"][SC]
    z_c = diff_c / np.hypot(a["alpha_se"][SC], common["alpha_se"][SC])
    lr = cointegration.lr_weak_exogeneity(post, k, SC)
    return {
        "frequency": frequency,
        "currency": currency,
        "pre_calendar": calendar,
        "transform": split_sample.label(transform, currency),
        "k_ar_diff": k,
        "n_pre": a["nobs"],
        "n_post": b["nobs"],
        "alpha_pre": float(a["alpha"][SC]),
        "se_pre": float(a["alpha_se"][SC]),
        "alpha_post": float(b["alpha"][SC]),
        "se_post": float(b["alpha_se"][SC]),
        "diff": float(diff),
        "z": float(z),
        "p": float(norm.sf(z)),
        "reject": bool(z > Z_CRITICAL),
        "alpha_post_lr": lr["lr"],
        "alpha_post_lr_p": lr["p"],
        "beta_sc_pre": float(a["beta"][SC]),
        "beta_sc_post": float(b["beta"][SC]),
        "alpha_post_c": float(common["alpha"][SC]),
        "se_post_c": float(common["alpha_se"][SC]),
        "z_c": float(z_c),
        "p_c": float(norm.sf(z_c)),
        "reject_c": bool(z_c > Z_CRITICAL),
        "thin_post": split_sample.is_thin(k, len(post) - 1 - k),
        "descriptive": True,
        "headline": is_headline(transform, k, calendar),
    }


def bootstrap_columns(pre: np.ndarray, post: np.ndarray) -> dict:
    """The three bootstrap checks of a headline cell, at `config.BLOCK` and independent."""
    k = johansen.HEADLINE_LAGS
    out = {}
    for suffix, block in (("", config.BLOCK), ("_iid", IID_BLOCK)):
        z = vecm_tests.bootstrap_alpha_z(
            pre, post, k, SC, config.N_BOOT, block, config.SEED
        )
        lr = cointegration.bootstrap_lr_weak_exogeneity(
            post, k, SC, config.N_BOOT, block, config.SEED
        )
        out |= {
            f"boot_p{suffix}": z["p"],
            f"boot_diff_se{suffix}": z["diff_se"],
            f"boot_diff_lo{suffix}": z["diff_lo"],
            f"boot_diff_hi{suffix}": z["diff_hi"],
            f"boot_valid{suffix}": z["n_valid"],
            f"lr_boot_p{suffix}": lr["p"],
        }
    return out


def z_rows(panels: dict, with_bootstrap: bool = True) -> list[dict]:
    """T31 rows: every specification that the pre-war and post-break windows both estimate,
    in each currency."""
    rows = []
    for currency in split_sample.CURRENCIES:
        for frequency in FREQUENCIES:
            rows += currency_z_rows(panels, frequency, currency, with_bootstrap)
    return rows


def currency_z_rows(
    panels: dict, frequency: str, currency: str, with_bootstrap: bool
) -> list[dict]:
    """The T31 rows of one frequency and currency."""
    rows = []
    post_frame = split_sample.window_rows(
        panels, frequency, split_sample.POST, split_sample.PRESERVED
    )
    post = {
        (t, k): y
        for t, y, k, _ in split_sample.specifications(
            split_sample.POST, post_frame, currency
        )
    }
    for calendar in (split_sample.PRESERVED, split_sample.TRIMMED):
        frame = split_sample.window_rows(panels, frequency, split_sample.PRE, calendar)
        for t, y, k, _ in split_sample.specifications(
            split_sample.PRE, frame, currency
        ):
            if (t, k) not in post:
                continue
            row = z_row(frequency, calendar, t, k, y, post[t, k], currency)
            if with_bootstrap and row["headline"]:
                row |= bootstrap_columns(y, post[t, k])
            rows.append(row)
    return rows


def build(with_bootstrap: bool = True) -> tuple[pl.DataFrame, pl.DataFrame]:
    """T15 and T31 as frames."""
    panels = prewar.load_panels()
    t15 = []
    for currency in split_sample.CURRENCIES:
        for frequency, window, calendar in split_sample.cells():
            frame = split_sample.window_rows(panels, frequency, window, calendar)
            t15 += rows_for(frequency, window, calendar, frame, currency)
    t31 = z_rows(panels, with_bootstrap)
    return (
        pl.DataFrame(t15, infer_schema_length=None),
        pl.DataFrame(t31, infer_schema_length=None),
    )


def scalars(t15: pl.DataFrame, t31: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes about the headline test and the two windows, for each
    currency.

    The set of `currency_scalars` for USD under its own keys and for CNY under keys with `cny_`
    before the frequency (`head_z_cny_daily`, `head_rho_pre_cny_daily`).
    """
    out: dict[str, int | float] = {}
    for currency in split_sample.CURRENCIES:
        out |= currency_scalars(
            t15.filter(pl.col("currency") == currency),
            t31.filter(pl.col("currency") == currency),
            currency,
        )
    return out


def currency_scalars(
    t15: pl.DataFrame, t31: pl.DataFrame, currency: str
) -> dict[str, int | float]:
    """The numbers the prose quotes about the headline test and the two windows, in one currency.

    `head_<what>_<frequency>`, the frequency `daily` or `weekly`, on the headline cell:
    levels, two lagged differences, 2020-04-20 kept. From T31: the sample sizes `n_pre` and
    `n_post`, `alpha_pre`, `se_pre`, `alpha_post`, `se_post`, `diff`, `z`, `p` (the one-sided
    p-value of the normal), `boot_p` and `boot_p_iid`, the 90 per cent interval of the
    difference `boot_diff_lo` and `boot_diff_hi` (and `_iid`), `alpha_post_lr` and its
    `alpha_post_lr_p`, `alpha_post_boot_p` and `alpha_post_boot_p_iid`, and the common-`beta`
    arm `common_alpha_post`, `common_se_post`, `common_z`, `common_p`. From T15, on the
    Shanghai row of each window (`pre` or `post` in the key): `rho_<window>` and its `_se`,
    and `half_life_<window>` with `_lo` and `_hi` where the half-life is defined (a key is
    absent where it is not: the spread does not decay, or the interval is unbounded).
    `head_rejected_<frequency>` and `head_specs_<frequency>` count the specifications of T31
    that are not thin, and those among them with `z` above the 5 per cent critical value.
    """
    out: dict[str, int | float] = {}
    for row in t31.filter(pl.col("headline")).iter_rows(named=True):
        if row["pre_calendar"] != split_sample.PRESERVED:
            continue
        f = split_sample.frequency_tag(FREQUENCIES[row["frequency"]], currency)
        keys = {
            "n_pre": "n_pre",
            "n_post": "n_post",
            "alpha_pre": "alpha_pre",
            "se_pre": "se_pre",
            "alpha_post": "alpha_post",
            "se_post": "se_post",
            "diff": "diff",
            "z": "z",
            "p": "p",
            "boot_p": "boot_p",
            "boot_p_iid": "boot_p_iid",
            "boot_diff_lo": "boot_diff_lo",
            "boot_diff_hi": "boot_diff_hi",
            "boot_diff_lo_iid": "boot_diff_lo_iid",
            "boot_diff_hi_iid": "boot_diff_hi_iid",
            "alpha_post_lr": "alpha_post_lr",
            "alpha_post_lr_p": "alpha_post_lr_p",
            "lr_boot_p": "alpha_post_boot_p",
            "lr_boot_p_iid": "alpha_post_boot_p_iid",
            "alpha_post_c": "common_alpha_post",
            "se_post_c": "common_se_post",
            "z_c": "common_z",
            "p_c": "common_p",
        }
        for column, name in keys.items():
            out[f"head_{name}_{f}"] = row[column]
        solid = t31.filter(
            (pl.col("frequency") == row["frequency"]) & ~pl.col("thin_post")
        )
        out[f"head_specs_{f}"] = solid.height
        out[f"head_rejected_{f}"] = int(solid["reject"].sum())
    shanghai = vecm.LABELS[johansen.SHANGHAI[currency]]
    head = t15.filter(
        pl.col("headline")
        & (pl.col("calendar") == split_sample.PRESERVED)
        & (pl.col("series") == shanghai)
    )
    for row in head.iter_rows(named=True):
        tag = split_sample.tag(row["window"], row["frequency"], currency)
        when, f = tag.split("_", 1)
        out[f"head_rho_{when}_{f}"] = row["rho"]
        out[f"head_rho_se_{when}_{f}"] = row["rho_se"]
        for column, name in (
            ("half_life", "half_life"),
            ("half_life_lo", "half_life_lo"),
            ("half_life_hi", "half_life_hi"),
        ):
            if row[column] is not None:
                out[f"head_{name}_{when}_{f}"] = row[column]
    return out


def main() -> None:
    t15, t31 = build()
    outputs.write_table(15, "vecm_pre_post", t15)
    outputs.write_table(31, "headline_test", t31)
    outputs.update_numbers(scalars(t15, t31))


if __name__ == "__main__":
    main()
