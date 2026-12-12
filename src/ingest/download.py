"""Download Brent, WTI and Shanghai SC futures plus FRED spot and FX series
(THS-14 / DATA-01, THS-15 / DATA-02).

A separate command, not a `run_all` stage: `run_all` must rebuild every output from
`data/raw` without touching the network (`ARCHITECTURE.md`).

    uv run -m src.ingest.download                  # the six series below
    uv run -m src.ingest.download --sc-contracts   # and THS-19's full SC listing
    uv run -m src.ingest.download --refresh-sc-cache   # re-fetch that listing from scratch
    uv run -m src.ingest.download --validation     # ONLY the three series of the 2022 validation

`--validation` (D-059) pulls Brent spot from 2016, the dollar price of the euro and a gold index, which
`src.breaks.validation_2022` replicates Liao and Wang's baseline on, and nothing else: a plain run starts
a new vintage for every series, and a new vintage can change every table. They are not part of the vintage
that `src.ingest.freeze` archives; `freeze --validation` archives them separately.

Six series:
- BZ=F, CL=F (yfinance) -- NYMEX Brent Last Day Financial and NYMEX WTI futures,
  the system variables (`ARCHITECTURE.md` invariant 2; decision log D-001 amendment
  on the label).
- SC0 (akshare) -- the Shanghai INE main-contract continuous series. This is NOT
  the front-line contract (decision log D-009); it is downloaded here so THS-19
  can build the true first-nearby series with the contract identity already
  established (`spot_check_sc`, below, is what established it).
- DCOILBRENTEU, DCOILWTICO (FRED) -- spot, robustness only, never in the system.
- DEXCHUS (FRED) -- CNY per USD, needed later for the SC currency conversion (THS-20).

Every fetch is retried up to 3 times with exponential backoff, every attempt is
logged as one JSON line to `data/log/<date>/download_<time>.jsonl` (event
telemetry, gitignored, never cited -- `ARCHITECTURE.md` / decision log D-005),
raw files are written atomically so a crash never leaves a half file that looks
complete, and `data/log/MANIFEST.csv` is upserted (one row per series+date, a
rerun replaces rather than duplicates) once a write has succeeded (`ARCHITECTURE.md`
invariant 5). This is idempotent: rerunning after a partial failure
re-fetches only what did not already land a manifest row -- eight years of daily
data is a handful of HTTP requests, not a long transfer to resume.

Raw files land one folder per calendar day, `data/raw/<date>/<name>.csv`
(`config.raw_dir`), matching `docs/research/<date>/`. What is written to disk is
the vendor's own column names and values, untouched (`ARCHITECTURE.md`) --
FRED's bytes are the literal HTTP response; yfinance's and SC's are this script's
own CSV re-serialisation of what the library/API returned, but with no renaming or
type changes applied before the write. Renaming every series' date column to
`date` (plain `pl.Date`, no time-of-day) happens only on the in-memory frame this
script returns for its own use, so the raw file's sha256 depends only on vendor
content, never on this script's own schema choices.

`spot_check_sc` and `quick_plot` are visual/verification helpers, not part of
`main()`'s default run as of decision log D-012: checking the data is now done
interactively in notebooks (importing these same functions), not as a committed
`data/checks/` artifact regenerated on every download. Both are left here,
tested and working, for that reuse -- see D-012 for what they used to write and
why.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import time
import urllib.request
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import akshare as ak
import pandas as pd
import polars as pl
import yfinance as yf

import config
from src.ingest.snapshot import VALIDATION_SERIES

FUTURES_START = "2018-03-01"
RETRY_ATTEMPTS = 3
RETRY_BASE_DELAY = 2.0  # seconds; doubles each attempt


def _yfinance_end() -> str:
    """`config.CUTOFF` shifted one day forward, because yfinance's `end` is
    EXCLUSIVE while every other source here treats its end bound as inclusive.

    Confirmed live, 2026-10-04, not inferred from the docs: `end="2026-09-30"`
    returns data through 2026-09-29, and `end="2026-10-01"` through 2026-09-30.
    Passing `config.CUTOFF` directly therefore dropped the cutoff day itself
    from BZ=F and CL=F while akshare's inclusive `end_date` kept it for SC0, so
    the three system series could never be aligned at the cutoff -- the panel
    was silently one trading day short on two of its three legs.
    """
    cutoff = datetime.strptime(config.CUTOFF, "%Y-%m-%d").replace(tzinfo=UTC).date()
    return (cutoff + timedelta(days=1)).isoformat()


# Below this many rows, a "successful" fetch is almost certainly a truncated or
# empty response rather than real data (each series holds roughly 2000-2250 rows).
MIN_ROWS = 100

YFINANCE_TICKERS = {
    "BZ=F": "brent_futures",
    "CL=F": "wti_futures",
}

# How far short of the cutoff each FRED series may fall before it is treated as
# a failed fetch (`_check_reaches_cutoff`). Futures print same-day; FRED
# publishes with a lag, so every one of these needs an allowance.
#
# DEXCHUS gets the wider one because it is published LATER, not because it is
# published less often: it is a daily business-day series, nulls on US
# holidays, verified from the archive itself (2,237 rows, 2,142 non-null, every
# gap either 1 or 3 days, 447-448 observations on each of Monday to Friday and
# none on a weekend). An earlier version of this comment called it "a weekly
# Monday release" and cited data_sources.md section 6, which is about threats
# to identification and says nothing on the subject; both were wrong.
#
# Lags measured on the 2026-10-04 pull, against the 2026-09-30 cutoff:
# DCOILBRENTEU and DCOILWTICO 5 calendar days, DEXCHUS 9. The allowances below
# are deliberately looser than those so an ordinary slow week is not an error.
FRED_SERIES = {
    "DCOILBRENTEU": ("brent_spot", 10),
    "DCOILWTICO": ("wti_spot", 10),
    "DEXCHUS": ("cny_usd_fx", 21),
}

# Sina's Chinese headers on the SC0 main-continuous series (ak.futures_main_sina).
SC_COLUMN_MAP = {
    "日期": "date",
    "开盘价": "open",
    "最高价": "high",
    "最低价": "low",
    "收盘价": "close",
    "成交量": "volume",
    "持仓量": "open_interest",
    "动态结算价": "settle",
}

SC_SPOT_CHECK_SAMPLE_SIZE = 10

# Per-day resume cache for the whole-listing SC pull (THS-19). One CSV per
# trading day under data/interim/ (gitignored): `get_futures_daily` has no
# batching -- confirmed live at roughly one second per trading day regardless
# of the range asked for -- so the full 2018-2026 window is ~35 minutes of
# sequential requests. A network failure at minute 20 must not restart that.
SC_CONTRACT_CACHE = "sc_contracts_cache"

# Minimum SC contracts in one day's INE listing before it is treated as a
# truncated response. The archive's own range is 15-20 on every one of its
# 2,068 days, so 5 rejects a short reply without risking a real thin day.
MIN_SC_CONTRACTS = 5

# Pinned dtypes for the concatenated SC archive. Explicit, not inferred: a
# single day with a blank numeric column is enough for `vertical_relaxed` to
# widen that column across all 2,068 days, so the archive's sha256 would
# otherwise depend on polars' inference as well as on vendor content.
SC_ARCHIVE_DTYPES = {
    "open": pl.Float64,
    "high": pl.Float64,
    "low": pl.Float64,
    "close": pl.Float64,
    "volume": pl.Float64,
    "open_interest": pl.Float64,
    "turnover": pl.Float64,
    "settle": pl.Float64,
    "pre_settle": pl.Float64,
}
INE_TEXT_COLUMNS = ("symbol", "date", "variety")

MANIFEST_COLUMNS = ["file", "source", "series_id", "download_date", "rows", "sha256"]


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _log_path() -> Path:
    now = datetime.now(tz=UTC)
    day_dir = config.log_dir(now.strftime("%Y-%m-%d"))
    day_dir.mkdir(parents=True, exist_ok=True)
    return day_dir / f"download_{now.strftime('%H%M%SZ')}.jsonl"


def _log_event(log_path: Path, **fields: object) -> None:
    record = {"ts": datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), **fields}
    with log_path.open("a") as fh:
        fh.write(json.dumps(record) + "\n")


def _fetch_with_retry(log_path: Path, *, source: str, series_id: str, fetch_fn):
    """Call `fetch_fn()` with bounded exponential backoff, logging every attempt.

    `fetch_fn` returns `(raw_bytes, df)` on success and raises on any failure
    (network error, empty response, a failed validation check).
    """
    last_exc: Exception | None = None
    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            raw_bytes, df = fetch_fn()
        except Exception as exc:  # noqa: BLE001 - network/parload failures vary widely
            last_exc = exc
            _log_event(
                log_path,
                source=source,
                series_id=series_id,
                attempt=attempt,
                status="error",
                error=str(exc),
            )
            if attempt < RETRY_ATTEMPTS:
                time.sleep(RETRY_BASE_DELAY * 2 ** (attempt - 1))
            continue
        _log_event(
            log_path,
            source=source,
            series_id=series_id,
            attempt=attempt,
            status="ok",
            rows=df.height,
        )
        return raw_bytes, df
    raise RuntimeError(
        f"{source} {series_id}: failed after {RETRY_ATTEMPTS} attempts"
    ) from last_exc


def _cutoff_date():
    return datetime.strptime(config.CUTOFF, "%Y-%m-%d").replace(tzinfo=UTC).date()


def _check_reaches_cutoff(latest, label: str, max_gap_days: int = 10) -> None:
    """Assert a series covers the configured window, not that it is recent.

    Measured against `config.CUTOFF`, deliberately NOT against today. Every
    series here is requested up to the cutoff and no further, so once the
    cutoff is in the past a "days old" check against today grows without bound
    and eventually fails every download for a series that is perfectly
    complete -- with CUTOFF = 2026-09-30 and a 10-day allowance, that would
    have started on 2026-10-11. What actually matters is the opposite
    question: did the vendor give us everything up TO the cutoff.
    """
    cutoff = _cutoff_date()
    if latest > cutoff:
        raise RuntimeError(
            f"{label}: newest observation {latest} is past the cutoff {cutoff}"
        )
    # Against whichever is EARLIER, the cutoff or today. Measuring against the
    # cutoff alone breaks the mirror image of the bug this replaced: for a
    # cutoff still in the future, no vendor can have the data yet, and every
    # series would fail by exactly the number of days left to run.
    reachable = min(cutoff, datetime.now(tz=UTC).date())
    gap = (reachable - latest).days
    if gap > max_gap_days:
        raise RuntimeError(
            f"{label}: newest observation {latest} is {gap} days short of "
            f"{reachable} (allowed {max_gap_days})"
        )


def _write_raw_atomic(name: str, download_date: str, data: bytes) -> tuple[str, str]:
    """Write raw bytes to data/raw/<date>/<name>.csv atomically (temp file +
    rename) and return (relative path from data/raw, sha256). A crash mid-write
    can never leave a file that looks complete but is not."""
    day_dir = config.raw_dir(download_date)
    day_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{name}.csv"
    final_path = day_dir / filename
    tmp_path = final_path.with_suffix(final_path.suffix + ".tmp")
    tmp_path.write_bytes(data)
    os.replace(tmp_path, final_path)
    return f"{download_date}/{filename}", _sha256(data)


def _read_manifest() -> pl.DataFrame:
    if not config.MANIFEST.exists() or not config.MANIFEST.read_text().strip():
        return pl.DataFrame(
            schema={
                "file": pl.Utf8,
                "source": pl.Utf8,
                "series_id": pl.Utf8,
                "download_date": pl.Utf8,
                "rows": pl.Int64,
                "sha256": pl.Utf8,
            }
        )
    return pl.read_csv(config.MANIFEST)


def _already_downloaded(series_id: str, download_date: str) -> Path | None:
    """Return the raw file's path if a manifest row already covers this series and
    date and the file still matches its recorded sha256, else None.

    This is the idempotency mechanism: a rerun after a partial failure re-fetches
    only the series that did not already land a good manifest row today.
    """
    manifest = _read_manifest()
    match = manifest.filter(
        (pl.col("series_id") == series_id) & (pl.col("download_date") == download_date)
    )
    if match.is_empty():
        return None
    row = match.row(0, named=True)
    path = config.ROOT / row["file"]
    if path.exists() and _sha256(path.read_bytes()) == row["sha256"]:
        return path
    return None


def _append_manifest(rows: list[dict]) -> None:
    """Upsert rows into data/MANIFEST.csv, keyed by (series_id, download_date).

    A rerun for a series already covered by today's date replaces that row
    rather than appending a duplicate, so the manifest always has exactly one
    row per raw file that currently exists on disk.
    """
    if not rows:
        return
    existing = _read_manifest()
    new_rows = pl.DataFrame(rows).select(MANIFEST_COLUMNS)
    if existing.height:
        keys = new_rows.select("series_id", "download_date")
        existing = existing.join(keys, on=["series_id", "download_date"], how="anti")
    combined = pl.concat([existing, new_rows]) if existing.height else new_rows
    combined.write_csv(config.MANIFEST)


def _validate_yfinance(df: pl.DataFrame, ticker: str) -> None:
    if df.height < MIN_ROWS:
        raise RuntimeError(f"{ticker}: only {df.height} rows, expected >= {MIN_ROWS}")
    earliest, latest = df["date"].min(), df["date"].max()
    expected_start = (
        datetime.strptime(FUTURES_START, "%Y-%m-%d").replace(tzinfo=UTC).date()
    )
    if (earliest - expected_start).days > 14:
        raise RuntimeError(
            f"{ticker}: earliest date {earliest} is not close to {FUTURES_START}"
        )
    _check_reaches_cutoff(latest, ticker)


def _fred_csv(fred_id: str, start: str) -> tuple[bytes, pl.DataFrame]:
    """One FRED series from `start` to the cutoff, as the raw bytes and a frame with a `date` column."""
    url = (
        "https://fred.stlouisfed.org/graph/fredgraph.csv"
        f"?id={fred_id}&cosd={start}&coed={config.CUTOFF}"
    )
    raw_bytes = urllib.request.urlopen(url, timeout=30).read()
    df = pl.read_csv(io.BytesIO(raw_bytes), try_parse_dates=True, null_values=[".", ""])
    if df.is_empty():
        raise RuntimeError(f"FRED returned no data for {fred_id}")
    return raw_bytes, df.rename({"observation_date": "date"})


def _validate_fred(df: pl.DataFrame, series_id: str, max_staleness_days: int) -> None:
    if df.height < MIN_ROWS:
        raise RuntimeError(
            f"{series_id}: only {df.height} rows, expected >= {MIN_ROWS}"
        )
    non_null = df.drop_nulls(df.columns[1])
    if non_null.is_empty():
        raise RuntimeError(f"{series_id}: every observation is null")
    latest = non_null[df.columns[0]][-1]
    # Against the cutoff, not against today, for the same reason as
    # `_check_reaches_cutoff`: FRED is requested with `coed=config.CUTOFF`, so
    # once the cutoff is past, a "days old" test grows without bound and fails
    # a complete series. The per-series allowance absorbs publication lag --
    # DEXCHUS is a weekly Monday release, hence its wider budget.
    _check_reaches_cutoff(latest, series_id, max_gap_days=max_staleness_days)


def _normalise_yfinance(df: pl.DataFrame) -> pl.DataFrame:
    """The in-memory copy this script uses: date renamed and stripped of its
    meaningless midnight time-of-day. Never applied to the archived raw file."""
    return df.rename({"Date": "date"}).with_columns(pl.col("date").dt.date())


def download_futures(download_date: str, log_path: Path) -> dict[str, pl.DataFrame]:
    """Pull BZ=F and CL=F from yfinance, unadjusted, and write raw + manifest rows."""
    frames: dict[str, pl.DataFrame] = {}
    manifest_rows = []
    for ticker, name in YFINANCE_TICKERS.items():
        cached = _already_downloaded(ticker, download_date)
        if cached is not None:
            df = _normalise_yfinance(pl.read_csv(cached, try_parse_dates=True))
            frames[name] = df
            print(f"{ticker}: already downloaded today, skipping ({cached.name})")
            continue

        def fetch(ticker=ticker) -> tuple[bytes, pl.DataFrame]:
            df_pd = yf.download(
                ticker,
                start=FUTURES_START,
                end=_yfinance_end(),
                interval="1d",
                auto_adjust=False,
                back_adjust=False,
                progress=False,
                multi_level_index=False,
            )
            if df_pd is None or df_pd.empty:
                raise RuntimeError(f"yfinance returned no data for {ticker}")
            raw_bytes = df_pd.reset_index().to_csv(index=False).encode()
            df = _normalise_yfinance(pl.from_pandas(df_pd.reset_index()))
            _validate_yfinance(df, ticker)
            return raw_bytes, df

        raw_bytes, df = _fetch_with_retry(
            log_path, source="yfinance", series_id=ticker, fetch_fn=fetch
        )
        rel_path, sha = _write_raw_atomic(name, download_date, raw_bytes)
        manifest_rows.append(
            {
                "file": f"data/raw/{rel_path}",
                "source": "yfinance",
                "series_id": ticker,
                "download_date": download_date,
                "rows": df.height,
                "sha256": sha,
            }
        )
        frames[name] = df
        print(f"{ticker}: {df.height} rows, {df['date'].min()} to {df['date'].max()}")
    _append_manifest(manifest_rows)
    return frames


def _coerce_ine_numerics(df_pd: pd.DataFrame) -> pd.DataFrame:
    """Coerce every non-text column of an INE `get_futures_daily` frame to numeric.

    Zero-volume contracts come back with numeric fields as empty strings rather
    than NaN, and WHICH columns are affected varies by date, so every numeric
    column is coerced rather than a fixed list -- a confirmed akshare quirk, not
    a hypothetical one. Shared by `spot_check_sc` and `download_sc_contracts`.
    """
    df_pd = df_pd.copy()
    for col in df_pd.columns:
        if col not in INE_TEXT_COLUMNS:
            df_pd[col] = pd.to_numeric(df_pd[col], errors="coerce")
    return df_pd


def _fetch_ine_day(log_path: Path, date_str: str, label: str) -> pl.DataFrame:
    """Every listed INE SC contract's own row for one trading day.

    This is the exchange's own daily feed, the same endpoint D-009 used to
    establish SC0's contract identity -- not Sina's front-end cache.

    `label` prefixes the telemetry `series_id` so a D-009-style spot check and
    a THS-19 archive fetch stay distinguishable in
    `data/log/<date>/download_*.jsonl`; they hit the same endpoint, so without
    it the two are indistinguishable after the fact.

    A short listing raises rather than being accepted. INE lists roughly 15-20
    SC contracts on every day in the archive, so a response with a handful is
    a truncated reply, not a quiet market -- and a truncated day would make
    `select_nearest` pick the wrong front-line contract and invent a roll
    switch. Every other series here has a `MIN_ROWS` floor for the same reason.
    """

    def fetch() -> tuple[bytes, pl.DataFrame]:
        df_pd = ak.get_futures_daily(
            start_date=date_str, end_date=date_str, market="INE"
        )
        if df_pd is None or df_pd.empty:
            raise RuntimeError(f"no INE data returned for {date_str}")
        sc_rows = pl.from_pandas(_coerce_ine_numerics(df_pd)).filter(
            pl.col("variety") == "SC"
        )
        if sc_rows.height < MIN_SC_CONTRACTS:
            raise RuntimeError(
                f"only {sc_rows.height} INE SC contracts returned for {date_str}, "
                f"expected >= {MIN_SC_CONTRACTS}"
            )
        return b"", sc_rows

    _, sc_rows = _fetch_with_retry(
        log_path, source="INE", series_id=f"{label}_{date_str}", fetch_fn=fetch
    )
    return sc_rows


def _sc_trading_days(download_date: str) -> list:
    """SC's actual trading calendar, taken from the SC0 series already on disk.

    Using SC0's own dates rather than a generated weekday range means no
    Chinese holiday table is needed and no request is wasted on a day the
    exchange was shut (the plan for THS-19 calls this out explicitly).
    """
    path = config.raw_dir(download_date) / "sc_main.csv"
    if not path.exists():
        raise SystemExit(
            f"{path} not found; run `uv run -m src.ingest.download` first so the SC "
            "trading calendar is available"
        )
    return _normalise_sc(pd.read_csv(path))["date"].to_list()


def download_sc_contracts(
    download_date: str, log_path: Path, refresh: bool = False
) -> pl.DataFrame:
    """Pull every listed INE SC contract for every SC trading day (THS-19).

    SC0 is the MAIN contract, not the nearest (decision log D-009), and
    `ARCHITECTURE.md` invariant 4 requires front-line levels for cointegration,
    VECM and TAR, so the nearest-contract series has to be rebuilt from the
    individual contracts. This is the download half of that; the selection
    logic is `src.ingest.sc_series`, because the selection is our own construction
    rather than vendor data.

    Resumable: each day's vendor rows are cached to
    `data/interim/sc_contracts_cache/<date>.csv` as they arrive, and a rerun
    re-requests only the days still missing. The concatenated result is written
    once, at the end, to `data/raw/<download_date>/sc_all_contracts.csv`.

    **This one raw file is a NORMALISED archive, not a verbatim vendor
    response**, and is the documented exception to the raw-data rule's
    "vendor's own values untouched" (decision log D-013). It cannot be
    verbatim: it is 2,068 separate single-day responses, so something has to
    decide the row order and a column that is blank on one day and integral on
    another has to resolve to one type. Vendor column NAMES and the values
    themselves are preserved; what this adds is a stable row order
    (`date`, `symbol`), akshare's empty strings parsed to nulls
    (`_coerce_ine_numerics`), and the explicit `SC_ARCHIVE_DTYPES` below.

    The dtypes are pinned rather than inferred so the manifest sha256 stays a
    function of vendor content alone. Left to `vertical_relaxed`, one day with
    a blank `volume` column silently widened the whole archive from Int64 to
    Float64, which means a polars release that inferred differently would
    change the hash for an identical vendor payload -- and the manifest could
    no longer tell a vendor revision from a library bump.
    """
    cached_raw = None if refresh else _already_downloaded("SC_ALL", download_date)
    if cached_raw is not None:
        print(f"SC contracts: already downloaded today, skipping ({cached_raw.name})")
        return pl.read_csv(cached_raw, try_parse_dates=True)

    cache_dir = config.DATA_INTERIM / SC_CONTRACT_CACHE
    cache_dir.mkdir(parents=True, exist_ok=True)
    days = _sc_trading_days(download_date)
    # `refresh` is the only way to pick up a vendor REVISION to a day already
    # cached. The resume logic keys on the trading date alone, so a day that is
    # present is never re-requested: if INE restates a historical settlement,
    # the stale row would otherwise survive every rerun, and because the
    # manifest sha256 is taken over the concatenated cache it could not
    # distinguish "vendor unchanged" from "cache stale" (decision log D-013).
    missing = (
        list(days)
        if refresh
        else [d for d in days if not (cache_dir / f"{d.isoformat()}.csv").exists()]
    )
    print(
        f"SC contracts: {len(days)} trading days, {len(days) - len(missing)} cached, "
        f"{len(missing)} to fetch (~{len(missing) / 60:.0f} min)"
        + (" [--refresh-sc-cache: re-fetching every day]" if refresh else "")
    )

    for i, d in enumerate(missing, start=1):
        sc_rows = _fetch_ine_day(log_path, d.strftime("%Y%m%d"), "sc_contracts")
        # Atomic per-day write: a crash mid-write must not leave a short file
        # that the resume logic would then treat as complete.
        final = cache_dir / f"{d.isoformat()}.csv"
        tmp = final.with_suffix(".csv.tmp")
        sc_rows.write_csv(tmp)
        os.replace(tmp, final)
        if i % 100 == 0 or i == len(missing):
            print(f"  {i}/{len(missing)} days fetched (through {d})")

    frames = [
        pl.read_csv(
            cache_dir / f"{d.isoformat()}.csv",
            try_parse_dates=True,
            schema_overrides=SC_ARCHIVE_DTYPES,
        )
        for d in days
    ]
    combined = pl.concat(frames, how="vertical").sort("date", "symbol")
    raw_bytes = combined.write_csv().encode()
    rel_path, sha = _write_raw_atomic("sc_all_contracts", download_date, raw_bytes)
    _append_manifest(
        [
            {
                "file": f"data/raw/{rel_path}",
                "source": "akshare",
                "series_id": "SC_ALL",
                "download_date": download_date,
                "rows": combined.height,
                "sha256": sha,
            }
        ]
    )
    print(
        f"SC contracts: {combined.height} contract-days, "
        f"{combined['date'].min()} to {combined['date'].max()}, "
        f"{combined['symbol'].n_unique()} distinct contracts"
    )
    return combined


def _prices_match(a: float | None, b: float | None) -> bool | None:
    """Whether two prices agree to the traded cent, or None if either is missing.

    None rather than False matters: a missing value makes the comparison
    impossible, not failed, and D-009's contract-identity result is read off
    these flags.
    """
    if a is None or b is None:
        return None
    return abs(a - b) < 0.05


def _validate_sc(df: pl.DataFrame) -> None:
    if df.height < MIN_ROWS:
        raise RuntimeError(f"SC0: only {df.height} rows, expected >= {MIN_ROWS}")
    earliest, latest = df["date"].min(), df["date"].max()
    expected_start = (
        datetime.strptime(config.START, "%Y-%m-%d").replace(tzinfo=UTC).date()
    )
    if abs((earliest - expected_start).days) > 7:
        raise RuntimeError(
            f"SC0: earliest date {earliest} is not close to {config.START}"
        )
    _check_reaches_cutoff(latest, "SC0")


def _normalise_sc(df_pd: pd.DataFrame) -> pl.DataFrame:
    """The in-memory copy this script uses: Sina's Chinese headers renamed to
    English, the date parsed to a plain pl.Date, and Sina's zero settlements
    turned into the nulls they actually are. Never applied to the archived raw
    file, which keeps Sina's own column names and values.

    A fresh fetch from akshare already has real date objects (`.cast` suffices);
    a cached read-back comes from a naive `pd.read_csv` as plain strings, where
    `.cast(pl.Date)` on a string column is deprecated in Polars -- `.str.to_date()`
    is the parser for that case.

    **Sina reports `settle = 0.0` on 5 dates** in SC0's 2018-2026 history
    (2018-03-26, 2019-04-30, 2021-12-30, 2023-08-28, 2024-09-25). These are
    missing values wearing a zero, not prices: each of those days has a normal
    open, high, low and close and between 40,000 and 243,000 lots of volume, so
    a zero settlement is impossible. They are nulled here, at the same seam the
    headers and dates are fixed, for the same reason FRED's holidays are parsed
    as nulls rather than zero-filled: a zero that
    reaches a consumer is silently wrong, where a null is either handled or
    raises. Left in, they made the SC0-vs-nearest comparison divide by zero
    (mean inf, std NaN) and could have turned a `spot_check_sc` sample date into
    a phantom settlement mismatch -- see decision log D-013.

    The per-contract exchange archive is unaffected: zero non-positive values
    across all 41,135 contract-days, so the series the thesis actually uses for
    cointegration, VECM and TAR never had this defect.
    """
    df = pl.from_pandas(df_pd.rename(columns=SC_COLUMN_MAP))
    date_expr = (
        pl.col("date").str.to_date()
        if df["date"].dtype == pl.Utf8
        else pl.col("date").cast(pl.Date)
    )
    return df.with_columns(
        date_expr,
        # Only settle is affected in the observed history, but every price
        # column is guarded: a zero price is never valid for a traded contract,
        # and a future vendor change should surface as a null, not as a price.
        *[
            pl.when(pl.col(c) > 0).then(pl.col(c)).otherwise(None).alias(c)
            for c in ("open", "high", "low", "close", "settle")
            if c in df.columns
        ],
    )


def download_sc(download_date: str, log_path: Path) -> pl.DataFrame:
    """Pull the SC0 main-continuous series from akshare and write raw + manifest.

    `futures_main_sina` returns the whole history in one call, unlike per-contract
    or per-day INE endpoints (see the D-009 write-up for the alternatives tested).
    """

    cached = _already_downloaded("SC0", download_date)
    if cached is not None:
        df = _normalise_sc(pd.read_csv(cached))
        print(f"SC0: already downloaded today, skipping ({cached.name})")
        return df

    def fetch() -> tuple[bytes, pl.DataFrame]:
        start = (
            datetime.strptime(FUTURES_START, "%Y-%m-%d")
            .replace(tzinfo=UTC)
            .strftime("%Y%m%d")
        )
        end = (
            datetime.strptime(config.CUTOFF, "%Y-%m-%d")
            .replace(tzinfo=UTC)
            .strftime("%Y%m%d")
        )
        df_pd = ak.futures_main_sina(symbol="SC0", start_date=start, end_date=end)
        if df_pd is None or df_pd.empty:
            raise RuntimeError("akshare returned no data for SC0")
        raw_bytes = df_pd.to_csv(index=False).encode()
        df = _normalise_sc(df_pd)
        _validate_sc(df)
        return raw_bytes, df

    raw_bytes, df = _fetch_with_retry(
        log_path, source="akshare", series_id="SC0", fetch_fn=fetch
    )
    rel_path, sha = _write_raw_atomic("sc_main", download_date, raw_bytes)
    _append_manifest(
        [
            {
                "file": f"data/raw/{rel_path}",
                "source": "akshare",
                "series_id": "SC0",
                "download_date": download_date,
                "rows": df.height,
                "sha256": sha,
            }
        ]
    )
    print(f"SC0: {df.height} rows, {df['date'].min()} to {df['date'].max()}")
    return df


def _stable_sample(dates: list, n: int, seed: int) -> list:
    """Pick `n` dates from a growing population reproducibly.

    `np.random.Generator.choice` picks by array INDEX, so its result depends on
    how many dates exist when it is called -- verified directly: the same seed
    against SC0's history today versus ten trading days from now (population
    2065 vs. 2075) picks an almost entirely different sample, which is the
    opposite of reproducible. Scoring each date by a hash of (seed, date value)
    and taking the lowest `n` scores depends only on each date's own value, so
    adding new dates at the end leaves every previous date's score, and its
    place in the sample, unchanged unless the new date's own score happens to
    rank in the global top `n`.
    """
    scored = sorted(
        dates,
        key=lambda d: hashlib.sha256(f"{seed}:{d.isoformat()}".encode()).hexdigest(),
    )
    return sorted(scored[:n])


def spot_check_sc(sc_df: pl.DataFrame, log_path: Path) -> pl.DataFrame:
    """Cross-check SC0 against INE's own exchange-sourced daily data on a
    reproducible sample of dates (THS-15 / DATA-02 acceptance criteria).

    For each sampled date this pulls every listed SC contract's official close
    and settlement price via `get_futures_daily` (the exchange feed, not Sina's
    front-end cache used for SC0 itself), finds the contract with that day's
    highest volume, and compares it to SC0's own values for the same date. A
    match identifies which contract SC0 actually tracks -- this both answers
    THS-15's "which contract is SC0" requirement and validates SC0's numbers,
    from the same ten dates. See decision log D-009 for the result.

    Returns the result rather than writing it: as of D-012 this is called from
    a notebook for visual inspection, not run unattended as part of `main()`
    writing a committed `data/checks/sc_spotcheck.csv` (that convention is
    retired). Persist the return value yourself if you want a record of it.
    """
    dates = _stable_sample(
        sc_df["date"].to_list(), SC_SPOT_CHECK_SAMPLE_SIZE, config.SEED
    )

    rows = []
    for d in dates:
        sc_rows = _fetch_ine_day(log_path, d.strftime("%Y%m%d"), "spotcheck")
        # An untraded contract's coerced volume is a real zero, not a missing
        # value -- fill_null before ranking, since Polars sorts null/NaN FIRST
        # in a descending sort, which would otherwise crown an untraded
        # contract "highest volume" and corrupt the contract-identity result.
        sc_rows = sc_rows.with_columns(pl.col("volume").fill_null(0))
        main_row = sc_rows.sort("volume", descending=True).row(0, named=True)
        sc0_row = sc_df.filter(pl.col("date") == d).row(0, named=True)
        rows.append(
            {
                "date": d.isoformat(),
                "sc0_close": sc0_row["close"],
                "sc0_settle": sc0_row["settle"],
                "matched_contract": main_row["symbol"],
                "matched_contract_volume": main_row["volume"],
                "matched_contract_close": main_row["close"],
                "matched_contract_settle": main_row["settle"],
                # None, not False, when SC0's own value is missing (Sina's
                # zero settlements, nulled in _normalise_sc): the contract
                # identity is simply untestable on that field that day, and
                # calling it a mismatch would read as a failed identity check.
                "close_matches": _prices_match(sc0_row["close"], main_row["close"]),
                "settle_matches": _prices_match(sc0_row["settle"], main_row["settle"]),
            }
        )
    result = pl.DataFrame(rows)
    testable = result.filter(pl.col("close_matches").is_not_null()).height
    print(
        f"SC spot-check: {result.height} dates, "
        f"{result['close_matches'].sum() or 0} close matches of {testable} testable"
    )
    return result


def download_fred(download_date: str, log_path: Path) -> dict[str, pl.DataFrame]:
    """Pull the three FRED CSV series and write raw + manifest rows.

    FRED's column is `observation_date`, not `DATE`; holidays come back as empty
    fields, not `.`. Both are handled by `null_values` here. The raw file keeps
    `observation_date`; only the in-memory frame this script uses is renamed.
    """
    frames: dict[str, pl.DataFrame] = {}
    manifest_rows = []
    for series_id, (name, max_staleness) in FRED_SERIES.items():
        cached = _already_downloaded(series_id, download_date)
        if cached is not None:
            df = pl.read_csv(cached, try_parse_dates=True, null_values=[".", ""])
            df = df.rename({"observation_date": "date"})
            frames[name] = df
            print(f"{series_id}: already downloaded today, skipping ({cached.name})")
            continue

        def fetch(
            series_id=series_id, max_staleness=max_staleness
        ) -> tuple[bytes, pl.DataFrame]:
            raw_bytes, df = _fred_csv(series_id, FUTURES_START)
            _validate_fred(df, series_id, max_staleness)
            return raw_bytes, df

        raw_bytes, df = _fetch_with_retry(
            log_path, source="FRED", series_id=series_id, fetch_fn=fetch
        )
        rel_path, sha = _write_raw_atomic(name, download_date, raw_bytes)
        manifest_rows.append(
            {
                "file": f"data/raw/{rel_path}",
                "source": "FRED",
                "series_id": series_id,
                "download_date": download_date,
                "rows": df.height,
                "sha256": sha,
            }
        )
        frames[name] = df
        last_row = df.drop_nulls(df.columns[1])[-1]
        print(
            f"{series_id}: {df.height} rows, last non-null {last_row[0, 0]} = {last_row[0, 1]}"
        )
    _append_manifest(manifest_rows)
    return frames


def _validate_validation(df: pl.DataFrame, series_id: str) -> None:
    """A validation series must start by the first week of `VALIDATION_START` and run to `VALIDATION_END`.

    Checked against that window and not against the cutoff: the replication counts rows to
    `VALIDATION_END`, the end of the paper's sample, and reads nothing later, but a series that FRED
    stopped updating earlier would otherwise download cleanly and give wrong counts only inside the
    replication.
    """
    non_null = df.drop_nulls(df.columns[1])
    if non_null.is_empty():
        raise RuntimeError(f"{series_id}: every observation is null")
    first, last = non_null["date"][0], non_null["date"][-1]
    start = date.fromisoformat(config.VALIDATION_START)
    end = date.fromisoformat(config.VALIDATION_END)
    if first > start + timedelta(days=7):
        raise RuntimeError(f"{series_id}: starts {first}, after {start}")
    if last < end - timedelta(days=7):
        raise RuntimeError(f"{series_id}: ends {last}, before {end}")


def download_validation(download_date: str, log_path: Path) -> None:
    """Pull the three series of the 2022 validation and write raw + manifest rows (D-059).

    Not part of the default run, which would start a new vintage for every series; run it alone
    with `--validation`. Idempotent in the same way as `download_fred`.
    """
    manifest_rows = []
    for manifest_id, (fred_id, name) in VALIDATION_SERIES.items():
        if _already_downloaded(manifest_id, download_date) is not None:
            print(f"{manifest_id}: already downloaded today, skipping")
            continue

        def fetch(fred_id=fred_id, manifest_id=manifest_id):
            raw_bytes, df = _fred_csv(fred_id, config.VALIDATION_START)
            _validate_validation(df, manifest_id)
            return raw_bytes, df

        raw_bytes, df = _fetch_with_retry(
            log_path, source="FRED", series_id=manifest_id, fetch_fn=fetch
        )
        rel_path, sha = _write_raw_atomic(name, download_date, raw_bytes)
        manifest_rows.append(
            {
                "file": f"data/raw/{rel_path}",
                "source": "FRED",
                "series_id": manifest_id,
                "download_date": download_date,
                "rows": df.height,
                "sha256": sha,
            }
        )
        print(f"{manifest_id}: {df.height} rows")
    _append_manifest(manifest_rows)


def quick_plot(
    futures: dict[str, pl.DataFrame], fred: dict[str, pl.DataFrame], out_path: Path
) -> None:
    """A sanity-check plot, not a numbered thesis figure (F1 is proper, S2 work)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10, 5))
    brent, wti = futures["brent_futures"], futures["wti_futures"]
    ax.plot(
        brent["date"], brent["Close"], label="Brent futures (BZ=F)", color="tab:blue"
    )
    ax.plot(wti["date"], wti["Close"], label="WTI futures (CL=F)", color="tab:orange")
    brent_spot, wti_spot = fred["brent_spot"], fred["wti_spot"]
    ax.plot(
        brent_spot["date"],
        brent_spot["DCOILBRENTEU"],
        "--",
        label="Brent spot (FRED)",
        color="tab:blue",
        alpha=0.4,
    )
    ax.plot(
        wti_spot["date"],
        wti_spot["DCOILWTICO"],
        "--",
        label="WTI spot (FRED)",
        color="tab:orange",
        alpha=0.4,
    )
    ax.set_title("Brent and WTI: futures vs spot (sanity check, not a thesis figure)")
    ax.set_ylabel("USD/bbl")
    ax.legend()
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=100)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sc-contracts",
        action="store_true",
        help=(
            "also pull every listed INE SC contract for every trading day "
            "(THS-19). Roughly 35 minutes: get_futures_daily has no batching, "
            "so it is one request per trading day. Resumable, and off by "
            "default so the ordinary six-series refresh stays under a minute."
        ),
    )
    parser.add_argument(
        "--refresh-sc-cache",
        action="store_true",
        help=(
            "re-fetch every SC trading day even if it is already cached, which "
            "is the only way to pick up a vendor revision to historical data. "
            "Implies --sc-contracts and costs the full ~35 minutes."
        ),
    )
    parser.add_argument(
        "--validation",
        action="store_true",
        help=(
            "pull only the three series of the 2022 validation (D-059) and nothing else, "
            "so that no series starts a new vintage."
        ),
    )
    args = parser.parse_args()

    download_date = datetime.now(tz=UTC).date().isoformat()
    log_path = _log_path()
    print(f"Logging attempts to {log_path}")
    if args.validation:
        download_validation(download_date, log_path)
        return
    download_futures(download_date, log_path)
    download_sc(download_date, log_path)
    download_fred(download_date, log_path)
    if args.sc_contracts or args.refresh_sc_cache:
        download_sc_contracts(download_date, log_path, refresh=args.refresh_sc_cache)
    print(
        "Data downloaded. Run spot_check_sc()/quick_plot() from a notebook to "
        "inspect it (D-012) -- they are no longer part of this default run."
    )


if __name__ == "__main__":
    main()
