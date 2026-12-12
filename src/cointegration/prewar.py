"""The error-correction model on the pre-war window, T22 (THS-38 / REP-05).

T9 and T10 end in June 2023, the replication's last week. This stage extends the same
model to the whole pre-war sample, `config.START` to `config.PREWAR_END`, on the
thesis's own panels. It fixes the "pre" half of the headline comparison before that
comparison is made, and shows early whether the pre-war adjustment looks like the
replication's. It does not choose which cell carries forward; that is the author's
call.

**Each cell is T9's model**, estimated by `vecm.estimates` at the orders `johansen`
runs (zero, one and two lagged differences and any order SIC or AIC picks): rank one
imposed, an unrestricted constant, the trace rank carried beside the coefficients.
The rows are `reconcile.cell_rows`, which keeps the complete rows of our panel.

**The cells are frequency by calendar.** Daily and weekly, with the calendar as in
T10: `Nulls preserved` keeps 2020-04-20, the day WTI settled at -$37.63
(`config.WTI_NEGATIVE_SETTLEMENT`), and `Nulls preserved, day dropped` does not. The
window spans that day in both frequencies, so both are reported and the thesis-wide
treatment stays the author's decision (D-016, D-036). FFR's padded panels end in 2023,
so the forward-filled arm of T10 has no counterpart here.

**Logarithms are a check, where defined.** USD levels are the headline, as in T9.
A logarithm needs every price positive, and the cell that keeps the negative day has
none, so that cell has no logarithm rows; the cell that drops it does.

**Published values.** None: no study reports this window, so the columns of T9 that
hold FFR's numbers are absent.
"""

from __future__ import annotations

import datetime as dt

import polars as pl

import config
from src.cointegration import johansen, reconcile, vecm
from src.common import outputs

FREQUENCIES = reconcile.FACTORS["frequency"]
CALENDARS = (reconcile.PRESERVED, reconcile.TRIMMED)
SC = reconcile.LABEL
LEVEL = reconcile.LEVEL


def window_rows(
    panels: dict[tuple[str, str], pl.DataFrame], frequency: str, calendar: str
) -> pl.DataFrame:
    """The rows one cell estimates on: our panel to `config.PREWAR_END`."""
    return reconcile.cell_rows(panels, frequency, reconcile.PREWAR, calendar)


def rows_for(frequency: str, calendar: str, frame: pl.DataFrame) -> list[dict]:
    """T9-style rows for one cell: every transform defined, every order, every series.

    Beside each estimate sit what the order is (the Schwarz and Akaike picks of the
    cell) and the trace rank under both readings of the Reinsel-Ahn lag count, as in T8.
    """
    levels = frame.select(johansen.SERIES).to_numpy()
    cell = {
        "frequency": frequency,
        "calendar": calendar,
        "window": reconcile.PREWAR,
        **reconcile.cell_metadata(frame),
    }
    label = f"{frequency} {reconcile.PREWAR}"
    rows = []
    for transform, apply in johansen.TRANSFORMS.items():
        if transform == johansen.LOGS and (levels <= 0).any():
            continue
        y = apply(levels)
        lags = johansen.lag_rows(transform, label, y)
        picks = {r["k_ar_diff"]: r for r in lags}
        for k in johansen.orders(lags):
            trace = johansen.trace_rows(transform, label, y, (k,))[0]
            beside = {
                "sic_selected": picks[k]["sic_selected"],
                "aic_selected": picks[k]["aic_selected"],
                "rank_ra": trace["rank_ra"],
                "rank_ra_hr": trace["rank_ra_hr"],
                "headline": transform == johansen.HEADLINE_TRANSFORM
                and k == johansen.HEADLINE_LAGS,
            }
            rows += [
                {"transform": transform, **cell, **row, **beside}
                for row in vecm.estimates(y, k)
            ]
    return rows


def load_panels() -> dict[tuple[str, str], pl.DataFrame]:
    """The thesis's own two panels, keyed as `reconcile.cell_rows` reads them.

    The replication pair is not needed: its calendar is not one of the cells here.
    """
    return {
        key: pl.read_parquet(config.DATA_PROCESSED / name)
        for key, name in reconcile.PANELS.items()
        if key[1] == reconcile.PRESERVED
    }


def build() -> pl.DataFrame:
    """T22 as a frame."""
    panels = load_panels()
    rows = []
    for frequency in FREQUENCIES:
        for calendar in CALENDARS:
            frame = window_rows(panels, frequency, calendar)
            rows += rows_for(frequency, calendar, frame)
    return pl.DataFrame(rows, infer_schema_length=None)


def cell_outcomes(table: pl.DataFrame, transform: str) -> pl.DataFrame:
    """One row per cell and order of `transform`: Shanghai's and the others' smallest
    likelihood-ratio p-value, and the trace rank."""
    part = table.filter(pl.col("transform") == transform)
    return part.group_by("frequency", "calendar", "k_ar_diff").agg(
        pl.col("lr_p").filter(pl.col("series") == SC).first().alias("sc_p"),
        pl.col("lr_p").filter(pl.col("series") != SC).min().alias("others_p"),
        pl.col("johansen_rank").first().alias("rank"),
        pl.col("rank_ra").first().alias("rank_ra"),
        pl.col("rank_ra_hr").first().alias("rank_ra_hr"),
    )


def scalars(table: pl.DataFrame) -> dict[str, int | float | str]:
    """The numbers the prose quotes about the pre-war window.

    `prewar_n_*` are the observations of the headline cell on our calendar, daily and
    weekly, and `prewar_last_weekly` the last week, which is before `config.PREWAR_END`
    because Shanghai was closed for the Spring Festival, `prewar_weeks_after` the whole
    weeks between that Monday and the end. `prewar_kept_*` and
    `prewar_dropped_*` count, over the USD-levels cells and orders of each calendar,
    the specifications, those where Shanghai adjusts at 5 per cent (`sc_sig`) and those
    where Brent or WTI does (`others_sig`) by the likelihood-ratio test.
    `prewar_rank1_specs` and `prewar_rank3_specs` count the levels specifications in
    which the trace test finds one relation and three, and the same with the
    Reinsel-Ahn factor under the levels-VAR reading of its lag count (`_ra`) and the
    lagged-differences reading (`_hr`). `prewar_levels_cells` counts the levels cells
    and `prewar_headline_sic_cells` those where the Schwarz criterion picks the
    headline order. `prewar_logs_*` are the logarithm cells, which exist only where
    the negative day is dropped.
    """
    head = table.filter(
        pl.col("headline")
        & (pl.col("calendar") == reconcile.PRESERVED)
        & (pl.col("series") == SC)
    )
    cells = {r["frequency"]: r for r in head.iter_rows(named=True)}
    out = {
        "prewar_n_daily": cells[reconcile.DAILY]["nobs"],
        "prewar_n_weekly": cells[reconcile.WEEKLY]["nobs"],
        "prewar_last_weekly": str(cells[reconcile.WEEKLY]["last_date"]),
        "prewar_weeks_after": (
            dt.date.fromisoformat(config.PREWAR_END)
            - cells[reconcile.WEEKLY]["last_date"]
        ).days
        // 7,
    }
    levels = cell_outcomes(table, johansen.LEVELS)
    for tag, calendar in (
        ("kept", reconcile.PRESERVED),
        ("dropped", reconcile.TRIMMED),
    ):
        part = levels.filter(pl.col("calendar") == calendar)
        out[f"prewar_{tag}_specs"] = part.height
        out[f"prewar_{tag}_sc_sig"] = int((part["sc_p"] < LEVEL).sum())
        out[f"prewar_{tag}_others_sig"] = int((part["others_p"] < LEVEL).sum())
    for suffix, column in (("", "rank"), ("_ra", "rank_ra"), ("_hr", "rank_ra_hr")):
        for relations in (1, 3):
            counted = int((levels[column] == relations).sum())
            out[f"prewar_rank{relations}_specs{suffix}"] = counted
    out["prewar_levels_cells"] = levels.select("frequency", "calendar").unique().height
    picked = table.filter(
        (pl.col("transform") == johansen.LEVELS)
        & (pl.col("series") == SC)
        & (pl.col("k_ar_diff") == johansen.HEADLINE_LAGS)
        & pl.col("sic_selected")
    )
    out["prewar_headline_sic_cells"] = (
        picked.select("frequency", "calendar").unique().height
    )
    logs = cell_outcomes(table, johansen.LOGS)
    out["prewar_logs_specs"] = logs.height
    out["prewar_logs_sc_sig"] = int((logs["sc_p"] < LEVEL).sum())
    return out


def main() -> None:
    table = build()
    outputs.write_table(22, "vecm_prewar", table)
    outputs.update_numbers(scalars(table))


if __name__ == "__main__":
    main()
