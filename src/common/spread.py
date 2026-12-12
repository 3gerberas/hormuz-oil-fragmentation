"""The pre-war spread, the series Bai and Perron look for breaks in (THS-44 / BRK-03).

The spread is Brent less a fixed linear relation on Shanghai SC and WTI,
`brent - (a + b_sc sc + b_wti wti)`. The relation is fitted by least squares on the rows
up to `config.PREWAR_END` and then evaluated on every row, so the part of the sample
after the pre-war window is out of sample: a shift in the spread's mean there is the
pre-war relation failing to hold, which is what a break in a cointegrating relation is.
The fit is the static Engle-Granger regression, which is consistent for cointegrated
series, and it is fitted separately for each cell (frequency, calendar, currency) so that
the day WTI settled negative, kept or dropped, is treated as the cell treats it.

A shared module, not a stage: it owns no output, and `breaks` uses it (the figure of
the breaks, THS-45, will too). The coefficients are the static regression of integrated
series, so they are descriptive and carry no standard error: the ordinary one is not valid
for them.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl

import config


def fit(frame: pl.DataFrame, shanghai: str) -> np.ndarray:
    """`[a, b_sc, b_wti]` from regressing Brent on a constant, Shanghai and WTI over
    the rows of `frame` up to `config.PREWAR_END`. `shanghai` names the column
    (`sc_usd` or `sc_cny`)."""
    pre = frame.filter(pl.col("date") <= dt.date.fromisoformat(config.PREWAR_END))
    x = np.column_stack(
        [np.ones(pre.height), pre[shanghai].to_numpy(), pre["wti"].to_numpy()]
    )
    return np.linalg.lstsq(x, pre["brent"].to_numpy(), rcond=None)[0]


def values(frame: pl.DataFrame, shanghai: str, coef: np.ndarray) -> np.ndarray:
    """The spread on every row of `frame` for coefficients `coef`."""
    fitted = (
        coef[0]
        + coef[1] * frame[shanghai].to_numpy()
        + coef[2] * frame["wti"].to_numpy()
    )
    return frame["brent"].to_numpy() - fitted
