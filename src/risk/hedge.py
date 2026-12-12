"""Minimum-variance hedge ratios and hedge effectiveness, before and after the closure: T18 and F7
(THS-59, D-073).

    uv run -m src.run_all --stage hedge

A refiner long Shanghai crude in dollars (the exposure, PROPOSAL Stage E) sells `h` units of Brent or
of WTI futures. The ratio that minimises the variance of the hedged return is the slope of the
exposure's return on the hedge's, and the share of the variance it removes is the regression's R
squared (`core_lib.hedging`, Ederington 1979). Both hedges are estimated, Brent the headline of the
proposal and WTI beside it.

**Rows of T18.** For each hedge instrument and each arm of `returns` (roll days dropped, the
headline; unadjusted, the sensitivity): the pre-war window, the post-break window, and the rolling
windows. Each row carries the ratio with its standard error and a stationary-bootstrap interval, the
effectiveness with its interval, and the two variances. The post-break row also carries the
effectiveness after the closure of the ratio estimated before it (the hedge a refiner would have
carried in, which can be negative), and the fall in effectiveness from the pre-war window with its
interval, read from the pre-war draws minus the post-break draws (the windows are disjoint and drawn
from separate streams), and the share of those draws at or below zero.

**Two kinds of rolling window**, both laid back from the last row at half a window
(`rolling.windows`). The first is as long as the sample after the closure (`rolling.width_of`, the
length the rolling adjustment of T34 uses), so its last window is the post-break sample and its
estimate is the post-break row (`sample` is `Rolling`, D-073). The second is the plan's 52 weeks, the
complete rows of the last 364 days of the sample (`year_width`), the standard time-varying ratio
(`sample` is `Rolling 52 weeks`, D-076). A 52-week window is longer than the sample after the
closure, so none lies wholly after it and the last one straddles it; it is flagged, not left out. A
window holds the returns whose two days both lie in it. Windows that straddle the closure or hold the
day WTI settled below zero are flagged with `rolling.flags`, as in T34.

**Intervals** are percentile intervals at `rolling.LEVEL` from `config.N_BOOT` stationary-bootstrap
draws of the return pairs in blocks of mean length `config.BLOCK` (`PROPOSAL.md` §10). Each window,
arm, hedge and kind of window has its own seed from `config.SEED` and `SEED_TAG` (`seed`), so no other
table draws from the same stream and the draws do not depend on the order of the loop.

**Di et al.'s benchmarks** (`DI_HE`) are their pre-war effectiveness of SC, Brent and WTI futures
against Shengli spot (2021, Table 10). Shengli is unavailable (D-001), so the exposure here is SC
itself and the comparison is of order of magnitude only (limitations, D-073).
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl

import config
from core_lib import hedging
from src.cointegration import prewar, rolling
from src.common import outputs, style
from src.risk import returns
from src.risk.returns import ARMS, DROPPED, HEDGES, POST, PRE, UNADJUSTED

#: Marks the seeds of this table (T18); 17, 32, 34 and 35 are other tables'.
SEED_TAG = 36
#: The level of the intervals, that of the rolling adjustment's bands.
LEVEL = rolling.LEVEL
#: The label of a rolling window as long as the post-break sample in the `sample` column.
ROLLING = "Rolling"
#: The label of a rolling window of 52 weeks, and its length in weeks.
ROLLING_YEAR = "Rolling 52 weeks"
WEEKS = 52
#: The kind of window in a seed: 0 is the post-break length (the seeds of D-073), 1 the 52 weeks.
YEAR = 1
#: Significant digits a float of T18 keeps, so that a rebuild does not change its last bit.
DIGITS = 12
#: Di, Zhang and Farnoosh (2021), Table 10: the effectiveness of each futures contract as a hedge of
#: Shengli spot before the war. A published benchmark, quoted beside the estimates, never estimated.
DI_HE = {"sc": 0.359, "brent": 0.109, "wti": 0.090}
#: The key suffix of each arm.
SUFFIX = {DROPPED: "", UNADJUSTED: "_unadj"}


def seed(hedge: str, arm: str, place: int, kind: int = 0) -> list[int]:
    """The seed of one estimate: `place` 0 is the pre-war window, 1 the post-break one and 2 + i the
    rolling window i of the kind `kind`. Kind 0 adds nothing, so the seeds of D-073 and the rows
    drawn from them do not move; a later kind is appended, which is another stream."""
    base = returns.seed(SEED_TAG, hedge, arm, place)
    return base if kind == 0 else [*base, kind]


def year_width(frame: pl.DataFrame) -> int:
    """The length of a 52-week window: the complete rows of the last `WEEKS` weeks of the sample."""
    return frame.filter(
        pl.col("date") > frame["date"].max() - dt.timedelta(weeks=WEEKS)
    ).height


def band(draws: np.ndarray) -> tuple[float, float]:
    lo, hi = np.quantile(draws, [(1 - LEVEL) / 2, (1 + LEVEL) / 2])
    return float(lo), float(hi)


def difference(pre: np.ndarray, post: np.ndarray) -> dict[str, float]:
    """The interval of the fall in effectiveness, pre-war draws minus post-break draws, and the
    share of those draws at or below zero (a fall is positive)."""
    diff = np.asarray(pre) - np.asarray(post)
    lo, hi = band(diff)
    return {"lo": lo, "hi": hi, "share_le0": float(np.mean(diff <= 0))}


def estimate(
    window_rows: pl.DataFrame, arm: str, rng_seed: list[int], reps: int
) -> tuple[dict, np.ndarray]:
    """The row of one estimate on the returns `window_rows` (before the arm's filter), and its
    bootstrap draws of the effectiveness."""
    used = returns.sample(window_rows, arm)
    e, f = used["exposure"].to_numpy(), used["hedge"].to_numpy()
    fit = hedging.hedge_regression(e, f)
    draws = hedging.bootstrap_hedge(
        e, f, config.BLOCK, reps, np.random.default_rng(rng_seed)
    )
    start, end = window_rows["previous"].min(), window_rows["date"].max()
    defined = window_rows.filter(pl.col("defined"))
    row = {
        "start": start,
        "end": end,
        "nobs": fit["nobs"],
        "dropped_rolls": int(defined["rolled"].sum()) if arm == DROPPED else 0,
        "dropped_undefined": window_rows.height - defined.height,
        "ratio": fit["ratio"],
        "se": fit["se"],
        "ratio_lo": band(draws["ratio"])[0],
        "ratio_hi": band(draws["ratio"])[1],
        "effectiveness": fit["effectiveness"],
        "he_lo": band(draws["effectiveness"])[0],
        "he_hi": band(draws["effectiveness"])[1],
        "var_unhedged": fit["var_unhedged"],
        "var_hedged": fit["var_hedged"],
        **rolling.flags(start, end),
    }
    return row, draws["effectiveness"]


def build(
    panels: dict[tuple[str, str], pl.DataFrame],
    t2: pl.DataFrame,
    reps: int = config.N_BOOT,
) -> pl.DataFrame:
    """T18 as a frame: every hedge, arm and window, and the rolling windows."""
    frame = returns.panel_rows(panels)
    families = (
        (ROLLING, 0, rolling.width_of(frame)),
        (ROLLING_YEAR, YEAR, year_width(frame)),
    )
    rows = []
    for hedge in HEDGES:
        all_rows = returns.returns(frame, t2, hedge)
        for arm in ARMS:
            cell = {"hedge": hedge, "arm": arm}
            pre, pre_draws = estimate(
                all_rows.filter(pl.col("window") == PRE), arm, seed(hedge, arm, 0), reps
            )
            post_rows = all_rows.filter(pl.col("window") == POST)
            post, post_draws = estimate(post_rows, arm, seed(hedge, arm, 1), reps)
            used = returns.sample(post_rows, arm)
            post["he_prewar_ratio"] = hedging.effectiveness(
                used["exposure"].to_numpy(), used["hedge"].to_numpy(), pre["ratio"]
            )
            fall = difference(pre_draws, post_draws)
            post |= {
                "he_diff": pre["effectiveness"] - post["effectiveness"],
                "he_diff_lo": fall["lo"],
                "he_diff_hi": fall["hi"],
                "he_diff_share_le0": fall["share_le0"],
            }
            rows.append({**cell, "sample": PRE, "window": None, **pre})
            rows.append({**cell, "sample": POST, "window": None, **post})
            for label, kind, width in families:
                for i, (a, b) in enumerate(rolling.windows(frame.height, width)):
                    inside = all_rows.filter(
                        (pl.col("index") > a) & (pl.col("index") < b)
                    )
                    made, _ = estimate(inside, arm, seed(hedge, arm, 2 + i, kind), reps)
                    rows.append({**cell, "sample": label, "window": i, **made})
    table = pl.DataFrame(rows, infer_schema_length=None)
    return table.with_columns(pl.col(pl.Float64).round_sig_figs(DIGITS))


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the risk chapter quotes about the hedge ratios, every key `hedge_*`."""
    out: dict[str, int | float] = {}
    for hedge in HEDGES:
        name = hedge.lower()
        for arm in ARMS:
            suffix = SUFFIX[arm]
            cell = table.filter((pl.col("hedge") == hedge) & (pl.col("arm") == arm))
            for sample, label in ((PRE, "pre"), (POST, "post")):
                row = cell.filter(pl.col("sample") == sample).row(0, named=True)
                for column, key in (
                    ("ratio", "ratio"),
                    ("se", "se"),
                    ("ratio_lo", "ratio_lo"),
                    ("ratio_hi", "ratio_hi"),
                    ("effectiveness", "he"),
                    ("he_lo", "he_lo"),
                    ("he_hi", "he_hi"),
                    ("nobs", "nobs"),
                    ("dropped_rolls", "dropped_rolls"),
                    ("dropped_undefined", "dropped_undefined"),
                ):
                    out[f"hedge_{name}_{label}_{key}{suffix}"] = row[column]
                if sample == POST:
                    out[f"hedge_{name}_post_he_prewar_ratio{suffix}"] = row[
                        "he_prewar_ratio"
                    ]
                    for part in ("", "_lo", "_hi", "_share_le0"):
                        out[f"hedge_{name}_he_diff{part}{suffix}"] = row[
                            f"he_diff{part}"
                        ]
            windows = cell.filter(pl.col("sample") == ROLLING)
            out[f"hedge_{name}_rolling_ratio_min{suffix}"] = windows["ratio"].min()
            out[f"hedge_{name}_rolling_ratio_max{suffix}"] = windows["ratio"].max()
            out["hedge_rolling_windows"] = windows.height
            year = cell.filter(pl.col("sample") == ROLLING_YEAR).sort("window")
            out[f"hedge_{name}_year_ratio_min{suffix}"] = year["ratio"].min()
            out[f"hedge_{name}_year_ratio_max{suffix}"] = year["ratio"].max()
            out[f"hedge_{name}_year_last_ratio{suffix}"] = year["ratio"][-1]
            out[f"hedge_{name}_year_last_he{suffix}"] = year["effectiveness"][-1]
            out["hedge_year_windows"] = year.height
    # The window is the post-break rows; its returns are one fewer, whichever of them an arm drops.
    post = table.filter((pl.col("sample") == POST) & (pl.col("arm") == DROPPED)).row(
        0, named=True
    )
    out["hedge_window"] = (
        post["nobs"] + post["dropped_rolls"] + post["dropped_undefined"] + 1
    )
    # A window is `year_width` rows and holds one return fewer, whichever of them an arm drops.
    last = (
        table.filter(
            (pl.col("sample") == ROLLING_YEAR)
            & (pl.col("arm") == DROPPED)
            & (pl.col("hedge") == next(iter(HEDGES)))
        )
        .sort("window")
        .row(-1, named=True)
    )
    out["hedge_year_window"] = (
        last["nobs"] + last["dropped_rolls"] + last["dropped_undefined"] + 1
    )
    out["hedge_reps"] = config.N_BOOT
    out["hedge_block"] = config.BLOCK
    out["hedge_level_pct"] = round(100 * LEVEL)
    for name, value in DI_HE.items():
        out[f"hedge_di_he_{name}"] = value
    return out


def draw_ratio(ax, table: pl.DataFrame, hedge: str, sample: str, title: str) -> None:
    """One panel of F7: the rolling hedge ratio of the windows `sample` against their end dates, roll
    days dropped with the bootstrap band shaded and the unadjusted arm dashed. A hollow marker is a
    window that straddles the closure, a square one wholly after it."""
    colour = style.SERIES_COLOUR[HEDGES[hedge][0]]
    cell = table.filter((pl.col("hedge") == hedge) & (pl.col("sample") == sample)).sort(
        "window"
    )
    head = cell.filter(pl.col("arm") == DROPPED)
    side = cell.filter(pl.col("arm") == UNADJUSTED)
    ends = head["end"].to_list()
    ax.fill_between(
        ends,
        head["ratio_lo"].to_numpy(),
        head["ratio_hi"].to_numpy(),
        color=colour,
        alpha=0.25,
        linewidth=0,
    )
    ax.plot(ends, head["ratio"].to_numpy(), color=colour, linewidth=1.0)
    ax.plot(
        side["end"].to_list(),
        side["ratio"].to_numpy(),
        color=colour,
        linestyle="--",
        linewidth=0.8,
    )
    straddles = head["straddles_break"].to_numpy()
    after = head["after_break"].to_numpy()
    plain = ~(straddles | after)
    ratio = head["ratio"].to_numpy()
    days = np.array(ends, dtype=object)
    ax.scatter(days[plain], ratio[plain], color=colour, s=12, zorder=3)
    ax.scatter(
        days[straddles],
        ratio[straddles],
        facecolor="white",
        edgecolor=colour,
        s=16,
        zorder=3,
    )
    ax.scatter(days[after], ratio[after], color=colour, marker="s", s=18, zorder=3)
    ax.axvline(
        dt.date.fromisoformat(config.BREAK),
        color="0.55",
        linewidth=0.6,
        linestyle=":",
    )
    ax.set_title(title)


def figure_ratio(table: pl.DataFrame):
    """F7: the rolling hedge ratio of Shanghai on each hedge instrument, a row per instrument and a
    column per kind of window: as long as the sample after the closure, and 52 weeks."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    fig, axes = plt.subplots(
        len(HEDGES), 2, figsize=(style.FIGSIZE[0], 5.8), sharex=True, sharey="row"
    )
    kinds = ((ROLLING, "post-break length"), (ROLLING_YEAR, "52 weeks"))
    for row, hedge in zip(axes, HEDGES, strict=True):
        for ax, (sample, label) in zip(row, kinds, strict=True):
            draw_ratio(ax, table, hedge, sample, f"{hedge} futures, {label}")
        row[0].set_ylabel("Hedge ratio")
    level = round(100 * LEVEL)
    fig.legend(
        handles=[
            Line2D([], [], color="0.3", linewidth=1.0, label="roll days dropped"),
            Line2D(
                [], [], color="0.3", linestyle="--", linewidth=0.8, label="unadjusted"
            ),
            Patch(
                color="0.3",
                alpha=0.25,
                label=f"{level} per cent band, blocks of mean length {config.BLOCK}",
            ),
        ],
        loc="lower center",
        fontsize=6.5,
        ncol=3,
        frameon=False,
    )
    for ax in axes[-1]:
        ax.set_xlabel("End of window")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


def main() -> None:
    style.apply()
    panels = prewar.load_panels()
    table = build(panels, returns.read_rolls())
    outputs.write_table(18, "hedge_ratios", table)
    outputs.update_numbers(scalars(table))
    outputs.write_figure(7, "hedge_ratio_rolling", figure_ratio(table))


if __name__ == "__main__":
    main()
