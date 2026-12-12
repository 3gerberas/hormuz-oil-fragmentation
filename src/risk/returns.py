"""The returns of the hedging problem: Shanghai in dollars against a hedge instrument (THS-59, D-073).

Shared by the risk stages, owns no output. The exposure is Shanghai crude in dollars (`sc_usd`), the
proxy for a Gulf-linked Asian refiner's cost (PROPOSAL Stage E); the hedge instrument is Brent or WTI
futures. Each return is the daily log return between consecutive complete rows of the thesis's daily
panel (`reconcile.cell_rows`, the full sample), so both legs span the same dates. A `complete` row can
hold a Brent or WTI price carried forward for up to `config.FILL_CAP` days (`panels.py`), and this module
does not read the `_filled` flags, so such a price is kept: the hedge leg then has a zero return on the
carried day and a two-session return on the next. An earlier version of this docstring, and D-073 (2),
said no return is formed across a forward-filled price, which was false (D-094). After a Shanghai
holiday the return spans the holiday for both legs.

**Roll days are dropped, in both legs.** `ARCHITECTURE.md` invariant 4 reserves roll-gap-adjusted returns
for the hedge ratios. A front-line return on a roll day is a step from one contract to the next, not
a price move: for Shanghai the gap is measured (D-013) but for Brent and WTI it cannot be (D-011), so
the adjustment is option A of D-011, the same for all three series: every row on which either leg
rolled is dropped. A row is the leg's roll row when a roll day of Shanghai (`SC` in T2) or of the hedge
instrument (`BZ=F` or `CL=F`) falls after the previous complete row and on or before this one, so a
Brent or WTI roll on a day Shanghai did not trade drops the next row, whose return spans it, as the
roll-day dummies of the review place it (D-072). A roll of the other Atlantic contract is not a roll
of this hedge and is kept. The unadjusted arm keeps every row, as a sensitivity.

**A log return into or out of a price at or below zero is undefined** (WTI settled below zero on
`config.WTI_NEGATIVE_SETTLEMENT`). Those rows are marked and dropped in both arms rather than
returned as NaN or replaced by another kind of return.

**The windows are differenced within themselves**, as the split-sample models are: a pre-war return
ends on or before `config.PREWAR_END` and a post-break return starts on or after `config.BREAK`, so the
return from the last pre-war day to the first post-break one, which carries the closure, belongs to
neither. The post-break window therefore holds one return fewer than the post-break rows.
"""

from __future__ import annotations

import datetime as dt
from bisect import bisect_left

import numpy as np
import polars as pl

import config
from core_lib import hedging
from src.cointegration import reconcile, split_sample

#: The exposure: Shanghai crude in dollars, the column of the panel.
EXPOSURE = "sc_usd"
#: Shanghai's series in T2.
SC_ROLLS = "SC"
#: Each hedge instrument: its column in the panel and its series in T2.
HEDGES = {"Brent": ("brent", "BZ=F"), "WTI": ("wti", "CL=F")}
#: The headline arm drops every row on which either leg rolled; the unadjusted arm keeps them.
DROPPED, UNADJUSTED = "roll days dropped", "unadjusted"
ARMS = (DROPPED, UNADJUSTED)
PRE, POST = split_sample.PRE, split_sample.POST
#: The two positions scored: the exposure alone, and the exposure hedged with the pre-war ratio.
POSITIONS = ("unhedged", "hedged")
#: The two tails of a loss: a holder of barrels loses when the price falls, a refiner, who buys them,
#: when it rises (D-078). Index 0 is the lower tail of the returns, index 1 the upper.
SIDES = ("price fall", "price rise")
#: What a key of each side carries before the measure: nothing for the price fall (the keys of D-075
#: and D-077), `rise` for the price rise.
KEY_INFIX = dict(zip(SIDES, ("", "_rise"), strict=True))


def panel_rows(panels: dict[tuple[str, str], pl.DataFrame]) -> pl.DataFrame:
    """The complete rows of the daily panel over the full sample, as the other daily stages read it."""
    return reconcile.cell_rows(
        panels, reconcile.DAILY, reconcile.FULL, reconcile.PRESERVED
    )


def read_rolls() -> pl.DataFrame:
    """T2, the roll table `rolls` writes."""
    return pl.read_csv(
        config.TABLES / "T02_roll_dates.csv",
        try_parse_dates=True,
        infer_schema_length=None,
    )


def roll_days(t2: pl.DataFrame, hedge: str) -> set[dt.date]:
    """The roll days of the two legs: Shanghai's and the hedge instrument's."""
    series = {SC_ROLLS, HEDGES[hedge][1]}
    return set(t2.filter(pl.col("series").is_in(series))["roll_date"].to_list())


def rolled_rows(dates: list[dt.date], days: set[dt.date]) -> set[int]:
    """The rows whose return spans a roll day: the day's own row or, when the panel has no row that
    day, the next one. Row 0 has no return and a day after the last row has no row."""
    return {i for d in days if 0 < (i := bisect_left(dates, d)) < len(dates)}


def _log_return(prices: np.ndarray) -> np.ndarray:
    """Log returns, NaN where either price is at or below zero."""
    with np.errstate(invalid="ignore", divide="ignore"):
        logs = np.where(prices > 0, np.log(np.where(prices > 0, prices, 1.0)), np.nan)
    return np.diff(logs)


def returns(frame: pl.DataFrame, t2: pl.DataFrame, hedge: str) -> pl.DataFrame:
    """One row per return of the complete-row panel `frame`: its `date` and `previous` date, the
    `exposure` and `hedge` log returns, its row `index` in `frame`, whether either leg `rolled` on it,
    whether both returns are `defined`, and its `window` (`PRE`, `POST` or null across the closure)."""
    frame = frame.sort("date")
    dates = frame["date"].to_list()
    column = HEDGES[hedge][0]
    rolled = rolled_rows(dates, roll_days(t2, hedge))
    exposure = _log_return(frame[EXPOSURE].to_numpy())
    hedged = _log_return(frame[column].to_numpy())
    prewar_end = dt.date.fromisoformat(config.PREWAR_END)
    closure = dt.date.fromisoformat(config.BREAK)
    window = [
        PRE if dates[i] <= prewar_end else POST if dates[i - 1] >= closure else None
        for i in range(1, len(dates))
    ]
    return pl.DataFrame(
        {
            "index": list(range(1, len(dates))),
            "date": dates[1:],
            "previous": dates[:-1],
            "exposure": exposure,
            "hedge": hedged,
            "rolled": [i in rolled for i in range(1, len(dates))],
            "defined": np.isfinite(exposure) & np.isfinite(hedged),
            "window": window,
        },
        schema_overrides={"window": pl.String},
    )


def sample(rows: pl.DataFrame, arm: str, window: str | None = None) -> pl.DataFrame:
    """The rows one estimate uses: defined, without roll rows in the headline arm, in `window` if
    one is given."""
    keep = pl.col("defined")
    if arm == DROPPED:
        keep = keep & ~pl.col("rolled")
    if window is not None:
        keep = keep & (pl.col("window") == window)
    return rows.filter(keep)


def seed(tag: int, hedge: str, arm: str, *cell: int) -> list[int]:
    """The stream of one cell of a risk table: `config.SEED`, the table's `tag`, the indices of the
    hedge instrument and the arm, then the indices `cell` of the rest."""
    return [config.SEED, tag, list(HEDGES).index(hedge), ARMS.index(arm), *cell]


def pre_war_ratio(rows: pl.DataFrame, arm: str) -> float:
    """The minimum-variance hedge ratio of the arm's own pre-war rows: the ratio a refiner fixes
    before the war and carries through the closure, so that no window is scored with a ratio it
    estimated (D-073, D-075)."""
    pre = sample(rows, arm, PRE)
    fit = hedging.hedge_regression(pre["exposure"].to_numpy(), pre["hedge"].to_numpy())
    return fit["ratio"]


def oriented(series: np.ndarray | float, side: int) -> np.ndarray | float:
    """The returns whose lower tail is the loss of `SIDES[side]`: as they are for a price fall,
    negated for a price rise, so that every measure of `core_lib.coverage` reads a loss as a
    negative return."""
    return series if side == 0 else -series


def side_position(position: int, side: int) -> int:
    """The position index of a row in a seed: offset by the number of positions per side, so the seeds
    of the price-fall rows are those they were before the price-rise side existed and no two rows
    share a stream (D-078)."""
    return position + len(POSITIONS) * side


def positions(used: pl.DataFrame, ratio: float) -> dict[str, np.ndarray]:
    """The returns of each position on the rows `used`: the exposure alone, and the exposure less
    `ratio` times the hedge instrument's return."""
    e, f = used["exposure"].to_numpy(), used["hedge"].to_numpy()
    return {"unhedged": e, "hedged": e - ratio * f}
