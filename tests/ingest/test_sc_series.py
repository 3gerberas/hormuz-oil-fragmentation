"""Tests for the SC nearest-contract selection and roll table (src.ingest.sc_series),
THS-19 / DATA-04.

Every case runs on a synthetic listing with a planted answer, not on the real
2,080-day archive: the point is to prove the selection rule before trusting it
on data where a wrong answer looks like a plausible price.
"""

from __future__ import annotations

import datetime as dt

import polars as pl
import pytest

from src.ingest.sc_series import (
    build_sc_roll_table,
    parse_contract,
    select_nearest,
    with_delivery,
)


def _listing(rows: list[tuple[str, str, float, int]]) -> pl.DataFrame:
    """A fake exchange listing: (date, symbol, settle, volume) per contract-day."""
    return pl.DataFrame(
        {
            "date": [dt.date.fromisoformat(r[0]) for r in rows],
            "symbol": [r[1] for r in rows],
            "close": [r[2] for r in rows],
            "settle": [r[2] for r in rows],
            "volume": [r[3] for r in rows],
            "open_interest": [r[3] * 10 for r in rows],
        }
    )


def test_parse_contract_reads_delivery_month():
    assert parse_contract("SC2611") == (2026, 11)
    assert parse_contract("SC1803") == (2018, 3)
    assert parse_contract("SC2801") == (2028, 1)


def test_parse_contract_rejects_non_monthly_codes():
    # SC0 is the main-contract continuous series (D-009), not a delivery month;
    # letting it parse would put a synthetic series into a front-line table.
    for symbol in ["SC0", "SC00", "SCm", "SC", "SC261", "SC26111", "BZ2611", "sc2611"]:
        assert parse_contract(symbol) is None


def test_parse_contract_rejects_impossible_months():
    assert parse_contract("SC2600") is None
    assert parse_contract("SC2613") is None


def test_with_delivery_drops_unparseable_symbols():
    listing = _listing(
        [
            ("2026-09-30", "SC2610", 695.7, 62),
            ("2026-09-30", "SC0", 711.0, 175510),
        ]
    )
    out = with_delivery(listing)
    assert out["symbol"].to_list() == ["SC2610"]


def test_nearest_is_the_earliest_delivery_after_the_current_month():
    # 30 Sep 2026: SC2610 is listed and is its own last trading day, so it is
    # the nearest -- not SC2611, which is the MAIN contract that day (D-009).
    listing = _listing(
        [
            ("2026-09-30", "SC2610", 695.7, 62),
            ("2026-09-30", "SC2611", 696.1, 175510),
            ("2026-09-30", "SC2612", 666.1, 40275),
        ]
    )
    out = select_nearest(listing)
    assert out.height == 1
    assert out["symbol"][0] == "SC2610"
    assert out["months_ahead"][0] == 1
    assert out["n_tradable"][0] == 3


def test_contract_in_its_own_delivery_month_is_excluded():
    # A contract whose delivery month has arrived has stopped trading under
    # INE's rule. If the exchange still listed it, taking a naive minimum
    # delivery month would pick a dead contract; the strict inequality must not.
    listing = _listing(
        [
            ("2026-10-01", "SC2610", 695.7, 0),
            ("2026-10-01", "SC2611", 700.0, 180000),
        ]
    )
    out = select_nearest(listing)
    assert out["symbol"][0] == "SC2611"


def test_nearest_is_kept_even_when_thinly_traded():
    # `ARCHITECTURE.md` invariant 4 pre-registers unadjusted FRONT-LINE levels, so
    # a thin near-expiry contract is reported with its volume, never silently
    # swapped for the liquid one. This test pins that choice so a future edit
    # cannot quietly introduce a liquidity filter.
    listing = _listing(
        [
            ("2026-09-22", "SC2610", 746.6, 765),
            ("2026-09-22", "SC2611", 717.1, 176895),
        ]
    )
    out = select_nearest(listing)
    assert out["symbol"][0] == "SC2610"
    assert out["volume"][0] == 765


def test_zero_volume_nearest_contract_is_still_selected():
    listing = _listing(
        [
            ("2026-09-22", "SC2610", 746.6, 0),
            ("2026-09-22", "SC2611", 717.1, 176895),
        ]
    )
    out = select_nearest(listing)
    assert out["symbol"][0] == "SC2610"
    assert out["volume"][0] == 0


def test_months_ahead_flags_a_gap_in_the_listed_months():
    # If next month's contract is not listed at all, the nearest is further out
    # than one month. That is a data fact worth surfacing, not an error.
    listing = _listing(
        [
            ("2026-09-30", "SC2612", 666.1, 40275),
            ("2026-09-30", "SC2701", 640.2, 10716),
        ]
    )
    out = select_nearest(listing)
    assert out["symbol"][0] == "SC2612"
    assert out["months_ahead"][0] == 3


def test_december_to_january_rollover_does_not_break_month_arithmetic():
    # The one case hand-rolled month arithmetic gets wrong (see src.ingest.rolls'
    # D-011 Errata, where exactly this boundary produced a real bug).
    listing = _listing(
        [
            ("2026-12-31", "SC2701", 640.2, 10716),
            ("2026-12-31", "SC2702", 622.1, 1700),
        ]
    )
    out = select_nearest(listing)
    assert out["symbol"][0] == "SC2701"
    assert out["months_ahead"][0] == 1


def test_switch_follows_the_listing_not_a_stated_expiry_rule():
    """The real SC1810 case, from the archived listing (THS-19, D-013).

    INE's stated rule -- trading ceases on the last trading day of the month
    before the delivery month -- predicts SC1810 trades to 2018-09-28. It does
    not: it is absent from the listing from 2018-09-21, so the switch to SC1811
    happens on the 21st. Deriving the switch from the stated rule would have
    misdated this roll by a week and spliced the series at the wrong price.
    """
    rows = [
        ("2018-09-20", "SC1810", 508.0, 0),
        ("2018-09-20", "SC1811", 527.0, 0),
        # SC1810 gone from the listing on the 21st, a week before month end.
        ("2018-09-21", "SC1811", 520.0, 2),
        ("2018-09-28", "SC1811", 546.2, 6),
    ]
    out = select_nearest(_listing(rows))
    assert out["symbol"].to_list() == ["SC1810", "SC1811", "SC1811"]

    table = build_sc_roll_table(out, _listing(rows))
    assert table.height == 1
    assert table["contract_month"][0] == 10
    assert table["computed_expiry"][0] == "2018-09-20"
    assert table["roll_date"][0] == "2018-09-21"


def test_roll_table_records_each_switch_with_its_gap():
    # Two days on SC2610, then a switch to SC2611 with a planted -2% gap.
    rows = []
    for day, price in [("2026-09-29", 700.0), ("2026-09-30", 700.0)]:
        rows += [(day, "SC2610", price, 500), (day, "SC2611", 690.0, 100000)]
    rows += [("2026-10-01", "SC2611", 686.0, 100000)]
    listing = _listing(rows)
    out = build_sc_roll_table(select_nearest(listing), listing)

    assert out.height == 1
    row = out.row(0, named=True)
    assert row["series"] == "SC"
    assert (row["contract_year"], row["contract_month"]) == (2026, 10)
    assert row["computed_expiry"] == "2026-09-30"
    assert row["roll_date"] == "2026-10-01"
    assert row["method"] == "observed_switch"
    # The two quantities differ, and that difference is the bug this split
    # fixed. On 2026-09-30 both contracts are quoted: SC2610 at 700, SC2611 at
    # 690, so the gap the splice itself introduces is -10/700 = -1.429%. The
    # spliced series instead prints 686 vs 700 = -2.0%, which is the gap PLUS
    # the incoming contract's own overnight move from 690 to 686.
    assert row["roll_gap_pct"] == pytest.approx(-1.429, abs=5e-4)
    assert row["spliced_return_pct"] == pytest.approx(-2.0, abs=1e-6)


def test_roll_table_is_empty_when_no_switch_occurs():
    rows = [
        (day, sym, price, 1000)
        for day, price in [("2026-09-29", 700.0), ("2026-09-30", 701.0)]
        for sym, price in [("SC2610", price), ("SC2611", price - 10)]
    ]
    listing = _listing(rows)
    out = build_sc_roll_table(select_nearest(listing), listing)
    assert out.height == 0
    # The empty frame must still carry the shared T2 schema, or concatenating
    # it with the Brent/WTI rows raises instead of yielding their rows.
    assert out.columns[0] == "series"
    assert "roll_gap_pct" in out.columns
    assert "spliced_return_pct" in out.columns


def test_one_row_per_switch_across_several_contracts():
    rows = []
    schedule = [
        ("2026-07-31", "SC2608"),
        ("2026-08-31", "SC2609"),
        ("2026-09-30", "SC2610"),
        ("2026-10-30", "SC2611"),
    ]
    for day, _ in schedule:
        for month in range(8, 13):
            rows.append((day, f"SC26{month:02d}", 700.0 - month, 1000))
    listing = _listing(rows)
    out = build_sc_roll_table(select_nearest(listing), listing)
    # Four distinct nearest contracts in sequence means three switches.
    assert out.height == 3
    assert out["contract_month"].to_list() == [8, 9, 10]
    assert out["series"].unique().to_list() == ["SC"]


def test_gap_is_unmeasurable_when_the_incoming_contract_is_not_quoted():
    """`roll_gap_pct` must be null, never zero, if the pair is missing.

    A zero would read as "the splice introduced no step", which is a different
    statement from "the step could not be measured".
    """
    rows = [
        ("2026-09-30", "SC2610", 700.0, 500),
        # SC2611 absent on the 30th, so there is no same-day pair to compare.
        ("2026-10-01", "SC2611", 690.0, 100000),
    ]
    listing = _listing(rows)
    out = build_sc_roll_table(select_nearest(listing), listing)
    assert out.height == 1
    assert out["roll_gap_pct"][0] is None
    assert out["spliced_return_pct"][0] == pytest.approx(-1.4286, abs=1e-3)
