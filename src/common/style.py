"""The shared matplotlib style for every generated figure (`ARCHITECTURE.md`).

One module so that F1-F9 look like one document rather than nine. It owns the
palette, the figure geometry and the event marker, and nothing else: it reads no
data, writes no file, and knows nothing about any particular series beyond the
three names the system uses.

**Why the colours are these colours.** The palette is Okabe-Ito, which stays
distinguishable under the common forms of colour blindness and separates in
greyscale. A thesis is printed and photocopied, and a figure whose series are
told apart only by hue fails both.

**Why `apply()` mutates global state.** Matplotlib's rcParams are global, and
the alternative -- passing a style dict into every plotting call -- would put
the styling decisions back into the stages this module exists to keep them out
of. The stage calls `apply()` once at the top of `main()`. It is idempotent.
"""

from __future__ import annotations

import matplotlib as mpl
from matplotlib.axes import Axes

import config

#: Okabe-Ito. Keyed by the system's own series names, so a stage never picks a
#: colour: it names a series and gets the one the whole thesis uses for it.
SERIES_COLOUR = {
    "brent": "#0072B2",
    "wti": "#D55E00",
    "sc": "#009E73",
}

#: A property of a cell, not of a series: the forest of alpha estimates (F9)
#: marks the one kind of cell whose sample contains the day WTI settled below
#: zero. Neither colour is a series colour (blue is Brent, vermilion WTI, bluish
#: green SC), so a reader who has learned those is never misled into reading a
#: cell colour as a series. Reddish purple is Okabe-Ito; every other cell is
#: near-black, the reference case, and both stay legible in greyscale.
NEGATIVE_DAY_COLOUR = "#CC79A7"
NO_NEGATIVE_DAY_COLOUR = "#222222"

#: Events, dim and behind the data. An event line is context, not a finding.
EVENT_COLOUR = "#444444"

#: Width fits the thesis text block without rescaling, which would shrink the
#: labels relative to the body text and make the figures look mismatched.
FIGSIZE = (6.9, 3.5)


def apply() -> None:
    """Set the rcParams every thesis figure shares. Idempotent."""
    mpl.rcParams.update(
        {
            "figure.figsize": FIGSIZE,
            "figure.dpi": 150,
            "savefig.bbox": "tight",
            "font.family": "serif",
            "font.serif": ["DejaVu Serif"],
            "font.size": 9,
            "axes.titlesize": 10,
            "axes.labelsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linewidth": 0.5,
            "legend.frameon": False,
            "legend.fontsize": 8,
            "lines.linewidth": 1.0,
            "xtick.labelsize": 8,
            "ytick.labelsize": 8,
            # Fixed so an unchanged figure re-renders byte-identically: without
            # it matplotlib salts the SVG's internal ids per process, and every
            # rebuild would show every figure as modified.
            "svg.hashsalt": "hormuz-crude-cointegration",
        }
    )


def flush_x(ax: Axes) -> None:
    """Draw the series from its first observation to its last, with no padding at either end of the
    x-axis. Matplotlib pads each end by 5 per cent, which on a series that stops at the data cutoff
    reads as data running on past it. Left alone for figures with a marker on the first or the last
    point, which the edge of the axes would cut in half."""
    ax.margins(x=0)


def mark_event(
    ax: Axes, date: str, label: str, *, align: str = "left", y: float = 0.98
) -> None:
    """Draw a dated vertical line on `ax`, labelled just inside the axes, `y` being the height of the
    label's top as a fraction of the axes.

    `date` is an ISO string from `config`, never a literal: `ARCHITECTURE.md` invariant 1 keeps
    every date in one place, and a figure that marks a break on a date the
    pipeline does not use would be worse than one that marks nothing.
    """
    stamp = _as_date(date)
    ax.axvline(stamp, color=EVENT_COLOUR, linestyle="--", linewidth=0.8, zorder=0)
    ax.annotate(
        label,
        xy=(stamp, y),
        xycoords=("data", "axes fraction"),
        xytext=(3 if align == "left" else -3, 0),
        textcoords="offset points",
        ha=align,
        va="top",
        fontsize=7,
        color=EVENT_COLOUR,
    )


def mark_break(ax: Axes, align: str = "left", y: float = 0.98) -> None:
    """Mark the closure date the whole thesis is split on. `align` is the side of the line the label
    is on, `right` for the label to its left, which is where there is room when the axis ends a few
    months after the closure; `y` is the height of its top, lowered where markers run along the top."""
    mark_event(ax, config.BREAK, _label(config.BREAK), align=align, y=y)


def _as_date(iso: str):
    from datetime import date

    return date.fromisoformat(iso)


def _label(iso: str) -> str:
    """`iso` as a short printable date, so a marker cannot outlive its constant.

    The label is derived rather than typed. A literal beside a line positioned
    from `config` would survive a change to the constant and leave the two
    disagreeing, which is the failure `mark_event` warns about.
    """
    stamp = _as_date(iso)
    return f"{stamp.day} {stamp:%b %Y}"
