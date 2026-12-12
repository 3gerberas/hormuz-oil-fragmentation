"""Tests for the Bai-Perron search for breaks in a mean (core_lib.bai_perron), THS-44.

Every series is simulated with a planted answer, so these prove the method and not
today's output (`ARCHITECTURE.md` §9). The dynamic-programming search is checked
against brute force over every admissible partition of a short series, which is the
one check that cannot be fooled by a search that is merely plausible.
"""

from __future__ import annotations

import itertools

import numpy as np
import pytest

from core_lib import bai_perron


def brute_force(y, max_breaks, min_len):
    """The best SSR and breaks for each number of breaks, by trying every partition."""
    n = len(y)
    best = {}
    for m in range(max_breaks + 1):
        top = (np.inf, None)
        for cuts in itertools.combinations(range(min_len, n - min_len + 1), m):
            edges = [0, *cuts, n]
            if any(b - a < min_len for a, b in itertools.pairwise(edges)):
                continue
            ssr = sum(
                ((y[a:b] - y[a:b].mean()) ** 2).sum()
                for a, b in itertools.pairwise(edges)
            )
            if ssr < top[0]:
                top = (ssr, np.array(cuts, dtype=int))
        best[m] = top
    return best


@pytest.mark.parametrize("seed", range(5))
def test_the_search_finds_the_best_partition_for_every_number_of_breaks(seed):
    """Against every admissible partition of 40 observations with at least 5 in a
    regime: the same SSR, and the same break rows, for zero, one, two and three breaks."""
    rng = np.random.default_rng(seed)
    y = rng.normal(size=40) + np.repeat([0.0, 1.5, -0.5, 1.0], 10)
    got = bai_perron.partitions(y, max_breaks=3, trim=5 / 40)
    want = brute_force(y, 3, 5)
    for m in range(4):
        assert got["ssr"][m] == pytest.approx(want[m][0])
        assert list(got["breaks"][m]) == list(want[m][1])


def test_every_regime_is_at_least_the_trimmed_length():
    rng = np.random.default_rng(1)
    y = rng.normal(size=300) + np.repeat([0.0, 2.0, -1.0, 1.5, 0.0, 2.0], 50)
    for trim in (0.05, 0.10, 0.15):
        got = bai_perron.partitions(y, max_breaks=5, trim=trim)
        h = int(trim * 300)
        assert got["min_len"] == h
        for breaks in got["breaks"]:
            edges = [0, *breaks, 300]
            assert min(b - a for a, b in itertools.pairwise(edges)) >= h


def test_the_ssr_never_rises_with_more_breaks_and_zero_breaks_is_the_total():
    rng = np.random.default_rng(2)
    y = rng.normal(size=200)
    got = bai_perron.partitions(y, max_breaks=5, trim=0.10)
    assert got["ssr"][0] == pytest.approx(((y - y.mean()) ** 2).sum())
    assert (np.diff(got["ssr"]) <= 1e-9).all()
    assert len(got["breaks"][0]) == 0


def test_planted_breaks_are_found_and_bic_counts_them():
    """Two shifts, of three and then four standard deviations, at rows 100 and 220: BIC
    picks two and both breaks are within a few rows, in nearly every draw."""
    hits = counted = 0
    for seed in range(20):
        rng = np.random.default_rng(100 + seed)
        y = rng.normal(size=300) + np.repeat([0.0, 3.0, -1.0], [100, 120, 80])
        got = bai_perron.partitions(y, max_breaks=5, trim=0.10)
        m = int(np.argmin(bai_perron.bic(got["ssr"], len(y))))
        counted += m == 2
        if m == 2:
            hits += (
                abs(got["breaks"][2][0] - 100) <= 5
                and abs(got["breaks"][2][1] - 220) <= 5
            )
    assert counted >= 18
    assert hits == counted


def test_bic_picks_no_break_in_pure_noise_almost_always():
    picked = [
        int(
            np.argmin(
                bai_perron.bic(
                    bai_perron.partitions(
                        np.random.default_rng(300 + s).normal(size=300), 5, 0.10
                    )["ssr"],
                    300,
                )
            )
        )
        for s in range(20)
    ]
    assert sum(m == 0 for m in picked) >= 18


def test_a_row_is_the_first_of_the_new_regime():
    """A shift that starts at row 50 gives a break at 50, not 49 or 51."""
    y = np.r_[np.zeros(50), np.full(50, 10.0)]
    got = bai_perron.partitions(y + np.linspace(0, 1e-6, 100), max_breaks=1, trim=0.15)
    assert list(got["breaks"][1]) == [50]


def test_an_infeasible_trimming_fails_loudly():
    with pytest.raises(ValueError, match="regimes"):
        bai_perron.partitions(np.zeros(30), max_breaks=5, trim=0.25)


def ar1(rng, n, phi):
    shocks = rng.normal(size=n)
    out = np.zeros(n)
    for t in range(1, n):
        out[t] = phi * out[t - 1] + shocks[t]
    return out


def test_the_long_run_variance_of_white_noise_is_its_variance():
    u = np.random.default_rng(3).normal(scale=2.0, size=5000)
    assert bai_perron.long_run_variance(u) == pytest.approx(4.0, rel=0.10)


def test_the_long_run_variance_of_a_persistent_series_is_far_above_its_variance():
    """An AR(1) with coefficient 0.8 and unit shocks has variance 2.78 and long-run
    variance 1 / (1 - 0.8)^2 = 25: the gap that makes an iid test over-reject."""
    u = ar1(np.random.default_rng(4), 20000, 0.8)
    assert bai_perron.long_run_variance(u) == pytest.approx(25.0, rel=0.15)
    assert u.var() < 4


def test_sup_f_is_the_fall_in_ssr_over_the_breaks_and_the_long_run_variance():
    """With white noise and the long-run variance of the residual, the statistic for
    one break is (SSR0 - SSR1) / lrv, which a direct calculation reproduces."""
    rng = np.random.default_rng(5)
    y = rng.normal(size=200) + np.r_[np.zeros(100), np.full(100, 1.0)]
    parts = bai_perron.partitions(y, 3, 0.15)
    f = bai_perron.sup_f(y, parts)
    assert len(f) == 3
    resid = bai_perron.residuals(y, parts["breaks"][1])
    lrv = bai_perron.long_run_variance(resid)
    assert f[0] == pytest.approx((parts["ssr"][0] - parts["ssr"][1]) / lrv)
    assert f[1] == pytest.approx(
        (parts["ssr"][0] - parts["ssr"][2])
        / (
            2
            * bai_perron.long_run_variance(bai_perron.residuals(y, parts["breaks"][2]))
        )
    )


def test_the_residuals_remove_each_regime_mean():
    y = np.r_[np.full(10, 1.0), np.full(10, 5.0)] + np.tile([0.1, -0.1], 10)
    resid = bai_perron.residuals(y, np.array([10]))
    assert resid[:10].mean() == pytest.approx(0, abs=1e-12)
    assert resid[10:].mean() == pytest.approx(0, abs=1e-12)
    assert abs(resid).max() == pytest.approx(0.1)


def test_the_simulated_critical_values_are_reproducible_and_plausible():
    a = bai_perron.sup_f_critical_values(0.15, 5, n_obs=200, n_sim=300, seed=1)
    b = bai_perron.sup_f_critical_values(0.15, 5, n_obs=200, n_sim=300, seed=1)
    c = bai_perron.sup_f_critical_values(0.15, 5, n_obs=200, n_sim=300, seed=2)
    assert all((a[k] == b[k]).all() for k in a)
    assert not (a[0.05] == c[0.05]).all()
    # a supremum over break dates is larger than a chi-squared(1) 5 per cent value
    assert 3.84 < a[0.05][0] < 12
    # more breaks spread the same fall in SSR over more degrees of freedom
    assert (np.diff(a[0.05]) < 0).all()
    assert (a[0.01] > a[0.05]).all() and (a[0.05] > a[0.10]).all()


def test_sup_f_rejects_a_planted_break_and_does_not_over_reject_noise():
    """At most 6 of 40 pure-noise draws reject where about 2 are expected, and at least
    36 of 40 draws with a planted break do: a guard against a test that rejects too
    readily or too rarely, not a measure of its size, which notebook 13 simulates."""
    cv = bai_perron.sup_f_critical_values(0.15, 3, n_obs=200, n_sim=400, seed=7)
    rejected_noise = 0
    rejected_break = 0
    for s in range(40):
        rng = np.random.default_rng(500 + s)
        noise = rng.normal(size=200)
        rejected_noise += (
            bai_perron.sup_f(noise, bai_perron.partitions(noise, 3, 0.15))[0]
            > cv[0.05][0]
        )
        shifted = noise + np.r_[np.zeros(100), np.full(100, 1.0)]
        rejected_break += (
            bai_perron.sup_f(shifted, bai_perron.partitions(shifted, 3, 0.15))[0]
            > cv[0.05][0]
        )
    assert rejected_noise <= 6
    assert rejected_break >= 36


def test_serial_correlation_does_not_fool_sup_f_as_it_does_bic():
    """A persistent series with no break: BIC finds breaks in at least 20 of 30 draws, while
    sup-F scaled by the long-run variance rejects in at most 12 of 30. That bound is loose
    on purpose (the scaled test is somewhat oversized on a persistent series, 6 and 8 of 60
    in notebook 13, against 58 and 60 for BIC); the contrast is what is guarded."""
    cv = bai_perron.sup_f_critical_values(0.15, 3, n_obs=200, n_sim=400, seed=7)
    bic_breaks = f_rejects = 0
    for s in range(30):
        y = ar1(np.random.default_rng(900 + s), 400, 0.8)
        parts = bai_perron.partitions(y, 3, 0.15)
        bic_breaks += int(np.argmin(bai_perron.bic(parts["ssr"], 400))) > 0
        f_rejects += bai_perron.sup_f(y, parts)[0] > cv[0.05][0]
    assert bic_breaks >= 20
    assert f_rejects <= 12


def test_the_interval_quantile_matches_a_direct_simulation_of_the_argmax():
    """Bai (1997): the break date minus its estimate, scaled, is the argmax of a
    two-sided Brownian motion with drift -1/2 on each side. Simulate that argmax and
    its 90 per cent half-width must agree with the one the formula gives."""
    rng = np.random.default_rng(11)
    dt, reach, reps = 0.1, 40.0, 3000
    k = int(reach / dt)
    drift = 0.5 * dt * np.arange(1, k + 1)
    out = np.empty(reps)
    for r in range(reps):
        right = np.cumsum(rng.normal(scale=np.sqrt(dt), size=k)) - drift
        left = np.cumsum(rng.normal(scale=np.sqrt(dt), size=k)) - drift
        out[r] = (np.argmax(np.concatenate([left[::-1], [0.0], right])) - k) * dt
    assert bai_perron.break_date_halfwidth(0.90) == pytest.approx(
        np.quantile(np.abs(out), 0.90), rel=0.08
    )
    assert bai_perron.break_date_halfwidth(0.80) < bai_perron.break_date_halfwidth(0.90)
    assert bai_perron.break_date_halfwidth(0.90) < bai_perron.break_date_halfwidth(0.95)


def planted(rng, shift, scale=1.0, phi=0.0, n=400, at=200):
    noise = scale * (ar1(rng, n, phi) if phi else rng.normal(size=n))
    return noise + np.where(np.arange(n) >= at, shift, 0.0)


def covers(shift, scale, phi, reps=300):
    hit = 0
    for s in range(reps):
        y = planted(np.random.default_rng(7000 + s), shift, scale, phi)
        parts = bai_perron.partitions(y, 1, 0.15)
        lo, hi = bai_perron.break_date_intervals(y, parts["breaks"][1], level=0.90)[:2]
        hit += lo[0] <= 200 <= hi[0]
    return hit / reps


def test_a_90_per_cent_interval_covers_the_planted_break_about_90_per_cent_of_the_time():
    """Rounding the interval outward makes coverage a little above nominal, so the band
    is 85 to 98 per cent; with serially correlated errors it is the long-run variance
    that sets the width, and coverage is still close to nominal."""
    assert 0.85 <= covers(shift=1.5, scale=1.0, phi=0.0) <= 0.98
    assert 0.80 <= covers(shift=3.0, scale=1.0, phi=0.5) <= 0.98


def interval(y, breaks):
    return bai_perron.break_date_intervals(y, breaks, level=0.90)


def test_the_interval_is_the_break_plus_or_minus_q_sigma_squared_over_delta_squared():
    """Rebuilt by hand from the quantile, the long-run variance of the residuals and
    the shift, the interval is the one the function returns, to the row."""
    y = planted(np.random.default_rng(21), 1.5, scale=1.0)
    breaks = bai_perron.partitions(y, 1, 0.15)["breaks"][1]
    lo, hi, delta = interval(y, breaks)
    lrv = bai_perron.long_run_variance(bai_perron.residuals(y, breaks))
    half = bai_perron.break_date_halfwidth(0.90) * lrv / delta[0] ** 2
    assert delta[0] == pytest.approx(y[breaks[0] :].mean() - y[: breaks[0]].mean())
    assert lo[0] == int(np.floor(breaks[0] - half))
    assert hi[0] == int(np.ceil(breaks[0] + half))


def test_rescaling_the_series_changes_neither_the_breaks_nor_the_intervals():
    """Multiplying the series by 5 multiplies the shift by 5 and the long-run variance
    by 25, so sigma^2 / delta^2 is unchanged: a unit mix-up would show here."""
    y = planted(np.random.default_rng(22), 1.5, scale=1.0)
    for scale in (5.0, 0.01):
        breaks = bai_perron.partitions(y, 1, 0.15)["breaks"][1]
        scaled_breaks = bai_perron.partitions(scale * y, 1, 0.15)["breaks"][1]
        assert list(breaks) == list(scaled_breaks)
        assert list(interval(y, breaks)[0]) == list(
            interval(scale * y, scaled_breaks)[0]
        )
        assert list(interval(y, breaks)[1]) == list(
            interval(scale * y, scaled_breaks)[1]
        )


def test_a_larger_shift_gives_a_narrower_interval():
    base = np.random.default_rng(23).normal(size=400) * 3.0
    widths = []
    for shift in (1.5, 3.0, 6.0):
        y = base + np.where(np.arange(400) >= 200, shift, 0.0)
        breaks = bai_perron.partitions(y, 1, 0.15)["breaks"][1]
        lo, hi = interval(y, breaks)[:2]
        widths.append(hi[0] - lo[0])
    assert widths[0] > widths[1] > widths[2]


def test_the_intervals_contain_the_break_and_stay_inside_the_sample():
    y = planted(np.random.default_rng(31), 0.5, scale=3.0, n=120, at=60)
    breaks = bai_perron.partitions(y, 2, 0.15)["breaks"][2]
    lo, hi, delta = bai_perron.break_date_intervals(y, breaks, level=0.90)
    assert (lo <= breaks).all() and (breaks <= hi).all()
    assert (lo >= 0).all() and (hi <= 119).all()
    assert len(delta) == 2


def test_the_autoregressive_order_behind_the_long_run_variance_is_reported():
    """White noise needs no lag and a persistent series does; the value returned beside
    the order is the one `long_run_variance` gives."""
    white = np.random.default_rng(41).normal(size=5000)
    lrv, order = bai_perron.long_run_variance_order(white)
    assert order == 0
    assert lrv == pytest.approx(bai_perron.long_run_variance(white))
    persistent = ar1(np.random.default_rng(42), 20000, 0.8)
    lrv, order = bai_perron.long_run_variance_order(persistent)
    assert order >= 1
    assert lrv == pytest.approx(bai_perron.long_run_variance(persistent))
    assert bai_perron.long_run_variance_order(persistent, max_lags=0)[1] == 0


def ar1_series(seed, n, phi):
    from scipy.signal import lfilter

    e = np.random.default_rng(seed).normal(size=n + 300)
    return lfilter([1.0], [1.0, -phi], e)[300:]


def test_the_sup_f_critical_values_for_a_persistent_series_exceed_the_white_noise_ones():
    iid = bai_perron.sup_f_critical_values(0.15, 3, n_obs=250, n_sim=300, seed=1)
    ar = bai_perron.sup_f_critical_values_ar(
        0.15, 3, n_obs=250, n_sim=300, seed=1, phi=np.array([0.8])
    )
    assert (ar[0.05] > iid[0.05]).all()
    assert (ar[0.01] > ar[0.05]).all() and (ar[0.05] > ar[0.10]).all()


def test_the_white_noise_critical_values_overstate_the_evidence_for_persistent_noise_and_the_ar_ones_do_not():
    """With no break at all in an AR(0.8) series, the statistic compared with the white-noise value
    rejects far more than 5 per cent of the time, and with the simulated one about 5 per cent."""
    iid = bai_perron.sup_f_critical_values(0.15, 1, n_obs=250, n_sim=300, seed=2)
    ar = bai_perron.sup_f_critical_values_ar(
        0.15, 1, n_obs=250, n_sim=400, seed=2, phi=np.array([0.8])
    )
    stats = []
    for seed in range(300):
        y = ar1_series(1000 + seed, 250, 0.8)
        stats.append(bai_perron.sup_f(y, bai_perron.partitions(y, 1, 0.15))[0])
    stats = np.array(stats)
    assert np.mean(stats > iid[0.05][0]) > 0.09
    assert np.mean(stats > ar[0.05][0]) == pytest.approx(0.05, abs=0.04)


def test_the_persistent_critical_values_are_reproducible_from_the_seed():
    kw = {
        "trim": 0.15,
        "max_breaks": 2,
        "n_obs": 150,
        "n_sim": 40,
        "phi": np.array([0.5]),
    }
    a = bai_perron.sup_f_critical_values_ar(seed=3, **kw)
    assert np.array_equal(
        a[0.05], bai_perron.sup_f_critical_values_ar(seed=3, **kw)[0.05]
    )
    assert not np.array_equal(
        a[0.05], bai_perron.sup_f_critical_values_ar(seed=4, **kw)[0.05]
    )
