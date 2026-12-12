"""Tests for the mean-shift tools (core_lib.mean_shift), THS-44 audit follow-up.

Every series is simulated with a planted answer, so these prove the method and not today's output
(`ARCHITECTURE.md` §9): a long-run variance of an autoregression is known in closed form, a shift
planted in white noise must be found at the date it was put and not found where there is none, an
autoregression must be recovered, and the calibration of the break search must give a low false-alarm
rate on flat noise and a certain detection of a large shift.
"""

from __future__ import annotations

import numpy as np
import pytest
from scipy import stats

from core_lib import bai_perron, mean_shift


def ar1(rng, n, phi, sd=1.0):
    u = np.zeros(n + 300)
    e = rng.normal(scale=sd, size=n + 300)
    for t in range(1, n + 300):
        u[t] = phi * u[t - 1] + e[t]
    return u[300:]


def test_with_no_lags_the_newey_west_variance_is_the_sample_variance():
    u = np.random.default_rng(1).normal(size=500)
    assert mean_shift.newey_west_variance(u, 0) == pytest.approx(u.var())


def test_newey_west_variance_of_an_autoregression_is_its_long_run_value():
    """For AR(1) with coefficient phi and unit shocks the long-run variance is 1 / (1 - phi)^2."""
    phi = 0.7
    u = ar1(np.random.default_rng(2), 40_000, phi)
    got = mean_shift.newey_west_variance(u, 80)
    assert got == pytest.approx(1 / (1 - phi) ** 2, rel=0.12)
    assert got > 3 * mean_shift.newey_west_variance(u, 0)


def test_newey_west_variance_does_not_depend_on_the_mean_of_the_series():
    u = np.random.default_rng(3).normal(size=300)
    assert mean_shift.newey_west_variance(u + 50, 10) == pytest.approx(
        mean_shift.newey_west_variance(u, 10)
    )


def test_a_planted_shift_is_found_with_its_size_and_a_large_z():
    rng = np.random.default_rng(4)
    y = rng.normal(size=600)
    y[400:] += 3.0
    got = mean_shift.shift_at(y, 400, 200, 5)
    assert got["shift"] == pytest.approx(3.0, abs=4 * got["se"])
    assert got["z"] > 8
    assert (got["n_base"], got["n_post"]) == (200, 200)


def test_the_baseline_is_the_last_rows_before_the_split_or_all_of_them():
    noise = np.random.default_rng(11).normal(scale=0.01, size=250)
    y = np.concatenate([np.full(100, 10.0), np.zeros(100), np.full(50, 4.0)]) + noise
    recent = mean_shift.shift_at(y, 200, 100, 0)
    everything = mean_shift.shift_at(y, 200, None, 0)
    assert recent["shift"] == pytest.approx(4.0, abs=0.01)
    assert everything["shift"] == pytest.approx(4.0 - 5.0, abs=0.01)
    assert everything["n_base"] == 200 and recent["n_base"] == 100


def test_the_standard_error_uses_the_variance_of_both_sides():
    rng = np.random.default_rng(5)
    y = np.concatenate([rng.normal(size=300), rng.normal(scale=3.0, size=100)])
    got = mean_shift.shift_at(y, 300, None, 0)
    want = np.sqrt(y[:300].var() / 300 + y[300:].var() / 100)
    assert got["se"] == pytest.approx(want)


def test_with_no_shift_the_test_rejects_about_five_per_cent_of_the_time():
    rng = np.random.default_rng(6)
    z = np.array(
        [
            mean_shift.shift_at(rng.normal(size=500), 300, None, 0)["z"]
            for _ in range(600)
        ]
    )
    assert abs(z.mean()) < 0.15
    assert 0.02 < np.mean(np.abs(z) > 1.96) < 0.09


def test_the_normal_p_value_is_the_two_sided_normal_one():
    got = mean_shift.shift_at(np.random.default_rng(7).normal(size=200), 100, None, 3)
    assert got["p_normal"] == pytest.approx(2 * stats.norm.sf(abs(got["z"])))


def test_an_autoregression_is_recovered_with_its_order():
    rng = np.random.default_rng(8)
    n, phi = 20_000, np.array([0.5, -0.3])
    u = np.zeros(n + 300)
    e = rng.normal(scale=2.0, size=n + 300)
    for t in range(2, n + 300):
        u[t] = phi @ u[t - 2 : t][::-1] + e[t]
    got, variance = mean_shift.fit_ar(u[300:], 6)
    assert len(got) == 2
    assert got == pytest.approx(phi, abs=0.03)
    assert variance == pytest.approx(4.0, rel=0.05)


def test_a_simulated_autoregression_has_the_variance_theory_gives():
    rng = np.random.default_rng(9)
    u = mean_shift.simulate_ar(np.array([0.6]), 1.0, 200_000, rng)
    assert len(u) == 200_000
    assert u.var() == pytest.approx(1 / (1 - 0.6**2), rel=0.03)
    assert u.mean() == pytest.approx(0.0, abs=0.05)


def test_the_simulated_autoregression_is_reproducible_from_its_seed():
    a = mean_shift.simulate_ar(
        np.array([0.4, 0.2]), 1.0, 100, np.random.default_rng(10)
    )
    b = mean_shift.simulate_ar(
        np.array([0.4, 0.2]), 1.0, 100, np.random.default_rng(10)
    )
    assert np.array_equal(a, b)


N = 400
DAYS = np.arange(N) * 1.0
BASE = {
    "phi": np.array([0.3]),
    "variance": 1.0,
    "split": 300,
    "days": DAYS,
    "at_day": 300.0,
    "window": 20.0,
    "trim": 0.1,
    "max_breaks": 3,
}


def replicate(mean_path, scale, seed, **over):
    return mean_shift.replicate(
        seed=seed, mean_path=mean_path, scale=scale, **(BASE | over)
    )


def flat():
    return np.zeros(N)


def shifted(size):
    m = np.zeros(N)
    m[300:] = size
    return m


def test_a_large_planted_shift_is_always_found_near_its_date_and_inside_its_interval():
    out = [replicate(shifted(6.0), 1.0, [1, r]) for r in range(30)]
    assert all(o["near"] for o in out)
    assert max(abs(o["error"]) for o in out) <= 3
    assert all(o["holds"] for o in out)


def test_flat_noise_is_rarely_given_a_break_near_the_split():
    out = [replicate(flat(), 1.0, [2, r]) for r in range(80)]
    assert np.mean([o["near"] for o in out]) < 0.12
    assert all(o["error"] is None and o["holds"] is None for o in out if not o["near"])


def test_a_replication_is_reproducible_from_its_seed_and_varies_across_seeds():
    again = [replicate(shifted(1.0), 1.0, [3, r]) for r in range(10)]
    assert again == [replicate(shifted(1.0), 1.0, [3, r]) for r in range(10)]
    assert len({(o["near"], o["m"], o["error"]) for o in again}) > 1


def test_the_scale_multiplies_the_noise_from_the_split_on():
    """A higher scale after the split makes a break there more likely on flat noise."""
    plain = np.mean([replicate(flat(), 1.0, [4, r])["near"] for r in range(120)])
    louder = np.mean([replicate(flat(), 4.0, [5, r])["near"] for r in range(120)])
    assert louder > plain


def test_the_interval_width_is_in_the_units_of_the_days_given():
    out = [
        replicate(
            shifted(3.0), 1.0, [6, r], days=DAYS * 7.0, at_day=300.0 * 7, window=140.0
        )
        for r in range(20)
    ]
    near = [o for o in out if o["near"]]
    assert near and all(o["width"] % 7 == 0 for o in near)


def test_summarise_gives_the_share_its_standard_error_and_the_error_of_the_cases_that_count():
    runs = [
        {
            "near": True,
            "error": 2.0,
            "holds": True,
            "width": 10.0,
            "m": 2,
            "near_m2": True,
        },
        {
            "near": True,
            "error": -4.0,
            "holds": False,
            "width": 20.0,
            "m": 3,
            "near_m2": True,
        },
        {
            "near": False,
            "error": None,
            "holds": None,
            "width": None,
            "m": 1,
            "near_m2": True,
        },
        {
            "near": False,
            "error": None,
            "holds": None,
            "width": None,
            "m": 2,
            "near_m2": False,
        },
    ]
    got = mean_shift.summarise(runs)
    assert got["reps"] == 4
    assert got["near_share"] == pytest.approx(0.5)
    assert got["near_se"] == pytest.approx(np.sqrt(0.5 * 0.5 / 4))
    assert got["median_abs_error"] == pytest.approx(3.0)
    assert got["holds_share"] == pytest.approx(0.5)
    assert got["median_width"] == pytest.approx(15.0)
    assert got["mean_breaks"] == pytest.approx(2.0)
    assert got["near_m2_share"] == pytest.approx(0.75)


def test_summarise_has_no_error_or_coverage_when_no_replication_was_near():
    got = mean_shift.summarise(
        [
            {
                "near": False,
                "error": None,
                "holds": None,
                "width": None,
                "m": 0,
                "near_m2": False,
            }
        ]
        * 3
    )
    assert got["near_share"] == 0.0
    assert (
        got["median_abs_error"] is None
        and got["holds_share"] is None
        and got["median_width"] is None
    )


def test_the_newey_west_variance_of_a_small_series_is_the_hand_computed_one():
    """Mean zero, so the autocovariances are plain: gamma0 = 2, gamma1 = -0.6, gamma2 = -0.4.
    With two lags the Bartlett weights are 2/3 and 1/3: 2 + 2 (2/3 (-0.6) + 1/3 (-0.4)) = 14/15.
    Equal weights would give 0, which is what a kernel that forgot to taper would return."""
    u = np.array([1.0, -1.0, 2.0, 0.0, -2.0])
    assert mean_shift.newey_west_variance(u, 2) == pytest.approx(14 / 15)
    assert mean_shift.newey_west_variance(u, 1) == pytest.approx(2.0 + 2 * 0.5 * -0.6)


def test_a_simulated_autoregression_of_order_two_has_the_autocorrelation_theory_gives():
    """For AR(2) with (0.5, -0.3) the first autocorrelation is 0.5 / 1.3; the same coefficients in the
    other order would give -0.6, so the order the lags enter in is pinned."""
    u = mean_shift.simulate_ar(
        np.array([0.5, -0.3]), 1.0, 200_000, np.random.default_rng(12)
    )
    rho1 = (u[1:] @ u[:-1]) / (u @ u)
    assert rho1 == pytest.approx(0.5 / 1.3, abs=0.01)


def test_the_error_is_signed_the_break_less_the_date():
    """A shift planted at row 300 with the date said to be 310 is a break 10 before it."""
    out = [replicate(shifted(6.0), 1.0, [13, r], at_day=310.0) for r in range(20)]
    assert all(o["near"] for o in out)
    assert np.mean([o["error"] for o in out]) == pytest.approx(-10.0, abs=2.0)


#: The shape of the headline daily reading: 250 baseline rows, 147 rows after, 60 lags (41 per cent of
#: the post window), persistent noise that is louder after the split.
LONG = {
    "phi": np.array([0.73]),
    "variance": 1.5,
    "scale": 2.4,
    "n_base": 250,
    "n_post": 147,
    "lags": 60,
}


def test_the_normal_reference_is_oversized_at_a_long_bandwidth_on_persistent_noise():
    """The review of THS-46 found that a Newey-West z with 60 lags on 147 rows, read against 1.96,
    rejects about one series in five when nothing moved. The earlier size test used white noise and
    five lags, where the normal reference is fine, so it could not see this.
    """
    z = mean_shift.null_z(reps=3000, seed=1, **LONG)
    assert np.mean(np.abs(z) > 1.96) > 0.12


def test_the_simulated_reference_has_the_nominal_size():
    reference = mean_shift.null_z(reps=4000, seed=2, **LONG)
    critical = mean_shift.critical_value(reference)
    fresh = mean_shift.null_z(reps=4000, seed=3, **LONG)
    assert critical > 2.5
    assert np.mean(np.abs(fresh) > critical) == pytest.approx(0.05, abs=0.02)


def test_the_calibrated_p_value_counts_the_null_draws_at_least_as_extreme():
    null = np.array([-3.0, -1.0, 0.5, 2.0, 4.0])
    assert mean_shift.calibrated_p(2.5, null) == pytest.approx(3 / 6)
    assert mean_shift.calibrated_p(-2.5, null) == pytest.approx(3 / 6)
    assert mean_shift.calibrated_p(10.0, null) == pytest.approx(1 / 6)


def test_the_vectorised_z_is_the_one_shift_at_gives_row_by_row():
    rows = np.random.default_rng(12).normal(size=(5, 200)).cumsum(axis=1) / 10
    got = mean_shift.shift_z(rows, 120, 7)
    want = [mean_shift.shift_at(r, 120, 120, 7)["z"] for r in rows]
    assert got == pytest.approx(want, rel=1e-10)


def test_a_louder_post_window_widens_the_reference():
    calm = mean_shift.null_z(reps=2000, seed=4, **{**LONG, "scale": 1.0})
    loud = mean_shift.null_z(reps=2000, seed=4, **{**LONG, "scale": 3.0})
    assert mean_shift.critical_value(loud) > mean_shift.critical_value(calm)


def test_the_reference_is_centred_when_the_baseline_has_regimes():
    """Under the null the post mean is the baseline's own mean, whatever regimes it averages over."""
    regimes = np.concatenate([np.full(100, -2.0), np.full(150, 3.0)])
    z = mean_shift.null_z(reps=2000, seed=5, base_mean=regimes, **LONG)
    assert abs(z.mean()) < 0.15


def test_the_reference_is_reproducible_from_its_seed_and_varies_with_it():
    a = mean_shift.null_z(reps=50, seed=6, **LONG)
    assert np.array_equal(a, mean_shift.null_z(reps=50, seed=6, **LONG))
    assert not np.array_equal(a, mean_shift.null_z(reps=50, seed=7, **LONG))


def test_a_planted_shift_puts_a_break_near_its_date_in_the_two_break_partition_too():
    out = [replicate(shifted(6.0), 1.0, [8, r]) for r in range(20)]
    assert all(o["near_m2"] for o in out)


def test_flat_noise_rarely_puts_a_break_near_the_split_in_the_two_break_partition():
    out = [replicate(flat(), 1.0, [9, r]) for r in range(80)]
    assert np.mean([o["near_m2"] for o in out]) < 0.35


def test_a_sub_window_of_the_rows_after_the_split_is_tested_on_its_own():
    noise = np.random.default_rng(17).normal(scale=0.01, size=150)
    y = np.concatenate([np.zeros(100), np.full(20, 5.0), np.full(30, 1.0)]) + noise
    early = mean_shift.shift_at(y, 100, 100, 0, stop=120)
    late = mean_shift.shift_at(y, 100, 100, 0, stop=None)
    assert early["shift"] == pytest.approx(5.0, abs=0.05)
    assert early["n_post"] == 20 and late["n_post"] == 50
    assert late["shift"] == pytest.approx((20 * 5.0 + 30 * 1.0) / 50, abs=0.05)


def test_the_placebo_finds_the_planted_step_at_its_own_split_and_not_elsewhere():
    rng = np.random.default_rng(13)
    y = rng.normal(size=600)
    y[400:] += 4.0
    shift, z = mean_shift.placebo_shifts(y, 100, 100, 5)
    assert len(shift) == 600 - 200 + 1
    best = int(np.argmax(z))
    assert 100 + best == pytest.approx(400, abs=3)
    assert shift[best] == pytest.approx(4.0, abs=0.6)
    assert np.mean(z[:200] > 3) < 0.05


def test_the_placebo_of_flat_noise_is_centred():
    y = np.random.default_rng(14).normal(size=800)
    shift, z = mean_shift.placebo_shifts(y, 100, 50, 4)
    assert abs(shift.mean()) < 0.1
    assert abs(np.median(z)) < 0.5


def test_the_variance_ratio_interval_holds_the_planted_ratio_and_excludes_one():
    rng = np.random.default_rng(15)
    pre = rng.normal(scale=1.0, size=400)
    post = rng.normal(scale=2.0, size=150)
    lo, hi = mean_shift.sd_ratio_interval(post, pre, 5, 500, 1)
    assert lo < 2.0 < hi
    assert lo > 1.0


def test_the_variance_ratio_interval_of_equal_spreads_holds_one():
    rng = np.random.default_rng(16)
    lo, hi = mean_shift.sd_ratio_interval(
        rng.normal(size=300), rng.normal(size=300), 5, 500, 2
    )
    assert lo < 1.0 < hi


def test_the_two_break_flag_is_about_the_two_break_partition_and_not_the_one_break_one():
    """A large step far from the split and a smaller one at it: the best single break is the large one,
    so only the best pair has a break near the split."""
    path = np.zeros(N)
    path[100:] = 10.0
    path[300:] = 14.0
    out = [replicate(path, 1.0, [11, r]) for r in range(10)]
    assert all(o["near_m2"] for o in out)
    parts = bai_perron.partitions(
        path + np.random.default_rng(0).normal(size=N), 3, 0.1
    )
    assert abs(DAYS[parts["breaks"][1][0]] - 300.0) > 20.0


def test_simulated_rows_have_the_autocorrelation_and_variance_theory_gives():
    """For `u_t = 0.5 u_(t-1) - 0.3 u_(t-2) + e_t`, rho_1 = 0.5 / 1.3 and rho_2 = 0.5 rho_1 - 0.3, and
    the variance is 1.3 / ((1 + phi_2) ((1 - phi_2)^2 - phi_1^2)). A flipped sign or a swapped order
    of the coefficients changes both autocorrelations."""
    rows = mean_shift.simulate_rows(
        np.array([0.5, -0.3]), 1.0, 400, 3000, np.random.default_rng(18)
    )
    assert rows.shape == (3000, 400)
    centred = rows - rows.mean()
    rho = [
        float((centred[:, k:] * centred[:, : 400 - k]).mean() / centred.var())
        for k in (1, 2)
    ]
    assert rho[0] == pytest.approx(0.5 / 1.3, abs=0.02)
    assert rho[1] == pytest.approx(0.5 * 0.5 / 1.3 - 0.3, abs=0.02)
    assert rows.var() == pytest.approx(1.3 / (0.7 * 1.44), rel=0.03)


def test_the_two_bootstraps_of_the_variance_ratio_have_streams_of_their_own():
    """The same series as the two samples: if both were resampled from one stream the ratio would be 1 on
    every draw and the interval a point; independent streams give it the width of the sampling error."""
    x = np.random.default_rng(19).normal(size=300)
    lo, hi = mean_shift.sd_ratio_interval(x, x, 5, 400, [1, 2])
    assert lo < 1.0 < hi
    assert hi - lo > 0.08


def test_the_variance_ratio_interval_is_reproducible_from_its_seed_and_varies_with_it():
    rng = np.random.default_rng(20)
    post, pre = rng.normal(scale=2.0, size=150), rng.normal(size=300)
    a = mean_shift.sd_ratio_interval(post, pre, 5, 200, [3, 4])
    assert a == mean_shift.sd_ratio_interval(post, pre, 5, 200, [3, 4])
    assert a != mean_shift.sd_ratio_interval(post, pre, 5, 200, [3, 5])
