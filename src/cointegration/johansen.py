"""Lag order and the Johansen trace test on the replication window, T7 and T8 (THS-34 / REP-02).

Gate 2 asks whether the thesis's pipeline, run on the Fanelli, Fontana and
Rotondi (FFR) weekly sample, finds one cointegrating relation among Brent,
Shanghai SC and WTI as they did: trace 35.5106 against a 5 per cent critical
value of 29.7976 at `r = 0`, and 10.0981 against 15.4948 at `r <= 1`. This stage
produces the two tables that answer that. It does not say whether the gate
passes; that judgement is the author's.

**The replication panel, kept apart.** The stage reads `panel_ffr_weekly`
(padded weekdays, an unbounded carry-forward, D-016) and nothing else, so no
number here describes the thesis's own panels. Series are taken in FFR's order,
Brent, SC in USD, WTI, so that the first column is the one a later stage
normalises on.

**Specification (D-034).** The headline is raw USD levels, an unrestricted
constant (`det_order=0`) and two lagged differences, which is FFR's equation
4.1 and the setting that reproduces their critical values. The replication target
says "VAR(2)", which read literally is one lagged difference; both are run. The
table is a grid and not a winner (section 7): two transforms (USD levels, and
logs, the form the unit-root tests of T6 used), two windows (the full 273 weeks,
and the 221 weeks before `config.FFR_TEST_START`, FFR's training sample, D-007)
and zero, one and two lagged differences, plus any order SIC or AIC picks in that
cell beyond those (AIC asks for six and seven on logs, so those are run too).

**T7** reports the four information criteria for every order from zero to
`MAXLAGS`, SIC primary and AIC beside it, with no floor on the pick: when SIC
chooses a VAR(1) the table says so. The criteria are computed on `n_criteria`
rows, not `nobs`, because every order is fitted on the rows left after the first
`MAXLAGS + 1`, so that the orders are comparable. It also reports the characteristic roots of
each levels VAR. On I(1) data about `N - r` roots sit at modulus 1 by
construction and a short sample estimates them just outside it, so the check
reports the three smallest moduli (a rank of one in three series means two common
trends, so two near one and a third clear of it) and how many roots lie inside
the unit circle (explosive); it does not demand that every root be well clear of 1.

**T8** is the trace test at every rank for every cell of the grid, with the
Reinsel and Ahn correction beside the raw statistic under both readings of its
lag count (`reinsel_ahn_factor`). The raw statistic and rank are the
pre-registered ones; the corrected columns never replace them. The FFR values sit
on the headline rows.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl

import config
from core_lib import cointegration
from src.common import outputs

PANEL = "panel_ffr_weekly.parquet"

#: FFR's order: Brent, SC in USD, WTI.
SERIES = ("brent", "sc_usd", "wti")

#: Shanghai's column by currency. The CNY system is the same three prices with SC in yuan.
SHANGHAI = {"USD": "sc_usd", "CNY": "sc_cny"}


def series_of(currency: str = "USD") -> tuple[str, str, str]:
    """The three columns of the system, in `SERIES` order, with Shanghai in `currency`."""
    return ("brent", SHANGHAI[currency], "wti")


FULL, TRAINING = "Full", "Training"
WINDOWS = (FULL, TRAINING)

LEVELS, LOGS = "USD levels", "Log levels"
TRANSFORMS = {LEVELS: lambda y: y, LOGS: np.log}

#: The largest number of lagged differences T7 compares.
MAXLAGS = 8

#: The orders T8 always runs: a VAR(1), a VAR(2) and a VAR(3). Each cell also runs
#: the orders SIC and AIC pick in it (`orders`), so the rank is never reported only
#: at orders the criteria did not choose.
LAGS = (0, 1, 2)

#: The headline cell of T8, apart from the window: FFR's equation 4.1.
HEADLINE_TRANSFORM, HEADLINE_LAGS = LEVELS, 2

NULLS = ("r = 0", "r <= 1", "r <= 2")

#: The statistics T8 reports, by column suffix, and how many lags the
#: Reinsel-Ahn factor takes beyond `k_ar_diff`: none for the raw statistic (the
#: pre-registered one), one for the levels-VAR order (knowledge base B3, `_ra`)
#: and none for the number of lagged differences (Hansen and Rahbek, `_ra_hr`).
VARIANTS = {"": None, "_ra": 1, "_ra_hr": 0}

#: Published trace statistics and 5 per cent critical values, FFR Table 3, one
#: per null in `NULLS`.
FFR_TRACE = (35.5106, 10.0981, 0.8131)
FFR_CV5 = (29.7976, 15.4948, 3.8415)


def window_rows(frame: pl.DataFrame, window: str) -> pl.DataFrame:
    """The rows of `frame` in one window; the training window ends before the test sample."""
    if window == FULL:
        return frame
    return frame.filter(pl.col("date") < dt.date.fromisoformat(config.FFR_TEST_START))


def lag_rows(transform: str, window: str, y: np.ndarray) -> list[dict]:
    """T7 rows for one transform and window: every order's criteria and roots."""
    picks = cointegration.select_lag(y, MAXLAGS)
    rows = []
    for k in picks["k_ar_diff"]:
        roots = cointegration.var_roots(y, k)
        rows.append(
            {
                "transform": transform,
                "window": window,
                "k_ar_diff": k,
                "var_order": k + 1,
                "nobs": len(y),
                "n_criteria": len(y) - MAXLAGS - 1,
                "sic": picks["bic"][k],
                "aic": picks["aic"][k],
                "hqic": picks["hqic"][k],
                "fpe": picks["fpe"][k],
                "sic_selected": picks["selected"]["bic"] == k,
                "aic_selected": picks["selected"]["aic"] == k,
                "min_root": float(roots[0]),
                "second_root": float(roots[1]),
                "third_root": float(roots[2]),
                "roots_inside": int((roots < 1).sum()),
            }
        )
    return rows


def trace_rows(
    transform: str, window: str, y: np.ndarray, orders: tuple[int, ...] = LAGS
) -> list[dict]:
    """T8 rows for one transform and window: the trace test at every rank, for each order in `orders`."""
    n = y.shape[1]
    rows = []
    for k in orders:
        t = cointegration.johansen_trace(y, k)
        cv = t["trace_cv"][:, cointegration.CV_5]
        stats = {
            suffix: t["trace"]
            * (
                1.0
                if extra is None
                else cointegration.reinsel_ahn_factor(t["nobs"], n, k + extra)
            )
            for suffix, extra in VARIANTS.items()
        }
        ranks = {
            f"rank{suffix}": cointegration.rank_from_trace(stat, cv)
            for suffix, stat in stats.items()
        }
        headline = transform == HEADLINE_TRANSFORM and k == HEADLINE_LAGS
        for i, null in enumerate(NULLS):
            columns = {}
            for suffix, stat in stats.items():
                columns[f"trace{suffix}"] = float(stat[i])
                columns[f"reject{suffix}"] = bool(stat[i] > cv[i])
            rows.append(
                {
                    "transform": transform,
                    "window": window,
                    "k_ar_diff": k,
                    "nobs": t["nobs"],
                    "t_eff": t["t_eff"],
                    "null": null,
                    "cv5": float(cv[i]),
                    **columns,
                    "max_eig": float(t["max_eig"][i]),
                    "max_eig_cv5": float(t["max_eig_cv"][i, cointegration.CV_5]),
                    **ranks,
                    "headline": headline,
                    "ffr_trace": FFR_TRACE[i] if headline else None,
                    "ffr_cv5": FFR_CV5[i] if headline else None,
                }
            )
    return rows


def orders(cell_lags: list[dict]) -> tuple[int, ...]:
    """The lag orders a cell runs: `LAGS`, and any order SIC or AIC picks in it."""
    picked = {
        r["k_ar_diff"] for r in cell_lags if r["sic_selected"] or r["aic_selected"]
    }
    return tuple(sorted({*LAGS, *picked}))


def build() -> tuple[pl.DataFrame, pl.DataFrame]:
    """T7 and T8 as frames."""
    panel = pl.read_parquet(config.DATA_PROCESSED / PANEL).sort("date")
    lags, traces = [], []
    for transform, apply in TRANSFORMS.items():
        for window in WINDOWS:
            y = apply(window_rows(panel, window).select(SERIES).to_numpy())
            cell_lags = lag_rows(transform, window, y)
            lags += cell_lags
            traces += trace_rows(transform, window, y, orders(cell_lags))
    return (
        pl.DataFrame(lags, infer_schema_length=None),
        pl.DataFrame(traces, infer_schema_length=None),
    )


def one(table: pl.DataFrame, **equals) -> dict:
    """The one row where each named column equals its value; polars raises unless
    exactly one row matches, so a filter that lost a key cannot go unnoticed."""
    return table.row(
        by_predicate=pl.all_horizontal([pl.col(c) == v for c, v in equals.items()]),
        named=True,
    )


def scalars(
    lag_table: pl.DataFrame, trace_table: pl.DataFrame
) -> dict[str, int | float]:
    """The numbers the prose quotes. Window is in the key (`full`, `train`); the
    headline cell is USD levels with two lagged differences, and the SIC and AIC
    picks are the USD-levels ones. The two spec counts are over the whole grid:
    how many cells of each transform give rank one on the raw statistic.
    """
    out: dict[str, int | float] = {}
    headline = {"transform": HEADLINE_TRANSFORM, "k_ar_diff": HEADLINE_LAGS}
    for window, tag in ((FULL, "full"), (TRAINING, "train")):
        top = one(trace_table, window=window, null=NULLS[0], **headline)
        second = one(trace_table, window=window, null=NULLS[1], **headline)
        roots = one(lag_table, window=window, **headline)
        picks = {
            criterion: one(
                lag_table,
                transform=LEVELS,
                window=window,
                **{f"{criterion}_selected": True},
            )["k_ar_diff"]
            for criterion in ("sic", "aic")
        }
        out |= {
            f"jo_n_{tag}": top["nobs"],
            f"jo_sic_k_{tag}": picks["sic"],
            f"jo_aic_k_{tag}": picks["aic"],
            f"jo_trace_r0_{tag}": top["trace"],
            f"jo_trace_r1_{tag}": second["trace"],
            f"jo_trace_ra_r0_{tag}": top["trace_ra"],
            f"jo_trace_ra_r1_{tag}": second["trace_ra"],
            f"jo_rank_{tag}": top["rank"],
            f"jo_rank_ra_{tag}": top["rank_ra"],
            f"jo_rank_ra_hr_{tag}": top["rank_ra_hr"],
            f"jo_min_root_{tag}": roots["min_root"],
            f"jo_second_root_{tag}": roots["second_root"],
            f"jo_third_root_{tag}": roots["third_root"],
            f"jo_roots_inside_{tag}": roots["roots_inside"],
            # The critical value does not depend on the window, so both agree.
            "jo_cv5_r0": top["cv5"],
            "jo_cv5_r1": second["cv5"],
        }
    out |= {"jo_ffr_trace_r0": FFR_TRACE[0], "jo_ffr_trace_r1": FFR_TRACE[1]}
    first = trace_table.filter(pl.col("null") == NULLS[0])
    for transform, tag in ((LEVELS, "levels"), (LOGS, "logs")):
        cells = first.filter(pl.col("transform") == transform)
        out[f"jo_{tag}_specs"] = cells.height
        out[f"jo_{tag}_rank1"] = cells.filter(pl.col("rank") == 1).height
    return out


def main() -> None:
    lag_table, trace_table = build()
    outputs.write_table(7, "lag_selection", lag_table)
    outputs.write_table(8, "johansen", trace_table)
    outputs.update_numbers(scalars(lag_table, trace_table))


if __name__ == "__main__":
    main()
