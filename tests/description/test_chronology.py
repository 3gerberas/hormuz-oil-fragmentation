"""Tests for the chronology stage (src.description.chronology), THS-28 / LIT-03.

No test here reads `data/processed/`: those files are gitignored, so a test
that loaded the real panel would fail on a fresh clone.
The panel fixtures are synthetic and each one plants the answer it expects.

Two of these guard defects this table was built to avoid rather than behaviour
that was ever wrong here. `test_a_candidate_break_must_be_an_exact_day` exists
because a month-precision candidate would make `src.breaks.breaks`'s cross-check
vacuous while still reading as coverage, and
`test_the_first_crossing_is_the_first_by_date_not_by_file_order` because the
first row above a threshold is only the first crossing if the frame is sorted,
and nothing about a parquet file guarantees that.
"""

from __future__ import annotations

import datetime as dt

import polars as pl
import pytest

import config
from src.description import chronology


def panel(prices: list[float], start: str = config.BREAK) -> pl.DataFrame:
    """A synthetic post-break panel carrying only what the stage reads."""
    first = dt.date.fromisoformat(start)
    return pl.DataFrame(
        {
            "date": [first + dt.timedelta(days=i) for i in range(len(prices))],
            "brent": prices,
        }
    )


def test_every_source_label_resolves_to_a_citation():
    """A row's `source` is either a known citation, VERIFY, or the panel.

    The acceptance criterion for THS-28 is that every row is cited, so a label
    nobody can follow is the one thing this table must not ship. VERIFY and the
    panel are the two deliberate exceptions and are named, not inferred.
    """
    allowed = set(chronology.SOURCES) | {chronology.VERIFY, chronology.PANEL}
    unknown = {e.source for e in chronology.EVENTS} - allowed
    assert not unknown, f"source labels with no citation: {sorted(unknown)}"


def test_every_citation_key_exists_in_refs_bib():
    """`SOURCES` cannot point at a bibliography entry that is not there.

    Typst renders an unresolved `@key` as a visible error rather than failing
    the build, so a typo here would reach the PDF.
    """
    bib = (config.THESIS / "refs.bib").read_text()
    for label, key in chronology.SOURCES.items():
        assert f"{{{key}," in bib, f"{label} cites {key}, absent from refs.bib"


def test_a_candidate_break_must_be_an_exact_day():
    """A month cannot be compared against a break estimate.

    `candidate_dates` raises rather than returning a vague date, because a flag
    that silently meant "sometime in April" would make the cross-check against
    `src.breaks.breaks` pass while testing nothing.
    """
    assert chronology.candidate_dates()  # the real table has some
    for date in chronology.candidate_dates():
        assert len(date) == chronology.DAY_LENGTH, date

    vague = (chronology.Event("2026-04", "a month", chronology.VERIFY, True),)
    with pytest.raises(ValueError, match="exact days"):
        _in_place(vague, chronology.candidate_dates)


def test_the_break_and_the_cutoff_come_from_config():
    """Neither date is typed into the chronology.

    `ARCHITECTURE.md` invariant 1 keeps every date in `config.py` so that changing `CUTOFF` and
    rerunning the pipeline regenerates every output. A chronology that spelled
    either out would silently disagree with the panel it describes.
    """
    dates = {e.date for e in chronology.EVENTS}
    assert config.BREAK in dates
    assert config.CUTOFF in dates

    break_row = next(e for e in chronology.EVENTS if e.date == config.BREAK)
    assert break_row.candidate_break, "the pre-registered break must be a candidate"


def test_landmarks_are_derived_from_the_panel():
    """The three price landmarks follow the data, not a typed value.

    Proposal §5 states all three and mis-dates all three, which is why they are
    computed here. Planting a different peak must move the row.
    """
    frame = panel([90.0, 101.0, 118.0, 80.0, 70.0])
    found = chronology.landmarks(frame)

    assert found["chron_brent_first_100"] == {"date": "2026-03-03", "level": 101.0}
    assert found["chron_brent_post_max"] == {"date": "2026-03-04", "level": 118.0}
    assert found["chron_brent_post_min"] == {"date": "2026-03-06", "level": 70.0}


def test_the_first_crossing_is_the_first_by_date_not_by_file_order():
    """Shuffling the panel must not change which crossing is reported.

    `filter(...).head(1)` returns the first matching ROW, which is the first
    crossing only once the frame is sorted. The stage sorts; this pins it.
    """
    ordered = panel([90.0, 101.0, 90.0, 105.0])
    shuffled = ordered.reverse()

    assert (
        chronology.landmarks(shuffled)["chron_brent_first_100"]
        == chronology.landmarks(ordered)["chron_brent_first_100"]
    )


def test_a_landmark_outside_the_post_break_window_is_ignored():
    """The window is the post-break sample, not the whole panel.

    A pre-war price above $100 would otherwise be reported as the closure's
    first crossing, which is the window-versus-difference confusion that put a
    wrong number in T4 once already (`docs/logs/errata.md` §1).
    """
    pre_war = panel([150.0, 150.0], start="2018-03-26")
    post = panel([90.0, 101.0])
    frame = pl.concat([pre_war, post])

    found = chronology.landmarks(frame)
    assert found["chron_brent_first_100"]["date"] == "2026-03-03"
    assert found["chron_brent_post_max"]["level"] == 101.0


def test_the_table_is_sorted_and_every_row_is_complete():
    """T5 reads in date order and no cell is empty."""
    table = chronology.build(panel([90.0, 101.0, 118.0, 70.0]))

    assert table["date"].to_list() == sorted(table["date"].to_list())
    assert table["candidate_break"].is_in(["yes", "no"]).all()
    for column in table.columns:
        assert table[column].null_count() == 0, column
        assert all(str(v).strip() for v in table[column]), column


def _in_place(events, call):
    """Run `call` with `chronology.EVENTS` replaced by `events`.

    A plain monkeypatch fixture would do, but this keeps the substitution next
    to the one test that needs it rather than in a fixture read from elsewhere.
    """
    original = chronology.EVENTS
    chronology.EVENTS = events
    try:
        return call()
    finally:
        chronology.EVENTS = original
