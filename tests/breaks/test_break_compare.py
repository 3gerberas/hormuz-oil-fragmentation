"""Tests for the comparison of the detected breaks with the chronology and the roll
table (src.breaks.break_compare), THS-45 / BRK-04.

No test reads `data/processed/` or the committed tables: the detected breaks, the roll
table and the panels are small synthetic frames whose answers are worked out here by
hand. They pin what the stage adds: which rows are compared, that the distance to an
event and to a roll is signed and measured from the right date, that a break far from
every event is not reported as matching one, that a roll window is inclusive and that
the base rate is counted over the cell's own rows, and that each number the thesis
quotes means what its key says.
"""

from __future__ import annotations

import datetime as dt

import matplotlib.pyplot as plt
import numpy as np
import polars as pl
import pytest

import config
from src.breaks import break_compare
from src.cointegration import reconcile
from src.description import chronology
from src.run_all import STAGES
from tests import simulated

D = dt.date
CLOSURE = D.fromisoformat(config.BREAK)
CUTOFF = D.fromisoformat(config.CUTOFF)
DAILY, WEEKLY = reconcile.DAILY, reconcile.WEEKLY
PRESERVED = reconcile.PRESERVED
EVENTS = (D(2026, 2, 28), D(2026, 3, 2), D(2026, 4, 8), D(2026, 6, 18))
CELL = {"frequency": DAILY, "calendar": PRESERVED, "currency": "USD"}


def bp_row(date, lo, hi, trim=0.05, edge=False, clipped=False, rank=1, **cell):
    return {
        **(CELL | cell),
        "trim": trim,
        "rank": rank,
        "m_bic": 3,
        "break_date": date,
        "ci_lo_date": lo,
        "ci_hi_date": hi,
        "at_range_edge": edge,
        "ci_clipped": clipped,
        "supf_rejects_at_m": True,
    }


def gh_row(model, adf, zt, headline=True, **cell):
    return {
        **(CELL | cell),
        "transform": "Levels",
        "lag_rule": "BIC",
        "model": model,
        "headline": headline,
        "adf_break_date": adf,
        "zt_break_date": zt,
    }


def rolls(*windows):
    """A roll table of `(series, start, roll, end)`."""
    return pl.DataFrame(
        [
            {"series": s, "window_start": a, "roll_date": r, "window_end": z}
            for s, a, r, z in windows
        ]
    )


def planted_rolls():
    return rolls(
        ("BZ=F", D(2026, 1, 20), D(2026, 1, 30), D(2026, 2, 8)),
        ("CL=F", D(2026, 2, 15), D(2026, 2, 20), D(2026, 2, 25)),
        ("SC", D(2026, 4, 1), D(2026, 4, 15), D(2026, 4, 20)),
    )


@pytest.fixture(scope="module")
def panels():
    return simulated.keyed(simulated.planted_panels(end="2020-12-31"), reconcile.PANELS)


def test_the_nearest_date_is_signed_from_the_break_and_a_tie_takes_the_earlier():
    assert break_compare.nearest(D(2026, 3, 10), EVENTS) == (D(2026, 3, 2), 8)
    assert break_compare.nearest(D(2026, 2, 20), EVENTS) == (D(2026, 2, 28), -8)
    assert break_compare.nearest(D(2026, 3, 15), (D(2026, 3, 10), D(2026, 3, 20))) == (
        D(2026, 3, 10),
        5,
    )


def test_a_roll_window_includes_both_of_its_ends_and_any_series_counts():
    windows = break_compare.roll_windows(planted_rolls())
    got = break_compare.in_window(
        [D(2026, 1, 19), D(2026, 1, 20), D(2026, 2, 8), D(2026, 2, 9), D(2026, 2, 25)],
        windows,
    )
    assert got == [False, True, True, False, True]


def test_the_window_share_is_counted_over_the_cells_own_rows():
    windows = break_compare.roll_windows(planted_rolls())
    days = [D(2026, 1, 19) + dt.timedelta(days=i) for i in range(10)]  # 19 Jan..28 Jan
    assert break_compare.window_share(days, windows) == pytest.approx(9 / 10)


def test_the_detected_breaks_are_the_bai_perron_rows_and_the_headline_gregory_hansen_ones():
    t12 = pl.DataFrame([bp_row(D(2026, 3, 9), D(2026, 2, 1), D(2026, 4, 1))])
    t11 = pl.DataFrame(
        [
            gh_row("C", D(2019, 7, 5), D(2020, 3, 2)),
            gh_row("CT", D(2021, 1, 4), D(2022, 3, 7), headline=False),
        ]
    )
    got = break_compare.detected(t11, t12)
    assert got["method"].to_list() == ["Bai-Perron", "Gregory-Hansen", "Gregory-Hansen"]
    gh = got.filter(pl.col("method") == "Gregory-Hansen")
    assert gh["spec"].to_list() == ["C ADF*", "C Zt*"]
    assert gh["break_date"].to_list() == [D(2019, 7, 5), D(2020, 3, 2)]
    assert gh["ci_lo_date"].null_count() == 2
    assert gh["trim"].null_count() == 2


def no_headline_gh():
    """A Gregory-Hansen table with no headline row, so that none is compared."""
    return pl.DataFrame([gh_row("C", D(2019, 7, 5), D(2020, 3, 2), headline=False)])


def build(t12_rows, gh_rows, windows, panels):
    return break_compare.build(
        pl.DataFrame(gh_rows) if gh_rows else no_headline_gh(),
        pl.DataFrame(t12_rows),
        windows,
        panels,
        events=EVENTS,
    )


def test_a_break_is_measured_from_the_nearest_event_and_the_nearest_roll(panels):
    row = bp_row(D(2026, 3, 10), D(2026, 2, 1), D(2026, 4, 1))
    got = build([row], [], planted_rolls(), panels).row(0, named=True)
    assert got["chronology_date"] == D(2026, 3, 2)
    assert got["chronology_days"] == 8
    assert got["near_event"] is True
    assert got["ci_holds_event"] is True
    assert got["roll_date"] == D(2026, 2, 20)
    assert got["roll_series"] == "CL=F"
    assert got["roll_days"] == 18
    assert got["in_roll_window"] is False


def test_a_break_outside_the_near_distance_is_not_a_match_though_its_distance_is_shown(
    panels,
):
    edge = EVENTS[0] - dt.timedelta(days=break_compare.NEAR_DAYS)
    rows = [
        bp_row(edge, D(2025, 1, 1), D(2026, 12, 1)),
        bp_row(edge - dt.timedelta(days=1), D(2025, 1, 1), D(2026, 12, 1), rank=2),
        bp_row(D(2019, 8, 1), D(2019, 6, 5), D(2019, 9, 27), rank=3),
    ]
    got = build(rows, [], planted_rolls(), panels)
    assert got["near_event"].to_list() == [True, False, False]
    old = got.row(2, named=True)
    assert old["chronology_date"] == EVENTS[0]
    assert old["chronology_days"] < -break_compare.NEAR_DAYS
    assert old["ci_holds_event"] is False


def test_the_interval_holds_the_event_only_when_the_event_lies_inside_it(panels):
    inside = bp_row(D(2026, 3, 10), D(2026, 3, 2), D(2026, 4, 1))
    outside = bp_row(D(2026, 3, 10), D(2026, 3, 3), D(2026, 4, 1), rank=2)
    got = build([inside, outside], [], planted_rolls(), panels)
    assert got["ci_holds_event"].to_list() == [True, False]


def test_a_gregory_hansen_row_has_no_interval_to_hold_an_event(panels):
    gh = [gh_row("C", D(2026, 3, 2), D(2020, 3, 2))]
    got = build(
        [bp_row(D(2026, 3, 10), D(2026, 2, 1), D(2026, 4, 1))],
        gh,
        planted_rolls(),
        panels,
    ).filter(pl.col("method") == "Gregory-Hansen")
    assert got["chronology_days"].to_list()[0] == 0
    assert got["ci_holds_event"].null_count() == 2


def test_the_base_rate_is_that_of_the_rows_of_the_breaks_own_cell(panels):
    """The windows overlap the panel, so the share is not zero by construction, and only
    the cell's complete rows are counted: an incomplete row is not a row of the cell."""
    early = rolls(("BZ=F", D(2019, 1, 1), D(2019, 2, 1), D(2019, 3, 31)))
    windows = break_compare.roll_windows(early)
    weekly = bp_row(D(2020, 6, 1), D(2020, 5, 1), D(2020, 7, 1), frequency=WEEKLY)
    daily = bp_row(D(2020, 6, 1), D(2020, 5, 1), D(2020, 7, 1))
    got = build([daily, weekly], [], early, panels)
    shares = []
    for r in got.iter_rows(named=True):
        rows = panels[r["frequency"], PRESERVED].filter(pl.col("complete"))
        rows = rows.filter(pl.col("date") <= CUTOFF)["date"].to_list()
        want = sum(break_compare.in_window(rows, windows)) / len(rows)
        assert 0 < want < 1
        assert r["window_share"] == pytest.approx(want)
        shares.append(r["window_share"])
    assert shares[0] != shares[1]


def test_the_flags_of_the_bai_perron_row_are_carried_through(panels):
    rows = [
        bp_row(D(2026, 3, 10), D(2026, 2, 1), D(2026, 4, 1), edge=True),
        bp_row(D(2026, 3, 11), D(2026, 2, 1), D(2026, 4, 1), clipped=True, rank=2),
    ]
    got = build(rows, [], planted_rolls(), panels)
    assert got["at_range_edge"].to_list() == [True, False]
    assert got["ci_clipped"].to_list() == [False, True]


def test_every_detected_break_has_a_row(panels):
    rows = [
        bp_row(D(2026, 3, 10), D(2026, 2, 1), D(2026, 4, 1), rank=i) for i in (1, 2)
    ]
    gh = [
        gh_row("C", D(2019, 7, 5), D(2020, 3, 2)),
        gh_row("CS", D(2021, 1, 4), D(2022, 3, 7)),
    ]
    assert build(rows, gh, planted_rolls(), panels).height == 2 + 4


def scalar_table(panels):
    rows = [
        bp_row(D(2026, 3, 10), D(2026, 2, 1), D(2026, 4, 1)),
        bp_row(D(2026, 1, 8), D(2025, 12, 1), D(2026, 2, 1), rank=2, edge=True),
        bp_row(D(2019, 8, 1), D(2019, 6, 5), D(2019, 9, 27), rank=3),
        bp_row(D(2026, 4, 9), D(2026, 3, 1), D(2026, 5, 1), rank=4, clipped=True),
        bp_row(D(2020, 6, 1), D(2020, 5, 1), D(2020, 7, 1), rank=5, frequency=WEEKLY),
    ]
    gh = [gh_row("C", D(2026, 3, 1), D(2020, 3, 2))]
    return build(rows, gh, planted_rolls(), panels)


def test_every_documented_scalar_key_is_published_and_no_other(panels):
    got = break_compare.scalars(scalar_table(panels))
    want = {
        "bc_near_days",
        "bc_rows",
        "bc_bp_rows",
        "bc_gh_rows",
        "bc_bp_near_event",
        "bc_gh_near_event",
        "bc_bp_in_roll_window",
        "bc_gh_in_roll_window",
        "bc_bp_ci_holds_event",
        "bc_window_share_daily",
        "bc_window_share_weekly",
        "bc_bp_before_n",
        "bc_bp_before_min",
        "bc_bp_before_max",
        "bc_bp_after_n",
        "bc_bp_after_min",
        "bc_bp_after_max",
    }
    assert set(got) == want


def test_the_scalars_are_counted_from_the_rows_by_hand(panels):
    table = scalar_table(panels)
    got = break_compare.scalars(table)
    rows = list(table.iter_rows(named=True))
    bp = [r for r in rows if r["method"] == "Bai-Perron"]
    gh = [r for r in rows if r["method"] == "Gregory-Hansen"]
    assert got["bc_near_days"] == break_compare.NEAR_DAYS
    assert (got["bc_rows"], got["bc_bp_rows"], got["bc_gh_rows"]) == (7, 5, 2)
    assert got["bc_bp_near_event"] == sum(
        abs(r["chronology_days"]) <= break_compare.NEAR_DAYS for r in bp
    )
    assert got["bc_gh_near_event"] == sum(
        abs(r["chronology_days"]) <= break_compare.NEAR_DAYS for r in gh
    )
    assert got["bc_bp_in_roll_window"] == sum(r["in_roll_window"] for r in bp)
    assert got["bc_gh_in_roll_window"] == sum(r["in_roll_window"] for r in gh)
    held = [
        r
        for r in bp
        if r["ci_holds_event"] and not r["at_range_edge"] and not r["ci_clipped"]
    ]
    assert got["bc_bp_ci_holds_event"] == len(held) == 1


def test_the_near_breaks_are_split_by_whether_they_precede_2_march_and_not_the_nearest_event(
    panels,
):
    """Of the three Bai-Perron breaks near an event, 8 January is 53 days before 2 March (and 51 before
    its nearest event, 28 February), 10 March is 8 days after and 9 April 38 days after (and 1 day
    after its nearest event, 8 April, which a split at the nearest event would call one of the two
    on or after it as well). A break on 2 March itself counts as after."""
    got = break_compare.scalars(scalar_table(panels))
    assert (
        got["bc_bp_before_n"],
        got["bc_bp_before_min"],
        got["bc_bp_before_max"],
    ) == (
        1,
        53,
        53,
    )
    assert (got["bc_bp_after_n"], got["bc_bp_after_min"], got["bc_bp_after_max"]) == (
        2,
        8,
        38,
    )
    assert got["bc_bp_before_n"] + got["bc_bp_after_n"] == got["bc_bp_near_event"]


def test_a_side_with_no_near_break_has_a_count_of_zero_and_no_distances(panels):
    rows = [
        bp_row(D(2026, 3, 10), D(2026, 2, 1), D(2026, 4, 1)),
        bp_row(D(2020, 6, 1), D(2020, 5, 1), D(2020, 7, 1), rank=2, frequency=WEEKLY),
    ]
    gh = [gh_row("C", D(2019, 7, 5), D(2020, 3, 2))]
    got = break_compare.scalars(build(rows, gh, planted_rolls(), panels))
    assert got["bc_bp_before_n"] == 0
    assert "bc_bp_before_min" not in got and "bc_bp_before_max" not in got
    assert got["bc_bp_after_n"] == 1


def test_the_event_dates_are_the_chronologys_and_include_the_closure():
    dates = [D.fromisoformat(d) for d in chronology.candidate_dates()]
    assert CLOSURE in dates
    assert break_compare.event_dates() == tuple(sorted(dates))


def test_the_stage_follows_the_stage_that_writes_the_breaks_it_reads():
    names = list(STAGES)
    assert names.index("break_compare") == names.index("breaks") + 1


def test_the_figure_draws_a_band_for_each_break_of_the_headline_cell(panels):
    frame = panels[DAILY, PRESERVED].filter(pl.col("complete"))
    found = pl.DataFrame(
        [
            bp_row(D(2020, 3, 10), D(2020, 2, 1), D(2020, 4, 1)),
            bp_row(D(2020, 6, 10), D(2020, 5, 1), D(2020, 7, 1), rank=2),
            bp_row(D(2020, 6, 10), D(2020, 5, 1), D(2020, 7, 1), trim=0.15),
        ]
    )
    fig = break_compare.figure_spread(frame, found, planted_rolls(), EVENTS)
    plt.close(fig)
    ax = fig.axes[0]
    assert len(ax.patches) == 2
    lines = [line for line in ax.lines if len(line.get_xdata()) > 100]
    assert len(lines) == 1
    assert len(lines[0].get_xdata()) == frame.height


def test_a_regime_mean_is_over_the_rows_from_its_break_date_to_the_next():
    """A break date is the first row of the new regime, so the row on that date belongs to
    the regime it opens: an off-by-one here would draw the mean of the wrong rows."""
    days = [D(2020, 1, 1) + dt.timedelta(days=i) for i in range(10)]
    y = np.array([0, 0, 0, 0, 5, 5, 5, 9, 9, 9], dtype=float)
    got = break_compare.segment_means(days, y, [days[4], days[7]])
    assert got == [
        (days[0], days[3], 0.0),
        (days[4], days[6], 5.0),
        (days[7], days[9], 9.0),
    ]
    assert break_compare.segment_means(days, y, []) == [(days[0], days[9], y.mean())]


def test_the_whole_sample_panel_runs_flush_and_its_closure_label_stays_inside(panels):
    """The upper panel is drawn from the first to the last observation, with no padding at either end,
    and the label of the closure is to the left of its line, where there is room, so it does not run
    past the right edge. The lower panel keeps the last days only."""
    import matplotlib.dates as mdates

    frame = panels[DAILY, PRESERVED].filter(pl.col("complete"))
    # Spread over the length of the real sample, from its start to the data cutoff, so that the events,
    # the roll dates and the closure of 2026, which are drawn as lines, lie inside the range of the data
    # and the closure is as near to the right edge as it is in the real figure.
    start, end = D.fromisoformat(config.START), D.fromisoformat(config.CUTOFF)
    step = (end - start).days / (frame.height - 1)
    frame = frame.with_columns(
        pl.Series(
            "date",
            [start + dt.timedelta(days=int(i * step)) for i in range(frame.height)],
        )
    )
    found = pl.DataFrame([bp_row(D(2025, 3, 10), D(2025, 2, 1), D(2025, 4, 1))])
    fig = break_compare.figure_spread(frame, found, planted_rolls(), EVENTS)
    fig.canvas.draw()
    full = fig.axes[0]
    dates = frame["date"].to_list()
    assert full.get_xlim()[0] == pytest.approx(mdates.date2num(dates[0]))
    assert full.get_xlim()[1] == pytest.approx(mdates.date2num(dates[-1]))
    closure = [t for t in full.texts if t.get_text() == "2 Mar 2026"]
    assert len(closure) == 1
    assert closure[0].get_window_extent().x1 <= full.get_window_extent().x1
    plt.close(fig)


def test_the_closure_label_of_the_whole_sample_panel_clears_the_break_markers_along_the_top(
    panels,
):
    """The breaks of the 15 and 10 per cent searches are markers along the top of the upper panel, and
    the label of the closure, drawn to the left of its line, must not sit on any of them."""
    frame = panels[DAILY, PRESERVED].filter(pl.col("complete"))
    start, end = D.fromisoformat(config.START), D.fromisoformat(config.CUTOFF)
    step = (end - start).days / (frame.height - 1)
    frame = frame.with_columns(
        pl.Series(
            "date",
            [start + dt.timedelta(days=int(i * step)) for i in range(frame.height)],
        )
    )
    found = pl.DataFrame(
        [
            bp_row(D(2025, 11, 20), D(2025, 11, 1), D(2025, 12, 1), trim=0.10),
            bp_row(D(2025, 6, 20), D(2025, 6, 1), D(2025, 7, 1), trim=0.15),
            bp_row(D(2025, 12, 20), D(2025, 12, 1), D(2026, 1, 1), trim=0.15),
        ]
    )
    fig = break_compare.figure_spread(frame, found, planted_rolls(), EVENTS)
    fig.canvas.draw()
    full = fig.axes[0]
    label = next(
        t for t in full.texts if t.get_text() == "2 Mar 2026"
    ).get_window_extent()
    marks = [line for line in full.lines if line.get_marker() in ("v", "D")]
    assert marks
    for line in marks:
        half = line.get_markersize() * fig.dpi / 72 / 2
        for x, y in zip(line.get_xdata(), line.get_ydata(), strict=True):
            px, py = line.get_transform().transform((mdates_num(x), y))
            assert (
                px + half < label.x0
                or px - half > label.x1
                or py + half < label.y0
                or py - half > label.y1
            )
    plt.close(fig)


def mdates_num(day):
    import matplotlib.dates as mdates

    return mdates.date2num(day)
