"""Shanghai INE SC nearest-contract series and roll table (THS-19 / DATA-04).

    uv run -m src.ingest.sc_series

`SC0` (`akshare.futures_main_sina`) is the MAIN contract, not the nearest
(decision log D-009), and `ARCHITECTURE.md` invariant 4 requires unadjusted
front-line levels for cointegration, VECM and TAR. This module rebuilds the
true nearest-contract series from the individual contracts that
`src.ingest.download.download_sc_contracts` archives, and derives SC's roll table
from it.

Reads only `data/raw/`, so it needs no network, unlike `src.ingest.download`.

**Why SC needs no exchange expiry calendar, unlike Brent and WTI.** An INE SC
contract's code carries its own delivery month (`SC2611` = November 2026), and
an expired contract drops out of the exchange's own daily listing. So the
nearest contract on any date is simply the listed contract with the smallest
delivery month strictly after that date's own month: the exchange states when
a contract stopped trading, so there is no ICE/NYMEX-style termination rule to
re-derive and -- unlike `src.ingest.rolls` -- no business-day arithmetic that a
missing Chinese holiday table could misdate.

This matters more than it sounds, because INE's stated rule (trading ceases on
the last trading day of the month before the delivery month) does NOT describe
the early history. Verified directly in the archived listing: SC2610's last
appearance is 2026-09-30, which the rule predicts, but SC1810's last
appearance is 2018-09-20, eight days before September 2018's last trading day,
and it is absent from the listing from 2018-09-21 onward. Deriving the switch
date from a hard-coded rule would therefore have been wrong for SC's first
year; reading it off the listing is right for both.

**The switch dates are known, not detected.** For Brent and WTI the vendor's
continuous series spliced contracts silently, so `src.ingest.rolls` has to *detect*
each switch as a price jump. Here the series is our own construction, so every
switch date is known exactly and `core_lib.jumps.detect_jump_near` changes job:
asked for a single day (`window=0`), it measures how far that known switch's
return sits from a local baseline, which is the roll-GAP size that D-011 had to
leave unmeasured for Brent and WTI (yfinance has no per-contract history). Here
there is per-contract history, so SC's gaps are measurable.
"""

from __future__ import annotations

import datetime as dt
import re

import numpy as np
import polars as pl

import config
from core_lib.jumps import detect_jump_near
from src.common import outputs
from src.ingest import snapshot

# `SC` + 2-digit delivery year + 2-digit delivery month, e.g. SC2611. Anchored,
# so continuous/synthetic pseudo-contracts (SC0, SC00, SCm) never parse as a
# real delivery month and are excluded rather than silently misread.
CONTRACT_PATTERN = re.compile(r"^SC(\d{2})(\d{2})$")

# The price used for the levels series. `settle` is INE's own official daily
# settlement price, which is what the exchange marks positions against and what
# the published studies this thesis replicates use for a daily level; `close` is
# the last traded print, which on a thinly traded near-expiry contract can be
# stale by a wide margin (observed 2026-09-22: SC2610 closed at 772.8 against a
# 746.6 settlement, on 765 lots). Both are carried through so the choice stays
# visible and reversible; only this one is the series.
PRICE_COLUMN = "settle"

SERIES_NAME = "SC"

# The shared T2 schema, declared once so an empty SC table (no switches inside a
# short slice, as in a test fixture) still concatenates with the Brent/WTI rows
# instead of raising on a mismatched empty frame. `roll_gap_pct` is null for
# Brent and WTI, whose gap SIZE is unmeasurable from yfinance's data (D-011).
T2_SCHEMA = {
    "series": pl.Utf8,
    "contract_year": pl.Int64,
    "contract_month": pl.Int64,
    "computed_expiry": pl.Utf8,
    "window_start": pl.Utf8,
    "window_end": pl.Utf8,
    "roll_date": pl.Utf8,
    "abs_z": pl.Float64,
    "method": pl.Utf8,
    "roll_gap_pct": pl.Float64,
    "spliced_return_pct": pl.Float64,
}


def parse_contract(symbol: str) -> tuple[int, int] | None:
    """`("SC2611")` -> `(2026, 11)`; None for anything that is not a real
    monthly contract code (SC0, SC00, a different variety, a malformed row)."""
    match = CONTRACT_PATTERN.match(symbol)
    if match is None:
        return None
    year, month = int(match.group(1)), int(match.group(2))
    if not 1 <= month <= 12:
        return None
    return 2000 + year, month


def _month_index(year: int, month: int) -> int:
    """Months since year 0, so 'the month after this one' is one addition and
    never hand-rolled December carrying. Same convention as `src.ingest.rolls`."""
    return year * 12 + (month - 1)


def with_delivery(contracts: pl.DataFrame) -> pl.DataFrame:
    """Add `delivery_year`, `delivery_month` and `delivery_index`, dropping rows
    whose symbol is not a real monthly SC contract code."""
    parsed = [parse_contract(s) for s in contracts["symbol"]]
    return (
        contracts.with_columns(
            pl.Series("delivery_year", [p[0] if p else None for p in parsed], pl.Int32),
            pl.Series(
                "delivery_month", [p[1] if p else None for p in parsed], pl.Int32
            ),
        )
        .drop_nulls(["delivery_year", "delivery_month"])
        .with_columns(
            (pl.col("delivery_year") * 12 + pl.col("delivery_month") - 1).alias(
                "delivery_index"
            )
        )
    )


def select_nearest(contracts: pl.DataFrame) -> pl.DataFrame:
    """The nearest-to-delivery contract on each date, one row per trading day.

    `contracts` is the archived exchange listing: one row per contract per day,
    with at least `date`, `symbol`, `close`, `settle`, `volume` and
    `open_interest`. The nearest contract on date `d` is the listed contract
    with the smallest delivery month strictly after `d`'s own month, which is
    exactly the contract still trading and closest to delivery under INE's
    cessation rule (see the module docstring).

    Carries three diagnostics the roll table and decision log D-013 need, rather
    than silently filtering on them: `n_tradable` (how many of that day's listed
    contracts were still trading, i.e. had not reached their delivery month),
    `months_ahead` (how far ahead the nearest delivery actually is -- 1 whenever
    the next calendar month's contract is listed, more when it is not, which in
    SC's first year it often was not) and the nearest contract's own `volume`,
    which is how a thin near-expiry print is spotted downstream. Nothing is
    dropped for being thin: `ARCHITECTURE.md` invariant 4 pre-registers unadjusted
    front-line levels, so changing that is the author's call, not this function's.
    """
    enriched = with_delivery(contracts).with_columns(
        (pl.col("date").dt.year() * 12 + pl.col("date").dt.month() - 1).alias(
            "date_index"
        )
    )
    tradable = enriched.filter(pl.col("delivery_index") > pl.col("date_index"))
    return (
        tradable.sort("date", "delivery_index")
        .group_by("date", maintain_order=True)
        .agg(
            pl.col("symbol").first(),
            pl.col("close").first(),
            pl.col("settle").first(),
            pl.col("volume").first(),
            pl.col("open_interest").first(),
            pl.col("delivery_year").first(),
            pl.col("delivery_month").first(),
            pl.col("delivery_index").first(),
            (pl.col("delivery_index").first() - pl.col("date_index").first()).alias(
                "months_ahead"
            ),
            pl.len().alias("n_tradable"),
        )
        .sort("date")
    )


def _sign_safe_returns(prices: np.ndarray) -> np.ndarray:
    """`diff(price) / abs(previous price)`, not a log return.

    Same reason as `src.ingest.rolls`: a log return is NaN across a negative price, and
    one NaN poisons the median/MAD of every window overlapping it. SC has never
    printed a negative settlement, but using the same return definition as the
    Brent/WTI roll table keeps the `abs_z` column in T2 comparable across all
    three series instead of mixing two definitions in one table.
    """
    return np.concatenate([[0.0], np.diff(prices) / np.abs(prices[:-1])])


def _price_lookup(contracts: pl.DataFrame, price_column: str) -> dict:
    """`(date, symbol) -> price`, so a switch can be priced on the day BEFORE it."""
    return {
        (d, sym): px
        for d, sym, px in zip(
            contracts["date"], contracts["symbol"], contracts[price_column], strict=True
        )
    }


def build_sc_roll_table(
    nearest: pl.DataFrame,
    contracts: pl.DataFrame,
    price_column: str = PRICE_COLUMN,
) -> pl.DataFrame:
    """One row per contract the nearest-contract series rolls OUT of.

    `roll_date` is the first trading day on which the series uses a different
    contract from the previous trading day -- known exactly, not detected, so
    `method` is `observed_switch` for every row (contrast `src.ingest.rolls`, where it
    is `jump_detected` or `assumed_expiry`).

    Two different quantities are reported, because conflating them was a real
    error in the first version of this function:

    - **`roll_gap_pct`** is the roll gap proper: the two contracts' prices
      compared on the SAME day, the last day both are quoted
      (`(new - old) / old` on `computed_expiry`). Because both legs come from
      one trading session, no market move can contaminate it -- this is purely
      the step the splice introduces, and it is the quantity `ARCHITECTURE.md` invariant 4's roll-gap-ADJUSTED returns would subtract.
    - **`spliced_return_pct`** is the one-day return the spliced series actually
      prints on the roll date, which is the splice PLUS that day's genuine
      overnight move. Useful as the shock the levels series experiences, but it
      is not the gap.

    They disagree materially: over SC's 97 switches the medians of their
    absolute values are 1.75% and 2.38%, and **20 of the 97 have opposite
    signs**, so attributing the spliced return to "changing contract rather
    than price discovery" is wrong for a fifth of the rolls.

    `abs_z` scores the spliced return against the same local MAD baseline the
    Brent/WTI table uses, since that is the move a jump detector would see.
    """
    dates = nearest["date"].to_list()
    symbols = nearest["symbol"].to_list()
    returns = _sign_safe_returns(nearest[price_column].to_numpy())
    prices = _price_lookup(contracts, price_column)

    rows = []
    for i in range(1, len(symbols)):
        if symbols[i] == symbols[i - 1]:
            continue
        expiring = parse_contract(symbols[i - 1])
        last_day = dates[i - 1]
        old = prices.get((last_day, symbols[i - 1]))
        incoming = prices.get((last_day, symbols[i]))
        # None, not zero, when the incoming contract was not quoted that day:
        # the gap is unmeasurable then, and a zero would read as "no gap".
        gap = (
            100 * (incoming - old) / old
            if old not in (None, 0) and incoming is not None
            else None
        )
        result = detect_jump_near(
            dates, returns, dates[i], window=0, z_thresh=config.ROLL_JUMP_Z
        )
        rows.append(
            {
                "series": SERIES_NAME,
                "contract_year": expiring[0],
                "contract_month": expiring[1],
                # Observed, not computed: the expiring contract's last day in
                # the exchange's own listing. Named `computed_expiry` only to
                # keep one schema with the Brent/WTI rows, where it IS computed
                # from a termination rule; `method` is what distinguishes them.
                "computed_expiry": last_day.isoformat(),
                "window_start": dates[i].isoformat(),
                "window_end": dates[i].isoformat(),
                "roll_date": dates[i].isoformat(),
                "abs_z": round(result.get("abs_z", float("nan")), 2),
                "method": "observed_switch",
                "roll_gap_pct": round(gap, 3) if gap is not None else None,
                "spliced_return_pct": round(100 * returns[i], 3),
            }
        )
    return pl.DataFrame(rows, schema=T2_SCHEMA)


SC_ALL_SERIES_ID = "SC_ALL"


def _latest_download_date() -> str:
    """The most recent download date carrying the full SC contract listing.

    Only used when this module runs alone; `src.ingest.rolls` resolves one snapshot
    across all three series instead (see `src.ingest.snapshot`).
    """
    return snapshot.resolve([SC_ALL_SERIES_ID])["date"]


def normalise_dates(contracts: pl.DataFrame) -> pl.DataFrame:
    """Parse the exchange feed's `date` column into a real `pl.Date`.

    `get_futures_daily` returns the date as the INTEGER `20180326`, not a date
    and not an ISO string, so `read_csv(try_parse_dates=True)` leaves it as
    `i64` and every date operation downstream fails (`.dt.year()` raises on
    `i64`). Converted here, at the I/O boundary, rather than before the raw
    file is written: `ARCHITECTURE.md` requires the archived raw file to keep the
    vendor's own values untouched, so the sha256 in the manifest depends only
    on vendor content and never on this repo's schema choices -- the same split
    `src.ingest.download._normalise_sc` makes for SC0.
    """
    date_col = contracts["date"]
    if date_col.dtype == pl.Date:
        return contracts
    expr = pl.col("date").cast(pl.Utf8)
    expr = (
        expr.str.to_date("%Y%m%d")
        if date_col.dtype.is_integer()
        else expr.str.to_date()
    )
    return contracts.with_columns(expr)


def load_contracts(download_date: str | None = None) -> pl.DataFrame:
    """The archived exchange listing for every SC trading day."""
    download_date = download_date or _latest_download_date()
    path = config.raw_dir(download_date) / "sc_all_contracts.csv"
    if not path.exists():
        # MANIFEST.csv is committed but data/raw/ is gitignored, so on a fresh
        # clone the manifest names a download date whose files are absent. Fail
        # with the command that produces them, as `_latest_download_date` and
        # `_sc_trading_days` already do, rather than a bare FileNotFoundError.
        raise SystemExit(
            f"{path} not found (data/raw/ is gitignored, so a fresh clone has "
            "no archive); run `uv run -m src.ingest.download --sc-contracts` first"
        )
    raw = pl.read_csv(path, try_parse_dates=True)
    return normalise_dates(raw).sort("date", "symbol")


def build_nearest_series(download_date: str | None = None) -> pl.DataFrame:
    """The nearest-contract series, the function a notebook or later stage calls."""
    return select_nearest(load_contracts(download_date))


def build_sc_roll_table_from_raw(download_date: str | None = None) -> pl.DataFrame:
    """SC's roll-table rows, read straight from the archive.

    The gap needs the full listing, not just the selected series, because it
    prices the incoming contract on the outgoing one's last day.
    """
    contracts = load_contracts(download_date)
    return build_sc_roll_table(select_nearest(contracts), contracts)


# Below this many lots, the nearest contract's settlement is treated as a thin
# print for reporting purposes. It is a REPORTING threshold only -- nothing is
# filtered on it (`ARCHITECTURE.md` invariant 4 pre-registers unadjusted front-line
# levels), it exists so the audit and D-013 can quantify how often the
# front-line price comes from a contract that barely traded.
THIN_VOLUME_LOTS = 100


def _ffr_window_counts(nearest: pl.DataFrame) -> dict:
    """SC's coverage of the FFR replication window, for Chapter 3 and Gate 2.

    FFR takes its SC series from Datastream, which pads non-trading days onto a
    weekday calendar, so it reports more observations than the exchange actually
    traded. `ARCHITECTURE.md` invariant 3 requires the Shanghai calendar with nulls
    preserved instead, so our counts are lower by construction, and the
    difference has to be stated rather than discovered at the gate.

    The weekly count matters most, because the pre-registered replication is
    weekly: INE closes for a whole ISO week at Chinese New Year and at the
    National Day holiday, so some weeks have no SC observation at all and
    cannot be filled from SC's own data.
    """
    window = nearest.filter(
        pl.col("date").is_between(
            dt.date.fromisoformat(config.START), dt.date.fromisoformat(config.FFR_END)
        )
    )
    covered = {
        (d.isocalendar().year, d.isocalendar().week) for d in window["date"].to_list()
    }
    possible, day = set(), dt.date.fromisoformat(config.START)
    end = dt.date.fromisoformat(config.FFR_END)
    while day <= end:
        possible.add((day.isocalendar().year, day.isocalendar().week))
        day += dt.timedelta(days=7)
    return {
        "sc_days_ffr_window": window.height,
        "sc_weeks_ffr_window": len(covered),
        "sc_weeks_closed_ffr_window": len(possible - covered),
    }


def panel_summary(contracts: pl.DataFrame, nearest: pl.DataFrame) -> dict:
    """The scalars Chapter 3 quotes about the SC front-line construction."""
    return _ffr_window_counts(nearest) | {
        "sc_contract_days": contracts.height,
        "sc_distinct_contracts": contracts["symbol"].n_unique(),
        "sc_trading_days": nearest.height,
        "sc_first_date": nearest["date"].min().isoformat(),
        "sc_last_date": nearest["date"].max().isoformat(),
        "sc_contracts_used": nearest["symbol"].n_unique(),
        "sc_thin_days": nearest.filter(pl.col("volume") < THIN_VOLUME_LOTS).height,
        # Published so Chapter 3 quotes the cutoff rather than typing "a
        # hundred" beside the count it produces: if this constant moves, the
        # count updates and typed prose would silently disagree with it (§9).
        "sc_thin_volume_lots": THIN_VOLUME_LOTS,
        "sc_zero_volume_days": nearest.filter(pl.col("volume") == 0).height,
        "sc_months_ahead_gt1_days": nearest.filter(pl.col("months_ahead") > 1).height,
    }


def main() -> None:
    contracts = load_contracts()
    nearest = select_nearest(contracts)
    table = build_sc_roll_table(nearest, contracts)
    summary = panel_summary(contracts, nearest)
    print(
        f"SC nearest-contract series: {summary['sc_trading_days']} trading days, "
        f"{summary['sc_first_date']} to {summary['sc_last_date']}"
    )
    print(f"  distinct contracts used: {summary['sc_contracts_used']}")
    print(
        f"  nearest traded < {THIN_VOLUME_LOTS} lots on {summary['sc_thin_days']} days "
        f"({summary['sc_zero_volume_days']} of them zero)"
    )
    print(
        f"  nearest delivery > 1 month out on {summary['sc_months_ahead_gt1_days']} days"
    )
    gap = table["roll_gap_pct"].abs()
    print(
        f"SC roll table: {table.height} switches, median |roll gap| "
        f"{gap.median():.2f}%, median |spliced return| "
        f"{table['spliced_return_pct'].abs().median():.2f}%"
    )
    outputs.update_numbers(summary)


if __name__ == "__main__":
    main()
