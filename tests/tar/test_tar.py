"""Tests for the pre-war band threshold stage (src.tar.tar), THS-48.

No test reads `data/processed/` or the committed tables. The panels are synthetic with a
planted answer: Brent is a fixed combination of Shanghai and WTI plus a band process, so the pre-war
spread the stage builds is that band process and its threshold is known.
"""

from __future__ import annotations

import numpy as np
import polars as pl
import pytest

import config
from core_lib import threshold
from src.cointegration import prewar, reconcile
from src.tar import tar
from tests import simulated
from tests.simulated import planted_panels

BAND = 3.0
RHO = -0.4
END = "2023-06-30"
DAILY, WEEKLY = reconcile.DAILY, reconcile.WEEKLY
PRESERVED, TRIMMED = reconcile.PRESERVED, reconcile.TRIMMED


def banded(rng, size):
    """Shanghai and WTI independent random walks and Brent their mean plus a band process that
    reverts to the nearest edge of `[-BAND, BAND]`, so the pre-war spread is that process."""
    walks = np.cumsum(rng.normal(size=(size, 2)), axis=0)
    spread = np.zeros(size)
    for t in range(1, size):
        g = spread[t - 1]
        pull = RHO * (g - np.clip(g, -BAND, BAND))
        spread[t] = g + pull + rng.normal()
    brent = 0.5 * walks[:, 0] + 0.5 * walks[:, 1] + spread
    return np.column_stack([brent, walks[:, 0], walks[:, 1]])


@pytest.fixture(scope="module")
def panels() -> dict:
    raw = planted_panels(outlier=30.0, end=END, make=banded)
    return {
        key: frame.with_columns(
            (pl.col("sc_usd") * (7 + 0.5 * np.sin(np.arange(frame.height) / 40))).alias(
                "sc_cny"
            )
        )
        for key, frame in simulated.keyed(raw, reconcile.PANELS).items()
    }


@pytest.fixture(scope="module")
def points(panels) -> pl.DataFrame:
    return tar.build_points(panels)


def test_there_is_a_row_for_every_cell_and_delay(points):
    """Four daily cells (calendar by currency) at delays 1 to 10 and four weekly at 1 to 4."""
    daily = points.filter(pl.col("frequency") == DAILY)
    weekly = points.filter(pl.col("frequency") == WEEKLY)
    assert daily.height == 4 * 10 and weekly.height == 4 * 4
    assert sorted(daily["m"].unique().to_list()) == list(range(1, 11))
    assert sorted(weekly["m"].unique().to_list()) == [1, 2, 3, 4]


def test_the_headline_is_the_usd_cell_that_keeps_the_negative_day_at_delay_one(points):
    """Two cells and one delay are flagged: daily and weekly, USD, the negative day kept; the
    delay is 1, fixed before any result was seen."""
    head = points.filter(pl.col("headline_cell") & pl.col("headline_m"))
    assert head.height == 2
    assert set(head["frequency"]) == {DAILY, WEEKLY}
    assert set(head["calendar"]) == {PRESERVED} and set(head["currency"]) == {"USD"}
    assert set(head["m"]) == {1}


def test_the_dropped_day_cell_has_one_row_fewer_and_the_cny_spread_differs(points):
    one = points.filter((pl.col("frequency") == DAILY) & (pl.col("m") == 1))

    def cell(calendar, currency):
        return one.filter(
            (pl.col("calendar") == calendar) & (pl.col("currency") == currency)
        ).row(0, named=True)

    kept, dropped = cell(PRESERVED, "USD"), cell(TRIMMED, "USD")
    assert dropped["nobs"] == kept["nobs"] - 1
    assert cell(PRESERVED, "CNY")["lam"] != kept["lam"]


def test_a_planted_band_is_found_and_the_outside_reverts(points):
    """The spread reverts to the edge of [-3, 3] at a rate of -0.4: the daily headline estimate is
    within 1.5 of 3 and the outside rejects a unit root while the inside does not (the 5 per
    cent Dickey-Fuller value -2.86)."""
    row = points.filter(
        pl.col("headline_cell") & pl.col("headline_m") & (pl.col("frequency") == DAILY)
    ).row(0, named=True)
    assert abs(row["lam"] - BAND) < 1.5
    assert row["t_out"] < -2.86 < row["t_in"]
    assert row["rho_out"] < row["rho_in"] < 0.1


def test_the_threshold_is_also_reported_in_price_terms_and_as_a_width(points):
    """`lam_pct` is the threshold as a percentage of the cell's mean Brent price and `width` the
    band's width in dollars, twice the threshold."""
    for row in points.iter_rows(named=True):
        assert row["width"] == pytest.approx(2 * row["lam"])
        assert row["lam_pct"] == pytest.approx(100 * row["lam"] / row["mean_brent"])


def test_regime_counts_add_up_and_the_unrestricted_thresholds_are_ordered(points):
    for row in points.iter_rows(named=True):
        assert row["n_low"] + row["n_in"] + row["n_high"] == row["nobs"]
        assert row["lam1"] < row["lam2"]


def test_the_lag_is_the_akaike_choice_and_the_schwarz_one_is_beside_it(panels, points):
    """`k` and `k_bic` of the daily headline cell are what `select_lag` returns for its spread,
    within `KMAX`, and every delay of a cell uses the same lag count."""
    frame = prewar.window_rows(panels, DAILY, PRESERVED)
    chosen = threshold.select_lag(tar.cell_spread(frame, "USD"), tar.KMAX[DAILY])
    rows = points.filter(pl.col("headline_cell") & (pl.col("frequency") == DAILY))
    assert set(rows["k"]) == {chosen["aic"]} and set(rows["k_bic"]) == {chosen["bic"]}
    assert chosen["aic"] <= tar.KMAX[DAILY]


def test_the_unit_root_verdict_on_the_spread_is_reported_for_every_cell(points):
    """Fattouh's first step: the four tests of the pre-registered rule and its verdict."""
    assert set(points["ur_verdict"]) <= {"I(1)", "I(0)", "ambiguous"}
    for column in ("adf_p", "pp_p", "dfgls_p", "kpss_p"):
        assert points[column].is_between(0, 1).all()


def test_half_life_of_a_reverting_regime_is_in_periods():
    """A slope of -0.2 halves the gap in ln 0.5 / ln 0.8 periods; no reversion has none."""
    assert tar.half_life(-0.2) == pytest.approx(np.log(0.5) / np.log(0.8))
    assert tar.half_life(0.05) is None and tar.half_life(-1.2) is None


def test_a_specification_pinned_at_the_trimming_bound_is_flagged(points):
    """The search may not leave less than a tenth of the rows inside or outside, so an estimate
    whose inside share is within 2 points of 10 or 90 per cent is at the bound, not interior."""
    for row in points.iter_rows(named=True):
        share = row["n_in"] / row["nobs"]
        assert row["share_in"] == pytest.approx(share)
        edge = (
            share <= tar.TRIM + tar.BOUND_TOL or share >= 1 - tar.TRIM - tar.BOUND_TOL
        )
        assert row["at_bound"] == edge


@pytest.fixture(scope="module")
def small(panels, monkeypatch_module) -> pl.DataFrame:
    """The whole table with the bootstrap, on two delays per frequency and a few draws."""
    monkeypatch_module.setattr(tar, "DELAYS", {DAILY: range(1, 3), WEEKLY: range(1, 3)})
    return tar.build(panels, reps=20, workers=1)


@pytest.fixture(scope="module")
def monkeypatch_module():
    with pytest.MonkeyPatch.context() as mp:
        yield mp


def bootstrapped(table: pl.DataFrame) -> pl.Series:
    """Whether each row of `table` is a cell of `tar.BOOTSTRAPPED`."""
    return pl.concat_list("frequency", "calendar", "currency").map_elements(
        lambda cell: tuple(cell) in tar.BOOTSTRAPPED, return_dtype=pl.Boolean
    )


def test_the_bootstrap_columns_are_filled_for_the_bootstrapped_cells_only(small):
    """The two headline cells and the three daily sensitivities carry the bootstrap, nothing else
    does: four daily cells and the weekly headline at two delays, and three weekly cells without."""
    mask = bootstrapped(small)
    drawn, rest = small.filter(mask), small.filter(~mask)
    assert drawn["p_sup_wald"].null_count() == 0 and drawn["lam_lo"].null_count() == 0
    assert rest["p_sup_wald"].null_count() == rest.height
    assert rest["lam_lo"].null_count() == rest.height
    assert drawn.height == 10 and rest.height == 6
    assert set(rest["frequency"]) == {WEEKLY} and not rest["headline_cell"].any()


def test_the_published_keys_are_the_headline_row_and_the_counts(small):
    """`tar_daily_lam` and its neighbours are the daily headline cell at delay 1 as the table has
    it; the counts say how many cells and rows there are and how many are pinned or unreliable."""
    keys = tar.scalars(small)
    row = small.filter(
        pl.col("headline_cell") & pl.col("headline_m") & (pl.col("frequency") == DAILY)
    ).row(0, named=True)
    for key, column in (
        ("tar_daily_lam", "lam"),
        ("tar_daily_lam_pct", "lam_pct"),
        ("tar_daily_lo", "lam_lo"),
        ("tar_daily_hi", "lam_hi"),
        ("tar_daily_p_sup_wald", "p_sup_wald"),
        ("tar_daily_t_out", "t_out"),
        ("tar_daily_nobs", "nobs"),
    ):
        assert keys[key] == row[column]
    assert keys["tar_cells"] == 8 and keys["tar_rows"] == small.height
    assert keys["tar_bound_specs"] == int(small["at_bound"].sum())
    headline = small.filter(pl.col("headline_cell"))
    assert keys["tar_unreliable_specs"] == int(headline["lam_unreliable"].sum())
    assert keys["tar_headline_m"] == 1


def test_a_sensitivity_cell_does_not_enter_the_counts_about_the_headline(small):
    """The headline counts (`tar_unreliable_specs`) and the maxima over delays stay statements about the
    headline cells: marking every other bootstrapped cell unreliable changes none of them."""
    forced = small.with_columns(
        pl.when(~pl.col("headline_cell") & bootstrapped(small))
        .then(True)
        .otherwise(pl.col("lam_unreliable"))
        .alias("lam_unreliable")
    )
    keys, held = tar.scalars(small), tar.scalars(forced)
    for key in (
        "tar_unreliable_specs",
        "tar_daily_dropped_max_pct",
        "tar_daily_lam_max",
    ):
        assert held[key] == keys[key]
    assert held["tar_daily_cny_unreliable"] == 2


def test_each_sensitivity_cell_has_its_own_keys_read_from_its_own_rows(small):
    """`tar_daily_cny_lam` is the yuan cell that keeps the negative day at the headline delay, and
    `_usd_trimmed` and `_cny_trimmed` the cells that drop it; none is the headline cell's value."""
    keys = tar.scalars(small)
    head = keys["tar_daily_lam"]
    for calendar, currency, tag in (
        (PRESERVED, "CNY", "daily_cny"),
        (TRIMMED, "USD", "daily_usd_trimmed"),
        (TRIMMED, "CNY", "daily_cny_trimmed"),
    ):
        cell = small.filter(
            (pl.col("frequency") == DAILY)
            & (pl.col("calendar") == calendar)
            & (pl.col("currency") == currency)
        )
        row = cell.filter(pl.col("headline_m")).row(0, named=True)
        for key, column in tar.KEYS.items():
            assert keys[f"tar_{tag}_{key}"] == row[column]
        assert keys[f"tar_{tag}_lam_min"] == cell["lam"].min()
        assert keys[f"tar_{tag}_lam_max"] == cell["lam"].max()
        assert keys[f"tar_{tag}_unreliable"] == int(cell["lam_unreliable"].sum())
        assert keys[f"tar_{tag}_lam"] != head


def test_the_range_of_the_threshold_over_the_delays_is_published(small):
    daily = small.filter(pl.col("headline_cell") & (pl.col("frequency") == DAILY))
    keys = tar.scalars(small)
    assert keys["tar_daily_lam_min"] == daily["lam"].min()
    assert keys["tar_daily_lam_max"] == daily["lam"].max()


def test_each_bootstrapped_cell_gets_its_own_stream_and_the_draw_counts_are_passed_on(
    panels, monkeypatch
):
    """The daily and the weekly headline cell are cells 0 and 1 of the bootstrap, as they were before
    the sensitivities were added, so their T17 rows did not change; the other three have 2, 3 and 4,
    so no two draws share a stream, and the number of draws, the workers and the block length reach
    it. The cells are visited daily kept USD, kept CNY, dropped USD, dropped CNY, weekly USD."""
    calls = []

    def fake(z, k, ms, cell_index, reps, workers, trim, grid, block):
        calls.append((cell_index, reps, workers, trim, grid, block))
        return {m: {} for m in ms}

    monkeypatch.setattr(tar.inference, "run", fake)
    monkeypatch.setattr(tar, "DELAYS", {DAILY: range(1, 2), WEEKLY: range(1, 2)})
    tar.build(panels, reps=7, workers=3)
    assert [call[0] for call in calls] == [0, 3, 2, 4, 1]
    assert {call[1:] for call in calls} == {(7, 3, tar.TRIM, tar.GRID, config.BLOCK)}


def test_no_draws_means_no_bootstrap_at_all(panels, monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("the bootstrap ran")

    monkeypatch.setattr(tar.inference, "run", refuse)
    monkeypatch.setattr(tar, "DELAYS", {DAILY: range(1, 2), WEEKLY: range(1, 2)})
    assert tar.build_points(panels).height == 8


def test_the_figure_is_drawn_from_the_headline_cells_own_spread(panels):
    """The series the figure draws for each frequency are the dates and the spread of the cell that
    keeps the negative day, in dollars, the same spread the thresholds were estimated on."""
    series = tar.headline_series(panels)
    assert set(series) == {DAILY, WEEKLY}
    for frequency, (dates, z) in series.items():
        frame = prewar.window_rows(panels, frequency, PRESERVED)
        assert dates == frame["date"].to_list()
        assert np.array_equal(z, tar.cell_spread(frame, "USD"))


def test_the_keys_the_prose_quotes_beyond_the_headline_row(small):
    """The results prose says how many delays reject, the largest linearity p-value, how many are
    pinned and what share of draws was dropped; the method prose quotes the settings. All are keys,
    read from the same table, so no number in the manuscript is typed."""
    keys = tar.scalars(small)
    for frequency, tag in ((DAILY, "daily"), (WEEKLY, "weekly")):
        head = small.filter(
            pl.col("headline_cell") & (pl.col("frequency") == frequency)
        )
        assert keys[f"tar_{tag}_p_sup_wald_max"] == head["p_sup_wald"].max()
        assert keys[f"tar_{tag}_t_out_sig"] == int(
            (head["p_t_out"] < tar.SIGNIFICANCE).sum()
        )
        assert keys[f"tar_{tag}_bound_headline"] == int(head["at_bound"].sum())
        assert keys[f"tar_{tag}_dropped_max_pct"] == pytest.approx(
            100 * head["lam_dropped"].max()
        )
        assert keys[f"tar_{tag}_dropped_block_max_pct"] == pytest.approx(
            100 * head["lam_dropped_block"].max()
        )
    ambiguous = small.filter(pl.col("ur_verdict") == "ambiguous")
    cells = ambiguous.select("frequency", "calendar", "currency").unique().height
    assert keys["tar_ambiguous_cells"] == cells
    daily = small.filter(pl.col("headline_cell") & (pl.col("frequency") == DAILY))
    assert keys["tar_mean_brent"] == daily["mean_brent"][0]
    assert (
        keys["tar_kmax_daily"] == tar.KMAX[DAILY]
        and keys["tar_kmax_weekly"] == tar.KMAX[WEEKLY]
    )
    assert keys["tar_grid"] == tar.GRID and keys["tar_reps"] == config.N_BOOT
    assert keys["tar_block"] == config.BLOCK
    assert keys["tar_unreliable_pct"] == pytest.approx(100 * tar.inference.UNRELIABLE)
    assert keys["tar_runaway"] == tar.inference.RUNAWAY
