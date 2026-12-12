"""F6: the pre-war spread and its band at every delay, and the threshold against the delay (THS-48).

One row for each frequency, from T17's headline cell. The left panel is the pre-war spread, with the band
`[-lam, +lam]` of every delay drawn as a pair of thin grey lines and the headline delay's in colour, so
that how much the band moves with the delay is the first thing the figure shows; a point of the spread
beyond the axes is marked at its edge. The right panel is the estimated threshold against the delay: a
hollow marker where the estimate is pinned at the trimming bound (the search could not go further), the
independent 90 per cent interval as a bar and the blocked one as a wider, lighter bar, and an interval that
rests on more than 5 per cent dropped draws dotted. Nothing is picked: every delay of the table is drawn.
"""

from __future__ import annotations

import numpy as np
import polars as pl
from matplotlib.lines import Line2D

import config
from src.common import style

#: Neither a series colour nor a cell colour of `style`: the band is a property of the model.
BAND = "#E69F00"
OTHER = "#999999"
#: How far beyond the largest threshold the axes reach, so the band and the spread are both seen.
ROOM = 1.5
#: How far beyond the range of the spread the axes reach, so that the triangle marking a point beyond it,
#: which sits on the edge of the range, is not cut in half by the edge of the axes.
EDGE = 1.08


def _spread_panel(ax, dates, z: np.ndarray, head: pl.DataFrame) -> None:
    """The spread with the band of every delay; the headline delay in colour."""
    limit = ROOM * max(head["lam"].max(), float(np.quantile(np.abs(z), 0.995)))
    ax.plot(dates, np.clip(z, -limit, limit), color="#222222", linewidth=0.6, zorder=2)
    for sign, marker in ((1, "^"), (-1, "v")):
        beyond = sign * z > limit
        if beyond.any():
            ax.plot(
                np.array(dates)[beyond],
                np.full(beyond.sum(), sign * limit),
                linestyle="none",
                marker=marker,
                markersize=3,
                color="#222222",
            )
    for row in head.iter_rows(named=True):
        colour, width = (BAND, 1.2) if row["headline_m"] else (OTHER, 0.5)
        for sign in (1, -1):
            ax.axhline(
                sign * row["lam"],
                color=colour,
                linewidth=width,
                zorder=3 if row["headline_m"] else 1,
            )
    ax.set_ylim(-limit * EDGE, limit * EDGE)
    style.flush_x(ax)
    ax.set_ylabel("Spread ($/bbl)")


def _threshold_panel(ax, head: pl.DataFrame) -> None:
    """The threshold against the delay, with both intervals."""
    for row in head.iter_rows(named=True):
        dotted = ":" if row["lam_unreliable"] else "-"
        ax.vlines(
            row["m"] - 0.08,
            row["lam_lo"],
            row["lam_hi"],
            color="#222222",
            linewidth=1.6,
            linestyle=dotted,
        )
        ax.vlines(
            row["m"] + 0.08,
            row["lam_lo_block"],
            row["lam_hi_block"],
            color="#999999",
            linewidth=1.6,
            linestyle=dotted,
        )
        hollow = row["at_bound"]
        ax.plot(
            [row["m"]],
            [row["lam"]],
            marker="o",
            markersize=4.5,
            color=BAND if row["headline_m"] else "#222222",
            markerfacecolor="white"
            if hollow
            else (BAND if row["headline_m"] else "#222222"),
            markeredgewidth=1.0,
            linestyle="none",
            zorder=3,
        )
    ax.set_ylabel("Threshold ($/bbl)")
    ax.set_xticks(head["m"].to_list())
    ax.set_ylim(bottom=0)


def legend_key(headline_m: int) -> list:
    """What the marks mean: the headline delay, an estimate pinned at the trimming bound, the two
    intervals and an interval that rests on dropped draws."""

    def mark(**kwargs):
        return Line2D([], [], linestyle="none", **kwargs)

    return [
        mark(marker="o", color=BAND, label=f"headline delay (m = {headline_m})"),
        mark(marker="o", color="#222222", label="estimate"),
        mark(
            marker="o",
            color="#222222",
            markerfacecolor="white",
            label="pinned at the trimming bound",
        ),
        Line2D(
            [],
            [],
            color="#222222",
            linewidth=1.6,
            label="90% interval, independent draws",
        ),
        Line2D(
            [],
            [],
            color=OTHER,
            linewidth=1.6,
            label=f"90% interval, blocks of {config.BLOCK}",
        ),
        Line2D(
            [],
            [],
            color="#222222",
            linewidth=1.6,
            linestyle=":",
            label="more than 5% dropped draws",
        ),
    ]


def figure_thresholds(table: pl.DataFrame, series: dict) -> object:
    """F6 for the headline cell of each frequency in `table`; `series` maps a frequency to the dates and
    values of its pre-war spread."""
    import matplotlib.pyplot as plt

    frequencies = [f for f in series if f in table["frequency"].to_list()]
    headline = int(table.filter(pl.col("headline_m"))["m"][0])
    fig, axes = plt.subplots(
        len(frequencies),
        2,
        figsize=(6.9, 2.7 * len(frequencies)),
        width_ratios=(2.2, 1.2),
        squeeze=False,
    )
    for (left, right), frequency in zip(axes, frequencies, strict=True):
        head = table.filter(
            pl.col("headline_cell") & (pl.col("frequency") == frequency)
        ).sort("m")
        dates, z = series[frequency]
        _spread_panel(left, dates, np.asarray(z, dtype=float), head)
        _threshold_panel(right, head)
        left.set_title(frequency)
    axes[-1][1].set_xlabel("Delay m (periods)")
    axes[-1][0].set_xlabel("Date")
    fig.tight_layout()
    fig.legend(
        handles=legend_key(headline),
        loc="lower center",
        ncol=3,
        bbox_to_anchor=(0.5, -0.09),
    )
    return fig
