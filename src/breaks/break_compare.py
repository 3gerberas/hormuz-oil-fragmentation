"""The detected breaks against the chronology and the roll table: T25 and F4 (THS-45 / BRK-04).

Proposal section 5 makes the chronology "prior context, not an assumption", and the roll
rule of the design (`ARCHITECTURE.md` invariant 4) requires every detected break to be cross-checked against the roll
table. This stage does both for every break the thesis has found: each break of the
BIC-selected partition in all 24 Bai-Perron cells (T12) and the dates the Gregory-Hansen
search picks in the headline cell (T11, `ADF*` and `Zt*` for each model). It reads those
tables and T2, the panels (for the base rate) and `chronology.candidate_dates`, so it follows
`breaks` in the registry.

**The chronology.** Each break is measured from the nearest candidate date of T5, signed
(positive when the break is after the event), and `near_event` says whether it lies within
`NEAR_DAYS` of it. T5 holds only 2026, so a break before it is not a match, and most are
years from every entry; the nearest, in late 2025, are 89 to 96 days from 28 February, just
outside `NEAR_DAYS`, so the count of matches depends on that threshold. The distance is
always shown, so the table does not claim more than it holds. `ci_holds_event` says whether the 90 per cent interval contains that event; it is
empty for Gregory-Hansen, which has no interval. The flags `at_range_edge` and `ci_clipped`
come through from T12 unchanged, because an interval on a break pressed against the minimum
regime, or one that fills the sample, locates nothing.

**The rolls.** A roll window is about two weeks around an expiry, and the three futures
series roll in different months, so a date is inside some window much of the time. A bare
"the break is inside a roll window" would say little, and `window_share` is the share of the
cell's own rows that are inside one: it is the figure to compare with. The dates are those
of the rows (a week is its Monday), the same for the flag and the base rate. The nearest
roll is over all three series; `roll_series` names the first in T2's order when two roll on
the same day.

**What this does not show.** Matching the date of an event is not evidence that the event
moved the spread: BIC over-selects on a persistent series (D-049) and four candidate dates
cover much of 2026. A break near 2 March is a statement about the spread's mean, not about
adjustment.
"""

from __future__ import annotations

import datetime as dt
import itertools
from collections.abc import Sequence

import numpy as np
import polars as pl

import config
from src.breaks import breaks
from src.cointegration import prewar, reconcile
from src.common import outputs, spread, style
from src.description import chronology

#: A break within this many days of an event counts as near it (the 60 days of D-049).
NEAR_DAYS = 60
#: The trimming whose breaks F4 draws with bands: the one that can see the closure.
HEAD_TRIM = 0.05
HEAD = {
    "frequency": reconcile.DAILY,
    "calendar": reconcile.PRESERVED,
    "currency": "USD",
}
#: The last days of the sample that F4's lower panel shows: enough to hold the closure.
ZOOM_DAYS = 270
#: The other trimmings' breaks as markers, with the height of each along the panel.
OTHER_TRIMS = ((0.15, "v", 0.90), (0.10, "D", 0.94))
GH_STATISTICS = (("ADF*", "adf_break_date"), ("Zt*", "zt_break_date"))
BREAK_COLUMNS = [
    "method",
    "spec",
    "frequency",
    "calendar",
    "currency",
    "trim",
    "break_date",
    "ci_lo_date",
    "ci_hi_date",
    "at_range_edge",
    "ci_clipped",
    "supf_rejects_at_m",
]


def event_dates() -> tuple[dt.date, ...]:
    """The candidate break dates of T5, in order."""
    return tuple(sorted(map(dt.date.fromisoformat, chronology.candidate_dates())))


def nearest(date: dt.date, others: Sequence[dt.date]) -> tuple[dt.date, int]:
    """The date in `others` nearest `date` (the earlier of two) and `date` less it, in days."""
    other = min(others, key=lambda o: (abs((date - o).days), o))
    return other, (date - other).days


def roll_windows(t2: pl.DataFrame) -> pl.DataFrame:
    """The columns of T2 the comparison reads: each roll, its series and its window."""
    return t2.select("series", "window_start", "roll_date", "window_end")


def in_window(dates: Sequence[dt.date], windows: pl.DataFrame) -> list[bool]:
    """For each date, whether it lies in the window of any series' roll, ends included."""
    day = np.array(dates, dtype="datetime64[D]")[:, None]
    start = windows["window_start"].to_numpy()
    end = windows["window_end"].to_numpy()
    return ((day >= start) & (day <= end)).any(axis=1).tolist()


def window_share(dates: Sequence[dt.date], windows: pl.DataFrame) -> float:
    """The share of `dates` inside a roll window: what chance gives."""
    return float(np.mean(in_window(dates, windows)))


def detected(t11: pl.DataFrame, t12: pl.DataFrame) -> pl.DataFrame:
    """Every break to compare: those of T12, then `ADF*` and `Zt*` of T11's headline rows."""
    bp = t12.with_columns(
        pl.lit("Bai-Perron").alias("method"),
        pl.format("break {} of {}", "rank", "m_bic").alias("spec"),
    )
    head = t11.filter(pl.col("headline"))
    gh = [
        head.select(
            pl.lit("Gregory-Hansen").alias("method"),
            pl.format("{} {}", "model", pl.lit(label)).alias("spec"),
            "frequency",
            "calendar",
            "currency",
            pl.col(column).alias("break_date"),
        )
        for label, column in GH_STATISTICS
    ]
    return pl.concat([bp, *gh], how="diagonal_relaxed").select(BREAK_COLUMNS)


def build(
    t11: pl.DataFrame,
    t12: pl.DataFrame,
    t2: pl.DataFrame,
    panels: dict[tuple[str, str], pl.DataFrame],
    events: Sequence[dt.date] | None = None,
) -> pl.DataFrame:
    """T25: one row for each detected break, with its event and roll comparison."""
    events = event_dates() if events is None else events
    windows = roll_windows(t2)
    rolls = list(windows.select("roll_date", "series").iter_rows())
    roll_dates = windows["roll_date"].to_list()
    shares: dict[tuple[str, str], float] = {}
    rows = []
    for r in detected(t11, t12).iter_rows(named=True):
        date = r["break_date"]
        event, event_days = nearest(date, events)
        roll, roll_days = nearest(date, roll_dates)
        cell = r["frequency"], r["calendar"]
        if cell not in shares:
            frame = breaks.window_rows(panels, *cell)
            shares[cell] = window_share(frame["date"].to_list(), windows)
        lo, hi = r["ci_lo_date"], r["ci_hi_date"]
        rows.append(
            {
                **r,
                "chronology_date": event,
                "chronology_days": event_days,
                "near_event": abs(event_days) <= NEAR_DAYS,
                "ci_holds_event": None if lo is None else lo <= event <= hi,
                "roll_date": roll,
                "roll_series": next(s for d, s in rolls if d == roll),
                "roll_days": roll_days,
                "in_roll_window": in_window([date], windows)[0],
                "window_share": shares[cell],
            }
        )
    return pl.DataFrame(rows, infer_schema_length=None)


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes about T25.

    `bc_near_days` is the distance that counts as near, `bc_rows`, `bc_bp_rows` and
    `bc_gh_rows` the breaks compared (all, Bai-Perron's, Gregory-Hansen's), and for each
    method `bc_<m>_near_event` and `bc_<m>_in_roll_window` how many are near an event and in
    a roll window (`bp` and `gh`). `bc_bp_ci_holds_event` counts Bai-Perron breaks whose
    interval holds the nearest event and is neither constrained (`at_range_edge`) nor
    uninformative (`ci_clipped`), the two flags that `bp_closure_ci_<t>` also excludes. That
    key counts cells whose interval holds 2 March; this counts breaks against the nearest
    candidate date. `bc_window_share_<f>` is
    the share of the daily or weekly cell's rows inside a roll window: the base rate that
    `bc_<m>_in_roll_window` is read against. `bc_bp_<before|after>_n` split the Bai-Perron breaks that
    are near an event by whether they fall before 2 March 2026 or on or after it (not before the nearest
    candidate date, which for the weekly breaks is the ceasefire), with `_min` and `_max` the shortest
    and longest of those distances to 2 March in days (absent when none falls on that side).
    """
    out: dict[str, int | float] = {"bc_near_days": NEAR_DAYS, "bc_rows": table.height}
    for tag, method in (("bp", "Bai-Perron"), ("gh", "Gregory-Hansen")):
        part = table.filter(pl.col("method") == method)
        out[f"bc_{tag}_rows"] = part.height
        out[f"bc_{tag}_near_event"] = int(part["near_event"].sum())
        out[f"bc_{tag}_in_roll_window"] = int(part["in_roll_window"].sum())
    near = table.filter(
        (pl.col("method") == "Bai-Perron") & pl.col("near_event")
    ).with_columns(
        (pl.col("break_date") - dt.date.fromisoformat(config.BREAK))
        .dt.total_days()
        .alias("closure_days")
    )
    sides = (
        ("before", near.filter(pl.col("closure_days") < 0)),
        ("after", near.filter(pl.col("closure_days") >= 0)),
    )
    for side, part in sides:
        out[f"bc_bp_{side}_n"] = part.height
        if part.height:
            days = part["closure_days"].abs()
            out[f"bc_bp_{side}_min"] = int(days.min())
            out[f"bc_bp_{side}_max"] = int(days.max())
    out["bc_bp_ci_holds_event"] = table.filter(
        pl.col("ci_holds_event") & ~pl.col("at_range_edge") & ~pl.col("ci_clipped")
    ).height
    for frequency in reconcile.FACTORS["frequency"]:
        cell = table.filter(
            (pl.col("frequency") == frequency)
            & (pl.col("calendar") == reconcile.PRESERVED)
        )
        out[f"bc_window_share_{frequency.lower()}"] = cell["window_share"][0]
    return out


def segment_means(
    dates: Sequence[dt.date], y: np.ndarray, starts: Sequence[dt.date]
) -> list[tuple[dt.date, dt.date, float]]:
    """The mean of `y` in each regime, as `(first date, last date, mean)`. A break date is
    the first row of its regime."""
    day = np.array(dates, dtype="datetime64[D]")
    edges = [0, *(int(np.searchsorted(day, np.datetime64(s))) for s in starts), len(y)]
    return [
        (dates[a], dates[z - 1], float(y[a:z].mean()))
        for a, z in itertools.pairwise(edges)
    ]


def mark_events(ax, events: Sequence[dt.date], labels: bool) -> None:
    """The candidate dates as vertical lines, named in the zoomed panel only."""
    for event in events:
        if labels:
            style.mark_event(
                ax,
                event.isoformat(),
                f"{event.day} {event:%b}",
                align="right" if event < breaks.CLOSURE else "left",
            )
        else:
            ax.axvline(
                event,
                color=style.EVENT_COLOUR,
                linestyle="--",
                linewidth=0.7,
                zorder=0,
            )


def draw(
    ax,
    dates: list[dt.date],
    y: np.ndarray,
    cell: pl.DataFrame,
    roll_dates: list[dt.date],
    events: Sequence[dt.date],
    labels: bool,
) -> None:
    """One panel of F4: the spread, the regime means, the 5 per cent breaks with their
    intervals, the breaks of the other trimmings as markers along the top, the candidate
    dates of the chronology and a rug of the roll dates. `labels` names the dates."""
    colour = style.SERIES_COLOUR["sc"]
    chosen = cell.filter(pl.col("trim") == HEAD_TRIM).sort("break_date")
    ax.plot(dates, y, color="#888888", linewidth=0.6)
    for a, z, mean in segment_means(dates, y, chosen["break_date"].to_list()):
        ax.hlines(mean, a, z, color="black", linewidth=1.4, zorder=3)
    for r in chosen.iter_rows(named=True):
        ax.axvspan(r["ci_lo_date"], r["ci_hi_date"], color=colour, alpha=0.15, zorder=0)
        ax.axvline(r["break_date"], color=colour, linewidth=1.0)
    top = ax.get_xaxis_transform()
    for trim, marker, height in OTHER_TRIMS:
        other = cell.filter(pl.col("trim") == trim)["break_date"].to_list()
        ax.plot(
            other,
            [height] * len(other),
            transform=top,
            linestyle="none",
            marker=marker,
            markersize=3,
            color="black",
        )
    mark_events(ax, events, labels)
    ax.vlines(
        roll_dates,
        0,
        0.04,
        transform=top,
        color=style.EVENT_COLOUR,
        linewidth=0.3,
    )
    ax.axhline(0, color="#999999", linewidth=0.5, zorder=0)
    ax.set_ylabel("USD per barrel")


def legend_key() -> list:
    """The handles of F4's legend, which draws one entry for each kind of mark."""
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    colour = style.SERIES_COLOUR["sc"]
    return [
        Line2D([], [], color="#888888", linewidth=0.8, label="Spread"),
        Line2D([], [], color="black", linewidth=1.4, label="Regime mean"),
        Line2D([], [], color=colour, label="Break, 5% trimming"),
        Patch(color=colour, alpha=0.15, label="90% interval"),
        *(
            Line2D(
                [],
                [],
                color="black",
                marker=marker,
                markersize=3,
                linestyle="none",
                label=f"Break, {trim:.0%} trimming",
            )
            for trim, marker, _ in OTHER_TRIMS
        ),
        Line2D(
            [],
            [],
            color=style.EVENT_COLOUR,
            linestyle="--",
            linewidth=0.7,
            label="Chronology",
        ),
        Line2D([], [], color=style.EVENT_COLOUR, linewidth=0.3, label="Roll dates"),
    ]


def figure_spread(
    frame: pl.DataFrame,
    found: pl.DataFrame,
    t2: pl.DataFrame,
    events: Sequence[dt.date],
) -> object:
    """F4: the pre-war spread with the headline cell's breaks, in two panels.

    The upper panel is the whole sample and the lower the last `ZOOM_DAYS` days, which
    hold the closure and are a few pixels of the upper one. Each draws the 5 per cent
    breaks as lines with their 90 per cent bands and the mean of each regime; the breaks of
    the 15 and 10 per cent trimmings as markers along the top, so that the figure shows what
    the pre-registered search found beside what only the 5 per cent search can; the
    candidate dates of the chronology; and a rug of the roll dates along the bottom.
    """
    import matplotlib.pyplot as plt

    y = spread.values(frame, "sc_usd", spread.fit(frame, "sc_usd"))
    dates = frame["date"].to_list()
    cell = found.filter(
        pl.all_horizontal(pl.col(k) == v for k, v in HEAD.items())
        & pl.col("trim").is_not_null()
    )
    roll_dates = roll_windows(t2)["roll_date"].to_list()
    fig, (full, zoom) = plt.subplots(2, 1, figsize=(6.9, 5.6), height_ratios=(3, 2))
    draw(full, dates, y, cell, roll_dates, events, labels=False)
    style.mark_break(full, align="right", y=0.86)
    style.flush_x(full)
    draw(zoom, dates, y, cell, roll_dates, events, labels=True)
    start = dates[-1] - dt.timedelta(days=ZOOM_DAYS)
    near = np.array(dates) >= start
    zoom.set_xlim(start, dates[-1])
    zoom.set_ylim(y[near].min() - 1, y[near].max() + 1)
    fig.legend(
        handles=legend_key(), loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.06)
    )
    fig.subplots_adjust(hspace=0.3)
    return fig


def read(name: str) -> pl.DataFrame:
    return pl.read_csv(
        config.TABLES / name, try_parse_dates=True, infer_schema_length=None
    )


def main() -> None:
    style.apply()
    panels = prewar.load_panels()
    t2 = read("T02_roll_dates.csv")
    table = build(
        read("T11_gregory_hansen.csv"), read("T12_bai_perron.csv"), t2, panels
    )
    outputs.write_table(25, "break_comparison", table)
    outputs.update_numbers(scalars(table))
    frame = breaks.window_rows(panels, HEAD["frequency"], HEAD["calendar"])
    outputs.write_figure(
        4, "spread_breaks", figure_spread(frame, table, t2, event_dates())
    )


if __name__ == "__main__":
    main()
