"""The unit-root suite on the thesis panels, T6 (THS-33 / REP-01).

Every later stage assumes the three prices are I(1): cointegration is defined
between integrated series and Johansen's trace statistic is not valid on
anything else. This stage is where that assumption is tested, under the rule
fixed in D-008 before any test was run, and where a series that fails it is
reported "ambiguous" rather than waved through.

**What is tested.** Log prices, in levels and in first differences, for Brent,
WTI and Shanghai SC in both currencies. The replication window is also tested on
the price levels themselves, because the lag-order and rank stage (D-034)
estimates in dollars, and on the 221 weeks before the test sample, because that
is the window whose statistics match the published ones; a `transform` column
says which (`log` or `level`), and every count the thesis quoted before these
rows existed is still counted over log prices alone. The differences are there for the I(2)
check, not for a verdict of their own: a series that is I(1) in levels should be
stationary in differences, and the same rule is applied to them with `I(0)`
meaning stationary.

**Two kinds of sample, kept apart.** The thesis's own daily and weekly panels
(`OWN`) carry the headline counts. The weekly panel the Fanelli, Fontana and
Rotondi replication estimates on (`REPLICATION`, padded weekdays and an
unbounded carry-forward, D-016) is tested too, because Gate 2 assumes I(1) there.
That is an exception to D-016's rule that the replication panels never feed the
results chapters, recorded in D-033. It is why `scalars` counts the I(1) and
ambiguous verdicts of the two apart: a count that mixed them would credit the
thesis's own series with the replication panel's cleaner verdicts. The counts
that state something true of every sample (first differences, Zivot-Andrews and
the replication rows under all specifications) span them instead.

**Specifications are all reported.** The verdict quoted in the thesis comes from
a constant and an SIC lag (`BASELINE`). The table also carries a constant and
trend and the AIC lag, because the verdict can flip with either and `PROPOSAL.md`
§10 requires every specification searched to be shown, not the one that
read best. `numbers.json` counts how many baseline verdicts change under each.

**Zivot-Andrews is beside the rule, not in it.** It tests a unit root against
stationarity around one break at an unknown date, and is the plan's Perron-type
test. The pre-registered rule is the four-test rule, so a Zivot-Andrews
rejection is reported next to the verdict and never changes it. Its estimated
break date is a by-product, and is not a break test: Bai-Perron and
Gregory-Hansen are (the breaks stage).

**Two things in the data the tests take as they come.** WTI settled at -$37.63 on
`config.WTI_NEGATIVE_SETTLEMENT` (D-016 keeps it in the panel). The regressions
need an unbroken series, so that one observation is removed and the series is
spliced: the difference across the gap spans two periods, and one observation is
lost from each of the daily (of 2,068) and weekly (of 404) panels.
`src.description.descriptives` instead leaves a null and drops the two returns either side. And the daily and weekly panels carry forward-filled Brent and WTI
days, up to `config.FILL_CAP`, which are flagged in the panel and left in, as in
the descriptives (D-024).
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl

import config
from core_lib import integration
from src.common import outputs
from src.description.descriptives import SERIES

OWN, REPLICATION = "Full", "Replication window"

#: The weeks of the replication panel before `config.FFR_TEST_START`, the training
#: sample of the study being replicated.
TRAINING = "Replication training"

#: (sample, frequency, panel file). The replication panel is the weekly Gate 2
#: one, ending 30 June 2023.
SAMPLES = (
    (OWN, "daily", "panel_daily.parquet"),
    (OWN, "weekly", "panel_weekly.parquet"),
    (REPLICATION, "weekly", "panel_ffr_weekly.parquet"),
    (TRAINING, "weekly", "panel_ffr_weekly.parquet"),
)

#: Which transforms each sample is tested in. The thesis's own panels are tested
#: in logs only; the replication samples in dollar levels too.
LOG, LEVEL = "log", "level"
TRANSFORMS = {
    OWN: (LOG,),
    REPLICATION: (LOG, LEVEL),
    TRAINING: (LOG, LEVEL),
}

#: Every (deterministic term, lag criterion) the table reports.
SPECS = (("c", "bic"), ("c", "aic"), ("ct", "bic"), ("ct", "aic"))

#: The one whose verdict the thesis quotes.
BASELINE = SPECS[0]

#: An I(1) verdict whose DF-GLS p-value is within this much above 5 per cent is
#: one small change of specification from "ambiguous".
MARGIN = 0.01

KEYS = ["series", "sample", "frequency"]


def log_level(frame: pl.DataFrame, column: str) -> tuple[list, np.ndarray]:
    """Dates and log levels of `column`, with non-positive prices removed."""
    kept = frame.filter(pl.col(column) > 0)
    return kept["date"].to_list(), np.log(kept[column].to_numpy())


def level(frame: pl.DataFrame, column: str) -> tuple[list, np.ndarray]:
    """Dates and price levels of `column`, as they are."""
    return frame["date"].to_list(), frame[column].to_numpy()


def rows_for(
    label: str,
    sample: str,
    frequency: str,
    dates: list,
    y: np.ndarray,
    transform: str = LOG,
) -> list[dict]:
    """T6 rows for one series on one sample: both forms under every spec."""
    rows = []
    for form, values, when in (
        ("level", y, dates),
        ("difference", np.diff(y), dates[1:]),
    ):
        for trend, method in SPECS:
            t = integration.unit_root_tests(
                values, trend, method, zivot_andrews=form == "level"
            )
            break_date = str(when[t.pop("za_break")]) if "za_break" in t else None
            rows.append(
                {
                    "series": label,
                    "sample": sample,
                    "frequency": frequency,
                    "form": form,
                    "trend": trend,
                    "lag_criterion": method,
                    "n": len(values),
                    **t,
                    "za_break_date": break_date,
                    "verdict": integration.verdict(
                        t["adf_p"], t["pp_p"], t["dfgls_p"], t["kpss_p"]
                    ),
                    "transform": transform,
                }
            )
    return rows


def build() -> pl.DataFrame:
    """T6 as a frame."""
    rows = []
    for sample, frequency, file in SAMPLES:
        frame = pl.read_parquet(config.DATA_PROCESSED / file).sort("date")
        if sample == TRAINING:
            frame = frame.filter(
                pl.col("date") < dt.date.fromisoformat(config.FFR_TEST_START)
            )
        for transform in TRANSFORMS[sample]:
            prepare = log_level if transform == LOG else level
            for column, label in SERIES.items():
                dates, y = prepare(frame, column)
                rows += rows_for(label, sample, frequency, dates, y, transform)
    return pl.DataFrame(rows, infer_schema_length=None)


def pick(
    table: pl.DataFrame,
    form: str,
    spec=BASELINE,
    sample: str | None = None,
    transform: str = LOG,
) -> pl.DataFrame:
    """Rows of one form under one specification and transform, optionally of one
    sample. Log prices unless told otherwise, which is what every count that
    predates the level rows means."""
    out = table.filter(
        (pl.col("form") == form)
        & (pl.col("trend") == spec[0])
        & (pl.col("lag_criterion") == spec[1])
        & (pl.col("transform") == transform)
    )
    return out if sample is None else out.filter(pl.col("sample") == sample)


def count(frame: pl.DataFrame, verdict: str) -> int:
    """Rows of `frame` carrying `verdict`."""
    return frame.filter(pl.col("verdict") == verdict).height


def changed(base: pl.DataFrame, alt: pl.DataFrame) -> int:
    """Series-and-sample combinations whose verdict differs between two specs."""
    both = base.join(alt, on=KEYS, suffix="_alt")
    return both.filter(pl.col("verdict") != pl.col("verdict_alt")).height


def window_counts(
    table: pl.DataFrame, sample: str, transform: str, tag: str
) -> dict[str, int]:
    """Series, I(1) verdicts and ambiguous verdicts at the baseline for one
    sample and transform, under the keys `ur_<tag>_series`, `_i1` and `_ambiguous`."""
    rows = pick(table, "level", sample=sample, transform=transform)
    return {
        f"ur_{tag}_series": rows.height,
        f"ur_{tag}_i1": count(rows, "I(1)"),
        f"ur_{tag}_ambiguous": count(rows, "ambiguous"),
    }


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The counts the prose quotes. The thesis's own panels and the replication
    window are counted apart, and the specification each is taken under is in
    its name: baseline unless it says AIC or trend. Three counts make a claim that
    is true of every sample or of none, and span all of them: first differences,
    Zivot-Andrews, and the replication rows (`ur_rep_spec_*`), which are all four
    specifications of the four series. All of them are over log prices; the
    `ur_rep_lev_*`, `ur_train_log_*` and `ur_train_lev_*` counts are the rows
    added for the replication stage, one set per sample and transform.
    """
    own = pick(table, "level", sample=OWN)
    levels = pick(table, "level")
    diffs = pick(table, "difference")
    replication = table.filter(
        (pl.col("form") == "level")
        & (pl.col("sample") == REPLICATION)
        & (pl.col("transform") == LOG)
    )
    own_i1 = own.filter(pl.col("verdict") == "I(1)")
    return {
        "ur_own_series": own.height,
        "ur_own_i1": count(own, "I(1)"),
        "ur_own_i0": count(own, "I(0)"),
        "ur_own_ambiguous": count(own, "ambiguous"),
        "ur_changed_under_aic": changed(own, pick(table, "level", ("c", "aic"), OWN)),
        "ur_changed_under_trend": changed(
            own, pick(table, "level", ("ct", "bic"), OWN)
        ),
        "ur_i1_with_trend": count(pick(table, "level", ("ct", "bic"), OWN), "I(1)"),
        "ur_rep_series": pick(table, "level", sample=REPLICATION).height,
        "ur_rep_spec_rows": replication.height,
        "ur_rep_spec_i1": count(replication, "I(1)"),
        "ur_diff_total": diffs.height,
        "ur_diff_i0": count(diffs, "I(0)"),
        "ur_za_total": levels.height,
        "ur_za_rejects": levels.filter(pl.col("za_p") < integration.ALPHA).height,
        "ur_own_i1_marginal": own_i1.filter(
            (pl.col("dfgls_p") >= integration.ALPHA)
            & (pl.col("dfgls_p") < integration.ALPHA + MARGIN)
        ).height,
        "ur_marginal_band": MARGIN,
        # The replication window in dollar levels, and the training window in
        # logs and in levels: the cells the lag-order and rank stage estimates on.
        **window_counts(table, REPLICATION, LEVEL, "rep_lev"),
        **window_counts(table, TRAINING, LOG, "train_log"),
        **window_counts(table, TRAINING, LEVEL, "train_lev"),
    }


def main() -> None:
    table = build()
    outputs.write_table(6, "unit_roots", table)
    outputs.update_numbers(scalars(table))


if __name__ == "__main__":
    main()
