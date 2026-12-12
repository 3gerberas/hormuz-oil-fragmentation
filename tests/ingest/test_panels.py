"""Tests for the aligned panels (src.ingest.panels), THS-21 / DATA-06."""

from __future__ import annotations

import datetime as dt

import polars as pl

import config
from src.ingest.panels import (
    WTI_NEGATIVE_SETTLEMENT,
    build_daily,
    build_ffr_daily,
    build_ffr_weekly,
    build_weekly,
)


def _sc(rows: list[tuple[str, float]]) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "date": [dt.date.fromisoformat(d) for d, _ in rows],
            "sc_cny": [v for _, v in rows],
            "sc_usd": [v / 7 for _, v in rows],
        }
    )


def _atl(rows: list[tuple[str, float]], key: str) -> pl.DataFrame:
    return pl.DataFrame(
        {"date": [dt.date.fromisoformat(d) for d, _ in rows], key: [v for _, v in rows]}
    ).sort("date")


def test_shanghai_calendar_is_the_reference():
    """Our panel has one row per SC trading day and no others.

    A Brent observation on a day SC did not trade must not create a row:
    section 6 rule 3 makes the Shanghai calendar the reference.
    """
    sc = _sc([("2026-09-24", 733.4), ("2026-09-28", 740.7)])
    atl = {
        "brent": _atl(
            [("2026-09-24", 103.0), ("2026-09-25", 104.0), ("2026-09-28", 105.0)],
            "brent",
        ),
        "wti": _atl([("2026-09-24", 90.0), ("2026-09-28", 91.0)], "wti"),
    }
    out = build_daily(sc, atl, config.FILL_CAP)
    assert out["date"].to_list() == sc["date"].to_list()
    assert out.height == 2


def test_a_short_gap_is_bridged_and_flagged():
    sc = _sc([("2026-09-21", 700.0), ("2026-09-22", 701.0)])
    atl = {
        "brent": _atl([("2026-09-21", 103.0)], "brent"),  # no 22nd
        "wti": _atl([("2026-09-21", 90.0), ("2026-09-22", 90.5)], "wti"),
    }
    out = build_daily(sc, atl, config.FILL_CAP)
    assert out["brent"].to_list() == [103.0, 103.0]
    # The carry must be auditable, not silent.
    assert out["brent_filled"].to_list() == [False, True]
    assert out["wti_filled"].to_list() == [False, False]


def test_a_gap_longer_than_the_cap_stays_null():
    """Nulls are preserved past the cap, and a null is not marked as filled."""
    days = [f"2026-09-{d:02d}" for d in (14, 15, 16, 17, 18)]
    sc = _sc([(d, 700.0) for d in days])
    atl = {
        "brent": _atl([("2026-09-14", 103.0)], "brent"),
        "wti": _atl([(d, 90.0) for d in days], "wti"),
    }
    out = build_daily(sc, atl, 3)
    # Carried for three days, then null.
    assert out["brent"].to_list()[:4] == [103.0, 103.0, 103.0, 103.0]
    assert out["brent"][4] is None
    assert out["brent_filled"].to_list() == [False, True, True, True, False]
    assert out["complete"].to_list()[-1] is False


def test_weekly_is_anchored_on_monday_not_friday():
    """FFR's weekly series is the Monday observation (D-007).

    The issue text said "Friday close"; the forensic note shows that is
    arithmetically impossible, and the author confirmed the correction.
    """
    # 2026-09-21 Mon, 22 Tue, 25 Fri, 28 Mon.
    sc = _sc(
        [
            ("2026-09-21", 700.0),
            ("2026-09-22", 710.0),
            ("2026-09-25", 720.0),
            ("2026-09-28", 730.0),
        ]
    )
    atl = {
        k: _atl(
            [
                (d, 100.0)
                for d in ("2026-09-21", "2026-09-22", "2026-09-25", "2026-09-28")
            ],
            k,
        )
        for k in ("brent", "wti")
    }
    weekly = build_weekly(build_daily(sc, atl, config.FILL_CAP))
    assert weekly["date"].to_list() == [dt.date(2026, 9, 21), dt.date(2026, 9, 28)]
    assert weekly["sc_cny"].to_list() == [700.0, 730.0], "must be the Monday value"


def test_weekly_keeps_each_week_s_range():
    sc = _sc([("2026-09-21", 700.0), ("2026-09-22", 760.0), ("2026-09-25", 690.0)])
    atl = {
        k: _atl([(d, 100.0) for d in ("2026-09-21", "2026-09-22", "2026-09-25")], k)
        for k in ("brent", "wti")
    }
    weekly = build_weekly(build_daily(sc, atl, config.FILL_CAP))
    assert weekly.height == 1
    row = weekly.row(0, named=True)
    assert row["sc_cny"] == 700.0  # Monday
    assert row["sc_cny_high"] == 760.0
    assert row["sc_cny_low"] == 690.0


def test_ffr_panel_reproduces_the_published_observation_counts():
    """The decisive check on the FFR pair: 1373 daily and 273 weekly.

    These are FFR v3's published counts. They reconcile only from
    config.FFR_START (2018-03-27) with 2020-04-20 removed -- using
    config.START instead gives v1's 1374/274, which is how the off-by-one was
    found. Hitting both exactly validates the window, the padding and the drop
    together, so this test is the panel's real specification.
    """
    sc = _sc([("2018-03-27", 400.0)])
    atl = {k: _atl([("2018-03-27", 60.0)], k) for k in ("brent", "wti")}
    ffr_daily = build_ffr_daily(sc, atl)
    assert ffr_daily.height == 1373
    assert build_ffr_weekly(ffr_daily).height == 273


def test_ffr_panel_drops_the_negative_settlement_and_ours_keeps_it():
    sc = _sc([("2020-04-17", 300.0), ("2020-04-20", 290.0), ("2020-04-21", 295.0)])
    atl = {
        "brent": _atl(
            [("2020-04-17", 28.0), ("2020-04-20", 25.0), ("2020-04-21", 20.0)], "brent"
        ),
        "wti": _atl(
            [("2020-04-17", 18.0), ("2020-04-20", -37.63), ("2020-04-21", -14.0)], "wti"
        ),
    }
    ours = build_daily(sc, atl, config.FILL_CAP)
    assert WTI_NEGATIVE_SETTLEMENT in ours["date"].to_list(), (
        "ours keeps the real print"
    )
    assert -37.63 in ours["wti"].to_list()

    theirs = build_ffr_daily(sc, atl)
    assert WTI_NEGATIVE_SETTLEMENT not in theirs["date"].to_list()


def test_ffr_panel_pads_every_weekday():
    """No calendar alignment: FFR's daily count equals the plain weekday count."""
    sc = _sc([("2018-03-27", 400.0)])
    atl = {k: _atl([("2018-03-27", 60.0)], k) for k in ("brent", "wti")}
    out = build_ffr_daily(sc, atl)
    assert out.filter(pl.col("date").dt.weekday() > 5).is_empty()
    # A single input observation is carried across every later weekday.
    assert out["sc_cny"].null_count() == 0


def test_weekly_ranges_use_the_iso_year_not_the_calendar_year():
    """A week straddling New Year must not merge with the previous January.

    `dt.week()` is the ISO week but `dt.year()` is the calendar year, and the
    two disagree here: 2025-12-29 has dt.year() 2025 and dt.week() 1. Pairing
    them grouped that Monday with early January 2025 -- a year earlier -- and
    the shipped high came out at 76.51 against a true 61.94. Only the range
    columns were wrong, so row counts and the Monday level hid it.
    """
    rows = [
        # Early January 2025: the contaminant, ISO week 1 of iso-year 2025.
        ("2025-01-02", 500.0),
        # The week of Monday 2025-12-29: ISO week 1 of iso-year 2026.
        ("2025-12-29", 700.0),
        ("2025-12-30", 705.0),
    ]
    sc = _sc(rows)
    atl = {k: _atl([(d, 100.0) for d, _ in rows], k) for k in ("brent", "wti")}
    weekly = build_weekly(build_daily(sc, atl, config.FILL_CAP))

    december = weekly.filter(pl.col("date") == dt.date(2025, 12, 29)).row(0, named=True)
    assert december["sc_cny"] == 700.0
    assert december["sc_cny_high"] == 705.0, "must not reach back into January 2025"
    assert december["sc_cny_low"] == 700.0
