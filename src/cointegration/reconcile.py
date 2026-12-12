"""The alpha reconciliation, T10 (THS-36 / REP-04).

Three studies disagree on whether Shanghai adjusts to the long-run relation
(PROPOSAL section 4.2). Fanelli, Fontana and Rotondi (FFR) find that it does, on
weekly data to 2023. Di, Zhang and Farnoosh find that it does not, on daily data
from 2018-03 to 2019-12, forward-filled across markets that trade on different
days. The disagreement has three candidate causes, and this stage crosses them:

- **frequency**: daily or weekly;
- **sample**: `Early`, 2018-03 to `config.RECON_END`, or `Replication`, to
  `config.FFR_END` (`src.cointegration.prewar` and `src.breaks.breaks` borrow `cell_rows` for two more end
  dates, `config.PREWAR_END` and `config.CUTOFF`, which are not factors here);
- **calendar treatment**: `Nulls preserved`, the thesis's own panel on its
  complete rows (the Shanghai calendar, nulls kept, a carry-forward capped at
  `config.FILL_CAP` days and flagged, D-016), or `Forward-filled`, FFR's padded
  weekdays with no cap and no alignment. A third level, `Nulls preserved, day
  dropped`, is our panel without 2020-04-20, the day WTI settled at -$37.63
  (`config.WTI_NEGATIVE_SETTLEMENT`), which FFR's panel drops and ours keeps.

**Each cell is T9's model.** USD levels, rank one imposed, an unrestricted
constant, and the orders T9 runs: zero, one and two lagged differences and any
order SIC or AIC picks in the cell (`johansen.orders`). The estimates are
`vecm.estimates`; nothing is re-implemented here. The model is therefore T9's. The verdict here is the likelihood-ratio test of
`alpha_SC = 0`; T9's gate counts use the t-test.

**Why the third level.** The first version of the calendar factor bundled two
differences, the panel convention and the day FFR drops, and the one cell where
Shanghai stops adjusting was the one that bundled them wrongly: it holds the day.
Dropping that single row restores the adjustment and silences WTI, so a
two-level calendar would have blamed the panel convention for what one observation
does (D-036). The third level separates them: `padding` compares `Forward-filled`
with `Nulls preserved, day dropped`, which both lack the day, and `day` compares
`Nulls preserved` with it. `padding` is the whole convention, not the cap alone:
FFR's padded weekdays differ from our complete rows in the carry-forward, the
alignment, the row count and, by a day or a week, the first date.

**Which factor flips significance.** Significance is the likelihood-ratio test of
`alpha_SC = 0` at 5 per cent, the form `PROPOSAL.md` §10 pre-registers, with the
t-test beside it in the table. A contrast flips a pair of cells when changing it
alone, at the same number of lagged differences, changes that verdict (`flips`).

**Two limits.** Di et al. use nine series and this is three, so the cells say
what the three-series system does under their frequency, sample and calendar, not
that their number is reproduced. And the sample to 2019 holds no negative day, so
there `Nulls preserved, day dropped` is the same rows as `Nulls preserved`;
`has_negative_day` marks the cells that contain it.

**D-016 is excepted again** (D-036): this stage reads the FFR pair as the
forward-filled arm, and our pair as the other. Both are reported in one table with
the arm named, so no row passes for the thesis's own result.
"""

from __future__ import annotations

import datetime as dt
from itertools import product
from typing import NamedTuple

import polars as pl

import config
from src.cointegration import johansen, vecm
from src.common import outputs

DAILY, WEEKLY = "Daily", "Weekly"
EARLY, REPLICATION = "Early", "Replication"
PRESERVED, FILLED = "Nulls preserved", "Forward-filled"
TRIMMED = "Nulls preserved, day dropped"

#: The factors, in the order the table and the keys name them.
FACTORS = {
    "frequency": (DAILY, WEEKLY),
    "sample": (EARLY, REPLICATION),
    "calendar": (FILLED, PRESERVED, TRIMMED),
}

PREWAR, FULL = "Pre-war", "Full sample"

#: Where each sample ends. `PREWAR` and `FULL` are not factors of T10: `prewar` and
#: `breaks` borrow `cell_rows` for them.
ENDS = {
    EARLY: config.RECON_END,
    REPLICATION: config.FFR_END,
    PREWAR: config.PREWAR_END,
    FULL: config.CUTOFF,
}

#: Single changes between cells: the field of `Spec` that changes, and the two
#: levels compared. `padding` is FFR's padded calendar against ours, both sides
#: lacking the negative day; `day` is that day alone, both sides capped.
CONTRASTS = {
    "frequency": ("frequency", DAILY, WEEKLY),
    "sample": ("sample", EARLY, REPLICATION),
    "padding": ("calendar", FILLED, TRIMMED),
    "day": ("calendar", PRESERVED, TRIMMED),
}

PANELS = {
    (DAILY, PRESERVED): "panel_daily.parquet",
    (WEEKLY, PRESERVED): "panel_weekly.parquet",
    (DAILY, FILLED): "panel_ffr_daily.parquet",
    (WEEKLY, FILLED): "panel_ffr_weekly.parquet",
}

NEGATIVE_DAY = dt.date.fromisoformat(config.WTI_NEGATIVE_SETTLEMENT)
LABEL = vecm.LABELS["sc_usd"]
OTHERS = (vecm.LABELS["brent"], vecm.LABELS["wti"])
LEVEL = vecm.LEVEL


class Spec(NamedTuple):
    """A cell and the number of lagged differences it was run at."""

    frequency: str
    sample: str
    calendar: str
    k_ar_diff: int

    @property
    def cell(self) -> tuple[str, str, str]:
        return self.frequency, self.sample, self.calendar


def cell_rows(
    panels: dict[tuple[str, str], pl.DataFrame],
    frequency: str,
    sample: str,
    calendar: str,
) -> pl.DataFrame:
    """The rows one cell estimates on: its panel to the end of its sample.

    Our panel (`Nulls preserved` and `Nulls preserved, day dropped`) keeps its
    complete rows, and the second drops the negative day. `Forward-filled` reads
    FFR's panel, which carries no `complete` flag, as it is.
    """
    frame = panels[frequency, FILLED if calendar == FILLED else PRESERVED].sort("date")
    if calendar != FILLED:
        frame = frame.filter(pl.col("complete"))
    if calendar == TRIMMED:
        frame = frame.filter(pl.col("date") != NEGATIVE_DAY)
    return frame.filter(pl.col("date") <= dt.date.fromisoformat(ENDS[sample]))


def cell_metadata(frame: pl.DataFrame) -> dict:
    """What a cell's rows say about themselves: the negative day and the date range."""
    return {
        "has_negative_day": bool((frame["date"] == NEGATIVE_DAY).any()),
        "first_date": frame["date"].min(),
        "last_date": frame["date"].max(),
    }


def rows_for(
    frequency: str, sample: str, calendar: str, frame: pl.DataFrame
) -> list[dict]:
    """T10 rows for one cell: every order, one row per series."""
    y = frame.select(johansen.SERIES).to_numpy()
    cell = {
        "frequency": frequency,
        "sample": sample,
        "calendar": calendar,
        **cell_metadata(frame),
    }
    rows = []
    for k in johansen.orders(
        johansen.lag_rows(johansen.LEVELS, f"{frequency} {sample}", y)
    ):
        for row in vecm.estimates(y, k):
            rows.append({**cell, **row, "headline": k == johansen.HEADLINE_LAGS})
    return rows


def load_panels() -> dict[tuple[str, str], pl.DataFrame]:
    """The four panels the stage reads, keyed by `(frequency, arm)`."""
    return {
        key: pl.read_parquet(config.DATA_PROCESSED / name)
        for key, name in PANELS.items()
    }


def build() -> pl.DataFrame:
    """T10 as a frame."""
    panels = load_panels()
    rows = []
    for cell in product(*FACTORS.values()):
        rows += rows_for(*cell, cell_rows(panels, *cell))
    return pl.DataFrame(rows, infer_schema_length=None)


def verdicts(table: pl.DataFrame) -> dict[Spec, tuple[bool, bool]]:
    """For each cell and order, `(Shanghai adjusts, the cell holds the negative day)`.

    "Adjusts" is the likelihood-ratio test of `alpha_SC = 0` at 5 per cent.
    """
    sc = table.filter(pl.col("series") == LABEL)
    return {
        Spec(r["frequency"], r["sample"], r["calendar"], r["k_ar_diff"]): (
            r["lr_p"] < LEVEL,
            r["has_negative_day"],
        )
        for r in sc.iter_rows(named=True)
    }


def flips(table: pl.DataFrame) -> dict[str, tuple[int, int]]:
    """For each contrast in `CONTRASTS`, `(pairs, flips)` over cell pairs it separates.

    Pairs are matched on the number of lagged differences and use the fixed
    orders `johansen.LAGS`, so every cell has the same three. A flip is a pair whose
    two cells disagree on whether Shanghai adjusts. `frequency`, `sample` and
    `padding` are judged on the day-free calendars, `Forward-filled` and
    `Nulls preserved, day dropped`, so that the day cannot be mistaken for them;
    `day` is judged only where the sample holds it, since before 2020 its two
    levels are the same rows.
    """
    seen = verdicts(table)
    out = {}
    for name, (field, first, second) in CONTRASTS.items():
        pairs = flipped = 0
        for spec, (adjusts, has_day) in seen.items():
            if getattr(spec, field) != first or spec.k_ar_diff not in johansen.LAGS:
                continue
            if name == "day" and not has_day:
                continue
            if name != "day" and spec.calendar == PRESERVED:
                continue
            pairs += 1
            flipped += adjusts != seen[spec._replace(**{field: second})][0]
        out[name] = (pairs, flipped)
    return out


def ranks(table: pl.DataFrame) -> dict[Spec, int]:
    """The rank the trace test finds, for each cell and order."""
    sc = table.filter(pl.col("series") == LABEL)
    return {
        Spec(r["frequency"], r["sample"], r["calendar"], r["k_ar_diff"]): r[
            "johansen_rank"
        ]
        for r in sc.iter_rows(named=True)
    }


def distinct(seen: dict[Spec, tuple[bool, bool]]) -> dict[Spec, tuple[bool, bool]]:
    """`verdicts` without the repeats: before the negative day, `Nulls preserved, day
    dropped` is the same rows as `Nulls preserved`, so only the latter is counted."""
    holds = {spec.cell: has_day for spec, (_, has_day) in seen.items()}
    return {
        spec: value
        for spec, value in seen.items()
        if not (spec.calendar == TRIMMED and not holds[(*spec.cell[:2], PRESERVED)])
    }


def at_headline(table: pl.DataFrame, **cell) -> dict[str, dict]:
    """The rows of one cell at the headline number of lagged differences, by series."""
    rows = table.filter(
        pl.all_horizontal(pl.col(c) == v for c, v in cell.items())
        & (pl.col("k_ar_diff") == johansen.HEADLINE_LAGS)
    )
    return {r["series"]: r for r in rows.iter_rows(named=True)}


def weekly_replication(table: pl.DataFrame) -> dict[str, int | float]:
    """The weekly replication sample, the cell FFR estimate, under each calendar that
    differs by the negative day: `kept` is `Nulls preserved`, `dropped` is `Nulls
    preserved, day dropped`."""
    out: dict[str, int | float] = {}
    for tag, calendar in (("kept", PRESERVED), ("dropped", TRIMMED)):
        cell = at_headline(
            table, frequency=WEEKLY, sample=REPLICATION, calendar=calendar
        )
        out |= {
            f"reconcile_alpha_sc_wk_{tag}": cell[LABEL]["alpha"],
            f"reconcile_se_sc_wk_{tag}": cell[LABEL]["alpha_se"],
            f"reconcile_p_sc_wk_{tag}": cell[LABEL]["lr_p"],
            f"reconcile_p_wti_wk_{tag}": cell["WTI"]["lr_p"],
            f"reconcile_alpha_wti_wk_{tag}": cell["WTI"]["alpha"],
            f"reconcile_se_wti_wk_{tag}": cell["WTI"]["alpha_se"],
            f"reconcile_beta_wti_wk_{tag}": cell["WTI"]["beta"],
            f"reconcile_n_wk_{tag}": cell[LABEL]["nobs"],
        }
    return out


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes.

    `reconcile_fixed_cells` counts cells at the fixed orders (every cell at each of
    `johansen.LAGS`), `reconcile_sc_fixed` those where Shanghai adjusts, and
    `reconcile_early_*` the same over the short sample. Cells are counted once
    (`distinct`). `reconcile_others_cells` counts the cells, at the headline order,
    where neither Brent nor WTI adjusts at 5 per cent. The `wk_*` keys are
    `weekly_replication`'s, and `reconcile_end_*` the two sample ends, as ISO dates
    for the prose. `reconcile_rank_<r>_pairs` counts the cell-and-order pairs where
    the trace test finds rank `r`, `reconcile_rank1_fixed` those with rank one at the
    fixed orders and `reconcile_rank1_fixed_sc` the ones among them where Shanghai
    adjusts. `reconcile_cells_sc_all` counts the cells where Shanghai adjusts at
    every fixed order, and `reconcile_rank1_cells` the cells at the headline order
    where the trace test finds rank one.
    """
    seen = distinct(verdicts(table))
    fixed = {s: v for s, v in seen.items() if s.k_ar_diff in johansen.LAGS}
    early = {s: v for s, v in fixed.items() if s.sample == EARLY}
    cells = {s.cell for s in seen}
    out: dict[str, int | float] = {
        "reconcile_cells": len(cells),
        "reconcile_specs": len(seen),
        "reconcile_fixed_cells": len(fixed),
        "reconcile_sc_fixed": sum(a for a, _ in fixed.values()),
        "reconcile_early_fixed": len(early),
        "reconcile_early_sc": sum(a for a, _ in early.values()),
    }
    for name, (pairs, flipped) in flips(table).items():
        out |= {f"reconcile_pairs_{name}": pairs, f"reconcile_flips_{name}": flipped}
    quiet = 0
    for cell in cells:
        rows = at_headline(table, **dict(zip(FACTORS, cell)))
        quiet += all(rows[name]["lr_p"] >= LEVEL for name in OTHERS)
    ends = {
        "reconcile_end_early": ENDS[EARLY],
        "reconcile_end_replication": ENDS[REPLICATION],
    }
    found = {s: r for s, r in ranks(table).items() if s in seen}
    rank1 = {s: seen[s][0] for s, r in found.items() if r == 1 and s in fixed}
    for rank in (1, 2, 3):
        out[f"reconcile_rank_{rank}_pairs"] = sum(r == rank for r in found.values())
    out["reconcile_rank1_fixed"] = len(rank1)
    out["reconcile_rank1_fixed_sc"] = sum(rank1.values())
    out["reconcile_cells_sc_all"] = sum(
        all(a for s, (a, _) in fixed.items() if s.cell == cell) for cell in cells
    )
    out["reconcile_rank1_cells"] = sum(
        found[s] == 1 for s in found if s.k_ar_diff == johansen.HEADLINE_LAGS
    )
    return out | {"reconcile_others_cells": quiet} | weekly_replication(table) | ends


def main() -> None:
    table = build()
    outputs.write_table(10, "alpha_reconciliation", table)
    outputs.update_numbers(scalars(table))


if __name__ == "__main__":
    main()
