"""Two checks on the premises of the closure analysis: T28 and T29 (THS-44 audit follow-up).

The review of the break-detection chapters asked two things that `src.breaks.closure` takes for granted.

**T28: is the spread stationary?** Bai and Perron's theory, and the reading of a shift in the spread's mean
as the pre-war relation failing, both need the spread to be stationary about a shifting mean. The thesis
assumed it. The pre-war spread is the residual of a regression of integrated prices, so it is tested the
way such a residual is, by Engle and Granger's test and by Phillips and Ouliaris's `Zt` (`arch`), whose
critical values allow for the coefficients having been estimated; the unit-root rule of `PROPOSAL.md` §10
does not apply to a residual and is not used. The lag of Engle and Granger's test is chosen by the Schwarz
criterion, with the Akaike criterion alongside (`eg_lags_aic` and the statistic at it), as section 7 asks of every
lag order; Phillips and Ouliaris's test takes no lag. The window is the pre-war rows of each of the 8 cells, and
**the tests allow no break**: the mean of the spread moves several times in it (T12), which lowers their
power, so a failure to reject would be weak and a rejection is the stronger result. The tests are
descriptive; no pre-registered rule changes.

**T29: is the shift a roll artefact?** The SC series is the unadjusted nearest contract (`ARCHITECTURE.md` invariant 4), so every roll adds the gap between the two contracts to the level, and the roll of 2 March, the date
of the closure, is one of them. The gaps of SC are measurable, being the two contracts' prices on the last
day both are quoted (`src.ingest.sc_series`); those of Brent and WTI are **not**, because only their continuous
series are held and a roll cannot be told from the market's move on the day (D-011). So the check adjusts
the SC leg alone: its level on each row is multiplied by the product of the gaps of the rolls from that row
to the closure date, divided by those of the rolls from the closure to that row (so the levels from
2 March are the ones with the later gaps taken out, the dollar scale is the closure's, and the pre-war
relation is refitted to the adjusted series). The two Brent and WTI legs stay as they are. For each cell
T29 gives the shift at the closure and the break of the 5 per cent search nearest to it, for the series as it is
and for the one with the SC gaps removed. **It does not rule out an artefact in Brent or WTI**, whose
rolls are in the data as continuous-series steps, and the weak bounds this puts on that are in the
limitations.
"""

from __future__ import annotations

import datetime as dt
import itertools

import numpy as np
import polars as pl
from arch.unitroot.cointegration import engle_granger, phillips_ouliaris

import config
from core_lib import mean_shift
from src.breaks import break_compare, breaks, closure
from src.cointegration import prewar, reconcile
from src.common import outputs

FREQUENCIES = closure.FREQUENCIES
CALENDARS = closure.CALENDARS
SHANGHAI = closure.SHANGHAI
CLOSURE = closure.CLOSURE
PREWAR_END = dt.date.fromisoformat(config.PREWAR_END)
HEAD_TRIM = closure.HEAD_TRIM
RAW = "unadjusted"
ADJUSTED = "SC roll-adjusted"


def cointegration_table(panels: dict[tuple[str, str], pl.DataFrame]) -> pl.DataFrame:
    """T28: Engle-Granger and Phillips-Ouliaris tests of the pre-war regression of Brent on Shanghai and WTI.

    One row for each cell. The null is no cointegration, so a rejection says the residual, the spread, is
    stationary; the critical values are those of `arch` for a regression with a constant and two regressors.
    """
    rows = []
    for frequency, calendar, currency in itertools.product(
        FREQUENCIES, CALENDARS, SHANGHAI
    ):
        frame = breaks.window_rows(panels, frequency, calendar)
        pre = frame.filter(pl.col("date") <= PREWAR_END)
        y = pre["brent"].to_numpy()
        x = pre.select(SHANGHAI[currency], "wti").to_numpy()
        eg = engle_granger(y, x, trend="c", method="bic")
        aic = engle_granger(y, x, trend="c", method="aic")
        po = phillips_ouliaris(y, x, trend="c", test_type="Zt")
        rows.append(
            {
                "frequency": frequency,
                "calendar": calendar,
                "currency": currency,
                "nobs": pre.height,
                "eg_lags": int(eg.lags),
                "eg_stat": float(eg.stat),
                "eg_p": float(eg.pvalue),
                "eg_cv_05": float(eg.critical_values[5]),
                "eg_reject_5": bool(eg.stat < eg.critical_values[5]),
                "eg_lags_aic": int(aic.lags),
                "eg_stat_aic": float(aic.stat),
                "eg_reject_5_aic": bool(aic.stat < aic.critical_values[5]),
                "po_stat": float(po.stat),
                "po_p": float(po.pvalue),
                "po_cv_05": float(po.critical_values[5]),
                "po_reject_5": bool(po.stat < po.critical_values[5]),
            }
        )
    return closure.stable(pl.DataFrame(rows))


def cumulative_gaps(t2: pl.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """The days of SC's rolls and the running product of `1 + gap` before each, starting at 1.

    A roll with no measurable gap counts as none. The step at a roll is on its `roll_date`, the first day of
    the new contract, so the product at a day is over the rolls on or before it.
    """
    sc = t2.filter(pl.col("series") == "SC").sort("roll_date")
    days = np.array([d.toordinal() for d in sc["roll_date"]])
    gap = sc["roll_gap_pct"].fill_null(0.0).to_numpy() / 100
    return days, np.concatenate([[1.0], np.cumprod(1 + gap)])


def level_factors(
    dates: list[dt.date], roll_days: np.ndarray, running: np.ndarray, anchor: dt.date
) -> np.ndarray:
    """The factor that takes the gaps out of SC's level on each date, anchored at `anchor`.

    The running product of the gaps at the anchor over the one at the date: for a date after the anchor it is
    one over the gaps of the rolls between, for a date before it the gaps of the rolls from there to the anchor,
    which carries the level to that of the contract in use at the anchor.
    """
    at = running[
        np.searchsorted(roll_days, [d.toordinal() for d in dates], side="right")
    ]
    fixed = running[np.searchsorted(roll_days, anchor.toordinal(), side="right")]
    return fixed / at


def adjust_panels(
    panels: dict[tuple[str, str], pl.DataFrame], t2: pl.DataFrame
) -> dict[tuple[str, str], pl.DataFrame]:
    """The panels with the SC gaps taken out of both Shanghai columns, anchored at the closure date."""
    roll_days, running = cumulative_gaps(t2)
    out = {}
    for key, frame in panels.items():
        factor = pl.Series(
            level_factors(frame["date"].to_list(), roll_days, running, CLOSURE)
        )
        out[key] = frame.with_columns(
            (pl.col("sc_usd") * factor).alias("sc_usd"),
            (pl.col("sc_cny") * factor).alias("sc_cny"),
        )
    return out


def nearest_break(found: list[dict]) -> dict | None:
    """The break of a cell nearest to the closure, or `None` if the partition has none."""
    if not found:
        return None
    return min(found, key=lambda r: abs((r["break_date"] - CLOSURE).days))


def roll_row(
    frequency: str,
    calendar: str,
    currency: str,
    arm: str,
    frame: pl.DataFrame,
    critical: dict,
) -> dict:
    """One row of T29: the headline shift tests and the 5 per cent search on one cell of one arm."""
    y = closure.spread_of(frame, currency)
    split = int((frame["date"] < CLOSURE).sum())
    baseline, lags = closure.HEAD_BASELINE[frequency], closure.HEAD_LAGS[frequency]
    recent = mean_shift.shift_at(y, split, baseline, lags)
    every = mean_shift.shift_at(y, split, None, lags)
    _, z = mean_shift.placebo_shifts(y[:split], baseline, recent["n_post"], lags)
    _, found = breaks.mean_break_rows(
        frequency, calendar, currency, HEAD_TRIM, frame, critical
    )
    near = nearest_break(found)
    days = None if near is None else (near["break_date"] - CLOSURE).days
    return {
        "frequency": frequency,
        "calendar": calendar,
        "currency": currency,
        "arm": arm,
        "shift": recent["shift"],
        "se": recent["se"],
        "z": recent["z"],
        "placebo_n": len(z),
        "placebo_share_z": float(np.mean(z >= recent["z"])),
        "shift_all": every["shift"],
        "z_all": every["z"],
        "bp_breaks": len(found),
        "bp_date": None if near is None else near["break_date"],
        "bp_days": days,
        "bp_near": days is not None and abs(days) <= closure.NEAR_DAYS,
        "bp_delta": None if near is None else near["delta"],
        "bp_ci_holds": None if near is None else near["ci_contains_closure"],
    }


def roll_table(
    panels: dict[tuple[str, str], pl.DataFrame],
    t2: pl.DataFrame,
    n_sim: int = breaks.BP_CV_DRAWS,
    frequencies: tuple[str, ...] = FREQUENCIES,
) -> pl.DataFrame:
    """T29: for each cell, the shift at the closure and the nearest break, with and without the SC gaps."""
    critical = breaks.critical_values((HEAD_TRIM,), n_sim)
    adjusted = adjust_panels(panels, t2)
    rows = []
    for frequency, calendar, currency in itertools.product(
        frequencies, CALENDARS, SHANGHAI
    ):
        for arm, source in ((RAW, panels), (ADJUSTED, adjusted)):
            frame = breaks.window_rows(source, frequency, calendar)
            rows.append(roll_row(frequency, calendar, currency, arm, frame, critical))
    return closure.stable(pl.DataFrame(rows, infer_schema_length=None))


def gap_scalars(t2: pl.DataFrame) -> dict[str, int | float]:
    """`cc_gap_closure_pct`, the gap of the roll on the closure date; `cc_gap_after_pct`, the gaps of the
    later rolls compounded; and `cc_rolls_after`, how many there are."""
    roll_days, running = cumulative_gaps(t2)
    at = int(np.searchsorted(roll_days, CLOSURE.toordinal(), side="right"))
    sc = t2.filter(pl.col("series") == "SC")
    on = sc.filter(pl.col("roll_date") == CLOSURE)
    return {
        "cc_gap_closure_pct": float(on["roll_gap_pct"][0]) if on.height else 0.0,
        "cc_gap_after_pct": float(100 * (running[-1] / running[at] - 1)),
        "cc_rolls_after": int(len(roll_days) - at),
    }


def cointegration_scalars(t28: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes about T28: how many cells reject, and the headline statistics."""
    out: dict[str, int | float] = {
        "cc_eg_cells": t28.height,
        "cc_eg_reject": int(t28["eg_reject_5"].sum()),
        "cc_eg_reject_aic": int(t28["eg_reject_5_aic"].sum()),
        "cc_po_reject": int(t28["po_reject_5"].sum()),
    }
    for frequency in t28["frequency"].unique(maintain_order=True):
        head = t28.filter(
            (pl.col("frequency") == frequency)
            & (pl.col("calendar") == reconcile.PRESERVED)
            & (pl.col("currency") == "USD")
        ).row(0, named=True)
        tag = frequency.lower()
        out |= {
            f"cc_eg_stat_{tag}": head["eg_stat"],
            f"cc_eg_cv_{tag}": head["eg_cv_05"],
            f"cc_eg_p_{tag}": head["eg_p"],
            f"cc_po_stat_{tag}": head["po_stat"],
            f"cc_po_cv_{tag}": head["po_cv_05"],
        }
    return out


def roll_scalars(t29: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes about T29, by frequency and arm (`unadj` and `adj`)."""
    out: dict[str, int | float] = {}
    for frequency in t29["frequency"].unique(maintain_order=True):
        tag = frequency.lower()
        for arm, label in ((RAW, "unadj"), (ADJUSTED, "adj")):
            part = t29.filter(
                (pl.col("frequency") == frequency) & (pl.col("arm") == arm)
            )
            head = part.filter(
                (pl.col("calendar") == reconcile.PRESERVED)
                & (pl.col("currency") == "USD")
            ).row(0, named=True)
            out |= {
                f"cc_{label}_shift_{tag}": head["shift"],
                f"cc_{label}_z_{tag}": head["z"],
                f"cc_{label}_placebo_{tag}": head["placebo_share_z"],
                f"cc_{label}_shift_all_{tag}": head["shift_all"],
                f"cc_{label}_z_all_{tag}": head["z_all"],
                f"cc_{label}_bp_days_{tag}": head["bp_days"],
                f"cc_{label}_bp_delta_{tag}": head["bp_delta"],
                f"cc_{label}_bp_near_{tag}": int(part["bp_near"].sum()),
            }
    return out


def scalars(
    t2: pl.DataFrame, t28: pl.DataFrame, t29: pl.DataFrame
) -> dict[str, int | float]:
    """The `cc_` keys: the gaps of the SC rolls after the closure (T2), T28 and T29."""
    return gap_scalars(t2) | cointegration_scalars(t28) | roll_scalars(t29)


def main() -> None:
    panels = prewar.load_panels()
    t2 = break_compare.read("T02_roll_dates.csv")
    t28 = cointegration_table(panels)
    outputs.write_table(28, "spread_cointegration", t28)
    t29 = roll_table(panels, t2)
    outputs.write_table(29, "closure_roll_adjusted", t29)
    outputs.update_numbers(scalars(t2, t28, t29))


if __name__ == "__main__":
    main()
