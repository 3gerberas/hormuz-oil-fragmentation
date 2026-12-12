"""The adjustment of Shanghai crude through time, a rolling estimate with bootstrap bands: T34 and F5 (THS-55 / CORE-06).

    uv run -m src.run_all --stage rolling

Liao and Wang estimate the adjustment as a smooth function of time; the sample after the closure is
far too short for that (D-064), so this is its practical stand-in: the coefficient `alpha_SC` of the
headline model (dollar prices in levels, two lagged differences, rank one imposed, 20 April 2020
kept) estimated on a window that slides along the daily panel. A rolling window is a rectangular
kernel, and it is an estimate, not a test: no null distribution is attached to a pattern in it.

**The window is as long as the sample after the closure.** `width_of` counts the complete daily rows
from `config.BREAK`, so the last window is exactly that sample and its estimate is the headline
post-break `alpha` (a test and the Results chapter check it), and every window has a band about as
wide as that one. The step is half a window, from the end of the sample backwards, which is the
down-sampling that Aluigi et al. use against windows that overlap almost completely: consecutive
windows still share half their rows, so the points are not independent and the figure is not read
for a trend. Daily only: the weekly sample after the closure has 29 rows.

**Two arms.** The cointegrating vector is re-estimated in each window (`own`), as the headline test
does, and held at the vector of the pre-war window (`fixed`), the common-vector arm of the headline
test, so that a change in `alpha` is not a change in which spread is being adjusted. The vector moves:
Shanghai's coefficient in it is `beta_sc_own`.

**Bands.** The studentised 90 per cent interval of `core_lib.vecm_tests.alpha_band`, from
`config.N_BOOT` draws at the registered block length `config.BLOCK` and, beside it, with independent
draws (D-038: a long block inflates a residual bootstrap's null, so neither is taken as the truth).
The standard error of the estimate is conditional on the vector, so the band is the bootstrap's.

**Flags, not drops.** A window that straddles `config.BREAK` mixes the regimes, and one that holds
`config.WTI_NEGATIVE_SETTLEMENT` carries the spike of that day (the headline keeps it); both are
flagged in the table and marked in the figure. The estimate after the closure is descriptive.

**Reproducible whatever the number of workers.** Each window, arm and kind of draw has its own seed
built from `config.SEED`, `SEED_TAG` and its place (`seed`), as the threshold bootstrap does.
"""

from __future__ import annotations

import datetime as dt
from functools import partial

import numpy as np
import polars as pl

import config
from core_lib import vecm_tests
from src.cointegration import headline, johansen, prewar, reconcile, split_sample
from src.common import outputs, parallel, style

#: Marks the seeds of this table (T34) so that no other stage draws from the same stream.
SEED_TAG = 34
K = johansen.HEADLINE_LAGS
SC = headline.SC
IID_BLOCK = headline.IID_BLOCK
#: Level of the bands, the 90 per cent of the thresholds' intervals.
LEVEL = 0.90
ARMS = ("own", "fixed")
KINDS = ("blocks", "iid")
#: Significant digits a float of T34 keeps, so that a rebuild does not change its last bit.
DIGITS = 12


def seed(window: int, arm: str, kind: str) -> list[int]:
    """The seed of one window, arm and kind of draw, unique to this table (`SEED_TAG`)."""
    return [config.SEED, SEED_TAG, window, ARMS.index(arm), KINDS.index(kind)]


def width_of(frame: pl.DataFrame) -> int:
    """The window length: the complete rows from `config.BREAK`, the sample after the closure."""
    return frame.filter(pl.col("date") >= dt.date.fromisoformat(config.BREAK)).height


def step_of(width: int) -> int:
    """Half a window, so that consecutive windows share half their rows."""
    return width // 2


def windows(n_rows: int, width: int) -> list[tuple[int, int]]:
    """The (start, end) rows of each window, end exclusive, in time order. They are laid from the
    last row backwards, so the last window is the last `width` rows."""
    ends = range(n_rows, width - 1, -step_of(width))
    return [(end - width, end) for end in reversed(ends)]


def flags(start: dt.date, end: dt.date) -> dict[str, bool]:
    """What a window from `start` to `end` (both days in it) mixes or carries: whether it straddles
    `config.BREAK` (a day on each side, the break day itself being after), whether it lies wholly
    after it, and whether it holds `config.WTI_NEGATIVE_SETTLEMENT`."""
    closure = dt.date.fromisoformat(config.BREAK)
    spike = dt.date.fromisoformat(config.WTI_NEGATIVE_SETTLEMENT)
    return {
        "straddles_break": start < closure <= end,
        "after_break": start >= closure,
        "negative_day": start <= spike <= end,
    }


def estimate_window(task: tuple, reps: int, block: int) -> dict:
    """The estimate and the bands of one window in each arm: `alpha`, its conditional standard
    error and the studentised interval from blocks of mean length `block` and from independent
    draws (`_iid`), in the arm that re-estimates the vector (`own`) and the one that holds it
    (`fixed`)."""
    index, levels, beta_pre = task
    row: dict = {}
    for arm, beta in (("own", None), ("fixed", beta_pre)):
        for kind, length in (("blocks", block), ("iid", IID_BLOCK)):
            rng = np.random.default_rng(seed(index, arm, kind))
            band = vecm_tests.alpha_band(
                levels, K, SC, reps, length, rng, beta=beta, level=LEVEL
            )
            tail = "" if kind == "blocks" else "_iid"
            row |= {f"lo_{arm}{tail}": band["lo"], f"hi_{arm}{tail}": band["hi"]}
            if kind == "blocks":
                row |= {
                    f"alpha_{arm}": band["alpha"],
                    f"se_{arm}": band["se"],
                    f"valid_{arm}": band["n_valid"],
                }
                if arm == "own":
                    row["beta_sc_own"] = float(band["beta"][SC])
    return row


def build(
    panels: dict[tuple[str, str], pl.DataFrame],
    reps: int = config.N_BOOT,
    workers: int | None = None,
) -> pl.DataFrame:
    """T34: one row for each window of the full daily panel, with the flags and the estimates of
    both arms, from `reps` draws of each kind on `workers` processes."""
    frame = reconcile.cell_rows(
        panels, reconcile.DAILY, reconcile.FULL, reconcile.PRESERVED
    )
    levels = frame.select(johansen.series_of("USD")).to_numpy()
    dates = frame["date"].to_list()
    pre = split_sample.window_rows(
        panels, reconcile.DAILY, split_sample.PRE, split_sample.PRESERVED
    )
    beta_pre = headline.estimate(pre.select(johansen.series_of("USD")).to_numpy(), K)[
        "beta"
    ]
    spans = windows(len(levels), width_of(frame))
    tasks = [(i, levels[a:b], beta_pre) for i, (a, b) in enumerate(spans)]
    run_one = partial(estimate_window, reps=reps, block=config.BLOCK)
    with parallel.workers_pool(workers) as pool:
        if pool is None:
            made = [run_one(task) for task in tasks]
        else:
            made = list(pool.map(run_one, tasks, chunksize=1))
    rows = []
    for i, ((a, b), estimates) in enumerate(zip(spans, made, strict=True)):
        start, end = dates[a], dates[b - 1]
        rows.append(
            {
                "window": i,
                "start": start,
                "end": end,
                "nobs": b - a,
                **flags(start, end),
                "thin": split_sample.is_thin(K, b - a - 1 - K),
                **estimates,
            }
        )
    table = pl.DataFrame(rows, infer_schema_length=None)
    return table.with_columns(pl.col(pl.Float64).round_sig_figs(DIGITS))


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes about the rolling estimate.

    `rolling_width`, `rolling_step` and `rolling_windows` describe the grid, `rolling_k`, `rolling_reps`, `rolling_block`
    and `rolling_level_pct` the model and the bands. `rolling_straddling` and `rolling_negative_day` count the
    flagged windows. `rolling_prewar_*` read the windows that end before the closure: how many, the
    range of `alpha` over them, how many have a band (blocks) wholly above zero and how many have an
    estimate at or below the last window's (`_below_last`), in the arm that re-estimates the vector
    and in the one that holds it (`_fixed`). `rolling_last_*` are the last
    window, the sample after the closure: `alpha` with its band from blocks and from independent
    draws, in both arms, and Shanghai's coefficient in the window's own vector.
    """
    last = table.row(table.height - 1, named=True)
    pre = table.filter(~pl.col("straddles_break") & ~pl.col("after_break"))
    out: dict[str, int | float] = {
        "rolling_width": int(table["nobs"][0]),
        "rolling_step": step_of(int(table["nobs"][0])),
        "rolling_windows": table.height,
        "rolling_k": K,
        "rolling_reps": config.N_BOOT,
        "rolling_block": config.BLOCK,
        "rolling_level_pct": round(100 * LEVEL),
        "rolling_straddling": int(table["straddles_break"].sum()),
        "rolling_negative_day": int(table["negative_day"].sum()),
        "rolling_prewar_windows": pre.height,
    }
    for arm, tag in (("own", ""), ("fixed", "_fixed")):
        out |= {
            f"rolling_prewar_alpha_min{tag}": pre[f"alpha_{arm}"].min(),
            f"rolling_prewar_alpha_max{tag}": pre[f"alpha_{arm}"].max(),
            f"rolling_prewar_positive{tag}": int((pre[f"lo_{arm}"] > 0).sum()),
            f"rolling_prewar_below_last{tag}": int(
                (pre[f"alpha_{arm}"] <= last[f"alpha_{arm}"]).sum()
            ),
            f"rolling_last_alpha{tag}": last[f"alpha_{arm}"],
            f"rolling_last_lo{tag}": last[f"lo_{arm}"],
            f"rolling_last_hi{tag}": last[f"hi_{arm}"],
            f"rolling_last_lo_iid{tag}": last[f"lo_{arm}_iid"],
            f"rolling_last_hi_iid{tag}": last[f"hi_{arm}_iid"],
        }
    out["rolling_last_beta_sc"] = last["beta_sc_own"]
    return out


def figure_alpha(table: pl.DataFrame):
    """F5: `alpha_SC` against the end date of each window, one panel for each arm, with the band from
    blocks shaded and the band from independent draws dotted. The panels have their own vertical
    scales: where the vector is re-estimated a few bands are several times wider than the rest, and a
    common scale would flatten the other panel and the end of both. A hollow marker is a window that
    straddles the closure, a square the window after it, a purple one a window that holds the day
    WTI settled below zero."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    colour = style.SERIES_COLOUR["sc"]
    ends = table["end"].to_list()
    straddles = table["straddles_break"].to_numpy()
    after = table["after_break"].to_numpy()
    spike = table["negative_day"].to_numpy()
    fig, axes = plt.subplots(2, 1, figsize=(style.FIGSIZE[0], 5.8), sharex=True)
    titles = {
        "own": "Cointegrating vector re-estimated in each window",
        "fixed": "Cointegrating vector held at its pre-war value",
    }
    for ax, arm in zip(axes, ARMS, strict=True):
        ax.axhline(0, color="0.55", linewidth=0.6, zorder=0)
        ax.fill_between(
            ends,
            table[f"lo_{arm}"].to_numpy(),
            table[f"hi_{arm}"].to_numpy(),
            color=colour,
            alpha=0.25,
            linewidth=0,
        )
        for edge in ("lo", "hi"):
            ax.plot(
                ends,
                table[f"{edge}_{arm}_iid"].to_numpy(),
                color=colour,
                linestyle=":",
                linewidth=1.0,
            )
        alpha = table[f"alpha_{arm}"].to_numpy()
        ax.plot(ends, alpha, color=colour, linewidth=1.0)
        for mask, marker, face in (
            (~straddles & ~after, "o", colour),
            (straddles, "o", "white"),
            (after, "s", colour),
        ):
            for i in np.flatnonzero(mask):
                ax.plot(
                    ends[i],
                    alpha[i],
                    marker=marker,
                    markersize=5,
                    markerfacecolor=style.NEGATIVE_DAY_COLOUR if spike[i] else face,
                    markeredgecolor=style.NEGATIVE_DAY_COLOUR if spike[i] else colour,
                    linestyle="none",
                )
        ax.set_title(titles[arm], loc="left", fontsize=8)
        ax.set_ylabel(r"$\hat\alpha_{SC}$")
        style.mark_break(ax)
    day = dt.date.fromisoformat(config.WTI_NEGATIVE_SETTLEMENT)
    level = round(100 * LEVEL)
    fig.legend(
        handles=[
            Line2D(
                [], [], marker="o", color=colour, label="Window ends before the closure"
            ),
            Line2D(
                [],
                [],
                marker="o",
                color=colour,
                markerfacecolor="white",
                label="Window straddles the closure",
            ),
            Line2D(
                [], [], marker="s", color=colour, label="Window after the closure only"
            ),
            Line2D(
                [],
                [],
                marker="o",
                color=style.NEGATIVE_DAY_COLOUR,
                linestyle="none",
                label=f"Window holds {day.day} {day:%B %Y}",
            ),
            Patch(
                color=colour,
                alpha=0.25,
                label=f"{level} per cent band, blocks of mean length {config.BLOCK}",
            ),
            Line2D(
                [],
                [],
                color=colour,
                linestyle=":",
                label=f"{level} per cent band, independent draws",
            ),
        ],
        loc="lower center",
        fontsize=6.5,
        ncol=2,
        frameon=False,
    )
    axes[1].set_xlabel("End of window")
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    return fig


def main() -> None:
    style.apply()
    panels = prewar.load_panels()
    table = build(panels)
    outputs.write_table(34, "alpha_rolling", table)
    outputs.update_numbers(scalars(table))
    outputs.write_figure(5, "alpha_rolling", figure_alpha(table))


if __name__ == "__main__":
    main()
