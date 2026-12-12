"""T3, the missing-data audit (THS-23 / DATA-07).

    uv run -m src.ingest.missing

Answers the three questions the issue asks of every gap: how many, where, and
why. A gap here is a **calendar weekday inside the sample window on which a
venue did not trade**, which is the only definition under which the three
series can be compared -- each exchange keeps its own calendar, so "missing"
is meaningless until a common reference is named.

**Why a holiday table is needed at all.** Counting gaps needs only our own
data. Explaining them does not: `src.ingest.rolls`, `src.ingest.currency` and `src.ingest.sc_series`
all record the same limitation, that this repo had no holiday calendar, and an
audit whose `why` column read "unknown" for every row would not be an audit.
The `holidays` package supplies the Chinese, US and UK public-holiday
calendars, and attribution turns out to be nearly complete -- which is what
makes the handful of residuals worth reporting rather than rounding away.

**Public holidays are not exchange holidays**, so some closures fall outside
any national calendar. Two patterns appear, and both are classified rather than
hidden:

- A venue closes on a weekday *adjacent* to a holiday block, extending it. INE
  does this before the Spring Festival.
- A venue closes for a one-off event no calendar carries, such as a national
  day of mourning.

Anything still unexplained is labelled so, and the count is published: an
unexplained closure may be a genuine exchange decision or a hole in the
vendor's history, and the two cannot be told apart from price data alone.

The table is a SUMMARY, one row per series and reason, because Chapter 3 is
prose and a per-date listing of every gap would run to hundreds of rows.
`gap_detail()` returns that per-date frame for a notebook to inspect (D-012).
"""

from __future__ import annotations

import datetime as dt

import holidays
import polars as pl

import config
from src.common import outputs
from src.ingest import data, snapshot

# The three system variables, and whose public holidays could close each one.
# SC is read from the full contract listing because its distinct dates ARE the
# exchange's trading days; `SC0` would give the same dates but is the main
# contract series kept only as evidence for D-009.
VENUES: dict[str, tuple[str, tuple[str, ...]]] = {
    "SC": ("SC_ALL", ("CN",)),
    "Brent": ("BZ=F", ("US", "GB")),
    "WTI": ("CL=F", ("US", "GB")),
}

T3_SCHEMA = {
    "series": pl.String,
    "reason": pl.String,
    "days": pl.Int64,
}

UNEXPLAINED = "Unexplained"
ADJACENT = "Exchange closure adjacent to a holiday"
BRIDGE = "Holiday bridge day"

# A weekend inside a closure run is not a break in it: no venue trades then, so
# walking outward from a holiday must step over Saturday and Sunday to reach the
# rest of the block. Used by `_closure_run`.
WEEKEND = (5, 6)

# `holidays` names each substituted day after the WORKING day it replaced --
# "Day off (substituted from 02/04/2024)" -- which is correct bookkeeping and
# useless as a reason: it produced 40-odd one-day rows, one per substitution,
# and buried the festivals they belong to. These are resolved to their parent
# festival instead, by `_family`.
SUBSTITUTED = "Day off (substituted"

# Chinese New Year is reported under several names that are one festival for
# our purposes. Anything not listed keeps the package's own name, so a holiday
# this map has not seen appears under its real label rather than joining an
# anonymous "other" bucket.
REASON_NAMES = {
    "Chinese New Year (Spring Festival)": "Spring Festival",
    "Chinese New Year's Eve": "Spring Festival",
    "Chinese New Year Extended Holiday": "Spring Festival",
    "Tomb-Sweeping Day": "Qingming Festival",
}


def _families(name: str) -> list[str]:
    """Every festival `name` refers to, normalised; empty for a substituted day.

    Two shapes are normalised away. An `(observed)` suffix marks the same
    festival moved off a weekend. A `;` joins two holidays that fall on one day,
    and BOTH are returned rather than only the first: in 2020 Mid-Autumn fell on
    National Day itself, and picking whichever the package happened to list
    first attributed the whole Golden Week closure to the wrong festival. Which
    of them closed the exchange is decided by `_dominant`, from the shape of the
    closure, not by the order of a string.

    A substituted day off names the working day it replaced and so identifies no
    festival at all, which is what the empty list signals to the caller.
    """
    if name.startswith(SUBSTITUTED):
        return []
    parts = [p.strip().removesuffix(" (observed)") for p in name.split(";")]
    return [REASON_NAMES.get(p, p) for p in parts if p]


def _closure_run(day: dt.date, lookup: dict[dt.date, str]) -> list[dt.date]:
    """The unbroken run of closed days containing `day`.

    Walks outward while the next date is either a holiday or a weekend, so a
    block spanning a weekend stays one run. China schedules substituted days off
    at the edges of a block, which is why the run has to be followed rather than
    a fixed window searched: the 2020 National Day block ran 1 to 8 October with
    its substituted days last, further from the National Day entries than the
    Mid-Autumn entry sitting in the middle of it.
    """
    run = [day]
    for direction in (-1, 1):
        probe = day + dt.timedelta(days=direction)
        while probe in lookup or probe.weekday() in WEEKEND:
            if probe in lookup:
                run.append(probe)
            probe += dt.timedelta(days=direction)
    return run


def _dominant(day: dt.date, lookup: dict[dt.date, str]) -> str | None:
    """The festival accounting for most days of `day`'s closure run.

    The rule that decides both ambiguous cases: a day carrying two festival
    names, and a substituted day off carrying none. Counting days within the run
    asks which festival the closure is actually *for*, which is the question the
    audit means, instead of which holiday happens to be nearest on the calendar.
    Ties break on the name so the answer is stable across runs.
    """
    counts: dict[str, int] = {}
    for member in _closure_run(day, lookup):
        for family in _families(lookup.get(member, "")):
            counts[family] = counts.get(family, 0) + 1
    if not counts:
        return None
    return min(counts, key=lambda f: (-counts[f], f))


def weekdays() -> list[dt.date]:
    """Every Monday-to-Friday calendar day in the sample window.

    The reference against which a gap is defined. Weekends are excluded because
    no venue here trades them: the window holds 888 weekend days, and counting
    those as gaps would treble the total and bury the real ones.
    """
    start = dt.date.fromisoformat(config.START)
    end = dt.date.fromisoformat(config.CUTOFF)
    days = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
    return [d for d in days if d.weekday() < 5]


def traded(series: str, download_date: str) -> set[dt.date]:
    """The dates `series` actually traded, from the archived raw file."""
    series_id, _ = VENUES[series]
    rows = data.observed(data.by_id(series_id), download_date)
    return set(rows["date"].to_list())


def holiday_names(countries: tuple[str, ...], years: range) -> dict[dt.date, str]:
    """Public holidays for `countries`, merged into one date-to-name lookup.

    A date observed in more than one country keeps the first country's name;
    the audit only needs to know that *a* holiday explains the closure, not to
    reconcile two national labels for the same day.
    """
    merged: dict[dt.date, str] = {}
    for country in countries:
        for day, name in holidays.country_holidays(country, years=years).items():
            merged.setdefault(day, name)
    return merged


def classify(gap: dt.date, lookup: dict[dt.date, str]) -> str:
    """Why `gap` is a gap: a named holiday, an adjacent closure, or unexplained.

    Adjacency is measured in CALENDAR days rather than weekdays, deliberately.
    INE's extra closure before the 2024 Spring Festival fell on Friday 9
    February while the holiday block began on Saturday the 10th; a weekday step
    would have skipped the weekend and missed the connection, where a one-day
    calendar step finds it.

    A day the calendar names ambiguously -- two festivals at once, or a
    substituted day off naming none -- is resolved by `_dominant` from the
    closure run, not from calendar proximity. See that function for why.
    """
    if gap in lookup:
        families = _families(lookup[gap])
        if len(families) == 1:
            return families[0]
        # Either two festivals on one day, or a substituted day off naming none.
        # Both are answered by the shape of the closure run around it.
        return _dominant(gap, lookup) or BRIDGE
    neighbours = (gap - dt.timedelta(days=1), gap + dt.timedelta(days=1))
    if any(n in lookup for n in neighbours):
        return ADJACENT
    return UNEXPLAINED


def gap_detail(download_date: str | None = None) -> pl.DataFrame:
    """One row per series and missing weekday, with its reason.

    The per-date frame behind T3. Returned rather than written: a notebook can
    plot or filter it (D-012), while the thesis ships the summary.
    """
    if download_date is None:
        resolution = snapshot.resolve([sid for sid, _ in VENUES.values()])
        print(snapshot.describe(resolution))
        download_date = resolution["date"]
    universe = weekdays()
    years = range(universe[0].year, universe[-1].year + 1)
    rows = []
    for series, (_, countries) in VENUES.items():
        open_days = traded(series, download_date)
        lookup = holiday_names(countries, years)
        rows += [
            {"series": series, "date": day, "reason": classify(day, lookup)}
            for day in universe
            if day not in open_days
        ]
    return pl.DataFrame(
        rows, schema={"series": pl.String, "date": pl.Date, "reason": pl.String}
    ).sort("series", "date")


def summarise(detail: pl.DataFrame) -> pl.DataFrame:
    """T3: gap counts per series and reason, commonest reason first."""
    if detail.is_empty():
        return pl.DataFrame([], schema=T3_SCHEMA)
    return (
        detail.group_by("series", "reason")
        .agg(pl.len().alias("days"))
        .sort("series", "days", "reason", descending=[False, True, False])
        .select(T3_SCHEMA.keys())
        .cast(T3_SCHEMA)
    )


def _dates(detail: pl.DataFrame, reason: str) -> str:
    """The distinct dates carrying `reason`, as one comma-separated label.

    A label rather than a list because `numbers.json` feeds Typst's `#num`,
    which prints a scalar; the prose needs to name these days and nothing in
    the manuscript may be a typed date (§9).
    """
    days = detail.filter(pl.col("reason") == reason)["date"].unique().sort()
    return ", ".join(str(d) for d in days)


def reconciliation(detail: pl.DataFrame) -> dict:
    """Scalars tying the audit to the panel the pipeline actually builds.

    The check that matters: an Atlantic gap only becomes a carried value in
    `panel_daily` if SC traded that day, because the panel is on the Shanghai
    calendar. So each Atlantic series' gap count, less the days on which no
    venue traded, must equal its `*_filled` count in the panel. If these drift
    apart, either the audit or the panel is wrong about the calendar, and the
    two were built from the same raw files by different code paths.
    """
    universe = set(weekdays())
    by_series = {
        s: set(detail.filter(pl.col("series") == s)["date"].to_list()) for s in VENUES
    }
    closed_everywhere = set.intersection(*by_series.values())
    scalars = {
        "audit_weekdays": len(universe),
        "audit_closed_everywhere": len(closed_everywhere),
        # Two counts, because they differ and the difference is informative: a
        # single closure can affect more than one venue, and 2018-12-05 closed
        # both Atlantic exchanges. Reporting only the venue-days beside a list
        # of dates would read as a miscount.
        "audit_unexplained": int((detail["reason"] == UNEXPLAINED).sum()),
        "audit_unexplained_days": detail.filter(pl.col("reason") == UNEXPLAINED)[
            "date"
        ].n_unique(),
        # The residual dates themselves, so Chapter 3 names them without any
        # date being typed into the manuscript (§9). They are few by
        # construction -- a long list here would mean the attribution failed.
        "audit_unexplained_dates": _dates(detail, UNEXPLAINED),
        "audit_adjacent_dates": _dates(detail, ADJACENT),
    }
    for series, gaps in by_series.items():
        key = series.lower()
        scalars[f"audit_gaps_{key}"] = len(gaps)
        if series != "SC":
            # The gaps that land on an SC trading day, which is what the panel
            # has to carry forward.
            scalars[f"audit_carried_{key}"] = len(gaps - by_series["SC"])
    return scalars


def main() -> None:
    detail = gap_detail()
    table = summarise(detail)
    for row in table.iter_rows(named=True):
        print(f"  {row['series']:6s} {row['days']:>4}  {row['reason']}")
    scalars = reconciliation(detail)
    print(
        f"T3: {table.height} series-reason rows over "
        f"{scalars['audit_weekdays']} weekdays; "
        f"{scalars['audit_unexplained']} gaps unexplained"
    )
    unexplained = detail.filter(pl.col("reason") == UNEXPLAINED)
    for row in unexplained.iter_rows(named=True):
        print(f"  unexplained: {row['series']} {row['date']}")
    outputs.write_table(3, "missing_data", table)
    outputs.update_numbers(scalars)


if __name__ == "__main__":
    main()
