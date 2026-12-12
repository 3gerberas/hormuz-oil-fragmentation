"""Tests for the roll calendar and roll table (src.ingest.rolls), THS-18 / DATA-03.

The thesis-specific half: NYMEX and ICE expiry rules, the T2 schema, and the
roll-gap sign test. The generic detector these call into is tested separately in
`tests/core_lib/test_jumps.py`, which is where `core_lib` belongs.
"""

from __future__ import annotations

import datetime as dt

import pandas as pd
import polars as pl

from src.ingest import rolls
from src.ingest.rolls import brent_expiry, wti_expiry

# Published Last Trade dates read directly from CME's own futures calendar pages
# (cmegroup.com/markets/energy/crude-oil/{light-sweet-crude,brent-crude-oil-last-day}
# .calendar.html), fetched 2026-09-29 -- the only external ground truth available
# without a CME data subscription, so these three months per series are not
# derived from any formula, hand or otherwise.
WTI_PUBLISHED = {
    (2026, 10): dt.date(2026, 9, 22),
    (2026, 11): dt.date(2026, 10, 20),
    (2026, 12): dt.date(2026, 11, 20),
}
BRENT_PUBLISHED = {
    (2026, 11): dt.date(2026, 9, 30),
    (2026, 12): dt.date(2026, 10, 30),
    (2027, 1): dt.date(2026, 11, 30),
}


def test_wti_expiry_matches_published_dates():
    for (year, month), expected in WTI_PUBLISHED.items():
        assert wti_expiry(year, month) == expected


def test_brent_expiry_matches_published_dates():
    for (year, month), expected in BRENT_PUBLISHED.items():
        assert brent_expiry(year, month) == expected


def _pandas_wti_expiry(year: int, month: int) -> dt.date:
    """A second, independent implementation of the WTI rule (pandas' own
    business-day offset instead of `src.ingest.rolls`' hand-rolled loop), used to
    sweep every month/year rather than hand-picking weekend-25th cases."""
    py, pm = (year, month - 1) if month > 1 else (year - 1, 12)
    twenty_fifth = pd.Timestamp(py, pm, 25)
    n_back = 4 if twenty_fifth.weekday() >= 5 else 3
    return (twenty_fifth - pd.offsets.BDay(n_back)).date()


def _pandas_brent_expiry(year: int, month: int) -> dt.date:
    """A second, independent implementation of the Brent rule, for the same
    reason as `_pandas_wti_expiry`.

    The carve-out is gated on `pm2 == 12` (the second-preceding month being
    December), not on the computed day's calendar number being 31 -- an
    earlier version of both this function and `src.ingest.rolls.brent_expiry` used
    the `day == 31` shortcut, which is wrong whenever 31 December itself is a
    weekend (see `test_brent_new_year_carveout_2022_concrete_example` and
    decision log D-011 Errata). Using the same corrected condition in both
    implementations no longer independently guards against that specific
    mistake, which is why the concrete hardcoded example below exists.
    """
    total = year * 12 + (month - 1) - 2
    py2, pm2 = total // 12, total % 12 + 1
    last_day = pd.Timestamp(py2, pm2, 1) + pd.offsets.MonthEnd(0)
    last_bday = pd.bdate_range(end=last_day, periods=1)[0].date()
    if pm2 == 12:
        last_bday = (pd.Timestamp(last_bday) - pd.offsets.BDay(1)).date()
    return last_bday


def test_wti_expiry_matches_independent_implementation_across_years():
    for year in range(2018, 2031):
        for month in range(1, 13):
            assert wti_expiry(year, month) == _pandas_wti_expiry(year, month), (
                year,
                month,
            )


def test_brent_expiry_matches_independent_implementation_across_years():
    for year in range(2018, 2031):
        for month in range(1, 13):
            assert brent_expiry(year, month) == _pandas_brent_expiry(year, month), (
                year,
                month,
            )


def test_brent_new_year_carveout_2022_concrete_example():
    # 31 December 2022 is a Saturday, so the last business day of December
    # 2022 is Friday the 30th -- which IS the business day preceding New
    # Year's Day regardless of its calendar-day number. Per ICE's rule
    # (`ice.com/publicdocs/circulars/13165 Attach 1.pdf`), the carve-out must
    # move this back one further business day, to Thursday 29 December 2022.
    # This is a hardcoded, independently-reasoned value, not derived from
    # either implementation under test -- unlike the sweep tests above, this
    # is the case that actually catches the `day == 31` bug (see D-011
    # Errata): the sweep passed even when both implementations shared that
    # bug, because they agreed with each other while both being wrong.
    assert dt.date(2022, 12, 31).weekday() == 5  # documents the fixture's premise
    assert brent_expiry(2023, 2) == dt.date(2022, 12, 29)


def test_brent_new_year_carveout_triggers_in_the_swept_range():
    # The sweep above passes even if the carve-out branch is never exercised
    # (both implementations would silently agree it's dead code); check
    # directly that at least one (year, month) in range hits it.
    triggered = any(dt.date(y, 12, 31).weekday() < 5 for y in range(2018, 2031))
    assert triggered, "fixture range contains no case exercising the carve-out"


def test_empty_roll_table_keeps_the_full_schema():
    """A window with no contract expiry inside it must still yield the columns.

    Found by code review of PR #28. `pl.DataFrame([])` with no schema is a 0x0
    frame, so adding the SC-only `roll_gap_pct` to it produced a 1x1 frame --
    one phantom row with every real column gone -- and the three-series concat
    raised ColumnNotFoundError. Reachable from a truncated download, a
    shortened config.CUTOFF, or a short fixture like this one.
    """
    import polars as pl

    from src.ingest.rolls import ROLL_TABLE_SCHEMA, build_roll_table

    dates = [dt.date(2026, 1, 5), dt.date(2026, 1, 6), dt.date(2026, 1, 7)]
    df = pl.DataFrame({"date": dates, "close": [80.0, 81.0, 80.5]})
    table = build_roll_table("BZ=F", df, search_days=5, z_thresh=4.0)

    assert table.height == 0
    assert table.columns == list(ROLL_TABLE_SCHEMA)
    widened = table.with_columns(pl.lit(None, dtype=pl.Float64).alias("roll_gap_pct"))
    assert widened.height == 0, "adding a column must not invent a row"


def test_sign_test_label_rejects_a_lopsided_split():
    """The label must report a test, not restate the proportion.

    The real sample is 79 positive of 97, which a bare percentage was used to
    call "one-directional" until a review pointed out that 18 gaps are not
    positive. `PROPOSAL.md` §10 requires a standard error, interval or critical
    value beside every reported number, so the asymmetry is now carried by this
    test rather than by an adjective.
    """
    gaps = [1.0] * 79 + [-1.0] * 18
    sc = pl.DataFrame({"roll_gap_pct": gaps})
    assert rolls._sign_test_label(sc) == "< 0.001"


def test_sign_test_label_does_not_reject_an_even_split():
    sc = pl.DataFrame({"roll_gap_pct": [1.0] * 10 + [-1.0] * 10})
    label = rolls._sign_test_label(sc)
    assert label.startswith("= ")
    assert float(label.removeprefix("= ")) > 0.05


def test_sign_test_label_is_none_when_no_gap_is_measurable():
    # Brent and WTI have no measurable gap at all (D-011), and a test fixture
    # can leave every SC gap null too. A p-value would be meaningless there.
    sc = pl.DataFrame(
        {"roll_gap_pct": [None, None]}, schema={"roll_gap_pct": pl.Float64}
    )
    assert rolls._sign_test_label(sc) is None


def test_sign_test_label_ignores_nulls_rather_than_counting_them_as_negative():
    # A null gap means "not measurable", not "not positive". Counting nulls in
    # the denominator would dilute the test towards the null hypothesis.
    sc = pl.DataFrame({"roll_gap_pct": [1.0] * 79 + [-1.0] * 18 + [None] * 50})
    assert rolls._sign_test_label(sc) == "< 0.001"
