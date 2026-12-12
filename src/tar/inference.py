"""The bootstrap of the band model's statistics and threshold, on the bootstrapped cells (THS-48, THS-53).

The linearity test of the band model has no standard distribution, because the threshold is not
identified under the null, so its statistic and the others are read against bootstrap draws
(`core_lib.threshold`). For a cell and a delay this module draws

- `stationary` and `unit_root`: the statistics of Caner and Hansen (2001) on series simulated under each
  of their two nulls, which differ in whether the series is taken to be stationary. When the order of
  integration is unknown the larger p-value is the one to use, and that is what `p_sup_wald` is. The
  unit-root statistics (`r2`, `t_in`, `t_out`) are read against the unit-root draws, where their null
  holds, and the Wald decomposition against both, again by the larger p-value;
- `iid` and `block`: draws of the threshold from the fitted band model with its residuals resampled one at
  a time and in `arch` stationary blocks of mean length `config.BLOCK`. The percentile interval of each is
  reported, the independent one first and the blocks beside it, as D-038 did for the other residual
  bootstrap: a long block inflates a residual bootstrap's null, so neither is taken as the truth.
  A draw whose simulated series runs away (the fitted model is unstable, as the weekly spread's is at one
  delay) is dropped and its share reported; above `UNRELIABLE` the interval is marked as not reliable.

**Reproducible whatever the number of workers.** The draws are split into chunks of `CHUNK`, and each
chunk has its own seed built from `config.SEED`, the cell, the delay, the kind of draw and its place
(`seed`), so the result is the same on one process or sixteen and no two draws share a stream.

The bootstrap is only run on the cells of `tar.BOOTSTRAPPED`, the headline cells and the daily
sensitivities of THS-53: it is by far the most expensive part of the stage, and the rest of the cells
carry the estimates without it. A cell's seed index is its place in that tuple.
"""

from __future__ import annotations

from functools import partial

import numpy as np

import config
from core_lib import threshold
from src.common import parallel

KINDS = ("stationary", "unit_root", "iid", "block")
#: The share of threshold draws that may be dropped as runaway before the interval is called unreliable.
UNRELIABLE = 0.05
#: A simulated series is a runaway, and its draw dropped, if it leaves this multiple of the observed range.
RUNAWAY = 10.0
#: Draws one task makes. Small enough that every worker has work, large enough that a task is not
#: mostly the cost of sending the series to it.
CHUNK = 50
#: Marks the seeds of this table (T17), so that no other stage can draw from the same stream.
SEED_TAG = 17


def seed(
    cell_index: int, m: int, kind: str, chunk: int, tag: int = SEED_TAG
) -> list[int]:
    """The seed of one chunk of draws, unique to its table (`tag`), cell, delay, kind of draw and
    place."""
    return [config.SEED, tag, cell_index, m, KINDS.index(kind), chunk]


def chunks(reps: int) -> list[int]:
    """The sizes of the tasks that make `reps` draws."""
    return [CHUNK] * (reps // CHUNK) + ([reps % CHUNK] if reps % CHUNK else [])


def _keep(seen: dict) -> dict:
    return {key: seen[key] for key in ("sup_wald", "r2", "t_in", "t_out", "wald")}


def draw(task: tuple, trim: float, grid: int, block: int) -> list:
    """One chunk of draws: statistics under a null, or thresholds of the fitted model."""
    kind, z, fitted, seed_, count = task
    rng = np.random.default_rng(seed_)
    k, m = fitted["k"], fitted["m"]
    if kind in ("stationary", "unit_root"):
        return [
            _keep(threshold.null_statistics(z, k, m, kind, rng, trim, grid))
            for _ in range(count)
        ]
    width = 1 if kind == "iid" else block
    return [
        threshold.lam_draw(z, fitted, rng, trim, grid, block=width, limit=RUNAWAY)
        for _ in range(count)
    ]


def interval_of(draws) -> tuple[float, float, float]:
    """The 90 per cent percentile interval of the threshold draws that did not run away, and the
    share that did (the nan draws, which `core_lib.threshold.lam_draw` returns for a simulated series
    that left ten times the observed range). With none left, no interval."""
    values = np.asarray(draws, dtype=float)
    kept = values[~np.isnan(values)]
    dropped = 1 - len(kept) / len(values)
    if not len(kept):
        return float("nan"), float("nan"), dropped
    low, high = threshold.interval(kept)
    return low, high, dropped


def unreliable(*dropped: float) -> bool:
    """Whether any share of dropped draws is above `UNRELIABLE`: the interval then rests on a
    selected part of the bootstrap distribution and should not be read as a 90 per cent interval."""
    return any(share > UNRELIABLE for share in dropped)


def summarise(seen: dict, nulls: dict) -> dict:
    """The p-values and intervals of one cell and delay from its bootstrap draws.

    `seen` is `threshold.statistics` on the series; `nulls` maps each kind of draw to its list.
    """
    stationary, unit_root = nulls["stationary"], nulls["unit_root"]

    def right(name, draws):
        return threshold.p_value(seen[name], [d[name] for d in draws])

    def left(name, draws):
        return threshold.p_value(-seen[name], [-d[name] for d in draws])

    def wald(name, draws):
        return threshold.p_value(seen["wald"][name], [d["wald"][name] for d in draws])

    row = {
        "p_sup_wald_stationary": right("sup_wald", stationary),
        "p_sup_wald_unit_root": right("sup_wald", unit_root),
        "p_r2": right("r2", unit_root),
        "p_t_in": left("t_in", unit_root),
        "p_t_out": left("t_out", unit_root),
    }
    row["p_sup_wald"] = max(row["p_sup_wald_stationary"], row["p_sup_wald_unit_root"])
    for name in ("level", "lags", "intercept"):
        row[f"p_wald_{name}"] = max(wald(name, stationary), wald(name, unit_root))
    row["lam_lo"], row["lam_hi"], row["lam_dropped"] = interval_of(nulls["iid"])
    row["lam_lo_block"], row["lam_hi_block"], row["lam_dropped_block"] = interval_of(
        nulls["block"]
    )
    row["lam_unreliable"] = unreliable(row["lam_dropped"], row["lam_dropped_block"])
    return row


def run(
    z: np.ndarray,
    k: int,
    ms,
    cell_index: int,
    reps: int,
    workers: int | None,
    trim: float,
    grid: int,
    block: int,
    tag: int = SEED_TAG,
) -> dict[int, dict]:
    """The bootstrap p-values and intervals of the band model on `z` at lags `k`, for each delay in
    `ms`, from `reps` draws of each kind on `workers` processes (one runs in this process). `tag`
    marks the table the draws belong to, so that no two tables share a stream."""
    seen = {m: threshold.statistics(z, k, m, trim, grid) for m in ms}
    tasks = [
        (kind, z, seen[m]["fit"], seed(cell_index, m, kind, i, tag), count)
        for m in ms
        for kind in KINDS
        for i, count in enumerate(chunks(reps))
    ]
    run_one = partial(draw, trim=trim, grid=grid, block=block)
    with parallel.workers_pool(workers) as pool:
        if pool is None:
            made = [run_one(task) for task in tasks]
        else:
            size = max(len(tasks) // (4 * pool._max_workers), 1)
            made = list(pool.map(run_one, tasks, chunksize=size))
    pooled: dict[tuple[int, str], list] = {}
    for task, draws in zip(tasks, made, strict=True):
        pooled.setdefault((task[2]["m"], task[0]), []).extend(draws)
    return {
        m: summarise(seen[m], {kind: pooled[m, kind] for kind in KINDS}) for m in ms
    }
