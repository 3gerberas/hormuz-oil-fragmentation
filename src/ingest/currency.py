"""SC in both USD and CNY (THS-20 / DATA-05).

    uv run -m src.ingest.currency

SC settles in yuan while Brent and WTI settle in dollars, so the system cannot
be estimated until the three are in one unit. `PROPOSAL.md` §6.3 requires SC
analysed in **both** currencies rather than one: converting embeds a second
I(1) process, CNY/USD, in the SC leg, and the proposal (§7 point 5) makes the
CNY rerun a standing robustness check rather than an optional extra. Both
series are therefore written, and neither is the privileged one.

Reads only `data/raw/`, so it needs no network, unlike `src.ingest.download`.

**Direction.** FRED `DEXCHUS` is yuan per dollar, so a dollar price is
`settle / fx`, not `settle * fx`. Checked against a known pair rather than
inferred from the series name: the nearest contract (SC2610) settled at 695.7
on 2026-09-30 and DEXCHUS was 6.7045 that day, giving 103.77 USD/bbl against
Brent's 103.53. The inverse gives 4,664, which is not a crude price.

The pair must be read off the NEAREST-contract series, not `SC0`. An earlier
version of this note quoted 696.1, which is `SC0`'s main-contract settlement
that day, and so cited the one series D-009 established this thesis does not
use. The direction was right and the evidence was from the wrong object.

**Why an as-of join and not a plain left join plus forward fill.** FX prints on
US business days and SC trades on the Shanghai calendar, so the two calendars
disagree on 85 of SC's 2,068 days. A left join keyed on the SC date silently
DISCARDS every FX observation that lands on a day SC did not trade, and a
forward fill afterwards then carries a staler rate than the data supports. The
concrete case: INE was shut on Friday 2026-09-25 for the Mid-Autumn Festival,
so a left join loses that day's rate entirely, and the next SC trading day
inherits the 24th's instead of the 25th's.
`join_asof(strategy="backward")` takes the most recent rate on or before each SC
date and keeps the rate's own date, so the substitution is auditable per row.

The cutoff used to be the sharpest illustration of this: until the 2026-10-07
pull, `DEXCHUS` stopped at 2026-09-25 and 2026-09-30 carried a rate three
business days old, exactly at `config.FILL_CAP`. It no longer is -- the cutoff
now has its own same-day rate at lag 0 (D-023) -- so the example above is the
mechanism rather than a live case.
"""

from __future__ import annotations

import numpy as np
import polars as pl

import config
from src.common import outputs
from src.ingest import snapshot
from src.ingest.sc_series import build_nearest_series

FX_SERIES_ID = "DEXCHUS"
SC_SERIES_ID = "SC_ALL"

# Columns carried into both processed series. The liquidity diagnostics travel
# with the price because `limitations.md` quantifies the thin front-line days
# from them (THS-19, D-013); dropping them here would strand that claim.
CARRIED = ("date", "symbol", "volume", "open_interest")


def load_fx(download_date: str) -> pl.DataFrame:
    """`DEXCHUS` as (date, fx), with FRED's holiday blanks dropped.

    The blanks are genuine non-observations, not zeros, so they are removed
    rather than filled here; bridging them is the as-of join's job, under an
    explicit cap.
    """
    path = config.raw_dir(download_date) / "cny_usd_fx.csv"
    if not path.exists():
        raise SystemExit(f"{path} not found; run `uv run -m src.ingest.download` first")
    return (
        pl.read_csv(path, try_parse_dates=True, null_values=[".", ""])
        .rename({"observation_date": "date", FX_SERIES_ID: "fx"})
        .drop_nulls("fx")
        .select("date", "fx")
        .sort("date")
    )


def _business_day_lag(sc_dates: pl.Series, fx_dates: pl.Series) -> pl.Series:
    """Business days between each FX observation and the SC day using it.

    Monday-to-Friday only, no holiday table -- the same simplification
    `src.ingest.rolls` makes for the expiry calendar, and for the same reason: this
    repo has neither a US nor a Chinese holiday calendar. It can understate
    staleness by a day around a holiday, which is recorded in `limitations.md`.
    """
    # An SC day earlier than every FX observation gets a null `fx_date` from the
    # as-of join, and `np.busday_count` RAISES on NaT rather than returning a
    # sentinel -- found by a test, not in production, since FX history currently
    # starts before SC's. Those rows get a null lag, which the cap then treats
    # as unusable, so the price is nulled rather than the run crashing.
    known = fx_dates.is_not_null().to_numpy()
    lag: list[int | None] = [None] * len(fx_dates)
    if known.any():
        begin = fx_dates.drop_nulls().to_numpy().astype("datetime64[D]")
        end = sc_dates.to_numpy()[known].astype("datetime64[D]")
        for i, value in zip(np.flatnonzero(known), np.busday_count(begin, end)):
            lag[i] = int(value)
    return pl.Series("fx_lag_business_days", lag, dtype=pl.Int64)


def attach_fx(sc: pl.DataFrame, fx: pl.DataFrame, fill_cap: int) -> pl.DataFrame:
    """Attach the most recent FX rate on or before each SC trading day.

    `fill_cap` bounds how stale a carried rate may be, in BUSINESS days, per
    `ARCHITECTURE.md` invariant 3. Business rather than calendar days because FX does not
    print at weekends: a Friday rate used on the following Monday is one
    business day old but three calendar days old, and counting calendars would
    discard ordinary weekends as if they were missing data. Measured over the
    full sample the business-day lag never exceeds 3, while the calendar-day lag
    reaches 5 at the cutoff -- the 2026-09-30 row, which a calendar count would
    throw away.

    Rows whose rate is staler than the cap keep a null `fx` and a null USD
    price: §6 rule 3 requires nulls preserved, never silently bridged.
    """
    joined = sc.sort("date").join_asof(
        fx.with_columns(pl.col("date").alias("fx_date")),
        on="date",
        strategy="backward",
    )
    lag = _business_day_lag(joined["date"], joined["fx_date"])
    return joined.with_columns(lag).with_columns(
        pl.when(pl.col("fx_lag_business_days").fill_null(fill_cap + 1) <= fill_cap)
        .then(pl.col("fx"))
        .otherwise(None)
        .alias("fx")
    )


def build(download_date: str | None = None) -> dict[str, pl.DataFrame]:
    """The SC front-line series in CNY and in USD, written to `data/processed/`."""
    if download_date is None:
        # Report the resolution, not just its date: `ignored` is how a caller
        # says it is deliberately not using the newest file available (D-014).
        # Dropping it would let this stage build from a stale vintage silently,
        # which is the exact failure D-014 exists to prevent.
        resolution = snapshot.resolve([SC_SERIES_ID, FX_SERIES_ID])
        print(snapshot.describe(resolution))
        date = resolution["date"]
    else:
        date = download_date
    sc = build_nearest_series(date)
    attached = attach_fx(sc, load_fx(date), config.FILL_CAP)

    cny = attached.select(*CARRIED, pl.col("settle").alias("settle_cny"))
    usd = attached.select(
        *CARRIED,
        (pl.col("settle") / pl.col("fx")).alias("settle_usd"),
        "fx",
        "fx_date",
        "fx_lag_business_days",
    )

    config.DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    for name, df in [("sc_cny", cny), ("sc_usd", usd)]:
        path = config.DATA_PROCESSED / f"{name}.parquet"
        df.write_parquet(path)
        print(f"wrote {path.relative_to(config.ROOT)}  ({df.height} rows)")
    return {"sc_cny": cny, "sc_usd": usd}


def fx_coverage(usd: pl.DataFrame) -> dict:
    """How the dollar series got its exchange rates.

    A row whose rate the cap nulled is NOT a carried row: it has no rate at
    all. Counting it as carried, and letting its lag set the reported maximum,
    overstated both -- and these figures are quoted in Chapter 3, which says
    the non-same-day days "take the most recent rate on or before them". That
    sentence is false for a nulled row, so the counts must exclude them.
    Unreachable while the cap never binds, but the cutoff currently sits
    exactly at the cap, so one more day of FRED lag would make it live.
    """
    usable = usd.filter(pl.col("fx").is_not_null())
    same_day = usable.filter(pl.col("fx_lag_business_days") == 0).height
    carried = usable.filter(pl.col("fx_lag_business_days") > 0).height
    max_lag = carried and int(usable["fx_lag_business_days"].max())
    return {
        "sc_fx_same_day_days": same_day,
        "sc_fx_carried_days": carried,
        "sc_fx_max_lag_business_days": max_lag,
        "sc_usd_missing_days": usd["settle_usd"].null_count(),
        "fill_cap": config.FILL_CAP,
    }


def main() -> None:
    usd = build()["sc_usd"]
    cover = fx_coverage(usd)
    print(
        f"SC in USD: {usd.height} days, {cover['sc_fx_same_day_days']} with a "
        f"same-day rate ({100 * cover['sc_fx_same_day_days'] / usd.height:.1f}%), "
        f"{cover['sc_fx_carried_days']} carried, "
        f"{cover['sc_usd_missing_days']} without a usable rate"
    )
    print(
        f"  max staleness among carried rates: "
        f"{cover['sc_fx_max_lag_business_days']} business days "
        f"(cap {config.FILL_CAP})"
    )
    outputs.update_numbers(cover)


if __name__ == "__main__":
    main()
