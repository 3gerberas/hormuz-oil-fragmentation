"""Tests for the 2022 validation (src.breaks.validation_2022), THS-47, D-059.

No test reads `data/raw/` or the committed tables: the series are simulated with a planted
answer. They pin what the stage adds: that the sample is the paper's (common days, through the event day), that
a statistic counts as reproduced only when it rounds to the published figure, that the null path of the date
test drops the breaks near the event and keeps the rest, that a planted break at the event is found far more
often than a false alarm, that the nearest break and its interval are read correctly, and that the
replication of a planted system finds one cointegrating relation and I(1) series.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest

import config
from core_lib import cointegration
from src.breaks import validation_2022 as v
from src.run_all import STAGES
from tests import simulated

EVENT = dt.date.fromisoformat(config.VALIDATION_EVENT)
DAYS = simulated.weekdays("2019-01-01", "2023-06-30")


def frame(name: str, days, holes=()) -> pl.DataFrame:
    values = [None if d in holes else 100.0 + i for i, d in enumerate(days)]
    return pl.DataFrame({"date": days, name: values})


def test_the_common_calendar_keeps_only_days_every_series_has():
    """Liao and Wang drop non-common days and missing values, and the data then reproduce their 2,453 rows.

    Forward-filling instead (as the thesis's own panels do) would give more rows and different statistics.
    """
    a = frame("brent", DAYS, holes={DAYS[10]})
    b = frame("usd_eur", DAYS[:50] + DAYS[52:])
    c = frame("gold", DAYS, holes={DAYS[20]})
    out = v.common_days({"brent": a, "usd_eur": b, "gold": c})
    gone = {DAYS[10], DAYS[20], DAYS[50], DAYS[51]}
    assert set(DAYS) - set(out["date"]) == gone
    assert out.columns == ["date", "brent", "usd_eur", "gold"]
    assert out["date"].is_sorted()


def test_the_pre_intervention_sample_includes_the_event_day():
    """The paper's 1,514 rows run through 24 February 2022 inclusive: stopping the day before gives 1,513."""
    out = v.common_days({k: frame(k, DAYS) for k in ("brent", "usd_eur", "gold")})
    pre = v.pre_intervention(out)
    assert pre["date"].max() == EVENT
    assert pre.height == sum(d <= EVENT for d in DAYS)


@pytest.mark.parametrize(
    ("ours", "published", "places", "expected"),
    [
        (35.66649, 35.666, 3, True),
        (35.6671, 35.666, 3, False),
        (35.6667, 35.666, 3, False),
        (35.6663, 35.666, 3, True),
        (-0.00394, -0.0119, 4, False),
        (-0.0119499, -0.0119, 4, True),
        (1.0, 1.0, 4, True),
    ],
)
def test_a_statistic_is_reproduced_only_when_it_rounds_to_the_published_figure(
    ours, published, places, expected
):
    """'To the published rounding' is the acceptance criterion, so it is a rule and not a judgement."""
    assert v.reproduced(ours, published, places) is expected


def test_regime_means_are_the_means_of_the_stretches_between_breaks():
    y = np.array([1.0, 1.0, 1.0, 5.0, 5.0, 9.0])
    assert v.regime_means(y, [3, 5]).tolist() == [1, 1, 1, 5, 5, 9]
    assert v.regime_means(y, []).tolist() == [pytest.approx(22 / 6)] * 6


def test_the_no_change_path_drops_the_breaks_near_the_event_and_keeps_the_rest():
    """The null is 'nothing moved at the event': breaks within the gap of it go, those elsewhere stay.

    Dropping every break would make the false-alarm rate that of a series with no structure at all, which
    is not the comparison, since the thesis's spread has several breaks that the search will place somewhere.
    """
    dates = DAYS
    near = DAYS.index(EVENT) + 20
    rows = [100, 400, near, 900]
    kept = v.null_rows(rows, dates, EVENT, gap=60)
    assert kept == [100, 400, 900]
    assert v.null_rows(rows, dates, EVENT, gap=5) == rows


def test_the_nearest_break_is_read_with_its_distance_and_whether_its_interval_holds_the_event():
    breaks_ = [dt.date(2020, 4, 15), dt.date(2022, 3, 17), dt.date(2023, 4, 4)]
    lo = [dt.date(2020, 1, 1), dt.date(2021, 6, 4), dt.date(2023, 1, 1)]
    hi = [dt.date(2020, 9, 1), dt.date(2022, 12, 26), dt.date(2023, 8, 1)]
    row = v.observed(breaks_, lo, hi, EVENT)
    assert row["nearest_date"] == dt.date(2022, 3, 17)
    assert row["distance_days"] == 21
    assert row["near"] is True
    assert row["holds"] is True
    far = v.observed(
        [dt.date(2022, 10, 19)], [dt.date(2022, 6, 21)], [dt.date(2023, 2, 16)], EVENT
    )
    assert (
        far["distance_days"] == 237 and far["near"] is False and far["holds"] is False
    )
    before = v.observed(
        [dt.date(2021, 10, 1)], [dt.date(2021, 6, 1)], [dt.date(2021, 12, 31)], EVENT
    )
    assert before["holds"] is False and before["distance_days"] == -146
    none = v.observed([], [], [], EVENT)
    assert none["nearest_date"] is None and none["near"] is False


def planted(rng, shift: float, start: str = "2021-01-01"):
    """A spread with a mean shift of `shift` at the event row and a persistent noise, on simulated weekdays."""
    days = simulated.weekdays(start, "2023-06-30")
    size, at = len(days), days.index(EVENT)
    noise = np.zeros(size)
    shocks = rng.normal(size=size)
    for t in range(1, size):
        noise[t] = 0.5 * noise[t - 1] + shocks[t]
    y = noise + np.where(np.arange(size) >= at, shift, 0.0)
    return y, days, at


def test_a_planted_break_at_the_event_is_found_far_more_often_than_a_false_alarm():
    """Known answer: a shift of 4 innovation sds at the event is dated near it in most simulated series,
    and series with no shift put a break near it rarely.

    The rows given as found are the planted break; the null drops it. This is the calibration of D-056
    applied to another date, so it is the one the thesis reports beside the search's hit.
    """
    rng = np.random.default_rng(config.SEED)
    y, days, at = planted(rng, shift=6.0)
    out = v.date_test(
        y, days, [days[at]], EVENT, trim=0.15, reps=40, seed=[1, 2], pool=None
    )
    assert out["found"]["near_share"] > 0.8
    assert out["found"]["holds_share"] > 0.7, (
        "the interval of a planted break holds the planted date"
    )
    assert out["null"]["near_share"] < 0.3
    assert out["found"]["near_share"] > out["null"]["near_share"] + 0.4
    assert out["removed"] == 1


def test_the_date_test_depends_on_its_seed_and_not_on_the_number_of_workers():
    rng = np.random.default_rng(config.SEED)
    y, days, at = planted(rng, shift=6.0, start="2021-10-01")
    one = v.date_test(
        y, days, [days[at]], EVENT, trim=0.15, reps=12, seed=[7], pool=None
    )
    again = v.date_test(
        y, days, [days[at]], EVENT, trim=0.15, reps=12, seed=[7], pool=None
    )
    other = v.date_test(
        y, days, [days[at]], EVENT, trim=0.15, reps=12, seed=[8], pool=None
    )
    assert one == again
    assert one != other


def logs_of_a_planted_system(seed=config.SEED, size=1500):
    """Three price series whose logs have one cointegrating relation (rank 1) and a unit root each."""
    rng = np.random.default_rng(seed)
    levels = simulated.one_cointegrating_relation(rng, size)
    return levels * 0.02 + 4.0


def test_the_replication_of_a_planted_system_finds_rank_one_and_unit_roots():
    y = logs_of_a_planted_system()
    roots = v.unit_root_rows(y)
    level_adf = [r for r in roots if r["quantity"] == "ADF, level"]
    assert len(roots) == 3 * 6
    assert all(r["ours"] > -3.5 for r in level_adf)
    diff_adf = [r for r in roots if r["quantity"] == "ADF, difference"]
    assert all(r["ours"] < -8 for r in diff_adf)
    trace = [r for r in v.trace_rows(y) if r["quantity"] == "trace"]
    direct = cointegration.johansen_trace(y, 2)["trace"]
    assert [r["ours"] for r in trace] == pytest.approx(list(direct))
    assert trace[0]["ours"] != pytest.approx(
        cointegration.johansen_trace(y, 1)["trace"][0]
    )
    assert v.JOHANSEN_LAGS == 2, "the lag that reproduces Table 3 to the third decimal"
    assert [r["series"] for r in trace] == ["r <= 0", "r <= 1", "r <= 2"]
    assert trace[0]["ours"] > 29.8 and trace[1]["ours"] < 15.5


def test_every_published_figure_is_in_the_table_with_the_decimals_it_was_printed_with():
    """The published values are typed once, with the paper cited, and every row says how many places they carry."""
    y = logs_of_a_planted_system()
    table = pl.DataFrame(v.unit_root_rows(y) + v.trace_rows(y) + v.baseline_rows(y))
    assert set(table["table"]) == {"Table 2", "Table 3", "Table 4"}
    assert table["places"].min() >= 3
    published = table.filter(~pl.col("grid"))
    assert published.filter(pl.col("table") == "Table 2").height == 18
    assert published.filter(pl.col("table") == "Table 3").height == 6
    assert published.filter(pl.col("table") == "Table 4").height == 6


def test_the_stage_is_registered_after_the_stages_it_reads():
    names = list(STAGES)
    assert "validation_2022" in names
    assert names.index("validation_2022") > names.index("closure_checks")


def _gh_spec_frame(adf_dates, zt_dates, lo, hi) -> pl.DataFrame:
    """The same specifications for both frequencies, as T11 has them."""
    n = len(adf_dates)
    return pl.DataFrame(
        {
            "frequency": ["Daily"] * n + ["Weekly"] * n,
            "range_first": [lo] * (2 * n),
            "range_last": [hi] * (2 * n),
            "adf_break_date": adf_dates * 2,
            "zt_break_date": zt_dates * 2,
        }
    )


def test_the_gregory_hansen_rows_count_specifications_near_the_event_and_the_dates_covered():
    """Four specifications, two of whose ADF dates are near the event: the share, the nearest date, and how
    much of the search range any specification covers are each worked out here by a loop.

    `covered_share` is what says whether not finding the event means anything: a search whose dates sit
    on a handful of dates covers little of its range, and the placebo share of a statistic that is
    never near the event is 1 whatever the dates are.
    """
    panels = simulated.keyed(
        simulated.planted_panels(end="2023-06-30"), v.reconcile.PANELS
    )
    lo, hi = dt.date(2019, 7, 1), dt.date(2025, 6, 25)
    adf = [
        EVENT,
        EVENT + dt.timedelta(days=10),
        dt.date(2019, 9, 2),
        dt.date(2019, 12, 2),
    ]
    zt = [dt.date(2020, 4, 15)] * 4
    t11 = _gh_spec_frame(adf, zt, lo, hi)
    rows = v.gregory_hansen_rows(panels, t11)
    row = next(
        r for r in rows if r["frequency"] == "Daily" and r["statistic"] == "ADF*"
    )
    searched = v.breaks.window_rows(panels, "Daily", v.reconcile.PRESERVED)
    grid = [d for d in searched["date"] if lo <= d <= hi]
    near = lambda d, e: abs((d - e).days) <= v.NEAR_DAYS
    shares = [sum(near(d, a) for a in adf) / 4 for d in grid]
    assert row["specs"] == 4
    assert row["near_share"] == 0.5
    assert row["nearest_date"] == EVENT and row["distance_days"] == 0
    assert row["covered_share"] == pytest.approx(sum(s > 0 for s in shares) / len(grid))
    assert row["placebo_share"] == pytest.approx(
        sum(s >= 0.5 for s in shares) / len(grid)
    )
    never = next(
        r for r in rows if r["frequency"] == "Daily" and r["statistic"] == "Zt*"
    )
    assert never["near_share"] == 0.0 and never["placebo_share"] == 1.0
    assert never["distance_days"] == (dt.date(2020, 4, 15) - EVENT).days


def _t30_row(table, quantity, series, spec, reproduced, grid):
    return {
        "table": table,
        "quantity": quantity,
        "series": series,
        "specification": spec,
        "ours": 1.0,
        "published": 1.0,
        "places": 4,
        "reproduced": reproduced,
        "grid": grid,
    }


def test_the_replication_keys_count_matches_at_every_lag_and_not_only_at_the_published_one():
    """Two of 45 coefficient-lag pairs round to the published figure although none of the five does at
    the lag that reproduces Table 3, and no lag reproduces all together.

    The prose said 'none of the free coefficients matches at any of the lags', built from a key that
    counted only the published lag, so it was 0 for that reason alone and the table contradicted it.
    The coefficient normalised on Brent is 1 by construction and is left out of every count.
    """
    rows = []
    for k in range(9):
        spec = f"constant, {k} lagged differences"
        grid = k != v.JOHANSEN_LAGS
        for quantity, series in [
            ("alpha", "Brent"),
            ("alpha", "USD/EUR"),
            ("alpha", "Gold"),
            ("beta", "Brent"),
            ("beta", "USD/EUR"),
            ("beta", "Gold"),
        ]:
            hit = (k, quantity, series) in {
                (0, "alpha", "Brent"),
                (8, "alpha", "USD/EUR"),
            }
            rows.append(
                _t30_row(
                    "Table 4",
                    quantity,
                    series,
                    spec,
                    hit or (quantity, series) == ("beta", "Brent"),
                    grid,
                )
            )
    keys = v.replication_scalars(pl.DataFrame(rows))
    assert keys["v22_rep_t4_pairs_total"] == 45
    assert keys["v22_rep_t4_pairs_ok"] == 2
    assert keys["v22_rep_t4_ok"] == 0 and keys["v22_rep_t4_total"] == 5
    assert keys["v22_rep_t4_specs"] == 9 and keys["v22_rep_t4_specs_ok"] == 0
    assert keys["v22_lags"] == 7 and keys["v22_johansen_lags"] == 2
    assert keys["v22_baseline_lag_max"] == 8


def _t13_bp(frequency, calendar, currency, trim, days, null=0.15, found=0.65):
    return {
        "method": "Bai-Perron",
        "frequency": frequency,
        "calendar": calendar,
        "currency": currency,
        "trim": trim,
        "breaks": 4,
        "nearest_date": EVENT + dt.timedelta(days=days),
        "distance_days": days,
        "near": abs(days) <= v.NEAR_DAYS,
        "holds": True,
        "null_share": null,
        "null_se": 0.011,
        "found_share": found,
        "found_se": 0.015,
    }


def test_the_date_keys_carry_the_distances_of_the_yuan_cells_and_the_simulation_error():
    """The prose says 'two to six days before' for the daily yuan cells and quotes the simulation's own error;
    both come from T13 and not from the words."""
    pres = v.reconcile.PRESERVED
    rows = []
    for freq in ("Daily", "Weekly"):
        for trim in v.TRIMS:
            rows.append(
                _t13_bp(freq, pres, "USD", trim, 21 if freq == "Daily" else 494)
            )
    for trim, days in zip(v.TRIMS, (-6, -2, -2), strict=True):
        rows.append(
            _t13_bp("Daily", pres, "CNY", trim, days, null=None, found=None)
            | {"null_se": None, "found_se": None}
        )
    gh = [
        {
            "method": "Gregory-Hansen",
            "frequency": f,
            "statistic": s,
            "specs": 60,
            "nearest_date": EVENT + dt.timedelta(days=150),
            "distance_days": 150,
            "near_share": 0.0,
            "covered_share": 0.2,
            "placebo_share": 1.0,
        }
        for f in ("Daily", "Weekly")
        for s in ("ADF*", "Zt*")
    ]
    t13 = pl.DataFrame(rows + gh, infer_schema_length=None)
    keys = v.date_scalars(t13)
    assert (
        keys["v22_bp_daily_cny_days_min"] == 2
        and keys["v22_bp_daily_cny_days_max"] == 6
    )
    assert keys["v22_null_se_max_pct"] == pytest.approx(1.1)
    assert keys["v22_found_se_max_pct"] == pytest.approx(1.5)
    assert keys["v22_bp_daily_t15_days"] == 21
