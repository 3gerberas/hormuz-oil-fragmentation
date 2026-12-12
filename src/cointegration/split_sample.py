"""The Johansen test on the pre-war and the post-break windows, estimated apart, T14 (THS-50 / CORE-02).

A test on the full sample assumes the stability the closure puts in question
(`docs/plan/PROPOSAL.md` section 4), so the two windows are estimated separately:
`config.START` to `config.PREWAR_END`, and `config.BREAK` to `config.CUTOFF`.

**Each cell is T8's test.** `johansen.trace_rows` at the orders T8 runs (zero, one and
two lagged differences and any order SIC or AIC picks, searched to
`johansen.MAXLAGS`), with the raw trace and the Reinsel-Ahn correction under both
readings of its lag count beside it, as in T8 and T22. The raw statistic and its rank
are the pre-registered ones.

**The cells are frequency by window, and the pre-war window by calendar.** Daily and
weekly. The pre-war window runs on both calendars of T22: `Nulls preserved` keeps
2020-04-20, the day WTI settled at -$37.63 (`config.WTI_NEGATIVE_SETTLEMENT`), and
`Nulls preserved, day dropped` does not (D-016, D-043). The post-break window has no
such day, so it has one calendar. A logarithm needs every price positive, so the pre-war
cell that keeps the negative day has none.

**The post-break rank is descriptive.** It rests on a short window (`nobs` in T14
has the counts), which no asymptotic critical value suits, so every post-break row carries
`descriptive` and the thesis says so wherever it quotes one. The same rows carry `thin` where the
order leaves too little to estimate on, a flag and not a filter: every order the search
picks is reported (`PROPOSAL.md` §10).

**Every cell runs in both currencies** (THS-53). The USD system is the one the thesis
reads, and the CNY one is the same three prices with Shanghai in yuan (`johansen.series_of`),
estimated on the same rows (`complete` asks for all four prices), so a difference between the
two is the currency. Each row names its currency, and a CNY level is labelled `CNY levels`.
The post-break VECM and the headline test are THS-51's.
"""

from __future__ import annotations

import datetime as dt

import polars as pl

import config
from src.cointegration import johansen, prewar, reconcile
from src.common import outputs

PRE, POST = "Pre-war", "Post-break"
FREQUENCIES = reconcile.FACTORS["frequency"]
PRESERVED, TRIMMED = reconcile.PRESERVED, reconcile.TRIMMED
CURRENCIES = tuple(johansen.SHANGHAI)

#: A row is thin when its regressors per equation (a constant and one lagged
#: difference of every series for each lag) exceed this share of the rows its
#: statistic is computed on. A tuning choice of this stage, not a published rule.
THIN_SHARE = 0.5

#: Columns `johansen.trace_rows` carries for the replication and not for this table.
REPLICATION_COLUMNS = ("ffr_trace", "ffr_cv5")


def cells() -> list[tuple[str, str, str]]:
    """Frequency, window and calendar of every cell, pre-war first."""
    pre = [(f, PRE, c) for f in FREQUENCIES for c in (PRESERVED, TRIMMED)]
    post = [(f, POST, PRESERVED) for f in FREQUENCIES]
    return pre + post


def window_rows(
    panels: dict[tuple[str, str], pl.DataFrame],
    frequency: str,
    window: str,
    calendar: str,
) -> pl.DataFrame:
    """The rows one cell estimates on: the pre-war window, or the rows from
    `config.BREAK` to `config.CUTOFF`."""
    if window == PRE:
        return prewar.window_rows(panels, frequency, calendar)
    frame = reconcile.cell_rows(panels, frequency, reconcile.FULL, calendar)
    return frame.filter(pl.col("date") >= dt.date.fromisoformat(config.BREAK))


def label(transform: str, currency: str) -> str:
    """The transform as a row names it: `USD levels` is `CNY levels` in yuan; logarithms
    carry no currency."""
    return transform.replace("USD", currency)


def is_thin(k_ar_diff: int, t_eff: int) -> bool:
    """Whether `k_ar_diff` lags leave `t_eff` rows too few to estimate on."""
    regressors = len(johansen.SERIES) * k_ar_diff + 1
    return regressors > THIN_SHARE * t_eff


def is_estimable(k_ar_diff: int, t_eff: int) -> bool:
    """Whether `k_ar_diff` lags leave the weak-exogeneity test something to estimate.

    Its conditional regression has a constant, the lagged changes and the change being
    conditioned on, `N k + 2` regressors, and the levels left once they are taken out must
    still span the `N` series, or the matrix it inverts is singular. An order the criteria
    pick that a short window cannot carry is not an estimate, so it is not reported (none is
    left out on the thesis's data; the weekly post-break sample reaches 5 lagged differences).
    """
    n = len(johansen.SERIES)
    return t_eff - (n * k_ar_diff + 2) >= n


def specifications(window: str, frame: pl.DataFrame, currency: str = "USD"):
    """Every specification a cell estimates: the transform, the series as arrays, the order
    and the lag row of that order (which says whether SIC or AIC picked it). Logarithms are
    skipped where a price is not positive, and so are orders the window cannot estimate
    (`is_estimable`). The transform is the key of `johansen.TRANSFORMS`, whatever the
    currency; `label` names it for a row."""
    levels = frame.select(johansen.series_of(currency)).to_numpy()
    for transform, apply in johansen.TRANSFORMS.items():
        if transform == johansen.LOGS and (levels <= 0).any():
            continue
        y = apply(levels)
        lags = johansen.lag_rows(transform, window, y)
        picks = {r["k_ar_diff"]: r for r in lags}
        for k in johansen.orders(lags):
            if is_estimable(k, len(y) - 1 - k):
                yield transform, y, k, picks[k]


def cell_columns(
    frequency: str,
    window: str,
    calendar: str,
    frame: pl.DataFrame,
    currency: str = "USD",
) -> dict:
    """The columns that say which cell a row belongs to."""
    return {
        "frequency": frequency,
        "currency": currency,
        "calendar": calendar,
        "window": window,
        "descriptive": window == POST,
        **reconcile.cell_metadata(frame),
    }


def rows_for(
    frequency: str,
    window: str,
    calendar: str,
    frame: pl.DataFrame,
    currency: str = "USD",
) -> list[dict]:
    """T8-style rows for one cell: every transform defined, every order, every null."""
    cell = cell_columns(frequency, window, calendar, frame, currency)
    rows = []
    for transform, y, k, pick in specifications(window, frame, currency):
        for row in johansen.trace_rows(transform, window, y, (k,)):
            row = {c: v for c, v in row.items() if c not in REPLICATION_COLUMNS}
            rows.append(
                {
                    **cell,
                    **row,
                    "transform": label(transform, currency),
                    "sic_selected": pick["sic_selected"],
                    "aic_selected": pick["aic_selected"],
                    "thin": is_thin(k, row["t_eff"]),
                }
            )
    return rows


def build() -> pl.DataFrame:
    """T14 as a frame."""
    panels = prewar.load_panels()
    rows = []
    for currency in CURRENCIES:
        for frequency, window, calendar in cells():
            frame = window_rows(panels, frequency, window, calendar)
            rows += rows_for(frequency, window, calendar, frame, currency)
    return pl.DataFrame(rows, infer_schema_length=None)


def frequency_tag(frequency: str, currency: str = "USD") -> str:
    """The frequency part of a key: `daily`, and `cny_daily` in yuan."""
    mark = "" if currency == "USD" else f"{currency.lower()}_"
    return f"{mark}{frequency.lower()}"


def tag(window: str, frequency: str, currency: str = "USD") -> str:
    """The suffix of a key: `pre_daily`, `post_weekly`, and `pre_cny_daily` in yuan."""
    when = "pre" if window == PRE else "post"
    return f"{when}_{frequency_tag(frequency, currency)}"


def scalars(table: pl.DataFrame) -> dict[str, int | str]:
    """The numbers the prose quotes about the two windows, for each currency.

    The set of `currency_scalars` for USD under its own keys and for CNY under keys with
    `cny_` before the frequency (`split_n_pre_cny_daily`).
    """
    out = {}
    for currency in CURRENCIES:
        out |= currency_scalars(table.filter(pl.col("currency") == currency), currency)
    return out


def currency_scalars(table: pl.DataFrame, currency: str) -> dict[str, int | str]:
    """The numbers the prose quotes about the two windows, in one currency.

    One set per window and frequency, `split_<what>_<window>_<frequency>` with the
    window `pre` or `post`, on the headline cell: levels, two lagged differences,
    2020-04-20 kept (the pre-war window's calendar of T22). `n` is its rows, `rank`
    the trace rank at 5 per cent, and `rank_ra` and `rank_ra_hr` the same with the
    Reinsel-Ahn factor under the levels-VAR and the lagged-differences readings.
    `thin` counts, over every transform, calendar and order of the window and
    frequency, the rows flagged thin, and `specs` the specifications they are among.
    """
    head = table.filter(
        pl.col("headline")
        & (pl.col("calendar") == PRESERVED)
        & (pl.col("null") == johansen.NULLS[0])
    )
    out = {}
    for row in head.iter_rows(named=True):
        suffix = tag(row["window"], row["frequency"], currency)
        out[f"split_n_{suffix}"] = row["nobs"]
        for column in ("rank", "rank_ra", "rank_ra_hr"):
            out[f"split_{column}_{suffix}"] = row[column]
    first = table.filter(pl.col("null") == johansen.NULLS[0])
    specs = first.group_by("window", "frequency").agg(
        pl.len().alias("specs"), pl.col("thin").sum().alias("thin")
    )
    for row in specs.iter_rows(named=True):
        suffix = tag(row["window"], row["frequency"], currency)
        out[f"split_specs_{suffix}"] = row["specs"]
        out[f"split_thin_{suffix}"] = int(row["thin"])
    return out


def main() -> None:
    table = build()
    outputs.write_table(14, "split_sample_johansen", table)
    outputs.update_numbers(scalars(table))


if __name__ == "__main__":
    main()
