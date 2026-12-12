"""Value at risk and expected shortfall of Shanghai crude, unhedged and hedged, before and after the
closure: T19 (THS-60, D-075, D-078).

    uv run -m src.run_all --stage var

The measures are estimated on the daily log returns of Shanghai in dollars (the refiner's exposure,
PROPOSAL Stage E). The hedged return subtracts `h` times the return of Brent or WTI futures, `h` being
the minimum-variance ratio of the same arm estimated on the pre-war window (`src.risk.hedge`, D-073),
fixed before the war and carried through the closure, so the post-break row is scored with a ratio it
did not estimate. A hedged and an unhedged row use the same returns (`returns.sample`) and differ only
by the hedge.

**Two sides.** A holder of barrels loses when the price falls and a refiner, who buys them, when it
rises, and the closure moved the price both ways. Every measure is therefore estimated on both tails
(`returns.SIDES`, D-078): the price-fall side is the lower tail of the returns, the price-rise side the
lower tail of the negated returns, with the same ratio, which is symmetric. The rows of the price-fall
side, their seeds and their keys are those of D-075; the price-rise keys carry `rise`.

A loss in dollars per barrel is the loss in returns times one reference price, the last pre-war
Shanghai price in dollars (`var_ref_price`): a scale that keeps every row in one unit, not a forecast,
and a return-based measure is not exact for a one-day move as large as the closure (D-075).

Rows of T19: each hedge instrument, each arm of `returns` (roll days dropped, the headline;
unadjusted, the sensitivity), the pre-war and the post-break window, the unhedged and the hedged
position, on each side, at 95 and 99 per cent. Each carries both measures in returns and in dollars with a
stationary-bootstrap standard error and percentile interval (`core_lib.coverage.bootstrap_risk` at
`rolling.LEVEL`, `config.N_BOOT` draws, mean block `config.BLOCK`) and the number of returns in the
tail; after the closure the 99 per cent tail holds only two, and the interval says so. Each row has its
own seed (`seed`), so no other table draws from its stream. Exceedances are counted in T20 and F8
(THS-61), not here.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl

import config
from core_lib import coverage
from src.cointegration import prewar, rolling
from src.common import outputs
from src.risk import returns
from src.risk.returns import ARMS, DROPPED, HEDGES, POSITIONS, POST, PRE, SIDES

#: Marks the seeds of this table (T19); 17, 32, 34, 35 and 36 are other tables'.
SEED_TAG = 37
#: The level of the intervals, that of the hedge table and the rolling adjustment.
INTERVAL = rolling.LEVEL
#: The confidence levels of the measures.
LEVELS = (0.95, 0.99)
#: Significant digits a float of T19 keeps, so that a rebuild does not change its last bit.
DIGITS = 12
#: The key suffix of each arm.
SUFFIX = {DROPPED: "", returns.UNADJUSTED: "_unadj"}
#: The two measures of a row.
MEASURES = ("var", "es")
#: The point value and the ends of its interval, the parts of a measure that are quoted.
PARTS = ("", "_lo", "_hi")
#: The columns in dollars per barrel.
USD = [f"{m}_usd{p}" for m in MEASURES for p in PARTS]


def seed(
    hedge: str, arm: str, window: int, position: int, level: int, side: int = 0
) -> list[int]:
    """The seed of one row: `window` 0 is the pre-war window and 1 the post-break one, `position`,
    `level` and `side` are indices into `POSITIONS`, `LEVELS` and `SIDES` (`returns.side_position`)."""
    return returns.seed(
        SEED_TAG, hedge, arm, window, returns.side_position(position, side), level
    )


def reference_price(frame: pl.DataFrame) -> float:
    """The last pre-war Shanghai price in dollars: the scale of every loss in dollars."""
    prewar_end = dt.date.fromisoformat(config.PREWAR_END)
    last = frame.filter(pl.col("date") <= prewar_end).sort("date")
    return float(last[returns.EXPOSURE][-1])


def risk_row(
    series: np.ndarray, level: float, rng_seed: list[int], price: float, reps: int
) -> dict:
    """The measures of one return series at `level`, in returns and in dollars."""
    out = coverage.bootstrap_risk(
        series, level, config.BLOCK, reps, rng_seed, interval=INTERVAL
    )
    row = {
        "nobs": len(series),
        "tail": int(np.sum(series <= -out["var"])),
        "var": out["var"],
        "var_se": out["var_se"],
        "var_lo": out["var_low"],
        "var_hi": out["var_high"],
        "es": out["es"],
        "es_se": out["es_se"],
        "es_lo": out["es_low"],
        "es_hi": out["es_high"],
    }
    row |= {f"{m}_usd{p}": row[f"{m}{p}"] * price for m in MEASURES for p in PARTS}
    return row


def rows_of(
    hedge: str,
    arm: str,
    window: int,
    all_rows: pl.DataFrame,
    ratio: float,
    price: float,
    reps: int,
) -> list[dict]:
    """The eight rows (two sides, two positions, two levels) of one hedge, arm and window."""
    sample = (PRE, POST)[window]
    used = returns.sample(all_rows, arm, sample)
    held = returns.positions(used, ratio)
    cell = {
        "hedge": hedge,
        "arm": arm,
        "sample": sample,
        "start": used["previous"].min(),
        "end": used["date"].max(),
        "ref_price": price,
    }
    return [
        {
            **cell,
            "side": side,
            "position": position,
            "level": round(100 * level),
            "h": ratio if position == "hedged" else None,
            **risk_row(
                returns.oriented(held[position], s),
                level,
                seed(hedge, arm, window, p, k, s),
                price,
                reps,
            ),
        }
        for s, side in enumerate(SIDES)
        for p, position in enumerate(POSITIONS)
        for k, level in enumerate(LEVELS)
    ]


def build(
    panels: dict[tuple[str, str], pl.DataFrame],
    t2: pl.DataFrame,
    reps: int = config.N_BOOT,
) -> pl.DataFrame:
    """T19 as a frame: every hedge, arm, window, side, position and level."""
    frame = returns.panel_rows(panels)
    price = reference_price(frame)
    rows = []
    for hedge in HEDGES:
        all_rows = returns.returns(frame, t2, hedge)
        for arm in ARMS:
            ratio = returns.pre_war_ratio(all_rows, arm)
            for window in range(2):
                rows += rows_of(hedge, arm, window, all_rows, ratio, price, reps)
    table = pl.DataFrame(rows, infer_schema_length=None)
    return table.with_columns(pl.col(pl.Float64).round_sig_figs(DIGITS))


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the risk chapter quotes about the loss measures, every key `var_*`: the dollar
    loss per barrel of each cell with its interval. The keys of the price-fall side are those of D-075;
    those of the price-rise side carry `rise` before the measure."""
    out: dict[str, int | float] = {}
    for row in table.iter_rows(named=True):
        label = "pre" if row["sample"] == PRE else "post"
        stem = f"var_{row['hedge'].lower()}_{label}_{row['position']}_{row['level']}"
        stem += returns.KEY_INFIX[row["side"]]
        out |= {f"{stem}_{c}{SUFFIX[row['arm']]}": row[c] for c in USD}
    out["var_ref_price"] = table["ref_price"][0]
    out["var_reps"] = config.N_BOOT
    out["var_block"] = config.BLOCK
    out["var_level_pct"] = round(100 * INTERVAL)
    return out


def main() -> None:
    panels = prewar.load_panels()
    table = build(panels, returns.read_rolls())
    outputs.write_table(19, "var_es", table)
    outputs.update_numbers(scalars(table))


if __name__ == "__main__":
    main()
