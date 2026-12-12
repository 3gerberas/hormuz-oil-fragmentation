"""Aligned daily and weekly panels (THS-21 / DATA-06).

    uv run -m src.ingest.panels

Produces FOUR panels, in two pairs, because the thesis has two incompatible
jobs and one panel cannot serve both (decision log D-007, D-016):

- **`panel_daily` / `panel_weekly`** -- ours. The Shanghai calendar is the
  reference, nulls are preserved and a short gap may be bridged at most
  `config.FILL_CAP` days (`ARCHITECTURE.md` invariant 3). This is what Chapters 4-6
  estimate on.
- **`panel_ffr_daily` / `panel_ffr_weekly`** -- faithful to the study being
  replicated, which did something different and does not say so. These exist
  so Gate 2 compares like with like, and so the unit-root, lag-order, rank and
  error-correction stages (T6 to T9) can estimate on the panel Gate 2 does, and
  the alpha reconciliation (T10) can use it as its forward-filled arm
  (D-033, D-034, D-035, D-036).

**Why the FFR pair is not simply ours truncated.** The forensic reconstruction
(`docs/research/2026-09-27/ffr_replication.md`) establishes three things about
FFR's panel, none of them stated in the paper:

1. There is **no calendar alignment at all**. 261 daily observations in its test
   window is exactly the count of Monday-to-Friday calendar days, while ICE
   traded roughly 253 days and INE far fewer, so non-trading days are present
   with carried values -- Datastream padding, not an intersection.
2. The weekly series is the **Monday** observation, not a Friday close and not
   an average. Six values decoded from its Figure 1 are cent-exact against
   `BZ=F`/`CL=F` Mondays, and its test window holds 52 Mondays (the paper says
   52) against 53 Fridays, so Friday is arithmetically impossible. THS-21's own
   issue text says "Friday close"; that text is wrong and this module follows
   the evidence (the author confirmed the correction).
3. **2020-04-20 is silently dropped.** Removing that one row is exactly what
   reconciles 1374 daily to 1373 and 274 weekly to 273, verified here by date
   arithmetic. WTI settled at -$37.63 that day, which is unusable in a levels
   VECM and impossible in logs.

That last one is dropped from the FFR pair ONLY. Ours keeps it: it is a real
settlement and the most informative day in the sample about WTI stress, and
deleting observations from our own analysis is not something a pre-registered
rule asks for. `core_lib.jumps`' sign-safe returns already survive a negative
price; a levels VECM may not, which is a Gate 3 concern to report, not a reason
to edit the data now.

Reads `data/raw/` and the SC conversion from `src.ingest.currency`, so it needs no
network.
"""

from __future__ import annotations

import datetime as dt

import polars as pl

import config
from src.common import outputs
from src.ingest import currency, snapshot

# The negative-settlement day FFR silently removed: dropped from the FFR pair,
# kept in ours (see the module docstring). The date itself lives in config.py,
# since section 5 allows no hard-coded date outside it.
WTI_NEGATIVE_SETTLEMENT = dt.date.fromisoformat(config.WTI_NEGATIVE_SETTLEMENT)

# yfinance's own column names in the archived raw files.
FUTURES = {"brent": ("brent_futures", "BZ=F"), "wti": ("wti_futures", "CL=F")}

PRICE_COLUMNS = ("brent", "wti", "sc_usd", "sc_cny")


def _load_futures(download_date: str, name: str) -> pl.DataFrame:
    """One yfinance series as (date, <name>), using the unadjusted close."""
    path = config.raw_dir(download_date) / f"{name}.csv"
    if not path.exists():
        raise SystemExit(f"{path} not found; run `uv run -m src.ingest.download` first")
    return (
        pl.read_csv(path, try_parse_dates=True)
        .select(pl.col("Date").dt.date().alias("date"), pl.col("Close"))
        .drop_nulls("Close")
        .sort("date")
    )


def _sources(download_date: str) -> tuple[pl.DataFrame, dict[str, pl.DataFrame]]:
    """The SC legs (both currencies) and the two Atlantic futures series."""
    series = currency.build(download_date)
    sc = series["sc_cny"].join(
        series["sc_usd"].select("date", "settle_usd"), on="date", how="left"
    )
    sc = sc.select(
        "date",
        pl.col("settle_cny").alias("sc_cny"),
        pl.col("settle_usd").alias("sc_usd"),
    )
    atlantic = {
        key: _load_futures(download_date, name).rename({"Close": key})
        for key, (name, _) in FUTURES.items()
    }
    return sc, atlantic


def build_daily(
    sc: pl.DataFrame, atlantic: dict[str, pl.DataFrame], fill_cap: int
) -> pl.DataFrame:
    """Our panel: the Shanghai calendar as reference, with every fill flagged.

    `fill_cap` bridges a short gap in an Atlantic series, which is what §6
    rule 3 asks for ("forward-fill at most FILL_CAP days"). The same rule ends
    "Never forward-fill across calendars", and the two clauses pull against
    each other here, because any value placed on an SC trading day that Brent
    did not trade is in some sense cross-calendar. The reading taken is that
    the prohibition forbids inferring one series from ANOTHER series' calendar
    or values, which this does not do: each series is only ever carried forward
    from its own earlier observation, at most `fill_cap` reference days, and
    every carried value is marked in a `<series>_filled` column so it can be
    audited or excluded. Past the cap the value stays null (D-016).
    """
    panel = sc.sort("date")
    for key, frame in atlantic.items():
        panel = panel.join(frame, on="date", how="left").with_columns(
            pl.col(key).is_null().alias(f"{key}_filled")
        )
        panel = panel.with_columns(pl.col(key).forward_fill(limit=fill_cap))
        # A row past the cap is still null, so it was never actually filled.
        panel = panel.with_columns(
            (pl.col(f"{key}_filled") & pl.col(key).is_not_null()).alias(f"{key}_filled")
        )
    complete = pl.all_horizontal(pl.col(c).is_not_null() for c in PRICE_COLUMNS)
    return panel.with_columns(complete.alias("complete"))


def build_weekly(daily: pl.DataFrame) -> pl.DataFrame:
    """Monday-anchored weekly observations, with each week's range retained.

    The Monday value is the estimation observation, chosen to match FFR (see
    the module docstring). The high and low of each ISO week are carried
    alongside so descriptives and figures keep the week's range -- the issue
    asked for "OHLC kept", and these are the honest version of that from daily
    closes: a weekly "open" would just restate the Monday value, and no
    intraday data exists for the SC front-line series.

    A week whose Monday is not an SC trading day has no observation. That is
    deliberate: inventing one would be the cross-calendar fill §6 rule 3
    forbids, and `panel_ffr_weekly` is where padding belongs.
    """
    weeks = daily.with_columns(
        pl.col("date").dt.weekday().alias("weekday"),
        # `dt.iso_year()`, NOT `dt.year()`: `dt.week()` is the ISO week, and the
        # two disagree across New Year. 2025-12-29 has dt.year() 2025 and
        # dt.week() 1, so pairing them grouped that Monday with early January
        # 2025 -- a year earlier -- and its shipped high came out at 76.51
        # against a true 61.94. Only the range columns were affected; the
        # Monday level and every row count were correct, which is why it was
        # invisible until the ranges were checked (D-016 Errata).
        pl.col("date").dt.iso_year().alias("iso_year"),
        pl.col("date").dt.week().alias("iso_week"),
    )
    ranges = weeks.group_by("iso_year", "iso_week").agg(
        *[pl.col(c).max().alias(f"{c}_high") for c in PRICE_COLUMNS],
        *[pl.col(c).min().alias(f"{c}_low") for c in PRICE_COLUMNS],
    )
    mondays = weeks.filter(pl.col("weekday") == 1).drop("weekday")
    return (
        mondays.join(ranges, on=["iso_year", "iso_week"], how="left")
        .drop("iso_year", "iso_week")
        .sort("date")
    )


def build_ffr_daily(
    sc: pl.DataFrame, atlantic: dict[str, pl.DataFrame]
) -> pl.DataFrame:
    """FFR's panel: every weekday padded, no alignment, 2020-04-20 removed.

    Deliberately NOT our panel. Datastream pads a non-trading weekday by
    carrying the previous value forward, with no cap and no intersection of
    calendars, which is why FFR's daily count equals the plain weekday count.
    Reproducing that is the only way Gate 2 can compare observation counts and
    coefficients against the published figures.

    The window runs from `config.FFR_START`, not `config.START`: FFR v3's
    effective start is 2018-03-27, one day after SC's launch, and using START
    instead reproduces v1's 1374/274 rather than v3's 1373/273.
    """
    start = dt.date.fromisoformat(config.FFR_START)
    end = dt.date.fromisoformat(config.FFR_END)
    weekdays = pl.DataFrame(
        {
            "date": [
                d
                for i in range((end - start).days + 1)
                if (d := start + dt.timedelta(days=i)).weekday() < 5
            ]
        }
    )
    panel = weekdays
    for frame in (sc, *atlantic.values()):
        panel = panel.join(frame, on="date", how="left")
    # Unbounded carry-forward: the vendor's padding, not config.FILL_CAP.
    return (
        panel.sort("date")
        .with_columns(pl.col(c).forward_fill() for c in PRICE_COLUMNS)
        .filter(pl.col("date") != WTI_NEGATIVE_SETTLEMENT)
    )


def build_ffr_weekly(ffr_daily: pl.DataFrame) -> pl.DataFrame:
    """Mondays only. 2020-04-20 was itself a Monday, so dropping it in the
    daily panel is what takes FFR's weekly count from 274 to 273."""
    return ffr_daily.filter(pl.col("date").dt.weekday() == 1).sort("date")


def ffr_test_window_weekdays() -> dict[str, int]:
    """Mondays and Fridays in the replication target's test window.

    This is the arithmetic that settles the weekly anchor, so Chapter 3 quotes
    it rather than asserting it: the paper reports 52 weekly test observations,
    and only Mondays number 52. Computed here so the manuscript carries no
    typed scalar (`ARCHITECTURE.md` invariant 6).
    """
    start = dt.date.fromisoformat(config.FFR_TEST_START)
    end = dt.date.fromisoformat(config.FFR_END)
    days = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
    return {
        "ffr_test_mondays": sum(d.weekday() == 0 for d in days),
        "ffr_test_fridays": sum(d.weekday() == 4 for d in days),
    }


def build(download_date: str | None = None) -> dict[str, pl.DataFrame]:
    """All four panels, written to `data/processed/`."""
    if download_date is None:
        resolution = snapshot.resolve(
            [
                currency.SC_SERIES_ID,
                currency.FX_SERIES_ID,
                *(t for _, t in FUTURES.values()),
            ]
        )
        print(snapshot.describe(resolution))
        download_date = resolution["date"]

    sc, atlantic = _sources(download_date)
    daily = build_daily(sc, atlantic, config.FILL_CAP)
    ffr_daily = build_ffr_daily(sc, atlantic)
    panels = {
        "panel_daily": daily,
        "panel_weekly": build_weekly(daily),
        "panel_ffr_daily": ffr_daily,
        "panel_ffr_weekly": build_ffr_weekly(ffr_daily),
    }

    config.DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    for name, df in panels.items():
        path = config.DATA_PROCESSED / f"{name}.parquet"
        df.write_parquet(path)
        print(f"wrote {path.relative_to(config.ROOT)}  ({df.height} rows)")
    return panels


def main() -> None:
    panels = build()
    daily, weekly = panels["panel_daily"], panels["panel_weekly"]
    complete = daily.filter(pl.col("complete")).height
    print(
        f"panel_daily: {daily.height} SC trading days, {complete} with all four "
        f"prices present ({100 * complete / daily.height:.1f}%)"
    )
    for key in FUTURES:
        print(
            f"  {key} carried on {daily[f'{key}_filled'].sum()} days (cap {config.FILL_CAP})"
        )
    print(f"panel_weekly: {weekly.height} Mondays that were SC trading days")
    print(
        f"panel_ffr_daily: {panels['panel_ffr_daily'].height} padded weekdays, "
        f"panel_ffr_weekly: {panels['panel_ffr_weekly'].height} Mondays"
    )
    outputs.update_numbers(
        {
            "panel_daily_rows": daily.height,
            "panel_daily_complete_rows": complete,
            # Published so Chapter 3 can show the audit's prediction and the
            # panel's own count side by side. src.ingest.missing derives the same two
            # numbers from the raw files by a different path; quoting both means
            # a divergence shows up as a self-contradicting sentence instead of
            # resting on a claim that the figures agree (THS-23 review).
            **{
                f"panel_{key}_filled": int(daily[f"{key}_filled"].sum())
                for key in FUTURES
            },
            "panel_weekly_rows": weekly.height,
            "panel_ffr_daily_rows": panels["panel_ffr_daily"].height,
            "panel_ffr_weekly_rows": panels["panel_ffr_weekly"].height,
            **ffr_test_window_weekdays(),
        }
    )


if __name__ == "__main__":
    main()
