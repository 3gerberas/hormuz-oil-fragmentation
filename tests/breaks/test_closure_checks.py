"""Tests for the two checks on the premises of the closure analysis (src.breaks.closure_checks), THS-44 audit follow-up.

No test reads `data/processed/` or the committed tables. The panels are synthetic with a
planted answer: a cointegrated system must be called stationary and an unrelated one not (T28); a spliced
series whose true price and roll gaps are known must be taken back to the true price by the adjustment, and
a rise in the spread that is nothing but roll gaps in the Shanghai leg must disappear when they are taken
out while a real one stays (T29).
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl
import pytest
from arch.unitroot.cointegration import engle_granger

import config
from src.breaks import breaks, closure_checks
from src.cointegration import reconcile
from src.run_all import STAGES
from tests import simulated
from tests.simulated import planted_panels, shifted_system

CLOSURE = dt.date.fromisoformat(config.BREAK)
LONG_END = "2026-10-15"
DAILY, WEEKLY = reconcile.DAILY, reconcile.WEEKLY
PRESERVED = reconcile.PRESERVED


def keyed(make):
    raw = planted_panels(end=LONG_END, make=make)
    return simulated.keyed(raw, reconcile.PANELS)


def no_shift(rng, size):
    days = simulated.weekdays(config.START, LONG_END)
    return shifted_system(rng, size, days.index(CLOSURE), level=0.0)


def real_shift(rng, size):
    days = simulated.weekdays(config.START, LONG_END)
    return shifted_system(rng, size, days.index(CLOSURE), level=8.0)


def unrelated(seed):
    """Three independent random walks, the draw fixed by `seed`."""
    return lambda rng, size: np.cumsum(
        np.random.default_rng(seed).normal(size=(size, 3)), axis=0
    )


@pytest.fixture(scope="module")
def cointegrated() -> dict:
    return keyed(no_shift)


def t2_for(*rolls):
    """A roll table with SC rows `(roll_date, gap_pct)` and one row of another series, which must be ignored."""
    rows = [{"series": "SC", "roll_date": d, "roll_gap_pct": g} for d, g in rolls] + [
        {"series": "BZ=F", "roll_date": dt.date(2025, 1, 31), "roll_gap_pct": 50.0}
    ]
    return pl.DataFrame(
        rows,
        schema={"series": pl.String, "roll_date": pl.Date, "roll_gap_pct": pl.Float64},
    )


ROLLS = (
    (dt.date(2024, 1, 31), 10.0),
    (dt.date(2024, 6, 28), -5.0),
    (CLOSURE, 2.0),
    (dt.date(2026, 4, 1), 3.0),
    (dt.date(2026, 5, 6), 4.0),
)


def test_t28_has_a_row_for_each_cell_and_the_tests_of_the_pre_war_regression(
    cointegrated,
):
    t28 = closure_checks.cointegration_table(cointegrated)
    assert t28.height == 8
    assert set(t28["frequency"]) == {DAILY, WEEKLY}
    assert set(t28["currency"]) == {"USD", "CNY"}
    for frame_rows in t28["nobs"]:
        assert frame_rows > 100


def test_a_cointegrated_system_is_called_stationary_in_every_cell(cointegrated):
    t28 = closure_checks.cointegration_table(cointegrated)
    assert t28["eg_reject_5"].all() and t28["po_reject_5"].all()
    assert (t28["eg_p"] < 0.01).all()


def test_unrelated_systems_are_rarely_called_stationary():
    """On independent random walks the test rejects about one time in fifty (measured 1.5 per cent over 200
    draws), so at most one of six systems may be called stationary. One draw is not a test: the eight cells
    of one system are the same data, so they agree whichever way it falls."""
    rejected = 0
    for seed in range(6):
        t28 = closure_checks.cointegration_table(keyed(unrelated(seed)))
        row = t28.filter(
            (pl.col("frequency") == WEEKLY)
            & (pl.col("calendar") == PRESERVED)
            & (pl.col("currency") == "USD")
        )
        rejected += int(row["eg_reject_5"][0])
    assert rejected <= 1


def test_a_row_of_t28_is_the_engle_granger_test_of_brent_on_shanghai_and_wti(
    cointegrated,
):
    frame = breaks.window_rows(cointegrated, WEEKLY, PRESERVED)
    pre = frame.filter(pl.col("date") <= closure_checks.PREWAR_END)
    want = engle_granger(
        pre["brent"].to_numpy(),
        pre.select("sc_usd", "wti").to_numpy(),
        trend="c",
        method="bic",
    )
    got = (
        closure_checks.cointegration_table(cointegrated)
        .filter(
            (pl.col("frequency") == WEEKLY)
            & (pl.col("calendar") == PRESERVED)
            & (pl.col("currency") == "USD")
        )
        .row(0, named=True)
    )
    assert got["eg_stat"] == pytest.approx(want.stat)
    assert got["eg_cv_05"] == pytest.approx(want.critical_values[5])
    assert got["nobs"] == pre.height


def test_t28_reports_the_akaike_lag_beside_the_schwarz_one_for_every_cell(cointegrated):
    frame = breaks.window_rows(cointegrated, WEEKLY, PRESERVED)
    pre = frame.filter(pl.col("date") <= closure_checks.PREWAR_END)
    y, x = pre["brent"].to_numpy(), pre.select("sc_usd", "wti").to_numpy()
    bic = engle_granger(y, x, trend="c", method="bic")
    aic = engle_granger(y, x, trend="c", method="aic")
    row = (
        closure_checks.cointegration_table(cointegrated)
        .filter(
            (pl.col("frequency") == WEEKLY)
            & (pl.col("calendar") == PRESERVED)
            & (pl.col("currency") == "USD")
        )
        .row(0, named=True)
    )
    assert (row["eg_lags"], row["eg_lags_aic"]) == (bic.lags, aic.lags)
    assert row["eg_stat_aic"] == pytest.approx(aic.stat)
    assert row["eg_reject_5_aic"] == bool(aic.stat < aic.critical_values[5])


def test_t28_uses_the_pre_war_rows_only(cointegrated):
    """A break planted in the post rows must not change the test of the pre-war regression."""
    shifted = keyed(real_shift)
    a = closure_checks.cointegration_table(cointegrated)
    b = closure_checks.cointegration_table(shifted)
    assert a["nobs"].to_list() == b["nobs"].to_list()
    assert a["eg_stat"].to_list() == pytest.approx(b["eg_stat"].to_list())


def test_the_running_product_of_gaps_starts_at_one_and_ignores_other_series():
    days, running = closure_checks.cumulative_gaps(t2_for(*ROLLS))
    assert len(days) == 5 and len(running) == 6
    assert running[0] == 1.0
    assert running[-1] == pytest.approx(1.10 * 0.95 * 1.02 * 1.03 * 1.04)
    assert list(days) == sorted(days)


def test_a_roll_with_no_measurable_gap_counts_as_none():
    t2 = t2_for((dt.date(2024, 1, 31), None), (dt.date(2024, 6, 28), 10.0))
    _, running = closure_checks.cumulative_gaps(t2)
    assert running.tolist() == pytest.approx([1.0, 1.0, 1.1])


def factors(dates):
    days, running = closure_checks.cumulative_gaps(t2_for(*ROLLS))
    return closure_checks.level_factors(dates, days, running, CLOSURE)


def test_the_factor_is_one_between_the_closure_and_the_next_roll():
    got = factors([CLOSURE, dt.date(2026, 3, 15), dt.date(2026, 3, 31)])
    assert got == pytest.approx([1.0, 1.0, 1.0])


def test_the_factor_takes_out_the_gaps_of_the_rolls_after_the_closure():
    got = factors([dt.date(2026, 4, 1), dt.date(2026, 5, 5), dt.date(2026, 5, 6)])
    assert got == pytest.approx([1 / 1.03, 1 / 1.03, 1 / (1.03 * 1.04)])


def test_the_factor_carries_the_levels_before_the_closure_to_the_contract_in_use_at_it():
    got = factors([dt.date(2024, 3, 1), dt.date(2025, 1, 1), dt.date(2023, 1, 1)])
    assert got == pytest.approx([0.95 * 1.02, 1.02, 1.10 * 0.95 * 1.02])


def test_a_spliced_series_is_taken_back_to_its_true_price_up_to_one_constant():
    """The observed level is the true price times the running product of the gaps, as a splice leaves it, so
    the adjusted level over the true price must be the same on every date."""
    dates = simulated.weekdays("2023-06-01", "2026-09-30")
    truth = 60 + 10 * np.sin(np.arange(len(dates)) / 40)
    days, running = closure_checks.cumulative_gaps(t2_for(*ROLLS))
    steps = running[np.searchsorted(days, [d.toordinal() for d in dates], side="right")]
    observed = truth * steps
    adjusted = observed * closure_checks.level_factors(dates, days, running, CLOSURE)
    ratio = adjusted / truth
    assert ratio == pytest.approx(np.full(len(dates), ratio[0]))
    assert ratio[0] == pytest.approx(1.10 * 0.95 * 1.02)


def test_adjusting_the_panels_changes_only_the_two_shanghai_columns(cointegrated):
    t2 = t2_for(*ROLLS)
    got = closure_checks.adjust_panels(cointegrated, t2)
    days, running = closure_checks.cumulative_gaps(t2)
    for key, frame in cointegrated.items():
        after = got[key]
        factor = closure_checks.level_factors(
            frame["date"].to_list(), days, running, CLOSURE
        )
        assert after["sc_usd"].to_numpy() == pytest.approx(
            frame["sc_usd"].to_numpy() * factor
        )
        assert after["sc_cny"].to_numpy() == pytest.approx(
            frame["sc_cny"].to_numpy() * factor
        )
        for column in frame.columns:
            if column not in ("sc_usd", "sc_cny"):
                assert after[column].to_list() == frame[column].to_list(), column


def gap_ridden(panels, t2):
    """The panels with the SC gaps of `t2` put back into the Shanghai columns, as a splice would leave them."""
    days, running = closure_checks.cumulative_gaps(t2)
    out = {}
    for key, frame in panels.items():
        steps = running[
            np.searchsorted(
                days, [d.toordinal() for d in frame["date"].to_list()], side="right"
            )
        ]
        out[key] = frame.with_columns(
            pl.col("sc_usd") * pl.Series(steps), pl.col("sc_cny") * pl.Series(steps)
        )
    return out


LATE_GAPS = tuple((dt.date(2026, m, 1), 10.0) for m in range(4, 10))


@pytest.fixture(scope="module")
def artefact() -> tuple[dict, pl.DataFrame]:
    """No move in the relation, but ten per cent gaps in the Shanghai leg at each roll after the closure."""
    t2 = t2_for((CLOSURE, 0.0), *LATE_GAPS)
    return gap_ridden(keyed(no_shift), t2), t2


def roll_rows(panels, t2):
    t29 = closure_checks.roll_table(panels, t2, n_sim=40, frequencies=(WEEKLY,))
    return t29, {
        (r["calendar"], r["currency"], r["arm"]): r for r in t29.iter_rows(named=True)
    }


def clean_rows(make):
    """T29's unadjusted rows for a system with no gaps in it, the answer the adjustment must recover.

    The spread's mean drifts after the pre-war window even with nothing planted (the regression of random
    walks is only superconsistent), so the test is not that the shift is zero but that it is the one the
    system had before the gaps were put in.
    """
    return roll_rows(keyed(make), t2_for((CLOSURE, 0.0)))[1]


def test_the_adjustment_gives_back_the_system_the_gaps_were_put_into(artefact):
    panels, t2 = artefact
    _, by = roll_rows(panels, t2)
    clean = clean_rows(no_shift)[PRESERVED, "USD", closure_checks.RAW]
    adjusted = by[PRESERVED, "USD", closure_checks.ADJUSTED]
    for column in ("shift", "se", "z", "shift_all", "z_all"):
        assert adjusted[column] == pytest.approx(clean[column]), column
    assert adjusted["bp_date"] == clean["bp_date"]
    assert adjusted["bp_breaks"] == clean["bp_breaks"]


def test_the_gaps_themselves_move_the_unadjusted_shift_a_long_way(artefact):
    panels, t2 = artefact
    _, by = roll_rows(panels, t2)
    clean = clean_rows(no_shift)[PRESERVED, "USD", closure_checks.RAW]
    raw = by[PRESERVED, "USD", closure_checks.RAW]
    assert abs(raw["shift"] - clean["shift"]) > 3.0
    assert abs(raw["z"] - clean["z"]) > 2.0


def test_a_real_shift_is_still_there_when_the_gaps_are_taken_out():
    t2 = t2_for((CLOSURE, 0.0), *LATE_GAPS)
    _, by = roll_rows(gap_ridden(keyed(real_shift), t2), t2)
    adjusted = by[PRESERVED, "USD", closure_checks.ADJUSTED]
    clean = clean_rows(no_shift)[PRESERVED, "USD", closure_checks.RAW]
    realised = clean_rows(real_shift)[PRESERVED, "USD", closure_checks.RAW]
    assert adjusted["shift"] == pytest.approx(realised["shift"])
    assert adjusted["shift"] - clean["shift"] > 5.0


def test_t29_has_a_row_for_each_cell_and_arm_and_the_search_on_each(artefact):
    panels, t2 = artefact
    t29, _ = roll_rows(panels, t2)
    assert t29.height == 4 * 2
    assert set(t29["arm"]) == {closure_checks.RAW, closure_checks.ADJUSTED}
    assert t29.group_by("calendar", "currency").len()["len"].unique().to_list() == [2]
    assert t29["bp_breaks"].min() >= 0
    assert (t29["placebo_n"] > 0).all()


def test_the_nearest_break_is_the_one_closest_to_the_closure_either_side():
    found = [
        {"break_date": CLOSURE - dt.timedelta(days=20), "delta": 1.0},
        {"break_date": CLOSURE + dt.timedelta(days=9), "delta": 2.0},
        {"break_date": dt.date(2020, 1, 1), "delta": 3.0},
    ]
    assert closure_checks.nearest_break(found)["delta"] == 2.0
    assert closure_checks.nearest_break([]) is None


def test_the_gap_scalars_are_the_gap_at_the_closure_and_those_after_it_compounded():
    got = closure_checks.gap_scalars(t2_for(*ROLLS))
    assert got["cc_gap_closure_pct"] == pytest.approx(2.0)
    assert got["cc_gap_after_pct"] == pytest.approx(100 * (1.03 * 1.04 - 1))
    assert got["cc_rolls_after"] == 2


def test_the_gap_at_the_closure_is_zero_if_there_was_no_roll_that_day():
    got = closure_checks.gap_scalars(t2_for(ROLLS[0], ROLLS[3]))
    assert got["cc_gap_closure_pct"] == 0.0


def test_the_scalars_are_the_documented_ones_and_mean_what_their_keys_say(artefact):
    panels, t2 = artefact
    t28 = closure_checks.cointegration_table(panels)
    t29, by = roll_rows(panels, t2)
    got = closure_checks.scalars(t2, t28, t29)
    want = {"cc_gap_closure_pct", "cc_gap_after_pct", "cc_rolls_after"}
    want |= {"cc_eg_cells", "cc_eg_reject", "cc_eg_reject_aic", "cc_po_reject"}
    for tag in ("daily", "weekly"):
        want |= {
            f"cc_{k}_{tag}" for k in ("eg_stat", "eg_cv", "eg_p", "po_stat", "po_cv")
        }
    for label in ("unadj", "adj"):
        want |= {
            f"cc_{label}_{k}_weekly"
            for k in (
                "shift",
                "z",
                "placebo",
                "shift_all",
                "z_all",
                "bp_days",
                "bp_delta",
                "bp_near",
            )
        }
    assert set(got) == want
    head = by[PRESERVED, "USD", closure_checks.ADJUSTED]
    assert got["cc_adj_shift_weekly"] == pytest.approx(head["shift"])
    assert got["cc_adj_z_all_weekly"] == pytest.approx(head["z_all"])
    raw = by[PRESERVED, "USD", closure_checks.RAW]
    assert got["cc_unadj_placebo_weekly"] == pytest.approx(raw["placebo_share_z"])
    assert got["cc_eg_cells"] == t28.height
    assert got["cc_eg_reject"] == t28["eg_reject_5"].sum()
    assert got["cc_eg_reject_aic"] == t28["eg_reject_5_aic"].sum()


def test_the_stage_follows_the_stages_whose_machinery_it_uses():
    names = list(STAGES)
    assert (
        names.index("closure_checks") > names.index("closure") > names.index("breaks")
    )
    assert names.index("closure_checks") > names.index("rolls")


def test_the_tables_hold_at_most_twelve_significant_digits(artefact):
    panels, t2 = artefact
    for table in (
        closure_checks.cointegration_table(panels),
        roll_rows(panels, t2)[0],
    ):
        for column in table.columns:
            if table[column].dtype == pl.Float64:
                values = table[column].drop_nulls().to_list()
                assert all(float(f"{v:.12g}") == v for v in values), column


def test_the_near_flag_is_whether_the_nearest_break_is_within_the_window():
    flags = []
    for make in (no_shift, real_shift):
        t29, _ = roll_rows(keyed(make), t2_for((CLOSURE, 0.0)))
        for r in t29.iter_rows(named=True):
            want = (
                r["bp_days"] is not None
                and abs(r["bp_days"]) <= closure_checks.closure.NEAR_DAYS
            )
            assert r["bp_near"] == want
            flags.append(r["bp_near"])
    assert any(flags) and not all(flags)
