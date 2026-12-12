"""Tests for the missing-data audit (src.ingest.missing), THS-23 / DATA-07.

The audit's value is its `reason` column, so these tests concentrate on the
classification rather than on the counting: a gap miscounted is visible in a
total, while a gap mis-attributed reads as a confident explanation of the wrong
thing. The real residuals found on the 2026-10-05 vintage are pinned as cases.
"""

from __future__ import annotations

import datetime as dt

import polars as pl

import config
from src.ingest import missing


def _lookup(entries: dict[str, str]) -> dict[dt.date, str]:
    return {dt.date.fromisoformat(d): name for d, name in entries.items()}


def test_weekdays_excludes_weekends_and_spans_the_config_window():
    days = missing.weekdays()
    assert days[0] == dt.date.fromisoformat(config.START)
    assert days[-1] == dt.date.fromisoformat(config.CUTOFF)
    assert all(d.weekday() < 5 for d in days)


def test_a_gap_on_a_holiday_takes_its_name():
    lookup = _lookup({"2026-10-01": "National Day"})
    assert missing.classify(dt.date(2026, 10, 1), lookup) == "National Day"


def test_observed_suffix_folds_into_the_same_festival():
    # The same holiday moved off a weekend must not appear as a second reason,
    # or one festival is split across two rows of T3.
    lookup = _lookup({"2026-10-02": "National Day (observed)"})
    assert missing.classify(dt.date(2026, 10, 2), lookup) == "National Day"


def test_chinese_new_year_names_all_fold_into_spring_festival():
    for name in [
        "Chinese New Year (Spring Festival)",
        "Chinese New Year's Eve",
        "Chinese New Year Extended Holiday",
        "Chinese New Year (Spring Festival) (observed)",
    ]:
        lookup = _lookup({"2024-02-12": name})
        assert missing.classify(dt.date(2024, 2, 12), lookup) == "Spring Festival"


def test_two_holidays_on_one_day_report_the_first():
    lookup = _lookup({"2020-10-01": "Mid-Autumn Festival; National Day"})
    assert missing.classify(dt.date(2020, 10, 1), lookup) == "Mid-Autumn Festival"


def test_a_substituted_day_off_is_resolved_to_the_festival_it_bridges():
    """The case that made T3 unreadable before it was fixed.

    China substitutes working weekends around a holiday block, and `holidays`
    names each substituted day after the working day it replaced. Left alone
    those produced forty-odd one-day rows -- "Day off (substituted from
    02/04/2024)" and so on -- which buried the festivals they belong to.
    """
    lookup = _lookup(
        {
            "2024-02-09": "Day off (substituted from 02/04/2024)",
            "2024-02-10": "Chinese New Year (Spring Festival)",
        }
    )
    assert missing.classify(dt.date(2024, 2, 9), lookup) == "Spring Festival"


def test_a_substituted_day_with_no_festival_nearby_is_a_bridge_day():
    lookup = _lookup({"2024-06-03": "Day off (substituted from 06/01/2024)"})
    assert missing.classify(dt.date(2024, 6, 3), lookup) == missing.BRIDGE


def test_adjacency_crosses_a_weekend_because_it_counts_calendar_days():
    """INE's real extra closure before the 2024 Spring Festival.

    Friday 2024-02-09 was closed while the holiday block began on Saturday the
    10th. Stepping by WEEKDAYS would jump from Friday to Monday and miss the
    connection; one calendar day finds it. Here the Friday is not itself in the
    table, so it must come back as an adjacent exchange closure.
    """
    lookup = _lookup({"2024-02-10": "Chinese New Year (Spring Festival)"})
    assert missing.classify(dt.date(2024, 2, 9), lookup) == missing.ADJACENT


def test_a_gap_with_no_holiday_anywhere_near_is_unexplained():
    # The real SC residual: 2019-04-22, a Monday with no Chinese holiday within
    # eight days. It must not be silently absorbed into a neighbouring reason.
    assert missing.classify(dt.date(2019, 4, 22), {}) == missing.UNEXPLAINED


def test_summarise_counts_per_series_and_reason_with_the_shared_schema():
    detail = pl.DataFrame(
        {
            "series": ["SC", "SC", "SC", "Brent"],
            "date": [dt.date(2026, 1, i) for i in (1, 2, 5, 1)],
            "reason": ["National Day", "National Day", "Unexplained", "Good Friday"],
        }
    )
    table = missing.summarise(detail)
    assert table.schema == pl.Schema(missing.T3_SCHEMA)
    sc = table.filter(pl.col("series") == "SC")
    # Commonest reason first, so the table leads with what explains most gaps.
    assert sc["reason"].to_list() == ["National Day", "Unexplained"]
    assert sc["days"].to_list() == [2, 1]


def test_summarise_of_nothing_keeps_the_schema():
    # A vintage where every venue traded every weekday is not an error, and the
    # empty frame must still carry T3's columns rather than being 0x0.
    empty = pl.DataFrame(
        [], schema={"series": pl.String, "date": pl.Date, "reason": pl.String}
    )
    assert missing.summarise(empty).schema == pl.Schema(missing.T3_SCHEMA)


def test_reconciliation_separates_atlantic_gaps_the_panel_must_carry():
    """The check that ties the audit to the panel.

    `panel_daily` is on the Shanghai calendar, so an Atlantic gap becomes a
    carried value only if SC traded that day. A gap on a day SC was also closed
    never becomes a panel row at all. Here Brent has two gaps, one of which SC
    shares, so exactly one is carried.
    """
    detail = pl.DataFrame(
        {
            "series": ["SC", "Brent", "Brent", "WTI"],
            "date": [
                dt.date(2026, 1, 1),
                dt.date(2026, 1, 1),
                dt.date(2026, 1, 2),
                dt.date(2026, 1, 1),
            ],
            "reason": [
                "National Day",
                "New Year's Day",
                "Good Friday",
                "New Year's Day",
            ],
        }
    )
    scalars = missing.reconciliation(detail)
    assert scalars["audit_gaps_brent"] == 2
    assert scalars["audit_carried_brent"] == 1
    assert scalars["audit_closed_everywhere"] == 1
    assert "audit_carried_sc" not in scalars


def test_golden_week_is_attributed_to_national_day_not_the_nearer_festival():
    """The 2020 case that a nearest-festival rule got wrong.

    Mid-Autumn fell on National Day itself in 2020, and the substituted days off
    sit at the end of the block, closer to the lone Mid-Autumn (observed) entry
    than to any National Day entry. Picking the nearest festival therefore
    attributed four Golden Week closures to Mid-Autumn, understating the
    National Day block -- which is one of the two multi-day closures Chapter 3
    relies on. Resolving by which festival accounts for most of the closure run
    gets it right.
    """
    lookup = _lookup(
        {
            "2020-10-01": "Mid-Autumn Festival; National Day",
            "2020-10-02": "National Day",
            "2020-10-03": "National Day",
            "2020-10-05": "National Day (observed)",
            "2020-10-06": "Mid-Autumn Festival (observed)",
            "2020-10-07": "Day off (substituted from 09/27/2020)",
            "2020-10-08": "Day off (substituted from 10/10/2020)",
        }
    )
    for day in ["2020-10-01", "2020-10-07", "2020-10-08"]:
        assert missing.classify(dt.date.fromisoformat(day), lookup) == "National Day"


def test_a_day_naming_one_festival_is_not_second_guessed():
    # Only an ambiguous day consults the run. A day the calendar names once is
    # taken at its word, so a long neighbouring block cannot override it.
    lookup = _lookup(
        {
            "2020-10-02": "National Day",
            "2020-10-05": "National Day",
            "2020-10-06": "Mid-Autumn Festival",
        }
    )
    assert missing.classify(dt.date(2020, 10, 6), lookup) == "Mid-Autumn Festival"


def test_closure_run_steps_over_a_weekend():
    # A block split by a Saturday and Sunday is one closure, not two; without
    # this the run stops short and the dominant festival is miscounted.
    lookup = _lookup(
        {
            "2025-10-01": "National Day",
            "2025-10-02": "National Day",
            "2025-10-03": "National Day",
            "2025-10-06": "Mid-Autumn Festival",
            "2025-10-07": "Day off (substituted from 09/28/2025)",
        }
    )
    run = missing._closure_run(dt.date(2025, 10, 7), lookup)
    assert dt.date(2025, 10, 1) in run
    assert missing.classify(dt.date(2025, 10, 7), lookup) == "National Day"


def test_both_names_on_a_shared_day_are_kept_for_the_run_to_weigh():
    assert missing._families("Mid-Autumn Festival; National Day") == [
        "Mid-Autumn Festival",
        "National Day",
    ]
    assert missing._families("Day off (substituted from 10/10/2020)") == []
