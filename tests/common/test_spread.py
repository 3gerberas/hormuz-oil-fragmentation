"""Tests for the pre-war spread (src.common.spread), THS-44 / BRK-03.

The spread is Brent less the relation on Shanghai and WTI fitted on the rows up to
`config.PREWAR_END` and evaluated on every row, so the part of the sample after the
pre-war window is out of sample. These pin that, and that the arithmetic is the plain
least-squares one.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from src.common import spread

END = dt.date.fromisoformat(config.PREWAR_END)


def frame(n: int = 400, seed: int = 0) -> pl.DataFrame:
    rng = np.random.default_rng(seed)
    days = [END - dt.timedelta(days=300) + dt.timedelta(days=int(i)) for i in range(n)]
    sc = 70 + np.cumsum(rng.normal(size=n))
    wti = 65 + np.cumsum(rng.normal(size=n))
    brent = 3 + 0.6 * sc + 0.5 * wti + rng.normal(size=n)
    return pl.DataFrame(
        {"date": days, "brent": brent, "sc_usd": sc, "sc_cny": sc * 7, "wti": wti}
    )


def test_the_coefficients_are_least_squares_on_the_rows_up_to_the_pre_war_end():
    f = frame()
    pre = f.filter(pl.col("date") <= END)
    assert 0 < pre.height < f.height
    x = np.column_stack([np.ones(pre.height), pre["sc_usd"], pre["wti"]])
    want = np.linalg.lstsq(x, pre["brent"].to_numpy(), rcond=None)[0]
    assert spread.fit(f, "sc_usd") == pytest.approx(want)
    assert spread.fit(f, "sc_usd")[1:] == pytest.approx([0.6, 0.5], abs=0.1)


def test_a_row_after_the_pre_war_end_changes_no_coefficient():
    """The rows after the window are not used to fit: shifting Brent there by 50 moves
    the spread there and nothing else."""
    f = frame()
    shifted = f.with_columns(
        pl.when(pl.col("date") > END)
        .then(pl.col("brent") + 50)
        .otherwise(pl.col("brent"))
        .alias("brent")
    )
    assert spread.fit(shifted, "sc_usd") == pytest.approx(spread.fit(f, "sc_usd"))
    after = (f["date"] > END).to_numpy()
    a = spread.values(f, "sc_usd", spread.fit(f, "sc_usd"))
    b = spread.values(shifted, "sc_usd", spread.fit(shifted, "sc_usd"))
    assert b[~after] == pytest.approx(a[~after])
    assert b[after] == pytest.approx(a[after] + 50)


def test_the_spread_is_brent_less_the_fitted_relation():
    f = frame()
    coef = np.array([1.0, 0.5, 0.25])
    got = spread.values(f, "sc_usd", coef)
    want = f["brent"].to_numpy() - (
        1.0 + 0.5 * f["sc_usd"].to_numpy() + 0.25 * f["wti"].to_numpy()
    )
    assert got == pytest.approx(want)


def test_the_yuan_spread_uses_the_yuan_column_and_nothing_else():
    f = frame()
    usd = spread.fit(f, "sc_usd")
    cny = spread.fit(f, "sc_cny")
    assert cny[1] == pytest.approx(usd[1] / 7)
    assert cny[0] == pytest.approx(usd[0]) and cny[2] == pytest.approx(usd[2])
    assert spread.values(f, "sc_cny", cny) == pytest.approx(
        spread.values(f, "sc_usd", usd)
    )
