"""T5, the event chronology (THS-28 / LIT-03).

    uv run -m src.run_all --stage chronology

Chapter 3 §3.4's table: what happened between the first air strikes and the
data cutoff, with a source on every row. It is read twice over. A reader uses
it as the narrative of the window the thesis analyses; `src.breaks.break_compare` uses the
rows flagged `candidate_break` as the dates a structural-break test is expected
to find, set against the breaks `src.breaks.breaks` detects.

**Why this is a stage when it reads nothing from `data/raw/`.** Every other
entry in `run_all.STAGES` rebuilds an output from the archive. This one's input
is the bibliography plus the processed panel. It is registered anyway, because
the alternative is a hand-maintained CSV under `reports/thesis/tables/`, and
that directory is generated-only: a table nothing regenerates cannot be checked
against its sources and drifts silently. `ARCHITECTURE.md` §9 carries
the exception.

**Three kinds of row, and the difference is the point.** (A fourth row, the
data cutoff, is labelled `PANEL` but is not derived from it: it restates
`config.CUTOFF` so the table ends where the sample does.)

*Cited.* A geopolitical or market-structure event, taken from a source that is
in `refs.bib` and that was read rather than inferred. `SOURCES` maps the short
label in the table to the citation key, and `tests/description/test_chronology.py` checks
every key resolves in `refs.bib`.

*Computed.* A price landmark, whose date and level come from
`panel_daily.parquet` rather than from a source. Proposal §5 types its price
levels into the chronology, and every one of the three landmarks it states is
mis-dated (see below), which is exactly what `ARCHITECTURE.md` invariant 6 forbids a manuscript
from doing. A date this pipeline can
derive is derived, and the level is published through `numbers.json` rather
than written into the `event` text -- a computed number inside a generated table's
prose column is still a typed number. (The cited rows do quote published figures
in their text; those are the source's numbers, carried with its citation, which
`ARCHITECTURE.md` invariant 6 exempts.)

*VERIFY.* An event whose only primary source is the IEA *Oil Market Report* or
a Platts subscriber note, neither of which is available to this project. The row
is kept because dropping it would make the chronology read as though nothing
happened on that date, and marked so no reader mistakes it for sourced. These
are owed by THS-32's citation pass and registered in `docs/logs/errata.md` §3.
The marker is the same word `refs.bib` already uses in `note = {VERIFY: ...}`.

**Corrections to proposal §5, which this table does not reproduce.** §5's
chronology was written before any of its sources had been read against it. Six
of its rows are wrong, recorded in `docs/logs/errata.md` §1 and in
`docs/research/2026-10-09/event_chronology.md`:

- "8 Mar 2026 | Brent passes \\$100" -- 8 March 2026 was a Sunday. The front
  month first settles above \\$100 on 12 March.
- "29 Apr 2026 | Brent intraday high \\$118" -- 29 April settles at \\$118.03,
  but the post-break peak settlement is \\$118.35 on 31 March. The panel holds
  settlements, not intraday prices, so the peak is reported as a settlement.
- "26 Jun 2026 | Brent low \\$72" -- 26 June settles at \\$71.99, but the
  post-break low is \\$71.57 on 1 July.
- "17 Jun 2026 | US-Iran Memorandum of Understanding" -- the EIA dates the
  signing to **18 June**.
- "Sep 2026 | Brent about \\$97, WTI about \\$92" -- September's mean Brent
  settlement is \\$101.87 and the cutoff settles at \\$103.53.
- "Platts suspends Dubai MOC nominations for cargoes requiring Hormuz transit"
  -- Platts **reduced the eligible basket from five grades to two**, Murban and
  Oman. A narrower basket is not a suspension, and the mechanism matters: with
  Upper Zakum gone the assessment skewed higher.

**The break date is not the closure date on every account.** `config.BREAK` is
2 March 2026, the IRGC's announcement. The EIA writes that the strait had been
"effectively closed since February 28 when the conflict began". Both dates are
in the table, the pre-registered one is flagged, and §7 fixes the split, so
nothing here revisits it.
"""

from __future__ import annotations

from typing import NamedTuple

import polars as pl

import config
from src.common import outputs
from src.description.descriptives import WINDOWS, panel

#: The short label a row carries in the `source` column, mapped to its
#: `refs.bib` key. Labels rather than keys appear in the table because a reader
#: of the thesis sees the table and not the bibliography file; the keys are
#: cited in §3.4's caption. `VERIFY` and `PANEL` are deliberately absent -- they
#: are not citations, and `tests/description/test_chronology.py` asserts every other label
#: resolves here and that every key here exists in `refs.bib`.
SOURCES: dict[str, str] = {
    "OEF 149, Tchilinguirian": "tchilinguirian2026brentdubai",
    "OEF 149, Fattouh": "fattouh2026benchmarks",
    "OEF 149, Fattouh & Economou": "fattouh2026shock",
    "EIA STEO, July 2026": "eia2026steo",
    "Aluigi et al.": "aluigi2026illiquid",
    "Al Jazeera": "aljazeera2026closed",
}

#: An event whose primary source this project does not hold. See the module
#: docstring: kept rather than dropped, and marked rather than implied.
VERIFY = "VERIFY"

#: A row whose date and level this pipeline derives from the panel.
PANEL = "This thesis, panel_daily"

#: The round-number Brent level whose first crossing T5 dates, in $/bbl.
#: Published as `chron_brent_threshold` so the prose quotes it rather than
#: retyping it, and interpolated into the row's text for the same reason.
BRENT_THRESHOLD = 100

#: Length of an ISO day, `YYYY-MM-DD`. A `YYYY-MM` string is shorter, which is
#: how `candidate_dates` tells a day from a month.
DAY_LENGTH = len("YYYY-MM-DD")


class Event(NamedTuple):
    """One chronology row: when, what, on whose authority, and its test role."""

    date: str
    event: str
    source: str
    candidate_break: bool


#: The curated rows, in the order they are written rather than sorted; `build`
#: sorts. `date` is a string, not a date, because several sources give a month
#: and no day -- "Following the de facto closure" (OEF 149 p. 40) for the Platts basket cut,
#: "in April" for the Dubai convergences. A `YYYY-MM` row sorts ahead of that
#: month's dated rows, which is a prefix comparison falling out for free and
#: reads correctly: the month-level fact frames the days inside it.
#:
#: `candidate_break` is true only for an exact date. A month cannot be handed to
#: a break test, and `candidate_dates` asserts the invariant rather than
#: trusting it.
EVENTS: tuple[Event, ...] = (
    Event(
        "2026-02-02",
        "Reference date for a calm market in the independent option-pricing study",
        "Aluigi et al.",
        False,
    ),
    Event(
        "2026-02-28",
        "The United States and Israel begin military operations against Iran",
        "OEF 149, Tchilinguirian",
        True,
    ),
    Event(
        config.BREAK,
        "An adviser to the IRGC's commander says the Strait is closed and that "
        "any ship trying to pass will be set ablaze; the break date this thesis "
        "is split on",
        "Al Jazeera",
        True,
    ),
    Event(
        "2026-03",
        "Platts cuts the Dubai basket from five eligible grades to two, Murban "
        "and Oman, as shipping disruption blocks nomination; with Upper Zakum "
        "gone the assessment skews higher",
        "OEF 149, Tchilinguirian",
        False,
    ),
    Event(
        "2026-03",
        "GCC crude production falls from 19.1 to 11.1 mb/d month on month and "
        "exports of crude and products fall 48 per cent",
        "OEF 149, Fattouh & Economou",
        False,
    ),
    Event(
        "2026-03",
        "The Dubai physical premium to the second-month swap peaks as Asian "
        "buyers scramble for prompt Gulf barrels",
        "OEF 149, Tchilinguirian",
        False,
    ),
    Event(
        "2026-03",
        "Platts consults on Dubai deliverability and suspends the negative "
        "Murban quality adjustment",
        VERIFY,
        False,
    ),
    Event(
        "2026-04-08",
        "Ceasefire and partial reopening; Iran conditions passage on its own "
        "coordinated route",
        "OEF 149, Fattouh & Economou",
        True,
    ),
    Event(
        "2026-04",
        "Only Oman appears in Dubai convergences, setting the benchmark alone",
        "OEF 149, Tchilinguirian",
        False,
    ),
    Event(
        "2026-04",
        "The United Arab Emirates leaves OPEC during the conflict",
        "OEF 149, Tchilinguirian",
        False,
    ),
    Event(
        "2026-04",
        "Iran restricts most passage through the Strait again",
        VERIFY,
        False,
    ),
    Event(
        "2026-04-21",
        "Reference date for a highly stressed market in the independent "
        "option-pricing study",
        "Aluigi et al.",
        False,
    ),
    Event(
        "2026-05",
        "EIA-estimated closure-related shut-ins peak at 11.2 mb/d",
        "EIA STEO, July 2026",
        False,
    ),
    Event(
        "2026-05-26",
        "Later reference date in the independent option-pricing study",
        "Aluigi et al.",
        False,
    ),
    Event(
        "2026-06-18",
        "The United States and Iran sign a memorandum of understanding to end "
        "the conflict and open the Strait",
        "EIA STEO, July 2026",
        True,
    ),
    Event(
        "2026-09",
        "Renewed strikes on Gulf energy infrastructure",
        VERIFY,
        False,
    ),
    Event(
        config.CUTOFF,
        "Data cutoff; the thesis analyses a window, not a finished event",
        PANEL,
        False,
    ),
)

T5_SCHEMA = {
    "date": pl.String,
    "event": pl.String,
    "source": pl.String,
    "candidate_break": pl.String,
}


class Landmark(NamedTuple):
    """A price landmark the panel dates, with the keys it publishes."""

    key: str
    event: str


#: The three Brent landmarks worth a row. Each is derived, never typed: proposal
#: §5 states all three and mis-dates all three. `key` prefixes the two
#: `numbers.json` entries the row publishes, `<key>_date` and `<key>`.
LANDMARKS: tuple[Landmark, ...] = (
    Landmark(
        "chron_brent_first_100",
        f"Brent front month first settles above ${BRENT_THRESHOLD}/bbl",
    ),
    Landmark(
        "chron_brent_post_max",
        "Brent front month reaches its highest post-break settlement",
    ),
    Landmark(
        "chron_brent_post_min",
        "Brent front month reaches its lowest post-break settlement",
    ),
)


def post_break(frame: pl.DataFrame) -> pl.DataFrame:
    """`frame`'s post-break rows that carry a Brent settlement.

    The window is read from `src.description.descriptives.WINDOWS`, so a landmark here and a
    statistic there are drawn from the same days by construction. Unlike that
    module this one keeps the opening observation: a landmark is a level, not a
    difference, so nothing reaches back past the window's first day.
    """
    start, end = WINDOWS["post-break"]
    return frame.filter(
        pl.col("date").is_between(
            pl.lit(start).str.to_date(), pl.lit(end).str.to_date()
        )
    ).drop_nulls("brent")


def landmarks(frame: pl.DataFrame) -> dict[str, dict[str, object]]:
    """Each `LANDMARKS` entry resolved against the panel, keyed by `key`.

    Returns the date and the settlement for every landmark. The first crossing
    is the first row above the threshold in date order, not the first above it
    in the file, so the result does not depend on the panel's sort.
    """
    rows = post_break(frame).sort("date")
    first_100 = rows.filter(pl.col("brent") > BRENT_THRESHOLD).head(1)
    if first_100.is_empty():
        raise SystemExit(
            "no post-break Brent settlement above the threshold: the chronology's first "
            "crossing row has nothing to report, which means the panel or the "
            "window changed and this landmark needs rewriting rather than "
            "silently dropping."
        )
    chosen = {
        "chron_brent_first_100": first_100,
        "chron_brent_post_max": rows.sort("brent", descending=True).head(1),
        "chron_brent_post_min": rows.sort("brent").head(1),
    }
    return {
        key: {"date": str(row["date"][0]), "level": round(row["brent"][0], 2)}
        for key, row in chosen.items()
    }


def build(frame: pl.DataFrame | None = None) -> pl.DataFrame:
    """T5: every curated row plus the three panel-dated price landmarks."""
    if frame is None:
        frame = panel()
    resolved = landmarks(frame)
    computed = tuple(
        Event(resolved[mark.key]["date"], mark.event, PANEL, False)
        for mark in LANDMARKS
    )
    rows = [
        {
            "date": e.date,
            "event": e.event,
            "source": e.source,
            "candidate_break": "yes" if e.candidate_break else "no",
        }
        for e in sorted(EVENTS + computed, key=lambda e: e.date)
    ]
    return pl.DataFrame(rows, schema=T5_SCHEMA)


def candidate_dates() -> tuple[str, ...]:
    """The exact dates a break test is expected to find, for `src.breaks.break_compare`.

    Raises if a `candidate_break` row carries a month rather than a day. A month
    cannot be compared against a break estimate, and a flag that silently meant
    "sometime in April" would make that cross-check vacuous -- the failure mode
    `docs/logs/errata.md` §1 keeps recording.
    """
    dates = tuple(e.date for e in EVENTS if e.candidate_break)
    vague = [d for d in dates if len(d) != DAY_LENGTH]
    if vague:
        raise ValueError(
            f"candidate break dates must be exact days, got {vague}. Either "
            "give the row a day or clear its candidate_break flag."
        )
    return dates


def main() -> None:
    frame = panel()
    table = build(frame)
    resolved = landmarks(frame)
    cited = table.filter(~pl.col("source").is_in([VERIFY, PANEL]))
    for row in table.iter_rows(named=True):
        print(f"  {row['date']:10s} {row['source']:28s} {row['event'][:58]}")
    print(
        f"T5: {table.height} events, {cited.height} cited, "
        f"{table.filter(pl.col('source') == VERIFY).height} awaiting a source, "
        f"{len(candidate_dates())} candidate break dates"
    )
    outputs.write_table(5, "event_chronology", table)
    outputs.update_numbers(
        {
            "chron_events_n": table.height,
            "chron_cited_n": cited.height,
            "chron_verify_n": table.filter(pl.col("source") == VERIFY).height,
            "chron_candidates_n": len(candidate_dates()),
            "chron_brent_threshold": BRENT_THRESHOLD,
            **{f"{key}_date": value["date"] for key, value in resolved.items()},
            **{key: value["level"] for key, value in resolved.items()},
        }
    )


if __name__ == "__main__":
    main()
