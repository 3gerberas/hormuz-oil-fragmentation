"""T1, the data sources table (THS-22 / WRT-02).

    uv run -m src.ingest.data

One row per raw series the thesis reads, with its role in the design, its
vendor identifier, and the coverage actually present in the archived files
rather than the coverage requested. Those last three columns are the reason
this is generated rather than typed: a hand-written sources table drifts the
moment a vendor's publication lag moves, and `ARCHITECTURE.md` invariant 6 forbids a number
typed into the manuscript in any case.

**Coverage is measured over non-null observations, not rows.** The FRED series
return a row for every calendar weekday with the value left empty on holidays,
so counting rows would credit `DEXCHUS` with 2,237
observations when 95 of them are blanks. Counting the dates where a price
actually exists is what the prose means by an observation. The blanks are
interior holidays, not trailing padding: each FRED file simply ENDS before the
cutoff, which is what makes the release lag visible in the `last_obs` column.

`SC_ALL` is counted in contract-days rather than trading days, because it is the
full per-contract listing -- every contract INE quoted on every day -- and the
one front-line series built from it is this thesis's own construction, not a
vendor series. The `unit` column carries that distinction so the observation
counts are not read as comparable across rows.
"""

from __future__ import annotations

from typing import NamedTuple

import polars as pl

import config
from src.common import outputs
from src.ingest import snapshot
from src.ingest.sc_series import normalise_dates


class Source(NamedTuple):
    """One raw series: what it is in the design, and where it comes from."""

    series: str
    role: str
    instrument: str
    series_id: str
    vendor: str
    stem: str
    date_col: str
    value_col: str
    unit: str


# The design's own ordering: the three system variables first (`PROPOSAL.md` §6.2,
# N = 3), then the conversion rate the SC leg needs, then the spot series that
# are robustness-only and are labelled as such wherever they appear (§6 rule 1).
# `SC0` is listed because it was downloaded and used -- it is the evidence for
# D-009, that akshare's main-contract series is not the nearest -- not because
# any reported result rests on it.
SOURCES: tuple[Source, ...] = (
    Source(
        "Brent",
        "System variable",
        "Futures, NYMEX Brent Last Day Financial",
        "BZ=F",
        "yfinance",
        "brent_futures",
        "Date",
        "Close",
        "trading days",
    ),
    Source(
        "WTI",
        "System variable",
        "Futures, NYMEX light sweet front month",
        "CL=F",
        "yfinance",
        "wti_futures",
        "Date",
        "Close",
        "trading days",
    ),
    Source(
        "Shanghai SC",
        "System variable",
        "Futures, INE, every listed contract",
        "SC_ALL",
        "akshare",
        "sc_all_contracts",
        "date",
        "settle",
        "contract-days",
    ),
    Source(
        "Shanghai SC, main contract",
        "Cross-check only (D-009)",
        "Futures, INE main contract",
        "SC0",
        "akshare",
        "sc_main",
        "日期",
        "收盘价",
        "trading days",
    ),
    Source(
        "CNY per USD",
        "Currency conversion",
        "Exchange rate, noon New York",
        "DEXCHUS",
        "FRED",
        "cny_usd_fx",
        "observation_date",
        "DEXCHUS",
        "business days",
    ),
    Source(
        "Brent, spot",
        "Robustness only",
        "Spot assessment",
        "DCOILBRENTEU",
        "FRED",
        "brent_spot",
        "observation_date",
        "DCOILBRENTEU",
        "business days",
    ),
    Source(
        "WTI, spot",
        "Robustness only",
        "Spot assessment",
        "DCOILWTICO",
        "FRED",
        "wti_spot",
        "observation_date",
        "DCOILWTICO",
        "business days",
    ),
)

T1_SCHEMA = {
    "series": pl.String,
    "role": pl.String,
    "instrument": pl.String,
    "series_id": pl.String,
    "vendor": pl.String,
    "first_obs": pl.String,
    "last_obs": pl.String,
    "observations": pl.Int64,
    "unit": pl.String,
}


def observed(source: Source, download_date: str) -> pl.DataFrame:
    """`source`'s archived rows that carry a value, with a real `date` column.

    The single place that knows how to read one of these raw files. The date
    column is renamed to `date` and handed to `src.ingest.sc_series.normalise_dates`,
    which already knows the exchange feed reports its date as the integer
    `20180326` rather than a date; re-deriving that here would be a second copy
    of the same conversion. Rows whose value is null are dropped, so a caller
    counting or collecting dates never has to remember that the FRED files pad
    non-trading days with blanks.

    `src.ingest.missing` reads the traded-day sets from here rather than reopening the
    files, so the audit and T1 can never disagree about what a series contains.
    """
    path = config.raw_dir(download_date) / f"{source.stem}.csv"
    return (
        pl.read_csv(path, try_parse_dates=True)
        .rename({source.date_col: "date"})
        .pipe(normalise_dates)
        .filter(pl.col(source.value_col).is_not_null())
    )


def coverage(source: Source, download_date: str) -> dict:
    """First date, last date and count of NON-NULL observations for `source`."""
    rows = observed(source, download_date)
    return {
        "first_obs": str(rows["date"].min()),
        "last_obs": str(rows["date"].max()),
        "observations": rows.height,
    }


def by_id(series_id: str) -> Source:
    """The declared `Source` for a series id, so callers name it once."""
    return next(s for s in SOURCES if s.series_id == series_id)


def build(download_date: str | None = None) -> pl.DataFrame:
    """T1: every raw series with its role and its measured coverage."""
    if download_date is None:
        resolution = snapshot.resolve([s.series_id for s in SOURCES])
        print(snapshot.describe(resolution))
        download_date = resolution["date"]
    rows = [
        {
            "series": s.series,
            "role": s.role,
            "instrument": s.instrument,
            "series_id": s.series_id,
            "vendor": s.vendor,
            **coverage(s, download_date),
            "unit": s.unit,
        }
        for s in SOURCES
    ]
    return pl.DataFrame(rows, schema=T1_SCHEMA)


def main() -> None:
    table = build()
    for row in table.iter_rows(named=True):
        print(
            f"  {row['series_id']:14s} {row['observations']:>6} {row['unit']:14s} "
            f"{row['first_obs']} to {row['last_obs']}"
        )
    system = table.filter(pl.col("role") == "System variable")
    print(
        f"T1: {table.height} series, {system.height} of them system variables "
        f"({', '.join(system['series_id'])})"
    )
    outputs.write_table(1, "data_sources", table)
    # `sample_start`/`sample_end` publish the config window so Chapter 3 quotes
    # the dates through numbers.json rather than typing them (§5, §9).
    outputs.update_numbers(
        {
            "sample_start": config.START,
            "sample_end": config.CUTOFF,
            "system_series_n": system.height,
            # Per-series counts are not published as scalars: T1 already carries
            # every one of them, and a key nothing quotes is dead weight the
            # completeness check would still have to carry. `fx_last_obs` is the
            # exception, because the prose names that date specifically to
            # explain the exchange rate's publication lag.
            "fx_last_obs": table.filter(pl.col("series_id") == "DEXCHUS")["last_obs"][
                0
            ],
        }
    )


if __name__ == "__main__":
    main()
