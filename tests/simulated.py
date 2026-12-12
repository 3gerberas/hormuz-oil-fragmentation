"""Simulated systems with a known cointegrating rank, shared by the test files.

Not a test module: it holds the generators that more than one file needs, so a
planted answer is defined once. Each takes a seeded `numpy` generator and a
length and returns a `(size, 3)` array. `as_panel` dresses such an array as the
replication panel the stages read.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from src.cointegration import reconcile

N_WEEKS = 273
FIRST = dt.date(2018, 4, 2)
#: Mondays to 26 June 2023 without 20 April 2020, the day WTI settled negative
#: and the replication panel drops: 273 of them, 221 before the test sample.
MONDAYS = [
    d
    for d in (FIRST + dt.timedelta(weeks=i) for i in range(N_WEEKS + 1))
    if d != dt.date.fromisoformat(config.WTI_NEGATIVE_SETTLEMENT)
]


def as_panel(walks: np.ndarray) -> pl.DataFrame:
    """273 Mondays from the first FFR Monday carrying three positive series, in
    the order Brent, Shanghai SC in USD, WTI."""
    walks = walks - walks.min() + 5
    return pl.DataFrame(
        {
            "date": MONDAYS,
            "brent": walks[:, 0],
            "wti": walks[:, 2],
            "sc_usd": walks[:, 1],
            "sc_cny": walks[:, 1] * 7,
        }
    )


def draws(make, n: int = 30, size: int = 300) -> list[np.ndarray]:
    """`n` independent systems from `make`, seeded from the project seed."""
    rng = np.random.default_rng(config.SEED)
    return [make(rng, size) for _ in range(n)]


def one_cointegrating_relation(rng, size: int) -> np.ndarray:
    """Three series: two share one stochastic trend, the third has its own. Rank 1."""
    trend = np.cumsum(rng.normal(size=size))
    other = np.cumsum(rng.normal(size=size))
    noise = rng.normal(scale=0.5, size=size)
    return np.column_stack([trend, trend + noise, other])


ALPHA = np.array([-0.3, 0.2, 0.0])
BETA = np.array([1.0, -1.0, 0.0])


def adjusting_system(rng, size: int) -> np.ndarray:
    """Three series, one cointegrating relation `x1 - x2`. The first two adjust to
    it (alpha -0.3 and 0.2) and the third does not: a random walk the others
    never reach back to, so it is weakly exogenous. Rank 1, `alpha_3 = 0`."""
    x = np.zeros((size, 3))
    shocks = rng.normal(size=(size, 3))
    for t in range(1, size):
        x[t] = x[t - 1] + ALPHA * (BETA @ x[t - 1]) + shocks[t]
    return x


def shifted_system(rng, size, at, level=0.0, slope=(0.0, 0.0)):
    """Three series, the first cointegrated with the other two (random walks), the
    relation shifting at row `at`: the intercept moves by `level` and the two slopes
    by `slope`. The stationary error is an AR(1) with coefficient 0.3. The planted
    answer of the Gregory-Hansen tests: a break at row `at` and no more than one."""
    walks = np.cumsum(rng.normal(size=(size, 2)), axis=0)
    shocks = rng.normal(size=size)
    error = np.zeros(size)
    for t in range(1, size):
        error[t] = 0.3 * error[t - 1] + shocks[t]
    after = (np.arange(size) >= at).astype(float)
    slopes = np.array([1.0, 0.5]) + np.outer(after, slope)
    y1 = 2.0 + level * after + (walks * slopes).sum(axis=1) + error
    return np.column_stack([y1, walks])


NEGATIVE_DAY = dt.date.fromisoformat(config.WTI_NEGATIVE_SETTLEMENT)


def weekdays(start: str, end: str) -> list[dt.date]:
    first, last = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    days = (first + dt.timedelta(days=i) for i in range((last - first).days + 1))
    return [d for d in days if d.weekday() < 5]


def planted_panels(
    outlier: float = -60.0, end: str = config.FFR_END, make=adjusting_system
) -> dict[str, pl.DataFrame]:
    """The four panels around one planted system, to `end`.

    Brent and Shanghai adjust to a shared relation and WTI does not. Ours carries a
    `complete` flag with every eleventh row incomplete, and WTI at `outlier` on
    2020-04-20; FFR's has no flag, does not have that row and ends at
    `config.FFR_END` whatever `end` is. `make(rng, size)` draws the system, in the
    order Brent, Shanghai, WTI; it is `adjusting_system` unless a test plants another.
    """
    days = weekdays(config.START, end)
    walks = make(np.random.default_rng(config.SEED), len(days))
    walks = walks - walks.min() + 5
    ours = pl.DataFrame(
        {
            "date": days,
            "brent": walks[:, 0],
            "wti": walks[:, 2],
            "sc_usd": walks[:, 1],
            "sc_cny": walks[:, 1] * 7,
            "complete": [i % 11 != 0 for i in range(len(days))],
        }
    ).with_columns(
        pl.when(pl.col("date") == NEGATIVE_DAY)
        .then(outlier)
        .otherwise(pl.col("wti"))
        .alias("wti")
    )
    ffr = ours.filter(
        (pl.col("date") != NEGATIVE_DAY)
        & (pl.col("date") <= dt.date.fromisoformat(config.FFR_END))
    ).drop("complete")
    monday = pl.col("date").dt.weekday() == 1
    return {
        "panel_daily.parquet": ours,
        "panel_weekly.parquet": ours.filter(monday),
        "panel_ffr_daily.parquet": ffr,
        "panel_ffr_weekly.parquet": ffr.filter(monday),
    }


def write_panels(panels: dict[str, pl.DataFrame], folder) -> None:
    for name, frame in panels.items():
        frame.write_parquet(folder / name)


def build_from(build, panels: dict[str, pl.DataFrame], folder) -> pl.DataFrame:
    """Run a stage's `build()` on `panels` written to `folder`, which stands in for
    `data/processed/`."""
    write_panels(panels, folder)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(config, "DATA_PROCESSED", folder)
        return build()


def keyed(panels: dict[str, pl.DataFrame], names: dict) -> dict:
    """The panels as a stage keys them: `names` maps its key to a file name."""
    return {key: panels[name] for key, name in names.items()}


#: Where the hedging panel starts: late enough to be quick, early enough for a pre-war window
#: longer than the post-break one (`tests/risk`).
HEDGE_START = "2025-06-02"


def hedged_panel(
    dates: list[dt.date] | None = None,
    seed: int = 0,
    ratio: float = 0.7,
    jumps: dict[str, list[dt.date]] | None = None,
) -> pl.DataFrame:
    """A daily panel to the cutoff whose Shanghai log return is `ratio` times Brent's plus noise, so
    the minimum-variance ratio of Shanghai on Brent is `ratio` (THS-59). `jumps` adds a step of 0.15
    in log price to a column from each listed day on, the shape of a roll gap."""
    dates = weekdays(HEDGE_START, config.CUTOFF) if dates is None else dates
    rng = np.random.default_rng(seed)
    n = len(dates)
    rb = rng.normal(0, 0.02, n)
    rw = 0.8 * rb + rng.normal(0, 0.01, n)
    rs = ratio * rb + rng.normal(0, 0.01, n)
    logs = {"brent": np.cumsum(rb), "wti": np.cumsum(rw), "sc_usd": np.cumsum(rs)}
    for column, days in (jumps or {}).items():
        for day in days:
            logs[column] = logs[column] + 0.15 * (np.array(dates) >= day)
    prices = {k: 60.0 * np.exp(v) for k, v in logs.items()}
    return pl.DataFrame(
        {
            "date": dates,
            **prices,
            "sc_cny": prices["sc_usd"] * 7.0,
            "complete": [True] * n,
        }
    )


def daily_panels(frame: pl.DataFrame) -> dict:
    """The panels dict the risk stages read, holding one daily frame."""
    return {(reconcile.DAILY, reconcile.PRESERVED): frame}


def roll_table(sc=(), brent=(), wti=()) -> pl.DataFrame:
    """The columns of T2 the risk stages read, one row per roll day of each series."""
    rows = [
        {"series": series, "roll_date": day, "method": "assumed_expiry"}
        for series, listed in (("SC", sc), ("BZ=F", brent), ("CL=F", wti))
        for day in listed
    ]
    return pl.DataFrame(
        rows, schema={"series": pl.String, "roll_date": pl.Date, "method": pl.String}
    )
