"""Tests for the pre-war threshold figure (src.tar.figure), THS-48.

The table is small and hand-made, so every plotted value is known: the figure must draw a threshold for
every delay, not only the headline one, and must say which estimates are pinned at the trimming bound and
which intervals rest on dropped draws.
"""

from __future__ import annotations

import datetime as dt

import matplotlib
import numpy as np
import polars as pl
import pytest

matplotlib.use("Agg")

from src.common import style
from src.tar import figure

DELAYS = (1, 2, 3)
LAM = {"Daily": (2.0, 1.0, 0.5), "Weekly": (2.5, 3.0, 3.0)}


def table() -> pl.DataFrame:
    rows = []
    for frequency, lams in LAM.items():
        for m, lam in zip(DELAYS, lams, strict=True):
            rows.append(
                {
                    "frequency": frequency,
                    "headline_cell": True,
                    "headline_m": m == 1,
                    "m": m,
                    "lam": lam,
                    "lam_lo": lam - 0.2,
                    "lam_hi": lam + 0.2,
                    "lam_lo_block": lam - 0.5,
                    "lam_hi_block": lam + 0.5,
                    "lam_unreliable": frequency == "Weekly" and m == 2,
                    "at_bound": frequency == "Weekly" and m >= 2,
                }
            )
    rows.append({**rows[0], "headline_cell": False, "lam": 99.0})
    return pl.DataFrame(rows)


def series() -> dict:
    out = {}
    for frequency in LAM:
        days = [dt.date(2020, 1, 1) + dt.timedelta(days=i) for i in range(60)]
        out[frequency] = (days, np.sin(np.arange(60) / 5) * 1.5)
    return out


@pytest.fixture(scope="module")
def fig():
    style.apply()
    return figure.figure_thresholds(table(), series())


def lines(ax):
    return [line for line in ax.get_lines() if len(line.get_xdata()) > 0]


def test_there_is_a_row_for_each_frequency_with_the_spread_beside_the_thresholds(fig):
    assert len(fig.axes) == 4
    assert [ax.get_title() for ax in fig.axes[::2]] == ["Daily", "Weekly"]


@pytest.mark.parametrize(("row", "frequency"), [(0, "Daily"), (1, "Weekly")])
def test_the_spread_panel_draws_the_threshold_of_every_delay_on_both_sides(
    fig, row, frequency
):
    """A line at +lambda and one at -lambda for each delay, from the headline cell only (the
    99 in the table belongs to another cell and must not appear)."""
    ax = fig.axes[2 * row]
    flat = {
        round(float(line.get_ydata()[0]), 9)
        for line in lines(ax)
        if len(set(line.get_ydata())) == 1
    }
    want = {round(s * lam, 9) for lam in LAM[frequency] for s in (1, -1)}
    assert want <= flat
    assert 99.0 not in flat and -99.0 not in flat


@pytest.mark.parametrize(("row", "frequency"), [(0, "Daily"), (1, "Weekly")])
def test_the_threshold_panel_has_a_point_for_every_delay_at_its_value(
    fig, row, frequency
):
    ax = fig.axes[2 * row + 1]
    points = sorted(
        (float(line.get_xdata()[0]), float(line.get_ydata()[0]))
        for line in lines(ax)
        if line.get_marker() not in ("None", None, "")
    )
    assert points == [
        pytest.approx((m, lam)) for m, lam in zip(DELAYS, LAM[frequency], strict=True)
    ]


def test_estimates_at_the_trimming_bound_are_hollow_and_the_others_filled(fig):
    ax = fig.axes[3]
    filled = {
        float(line.get_xdata()[0]): line.get_markerfacecolor() != "white"
        for line in lines(ax)
        if line.get_marker() not in ("None", None, "")
    }
    assert filled == {1.0: True, 2.0: False, 3.0: False}


def test_both_intervals_are_drawn_and_an_unreliable_one_is_dotted(fig):
    """Each delay has the independent and the blocked interval as a vertical segment at its delay;
    the weekly delay whose draws were dropped has them dotted."""
    ax = fig.axes[3]
    styles = {}
    for collection in ax.collections:
        for segment in collection.get_segments():
            (x, low), (_, high) = segment
            styles.setdefault(round(float(x)), set()).add(
                (round(float(low), 9), round(float(high), 9))
            )
    assert styles[2] >= {(2.8, 3.2), (2.5, 3.5)}
    assert collection_dotted(ax, delay=2)
    assert not collection_dotted(ax, delay=1)


def collection_dotted(ax, delay: int) -> bool:
    for collection in ax.collections:
        for segment, style_ in zip(
            collection.get_segments(), collection.get_linestyle(), strict=False
        ):
            if round(float(segment[0][0])) == delay and style_[1] is not None:
                return True
    return False


def test_the_axes_are_labelled_in_dollars_per_barrel(fig):
    assert "$/bbl" in fig.axes[0].get_ylabel()
    assert "$/bbl" in fig.axes[1].get_ylabel()
    assert "delay" in fig.axes[3].get_xlabel().lower()


def test_a_legend_explains_every_mark_and_derives_the_block_length_from_config(fig):
    """Hollow markers, the two kinds of bar and the dotted ones are explained, and the block length in
    the legend is `config.BLOCK`, not a number typed beside it."""
    import config

    texts = " | ".join(t.get_text() for t in fig.legends[0].get_texts()).lower()
    for phrase in ("trimming bound", "independent", "dropped draws", "headline"):
        assert phrase in texts
    assert f"blocks of {config.BLOCK}" in texts


def test_the_legend_names_the_headline_delay_the_table_flags():
    """The delay in the legend is read from the table's `headline_m`, so it cannot disagree with it:
    with delay 2 flagged, the legend says delay 2."""
    flagged = table().with_columns((pl.col("m") == 2).alias("headline_m"))
    style.apply()
    made = figure.figure_thresholds(flagged, series())
    assert "m = 2" in " ".join(t.get_text() for t in made.legends[0].get_texts())


def spiked_series() -> tuple[dict, dt.date, dt.date]:
    """400 days of a smooth spread with one return of +40 and one of -40, the two largest in size, so
    the axis range (set by the 99.5 per cent quantile of the size) is that of the smooth part and both
    spikes lie beyond it."""
    days = [dt.date(2020, 1, 1) + dt.timedelta(days=i) for i in range(400)]
    values = np.sin(np.arange(400) / 5) * 1.5
    values[100], values[300] = 40.0, -40.0
    return {f: (days, values) for f in LAM}, days[100], days[300]


def markers(ax) -> dict:
    """The off-chart markers of a spread panel by marker shape: (dates, values)."""
    return {
        line.get_marker(): (list(line.get_xdata()), list(line.get_ydata()))
        for line in ax.lines
        if line.get_marker() in ("^", "v")
    }


def test_a_spike_beyond_the_axis_is_marked_by_a_triangle_pointing_the_way_it_went():
    """A point beyond the range is drawn at the edge, with a triangle that points up for a spike up and
    down for a spike down. A single upward triangle at both edges, as the figure once drew, points the
    wrong way for a fall."""
    style.apply()
    data, up, down = spiked_series()
    fig = figure.figure_thresholds(table(), data)
    ax = fig.axes[0]
    marked = markers(ax)
    assert set(marked) == {"^", "v"}
    assert marked["^"][0] == [up] and marked["v"][0] == [down]
    assert marked["^"][1][0] > 0 > marked["v"][1][0]
    assert marked["^"][1][0] == pytest.approx(-marked["v"][1][0])


def test_the_edge_marker_is_not_cut_by_the_top_or_the_bottom_of_the_axes():
    """The marker sits at the edge of the data range, so the axes must reach past it by more than half
    the marker's height, in points, or the axes slice it flat, as they did before. Measured on the
    drawn figure, at the top and at the bottom."""
    style.apply()
    data, _, _ = spiked_series()
    fig = figure.figure_thresholds(table(), data)
    fig.canvas.draw()
    ax = fig.axes[0]
    marked = markers(ax)
    top, bottom = marked["^"][1][0], marked["v"][1][0]
    to_pixels = ax.transData.transform
    half = max(
        line.get_markersize() for line in ax.lines if line.get_marker() in ("^", "v")
    )
    half_px = half * fig.dpi / 72 / 2
    lo, hi = ax.get_ylim()
    assert to_pixels((0, hi))[1] - to_pixels((0, top))[1] >= half_px
    assert to_pixels((0, bottom))[1] - to_pixels((0, lo))[1] >= half_px


def test_the_spread_is_drawn_clipped_at_the_edge_where_it_goes_beyond_it():
    style.apply()
    data, _, _ = spiked_series()
    fig = figure.figure_thresholds(table(), data)
    ax = fig.axes[0]
    edge = markers(ax)["^"][1][0]
    spread = max(
        (line for line in ax.lines if len(line.get_xdata()) == 400),
        key=lambda l: len(l.get_xdata()),
    )
    assert max(spread.get_ydata()) == pytest.approx(edge)
    assert min(spread.get_ydata()) == pytest.approx(-edge)


def test_the_spread_panels_run_flush_from_the_first_to_the_last_observation():
    """The spread is drawn from its first day to its last, with no padding at either end of the axis,
    so that it does not look as if it ran on past the data cutoff."""
    import matplotlib.dates as mdates

    style.apply()
    fig = figure.figure_thresholds(table(), series())
    for ax, frequency in ((fig.axes[0], "Daily"), (fig.axes[2], "Weekly")):
        days = series()[frequency][0]
        assert ax.get_xlim()[0] == pytest.approx(mdates.date2num(days[0]))
        assert ax.get_xlim()[1] == pytest.approx(mdates.date2num(days[-1]))
