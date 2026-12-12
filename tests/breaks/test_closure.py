"""Tests for the shift at the closure and the calibration of the break search (src.breaks.closure), THS-44 audit follow-up.

No test reads `data/processed/` or the committed tables: the panels are synthetic and the
Bai-Perron table is a small frame made here. The synthetic system holds the pre-war relation and, from 2 March
2026, has Brent 8 higher than it gives, so a shift of that size and date is planted. They pin what the stage
adds: that the rows from 2 March are the post rows and the rest the baseline, that each row of T26 is the
method on the spread built by hand and carries the reference simulated for its own window, that the placebo
and the two sub-windows are what they say, that the calibration keeps the breaks of the pre-war structure
and drops those at the closure, that the level planted and the noise levels are the observed ones, that the
results do not depend on the number of workers, and that each number the thesis quotes means what its key says.
"""

from __future__ import annotations

import datetime as dt
import itertools

import numpy as np
import polars as pl
import pytest

import config
from core_lib import mean_shift
from src.breaks import breaks, closure
from src.cointegration import reconcile
from src.common import spread
from src.run_all import STAGES
from tests import simulated
from tests.simulated import planted_panels, shifted_system

CLOSURE = dt.date.fromisoformat(config.BREAK)
CEASEFIRE = dt.date(2026, 4, 8)
LONG_END = "2026-10-15"
DAILY, WEEKLY = reconcile.DAILY, reconcile.WEEKLY
PRESERVED, TRIMMED = reconcile.PRESERVED, reconcile.TRIMMED
PLANTED = 8.0
REPS = 60


def closure_shift(rng, size):
    days = simulated.weekdays(config.START, LONG_END)
    return shifted_system(rng, size, days.index(CLOSURE), level=PLANTED)


@pytest.fixture(scope="module")
def panels() -> dict:
    raw = planted_panels(end=LONG_END, make=closure_shift)
    return simulated.keyed(raw, reconcile.PANELS)


def t12_for(panels, *dates_by_freq):
    """A Bai-Perron table whose headline 5 per cent cells hold the given break dates."""
    rows = []
    for frequency, dates in zip((DAILY, WEEKLY), dates_by_freq, strict=True):
        for d in dates:
            rows.append(
                {
                    "frequency": frequency,
                    "calendar": PRESERVED,
                    "currency": "USD",
                    "trim": 0.05,
                    "break_date": d,
                }
            )
    return pl.DataFrame(
        rows,
        schema={
            "frequency": pl.String,
            "calendar": pl.String,
            "currency": pl.String,
            "trim": pl.Float64,
            "break_date": pl.Date,
        },
    )


def frame_of(panels, frequency, calendar=PRESERVED):
    return breaks.window_rows(panels, frequency, calendar)


def spread_by_hand(panels, frequency, calendar, currency):
    """The spread built here from `src.common.spread`, and the row of the closure found by date."""
    frame = frame_of(panels, frequency, calendar)
    col = closure.SHANGHAI[currency]
    y = spread.values(frame, col, spread.fit(frame, col))
    return frame, y, int((frame["date"] < CLOSURE).sum())


def by_hand(panels, frequency, calendar, currency, baseline, lags):
    """`mean_shift.shift_at` on the spread built here, the closure row found by date."""
    _, y, split = spread_by_hand(panels, frequency, calendar, currency)
    return mean_shift.shift_at(y, split, baseline, lags)


def structure_t12(panels):
    return t12_for(panels, [dt.date(2021, 3, 1)], [dt.date(2021, 3, 1)])


@pytest.fixture(scope="module")
def t26(panels) -> pl.DataFrame:
    return closure.shift_table(panels, structure_t12(panels), CEASEFIRE, reps=REPS)


def window(t26, name=closure.WINDOW):
    return t26.filter(pl.col("window") == name)


def test_t26_has_a_row_for_each_cell_window_baseline_and_lag_choice(t26):
    assert t26.height == 2 * 2 * 2 * (3 * 2 + 2)
    assert set(t26["frequency"]) == {DAILY, WEEKLY}
    assert set(t26["calendar"]) == {PRESERVED, TRIMMED}
    assert set(t26["currency"]) == {"USD", "CNY"}
    assert set(t26["window"]) == {closure.WINDOW, *closure.SUB_WINDOWS}
    assert t26.group_by("frequency", "calendar", "currency").len()[
        "len"
    ].unique().to_list() == [8]
    assert window(t26).group_by("frequency", "calendar", "currency").len()[
        "len"
    ].unique().to_list() == [6]


def test_a_row_of_t26_is_the_method_on_the_spread_built_by_hand(panels, t26):
    for r in window(t26).iter_rows(named=True):
        want = by_hand(
            panels,
            r["frequency"],
            r["calendar"],
            r["currency"],
            r["baseline_rows"],
            r["lags"],
        )
        assert r["shift"] == pytest.approx(want["shift"])
        assert r["se"] == pytest.approx(want["se"])
        assert r["z"] == pytest.approx(want["z"])
        assert r["p_normal"] == pytest.approx(want["p_normal"])
        assert r["n_post"] == want["n_post"]


def test_the_post_rows_are_those_from_the_closure_date_and_the_baseline_those_before(
    t26, panels
):
    for frequency in (DAILY, WEEKLY):
        frame = frame_of(panels, frequency)
        post = int((frame["date"] >= CLOSURE).sum())
        before = int((frame["date"] < CLOSURE).sum())
        part = window(t26).filter(
            (pl.col("frequency") == frequency)
            & (pl.col("calendar") == PRESERVED)
            & (pl.col("currency") == "USD")
        )
        assert part["n_post"].unique().to_list() == [post]
        sizes = dict(zip(part["baseline"], part["n_base"], strict=True))
        assert sizes[closure.ALL_ROWS] == before
        assert [sizes[k] for k in sizes if k != closure.ALL_ROWS] == sorted(
            [min(b, before) for b in closure.BASELINES[frequency] if b is not None]
        )


def test_a_shift_planted_at_the_closure_is_found_in_every_cell(t26):
    part = window(t26).filter(pl.col("baseline") != closure.ALL_ROWS)
    assert (part["shift"] > PLANTED / 2).all()
    assert (part["z"] > 4).all()
    assert (part["p_sim"] < 0.05).all()


def test_the_lag_choices_scale_with_the_frequency(t26):
    for frequency, want in ((DAILY, {20, 60}), (WEEKLY, {4, 12})):
        got = window(t26).filter(pl.col("frequency") == frequency)["lags"]
        assert set(got) == want


def test_the_baseline_labels_say_how_many_rows(t26):
    labels = set(window(t26).filter(pl.col("frequency") == DAILY)["baseline"])
    assert labels == {"last 250 rows", "last 500 rows", closure.ALL_ROWS}


def test_a_row_carries_the_reference_simulated_for_its_own_window(panels, t26):
    """The seed of a reference is `[SEED, 26, cell, reading]`, the positions of the cell in the grid of
    frequency, calendar and currency and of the reading among the cell's readings."""
    row = (
        window(t26)
        .filter(
            (pl.col("frequency") == WEEKLY)
            & (pl.col("calendar") == PRESERVED)
            & (pl.col("currency") == "USD")
            & (pl.col("baseline") == "last 50 rows")
            & (pl.col("lags") == 12)
        )
        .row(0, named=True)
    )
    c = closure.cell_inputs(panels, structure_t12(panels), WEEKLY, PRESERVED, "USD")
    split, y = c["split"], c["y"]
    grid = itertools.product(closure.FREQUENCIES, closure.CALENDARS, closure.SHANGHAI)
    cell = list(grid).index((WEEKLY, PRESERVED, "USD"))
    reading = closure.readings(WEEKLY).index((closure.WINDOW, 50, 12))
    null = mean_shift.null_z(
        phi=c["phi"],
        variance=c["variance"],
        scale=float(y[split:].std(ddof=1) / c["pre_sd"]),
        n_base=50,
        n_post=len(y) - split,
        lags=12,
        reps=REPS,
        seed=[config.SEED, 26, cell, reading],
        base_mean=c["mean_path"][-50:],
    )
    assert row["crit_05"] == pytest.approx(mean_shift.critical_value(null))
    assert row["p_sim"] == pytest.approx(mean_shift.calibrated_p(row["z"], null))
    assert row["size_normal"] == pytest.approx(
        np.mean(np.abs(null) > closure.NORMAL_CRITICAL)
    )
    assert row["null_reps"] == REPS


def test_the_all_rows_reference_has_the_regimes_of_the_structure_in_its_baseline(
    panels,
):
    """Over a recent baseline inside one regime a constant mean cancels in the z, so only the reference for
    every pre-war row can tell whether the regimes were put in: it must be the one simulated around the
    structure's mean path, and not the one around a constant."""
    c = closure.cell_inputs(panels, structure_t12(panels), WEEKLY, PRESERVED, "USD")
    split, y = c["split"], c["y"]
    assert len(set(np.round(c["mean_path"], 6))) > 1
    seed = [config.SEED, 26, 0, 0]
    row = closure.reading(c, closure.WINDOW, None, 4, 0, 400, seed)
    kw = {
        "phi": c["phi"],
        "variance": c["variance"],
        "scale": float(y[split:].std(ddof=1) / c["pre_sd"]),
        "n_base": split,
        "n_post": len(y) - split,
        "lags": 4,
        "reps": 400,
        "seed": seed,
    }
    with_regimes = mean_shift.null_z(base_mean=c["mean_path"], **kw)
    without = mean_shift.null_z(**kw)
    assert row["n_base"] == split
    assert row["crit_05"] == pytest.approx(mean_shift.critical_value(with_regimes))
    assert mean_shift.critical_value(with_regimes) != pytest.approx(
        mean_shift.critical_value(without), rel=1e-6
    )
    assert row["placebo_n"] is None and row["placebo_share_z"] is None


def test_the_placebo_is_the_same_statistic_at_every_pre_war_date(panels, t26):
    row = (
        window(t26)
        .filter(
            (pl.col("frequency") == WEEKLY)
            & (pl.col("calendar") == PRESERVED)
            & (pl.col("currency") == "USD")
            & (pl.col("baseline") == "last 50 rows")
            & (pl.col("lags") == 12)
        )
        .row(0, named=True)
    )
    _, y, split = spread_by_hand(panels, WEEKLY, PRESERVED, "USD")
    shift, z = mean_shift.placebo_shifts(y[:split], 50, row["n_post"], 12)
    assert row["placebo_n"] == len(z) == split - 50 - row["n_post"] + 1
    assert row["placebo_share_z"] == pytest.approx(np.mean(z >= row["z"]))
    assert row["placebo_share_shift"] == pytest.approx(np.mean(shift >= row["shift"]))
    assert row["placebo_share_z"] < 0.05


def noisy_cell(panels, shift=0.3):
    """The weekly dollar day-kept cell with its spread replaced by white noise and a small shift from the
    closure, so that some pseudo-closure dates have a z as large as the real one and some do not."""
    c = closure.cell_inputs(panels, structure_t12(panels), WEEKLY, PRESERVED, "USD")
    y = np.random.default_rng(21).normal(size=len(c["y"]))
    y[c["split"] :] += shift
    return {**c, "y": y}


def test_the_placebo_reports_its_largest_shift_and_the_first_and_last_date_as_large_as_the_real_z(
    panels,
):
    c = noisy_cell(panels)
    row = closure.reading(c, closure.WINDOW, 50, 4, 0, 50, [config.SEED, 26, 0, 0])
    shift, z = mean_shift.placebo_shifts(c["y"][: c["split"]], 50, row["n_post"], 4)
    dates = c["frame"]["date"].to_list()
    as_large = [dates[50 + i] for i in range(len(z)) if z[i] >= row["z"]]
    assert 0 < len(as_large) < len(z)
    assert row["placebo_max_shift"] == pytest.approx(shift.max())
    assert row["placebo_first"] == min(as_large)
    assert row["placebo_last"] == max(as_large)
    assert row["placebo_first"] < row["placebo_last"]
    assert row["placebo_share_z"] == pytest.approx(len(as_large) / len(z))


def test_the_first_and_last_placebo_dates_exist_exactly_when_some_pseudo_closure_is_as_large(
    t26,
):
    """In the planted system the weekly 12-lag headline row has one such date (a long bandwidth can make the
    z of a small shift large) and no other row has any; the largest placebo shift stays below the planted one."""
    head = window(t26).filter(pl.col("placebo_n").is_not_null())
    some = head["placebo_share_z"] > 0
    assert some.sum() >= 1 and (~some).sum() >= 1
    assert (head["placebo_first"].is_not_null() == some).all()
    assert (head["placebo_last"].is_not_null() == some).all()
    assert (
        head.filter(some)["placebo_first"] <= head.filter(some)["placebo_last"]
    ).all()
    assert (head["placebo_max_shift"] < head["shift"]).all()


def test_the_placebo_is_given_only_for_the_recent_baselines_and_the_whole_window(t26):
    gave = t26.filter(pl.col("placebo_n").is_not_null())
    assert set(gave["window"]) == {closure.WINDOW}
    assert closure.ALL_ROWS not in set(gave["baseline"])
    assert t26.filter(pl.col("window") != closure.WINDOW)["placebo_n"].is_null().all()


def test_the_two_sub_windows_are_the_rows_before_and_after_the_ceasefire(panels, t26):
    for frequency in (DAILY, WEEKLY):
        frame, y, split = spread_by_hand(panels, frequency, PRESERVED, "USD")
        cease = int((frame["date"] < CEASEFIRE).sum())
        head = closure.HEAD_BASELINE[frequency]
        lags = closure.SUB_LAGS[frequency]
        early = mean_shift.shift_at(y, split, head, lags, stop=cease)
        late = mean_shift.shift_at(np.delete(y, slice(split, cease)), split, head, lags)
        part = t26.filter(
            (pl.col("frequency") == frequency)
            & (pl.col("calendar") == PRESERVED)
            & (pl.col("currency") == "USD")
            & (pl.col("lags") == lags)
        )
        got = {r["window"]: r for r in part.iter_rows(named=True)}
        assert got[closure.SUB_WINDOWS[0]]["shift"] == pytest.approx(early["shift"])
        assert got[closure.SUB_WINDOWS[0]]["n_post"] == cease - split
        assert got[closure.SUB_WINDOWS[1]]["shift"] == pytest.approx(late["shift"])
        assert got[closure.SUB_WINDOWS[1]]["n_post"] == len(y) - cease


def test_the_structure_keeps_the_breaks_far_before_the_closure_and_drops_those_near_it(
    panels,
):
    far = dt.date(2021, 3, 1)
    near = CLOSURE - dt.timedelta(days=closure.STRUCTURE_GAP_DAYS - 10)
    t12 = t12_for(panels, [far, near], [far, near])
    frame = frame_of(panels, DAILY)
    y = spread.values(frame, "sc_usd", spread.fit(frame, "sc_usd"))
    got = closure.structure(frame, y, t12, DAILY)
    split = int((frame["date"] < CLOSURE).sum())
    cut = int((frame["date"] < far).sum())
    assert got["split"] == split
    assert len(got["mean_path"]) == split
    assert got["mean_path"][0] == pytest.approx(y[:cut].mean())
    assert got["mean_path"][-1] == pytest.approx(y[cut:split].mean())
    assert got["resid"] == pytest.approx(y[:split] - got["mean_path"])


def test_the_structure_without_breaks_is_one_regime(panels):
    frame = frame_of(panels, WEEKLY)
    y = spread.values(frame, "sc_usd", spread.fit(frame, "sc_usd"))
    got = closure.structure(frame, y, t12_for(panels, [], []), WEEKLY)
    assert np.allclose(got["mean_path"], y[: got["split"]].mean())


def test_the_structure_of_a_cell_uses_the_breaks_of_that_cell(panels):
    """A cell other than the headline one has none in this table, so it is one regime."""
    t12 = structure_t12(panels)
    frame = frame_of(panels, WEEKLY, TRIMMED)
    y = spread.values(frame, "sc_cny", spread.fit(frame, "sc_cny"))
    got = closure.structure(frame, y, t12, WEEKLY, TRIMMED, "CNY")
    assert np.allclose(got["mean_path"], y[: got["split"]].mean())


def calibrate(panels, **over):
    kw = {"reps": 6, "workers": 1, "frequencies": (WEEKLY,)} | over
    return closure.calibration_table(panels, structure_t12(panels), **kw)


@pytest.fixture(scope="module")
def t27(panels):
    return calibrate(panels, reps=30)


def test_t27_has_the_six_scenarios_for_each_frequency(panels):
    got = calibrate(panels, frequencies=(DAILY, WEEKLY), reps=2)
    assert got.height == 12
    assert got["scenario"].to_list() == list(closure.SCENARIOS) * 2
    assert got["reps"].unique().to_list() == [2]


def test_the_planted_level_and_noise_levels_are_the_observed_ones(panels, t27):
    _, y, split = spread_by_hand(panels, WEEKLY, PRESERVED, "USD")
    c = closure.cell_inputs(panels, structure_t12(panels), WEEKLY, PRESERVED, "USD")
    moved = y[split:].mean() - c["mean_path"][-1]
    by = {r["scenario"]: r for r in t27.iter_rows(named=True)}
    for name in ("no shift", "no shift, noisier", "no shift, noisier (total)"):
        assert by[name]["shift"] == 0.0
    for name in ("shift", "shift, noisier", "shift, noisier (total)"):
        assert by[name]["shift"] == pytest.approx(moved)
    within = y[split:].std(ddof=1) / c["resid"].std(ddof=1)
    total = y[split:].std(ddof=1) / y[:split].std(ddof=1)
    assert by["no shift"]["scale"] == by["shift"]["scale"] == 1.0
    assert by["no shift, noisier"]["scale"] == pytest.approx(within)
    assert by["shift, noisier"]["scale"] == pytest.approx(within)
    assert by["no shift, noisier (total)"]["scale"] == pytest.approx(total)
    assert by["shift, noisier (total)"]["scale"] == pytest.approx(total)
    assert within != pytest.approx(total)


def test_a_planted_shift_is_found_near_the_closure_far_more_often_than_none(t27):
    by = {r["scenario"]: r for r in t27.iter_rows(named=True)}
    assert by["shift"]["near_share"] > 0.8
    assert by["no shift"]["near_share"] < by["shift"]["near_share"] - 0.4


def test_the_two_break_partition_has_the_planted_break_near_the_closure(t27):
    by = {r["scenario"]: r for r in t27.iter_rows(named=True)}
    assert by["shift"]["near_m2_share"] > 0.8
    assert 0.0 <= by["no shift"]["near_m2_share"] <= 1.0


def test_the_error_and_coverage_are_reported_only_where_a_shift_was_planted(t27):
    by = {r["scenario"]: r for r in t27.iter_rows(named=True)}
    for name in ("no shift", "no shift, noisier", "no shift, noisier (total)"):
        assert by[name]["median_abs_error"] is None and by[name]["holds_share"] is None
    for name in ("shift", "shift, noisier", "shift, noisier (total)"):
        assert by[name]["median_abs_error"] is not None


def test_the_ratio_interval_surrounds_the_ratio(t27):
    for r in t27.iter_rows(named=True):
        assert r["ratio_lo"] < r["post_sd"] / r["pre_war_sd"] < r["ratio_hi"]


def test_each_frequency_has_its_own_stream_for_the_ratio_bootstrap(panels):
    """The interval of the noise ratio of the weekly row is the one for the seed `[SEED, 27, 1]`, the daily
    one for `[SEED, 27, 0]`, and the two differ."""
    both = calibrate(panels, frequencies=(DAILY, WEEKLY), reps=2)
    by = {
        f: both.filter(pl.col("frequency") == f).row(0, named=True)
        for f in (DAILY, WEEKLY)
    }
    for fi, f in enumerate((DAILY, WEEKLY)):
        c = closure.calibration_inputs(
            panels, structure_t12(panels), f, [config.SEED, 27, fi]
        )
        assert by[f]["ratio_lo"] == pytest.approx(c["ratio_lo"])
        assert by[f]["ratio_hi"] == pytest.approx(c["ratio_hi"])
    assert by[DAILY]["ratio_lo"] != by[WEEKLY]["ratio_lo"]


def test_the_ratio_bootstrap_draws_are_the_pre_registered_number():
    assert closure.RATIO_REPS == config.N_BOOT
    assert closure.RATIO_BLOCK["Daily"] == config.BLOCK


def test_the_noise_is_the_one_fitted_to_the_pre_war_residuals(panels, t27):
    frame = frame_of(panels, WEEKLY)
    y = spread.values(frame, "sc_usd", spread.fit(frame, "sc_usd"))
    got = closure.structure(frame, y, structure_t12(panels), WEEKLY)
    phi, variance = mean_shift.fit_ar(got["resid"])
    row = t27.row(0, named=True)
    assert row["ar_order"] == len(phi)
    assert row["ar_sum"] == pytest.approx(phi.sum())
    assert row["innovation_variance"] == pytest.approx(variance)


def test_the_results_do_not_depend_on_the_number_of_workers(panels):
    one = calibrate(panels, reps=8, workers=1)
    two = calibrate(panels, reps=8, workers=2)
    assert one.equals(two)


def test_a_different_seed_base_gives_a_different_draw(panels):
    a = calibrate(panels, reps=40)
    b = calibrate(panels, reps=40, seed=config.SEED + 1)
    assert not a.equals(b)


@pytest.fixture(scope="module")
def full_t27(t27):
    """T27 for both frequencies, built from the weekly one, with every no-shift rate above zero.

    The likelihood ratios divide by those rates, which are far above zero in the data (T27 is 1,000
    replications) but can be exactly zero in thirty synthetic ones.
    """
    both = pl.concat([t27, t27.with_columns(pl.lit(DAILY).alias("frequency"))])
    return both.with_columns(
        pl.when(pl.col("scenario").str.starts_with("no shift"))
        .then(pl.col("near_share").clip(lower_bound=0.1))
        .otherwise(pl.col("near_share"))
        .alias("near_share")
    )


@pytest.fixture(scope="module")
def full_t26(t26):
    return t26


def test_the_scalars_are_the_documented_ones(full_t26, full_t27):
    got = closure.scalars(full_t26, full_t27)
    want = {"cl_reps", "cl_null_reps", "cl_window_days"}
    # one weekly row of the planted system has a pseudo-closure as large as the real z, so its dates exist
    want |= {"cl_placebo_first_weekly", "cl_placebo_last_weekly"}
    for tag in ("daily", "weekly"):
        want |= {
            f"cl_{k}_{tag}"
            for k in (
                "shift",
                "se",
                "z",
                "crit",
                "psim",
                "size",
                "placebo",
                "placebo_n",
                "placebo_max_shift",
                "shift_all",
                "z_all",
                "crit_all",
                "psim_all",
                "sig_recent",
                "sig_all",
                "cells",
                "ratio",
                "ratio_lo",
                "ratio_hi",
                "ratio_total",
                "holds",
                "error",
                "holds_noisy",
                "error_noisy",
                "lr",
                "lr_noisy",
                "lr_total",
                "sub_shift_early",
                "sub_z_early",
                "sub_psim_early",
                "sub_n_early",
                "sub_shift_late",
                "sub_z_late",
                "sub_psim_late",
                "sub_n_late",
            )
        }
        for label in closure.TAGS.values():
            want |= {f"cl_{k}_{label}_{tag}" for k in ("near", "near_se", "m2")}
    assert set(got) == want


def test_the_placebo_dates_are_published_only_when_some_pseudo_closure_is_as_large(
    full_t26, full_t27
):
    got = closure.scalars(full_t26, full_t27)
    row = (
        window(full_t26)
        .filter(
            (pl.col("frequency") == WEEKLY)
            & (pl.col("calendar") == PRESERVED)
            & (pl.col("currency") == "USD")
            & (pl.col("baseline") == "last 50 rows")
            & (pl.col("lags") == 12)
        )
        .row(0, named=True)
    )
    assert got["cl_placebo_first_weekly"] == row["placebo_first"].isoformat()
    assert got["cl_placebo_last_weekly"] == row["placebo_last"].isoformat()
    assert "cl_placebo_first_daily" not in got and "cl_placebo_last_daily" not in got
    head = (
        (pl.col("frequency") == DAILY)
        & (pl.col("calendar") == PRESERVED)
        & (pl.col("currency") == "USD")
        & (pl.col("window") == closure.WINDOW)
        & (pl.col("baseline") == "last 250 rows")
        & (pl.col("lags") == 60)
    )
    marked = full_t26.with_columns(
        pl.when(head)
        .then(pl.lit(dt.date(2020, 9, 10)))
        .otherwise(pl.col("placebo_first"))
        .alias("placebo_first"),
        pl.when(head)
        .then(pl.lit(dt.date(2020, 11, 24)))
        .otherwise(pl.col("placebo_last"))
        .alias("placebo_last"),
    )
    got = closure.scalars(marked, full_t27)
    assert got["cl_placebo_first_daily"] == "2020-09-10"
    assert got["cl_placebo_last_daily"] == "2020-11-24"


def test_the_t26_scalars_mean_what_their_keys_say(full_t26, full_t27):
    got = closure.scalars(full_t26, full_t27)

    def row(window, baseline, lags):
        return full_t26.filter(
            (pl.col("frequency") == WEEKLY)
            & (pl.col("calendar") == PRESERVED)
            & (pl.col("currency") == "USD")
            & (pl.col("window") == window)
            & (pl.col("baseline") == baseline)
            & (pl.col("lags") == lags)
        ).row(0, named=True)

    recent = row(closure.WINDOW, "last 50 rows", 12)
    every = row(closure.WINDOW, closure.ALL_ROWS, 12)
    assert got["cl_shift_weekly"] == pytest.approx(recent["shift"])
    assert got["cl_se_weekly"] == pytest.approx(recent["se"])
    assert got["cl_z_weekly"] == pytest.approx(recent["z"])
    assert got["cl_crit_weekly"] == pytest.approx(recent["crit_05"])
    assert got["cl_psim_weekly"] == pytest.approx(recent["p_sim"])
    assert got["cl_size_weekly"] == pytest.approx(recent["size_normal"])
    assert got["cl_placebo_weekly"] == pytest.approx(recent["placebo_share_z"])
    assert got["cl_placebo_n_weekly"] == recent["placebo_n"]
    assert got["cl_placebo_max_shift_weekly"] == pytest.approx(
        recent["placebo_max_shift"]
    )
    assert got["cl_shift_all_weekly"] == pytest.approx(every["shift"])
    assert got["cl_z_all_weekly"] == pytest.approx(every["z"])
    assert got["cl_crit_all_weekly"] == pytest.approx(every["crit_05"])
    assert got["cl_psim_all_weekly"] == pytest.approx(every["p_sim"])
    early = row(closure.SUB_WINDOWS[0], "last 50 rows", 1)
    late = row(closure.SUB_WINDOWS[1], "last 50 rows", 1)
    assert got["cl_sub_shift_early_weekly"] == pytest.approx(early["shift"])
    assert got["cl_sub_n_early_weekly"] == early["n_post"]
    assert got["cl_sub_z_late_weekly"] == pytest.approx(late["z"])
    assert got["cl_sub_psim_late_weekly"] == pytest.approx(late["p_sim"])
    assert got["cl_cells_weekly"] == 4
    cells = window(full_t26).filter(
        (pl.col("frequency") == WEEKLY) & (pl.col("lags") == 12)
    )
    for label, base in (("recent", "last 50 rows"), ("all", closure.ALL_ROWS)):
        part = cells.filter(pl.col("baseline") == base)
        assert got[f"cl_sig_{label}_weekly"] == (part["p_sim"] < 0.05).sum()
    assert got["cl_null_reps"] == REPS


def test_the_t27_scalars_mean_what_their_keys_say(full_t26, full_t27):
    got = closure.scalars(full_t26, full_t27)
    by = {
        r["scenario"]: r
        for r in full_t27.filter(pl.col("frequency") == WEEKLY).iter_rows(named=True)
    }
    assert got["cl_near_null_weekly"] == by["no shift"]["near_share"]
    assert got["cl_near_shift_noisy_weekly"] == by["shift, noisier"]["near_share"]
    assert (
        got["cl_near_se_null_total_weekly"]
        == by["no shift, noisier (total)"]["near_se"]
    )
    assert got["cl_m2_shift_weekly"] == by["shift"]["near_m2_share"]
    assert got["cl_holds_weekly"] == by["shift"]["holds_share"]
    assert got["cl_holds_noisy_weekly"] == by["shift, noisier"]["holds_share"]
    assert got["cl_error_noisy_weekly"] == by["shift, noisier"]["median_abs_error"]
    assert got["cl_ratio_weekly"] == by["no shift, noisier"]["scale"]
    assert got["cl_ratio_lo_weekly"] == by["no shift, noisier"]["ratio_lo"]
    assert got["cl_ratio_total_weekly"] == by["no shift, noisier (total)"]["scale"]
    assert got["cl_lr_weekly"] == pytest.approx(
        by["shift"]["near_share"] / by["no shift"]["near_share"]
    )
    assert got["cl_lr_noisy_weekly"] == pytest.approx(
        by["shift, noisier"]["near_share"] / by["no shift, noisier"]["near_share"]
    )
    assert got["cl_lr_total_weekly"] == pytest.approx(
        by["shift, noisier (total)"]["near_share"]
        / by["no shift, noisier (total)"]["near_share"]
    )
    assert got["cl_reps"] == 30
    assert got["cl_window_days"] == closure.NEAR_DAYS


def test_the_stage_follows_the_stage_that_writes_the_breaks_it_reads():
    names = list(STAGES)
    assert names.index("closure") > names.index("breaks") > names.index("panels")
    assert names.index("closure") > names.index("chronology")


def test_the_ceasefire_is_the_first_candidate_date_after_the_closure():
    got = closure.ceasefire_date()
    assert got > CLOSURE
    from src.description import chronology

    later = [
        d
        for d in map(dt.date.fromisoformat, chronology.candidate_dates())
        if d > CLOSURE
    ]
    assert got == min(later)


def test_the_noise_ratio_is_the_post_closure_sd_over_the_pre_war_residual_sd(
    panels, t27
):
    frame = frame_of(panels, WEEKLY)
    y = spread.values(frame, "sc_usd", spread.fit(frame, "sc_usd"))
    got = closure.structure(frame, y, structure_t12(panels), WEEKLY)
    want = y[got["split"] :].std(ddof=1) / got["resid"].std(ddof=1)
    by = {r["scenario"]: r for r in t27.iter_rows(named=True)}
    assert by["no shift, noisier"]["scale"] == pytest.approx(want)
    assert by["no shift, noisier"]["pre_war_sd"] == pytest.approx(
        got["resid"].std(ddof=1)
    )
    assert by["no shift, noisier"]["post_sd"] == pytest.approx(
        y[got["split"] :].std(ddof=1)
    )


def test_every_replication_of_every_scenario_and_frequency_has_its_own_seed():
    seeds = [
        tuple(s)
        for fi in range(2)
        for si in range(len(closure.SCENARIOS))
        for s in closure.replication_seeds(config.SEED, fi, si, 5)
    ]
    assert len(seeds) == len(set(seeds)) == 2 * len(closure.SCENARIOS) * 5
    assert all(s[0] == config.SEED for s in seeds)


def test_the_tables_hold_at_most_twelve_significant_digits_so_a_last_bit_does_not_show(
    t26, t27
):
    for table in (t26, t27):
        for column in table.columns:
            if table[column].dtype == pl.Float64:
                values = table[column].drop_nulls().to_list()
                assert all(float(f"{v:.12g}") == v for v in values), column


def test_stable_removes_a_difference_in_the_sixteenth_digit_and_keeps_a_real_one():
    a = pl.DataFrame({"x": [2.8224407400736595, 3.876375718318943e-10], "n": [1, 2]})
    b = pl.DataFrame({"x": [2.8224407400736590, 3.876375718318944e-10], "n": [1, 2]})
    assert not a.equals(b)
    assert closure.stable(a).equals(closure.stable(b))
    c = pl.DataFrame({"x": [2.8224407401, 3.876375718318943e-10], "n": [1, 2]})
    assert not closure.stable(a).equals(closure.stable(c))
    assert closure.stable(a)["n"].to_list() == [1, 2]
