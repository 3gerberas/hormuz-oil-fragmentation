"""Tests for the lag-order and Johansen stage (src.cointegration.johansen), THS-34 / REP-02.

No test here reads `data/processed/`, which is gitignored:
the structure is checked on a synthetic panel written to a temporary directory.
The method itself is proved on simulated data in `test_cointegration.py`; these
pin what the stage adds: which rows make a window, that every verdict column is
the rule applied to its own row, that the published values sit on the headline
rows only, and that each count the thesis quotes means what its key says. The
last matters most: nothing else checks the filters that produce them.
"""

from __future__ import annotations

import datetime as dt
import json

import numpy as np
import polars as pl
import pytest

import config
from core_lib import cointegration
from src.cointegration import johansen
from tests.simulated import N_WEEKS, as_panel, one_cointegrating_relation

LEVELS, LOGS, FULL, TRAINING = (
    johansen.LEVELS,
    johansen.LOGS,
    johansen.FULL,
    johansen.TRAINING,
)


def synthetic_panel() -> pl.DataFrame:
    """Three unrelated random walks."""
    rng = np.random.default_rng(config.SEED)
    return as_panel(np.cumsum(rng.normal(size=(N_WEEKS, 3)), axis=0))


def cointegrated_panel() -> pl.DataFrame:
    """Brent and SC share one stochastic trend and WTI has its own: rank 1, so
    the trace test rejects somewhere and the rank columns are not all zero."""
    rng = np.random.default_rng(config.SEED)
    return as_panel(one_cointegrating_relation(rng, N_WEEKS))


@pytest.fixture(scope="module")
def panel() -> pl.DataFrame:
    return synthetic_panel()


def build_from(panel: pl.DataFrame, folder):
    """T7 and T8 from `panel`, through the stage's own `build`."""
    mp = pytest.MonkeyPatch()
    panel.write_parquet(folder / johansen.PANEL)
    mp.setattr(config, "DATA_PROCESSED", folder)
    try:
        return johansen.build()
    finally:
        mp.undo()


@pytest.fixture(scope="module")
def built(panel, tmp_path_factory):
    return build_from(panel, tmp_path_factory.mktemp("processed"))


@pytest.fixture(scope="module")
def built_cointegrated(tmp_path_factory):
    return build_from(cointegrated_panel(), tmp_path_factory.mktemp("cointegrated"))


def test_the_training_window_ends_before_the_test_sample():
    """Dates either side of `FFR_TEST_START` (a Friday): the start date itself is
    in the test sample, so the last training row is the one before it."""
    test_start = dt.date.fromisoformat(config.FFR_TEST_START)
    dates = [test_start + dt.timedelta(days=d) for d in (-3, -1, 0, 3)]
    frame = pl.DataFrame({"date": dates, "x": [1.0, 2.0, 3.0, 4.0]})

    assert johansen.window_rows(frame, TRAINING)["x"].to_list() == [1.0, 2.0]
    assert johansen.window_rows(frame, FULL).height == 4


def test_the_headline_is_ffrs_equation_4_1():
    """USD levels and two lagged differences (D-034). The tests below read the
    headline from the module, so without this pin a change to it would move the
    expectations with it and pass.
    """
    assert (johansen.HEADLINE_TRANSFORM, johansen.HEADLINE_LAGS) == (LEVELS, 2)
    assert johansen.SERIES == ("brent", "sc_usd", "wti")


def test_the_windows_have_the_published_sizes(built):
    lag_table, trace_table = built
    sizes = trace_table.group_by("window").agg(pl.col("nobs").unique().alias("n"))
    assert {w: n for w, n in sizes.iter_rows()} == {FULL: [273], TRAINING: [221]}
    assert set(lag_table["nobs"]) == {273, 221}


def test_t7_has_every_order_for_every_transform_and_window(built):
    lag_table, _ = built
    assert lag_table.height == 2 * 2 * (johansen.MAXLAGS + 1)
    for _, group in lag_table.group_by(["transform", "window"]):
        assert group["k_ar_diff"].to_list() == list(range(johansen.MAXLAGS + 1))
        # SIC and AIC each pick exactly one order, with no floor applied.
        assert group["sic_selected"].sum() == 1
        assert group["aic_selected"].sum() == 1
        # Every order is fitted on the rows left after the first MAXLAGS + 1.
        assert (group["n_criteria"] == group["nobs"] - johansen.MAXLAGS - 1).all()
        picked = group.filter(pl.col("sic_selected"))
        assert picked["sic"].item() == group["sic"].min()


def test_t7_roots_of_unit_root_data_sit_near_the_unit_circle(built):
    """Three independent walks: the smallest root of every levels VAR is close
    to modulus 1, on either side of it. A root column that held the inverse
    eigenvalues instead of the polynomial's roots would sit just as near 1, so
    the convention itself is pinned in `test_cointegration`."""
    lag_table, _ = built
    assert lag_table["min_root"].min() > 0.9
    assert lag_table["min_root"].max() < 1.2


def test_t7_reports_the_three_smallest_root_moduli_in_order(built, panel):
    """`min_root`, `second_root` and `third_root` are the smallest three moduli,
    ascending, of the levels VAR in the cell: at a rank of one in three series two
    sit near the circle and the third clear of it, which the thesis quotes."""
    lag_table, _ = built
    y = panel.select(johansen.SERIES).to_numpy()
    for k in (0, 2):
        row = johansen.one(lag_table, transform=LEVELS, window=FULL, k_ar_diff=k)
        got = [row["min_root"], row["second_root"], row["third_root"]]
        np.testing.assert_allclose(got, cointegration.var_roots(y, k)[:3])
        assert got == sorted(got)


def test_t8_has_the_trace_test_at_every_rank_in_every_cell(built):
    """Rows of a cell come out in the order of `NULLS`, which the tests below rely on."""
    _, trace_table = built
    assert trace_table.height >= 2 * 2 * len(johansen.LAGS) * len(johansen.NULLS)
    for _, group in trace_table.group_by(["transform", "window", "k_ar_diff"]):
        assert group["null"].to_list() == list(johansen.NULLS)


def test_t8_also_runs_the_orders_the_criteria_select(panel, tmp_path, monkeypatch):
    """A rank reported only at orders SIC and AIC did not choose would flatter the
    grid. On these walks both pick no lagged difference, so with the fixed orders
    reduced to one and two, order zero must be run because the criteria picked it,
    and the cell must carry exactly the fixed orders and the picked ones."""
    monkeypatch.setattr(johansen, "LAGS", (1, 2))
    lag_table, trace_table = build_from(panel, tmp_path)

    for (transform, window), group in trace_table.group_by(["transform", "window"]):
        picked = lag_table.filter(
            (pl.col("transform") == transform)
            & (pl.col("window") == window)
            & (pl.col("sic_selected") | pl.col("aic_selected"))
        )["k_ar_diff"]
        assert set(group["k_ar_diff"]) == {1, 2, *picked}
        assert 0 in set(group["k_ar_diff"])


def test_every_rank_is_the_rule_applied_to_its_own_rows(built_cointegrated):
    """The rank columns are derived, never entered, so a rank cannot disagree
    with the reject flags printed beside it. On a planted rank-one panel the
    flags are not all False, so the rule is exercised and not only agreed with
    at zero. The rows of a cell are in the order of `NULLS`.
    """
    _, trace_table = built_cointegrated
    assert set(trace_table["rank"]) - {0}
    for _, group in trace_table.group_by(["transform", "window", "k_ar_diff"]):
        for flag, rank in (
            ("reject", "rank"),
            ("reject_ra", "rank_ra"),
            ("reject_ra_hr", "rank_ra_hr"),
        ):
            flags = group[flag].to_list()
            expected = flags.index(False) if False in flags else len(flags)
            assert set(group[rank]) == {expected}


def test_the_correction_shrinks_the_statistic_by_the_stated_factor(built):
    _, trace_table = built
    for row in trace_table.iter_rows(named=True):
        n, k = 3, row["k_ar_diff"]
        kb = cointegration.reinsel_ahn_factor(row["nobs"], n, k + 1)
        hr = cointegration.reinsel_ahn_factor(row["nobs"], n, k)
        assert row["trace_ra"] == pytest.approx(row["trace"] * kb)
        assert row["trace_ra_hr"] == pytest.approx(row["trace"] * hr)
        assert row["trace_ra"] < row["trace_ra_hr"] <= row["trace"]


def test_each_corrected_rank_is_read_from_its_own_statistic():
    """The second of two seeded draws of three unrelated walks at T = 60 is a
    sample in which the three ranks differ at two lagged differences: the raw trace test
    finds one relation, the correction with the VAR order finds none, and the
    correction with the lagged differences finds one. A rank taken from the
    wrong statistic gives a different triple. The panel above cannot show this:
    its correction never moves a rank.
    """
    rng = np.random.default_rng(config.SEED)
    systems = [np.cumsum(rng.normal(size=(60, 3)), axis=0) for _ in range(2)]

    rows = johansen.trace_rows(LEVELS, FULL, systems[1])
    row = next(r for r in rows if r["k_ar_diff"] == 2 and r["null"] == "r = 0")

    assert (row["rank"], row["rank_ra"], row["rank_ra_hr"]) == (1, 0, 1)


def test_the_published_values_sit_on_the_headline_rows_only(built):
    _, trace_table = built
    headline = trace_table.filter(pl.col("headline"))
    assert headline.height == 2 * len(johansen.NULLS)
    assert set(headline["transform"]) == {LEVELS}
    assert set(headline["k_ar_diff"]) == {johansen.HEADLINE_LAGS}
    assert set(headline["window"]) == {FULL, TRAINING}
    assert headline["ffr_trace"].null_count() == 0
    others = trace_table.filter(~pl.col("headline"))
    assert others["ffr_trace"].null_count() == others.height
    assert others["ffr_cv5"].null_count() == others.height
    # Per null, in order: the published trace and 5 per cent critical value.
    first = headline.filter(pl.col("window") == FULL)
    assert first["ffr_trace"].to_list() == list(johansen.FFR_TRACE)
    assert first["ffr_cv5"].to_list() == list(johansen.FFR_CV5)


def test_the_stage_writes_both_tables_and_every_key_it_publishes(
    panel, tmp_path, monkeypatch
):
    processed = tmp_path / "processed"
    processed.mkdir()
    panel.write_parquet(processed / johansen.PANEL)
    monkeypatch.setattr(config, "DATA_PROCESSED", processed)
    monkeypatch.setattr(config, "TABLES", tmp_path / "tables")

    johansen.main()

    lag_table = pl.read_csv(tmp_path / "tables" / "T07_lag_selection.csv")
    trace_table = pl.read_csv(
        tmp_path / "tables" / "T08_johansen.csv", infer_schema_length=None
    )
    assert lag_table.height == 36
    assert trace_table.height % len(johansen.NULLS) == 0
    keys = json.loads((tmp_path / "tables" / "numbers.json").read_text())
    assert set(keys) == set(johansen.scalars(lag_table, trace_table))
    assert all(k.startswith("jo_") for k in keys)


#: (transform, window, SIC pick, AIC pick) of the lag order. They differ across
#: transforms and windows, so a count that ignored either would find two picks in
#: one window and fail loudly.
LAG_PICKS = [
    (LEVELS, FULL, 0, 2),
    (LEVELS, TRAINING, 1, 1),
    (LOGS, FULL, 1, 2),
    (LOGS, TRAINING, 2, 0),
]

#: (three smallest root moduli, roots inside the unit circle) of the headline VAR
#: in each window. Every other VAR in the hand-built table has (1.5, 1.6, 1.7, 0).
HEADLINE_ROOTS = {FULL: (1.04, 1.05, 1.2, 0), TRAINING: (0.97, 1.02, 1.3, 1)}

#: (transform, window, lagged differences, raw rank, Reinsel-Ahn rank,
#: Hansen-Rahbek rank) of every cell of T8. Rank one on the raw statistic is in
#: three USD-levels cells and one log cell, so a count that mixed the transforms
#: would not give 3 and 1. The two corrections differ from the raw rank and from
#: each other in the USD-levels cells, so each is read from its own column.
RANKS = [
    (LEVELS, FULL, 0, 2, 1, 2),
    (LEVELS, FULL, 1, 2, 1, 2),
    (LEVELS, FULL, 2, 1, 1, 1),
    (LEVELS, TRAINING, 0, 3, 3, 0),
    (LEVELS, TRAINING, 1, 1, 1, 0),
    (LEVELS, TRAINING, 2, 1, 1, 0),
    (LOGS, FULL, 0, 2, 2, 2),
    (LOGS, FULL, 1, 2, 2, 2),
    (LOGS, FULL, 2, 2, 2, 2),
    (LOGS, TRAINING, 0, 3, 3, 3),
    (LOGS, TRAINING, 1, 2, 2, 2),
    (LOGS, TRAINING, 2, 1, 1, 1),
]

#: (raw trace, corrected trace) at the three nulls of the headline cell, by
#: window. Every other cell has the same trace, raw and corrected, throughout.
HEADLINE_TRACES = {
    FULL: ((43.0, 15.0, 3.0), (42.0, 14.0, 2.5)),
    TRAINING: ((35.0, 10.0, 1.0), (34.0, 9.5, 0.9)),
}
OTHER_TRACE = (50.0, 20.0, 3.0)
CV5 = (29.5, 15.5, 3.5)


def is_headline(transform, k):
    return (transform, k) == (LEVELS, johansen.HEADLINE_LAGS)


def hand_built_lag_table() -> pl.DataFrame:
    """T7 rows carrying only the columns `scalars` reads."""
    rows = []
    for transform, window, sic, aic in LAG_PICKS:
        for k in johansen.LAGS:
            *roots, inside = (
                HEADLINE_ROOTS[window]
                if is_headline(transform, k)
                else (1.5, 1.6, 1.7, 0)
            )
            rows.append(
                {
                    "transform": transform,
                    "window": window,
                    "k_ar_diff": k,
                    "sic_selected": k == sic,
                    "aic_selected": k == aic,
                    "min_root": roots[0],
                    "second_root": roots[1],
                    "third_root": roots[2],
                    "roots_inside": inside,
                }
            )
    return pl.DataFrame(rows)


def hand_built_trace_table() -> pl.DataFrame:
    """T8 rows carrying only the columns `scalars` reads, three per cell."""
    rows = []
    for transform, window, k, *ranks in RANKS:
        trace, corrected = (
            HEADLINE_TRACES[window]
            if is_headline(transform, k)
            else (OTHER_TRACE, OTHER_TRACE)
        )
        for i, null in enumerate(johansen.NULLS):
            rows.append(
                {
                    "transform": transform,
                    "window": window,
                    "k_ar_diff": k,
                    "nobs": 273 if window == FULL else 221,
                    "null": null,
                    "trace": trace[i],
                    "trace_ra": corrected[i],
                    "cv5": CV5[i],
                    "rank": ranks[0],
                    "rank_ra": ranks[1],
                    "rank_ra_hr": ranks[2],
                }
            )
    return pl.DataFrame(rows)


@pytest.fixture
def hand_built_tables():
    """Two tables whose every count is known by construction (see the data above)."""
    return hand_built_lag_table(), hand_built_trace_table()


def test_each_published_count_means_what_its_key_says(hand_built_tables):
    got = johansen.scalars(*hand_built_tables)

    assert got == {
        # Window sizes.
        "jo_n_full": 273,
        "jo_n_train": 221,
        # Lag choices, USD levels only: SIC 0 and AIC 2 on the full window.
        "jo_sic_k_full": 0,
        "jo_aic_k_full": 2,
        "jo_sic_k_train": 1,
        "jo_aic_k_train": 1,
        # The headline cell's statistics, raw and corrected, at r = 0 and r <= 1.
        "jo_trace_r0_full": 43.0,
        "jo_trace_r1_full": 15.0,
        "jo_trace_ra_r0_full": 42.0,
        "jo_trace_ra_r1_full": 14.0,
        "jo_trace_r0_train": 35.0,
        "jo_trace_r1_train": 10.0,
        "jo_trace_ra_r0_train": 34.0,
        "jo_trace_ra_r1_train": 9.5,
        # Ranks: raw, Reinsel-Ahn and Hansen-Rahbek readings of the headline.
        "jo_rank_full": 1,
        "jo_rank_ra_full": 1,
        "jo_rank_ra_hr_full": 1,
        "jo_rank_train": 1,
        "jo_rank_ra_train": 1,
        "jo_rank_ra_hr_train": 0,
        # The headline VAR's roots.
        "jo_min_root_full": 1.04,
        "jo_second_root_full": 1.05,
        "jo_third_root_full": 1.2,
        "jo_roots_inside_full": 0,
        "jo_min_root_train": 0.97,
        "jo_second_root_train": 1.02,
        "jo_third_root_train": 1.3,
        "jo_roots_inside_train": 1,
        # Critical values and the published targets.
        "jo_cv5_r0": 29.5,
        "jo_cv5_r1": 15.5,
        "jo_ffr_trace_r0": 35.5106,
        "jo_ffr_trace_r1": 10.0981,
        # Across the grid, six cells per transform: rank one in the headline
        # cell of each window and the training window's one-lag cell for USD
        # levels, and in the training window's headline cell only for logs.
        "jo_levels_specs": 6,
        "jo_levels_rank1": 3,
        "jo_logs_specs": 6,
        "jo_logs_rank1": 1,
    }
