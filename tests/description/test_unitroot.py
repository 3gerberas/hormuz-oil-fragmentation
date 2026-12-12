"""Tests for the unit-root stage (src.description.unitroot), THS-33 / REP-01.

No test here reads `data/processed/`, which is gitignored.
The method itself is proved on simulated data in `test_integration.py`; these
pin what the stage adds: what it does to the one price that has no logarithm,
that a break is dated with the right observation, that every verdict is the
rule applied to its own row, and that each published count means what its key
says. The last matters most: the counts are quoted in the thesis and nothing
else checks the joins and filters that produce them.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from core_lib import integration
from src.description import unitroot

N = 300
DATES = [dt.date(2020, 1, 1) + dt.timedelta(days=i) for i in range(N)]
OWN, REP, TRAIN = "Full", "Replication window", unitroot.TRAINING


@pytest.fixture(scope="module")
def walk_rows():
    rng = np.random.default_rng(config.SEED)
    y = np.cumsum(rng.normal(size=N))
    return unitroot.rows_for("Test", OWN, "daily", DATES, y)


def test_a_non_positive_price_is_removed_and_the_series_spliced():
    """WTI settled at -$37.63 once. The tests need an unbroken series, so that
    observation goes and its neighbours become adjacent in the output.
    """
    first = dt.date(2020, 1, 1)
    frame = pl.DataFrame(
        {
            "date": [first + dt.timedelta(days=i) for i in range(4)],
            "wti": [10.0, 20.0, -5.0, 40.0],
        }
    )

    dates, y = unitroot.log_level(frame, "wti")

    assert dates == [dt.date(2020, 1, 1), dt.date(2020, 1, 2), dt.date(2020, 1, 4)]
    np.testing.assert_allclose(np.exp(y), [10.0, 20.0, 40.0])


def test_each_series_gets_both_forms_under_every_specification(walk_rows):
    assert len(walk_rows) == 2 * len(unitroot.SPECS)
    assert {r["form"] for r in walk_rows} == {"level", "difference"}
    assert {(r["trend"], r["lag_criterion"]) for r in walk_rows} == set(unitroot.SPECS)
    # A difference has one observation fewer than its level.
    assert {r["n"] for r in walk_rows} == {N, N - 1}


def test_zivot_andrews_is_reported_for_levels_only(walk_rows):
    for r in walk_rows:
        assert ("za_p" in r) == (r["form"] == "level")
        assert (r["za_break_date"] is not None) == (r["form"] == "level")


def test_the_break_date_is_the_first_observation_of_the_new_regime():
    """A level shift planted at observation 200. The date reported must be that
    observation's own, which pins the index-to-date mapping and not only the
    index (`test_integration` pins the index).
    """
    rng = np.random.default_rng(config.SEED)
    shocks = rng.normal(scale=0.1, size=N)
    y = np.zeros(N)
    for t in range(1, N):
        y[t] = 0.3 * y[t - 1] + shocks[t]
    y += np.where(np.arange(N) >= 200, 10.0, 0.0)

    level = next(
        r
        for r in unitroot.rows_for("Test", OWN, "daily", DATES, y)
        if r["form"] == "level" and (r["trend"], r["lag_criterion"]) == ("c", "bic")
    )

    assert level["za_break_date"] == DATES[200].isoformat()


def test_every_verdict_is_the_rule_applied_to_its_own_row(walk_rows):
    """The verdict column is derived, never entered, so it cannot disagree with
    the p-values printed beside it."""
    for r in walk_rows:
        assert r["verdict"] == integration.verdict(
            r["adf_p"], r["pp_p"], r["dfgls_p"], r["kpss_p"]
        )


def row(series, sample, frequency, form, trend, method, verdict, **extra):
    """One T6 row carrying only the columns `scalars` reads."""
    return {
        "series": series,
        "sample": sample,
        "frequency": frequency,
        "form": form,
        "trend": trend,
        "lag_criterion": method,
        "verdict": verdict,
        "n": 100,
        "dfgls_p": 0.5,
        "za_p": 0.5,
        "transform": "log",
    } | extra


@pytest.fixture
def hand_built_table():
    """Twenty-nine rows whose every count is known by construction.

    Brent's daily baseline verdict changes under AIC and WTI's daily one under a
    trend; on the weekly panel it is the other way round for Brent and WTI. Two
    samples share series names, so a join that dropped `frequency` from its key
    would double-count and these expectations would fail. The replication
    window is I(1) throughout.
    """
    rows = [
        row(
            "Brent", OWN, "daily", "level", "c", "bic", "I(1)", dfgls_p=0.052, za_p=0.01
        ),
        row("Brent", OWN, "daily", "level", "c", "aic", "ambiguous"),
        row("Brent", OWN, "daily", "level", "ct", "bic", "I(1)"),
        row("Brent", OWN, "daily", "level", "ct", "aic", "I(1)"),
        row("Brent", OWN, "daily", "difference", "c", "bic", "I(0)"),
        row("WTI", OWN, "daily", "level", "c", "bic", "ambiguous"),
        row("WTI", OWN, "daily", "level", "c", "aic", "ambiguous"),
        row("WTI", OWN, "daily", "level", "ct", "bic", "I(1)"),
        row("WTI", OWN, "daily", "level", "ct", "aic", "I(1)"),
        row("WTI", OWN, "daily", "difference", "c", "bic", "I(0)"),
        row("Brent", OWN, "weekly", "level", "c", "bic", "ambiguous"),
        row("Brent", OWN, "weekly", "level", "c", "aic", "ambiguous"),
        row("Brent", OWN, "weekly", "level", "ct", "bic", "I(1)"),
        row("Brent", OWN, "weekly", "level", "ct", "aic", "I(1)"),
        row("Brent", OWN, "weekly", "difference", "c", "bic", "I(0)"),
        row("WTI", OWN, "weekly", "level", "c", "bic", "I(1)"),
        row("WTI", OWN, "weekly", "level", "c", "aic", "ambiguous"),
        row("WTI", OWN, "weekly", "level", "ct", "bic", "I(1)"),
        row("WTI", OWN, "weekly", "level", "ct", "aic", "I(1)"),
        row("WTI", OWN, "weekly", "difference", "c", "bic", "I(0)"),
    ] + [row("Brent", REP, "weekly", "level", t, m, "I(1)") for t, m in unitroot.SPECS]
    rows.append(row("Brent", REP, "weekly", "difference", "c", "bic", "I(0)"))
    # The rows added for the replication stage: the replication window in price
    # levels, and the training window in logs (a level and its difference) and in
    # levels. The level-transform row sits in a sample that already has log rows,
    # so a count that forgot to filter on the transform would change.
    rows += [
        row("Brent", REP, "weekly", "level", "c", "bic", "I(1)", transform="level"),
        row("Brent", TRAIN, "weekly", "level", "c", "bic", "ambiguous"),
        row("Brent", TRAIN, "weekly", "difference", "c", "bic", "I(0)"),
        row("Brent", TRAIN, "weekly", "level", "c", "bic", "I(1)", transform="level"),
    ]
    return pl.DataFrame(rows)


def test_each_published_count_means_what_its_key_says(hand_built_table):
    got = unitroot.scalars(hand_built_table)

    assert got == {
        # The thesis's own panels at the baseline: two I(1), two ambiguous.
        "ur_own_series": 4,
        "ur_own_i1": 2,
        "ur_own_i0": 0,
        "ur_own_ambiguous": 2,
        # Against the baseline, on the own panels only: Brent daily and WTI
        # weekly change under AIC, WTI daily and Brent weekly under a trend.
        "ur_changed_under_aic": 2,
        "ur_changed_under_trend": 2,
        "ur_i1_with_trend": 4,
        # Of the own-panel I(1) verdicts, Brent daily is within 0.01 of the line.
        "ur_own_i1_marginal": 1,
        "ur_marginal_band": 0.01,
        # The replication window, kept apart from the above.
        "ur_rep_series": 1,
        "ur_rep_spec_rows": 4,
        "ur_rep_spec_i1": 4,
        # First differences and Zivot-Andrews, every sample, baseline.
        # Log prices over every sample, the training window now among them.
        "ur_diff_total": 6,
        "ur_diff_i0": 6,
        "ur_za_total": 6,
        "ur_za_rejects": 1,
        # The cells added for the replication stage, one set each.
        "ur_rep_lev_series": 1,
        "ur_rep_lev_i1": 1,
        "ur_rep_lev_ambiguous": 0,
        "ur_train_log_series": 1,
        "ur_train_log_i1": 0,
        "ur_train_log_ambiguous": 1,
        "ur_train_lev_series": 1,
        "ur_train_lev_i1": 1,
        "ur_train_lev_ambiguous": 0,
    }


def test_build_tests_the_replication_samples_in_levels_and_the_training_window(
    tmp_path, monkeypatch
):
    """The thesis's own panels are tested in logs only; the replication window and
    the 221 weeks before the test sample are tested in logs and in price levels.
    The training sample is cut at `config.FFR_TEST_START`, and a level row carries
    the prices as they are, not their logarithms."""
    rng = np.random.default_rng(config.SEED)

    def panel(first, step, n):
        walks = 60 + np.cumsum(rng.normal(size=(n, 4)), axis=0)
        walks -= walks.min() - 5
        return pl.DataFrame(
            {
                "date": [first + dt.timedelta(days=step * i) for i in range(n)],
                "brent": walks[:, 0],
                "wti": walks[:, 1],
                "sc_usd": walks[:, 2],
                "sc_cny": walks[:, 3],
            }
        )

    weeks = panel(dt.date(2018, 4, 2), 7, 273)
    panel(dt.date(2020, 1, 1), 1, 220).write_parquet(tmp_path / "panel_daily.parquet")
    panel(dt.date(2020, 1, 6), 7, 220).write_parquet(tmp_path / "panel_weekly.parquet")
    weeks.write_parquet(tmp_path / "panel_ffr_weekly.parquet")
    monkeypatch.setattr(config, "DATA_PROCESSED", tmp_path)

    table = unitroot.build()

    cells = {
        (sample, transform)
        for sample, transform in table.select("sample", "transform")
        .unique()
        .iter_rows()
    }
    assert cells == {
        (OWN, "log"),
        (REP, "log"),
        (REP, "level"),
        (TRAIN, "log"),
        (TRAIN, "level"),
    }
    n_train = weeks.filter(
        pl.col("date") < dt.date.fromisoformat(config.FFR_TEST_START)
    ).height
    for sample, n in ((REP, 273), (TRAIN, n_train)):
        got = table.filter((pl.col("sample") == sample) & (pl.col("form") == "level"))
        assert set(got["n"]) == {n}
    assert 0 < n_train < 273
    # A level row is the test on the prices as they are, a log row on their logs.
    brent = weeks["brent"].to_numpy()
    for transform, series in ((unitroot.LEVEL, brent), (unitroot.LOG, np.log(brent))):
        got = table.filter(
            (pl.col("series") == "Brent")
            & (pl.col("sample") == REP)
            & (pl.col("transform") == transform)
            & (pl.col("form") == "level")
            & (pl.col("trend") == "c")
            & (pl.col("lag_criterion") == "bic")
        )
        want = integration.unit_root_tests(series, "c", "bic", zivot_andrews=False)
        assert got["adf_stat"].item() == pytest.approx(want["adf_stat"])
    # 4 series x 2 forms x 4 specifications in each of six cells: the own daily and
    # weekly panels in logs, and the two replication samples in logs and levels.
    assert table.height == 4 * 2 * len(unitroot.SPECS) * 6
