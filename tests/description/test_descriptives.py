"""Tests for the descriptive stage (src.description.descriptives), THS-26 / LIT-02.

No test here reads `data/processed/`: those files are gitignored, so a test
that loaded the real panel would fail on a fresh clone.
Every fixture is synthetic, and the one that matters plants the defect this
stage was built around -- a price whose logarithm does not exist.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from src.common import outputs, style
from src.description import descriptives


def panel(prices: dict[str, list[float]], start: str = "2018-03-26") -> pl.DataFrame:
    """A synthetic daily panel with the columns `src.description.descriptives` reads."""
    n = len(next(iter(prices.values())))
    first = dt.date.fromisoformat(start)
    return pl.DataFrame(
        {"date": [first + dt.timedelta(days=i) for i in range(n)], **prices}
    )


def test_a_non_positive_price_has_no_log_and_breaks_two_returns():
    """WTI settled below zero once, and that is why the counts differ.

    The guard is that the loss is exactly three observations: the log level of
    the day itself, and the two differences that involve it. An earlier version
    counted these by subtracting null totals and a magic one for the first row's
    difference, which is the kind of arithmetic that goes quietly wrong.
    """
    frame = panel(
        {name: [10.0, 20.0, -5.0, 20.0, 25.0] for name in descriptives.SERIES}
    )
    logs = descriptives.with_logs(frame)

    assert logs["log_wti"].null_count() == 1
    assert logs["ret_wti"].null_count() == 3  # row 0's diff, plus either side

    # Measured the way the stage measures it, against a series that loses nothing.
    clean = panel({name: [10.0, 20.0, 5.0, 20.0, 25.0] for name in descriptives.SERIES})
    clean_logs = descriptives.with_logs(clean)
    lost = (
        len(descriptives.finite(clean_logs, "log_wti"))
        - len(descriptives.finite(logs, "log_wti"))
    ) + (
        len(descriptives.finite(clean_logs, "ret_wti"))
        - len(descriptives.finite(logs, "ret_wti"))
    )
    assert lost == 3


def test_describe_recovers_a_planted_answer():
    """Mean and sd come back from a sample whose moments are known."""
    rng = np.random.default_rng(config.SEED)
    sample = rng.normal(loc=2.0, scale=0.5, size=20_000)
    out = descriptives.describe(sample)

    assert out["n"] == 20_000
    assert out["mean"] == pytest.approx(2.0, abs=0.02)
    assert out["sd"] == pytest.approx(0.5, abs=0.02)
    assert out["skew"] == pytest.approx(0.0, abs=0.05)
    assert out["excess_kurtosis"] == pytest.approx(0.0, abs=0.1)
    # Gaussian data should not be rejected, so the p must NOT be the label.
    assert out["jb_p"] != "< 0.001"


def test_describe_labels_a_vanishing_p_rather_than_rounding_it_to_zero():
    """A heavy-tailed sample rejects normality; 3 decimals would print 0.000."""
    rng = np.random.default_rng(config.SEED)
    out = descriptives.describe(rng.standard_t(df=3, size=5_000))
    assert out["jb_p"] == "< 0.001"


def test_volatility_window_bridges_the_undefined_returns():
    """The defect this pins: a 31-session hole at the most volatile day.

    `rolling_std` returns null for the whole window if any value in it is null,
    so requiring all thirty observations blanked WTI's volatility for the month
    after the negative settlement -- invisibly, because matplotlib does not draw
    a missing segment and the line simply looks steep. Tolerating the two known
    undefined returns closes it, and every series must then share one warm-up.
    """
    n = 120
    rng = np.random.default_rng(config.SEED)
    prices = {
        name: list(100 + rng.normal(0, 1, n).cumsum()) for name in descriptives.SERIES
    }
    prices["wti"][60] = -5.0  # the planted negative settlement
    logs = descriptives.with_logs(panel(prices))

    vols = logs.with_columns(
        [
            pl.col(f"ret_{s}")
            .rolling_std(
                descriptives.VOL_WINDOW, min_samples=descriptives.VOL_MIN_SAMPLES
            )
            .alias(f"vol_{s}")
            for s in ("brent", "wti", "sc_usd")
        ]
    )
    counts = {s: vols[f"vol_{s}"].null_count() for s in ("brent", "wti", "sc_usd")}
    assert len(set(counts.values())) == 1, f"WTI has a hole the others do not: {counts}"
    # The warm-up: a return is null on row 0, so the first window that holds
    # VOL_MIN_SAMPLES returns ends one row later than the minimum itself.
    assert counts["wti"] == descriptives.VOL_MIN_SAMPLES


def test_table_covers_every_series_window_and_quantity():
    """T4 is the full cross, so a reader can compare like with like."""
    # The fixture must straddle BOTH windows: built only from START, every row
    # lands pre-war, the post-break sample is empty, and scipy returns NaN for
    # its moments while the test still passes on shape alone.
    rng = np.random.default_rng(config.SEED)
    dates = [
        dt.date.fromisoformat(config.START) + dt.timedelta(days=i) for i in range(60)
    ]
    dates += [
        dt.date.fromisoformat(config.BREAK) + dt.timedelta(days=i) for i in range(60)
    ]
    prices = {
        name: list(100 + rng.normal(0, 1, len(dates)).cumsum())
        for name in descriptives.SERIES
    }
    frame = pl.DataFrame({"date": dates, **prices})
    table = descriptives.table(descriptives.with_logs(frame))

    assert table["n"].min() > 0, "a window came back empty, so its moments are NaN"

    assert table.height == len(descriptives.SERIES) * len(descriptives.WINDOWS) * 2
    assert set(table["quantity"].unique()) == {"log level", "log return"}
    assert set(table["window"].unique()) == set(descriptives.WINDOWS)
    assert set(table["series"].unique()) == set(descriptives.SERIES.values())


def test_a_window_excludes_its_opening_return():
    """The return dated `BREAK` reaches back to the last pre-war close.

    `with_logs` differences the whole panel, so the first row of the post-break
    window carries a difference measured from a price outside it -- the closure's
    own jump, which the windows exist to hold out. `window()` nulls it, so a
    window holds one fewer return than it holds rows. Pre-war opens on the
    panel's first row, whose difference is already null, so the rule costs it
    nothing and needs no special case.

    PR #46 shipped without this: T4 showed 147 post-break levels and 147
    post-break returns, where a differenced series must hold one fewer.
    """
    rng = np.random.default_rng(config.SEED)
    dates = [
        dt.date.fromisoformat(config.START) + dt.timedelta(days=i) for i in range(40)
    ]
    dates += [
        dt.date.fromisoformat(config.BREAK) + dt.timedelta(days=i) for i in range(40)
    ]
    prices = {
        name: list(100 + rng.normal(0, 1, len(dates)).cumsum())
        for name in descriptives.SERIES
    }
    logs = descriptives.with_logs(pl.DataFrame({"date": dates, **prices}))

    for name in descriptives.WINDOWS:
        rows = descriptives.window(logs, name)
        assert rows.height == 40, name
        assert len(descriptives.finite(rows, "ret_brent")) == 39, name

    # The dropped value is the opening row's, and only the return is dropped.
    post = descriptives.window(logs, "post-break")
    assert post["ret_brent"][0] is None
    assert post["brent"][0] is not None, "levels keep every trading day"


def test_windows_come_from_config_and_do_not_overlap():
    """Pre-war ends before the break, and both ends are `config`'s to move.

    Only a weekend separates the two, so they are adjacent in the panel rather
    than separated by a gap of trading days. What the split holds out is the
    opening return, which `test_a_window_excludes_its_opening_return` pins.
    """
    pre_start, pre_end = descriptives.WINDOWS["pre-war"]
    post_start, post_end = descriptives.WINDOWS["post-break"]
    assert pre_start == config.START
    assert pre_end == config.PREWAR_END
    assert post_start == config.BREAK
    assert post_end == config.CUTOFF
    assert pre_end < post_start


def test_write_figure_writes_an_svg_and_closes_it(tmp_path, monkeypatch):
    """`src.common.outputs` owns where a figure goes, and must not leak open figures."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    monkeypatch.setattr(config, "FIGURES", tmp_path)
    style.apply()
    fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1])

    stem = outputs.write_figure(9, "probe", fig)

    assert stem == "F09_probe"
    written = tmp_path / "F09_probe.svg"
    assert written.exists()
    assert written.read_text().lstrip().startswith("<?xml")
    assert plt.get_fignums() == []


def test_mark_event_refuses_nothing_but_uses_the_config_date():
    """Event lines are drawn at a date `config` owns, never a literal."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    style.apply()
    fig, ax = plt.subplots()
    ax.plot([dt.date(2026, 1, 1), dt.date(2026, 12, 31)], [1, 2])
    style.mark_break(ax)

    marked = [line.get_xdata()[0] for line in ax.lines if line.get_linestyle() == "--"]
    assert dt.date.fromisoformat(config.BREAK) in marked
    plt.close(fig)


def drawn(fig):
    """The figure's first axes after layout, so that text and axes have window extents."""
    fig.canvas.draw()
    return fig.axes[0]


def week_frame() -> pl.DataFrame:
    """A weekly panel from the start of the sample to the data cutoff, three positive series."""
    first, last = (
        dt.date.fromisoformat(config.START),
        dt.date.fromisoformat(config.CUTOFF),
    )
    days = [
        first + dt.timedelta(days=7 * i) for i in range((last - first).days // 7 + 1)
    ]
    rng = np.random.default_rng(3)
    walk = lambda: 70 + np.cumsum(rng.normal(0, 1, len(days)))
    sc = walk()
    return pl.DataFrame(
        {"date": days, "brent": walk(), "wti": walk(), "sc_usd": sc, "sc_cny": 7 * sc}
    )


def test_flush_runs_the_axis_from_the_first_to_the_last_observation():
    """Matplotlib pads each end of an axis by 5 per cent. On a series that stops at the data cutoff the
    pad at the end reads as data running on, so the axis is cut to the observations."""
    import matplotlib
    import matplotlib.dates as mdates

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    style.apply()
    days = [dt.date(2020, 1, 1) + dt.timedelta(days=i) for i in range(100)]
    fig, ax = plt.subplots()
    ax.plot(days, np.arange(100.0))
    assert ax.get_xlim()[0] < mdates.date2num(days[0])
    style.flush_x(ax)
    left, right = ax.get_xlim()
    assert left == pytest.approx(mdates.date2num(days[0]))
    assert right == pytest.approx(mdates.date2num(days[-1]))
    plt.close(fig)


def test_a_closure_label_set_to_the_left_of_its_line_stays_inside_the_axes_near_the_right_edge():
    """With the axis ending a month after the closure, a label drawn to the right of the line runs past
    the edge of the axes and one drawn to its left does not."""
    import matplotlib
    import matplotlib.pyplot as plt

    matplotlib.use("Agg")
    style.apply()
    days = [
        dt.date(2025, 1, 1) + dt.timedelta(days=i) for i in range(465)
    ]  # to 2026-04-10
    extents = {}
    for align in ("left", "right"):
        fig, ax = plt.subplots()
        ax.plot(days, np.arange(465.0))
        style.flush_x(ax)
        style.mark_break(ax, align=align)
        fig.canvas.draw()
        text = next(iter(ax.texts))
        extents[align] = (text.get_window_extent().x1, ax.get_window_extent().x1)
        plt.close(fig)
    assert extents["left"][0] > extents["left"][1]
    assert extents["right"][0] <= extents["right"][1]


@pytest.mark.parametrize("name", ["levels", "spreads", "volatility"])
def test_the_line_figures_run_flush_from_the_first_to_the_last_day_with_the_closure_label_inside(
    name,
):
    """F1 to F3 are drawn from the first to the last observation, and the label of the closure sits
    inside the axes (it is set to the left of its line, which is 7 months before the cutoff)."""
    import matplotlib
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt

    matplotlib.use("Agg")
    style.apply()
    frame = week_frame()
    draw = {
        "levels": lambda: descriptives.figure_levels(frame),
        "spreads": lambda: descriptives.figure_spreads(frame),
        "volatility": lambda: descriptives.figure_volatility(
            descriptives.with_logs(frame)
        ),
    }[name]
    fig = draw()
    ax = drawn(fig)
    plotted = [line for line in ax.lines if len(line.get_xdata()) > 100]
    xs = [
        mdates.date2num(x)
        for line in plotted
        for x, y in zip(line.get_xdata(), line.get_ydata(), strict=True)
        if y is not None and np.isfinite(y)
    ]
    assert ax.get_xlim()[0] == pytest.approx(min(xs))
    assert ax.get_xlim()[1] == pytest.approx(max(xs))
    assert max(xs) == pytest.approx(mdates.date2num(frame["date"][-1]))
    closure = [t for t in ax.texts if t.get_text() == "2 Mar 2026"]
    assert len(closure) == 1
    assert closure[0].get_window_extent().x1 <= ax.get_window_extent().x1
    plt.close(fig)


@pytest.mark.parametrize("name", ["levels", "spreads", "volatility"])
def test_no_legend_of_the_line_figures_sits_across_a_dashed_event_line(name):
    """The legend of F1 to F3 is in a corner or a gap of the data, and the dashed lines of the closure
    and of the negative WTI settlement run past it, not through it."""
    import matplotlib
    import matplotlib.pyplot as plt

    matplotlib.use("Agg")
    style.apply()
    frame = week_frame()
    draw = {
        "levels": lambda: descriptives.figure_levels(frame),
        "spreads": lambda: descriptives.figure_spreads(frame),
        "volatility": lambda: descriptives.figure_volatility(
            descriptives.with_logs(frame)
        ),
    }[name]
    fig = draw()
    ax = drawn(fig)
    box = ax.get_legend().get_window_extent()
    events = [line for line in ax.lines if line.get_linestyle() == "--"]
    assert events
    for line in events:
        x = ax.transData.transform((matplotlib_date(line.get_xdata()[0]), 0))[0]
        assert not box.x0 <= x <= box.x1, line.get_xdata()[0]
    plt.close(fig)


def matplotlib_date(day):
    import matplotlib.dates as mdates

    return mdates.date2num(day)
