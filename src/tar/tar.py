"""The pre-war band threshold model, T17 (THS-48 / CORE-01).

    uv run -m src.run_all --stage tar

Did the Brent--Shanghai--WTI spread, before the war, behave as a random walk inside a band of
inaction and revert outside it (Fattouh 2010; Balke and Fomby 1997)? The pre-war window is
`config.START` to `config.PREWAR_END`, and the series is the pre-war spread of `src.common.spread`:
Brent less its static relation on Shanghai and WTI, in dollars per barrel, so the estimated
threshold is in $/bbl and is set beside the mean Brent price of the window as a percentage.

**Fattouh's four steps, for every cell and delay.** (1) The unit-root tests of the pre-registered rule
on the spread. (2) The linearity test of the band model. (3) The unit-root statistics of the band
model, whose pair `t_in`, `t_out` is the partial unit root. (4) The Wald decomposition of what differs
between the regimes. The estimates and statistics are `core_lib.threshold`'s; this module applies
them to the thesis's cells and writes the table.

**Cells.** Frequency (daily, weekly) by calendar (the negative day of 20 April 2020 kept, and dropped)
by currency of Shanghai (USD, CNY): eight cells, all reported, as T12 does (D-016, D-043). The headline
is the USD cell that keeps the day, daily and weekly; the thesis-wide treatment of that day stays the
author's decision. The bootstrap interval for the threshold is drawn on the headline cells and, as a
sensitivity of the daily one (THS-53), on the other three daily cells (`BOOTSTRAPPED`); the three weekly
cells that are not the headline carry point estimates only.

**Delays.** Every delay is reported, not the one that fits best (`PROPOSAL.md` §10): 1 to 10 days on
daily data, two trading weeks, and 1 to 4 weeks on weekly data. The headline reading of the threshold is
**delay 1, fixed before any result was seen**, because the gate is then the lagged level and no delay
is assumed; the others stand beside it. A table over delays says how many rows each fit used, because a
delay longer than the lag count drops a row.

**Lags** are chosen by the Akaike criterion, as pre-registered, once for each cell on the linear model
(`threshold.select_lag`), with the Schwarz choice beside it, and are the same at every delay.

**The thresholds are from a grid.** The point estimates and the bootstrap use the same grid of
`GRID` quantiles of the switching variable between the 10th and 90th percentile (the pre-registered
trimming), so that the observed statistic and the bootstrap statistics are the same function. The
unrestricted two-threshold fit, a descriptive reading beside the symmetric one, uses a coarser grid.
"""

from __future__ import annotations

import math

import numpy as np
import polars as pl

import config
from core_lib import integration, threshold
from src.cointegration import prewar, reconcile
from src.common import outputs, spread, style
from src.tar import figure, inference

DAILY, WEEKLY = reconcile.DAILY, reconcile.WEEKLY
FREQUENCIES = reconcile.FACTORS["frequency"]
CALENDARS = (reconcile.PRESERVED, reconcile.TRIMMED)
CURRENCIES = ("USD", "CNY")
SHANGHAI = {"USD": "sc_usd", "CNY": "sc_cny"}
#: Delays reported, in periods of each frequency: two trading weeks of days, four weeks of weeks.
DELAYS = {DAILY: range(1, 11), WEEKLY: range(1, 5)}
#: The most lagged changes the Akaike and Schwarz criteria may choose.
KMAX = {DAILY: 10, WEEKLY: 4}
#: The delay of the headline reading, fixed in advance.
HEADLINE_M = 1
#: The cells that carry the bootstrap, in the order that gives each its seed index. The first two are
#: the headline cells (USD, the negative day kept) and keep the indices 0 and 1 they have always had,
#: so their rows do not change; the other three are daily sensitivities of the daily headline.
BOOTSTRAPPED = (
    (DAILY, reconcile.PRESERVED, "USD"),
    (WEEKLY, reconcile.PRESERVED, "USD"),
    (DAILY, reconcile.TRIMMED, "USD"),
    (DAILY, reconcile.PRESERVED, "CNY"),
    (DAILY, reconcile.TRIMMED, "CNY"),
)
#: The pre-registered trimming, 10/90.
TRIM = 0.10
#: Quantiles of the switching variable tried as thresholds, for the point estimate and the bootstrap.
GRID = 100
#: The coarser grid for pairs of thresholds in the unrestricted fit.
UNRESTRICTED_GRID = 30
#: How near the trimming bound the inside share may be, in share of the rows, to count as pinned at it.
BOUND_TOL = 0.02
#: What a published key is called and which column of the headline row it is read from.
KEYS = {
    "lam": "lam",
    "lam_pct": "lam_pct",
    "lo": "lam_lo",
    "hi": "lam_hi",
    "lo_block": "lam_lo_block",
    "hi_block": "lam_hi_block",
    "dropped": "lam_dropped",
    "n_low": "n_low",
    "n_in": "n_in",
    "n_high": "n_high",
    "nobs": "nobs",
    "k": "k",
    "rho_in": "rho_in",
    "rho_out": "rho_out",
    "t_in": "t_in",
    "t_out": "t_out",
    "p_sup_wald": "p_sup_wald",
    "p_r2": "p_r2",
    "p_t_in": "p_t_in",
    "p_t_out": "p_t_out",
}
#: The level at which a bootstrap p-value of the table is counted as rejecting.
SIGNIFICANCE = 0.05
#: Significant digits a float of T17 keeps, so that a rebuild does not change its last bit.
DIGITS = 12


def cell_spread(frame: pl.DataFrame, currency: str) -> np.ndarray:
    """The pre-war spread of a cell, in dollars per barrel: Brent less its static relation on
    Shanghai (in `currency`) and WTI, fitted on the cell's own rows."""
    column = SHANGHAI[currency]
    return spread.values(frame, column, spread.fit(frame, column))


def half_life(rho: float) -> float | None:
    """The periods a gap takes to halve at a slope of `rho` on the level, `ln 0.5 / ln (1 + rho)`;
    none when the series does not revert (`rho` is zero or above) or overshoots (`rho` is -1 or below)."""
    return math.log(0.5) / math.log(1 + rho) if -1 < rho < 0 else None


def step_one(z: np.ndarray) -> dict:
    """Fattouh's first step: the four tests of the pre-registered rule on the spread, the lag of ADF
    and DF-GLS by the Schwarz criterion, and the verdict."""
    tests = integration.unit_root_tests(z, trend="c", method="bic", zivot_andrews=False)
    p = {name: tests[f"{name}_p"] for name in ("adf", "pp", "dfgls", "kpss")}
    return {f"{name}_p": value for name, value in p.items()} | {
        "ur_verdict": integration.verdict(**{f"{n}_p": v for n, v in p.items()})
    }


def cell_rows(
    frequency: str, calendar: str, currency: str, frame: pl.DataFrame
) -> list[dict]:
    """The T17 rows of one cell, one for each delay: the unit-root verdict, the lag choice, the
    symmetric band at the threshold that fits best, its statistics and the unrestricted fit."""
    cell = {
        "frequency": frequency,
        "calendar": calendar,
        "currency": currency,
        "headline_cell": calendar == reconcile.PRESERVED and currency == "USD",
        "mean_brent": float(frame["brent"].mean()),
    }
    return spread_rows(cell_spread(frame, currency), frequency, cell)


def spread_rows(z: np.ndarray, frequency: str, cell: dict) -> list[dict]:
    """The rows of one series, one for each delay: the unit-root verdict, the lag choice, the
    symmetric band at the threshold that fits best, its statistics and the unrestricted fit.

    `cell` names the series (frequency, calendar, currency, whether it is a headline cell) and
    holds `mean_brent`, the price the threshold is set beside as a percentage. The series is the
    caller's, so the same rows serve the pre-war window and the post-break one."""
    price = cell["mean_brent"]
    lags = threshold.select_lag(z, KMAX[frequency])
    cell = {**cell, **step_one(z), "k": lags["aic"], "k_bic": lags["bic"]}
    rows = []
    for m in DELAYS[frequency]:
        seen = threshold.statistics(z, lags["aic"], m, TRIM, GRID)
        fit = seen["fit"]
        share = fit["n_in"] / fit["nobs"]
        free = threshold.unrestricted(z, lags["aic"], m, TRIM, UNRESTRICTED_GRID)
        rows.append(
            {
                **cell,
                "m": m,
                "headline_m": m == HEADLINE_M,
                "nobs": fit["nobs"],
                "lam": fit["lam"],
                "lam_pct": 100 * fit["lam"] / price,
                "width": 2 * fit["lam"],
                "n_low": fit["n_low"],
                "n_in": fit["n_in"],
                "n_high": fit["n_high"],
                "share_in": share,
                "at_bound": share <= TRIM + BOUND_TOL or share >= 1 - TRIM - BOUND_TOL,
                "rho_in": fit["rho_in"],
                "rho_out": fit["rho_out"],
                "se_rho_in": float(fit["se"][3]),
                "se_rho_out": float(fit["se"][4]),
                "t_in": fit["t_in"],
                "t_out": fit["t_out"],
                "half_life_out": half_life(fit["rho_out"]),
                "sup_wald": seen["sup_wald"],
                "r2": seen["r2"],
                "wald_level": seen["wald"]["level"],
                "wald_lags": seen["wald"]["lags"],
                "wald_intercept": seen["wald"]["intercept"],
                "lam1": free["lam1"],
                "lam2": free["lam2"],
                "width_unrestricted": free["width"],
            }
        )
    return rows


def build(
    panels: dict[tuple[str, str], pl.DataFrame],
    reps: int = config.N_BOOT,
    workers: int | None = None,
) -> pl.DataFrame:
    """T17: the point estimates of every cell and delay, and on the `BOOTSTRAPPED` cells the bootstrap
    p-values and intervals from `reps` draws of each kind on `workers` processes. With no draws,
    the point estimates alone."""
    rows = []
    for frequency in FREQUENCIES:
        for calendar in CALENDARS:
            frame = prewar.window_rows(panels, frequency, calendar)
            for currency in CURRENCIES:
                cell = cell_rows(frequency, calendar, currency, frame)
                spec = (frequency, calendar, currency)
                if reps and spec in BOOTSTRAPPED:
                    drawn = inference.run(
                        cell_spread(frame, currency),
                        cell[0]["k"],
                        DELAYS[frequency],
                        BOOTSTRAPPED.index(spec),
                        reps,
                        workers,
                        TRIM,
                        GRID,
                        config.BLOCK,
                    )
                    cell = [{**row, **drawn[row["m"]]} for row in cell]
                rows += cell
    table = pl.DataFrame(rows, infer_schema_length=None)
    return table.with_columns(pl.col(pl.Float64).round_sig_figs(DIGITS))


def build_points(panels: dict[tuple[str, str], pl.DataFrame]) -> pl.DataFrame:
    """The point estimates of every cell and delay, without the bootstrap."""
    return build(panels, reps=0)


def sensitivity_tag(frequency: str, calendar: str, currency: str) -> str:
    """The key stem of a bootstrapped cell that is not a headline one: `daily_cny`,
    `daily_usd_trimmed`, `daily_cny_trimmed`."""
    stem = f"{frequency.lower()}_{currency.lower()}"
    return stem + ("_trimmed" if calendar == reconcile.TRIMMED else "")


def sensitivity_scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The threshold of each daily sensitivity cell at the headline delay with its intervals, read
    from `KEYS` as the headline is, with the range over the delays and the delays whose interval is
    unreliable. A sensitivity is read beside the headline, never instead of it."""
    out = {}
    for frequency, calendar, currency in BOOTSTRAPPED[2:]:
        tag = sensitivity_tag(frequency, calendar, currency)
        cell = table.filter(
            (pl.col("frequency") == frequency)
            & (pl.col("calendar") == calendar)
            & (pl.col("currency") == currency)
        )
        row = cell.filter(pl.col("headline_m")).row(0, named=True)
        out |= {f"tar_{tag}_{key}": row[column] for key, column in KEYS.items()}
        out[f"tar_{tag}_lam_min"] = cell["lam"].min()
        out[f"tar_{tag}_lam_max"] = cell["lam"].max()
        out[f"tar_{tag}_unreliable"] = int(cell["lam_unreliable"].sum())
    return out


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes about the pre-war threshold.

    `tar_daily_*` and `tar_weekly_*` are the headline cell (USD, the negative day kept) at the headline
    delay, `tar_headline_m`, read from `KEYS`; `_lam_min` and `_lam_max` are its threshold over the
    delays and `_delays` how many there are. `tar_cells` and `tar_rows` count the table, `tar_bound_specs`
    the specifications pinned at the trimming bound and `tar_unreliable_specs` the headline ones whose
    interval rests on more than 5 per cent dropped draws. The three daily sensitivity cells have their
    own keys (`sensitivity_scalars`), so that every count above stays a statement about the headline.
    """
    out = {
        "tar_cells": table.select("frequency", "calendar", "currency").unique().height,
        "tar_rows": table.height,
        "tar_headline_m": HEADLINE_M,
        "tar_bound_specs": int(table["at_bound"].sum()),
        "tar_unreliable_specs": int(
            table.filter(pl.col("headline_cell"))["lam_unreliable"].sum()
        ),
    }
    for frequency, tag in ((DAILY, "daily"), (WEEKLY, "weekly")):
        head = table.filter(
            pl.col("headline_cell") & (pl.col("frequency") == frequency)
        )
        row = head.filter(pl.col("headline_m")).row(0, named=True)
        out |= {f"tar_{tag}_{key}": row[column] for key, column in KEYS.items()}
        out[f"tar_{tag}_lam_min"] = head["lam"].min()
        out[f"tar_{tag}_lam_max"] = head["lam"].max()
        out[f"tar_{tag}_delays"] = head.height
        out[f"tar_{tag}_p_sup_wald_max"] = head["p_sup_wald"].max()
        out[f"tar_{tag}_t_out_sig"] = int((head["p_t_out"] < SIGNIFICANCE).sum())
        out[f"tar_{tag}_bound_headline"] = int(head["at_bound"].sum())
        out[f"tar_{tag}_dropped_max_pct"] = 100 * head["lam_dropped"].max()
        out[f"tar_{tag}_dropped_block_max_pct"] = 100 * head["lam_dropped_block"].max()
        out[f"tar_kmax_{tag}"] = KMAX[frequency]
    ambiguous = table.filter(pl.col("ur_verdict") == "ambiguous")
    daily = table.filter(pl.col("headline_cell") & (pl.col("frequency") == DAILY))
    out |= {
        "tar_ambiguous_cells": ambiguous.select("frequency", "calendar", "currency")
        .unique()
        .height,
        "tar_mean_brent": daily["mean_brent"][0],
        "tar_grid": GRID,
        "tar_reps": config.N_BOOT,
        "tar_block": config.BLOCK,
        "tar_unreliable_pct": 100 * inference.UNRELIABLE,
        "tar_runaway": inference.RUNAWAY,
    }
    return out | sensitivity_scalars(table)


def headline_series(panels: dict[tuple[str, str], pl.DataFrame]) -> dict:
    """The dates and the pre-war spread of the headline cell, USD with the negative day kept, for
    each frequency: what F6 draws the thresholds on."""
    out = {}
    for frequency in FREQUENCIES:
        frame = prewar.window_rows(panels, frequency, reconcile.PRESERVED)
        out[frequency] = (frame["date"].to_list(), cell_spread(frame, "USD"))
    return out


def main() -> None:
    style.apply()
    panels = prewar.load_panels()
    table = build(panels)
    outputs.write_table(17, "tar_prewar", table)
    outputs.update_numbers(scalars(table))
    outputs.write_figure(
        6, "threshold_prewar", figure.figure_thresholds(table, headline_series(panels))
    )


if __name__ == "__main__":
    main()
