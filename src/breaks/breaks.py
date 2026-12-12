"""Break detection on the full sample: Gregory-Hansen (T11) and Bai-Perron (T12, T24).

**T11 (THS-43 / BRK-02).**

Does one cointegrating relation, with one break somewhere, describe Brent, Shanghai
SC and WTI over `config.START` to `config.CUTOFF`? `core_lib.gregory_hansen` is the
test; this stage runs it on the thesis's own two panels (daily and weekly) over a grid
of specifications and reports every one, as the pre-registered rule requires (`PROPOSAL.md`
§10): no winner is picked.

**The test cannot see the closure.** The search keeps the first and last 15 per cent of the
cell's rows clear of any break, so on the full sample the last break it tries falls in mid-2025 and the rows
from 2 March 2026 are about 7 per cent of the sample, outside the range. What T11 can
answer is whether a one-break relation holds over 2018 to 2026 and where the best break
in the middle 70 per cent is. A failure to reject is not read as fragmentation (`PROPOSAL.md`
§10): it may as well be the 2026 break the search cannot place. `range_first`,
`range_last` and `post_rows` are in every row so that the table says this itself.

**Brent is the series the others are regressed on**, as in the replication's spread
(Brent less Shanghai and WTI) and in every column order `johansen` uses. The statistic
is not invariant to the choice, and the others are not tried.

**The grid.** Frequency (daily, weekly); calendar, with 20 April 2020, the day WTI settled
at -$37.63, kept and dropped, as in T10 (D-016, D-043); the series: levels with Shanghai in
dollars (the headline) and in yuan, and logarithms in dollars, which exist only where every
price is positive and so only with the day dropped; the three models (C, CT, CS); and the
lagged differences of the ADF regression: chosen by BIC at each break (the headline), or
fixed at 1, 2 and 4. Each row carries both statistics, `ADF*` and `Zt*`, because `Zt*`
rejects far more often than `ADF*` when the model is wrong (D-047).

**A date is the first row of the new regime**: the break at row `b` is the date of row
`b` of the cell, where the break dummy first equals 1.

**T12 and T24 (THS-44 / BRK-03).** Bai and Perron's search for up to five breaks in the
*mean of the pre-war spread* (`src.common.spread`: Brent less the relation on Shanghai and WTI
fitted to the rows up to `config.PREWAR_END`). A stationary series is what the theory
needs, and a shift in its mean after the window is the pre-war relation failing to hold.
The minimum regime is a share of the cell's rows, 15 per cent as pre-registered and 10 and 5
per cent beside it, because the post-closure rows are 7 per cent of the sample and **only
the 5 per cent search can isolate them** (a regime of at least 5 per cent is about 100 daily
rows, against 147 after 2 March 2026; 15 per cent is about 310). T12 lists the breaks of the
BIC-selected partition with 90 per cent intervals (and flags a break pressed against the
minimum regime, whose interval the theory does not cover, and an interval that fills the
sample); T24 lists every number of breaks from 0
to 5 with BIC, the sup-F statistic and its simulated critical values, and the dates, because
**BIC over-selects on a persistent series** (it found a break in 58 of 60 draws of a series
with none, D-049) while sup-F, scaled by a long-run variance, rejects far less often (6 and 8 of 60 against
BIC's 58 and 60, so somewhat above its size). T24 also carries the long-run variance and
the autoregressive order behind each statistic, and flags the selected partition when BIC
used every break it was allowed (`bic_at_cap`: the count is then censored). In the six headline
cells it also carries critical values simulated for a persistent spread like the cell's own
(`AR_COLUMNS`), which are the answer to that oversizing: the white-noise values stay beside them. The grid is
frequency, calendar, currency and trimming: 24 cells.
"""

from __future__ import annotations

import datetime as dt
import itertools

import numpy as np
import polars as pl

import config
from core_lib import bai_perron, gregory_hansen, mean_shift
from src.cointegration import prewar, reconcile
from src.common import outputs, spread

FREQUENCIES = reconcile.FACTORS["frequency"]
CALENDARS = (reconcile.PRESERVED, reconcile.TRIMMED)
MODELS = tuple(gregory_hansen.CRITICAL_VALUES)
#: Lagged differences in the ADF regression: `None` is BIC at each break.
LAG_RULES = (None, 1, 2, 4)
LEVELS, LOGS = "Levels", "Log levels"
#: The series entering each cell: the currency of Shanghai SC and the transform.
SERIES_CELLS = (("USD", LEVELS), ("CNY", LEVELS), ("USD", LOGS))
SHANGHAI = {"USD": "sc_usd", "CNY": "sc_cny"}
HEADLINE = {
    "calendar": reconcile.PRESERVED,
    "currency": "USD",
    "transform": LEVELS,
    "lag_rule": "BIC",
}
CLOSURE = dt.date.fromisoformat(config.BREAK)
TRIM = 0.15


def series(shanghai: str) -> tuple[str, str, str]:
    """The columns of a cell, Brent first."""
    return ("brent", shanghai, "wti")


def lag_label(rule: int | None) -> str:
    return "BIC" if rule is None else str(rule)


def window_rows(
    panels: dict[tuple[str, str], pl.DataFrame], frequency: str, calendar: str
) -> pl.DataFrame:
    """The rows one cell runs on: our panel's complete rows to the cutoff."""
    return reconcile.cell_rows(panels, frequency, reconcile.FULL, calendar)


def search_range(frame: pl.DataFrame) -> tuple[dt.date, dt.date]:
    """The first and last break the search tries, as dates of the cell's rows."""
    n = frame.height
    return frame["date"][int(TRIM * n)], frame["date"][int((1 - TRIM) * n)]


def cell_levels(frame: pl.DataFrame, currency: str, transform: str) -> np.ndarray:
    """The cell's array: Brent, Shanghai in `currency`, WTI, in logarithms if asked."""
    levels = frame.select(series(SHANGHAI[currency])).to_numpy()
    return np.log(levels) if transform == LOGS else levels


def rows_for(
    frequency: str,
    calendar: str,
    currency: str,
    transform: str,
    frame: pl.DataFrame,
    models: tuple[str, ...] = MODELS,
    rules: tuple[int | None, ...] = LAG_RULES,
) -> list[dict]:
    """One row for each model and lag rule of one cell."""
    levels = cell_levels(frame, currency, transform)
    first, last = search_range(frame)
    cell = {
        "frequency": frequency,
        "calendar": calendar,
        "currency": currency,
        "transform": transform,
    }
    rows = []
    for model in models:
        for rule in rules:
            test = gregory_hansen.gregory_hansen(levels, model, lags=rule, trim=TRIM)
            cv = test["critical_values"]
            row = {
                **cell,
                "model": model,
                "lag_rule": lag_label(rule),
                "nobs": frame.height,
                "first_date": frame["date"].min(),
                "last_date": frame["date"].max(),
                "has_negative_day": bool(
                    (frame["date"] == reconcile.NEGATIVE_DAY).any()
                ),
                "post_rows": int((frame["date"] >= CLOSURE).sum()),
                "range_first": first,
                "range_last": last,
                "n_breaks": len(test["breaks"]),
                "adf_star": test["adf_star"],
                "adf_break_date": frame["date"][test["adf_break"]],
                "adf_lag": test["adf_lag"],
                "zt_star": test["zt_star"],
                "zt_break_date": frame["date"][test["zt_break"]],
                "cv_01": cv[0.01],
                "cv_05": cv[0.05],
                "cv_10": cv[0.10],
                "reject_5_adf": test["reject_5_adf"],
                "reject_5_zt": test["reject_5_zt"],
                "share_adf_below_cv5": float(np.mean(test["adf"] < cv[0.05])),
                "share_zt_below_cv5": float(np.mean(test["zt"] < cv[0.05])),
            }
            rows.append(
                {**row, "headline": all(row[k] == v for k, v in HEADLINE.items())}
            )
    return rows


def build(
    frequencies: tuple[str, ...] = FREQUENCIES,
    models: tuple[str, ...] = MODELS,
    rules: tuple[int | None, ...] = LAG_RULES,
) -> pl.DataFrame:
    """T11 as a frame. The arguments narrow the grid, which only the tests do."""
    panels = prewar.load_panels()
    rows = []
    for frequency in frequencies:
        for calendar in CALENDARS:
            frame = window_rows(panels, frequency, calendar)
            for currency, transform in SERIES_CELLS:
                if (
                    transform == LOGS
                    and (cell_levels(frame, currency, LEVELS) <= 0).any()
                ):
                    continue
                rows += rows_for(
                    frequency, calendar, currency, transform, frame, models, rules
                )
    return pl.DataFrame(rows, infer_schema_length=None)


def scalars(table: pl.DataFrame) -> dict[str, int | float | str]:
    """The numbers the prose quotes about T11.

    `gh_specs` counts the rows, `gh_specs_reject_adf` and `gh_specs_reject_zt` those
    that reject at 5 per cent, and `gh_<model>_specs`, `gh_<model>_reject_adf` and
    `gh_<model>_reject_zt` the same for one model (`c`, `ct`, `cs`). `gh_cv5_<model>`
    is the model's 5 per cent critical value. The headline cell (dollars, levels, day
    kept, BIC) gives, for each frequency, `gh_n_<frequency>` rows,
    `gh_range_first_<frequency>` and `gh_range_last_<frequency>` (the first and last
    break tried), `gh_post_rows_<frequency>` (rows from 2 March 2026, which lie after
    the range) and `gh_post_share_<frequency>` (their share of the cell), and for each
    model `gh_head_<frequency>_<model>_adf` and `_zt` with their break dates
    (`_adf_date`, `_zt_date`) and `_adf_lag`.
    """
    out: dict[str, int | float | str] = {
        "gh_specs": table.height,
        "gh_specs_reject_adf": int(table["reject_5_adf"].sum()),
        "gh_specs_reject_zt": int(table["reject_5_zt"].sum()),
    }
    for model in MODELS:
        part = table.filter(pl.col("model") == model)
        tag = model.lower()
        out[f"gh_{tag}_specs"] = part.height
        out[f"gh_{tag}_reject_adf"] = int(part["reject_5_adf"].sum())
        out[f"gh_{tag}_reject_zt"] = int(part["reject_5_zt"].sum())
        out[f"gh_cv5_{tag}"] = gregory_hansen.CRITICAL_VALUES[model][0.05]
    for r in table.filter(pl.col("headline")).iter_rows(named=True):
        freq, tag = r["frequency"].lower(), r["model"].lower()
        head = f"gh_head_{freq}_{tag}"
        out |= {
            f"{head}_adf": r["adf_star"],
            f"{head}_adf_date": str(r["adf_break_date"]),
            f"{head}_adf_lag": r["adf_lag"],
            f"{head}_zt": r["zt_star"],
            f"{head}_zt_date": str(r["zt_break_date"]),
        }
        out |= {
            f"gh_n_{freq}": r["nobs"],
            f"gh_range_first_{freq}": str(r["range_first"]),
            f"gh_range_last_{freq}": str(r["range_last"]),
            f"gh_post_rows_{freq}": r["post_rows"],
            f"gh_post_share_{freq}": r["post_rows"] / r["nobs"],
        }
    return out


BP_MAX_BREAKS = 5
BP_TRIMS = (0.15, 0.10, 0.05)
#: Length of the noise series the sup-F critical values are simulated on.
BP_SIM_OBS = 300
#: Draws behind each simulated sup-F critical value. At 2,000 (`config.N_BOOT`) the 5 per cent value
#: had a standard error of about 0.15 and an independent run found T24's about 3 per cent low; the
#: length of the simulated series does not matter (T = 300 and T = 2,000 gave the same values), the
#: number of draws does.
BP_CV_DRAWS = 10_000
#: Draws behind the sup-F critical values that allow for the persistence of a cell's spread, run for the
#: headline cells only (a replication costs about 26 ms): enough to place a statistic that is far from its
#: value, as these are, and no more.
BP_AR_DRAWS = 1_000
#: The T24 columns of those critical values: the 5 per cent value, whether the statistic exceeds it, the
#: persistence (the sum of the autoregressive coefficients of the selected partition's residuals) and the draws.
AR_COLUMNS = ("cv_05_ar", "reject_5_ar", "ar_sum", "ar_draws")
BP_LEVEL = 0.90
CELL = ["frequency", "calendar", "currency", "trim"]


def trim_tag(trim: float) -> str:
    return f"t{round(100 * trim):02d}"


def critical_values(trims: tuple[float, ...], n_sim: int) -> dict:
    """The simulated sup-F critical values for each trimming, seeded from `config`."""
    return {
        trim: bai_perron.sup_f_critical_values(
            trim, BP_MAX_BREAKS, BP_SIM_OBS, n_sim, config.SEED
        )
        for trim in trims
    }


def mean_break_rows(
    frequency: str,
    calendar: str,
    currency: str,
    trim: float,
    frame: pl.DataFrame,
    critical: dict,
    ar_draws: int = 0,
) -> tuple[list[dict], list[dict]]:
    """The T24 rows (one for each number of breaks) and the T12 rows (one for each
    break of the BIC-selected partition) of one cell.

    With `ar_draws` the sup-F statistics are also set against critical values simulated for
    autoregressive noise like the cell's own (`AR_COLUMNS`), the autoregression fitted to the
    residuals of the BIC-selected partition; without, those columns are empty."""
    shanghai = SHANGHAI[currency]
    coef = spread.fit(frame, shanghai)
    y = spread.values(frame, shanghai, coef)
    n, dates = frame.height, frame["date"]
    parts = bai_perron.partitions(y, BP_MAX_BREAKS, trim)
    bic = bai_perron.bic(parts["ssr"], n)
    chosen = int(np.argmin(bic))
    supf = bai_perron.sup_f(y, parts)
    h = parts["min_len"]
    if ar_draws:
        phi, _ = mean_shift.fit_ar(bai_perron.residuals(y, parts["breaks"][chosen]))
        cv_ar = bai_perron.sup_f_critical_values_ar(
            trim, BP_MAX_BREAKS, BP_SIM_OBS, ar_draws, config.SEED, phi
        )[0.05]
    cell = {
        "frequency": frequency,
        "calendar": calendar,
        "currency": currency,
        "trim": trim,
    }
    sequence = []
    for m in range(BP_MAX_BREAKS + 1):
        lrv, lrv_lags = bai_perron.long_run_variance_order(
            bai_perron.residuals(y, parts["breaks"][m])
        )
        row = {
            **cell,
            "nobs": n,
            "min_len": h,
            "first_date": dates.min(),
            "last_date": dates.max(),
            "latest_break_date": dates[n - h],
            "coef_const": float(coef[0]),
            "coef_sc": float(coef[1]),
            "coef_wti": float(coef[2]),
            "m": m,
            "ssr": float(parts["ssr"][m]),
            "bic": float(bic[m]),
            "selected_bic": m == chosen,
            "bic_at_cap": bool(m == chosen == BP_MAX_BREAKS),
            "lrv": float(lrv),
            "lrv_lags": int(lrv_lags),
            "dates": ";".join(str(dates[int(b)]) for b in parts["breaks"][m]) or None,
        }
        if m:
            cv = {
                level: float(critical[trim][level][m - 1])
                for level in (0.10, 0.05, 0.01)
            }
            row |= {
                "sup_f": float(supf[m - 1]),
                "cv_10": cv[0.10],
                "cv_05": cv[0.05],
                "cv_01": cv[0.01],
                "reject_5": bool(supf[m - 1] > cv[0.05]),
            }
            if ar_draws:
                row |= {
                    "cv_05_ar": float(cv_ar[m - 1]),
                    "reject_5_ar": bool(supf[m - 1] > cv_ar[m - 1]),
                    "ar_sum": float(phi.sum()),
                    "ar_draws": ar_draws,
                }
        else:
            row |= dict.fromkeys(("sup_f", "cv_10", "cv_05", "cv_01", "reject_5"))
        if m == 0 or not ar_draws:
            row |= dict.fromkeys(AR_COLUMNS)
        sequence.append(row)
    found = []
    if chosen:
        rows = parts["breaks"][chosen]
        lo, hi, delta = bai_perron.break_date_intervals(y, rows, BP_LEVEL)
        edges = [0, *map(int, rows), n]
        means = [float(y[a:z].mean()) for a, z in itertools.pairwise(edges)]
        lengths = np.diff(edges)
        for j, b in enumerate(rows):
            found.append(
                {
                    **cell,
                    "nobs": n,
                    "m_bic": chosen,
                    "rank": j + 1,
                    "break_date": dates[int(b)],
                    "ci_level": BP_LEVEL,
                    "ci_lo_date": dates[int(lo[j])],
                    "ci_hi_date": dates[int(hi[j])],
                    "delta": float(delta[j]),
                    "mean_before": means[j],
                    "mean_after": means[j + 1],
                    "ci_contains_closure": bool(
                        dates[int(lo[j])] <= CLOSURE <= dates[int(hi[j])]
                    ),
                    "supf_rejects_at_m": sequence[chosen]["reject_5"],
                    "at_range_edge": bool(h in (lengths[j], lengths[j + 1])),
                    "ci_clipped": bool(lo[j] == 0 or hi[j] == n - 1),
                }
            )
    return sequence, found


def build_mean_breaks(
    frequencies: tuple[str, ...] = FREQUENCIES,
    trims: tuple[float, ...] = BP_TRIMS,
    n_sim: int = BP_CV_DRAWS,
    ar_draws: int = BP_AR_DRAWS,
) -> tuple[pl.DataFrame, pl.DataFrame]:
    """T12 and T24 as frames. The arguments narrow the grid, which only the tests do.

    `ar_draws` is the draws of the critical values that allow for persistence, run for the
    headline cells (dollars, day kept) only."""
    panels = prewar.load_panels()
    critical = critical_values(trims, n_sim)
    sequence, found = [], []
    for frequency in frequencies:
        for calendar in CALENDARS:
            frame = window_rows(panels, frequency, calendar)
            for currency in SHANGHAI:
                headline = calendar == reconcile.PRESERVED and currency == "USD"
                for trim in trims:
                    s, f = mean_break_rows(
                        frequency,
                        calendar,
                        currency,
                        trim,
                        frame,
                        critical,
                        ar_draws if headline else 0,
                    )
                    sequence += s
                    found += f
    return (
        pl.DataFrame(found, infer_schema_length=None),
        pl.DataFrame(sequence, infer_schema_length=None),
    )


def mean_break_scalars(t12: pl.DataFrame, t24: pl.DataFrame) -> dict:
    """The numbers the prose quotes about T12 and T24.

    `bp_cells` counts the cells, `bp_cells_<t>` those of one trimming (`t15`, `t10`,
    `t05`), and `bp_closure_ci_<t>` the cells of that trimming in which some break of the
    BIC choice has a 90 per cent interval holding 2 March 2026 and is neither constrained nor
    uninformative: a break next to a regime of exactly the minimum length (`at_range_edge`) is
    forced against the trimming and the limit theory of its interval does not hold, and an
    interval that runs into either end of the sample (`ci_clipped`) fills the sample and
    locates nothing; neither is counted. `bp_cv5_<t>_l<l>` is the
    5 per cent sup-F critical value for `l` breaks. The headline cells (dollars, day kept)
    give, for each frequency and trimming, `bp_min_len_<f>_<t>` (the minimum regime in
    rows), `bp_head_<f>_<t>_m_bic` (the BIC count), `bp_head_<f>_<t>_dates` (their dates,
    comma-separated) and `bp_head_<f>_<t>_supf_rejects` (how many of the five sup-F tests
    reject at 5 per cent), and `bp_spread_<f>_const`, `_sc` and `_wti` are the spread's
    pre-war coefficients, descriptive and without a standard error: they are a static
    regression of integrated series, whose ordinary standard errors are not valid.
    `bp_bic_at_cap` counts the cells in which BIC chose the maximum number of breaks, so
    that its count is censored there. Where T24 carries critical values for a persistent series
    (`AR_COLUMNS`), the headline cells also give `bp_ar_sum_<f>_<t>` (the persistence fitted),
    `bp_ar_cv5_<f>_<t>_l1` (the 5 per cent value for one break) and
    `bp_ar_supf_rejects_<f>_<t>` (how many of the five tests reject against those values), and
    `bp_ar_draws` the draws behind them.
    """
    base = t24.filter(pl.col("m") == 0)
    out: dict = {
        "bp_cells": base.height,
        "bp_bic_at_cap": int(t24["bic_at_cap"].sum()),
    }
    if t24["ar_draws"].drop_nulls().len():
        out["bp_ar_draws"] = int(t24["ar_draws"].drop_nulls()[0])
    for trim in sorted(set(t24["trim"]), reverse=True):
        tag = trim_tag(trim)
        out[f"bp_cells_{tag}"] = base.filter(pl.col("trim") == trim).height
        out[f"bp_closure_ci_{tag}"] = (
            t12.filter(
                (pl.col("trim") == trim)
                & pl.col("ci_contains_closure")
                & ~pl.col("at_range_edge")
                & ~pl.col("ci_clipped")
            )
            .select(CELL)
            .unique()
            .height
        )
        for ell in range(1, BP_MAX_BREAKS + 1):
            cv = t24.filter((pl.col("trim") == trim) & (pl.col("m") == ell))["cv_05"][0]
            out[f"bp_cv5_{tag}_l{ell}"] = float(cv)
    head = base.filter(
        (pl.col("calendar") == reconcile.PRESERVED) & (pl.col("currency") == "USD")
    )
    for r in head.iter_rows(named=True):
        freq, tag = r["frequency"].lower(), trim_tag(r["trim"])
        cell = t24.filter(pl.all_horizontal(pl.col(k) == r[k] for k in CELL))
        chosen = cell.filter(pl.col("selected_bic")).row(0, named=True)
        out[f"bp_min_len_{freq}_{tag}"] = r["min_len"]
        out[f"bp_head_{freq}_{tag}_m_bic"] = chosen["m"]
        out[f"bp_head_{freq}_{tag}_dates"] = (chosen["dates"] or "").replace(";", ",")
        out[f"bp_head_{freq}_{tag}_supf_rejects"] = int(cell["reject_5"].sum())
        if cell["ar_draws"].drop_nulls().len():
            out |= {
                f"bp_ar_sum_{freq}_{tag}": cell["ar_sum"].drop_nulls()[0],
                f"bp_ar_cv5_{freq}_{tag}_l1": cell["cv_05_ar"].drop_nulls()[0],
                f"bp_ar_supf_rejects_{freq}_{tag}": int(cell["reject_5_ar"].sum()),
            }
        out[f"bp_spread_{freq}_const"] = r["coef_const"]
        out[f"bp_spread_{freq}_sc"] = r["coef_sc"]
        out[f"bp_spread_{freq}_wti"] = r["coef_wti"]
    return out


def main() -> None:
    table = build()
    outputs.write_table(11, "gregory_hansen", table)
    outputs.update_numbers(scalars(table))
    t12, t24 = build_mean_breaks()
    outputs.write_table(12, "bai_perron", t12)
    outputs.write_table(24, "bai_perron_sequence", t24)
    outputs.update_numbers(mean_break_scalars(t12, t24))


if __name__ == "__main__":
    main()
