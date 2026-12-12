"""Tests for the SC currency conversion (src.ingest.currency), THS-20 / DATA-05."""

from __future__ import annotations

import datetime as dt

import polars as pl
import pytest

from src.ingest.currency import attach_fx


def _sc(rows: list[tuple[str, float]]) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "date": [dt.date.fromisoformat(d) for d, _ in rows],
            "symbol": ["SC2611"] * len(rows),
            "settle": [s for _, s in rows],
            "volume": [1000] * len(rows),
            "open_interest": [10000] * len(rows),
        }
    )


def _fx(rows: list[tuple[str, float]]) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "date": [dt.date.fromisoformat(d) for d, _ in rows],
            "fx": [v for _, v in rows],
        }
    ).sort("date")


def test_conversion_divides_rather_than_multiplies():
    """DEXCHUS is yuan per dollar, checked against a real same-day pair.

    The NEAREST contract (SC2610) settled at 695.7 on 2026-09-30 with DEXCHUS
    6.7110. Dividing gives 103.67 USD/bbl against Brent's 103.53 that day;
    multiplying gives 4,669, which is not a crude oil price.

    The datum must come from the nearest-contract series, not `SC0`. An earlier
    version of this test used 696.1, which is `SC0`'s main-contract settlement
    that day -- the one series D-009 established this thesis does not use.
    """
    out = attach_fx(_sc([("2026-09-30", 695.7)]), _fx([("2026-09-30", 6.7110)]), 3)
    usd = (out["settle"] / out["fx"])[0]
    assert usd == pytest.approx(103.666, abs=0.01)


def test_asof_join_sees_fx_from_a_day_sc_did_not_trade():
    """The Mid-Autumn Festival case, mirroring the real archive.

    The values are copied from the 2026-10-04 snapshot rather than read from
    it, so this is a fixture, not an integration test. INE was shut on Friday
    2026-09-25, so a left join keyed on SC's own dates
    would discard that day's 6.7110 and the 30 September cutoff would inherit
    the 24th's 6.7128. The as-of join must reach the 25th.
    """
    sc = _sc([("2026-09-24", 733.4), ("2026-09-30", 695.7)])
    fx = _fx([("2026-09-24", 6.7128), ("2026-09-25", 6.7110)])
    out = attach_fx(sc, fx, 3)
    cutoff = out.filter(pl.col("date") == dt.date(2026, 9, 30)).row(0, named=True)
    assert cutoff["fx"] == 6.7110, "must use the 25th, not the 24th"
    assert cutoff["fx_date"] == dt.date(2026, 9, 25)
    assert cutoff["fx_lag_business_days"] == 3


def test_weekend_counts_as_one_business_day_not_three():
    """A Friday rate used on Monday is 1 business day stale, not 3 calendar.

    This is the whole reason the cap counts business days: a calendar count
    would treat every ordinary weekend as missing data.
    """
    # 2026-09-18 is a Friday, 2026-09-21 the following Monday.
    out = attach_fx(_sc([("2026-09-21", 700.0)]), _fx([("2026-09-18", 6.70)]), 3)
    assert out["fx_lag_business_days"][0] == 1
    assert out["fx"][0] == 6.70


def test_rate_staler_than_the_cap_is_nulled_not_carried():
    """Nulls are preserved beyond the cap (`ARCHITECTURE.md` invariant 3)."""
    # 2026-09-01 Tue to 2026-09-10 Thu is 7 business days, well past a cap of 3.
    out = attach_fx(_sc([("2026-09-10", 700.0)]), _fx([("2026-09-01", 6.70)]), 3)
    assert out["fx_lag_business_days"][0] == 7
    assert out["fx"][0] is None
    # The USD price built from it is therefore null rather than wrong.
    assert (out["settle"] / out["fx"])[0] is None


def test_the_cap_boundary_is_inclusive():
    # Exactly at the cap must be kept -- the real 2026-09-30 cutoff sits here.
    out = attach_fx(_sc([("2026-09-30", 695.7)]), _fx([("2026-09-25", 6.7110)]), 3)
    assert out["fx_lag_business_days"][0] == 3
    assert out["fx"][0] == 6.7110


def test_sc_day_before_any_fx_observation_has_no_rate():
    out = attach_fx(_sc([("2018-03-26", 433.8)]), _fx([("2018-04-02", 6.30)]), 3)
    assert out["fx"][0] is None


def test_every_sc_day_survives_the_join():
    """The conversion must not drop SC trading days, only null their rate."""
    sc = _sc([("2026-09-28", 740.7), ("2026-09-29", 730.8), ("2026-09-30", 695.7)])
    out = attach_fx(sc, _fx([("2026-09-25", 6.7110)]), 3)
    assert out.height == 3
    assert out["date"].to_list() == sc["date"].to_list()


def test_a_nulled_rate_is_not_counted_as_a_carried_one():
    """Rows past the cap have NO rate, so they are neither same-day nor carried.

    Counting them as carried, and letting their lag set the reported maximum,
    overstated both -- and those figures are quoted in Chapter 3, which says
    the non-same-day days "take the most recent rate on or before them". That
    sentence is false for a nulled row.

    The scenario is FRED one day further behind than it is today, which is all
    it would take: the real cutoff already sits exactly at the cap.
    """
    from src.ingest.currency import fx_coverage

    sc = _sc(
        [
            ("2026-09-24", 733.4),
            ("2026-09-28", 740.7),
            ("2026-09-29", 730.8),
            ("2026-09-30", 695.7),
        ]
    )
    out = attach_fx(sc, _fx([("2026-09-23", 6.7111)]), 3)
    usd = out.with_columns((pl.col("settle") / pl.col("fx")).alias("settle_usd"))
    cover = fx_coverage(usd)

    # Lags of 1, 3, 4, 5: the last two exceed the cap and were nulled.
    assert cover["sc_usd_missing_days"] == 2
    assert cover["sc_fx_carried_days"] == 2, "nulled rows must not count as carried"
    assert cover["sc_fx_max_lag_business_days"] == 3, (
        "the maximum must come from a rate actually used, not from a nulled row"
    )
    assert cover["sc_fx_same_day_days"] == 0


def test_coverage_survives_a_series_with_no_usable_rate_at_all():
    """`int(max())` raised on an all-null lag column before this was guarded."""
    from src.ingest.currency import fx_coverage

    out = attach_fx(_sc([("2026-09-30", 695.7)]), _fx([("2026-01-05", 6.70)]), 3)
    usd = out.with_columns((pl.col("settle") / pl.col("fx")).alias("settle_usd"))
    cover = fx_coverage(usd)
    assert cover["sc_usd_missing_days"] == 1
    assert cover["sc_fx_carried_days"] == 0
    assert cover["sc_fx_max_lag_business_days"] == 0
