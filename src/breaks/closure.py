"""The shift in the spread at the closure, tested at its known date, and how often the break search finds one by chance: T26 and T27 (THS-44 audit follow-up).

T12 finds, in every 5 per cent cell, a break within 60 days of 2 March 2026. An independent audit asked
what that is worth, and two answers were missing from the thesis.

**T26: the shift at the known date.** The closure date is given in advance, so a break search is not
needed to ask whether the mean of the spread moved: it is a comparison of two means. For each of the 8 cells
(frequency, calendar, currency) the mean of the spread from 2 March is compared with its mean over a
baseline: the last 250 or 500 rows before it (50 and 100 weeks, for the weekly cells) or all of them, and the
standard error is Newey-West at two lag choices (20 and 60 rows, or 4 and 12 weeks). **The answer depends on
the baseline**: the spread sat low in 2023 to 2026, so against the last two years the shift is large and
against the whole pre-war sample it is smaller. T26 reports all six readings and picks none.

**The z is not read against 1.96.** A Newey-West z with 60 lags on the 147 rows after the closure rejects
about one series in five when nothing moved (`size_normal`), because the bandwidth is 41 per cent of the
window. Each row therefore carries a reference simulated for its own window, baseline and lags
(`mean_shift.null_z`: the regimes of the pre-war structure, autoregressive noise fitted to it, the noise
scaled to the window's own spread): `crit_05` is the 5 per cent critical value of |z| and `p_sim` the share of
the reference beyond the observed z. `p_normal` is kept only to show the difference. For the recent baselines
there is also a placebo (`mean_shift.placebo_shifts`): the same statistic at every date before the war with
as many rows either side, and `placebo_share_z` the share of them at least as large as the real one, which
needs no model of the noise. Two sub-windows are tested too, from the closure to the first candidate date after
it (the ceasefire) and after it, at a small bandwidth.

**T27: the false-alarm rate of the search.** `core_lib.mean_shift.replicate` simulates the headline daily and
weekly spreads (dollars, day kept) with the structure of the pre-war sample (the means between the breaks of the
5 per cent BIC partition that lie more than `STRUCTURE_GAP_DAYS` before the closure) and autoregressive noise
fitted to it, runs the 5 per cent search and the BIC choice, and counts how often a break falls within
`NEAR_DAYS` of 2 March (`near_share`) and how often the best partition with two breaks has one there
(`near_m2_share`, the order in which the search puts the closure in before the criterion has chosen). Six
scenarios: the mean after the closure left at the last regime's, or planted at the level the data show; and each
with the noise as it was, scaled by the ratio of the post-closure standard deviation to the pre-war residual
one (about 2.4 daily), or by its ratio to the standard deviation of the whole pre-war spread (about 1.9), the
two readings of "as loud as the data show". The first ratio comes with a bootstrap interval. So the table gives
the rate at which a break is put near the date when nothing moved (the false alarm, and what a rise in
volatility alone does to it) and the rate when the mean moved as it did, and for the latter how close the date
is and how often the 90 per cent interval holds the true date. Each replication has its own seed built from
`config.SEED`, so the table does not depend on how many processes run them.

**What it does not do.** The noise is gaussian and homogeneous apart from the one scaling: volatility clustering is
not reproduced. The structure is the 5 per cent partition's, so it takes the breaks T12 found as the truth for the
pre-war sample, and the criterion is allowed five breaks, so it nearly always uses the cap (`mean_breaks`); the
autoregression is fitted to the residuals about those breaks, so it may understate the persistence a smaller
number of regimes would leave. The result is for a break *near a date*, so it is the rate to set beside the eight
cells of T12, which are the same data and not eight draws.
"""

from __future__ import annotations

import datetime as dt
import itertools
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np
import polars as pl
from scipy import stats

import config
from core_lib import mean_shift
from src.breaks import break_compare, breaks
from src.cointegration import prewar, reconcile
from src.common import outputs, parallel, spread
from src.description import chronology

FREQUENCIES = reconcile.FACTORS["frequency"]
CALENDARS = (reconcile.PRESERVED, reconcile.TRIMMED)
SHANGHAI = breaks.SHANGHAI
CLOSURE = breaks.CLOSURE
NEAR_DAYS = break_compare.NEAR_DAYS
HEAD_TRIM = break_compare.HEAD_TRIM

ALL_ROWS = "all pre-war rows"
#: Rows before the closure the shift is compared with: about one and two years, and all of them.
BASELINES = {"Daily": (250, 500, None), "Weekly": (50, 100, None)}
#: Newey-West lags, about one month and one quarter.
LAGS = {"Daily": (20, 60), "Weekly": (4, 12)}
#: The reading the calibration injects and the scalars name: the last baseline of one year and the longer lags.
HEAD_BASELINE = {"Daily": 250, "Weekly": 50}
HEAD_LAGS = {"Daily": 60, "Weekly": 12}
#: The windows of rows after the closure that are tested, and the lags of the two sub-windows, which hold
#: as few as 5 weekly rows.
WINDOW = "from closure"
SUB_WINDOWS = ("closure to ceasefire", "after ceasefire")
SUB_LAGS = {"Daily": 5, "Weekly": 1}
#: Draws of the reference distribution for each row of T26.
NULL_REPS = 10_000
#: The 5 per cent two-sided critical value of the normal, the rule `size_normal` measures.
NORMAL_CRITICAL = float(stats.norm.ppf(0.975))
#: The bootstrap of the noise ratio: draws (the pre-registered `config.N_BOOT`) and the mean block length
#: (the pre-registered `config.BLOCK` for daily data; for weekly data a month, since 20 weeks is most of
#: the 29 rows after the closure).
RATIO_REPS = config.N_BOOT
RATIO_BLOCK = {"Daily": config.BLOCK, "Weekly": 4}

#: A break of the 5 per cent partition belongs to the pre-war structure if it lies this far before the closure.
STRUCTURE_GAP_DAYS = 180
CAL_REPS = 1000
SCENARIOS = (
    "no shift",
    "no shift, noisier",
    "no shift, noisier (total)",
    "shift",
    "shift, noisier",
    "shift, noisier (total)",
)
TAGS = {
    "no shift": "null",
    "no shift, noisier": "null_noisy",
    "no shift, noisier (total)": "null_total",
    "shift": "shift",
    "shift, noisier": "shift_noisy",
    "shift, noisier (total)": "shift_total",
}


DIGITS = 12


def stable(table: pl.DataFrame) -> pl.DataFrame:
    """`table` with every float rounded to `DIGITS` significant digits.

    The same dot product gives a different last bit from one run to the next (the math library
    aligns memory differently), and a table that differs in its sixteenth digit would show as
    changed in git and make a notebook that reads it stale. Twelve digits is far beyond any
    number the thesis quotes.
    """
    return table.with_columns(
        pl.col(c).map_elements(
            lambda v: float(f"{v:.{DIGITS}g}"), return_dtype=pl.Float64
        )
        for c in table.columns
        if table[c].dtype == pl.Float64
    )


def baseline_label(rows: int | None) -> str:
    return ALL_ROWS if rows is None else f"last {rows} rows"


def spread_of(frame: pl.DataFrame, currency: str) -> np.ndarray:
    """The pre-war spread on every row of `frame` (`src.common.spread`)."""
    column = SHANGHAI[currency]
    return spread.values(frame, column, spread.fit(frame, column))


def structure(
    frame: pl.DataFrame,
    y: np.ndarray,
    t12: pl.DataFrame,
    frequency: str,
    calendar: str = reconcile.PRESERVED,
    currency: str = "USD",
) -> dict:
    """The pre-war mean path of a cell and what is left of the spread about it.

    The path is the mean of the spread within each regime of the 5 per cent BIC partition (T12) of the
    cell whose breaks lie at least `STRUCTURE_GAP_DAYS` before the closure, up to the row before the closure.
    A cell with no breaks in `t12` is one regime.
    """
    dates = frame["date"]
    split = int((dates < CLOSURE).sum())
    cutoff = CLOSURE - dt.timedelta(days=STRUCTURE_GAP_DAYS)
    own = t12.filter(
        (pl.col("frequency") == frequency)
        & (pl.col("calendar") == calendar)
        & (pl.col("currency") == currency)
        & (pl.col("trim") == HEAD_TRIM)
        & (pl.col("break_date") < cutoff)
    )
    rows = sorted(int((dates < d).sum()) for d in own["break_date"])
    edges = [0, *rows, split]
    mean_path = np.concatenate(
        [np.full(b - a, y[a:b].mean()) for a, b in itertools.pairwise(edges)]
    )
    return {"split": split, "mean_path": mean_path, "resid": y[:split] - mean_path}


def cell_inputs(
    panels: dict[tuple[str, str], pl.DataFrame],
    t12: pl.DataFrame,
    frequency: str,
    calendar: str,
    currency: str,
) -> dict:
    """What a cell simulates from: its spread, pre-war structure and the noise fitted to it."""
    frame = breaks.window_rows(panels, frequency, calendar)
    y = spread_of(frame, currency)
    s = structure(frame, y, t12, frequency, calendar, currency)
    phi, variance = mean_shift.fit_ar(s["resid"])
    return {
        **s,
        "frame": frame,
        "y": y,
        "phi": phi,
        "variance": variance,
        "pre_sd": float(s["resid"].std(ddof=1)),
    }


def reading(
    c: dict,
    window: str,
    baseline: int | None,
    lags: int,
    cease: int,
    reps: int,
    seed: list[int],
) -> dict:
    """One row of T26: the shift of a window of rows after the closure against a baseline, with its reference.

    `cease` is the row of the first date after the ceasefire. The reference is simulated for the
    window's own size, baseline mean path and lags, with the noise scaled to the window's own spread.
    """
    y, split = c["y"], c["split"]
    if window == WINDOW:
        rows, stop = y, None
    elif window == SUB_WINDOWS[0]:
        rows, stop = y, cease
    else:
        rows, stop = np.delete(y, slice(split, cease)), None
    got = mean_shift.shift_at(rows, split, baseline, lags, stop)
    null = mean_shift.null_z(
        phi=c["phi"],
        variance=c["variance"],
        scale=float(rows[split:stop].std(ddof=1) / c["pre_sd"]),
        n_base=got["n_base"],
        n_post=got["n_post"],
        lags=lags,
        reps=reps,
        seed=seed,
        base_mean=c["mean_path"][split - got["n_base"] :],
    )
    row = {
        **got,
        "crit_05": mean_shift.critical_value(null),
        "p_sim": mean_shift.calibrated_p(got["z"], null),
        "size_normal": float(np.mean(np.abs(null) > NORMAL_CRITICAL)),
        "null_reps": reps,
        "placebo_n": None,
        "placebo_share_z": None,
        "placebo_share_shift": None,
        "placebo_max_shift": None,
        "placebo_first": None,
        "placebo_last": None,
    }
    if window == WINDOW and baseline is not None:
        shift, z = mean_shift.placebo_shifts(y[:split], baseline, got["n_post"], lags)
        dates = c["frame"]["date"].to_list()
        as_large = [dates[baseline + i] for i in np.flatnonzero(z >= got["z"])]
        row |= {
            "placebo_n": len(z),
            "placebo_share_z": float(np.mean(z >= got["z"])),
            "placebo_share_shift": float(np.mean(shift >= got["shift"])),
            "placebo_max_shift": float(shift.max()),
            "placebo_first": min(as_large, default=None),
            "placebo_last": max(as_large, default=None),
        }
    return row


def readings(frequency: str) -> list[tuple[str, int | None, int]]:
    """`(window, baseline rows, lags)` for each row of T26 of one cell."""
    full = [
        (WINDOW, b, lags)
        for b, lags in itertools.product(BASELINES[frequency], LAGS[frequency])
    ]
    sub = [(w, HEAD_BASELINE[frequency], SUB_LAGS[frequency]) for w in SUB_WINDOWS]
    return full + sub


def shift_table(
    panels: dict[tuple[str, str], pl.DataFrame],
    t12: pl.DataFrame,
    ceasefire: dt.date,
    reps: int = NULL_REPS,
    seed: int = config.SEED,
    frequencies: tuple[str, ...] = FREQUENCIES,
) -> pl.DataFrame:
    """T26: one row for each cell, window, baseline and lag choice, with its simulated reference."""
    rows = []
    cells = itertools.product(frequencies, CALENDARS, SHANGHAI)
    for ci, (frequency, calendar, currency) in enumerate(cells):
        c = cell_inputs(panels, t12, frequency, calendar, currency)
        cease = int((c["frame"]["date"] < ceasefire).sum())
        for ri, (window, baseline, lags) in enumerate(readings(frequency)):
            rows.append(
                {
                    "frequency": frequency,
                    "calendar": calendar,
                    "currency": currency,
                    "window": window,
                    "baseline": baseline_label(baseline),
                    "baseline_rows": baseline,
                    "lags": lags,
                    **reading(
                        c, window, baseline, lags, cease, reps, [seed, 26, ci, ri]
                    ),
                }
            )
    return stable(pl.DataFrame(rows, infer_schema_length=None))


def scenarios(c: dict) -> tuple[tuple[str, float, float], ...]:
    """`(name, mean after the closure, noise scale)` for each of `SCENARIOS`.

    The mean is the last regime's, or the mean of the rows the data show after the closure; the scale is 1,
    the ratio to the pre-war residual standard deviation, or to the standard deviation of the whole spread.
    """
    stay, moved = float(c["mean_path"][-1]), c["post_mean"]
    return (
        ("no shift", stay, 1.0),
        ("no shift, noisier", stay, c["ratio"]),
        ("no shift, noisier (total)", stay, c["ratio_total"]),
        ("shift", moved, 1.0),
        ("shift, noisier", moved, c["ratio"]),
        ("shift, noisier (total)", moved, c["ratio_total"]),
    )


def replication_seeds(seed: int, fi: int, si: int, reps: int) -> list[list[int]]:
    """One seed for each replication of one scenario of one frequency, all different from every other's."""
    return [[seed, fi, si, r] for r in range(reps)]


def _one(shared: dict, seed: list[int]) -> dict:
    return mean_shift.replicate(seed=seed, **shared)


def replications(
    shared: dict, seeds: list[list[int]], pool: ProcessPoolExecutor | None
) -> list[dict]:
    """`mean_shift.replicate` for each seed, on `pool` (in this process if `None`).

    Each replication depends on its seed alone, so the list is the same whatever the number of workers.
    """
    run = partial(_one, shared)
    if pool is None:
        return [run(seed) for seed in seeds]
    return list(
        pool.map(run, seeds, chunksize=max(len(seeds) // (4 * pool._max_workers), 1))
    )


def calibration_table(
    panels: dict[tuple[str, str], pl.DataFrame],
    t12: pl.DataFrame,
    reps: int = CAL_REPS,
    workers: int | None = None,
    frequencies: tuple[str, ...] = FREQUENCIES,
    seed: int = config.SEED,
) -> pl.DataFrame:
    """T27: for each frequency and scenario, how often the search puts a break near the closure."""
    rows = []
    with parallel.workers_pool(workers) as pool:
        for fi, frequency in enumerate(frequencies):
            rows += calibration_rows(panels, t12, fi, frequency, reps, pool, seed)
    return stable(pl.DataFrame(rows, infer_schema_length=None))


def calibration_inputs(
    panels: dict[tuple[str, str], pl.DataFrame],
    t12: pl.DataFrame,
    frequency: str,
    seed=config.SEED,
) -> dict:
    """What the calibration of one frequency simulates from: the structure, the noise and the levels injected.

    `post_mean` is the mean of the rows from the closure, `ratio` the post-closure standard deviation over
    the pre-war residual one (with a bootstrap interval) and `ratio_total` its ratio to the standard
    deviation of the whole pre-war spread. `seed` is anything `numpy.random.default_rng` takes, and the two
    bootstraps of the interval are spawned from it.
    """
    c = cell_inputs(panels, t12, frequency, reconcile.PRESERVED, "USD")
    y, split = c["y"], c["split"]
    lo, hi = mean_shift.sd_ratio_interval(
        y[split:], c["resid"], RATIO_BLOCK[frequency], RATIO_REPS, seed
    )
    return {
        **c,
        "n": len(y),
        "post_mean": float(y[split:].mean()),
        "post_sd": float(y[split:].std(ddof=1)),
        "ratio": float(y[split:].std(ddof=1) / c["pre_sd"]),
        "ratio_lo": lo,
        "ratio_hi": hi,
        "ratio_total": float(y[split:].std(ddof=1) / y[:split].std(ddof=1)),
        "days": np.array([d.toordinal() for d in c["frame"]["date"]], dtype=float),
    }


def calibration_rows(
    panels: dict[tuple[str, str], pl.DataFrame],
    t12: pl.DataFrame,
    fi: int,
    frequency: str,
    reps: int,
    pool: ProcessPoolExecutor | None,
    seed: int,
) -> list[dict]:
    """The rows of T27 for one frequency: `fi` is its index, which keeps its seeds apart."""
    c = calibration_inputs(panels, t12, frequency, [seed, 27, fi])
    rows = []
    for si, (name, level, scale) in enumerate(scenarios(c)):
        after = np.full(c["n"] - c["split"], level)
        shared = {
            "mean_path": np.concatenate([c["mean_path"], after]),
            "phi": c["phi"],
            "variance": c["variance"],
            "scale": scale,
            "split": c["split"],
            "days": c["days"],
            "at_day": float(CLOSURE.toordinal()),
            "window": float(NEAR_DAYS),
            "trim": HEAD_TRIM,
            "max_breaks": breaks.BP_MAX_BREAKS,
        }
        seeds = replication_seeds(seed, fi, si, reps)
        summary = mean_shift.summarise(replications(shared, seeds, pool))
        planted = level - float(c["mean_path"][-1])
        if not name.startswith("shift"):
            summary |= {"median_abs_error": None, "holds_share": None}
        rows.append(
            {
                "frequency": frequency,
                "calendar": reconcile.PRESERVED,
                "currency": "USD",
                "scenario": name,
                "shift": planted,
                "scale": scale,
                "trim": HEAD_TRIM,
                "window_days": NEAR_DAYS,
                **summary,
                "ar_order": len(c["phi"]),
                "ar_sum": float(c["phi"].sum()),
                "innovation_variance": c["variance"],
                "pre_war_sd": c["pre_sd"],
                "post_sd": c["post_sd"],
                "ratio_lo": c["ratio_lo"],
                "ratio_hi": c["ratio_hi"],
            }
        )
    return rows


def head_row(
    t26: pl.DataFrame, frequency: str, window: str, baseline: int | None
) -> pl.DataFrame:
    """The headline cell's rows (dollars, day kept) of one window and baseline, at the headline lags."""
    lags = HEAD_LAGS[frequency] if window == WINDOW else SUB_LAGS[frequency]
    return t26.filter(
        (pl.col("frequency") == frequency)
        & (pl.col("calendar") == reconcile.PRESERVED)
        & (pl.col("currency") == "USD")
        & (pl.col("window") == window)
        & (pl.col("baseline") == baseline_label(baseline))
        & (pl.col("lags") == lags)
    )


def shift_scalars(t26: pl.DataFrame, frequency: str) -> dict[str, int | float]:
    """The `cl_` keys of T26 for one frequency."""
    tag = frequency.lower()
    recent = head_row(t26, frequency, WINDOW, HEAD_BASELINE[frequency]).row(
        0, named=True
    )
    every = head_row(t26, frequency, WINDOW, None).row(0, named=True)
    out: dict[str, int | float] = {
        f"cl_shift_{tag}": recent["shift"],
        f"cl_se_{tag}": recent["se"],
        f"cl_z_{tag}": recent["z"],
        f"cl_crit_{tag}": recent["crit_05"],
        f"cl_psim_{tag}": recent["p_sim"],
        f"cl_size_{tag}": recent["size_normal"],
        f"cl_placebo_{tag}": recent["placebo_share_z"],
        f"cl_placebo_n_{tag}": recent["placebo_n"],
        f"cl_placebo_max_shift_{tag}": recent["placebo_max_shift"],
        f"cl_shift_all_{tag}": every["shift"],
        f"cl_z_all_{tag}": every["z"],
        f"cl_crit_all_{tag}": every["crit_05"],
        f"cl_psim_all_{tag}": every["p_sim"],
    }
    if recent["placebo_first"] is not None:
        out |= {
            f"cl_placebo_first_{tag}": recent["placebo_first"].isoformat(),
            f"cl_placebo_last_{tag}": recent["placebo_last"].isoformat(),
        }
    for label, window in zip(("early", "late"), SUB_WINDOWS, strict=True):
        sub = head_row(t26, frequency, window, HEAD_BASELINE[frequency]).row(
            0, named=True
        )
        out |= {
            f"cl_sub_shift_{label}_{tag}": sub["shift"],
            f"cl_sub_z_{label}_{tag}": sub["z"],
            f"cl_sub_psim_{label}_{tag}": sub["p_sim"],
            f"cl_sub_n_{label}_{tag}": sub["n_post"],
        }
    cells = t26.filter(
        (pl.col("frequency") == frequency)
        & (pl.col("window") == WINDOW)
        & (pl.col("lags") == HEAD_LAGS[frequency])
    )
    for label, baseline in (("recent", HEAD_BASELINE[frequency]), ("all", None)):
        part = cells.filter(pl.col("baseline") == baseline_label(baseline))
        out[f"cl_sig_{label}_{tag}"] = int((part["p_sim"] < 0.05).sum())
    out[f"cl_cells_{tag}"] = cells.select("calendar", "currency").unique().height
    return out


def calibration_scalars(t27: pl.DataFrame, frequency: str) -> dict[str, int | float]:
    """The `cl_` keys of T27 for one frequency."""
    tag = frequency.lower()
    by = {
        r["scenario"]: r
        for r in t27.filter(pl.col("frequency") == frequency).iter_rows(named=True)
    }
    out: dict[str, int | float] = {
        f"cl_ratio_{tag}": by["no shift, noisier"]["scale"],
        f"cl_ratio_lo_{tag}": by["no shift, noisier"]["ratio_lo"],
        f"cl_ratio_hi_{tag}": by["no shift, noisier"]["ratio_hi"],
        f"cl_ratio_total_{tag}": by["no shift, noisier (total)"]["scale"],
        f"cl_holds_{tag}": by["shift"]["holds_share"],
        f"cl_error_{tag}": by["shift"]["median_abs_error"],
        f"cl_holds_noisy_{tag}": by["shift, noisier"]["holds_share"],
        f"cl_error_noisy_{tag}": by["shift, noisier"]["median_abs_error"],
        f"cl_lr_{tag}": by["shift"]["near_share"] / by["no shift"]["near_share"],
        f"cl_lr_noisy_{tag}": by["shift, noisier"]["near_share"]
        / by["no shift, noisier"]["near_share"],
        f"cl_lr_total_{tag}": by["shift, noisier (total)"]["near_share"]
        / by["no shift, noisier (total)"]["near_share"],
    }
    for name, label in TAGS.items():
        out[f"cl_near_{label}_{tag}"] = by[name]["near_share"]
        out[f"cl_near_se_{label}_{tag}"] = by[name]["near_se"]
        out[f"cl_m2_{label}_{tag}"] = by[name]["near_m2_share"]
    return out


def scalars(
    t26: pl.DataFrame, t27: pl.DataFrame, frequencies: tuple[str, ...] = FREQUENCIES
) -> dict[str, int | float]:
    """The numbers the prose quotes about T26 and T27.

    `cl_reps` is the replications per scenario, `cl_null_reps` the draws of each reference of T26 and
    `cl_window_days` the distance that counts as near. For each frequency (`daily`, `weekly`), in the headline
    cell (dollars, day kept). T26, at 60 lags (12): against the last 250 rows (50 weeks), `cl_shift_<f>`,
    `cl_se_<f>`, `cl_z_<f>`, the simulated 5 per cent critical value of |z| `cl_crit_<f>`, its p-value
    `cl_psim_<f>` and the rejection rate of the normal rule `cl_size_<f>`; against all pre-war rows,
    `cl_shift_all_<f>`, `cl_z_all_<f>`, `cl_crit_all_<f>` and `cl_psim_all_<f>` (no standard error is
    published for it); the placebo share `cl_placebo_<f>` among `cl_placebo_n_<f>` dates, the largest placebo shift
    `cl_placebo_max_shift_<f>` and, if some pseudo-closure date has a z as large as the real one, the first and
    last of those dates `cl_placebo_first_<f>` and `cl_placebo_last_<f>`; `cl_sub_<what>_<early|late>_<f>` for the
    two sub-windows (at `SUB_LAGS`, 5 and 1, and not 60 and 12); and `cl_sig_<recent|all>_<f>` the cells of
    `cl_cells_<f>` whose `p_sim` is below 5 per cent. T27: `cl_ratio_<f>` (the post-closure standard deviation
    over the pre-war residual one, with `_lo` and `_hi` its 90 per cent interval and `cl_ratio_total_<f>` its
    ratio to the whole spread's); `cl_near_<scenario>_<f>` and `cl_near_se_<scenario>_<f>` the share of
    replications with a break near the closure and its standard error, and `cl_m2_<scenario>_<f>` the share
    with one in the two-break partition, for the scenarios `null`, `null_noisy`, `null_total`, `shift`,
    `shift_noisy` and `shift_total`; `cl_lr_<f>` (and `_noisy`, `_total`) the ratio of the shift to the matching
    no-shift rate, which is undefined if that rate is zero and then stops the stage instead of publishing an
    infinity (it is 0.016 or more at 1,000 replications); and `cl_holds_<f>` and `cl_error_<f>` (and `_noisy`)
    the share of the 90 per cent intervals that held the date and the median distance of the break from it in
    days.
    """
    out: dict[str, int | float] = {
        "cl_reps": int(t27["reps"][0]),
        "cl_null_reps": int(t26["null_reps"][0]),
        "cl_window_days": NEAR_DAYS,
    }
    for frequency in frequencies:
        out |= shift_scalars(t26, frequency) | calibration_scalars(t27, frequency)
    return out


def ceasefire_date() -> dt.date:
    """The first candidate break date of the chronology after the closure."""
    return min(
        d
        for d in map(dt.date.fromisoformat, chronology.candidate_dates())
        if d > CLOSURE
    )


def main() -> None:
    panels = prewar.load_panels()
    t12 = break_compare.read("T12_bai_perron.csv")
    t26 = shift_table(panels, t12, ceasefire_date())
    outputs.write_table(26, "closure_shift", t26)
    t27 = calibration_table(panels, t12)
    outputs.write_table(27, "closure_calibration", t27)
    outputs.update_numbers(scalars(t26, t27))


if __name__ == "__main__":
    main()
