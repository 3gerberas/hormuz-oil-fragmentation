"""Descriptive statistics and the first three figures, T4 and F1-F3 (THS-26).

Chapter 3 §3.5's job is to describe the panel before anything is tested on it,
split at the closure date so a reader can see what changed before any model
claims it. Nothing here estimates anything: no standard error, no test of a
hypothesis, only the shape of the data.

**Two conventions this module fixes, both visible in its output.**

*Logs, and the one price that has none.* The statistics are of log levels and
log differences, because every later stage works in logs. WTI settled at
-$37.63 on `config.WTI_NEGATIVE_SETTLEMENT`, the one non-positive price in the
panel, and a logarithm of it does not exist. That observation is therefore
absent from WTI's log statistics, and so are the two log returns either side of
it, since both are differences involving it. The count is published as
`desc_wti_log_excluded` rather than passed over: three missing observations out
of nineteen hundred change nothing, but a reader comparing WTI's `n` against
Brent's deserves to be told why they differ rather than left to wonder. The
price itself stays in the panel, which is a user decision (D-016) and not this
module's to revisit. The excluded days fall in the pre-war window, so the
post-break statistics are untouched.

*Spreads in dollars.* F2 plots Brent - SC and Brent - WTI in $/bbl rather than
as log ratios. The band of inaction the thesis goes on to estimate is in
$/bbl (proposal §7 Stage D, and Fattouh's \\$11.70-13.30 bands), so a reader
who has seen F2 can hold the threshold result against it directly. The log
spread is the right object for the cointegration arithmetic and appears there.

**The windows** are the pre-war and post-break samples of proposal §6.5:
`START` to `PREWAR_END`, and `BREAK` to `CUTOFF`. Only a weekend lies between
them, so no trading day falls outside both and the two samples are adjacent in
the panel rather than separated by a gap. What the split holds out is not a day
but a return: `window()` drops each sample's opening difference, because a
difference reaches back to the price before the window, so the return dated
`BREAK` is measured from the last pre-war close. That one return is the closure
itself -- the event, not a regime -- and it belongs to neither sample.

The returns are differences of the **unadjusted** front-line levels, the same
levels the cointegration stages use, so a contract roll contributes a jump of
its own and no roll adjustment is applied here. `ARCHITECTURE.md` invariant 4 reserves
roll-adjusted returns for the hedge ratios and the VaR/ES work; T4 and F3
describe the traded front line instead, which is recorded in
`docs/logs/limitations.md` rather than left for a reader to infer.
"""

from __future__ import annotations

import numpy as np
import polars as pl
from scipy import stats

import config
from src.common import outputs, style

#: Panel column -> the label the thesis uses for it. `sc_cny` is carried because
#: `PROPOSAL.md` §6.3 analyses SC in both currencies; only the USD leg is
#: plotted, since a CNY line on a dollar axis would be meaningless.
SERIES = {
    "brent": "Brent",
    "wti": "WTI",
    "sc_usd": "Shanghai SC, USD",
    "sc_cny": "Shanghai SC, CNY",
}

#: The two described samples. Named rather than computed so the table's own
#: column says which window a row belongs to.
WINDOWS = {
    "pre-war": (config.START, config.PREWAR_END),
    "post-break": (config.BREAK, config.CUTOFF),
}

#: Trading days per year, for annualising a standard deviation of daily returns.
TRADING_DAYS = 252

#: F3's window. Thirty sessions is about six weeks: long enough to be a level
#: rather than noise, short enough to still move inside the 147-day post-break
#: sample.
VOL_WINDOW = 30

#: How many of those thirty must exist. The only undefined returns in the whole
#: panel are the two around `config.WTI_NEGATIVE_SETTLEMENT`, so tolerating two
#: is exactly enough to bridge them and nothing else. Requiring all thirty blanks
#: WTI's volatility for THIRTY-ONE sessions beginning on the most volatile day in
#: the sample -- and the hole is invisible, because an undrawn segment looks like
#: a steep line rather than missing data. `tests/description/test_descriptives.py` pins this.
VOL_MIN_SAMPLES = VOL_WINDOW - 2


def panel() -> pl.DataFrame:
    """The daily panel, which `src.ingest.panels` has already written."""
    return pl.read_parquet(config.DATA_PROCESSED / "panel_daily.parquet").sort("date")


def with_logs(frame: pl.DataFrame) -> pl.DataFrame:
    """Add a log level and a log return for every series in `SERIES`.

    A non-positive price has no logarithm, so it is made null before the log
    is taken and that null propagates into the differences either side of it.
    The nulls are left in place here and dropped where the statistics are taken,
    so the drop happens in one place and is counted. `finite()` removes nulls
    and non-finite floats alike, which is why the distinction never reaches a
    statistic.
    """
    out = frame
    for name in SERIES:
        out = out.with_columns(
            pl.when(pl.col(name) > 0)
            .then(pl.col(name))
            .otherwise(None)
            .log()
            .alias(f"log_{name}")
        )
    return out.with_columns(
        [pl.col(f"log_{name}").diff().alias(f"ret_{name}") for name in SERIES]
    )


def finite(frame: pl.DataFrame, column: str) -> np.ndarray:
    """`column` as a float array with nulls and non-finite values removed."""
    values = frame[column].to_numpy().astype(float)
    return values[np.isfinite(values)]


def describe(values: np.ndarray) -> dict[str, object]:
    """Mean, dispersion, shape and a normality test for one sample.

    Excess kurtosis (`fisher=True`), so 0 is Gaussian rather than 3. Jarque-Bera
    is reported with its p-value because §7 requires a test statistic to arrive
    with something to judge it against; the p is written as a label below
    0.001, since three decimal places would print it as zero.
    """
    jb, p = stats.jarque_bera(values)
    return {
        "n": len(values),
        "mean": round(float(np.mean(values)), 4),
        "sd": round(float(np.std(values, ddof=1)), 4),
        "skew": round(float(stats.skew(values)), 3),
        "excess_kurtosis": round(float(stats.kurtosis(values, fisher=True)), 3),
        "jarque_bera": round(float(jb), 1),
        "jb_p": "< 0.001" if p < 0.001 else f"{p:.3f}",
    }


def window(frame: pl.DataFrame, name: str) -> pl.DataFrame:
    """The rows of window `name`, without the opening return.

    A log return is a difference, so the first return inside a window is
    measured from the last price before it. For `post-break` that price is the
    final pre-war close, which makes the opening return the closure's own jump:
    the event rather than the regime, and the windows exist to hold the two
    apart. Nulling it keeps the rule uniform instead of special-casing one
    window -- `pre-war` opens on the panel's first row, whose difference is
    already null, so the same operation costs it nothing.

    Levels are untouched, so `height` and the spread means still count every
    trading day in the window.
    """
    start, end = WINDOWS[name]
    rows = frame.filter(
        pl.col("date").is_between(
            pl.lit(start).str.to_date(), pl.lit(end).str.to_date()
        )
    )
    opening = rows["date"].min()
    return rows.with_columns(
        [
            pl.when(pl.col("date") == opening)
            .then(pl.lit(None, dtype=pl.Float64))
            .otherwise(pl.col(f"ret_{series}"))
            .alias(f"ret_{series}")
            for series in SERIES
        ]
    )


def table(logs: pl.DataFrame) -> pl.DataFrame:
    """T4: one row per series, window and quantity."""
    rows = []
    for series, label in SERIES.items():
        for name in WINDOWS:
            sample = window(logs, name)
            for quantity, column in (
                ("log level", f"log_{series}"),
                ("log return", f"ret_{series}"),
            ):
                rows.append(
                    {"series": label, "window": name, "quantity": quantity}
                    | describe(finite(sample, column))
                )
    return pl.DataFrame(rows)


def annualised_volatility(frame: pl.DataFrame, series: str) -> float:
    """Annualised standard deviation of daily log returns, in per cent."""
    return float(
        np.std(finite(frame, f"ret_{series}"), ddof=1) * np.sqrt(TRADING_DAYS) * 100
    )


def figure_levels(frame: pl.DataFrame) -> object:
    """F1: the three system series in dollars, with the closure marked."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots()
    dates = frame["date"].to_list()
    for series, key in (("brent", "brent"), ("wti", "wti"), ("sc_usd", "sc")):
        ax.plot(
            dates,
            frame[series].to_list(),
            color=style.SERIES_COLOUR[key],
            label=SERIES[series],
        )
    ax.axhline(0, color="#999999", linewidth=0.5, zorder=0)
    style.mark_break(ax, align="right")
    style.mark_event(ax, config.WTI_NEGATIVE_SETTLEMENT, "WTI < 0", align="right")
    style.flush_x(ax)
    ax.set_ylabel("USD per barrel")
    ax.legend(loc="lower center")
    return fig


def figure_spreads(frame: pl.DataFrame) -> object:
    """F2: Brent - SC and Brent - WTI in dollars per barrel."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots()
    dates = frame["date"].to_list()
    ax.plot(
        dates,
        (frame["brent"] - frame["sc_usd"]).to_list(),
        color=style.SERIES_COLOUR["sc"],
        label="Brent - SC",
    )
    ax.plot(
        dates,
        (frame["brent"] - frame["wti"]).to_list(),
        color=style.SERIES_COLOUR["wti"],
        label="Brent - WTI",
    )
    ax.axhline(0, color="#999999", linewidth=0.5, zorder=0)
    style.mark_break(ax, align="right")
    style.flush_x(ax)
    ax.set_ylabel("USD per barrel")
    ax.legend(loc="lower left")
    return fig


def figure_volatility(frame: pl.DataFrame) -> object:
    """F3: rolling annualised volatility of daily log returns."""
    import matplotlib.pyplot as plt

    rolling = frame.with_columns(
        [
            (
                pl.col(f"ret_{series}").rolling_std(
                    VOL_WINDOW, min_samples=VOL_MIN_SAMPLES
                )
                * np.sqrt(TRADING_DAYS)
                * 100
            ).alias(f"vol_{series}")
            for series in ("brent", "wti", "sc_usd")
        ]
    )
    fig, ax = plt.subplots()
    dates = rolling["date"].to_list()
    for series, key in (("brent", "brent"), ("wti", "wti"), ("sc_usd", "sc")):
        ax.plot(
            dates,
            rolling[f"vol_{series}"].to_list(),
            color=style.SERIES_COLOUR[key],
            label=SERIES[series],
        )
    style.mark_break(ax, align="right")
    style.mark_event(ax, config.WTI_NEGATIVE_SETTLEMENT, "WTI < 0", align="right")
    style.flush_x(ax)
    ax.set_ylabel(f"{VOL_WINDOW}-session volatility, annualised %")
    ax.legend(loc="upper center")
    return fig


def weekly_counts() -> dict[str, int]:
    """Weekly (Monday) observations in each described window."""
    weekly = pl.read_parquet(config.DATA_PROCESSED / "panel_weekly.parquet")
    counts = {}
    for name, (start, end) in WINDOWS.items():
        tag = "pre" if name == "pre-war" else "post"
        counts[f"desc_n_{tag}_weekly"] = weekly.filter(
            pl.col("date").is_between(
                pl.lit(start).str.to_date(), pl.lit(end).str.to_date()
            )
        ).height
    return counts


def scalars(frame: pl.DataFrame, logs: pl.DataFrame) -> dict[str, object]:
    """The values §3.5 quotes."""
    values: dict[str, object] = {
        # The dates that define the split, published rather than typed into the
        # prose: §3.5 names all three, and `ARCHITECTURE.md` invariant 6 keeps every quoted
        # scalar in `numbers.json` so that moving a constant in `config.py`
        # moves the manuscript with it.
        "break_date": config.BREAK,
        "prewar_end": config.PREWAR_END,
        "wti_negative_settlement": config.WTI_NEGATIVE_SETTLEMENT,
        "desc_vol_window_days": VOL_WINDOW,
        "desc_n_pre": window(logs, "pre-war").height,
        "desc_n_post": window(logs, "post-break").height,
        **weekly_counts(),
        # Measured against Brent, which loses nothing: the difference IS the
        # exclusion. Counting WTI's nulls directly would also catch the first
        # row, whose difference is null for every series, and need a correction
        # that could silently go wrong.
        "desc_wti_log_excluded": int(
            (len(finite(logs, "log_brent")) - len(finite(logs, "log_wti")))
            + (len(finite(logs, "ret_brent")) - len(finite(logs, "ret_wti")))
        ),
    }
    for name in WINDOWS:
        sample = window(logs, name)
        tag = "pre" if name == "pre-war" else "post"
        for series, key in (("brent", "brent"), ("wti", "wti"), ("sc_usd", "sc")):
            values[f"desc_vol_{tag}_{key}"] = round(
                annualised_volatility(sample, series), 1
            )
        values[f"desc_spread_brent_sc_{tag}"] = round(
            float((sample["brent"] - sample["sc_usd"]).mean()), 2
        )
        values[f"desc_spread_brent_wti_{tag}"] = round(
            float((sample["brent"] - sample["wti"]).mean()), 2
        )
    return values


def main() -> None:
    style.apply()
    frame = panel()
    logs = with_logs(frame)

    outputs.write_table(4, "descriptives", table(logs))
    outputs.write_figure(1, "levels", figure_levels(frame))
    outputs.write_figure(2, "spreads", figure_spreads(frame))
    outputs.write_figure(3, "volatility", figure_volatility(logs))
    outputs.update_numbers(scalars(frame, logs))


if __name__ == "__main__":
    main()
