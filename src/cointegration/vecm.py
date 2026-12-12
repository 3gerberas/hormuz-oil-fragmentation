"""The error-correction model on the replication window, T9 (THS-35 / REP-03).

Gate 2 asks whether the thesis's pipeline reproduces the adjustment coefficients
of Fanelli, Fontana and Rotondi (FFR): Shanghai SC adjusts to the long-run
relation (alpha 0.419, standard error 0.121), Brent and WTI do not (0.059 and
0.063, standard errors 0.151 and 0.149), and the spread is
`Brent - 0.6982 SC - 0.3402 WTI + 0.4322`. This stage estimates the model and
tests weak exogeneity of each series, and reports both beside the published
values. It does not say whether the gate passes; that is the author's call.

**Same cells as the rank stage, one relation imposed.** The panel, the two
windows, the two transforms, the headline and the lag orders are `src.cointegration.johansen`'s
(D-034): zero, one and two lagged differences and any order SIC or AIC picks in
the cell (`johansen.orders`), so every cell where the trace test finds one
relation is estimated, and so are the others. Rank one is imposed in every cell,
as FFR do, whatever the trace test says there; `johansen_rank` carries what it
does say, so a cell where the relation is not supported shows it beside its
coefficients. The grid was first run at one and two lagged differences only and
was extended after review (D-035, Errata).

**What is reported, for each series in each cell.** `alpha` with its standard
error (conditional on `beta`, as in the package), `t` and `p`; the likelihood-ratio
test that `alpha` is zero (`lr`, `lr_p`), which is the form `PROPOSAL.md` §10
pre-registers and the one that does not rest on a standard error conditional on
`beta`; `beta` normalised on Brent, with its asymptotic
standard error; `sum_beta`; and the spread constant. The two tests of `alpha = 0`
are asymptotically the same, and both are shown.

**The spread constant is not estimated.** With the constant outside the
cointegrating relation the level of `beta'X` is undefined, so the constant that
centres the spread is a convention here: minus its mean over the window. FFR's
0.4322 is shown beside it, not compared with it, and nothing in the gate depends
on it.

The published values sit on the headline rows only (USD levels, two lagged
differences, each window), in the same columns as ours.
"""

from __future__ import annotations

import numpy as np
import polars as pl
from scipy.stats import chi2

import config
from core_lib import cointegration
from src.cointegration import johansen
from src.common import outputs

LABELS = {
    "brent": "Brent",
    "sc_usd": "Shanghai SC, USD",
    "sc_cny": "Shanghai SC, CNY",
    "wti": "WTI",
}

#: FFR's equation 4.1 and 4.2, in `johansen.SERIES` order: Brent, SC, WTI.
FFR_ALPHA = (0.059, 0.419, 0.063)
FFR_ALPHA_SE = (0.151, 0.121, 0.149)
FFR_BETA = (1.0, -0.6982, -0.3402)
FFR_CONSTANT = 0.4322

#: Gate 2 (`PROPOSAL.md` §7, Stage A): alpha_SC significant at 5 per cent and
#: within two standard errors of the published 0.419.
GATE_BAND = (
    FFR_ALPHA[1] - 2 * FFR_ALPHA_SE[1],
    FFR_ALPHA[1] + 2 * FFR_ALPHA_SE[1],
)
LEVEL = 0.05


def estimates(y: np.ndarray, k: int) -> list[dict]:
    """One dict per series for one cell: the error-correction estimates at rank one.

    `johansen_rank` is what the trace test says in the cell, carried beside the
    coefficients because rank one is imposed whatever it says. `spread_constant`
    is the convention of the module docstring.
    """
    fit = cointegration.vecm_rank_one(y, k)
    trace = cointegration.johansen_trace(y, k)
    rank = cointegration.rank_from_trace(
        trace["trace"], trace["trace_cv"][:, cointegration.CV_5]
    )
    constant = -float((y @ fit["beta"]).mean())
    rows = []
    for i, column in enumerate(johansen.SERIES):
        lr = cointegration.lr_weak_exogeneity(y, k, i)
        rows.append(
            {
                "k_ar_diff": k,
                "nobs": fit["nobs"],
                "t_eff": fit["t_eff"],
                "johansen_rank": rank,
                "series": LABELS[column],
                "alpha": float(fit["alpha"][i]),
                "alpha_se": float(fit["alpha_se"][i]),
                "alpha_t": float(fit["alpha_t"][i]),
                "alpha_p": float(fit["alpha_p"][i]),
                "lr": lr["lr"],
                "lr_p": lr["p"],
                "beta": float(fit["beta"][i]),
                "beta_se": float(fit["beta_se"][i]),
                "sum_beta": float(fit["beta"].sum()),
                "spread_constant": constant,
            }
        )
    return rows


def rows_for(transform: str, window: str, y: np.ndarray, k: int) -> list[dict]:
    """T9 rows for one cell: one per series, with the published values on the headline."""
    headline = transform == johansen.HEADLINE_TRANSFORM and k == johansen.HEADLINE_LAGS
    rows = []
    for i, row in enumerate(estimates(y, k)):
        rows.append(
            {
                "transform": transform,
                "window": window,
                **row,
                "headline": headline,
                "ffr_alpha": FFR_ALPHA[i] if headline else None,
                "ffr_alpha_se": FFR_ALPHA_SE[i] if headline else None,
                "ffr_beta": FFR_BETA[i] if headline else None,
                "ffr_sum_beta": sum(FFR_BETA) if headline else None,
                "ffr_constant": FFR_CONSTANT if headline else None,
            }
        )
    return rows


def build() -> pl.DataFrame:
    """T9 as a frame."""
    panel = pl.read_parquet(config.DATA_PROCESSED / johansen.PANEL).sort("date")
    rows = []
    for transform, apply in johansen.TRANSFORMS.items():
        for window in johansen.WINDOWS:
            y = apply(
                johansen.window_rows(panel, window).select(johansen.SERIES).to_numpy()
            )
            for k in johansen.orders(johansen.lag_rows(transform, window, y)):
                rows += rows_for(transform, window, y, k)
    return pl.DataFrame(rows, infer_schema_length=None)


def cells_of(table: pl.DataFrame, transform: str) -> list[dict]:
    """One dict per cell of `transform`, mapping each series' label to its row."""
    part = table.filter(pl.col("transform") == transform)
    return [
        {r["series"]: r for r in cell.iter_rows(named=True)}
        for _, cell in part.group_by(["window", "k_ar_diff"])
    ]


def shanghai_adjusts(cell: dict) -> bool:
    """Whether alpha for Shanghai is significant at 5 per cent, on the t-test."""
    return cell[LABELS["sc_usd"]]["alpha_p"] < LEVEL


def others_do_not(cell: dict) -> bool:
    """Whether neither Brent's nor WTI's alpha is significant at 5 per cent."""
    return all(cell[LABELS[c]]["alpha_p"] >= LEVEL for c in ("brent", "wti"))


def gate_cells(table: pl.DataFrame) -> tuple[int, int]:
    """USD-levels cells in which Gate 2's two adjustment criteria hold, on the t-test.

    The band is in the units of the replication, dollar prices, so the logarithm
    cells are not counted here. Returns `(sc, others)`: the cells where alpha_SC is
    significant at 5 per cent and inside `GATE_BAND`, and the cells where neither
    Brent's nor WTI's alpha is significant at 5 per cent.
    """
    cells = cells_of(table, johansen.LEVELS)
    sc = sum(
        shanghai_adjusts(c)
        and GATE_BAND[0] <= c[LABELS["sc_usd"]]["alpha"] <= GATE_BAND[1]
        for c in cells
    )
    return sc, sum(others_do_not(c) for c in cells)


def log_cells(table: pl.DataFrame) -> tuple[int, int, int]:
    """The logarithm cells, and in how many Shanghai adjusts and the others do not.

    No band is applied: it is in dollars. Returns `(cells, sc, others)`.
    """
    cells = cells_of(table, johansen.LOGS)
    return (
        len(cells),
        sum(shanghai_adjusts(c) for c in cells),
        sum(others_do_not(c) for c in cells),
    )


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes. Window is in the key (`full`, `train`); the
    cell is the headline one, USD levels with two lagged differences. The LR
    statistic of each series is compared with `vecm_lr_cv5`, the 5 per cent
    chi-squared value with one degree of freedom. `vecm_sc_cells` and
    `vecm_others_cells` count USD-levels cells (`vecm_levels_specs` of them);
    `vecm_logs_sc_cells` and `vecm_logs_others_cells` count logarithm cells
    (`vecm_logs_specs` of them) with no band, which is in dollars."""
    out: dict[str, int | float] = {
        "vecm_specs": table.select("transform", "window", "k_ar_diff").unique().height,
        "vecm_levels_specs": table.filter(pl.col("transform") == johansen.LEVELS)
        .select("window", "k_ar_diff")
        .unique()
        .height,
        "vecm_lr_cv5": float(chi2.isf(LEVEL, 1)),
        "vecm_gate_alpha_lo": GATE_BAND[0],
        "vecm_gate_alpha_hi": GATE_BAND[1],
        **dict(
            zip(
                ("vecm_ffr_alpha_brent", "vecm_ffr_alpha_sc", "vecm_ffr_alpha_wti"),
                FFR_ALPHA,
            )
        ),
        **dict(
            zip(
                ("vecm_ffr_se_brent", "vecm_ffr_se_sc", "vecm_ffr_se_wti"), FFR_ALPHA_SE
            )
        ),
        "vecm_ffr_beta_sc": FFR_BETA[1],
        "vecm_ffr_beta_wti": FFR_BETA[2],
        "vecm_ffr_sum_beta": sum(FFR_BETA),
        "vecm_ffr_constant": FFR_CONSTANT,
    }
    out["vecm_sc_cells"], out["vecm_others_cells"] = gate_cells(table)
    (
        out["vecm_logs_specs"],
        out["vecm_logs_sc_cells"],
        out["vecm_logs_others_cells"],
    ) = log_cells(table)
    for window, tag in ((johansen.FULL, "full"), (johansen.TRAINING, "train")):
        rows = {
            short: johansen.one(
                table,
                transform=johansen.HEADLINE_TRANSFORM,
                window=window,
                k_ar_diff=johansen.HEADLINE_LAGS,
                series=LABELS[column],
            )
            for column, short in (("brent", "brent"), ("sc_usd", "sc"), ("wti", "wti"))
        }
        for short, row in rows.items():
            out |= {
                f"vecm_alpha_{short}_{tag}": row["alpha"],
                f"vecm_se_{short}_{tag}": row["alpha_se"],
                f"vecm_lr_{short}_{tag}": row["lr"],
            }
        out |= {
            f"vecm_beta_sc_{tag}": rows["sc"]["beta"],
            f"vecm_beta_wti_{tag}": rows["wti"]["beta"],
            # Both are properties of the cell, the same on each of its rows.
            f"vecm_sum_beta_{tag}": rows["brent"]["sum_beta"],
            f"vecm_constant_{tag}": rows["brent"]["spread_constant"],
        }
    return out


def main() -> None:
    table = build()
    outputs.write_table(9, "vecm_replication", table)
    outputs.update_numbers(scalars(table))


if __name__ == "__main__":
    main()
