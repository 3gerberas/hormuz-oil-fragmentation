"""T13 and T30, the 2022 validation (THS-47, D-059).

    uv run -m src.run_all --stage validation_2022

The thesis's method is checked on an event where the answer is known, before it is read on the short
2026 window. Two questions, each with its own test, because the published figures that D-022 chose to
land on answer only one of them.

**Does the search date 24 February 2022, and is that more than chance? (T13.)** The full-sample
Bai--Perron search of T12 and the Gregory--Hansen search of T11 are read at the invasion: the break each
places nearest the date, its distance and whether its 90 per cent interval holds the date. A hit near a
chosen date is weak evidence by itself, because a search that places about five breaks in eight years puts
one near an arbitrary date fairly often (D-056). So each Bai--Perron hit is set beside the rate at which
the same search places a break there when nothing moved: the pre-war spread is rebuilt with the breaks
near the date removed, autoregressive noise fitted to the residuals is added, and the search and the BIC
choice are run on each simulated series (`core_lib.mean_shift.replicate`, as T27 does for the closure).
The simulation is also run with the partition as found, which says how often a break that really is
there is dated near it. The Gregory--Hansen dates are set against a placebo in time instead: the share
of the 120 specifications that date a break near each date of the search range.

**Do we reproduce Liao and Wang's pre-invasion baseline? (T30.)** Their application (2026) is a daily
system of Brent spot, USD/EUR and a gold index on FRED, with 24 February 2022 taken as the known date
and never estimated. Table 4 is therefore a baseline, and what it validates is the machinery of the
thesis, as the FFR replication did at Gate 2, not the dating of a break. The replication takes the three
series from 4 January 2016 to the event day on the days all three are quoted, and compares the sample
size, the unit-root statistics of Table 2, the trace statistics of Table 3 and the rank-one estimates of
Table 4 with the published figures. A figure counts as reproduced when it rounds to the published one.
Where one is not, the table says so and the specifications that were tried stay in it.

The published figures are typed here once, from Liao and Wang (2026), Tables 2 to 4 and Section 5, as
`docs/papers/paper_summaries/02_...` records them; a published value is the one number the repository
may type, with its citation (`ARCHITECTURE.md` invariant 6). Spot prices and a gold index that FRED tags for
approval before redistribution are used here for validation only; the raw files are not committed.
"""

from __future__ import annotations

import bisect
import datetime as dt
import itertools
from collections.abc import Sequence

import numpy as np
import polars as pl

import config
from core_lib import cointegration, integration, mean_shift
from src.breaks import break_compare, breaks, closure
from src.cointegration import prewar, reconcile
from src.common import outputs, parallel
from src.ingest import snapshot

EVENT = dt.date.fromisoformat(config.VALIDATION_EVENT)
SAMPLE_END = dt.date.fromisoformat(config.VALIDATION_END)
NEAR_DAYS = break_compare.NEAR_DAYS
GAP_DAYS = closure.STRUCTURE_GAP_DAYS
REPS = closure.CAL_REPS

SERIES = ("Brent", "USD/EUR", "Gold")
KEYS = ("brent", "usd_eur", "gold")

#: The lag of all three unit-root tests that reproduces Table 2 (found by search, D-059), the lagged
#: differences of the Johansen regression that reproduce Table 3 (their VAR has three lags in levels), and
#: the lagged differences tried for the estimates of Table 4, which no choice reproduces.
LAGS = 7
JOHANSEN_LAGS = 2
BASELINE_LAGS = range(9)

#: Liao and Wang (2026), Tables 2 to 4 and Section 5. Table 2: (ADF, Phillips-Perron, KPSS) of the log
#: of each series, in levels then in first differences. Table 3: the trace statistics and their 5 per
#: cent critical values. Table 4: the adjustment and cointegrating coefficients under rank one, the
#: cointegrating vector normalised on Brent. The sample: rows through the event day, rows after it to 1
#: January 2026, and in all.
PUBLISHED_UNIT_ROOT = {
    "Brent": ((-2.385, -2.045, 2.448), (-12.465, -40.749, 0.073)),
    "USD/EUR": ((-2.211, -2.357, 3.032), (-14.485, -37.075, 0.104)),
    "Gold": ((-2.019, -2.125, 3.859), (-14.573, -37.716, 0.080)),
}
PUBLISHED_TRACE = (35.666, 14.051, 5.631)
PUBLISHED_TRACE_CV = (31.520, 17.950, 8.180)
PUBLISHED_ALPHA = (-0.0119, -0.0004, -0.0012)
PUBLISHED_BETA = (1.0, -2.4418, 1.5337)
PUBLISHED_SAMPLE = {"before": 1514, "after": 939, "total": 2453}

TESTS = ("ADF", "PP", "KPSS")
ROW_COLUMNS = (
    "table",
    "quantity",
    "series",
    "specification",
    "ours",
    "published",
    "places",
    "reproduced",
    "grid",
)
HEADLINE = (reconcile.PRESERVED, "USD")
TRIMS = breaks.BP_TRIMS
GH_STATISTICS = (("ADF*", "adf_break_date"), ("Zt*", "zt_break_date"))


def reproduced(ours: float, published: float, places: int) -> bool:
    """Whether `ours` rounds to `published`, which carries `places` decimals."""
    return bool(abs(ours - published) < 0.5 * 10.0**-places)


def common_days(frames: dict[str, pl.DataFrame]) -> pl.DataFrame:
    """The series on the days every one of them is quoted, missing values dropped.

    Liao and Wang drop non-common days and missing observations and do not fill them, which is what
    reproduces their 2,453 rows. Each frame has a `date` and one value column named by its key.
    """
    out = None
    for frame in frames.values():
        out = frame if out is None else out.join(frame, on="date", how="inner")
    return out.drop_nulls().sort("date")


def pre_intervention(frame: pl.DataFrame) -> pl.DataFrame:
    """The rows through the event day, inclusive: the paper's 1,514 end on 24 February 2022, not the day before."""
    return frame.filter(pl.col("date") <= EVENT)


def load_series() -> pl.DataFrame:
    """The three validation series on their common days, from the newest download of all three."""
    try:
        resolution = snapshot.resolve(list(snapshot.VALIDATION_SERIES))
    except SystemExit as exc:
        raise SystemExit(
            f"{exc}; the validation series come from `{snapshot.VALIDATION_COMMAND}`"
        ) from exc
    print(snapshot.describe(resolution))
    day = resolution["date"]
    frames = {}
    for key, (fred_id, stem) in zip(
        KEYS, snapshot.VALIDATION_SERIES.values(), strict=True
    ):
        raw = pl.read_csv(
            config.raw_dir(day) / f"{stem}.csv",
            try_parse_dates=True,
            null_values=[".", ""],
        )
        frames[key] = raw.rename({"observation_date": "date", fred_id: key})
    return common_days(frames)


def logs(frame: pl.DataFrame) -> np.ndarray:
    return np.log(frame.select(KEYS).to_numpy())


def _row(table, quantity, series, specification, ours, published, places, grid=False):
    return {
        "table": table,
        "quantity": quantity,
        "series": series,
        "specification": specification,
        "ours": float(ours),
        "published": float(published),
        "places": places,
        "reproduced": reproduced(ours, published, places),
        "grid": grid,
    }


def sample_rows(frame: pl.DataFrame) -> list[dict]:
    """The sizes of the pre-intervention sample, of the rest to 1 January 2026, and of the whole."""
    before = pre_intervention(frame).height
    total = frame.filter(pl.col("date") <= SAMPLE_END).height
    ours = {"before": before, "after": total - before, "total": total}
    names = {
        "before": "rows through the event day",
        "after": "rows after it",
        "total": "rows in all",
    }
    return [
        _row("Sample", names[k], "all", "common days", ours[k], PUBLISHED_SAMPLE[k], 0)
        for k in ours
    ]


def unit_root_rows(y: np.ndarray) -> list[dict]:
    """Table 2: ADF, Phillips-Perron and KPSS of each log series, in levels and first differences, at `LAGS`."""
    rows = []
    for i, name in enumerate(SERIES):
        for j, form in enumerate(("level", "difference")):
            x = y[:, i] if j == 0 else np.diff(y[:, i])
            out = integration.fixed_lag_tests(x, LAGS)
            for k, test in enumerate(TESTS):
                rows.append(
                    _row(
                        "Table 2",
                        f"{test}, {form}",
                        name,
                        f"{LAGS} lags",
                        out[f"{test.lower()}_stat"],
                        PUBLISHED_UNIT_ROOT[name][j][k],
                        3,
                    )
                )
    return rows


def trace_rows(y: np.ndarray) -> list[dict]:
    """Table 3: the trace statistics and the 5 per cent critical values, with a constant and `JOHANSEN_LAGS` lagged differences."""
    out = cointegration.johansen_trace(y, JOHANSEN_LAGS)
    spec = f"constant, {JOHANSEN_LAGS} lagged differences"
    rows = []
    for i in range(3):
        rows.append(
            _row(
                "Table 3",
                "trace",
                f"r <= {i}",
                spec,
                out["trace"][i],
                PUBLISHED_TRACE[i],
                3,
            )
        )
    for i in range(3):
        rows.append(
            _row(
                "Table 3",
                "5% critical value",
                f"r <= {i}",
                spec,
                out["trace_cv"][i, 1],
                PUBLISHED_TRACE_CV[i],
                3,
            )
        )
    return rows


def baseline_rows(y: np.ndarray) -> list[dict]:
    """Table 4: the rank-one estimates, at the lag of Table 3 and at every other lag in `BASELINE_LAGS`.

    The estimates at `JOHANSEN_LAGS` are the ones the paper's table would be; the others are the search
    for a specification that reproduces it, kept in the table because the thesis reports every one tried.
    """
    rows = []
    for k in BASELINE_LAGS:
        fit = cointegration.vecm_rank_one(y, k)
        spec = f"constant, {k} lagged differences"
        grid = k != JOHANSEN_LAGS
        for i, name in enumerate(SERIES):
            rows.append(
                _row(
                    "Table 4",
                    "alpha",
                    name,
                    spec,
                    fit["alpha"][i],
                    PUBLISHED_ALPHA[i],
                    4,
                    grid,
                )
            )
        for i, name in enumerate(SERIES):
            rows.append(
                _row(
                    "Table 4",
                    "beta",
                    name,
                    spec,
                    fit["beta"][i],
                    PUBLISHED_BETA[i],
                    4,
                    grid,
                )
            )
    return rows


def replication_table(frame: pl.DataFrame) -> pl.DataFrame:
    """T30: our figures beside Liao and Wang's, for the pre-intervention sample of `frame`."""
    y = logs(pre_intervention(frame))
    rows = sample_rows(frame) + unit_root_rows(y) + trace_rows(y) + baseline_rows(y)
    return pl.DataFrame(rows).select(ROW_COLUMNS)


def regime_means(y: np.ndarray, rows: Sequence[int]) -> np.ndarray:
    """`y`'s mean within each stretch that starts at a row of `rows`, the first at row 0."""
    edges = [0, *rows, len(y)]
    return np.concatenate(
        [np.full(b - a, y[a:b].mean()) for a, b in itertools.pairwise(edges)]
    )


def break_rows(dates: Sequence[dt.date], break_dates: Sequence[dt.date]) -> list[int]:
    """The row on which each break date starts a regime, in order."""
    return sorted(bisect.bisect_left(dates, d) for d in break_dates)


def null_rows(
    rows: Sequence[int], dates: Sequence[dt.date], event: dt.date, gap: int
) -> list[int]:
    """The breaks that stay when nothing moves at `event`: those more than `gap` days from it."""
    return [r for r in rows if abs((dates[r] - event).days) > gap]


def observed(
    break_dates: Sequence[dt.date],
    lo: Sequence[dt.date],
    hi: Sequence[dt.date],
    event: dt.date,
) -> dict:
    """The break nearest `event`: its date, its signed distance in days, whether it is near and whether its interval holds the date."""
    if not break_dates:
        return {
            "nearest_date": None,
            "distance_days": None,
            "near": False,
            "ci_lo": None,
            "ci_hi": None,
            "holds": None,
        }
    j = min(range(len(break_dates)), key=lambda i: abs((break_dates[i] - event).days))
    days = (break_dates[j] - event).days
    return {
        "nearest_date": break_dates[j],
        "distance_days": days,
        "near": abs(days) <= NEAR_DAYS,
        "ci_lo": lo[j],
        "ci_hi": hi[j],
        "holds": bool(lo[j] <= event <= hi[j]),
    }


def date_test(
    y: np.ndarray,
    dates: Sequence[dt.date],
    break_dates: Sequence[dt.date],
    event: dt.date,
    trim: float,
    reps: int,
    seed: Sequence[int],
    pool,
) -> dict:
    """How often the search puts a break near `event` when nothing moved there, and when the partition is as found.

    `break_dates` are the breaks of the search being calibrated. Autoregressive noise is fitted to the
    residuals about the partition as found; the "null" mean path drops the breaks within `GAP_DAYS` of the
    event and the "found" path keeps them. `seed` is anything `numpy.random.default_rng` takes, extended
    with the scenario and the replication, so the result is the same whatever the number of workers.
    """
    rows = break_rows(dates, break_dates)
    kept = null_rows(rows, dates, event, GAP_DAYS)
    found = regime_means(y, rows)
    phi, variance = mean_shift.fit_ar(y - found)
    shared = {
        "phi": phi,
        "variance": variance,
        "scale": 1.0,
        "split": bisect.bisect_left(dates, event),
        "days": np.array([d.toordinal() for d in dates], dtype=float),
        "at_day": float(event.toordinal()),
        "window": float(NEAR_DAYS),
        "trim": trim,
        "max_breaks": breaks.BP_MAX_BREAKS,
    }
    out = {"removed": len(rows) - len(kept)}
    for si, (name, path) in enumerate(
        (("null", regime_means(y, kept)), ("found", found))
    ):
        seeds = [[*seed, si, r] for r in range(reps)]
        out[name] = mean_shift.summarise(
            closure.replications({**shared, "mean_path": path}, seeds, pool)
        )
    return out


def bai_perron_rows(t12: pl.DataFrame) -> list[dict]:
    """T13's Bai--Perron rows: the break nearest the event in every cell of T12."""
    rows = []
    for cell, group in t12.group_by(breaks.CELL, maintain_order=True):
        found = observed(
            group["break_date"].to_list(),
            group["ci_lo_date"].to_list(),
            group["ci_hi_date"].to_list(),
            EVENT,
        )
        rows.append(
            {
                "method": "Bai-Perron",
                **dict(zip(breaks.CELL, cell, strict=True)),
                "breaks": group.height,
                **found,
            }
        )
    return rows


def calibration_rows(
    panels: dict[tuple[str, str], pl.DataFrame],
    t12: pl.DataFrame,
    reps: int,
    workers: int | None,
    seed: int,
) -> dict[tuple[str, float], dict]:
    """`date_test` for the headline cell of each frequency and trimming, keyed by both."""
    out = {}
    with parallel.workers_pool(workers) as pool:
        for fi, frequency in enumerate(closure.FREQUENCIES):
            frame = breaks.window_rows(panels, frequency, HEADLINE[0])
            y = closure.spread_of(frame, HEADLINE[1])
            dates = frame["date"].to_list()
            for ti, trim in enumerate(TRIMS):
                own = t12.filter(
                    (pl.col("frequency") == frequency)
                    & (pl.col("calendar") == HEADLINE[0])
                    & (pl.col("currency") == HEADLINE[1])
                    & (pl.col("trim") == trim)
                )
                out[(frequency, trim)] = date_test(
                    y,
                    dates,
                    own["break_date"].to_list(),
                    EVENT,
                    trim,
                    reps,
                    [seed, 13, fi, ti],
                    pool,
                )
    return out


def gregory_hansen_rows(
    panels: dict[tuple[str, str], pl.DataFrame], t11: pl.DataFrame
) -> list[dict]:
    """T13's Gregory--Hansen rows: the share of specifications dating a break near the event, and its placebo.

    The placebo is the share of dates of the search range whose own share of specifications near them is at
    least as large as the event's, which is 1 for an event that no specification is near whatever the dates
    are; `covered_share` is the share of those dates that any specification is near, which says how much
    that means: a search that piles its dates up on a few has little of its range covered.
    """
    rows = []
    for frequency in closure.FREQUENCIES:
        specs = t11.filter(pl.col("frequency") == frequency)
        frame = breaks.window_rows(panels, frequency, HEADLINE[0])
        lo, hi = specs["range_first"].max(), specs["range_last"].min()
        grid = np.array(
            [d.toordinal() for d in frame["date"] if lo <= d <= hi], dtype=float
        )
        for label, column in GH_STATISTICS:
            found = np.array([d.toordinal() for d in specs[column]], dtype=float)
            share = (np.abs(found[None, :] - grid[:, None]) <= NEAR_DAYS).mean(axis=1)
            mine = float((np.abs(found - EVENT.toordinal()) <= NEAR_DAYS).mean())
            j = int(np.argmin(np.abs(found - EVENT.toordinal())))
            rows.append(
                {
                    "method": "Gregory-Hansen",
                    "frequency": frequency,
                    "statistic": label,
                    "specs": specs.height,
                    "nearest_date": specs[column][j],
                    "distance_days": int(found[j] - EVENT.toordinal()),
                    "near_share": mine,
                    "covered_share": float((share > 0).mean()),
                    "placebo_share": float((share >= mine).mean()),
                }
            )
    return rows


def date_table(
    panels: dict[tuple[str, str], pl.DataFrame],
    t11: pl.DataFrame,
    t12: pl.DataFrame,
    reps: int = REPS,
    workers: int | None = None,
    seed: int = config.SEED,
) -> pl.DataFrame:
    """T13: where each search puts a break relative to 24 February 2022, and the chance rate beside it."""
    calibration = calibration_rows(panels, t12, reps, workers, seed)
    rows = []
    for row in bai_perron_rows(t12):
        key = (row["frequency"], row["trim"])
        headline = (row["calendar"], row["currency"]) == HEADLINE
        if headline and key in calibration:
            c = calibration[key]
            row |= {
                "reps": c["null"]["reps"],
                "null_share": c["null"]["near_share"],
                "null_se": c["null"]["near_se"],
                "found_share": c["found"]["near_share"],
                "found_se": c["found"]["near_se"],
                "found_median_abs_error": c["found"]["median_abs_error"],
                "found_holds_share": c["found"]["holds_share"],
                "removed": c["removed"],
            }
        rows.append(row)
    rows += gregory_hansen_rows(panels, t11)
    return closure.stable(pl.DataFrame(rows, infer_schema_length=None))


def date_scalars(t13: pl.DataFrame) -> dict[str, int | float | str]:
    """The numbers the prose quotes from T13: the headline dates and rates, their simulation error, the counts of cells."""
    out: dict[str, int | float | str] = {}
    bp = t13.filter(pl.col("method") == "Bai-Perron")
    head = bp.filter(
        (pl.col("calendar") == HEADLINE[0]) & (pl.col("currency") == HEADLINE[1])
    )
    for frequency in closure.FREQUENCIES:
        for trim in TRIMS:
            row = head.filter(
                (pl.col("frequency") == frequency) & (pl.col("trim") == trim)
            ).row(0, named=True)
            tag = f"{frequency.lower()}_{breaks.trim_tag(trim)}"
            if row["nearest_date"] is not None:
                out[f"v22_bp_{tag}_date"] = row["nearest_date"].isoformat()
                out[f"v22_bp_{tag}_days"] = row["distance_days"]
            out[f"v22_null_{tag}_pct"] = 100 * row["null_share"]
            out[f"v22_found_{tag}_pct"] = 100 * row["found_share"]
            out[f"v22_lr_{tag}"] = (
                row["found_share"] / row["null_share"] if row["null_share"] else None
            )
    out["v22_null_se_max_pct"] = 100 * head["null_se"].max()
    out["v22_found_se_max_pct"] = 100 * head["found_se"].max()
    yuan = bp.filter((pl.col("frequency") == "Daily") & (pl.col("currency") == "CNY"))
    out["v22_bp_daily_cny_days_min"] = int(yuan["distance_days"].abs().min())
    out["v22_bp_daily_cny_days_max"] = int(yuan["distance_days"].abs().max())
    out["v22_bp_cells"] = bp.height
    out["v22_bp_near_cells"] = int(bp["near"].sum())
    out["v22_bp_holds_cells"] = int(bp["holds"].fill_null(False).sum())
    for frequency in closure.FREQUENCIES:
        part = bp.filter(pl.col("frequency") == frequency)
        out[f"v22_bp_cells_{frequency.lower()}"] = part.height
        out[f"v22_bp_near_{frequency.lower()}"] = int(part["near"].sum())
    gh = t13.filter(pl.col("method") == "Gregory-Hansen")
    for row in gh.iter_rows(named=True):
        tag = f"{row['frequency'].lower()}_{'adf' if row['statistic'] == 'ADF*' else 'zt'}"
        out[f"v22_gh_{tag}_pct"] = 100 * row["near_share"]
        out[f"v22_gh_{tag}_date"] = row["nearest_date"].isoformat()
        out[f"v22_gh_{tag}_days"] = row["distance_days"]
        out[f"v22_gh_{tag}_covered_pct"] = 100 * row["covered_share"]
        out[f"v22_gh_{tag}_placebo_pct"] = 100 * row["placebo_share"]
    out["v22_gh_specs"] = int(gh["specs"].max())
    return out


def replication_scalars(t30: pl.DataFrame) -> dict[str, int | float | str]:
    """The numbers the prose quotes from T30: what is reproduced, the specifications fixed, and the lags searched.

    Table 4 is counted two ways, and the prose must say which: at the lag that reproduces Table 3
    (`_ok` of `_total`), and over every coefficient and lag searched (`_pairs_ok` of `_pairs_total`).
    The coefficient normalised on Brent is 1 by construction and is in neither count.
    """
    out: dict[str, int | float | str] = {
        "v22_lags": LAGS,
        "v22_johansen_lags": JOHANSEN_LAGS,
        "v22_baseline_lag_max": max(BASELINE_LAGS),
    }
    trivial = (pl.col("quantity") == "beta") & (pl.col("series") == "Brent")
    published = t30.filter(~pl.col("grid"))
    for table, tag in (
        ("Sample", "sample"),
        ("Table 2", "t2"),
        ("Table 3", "t3"),
        ("Table 4", "t4"),
    ):
        part = published.filter(pl.col("table") == table)
        if table == "Table 4":
            part = part.filter(~trivial)
        out[f"v22_rep_{tag}_total"] = part.height
        out[f"v22_rep_{tag}_ok"] = int(part["reproduced"].sum())
    stats = published.filter(
        (pl.col("table") == "Table 3") & (pl.col("quantity") == "trace")
    )
    out["v22_rep_t3_trace_ok"] = int(stats["reproduced"].sum())
    grid = t30.filter(pl.col("table") == "Table 4")
    by_spec = grid.group_by("specification").agg(
        pl.col("reproduced").all().alias("all")
    )
    out["v22_rep_t4_specs"] = by_spec.height
    out["v22_rep_t4_specs_ok"] = int(by_spec["all"].sum())
    pairs = grid.filter(~trivial)
    out["v22_rep_t4_pairs_total"] = pairs.height
    out["v22_rep_t4_pairs_ok"] = int(pairs["reproduced"].sum())
    for row in published.filter(pl.col("table") == "Table 4").iter_rows(named=True):
        key = f"v22_rep_t4_{row['quantity']}_{row['series'].replace('/', '_').lower()}"
        out[key] = row["ours"]
    return out


def scalars(t13: pl.DataFrame, t30: pl.DataFrame) -> dict[str, int | float | str]:
    """Every key of the stage."""
    return (
        date_scalars(t13)
        | replication_scalars(t30)
        | {"v22_event_date": config.VALIDATION_EVENT}
    )


def main() -> None:
    panels = prewar.load_panels()
    t11 = break_compare.read("T11_gregory_hansen.csv")
    t12 = break_compare.read("T12_bai_perron.csv")
    t13 = date_table(panels, t11, t12)
    outputs.write_table(13, "validation_dates", t13)
    t30 = closure.stable(replication_table(load_series()))
    outputs.write_table(30, "validation_replication", t30)
    outputs.update_numbers(scalars(t13, t30))


if __name__ == "__main__":
    main()
