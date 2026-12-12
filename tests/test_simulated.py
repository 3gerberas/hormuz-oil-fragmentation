"""Tests for the planted panels in tests/simulated.py.

The helper is shared by five test files, and two of its arguments once did nothing:
`outlier` was ignored, so a test passing -400 ran with -60, and the replication
pair ran to whatever `end` was given, so a test of which pair a stage reads could
not tell them apart.
"""

from __future__ import annotations

import datetime as dt

import polars as pl

import config
from tests.simulated import NEGATIVE_DAY, planted_panels

FFR_END = dt.date.fromisoformat(config.FFR_END)


def wti_on_the_negative_day(frame: pl.DataFrame) -> list[float]:
    return frame.filter(pl.col("date") == NEGATIVE_DAY)["wti"].to_list()


def test_the_outlier_argument_sets_wti_on_the_negative_day():
    ours = planted_panels(outlier=-400.0)["panel_daily.parquet"]
    assert wti_on_the_negative_day(ours) == [-400.0]
    assert wti_on_the_negative_day(planted_panels()["panel_daily.parquet"]) == [-60.0]


def test_the_replication_pair_ends_with_the_replication_whatever_the_end_asked_for():
    panels = planted_panels(end=config.CUTOFF)
    for name in ("panel_ffr_daily.parquet", "panel_ffr_weekly.parquet"):
        assert panels[name]["date"].max() <= FFR_END
        assert NEGATIVE_DAY not in panels[name]["date"].to_list()
    assert panels["panel_daily.parquet"]["date"].max() > FFR_END
    assert panels["panel_weekly.parquet"]["date"].max() > FFR_END
