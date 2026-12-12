"""Tests for the band threshold autoregression (core_lib.threshold), THS-48.

Every series is simulated with a planted band, so these prove the method and not today's
output (`ARCHITECTURE.md` §9). The planted process reverts to the band's edge, not to
zero, which is the case where pooling the two outer sides biases the threshold upward
(knowledge base I8): a regression that fails to give each side its own intercept fails
here.
"""

from __future__ import annotations

import numpy as np
import pytest
import statsmodels.api as sm

import config
from core_lib import threshold

BAND = 2.5
RHO = -0.2
N = 2000
DRAWS = 20
#: The Dickey-Fuller 5 per cent value for a regression with a constant, which is a
#: conservative bound for t1 and t2 under threshold effects (Fattouh 2010).
DF_5 = -2.86


def band_process(rng, size=N, band=BAND, rho=RHO):
    """A random walk inside `[-band, band]` that reverts to the nearest edge outside."""
    z = np.zeros(size)
    for t in range(1, size):
        g = z[t - 1]
        pull = rho * (g - np.sign(g) * band) if abs(g) > band else 0.0
        z[t] = g + pull + rng.normal()
    return z


def fits(make, **kwargs):
    rng = np.random.default_rng(config.SEED)
    return [threshold.search(make(rng), **kwargs) for _ in range(DRAWS)]


def test_the_band_is_found_when_the_process_reverts_to_its_edge():
    """The mean estimate over twenty draws is within 0.4 of the planted 2.5 (it is 2.55). One
    constant for both outer sides gives 3.28 on these draws, so this fails if the sides lose
    their own constants; the looser bound of a third of the band let that through."""
    found = [r["lam"] for r in fits(band_process, k=1, m=1)]
    assert abs(np.mean(found) - BAND) < 0.4


def test_the_inside_is_a_random_walk_and_the_outside_reverts():
    """rho_in is near zero and rho_out near the planted -0.2, and against the Dickey-Fuller
    5 per cent value the outside rejects a unit root in at least 65 per cent of 20 draws and
    the inside in at most 25. This process has power of about 85 per cent outside and the
    size of the test inside: over six seeds the shares were 80 to 95 and 0 to 20 per cent."""
    results = fits(band_process, k=1, m=1)
    assert abs(np.mean([r["rho_out"] for r in results]) - RHO) < 0.05
    assert abs(np.mean([r["rho_in"] for r in results])) < 0.05
    assert np.mean([r["t_out"] < DF_5 for r in results]) >= 0.65
    assert np.mean([r["t_in"] < DF_5 for r in results]) <= 0.25


def test_every_regime_holds_its_trimmed_share_of_the_rows():
    """The search keeps the inside between 10 and 90 per cent of the rows, the pre-registered
    trimming, which holds the outside (the two sides together) to the same range; the three
    counts add up to the rows used, and on this symmetric band neither side is empty."""
    for r in fits(band_process, k=1, m=1):
        n = r["n_low"] + r["n_in"] + r["n_high"]
        assert n == r["nobs"]
        assert 0.10 <= r["n_in"] / n <= 0.90
        assert r["n_low"] > 0 and r["n_high"] > 0


@pytest.mark.parametrize("m", [1, 2, 3])
def test_the_first_larger_of_the_lags_and_the_delay_rows_are_dropped(m):
    """The row count is the series length less one less the larger of the lags and the delay,
    so delays up to the lag count share one sample and a longer delay loses a row (with two
    lags, 1997 rows at delays 1 and 2 and 1996 at delay 3): a table over delays says how many
    rows each used."""
    z = band_process(np.random.default_rng(config.SEED + 1))
    r = threshold.search(z, k=2, m=m)
    assert r["m"] == m and r["k"] == 2
    assert r["nobs"] == len(z) - 1 - max(2, m)
    assert r["nobs"] == {1: 1997, 2: 1997, 3: 1996}[m]


SHORT = 600
GRID = 40
REPS = 99


def linear_ar(rng, size=SHORT, phi=0.9):
    """A stationary autoregression with no threshold."""
    z = np.zeros(size)
    for t in range(1, size):
        z[t] = phi * z[t - 1] + rng.normal()
    return z


def strong_band(rng, size=SHORT):
    return band_process(rng, size, band=2.0, rho=-0.3)


def linearity_p(make, draws, scheme):
    """The bootstrap p-value of linearity for `draws` series from `make`."""
    rng = np.random.default_rng(config.SEED + 1)
    out = []
    for _ in range(draws):
        z = make(rng)
        seen = threshold.statistics(z, k=1, m=1, grid=GRID)
        nulls = [
            threshold.null_statistics(z, 1, 1, scheme, rng, grid=GRID)
            for _ in range(REPS)
        ]
        out.append(threshold.p_value(seen["sup_wald"], [n["sup_wald"] for n in nulls]))
    return np.array(out)


@pytest.mark.parametrize("scheme", ["stationary", "unit_root"])
def test_linearity_is_rejected_for_a_band_and_held_for_a_linear_series(scheme):
    """A strong planted band rejects linearity at 5 per cent in at least 8 of 10 series, a
    linear autoregression in at most 2 (size 5 per cent, so three or more is a 1 per cent
    event), under either bootstrap scheme."""
    assert (linearity_p(strong_band, 10, scheme) < 0.05).sum() >= 8
    assert (linearity_p(linear_ar, 10, scheme) < 0.05).sum() <= 2


def test_the_statistics_are_non_negative_and_the_partial_unit_root_pair_is_reported():
    z = strong_band(np.random.default_rng(config.SEED + 3))
    seen = threshold.statistics(z, k=1, m=1, grid=GRID)
    assert seen["sup_wald"] > 0 and seen["r2"] >= 0
    assert seen["t_in"] == seen["fit"]["t_in"] and seen["t_out"] == seen["fit"]["t_out"]


def test_a_p_value_counts_the_nulls_at_least_as_large_and_never_returns_zero():
    assert threshold.p_value(5.0, [1.0, 2.0, 6.0, 7.0]) == pytest.approx(3 / 5)
    assert threshold.p_value(9.0, [1.0, 2.0]) == pytest.approx(1 / 3)


def wald_rejections(make, draws):
    """For each of the three decomposition tests, the share of `draws` series whose bootstrap
    p-value is under 5 per cent."""
    rng = np.random.default_rng(config.SEED + 2)
    hits = dict.fromkeys(("level", "lags", "intercept"), 0)
    for _ in range(draws):
        z = make(rng)
        seen = threshold.statistics(z, k=1, m=1, grid=GRID)
        nulls = [
            threshold.null_statistics(z, 1, 1, "stationary", rng, grid=GRID)["wald"]
            for _ in range(REPS)
        ]
        for name in hits:
            p = threshold.p_value(seen["wald"][name], [n[name] for n in nulls])
            hits[name] += p < 0.05
    return {name: count / draws for name, count in hits.items()}


def test_the_decomposition_finds_the_slope_and_the_constants_and_not_a_lag_effect():
    """The planted band changes the slope and the constants between the regimes and has no lag
    dependence at all: the level and constant tests reject in a fifth or more of 20 series
    (their power at 600 rows is about 40 and 50 per cent) and the lag test in at most 15 per
    cent. The chi-squared reference is not used: on a linear series it rejects 20 to 30 per
    cent of the time at a nominal 5."""
    rates = wald_rejections(strong_band, 20)
    assert rates["level"] >= 0.20 and rates["intercept"] >= 0.20
    assert rates["lags"] <= 0.15


def test_the_decomposition_holds_its_size_on_a_linear_series():
    """A linear autoregression has the same coefficients in every regime, so each of the three
    tests rejects in at most 15 per cent of 20 series."""
    assert max(wald_rejections(linear_ar, 20).values()) <= 0.15


def test_the_bootstrap_interval_for_the_threshold_covers_the_planted_one_and_is_ordered():
    """Percentile intervals of 79 draws from 12 series with a planted threshold of 2.0 hold it in
    at least 8 (nominal 90 per cent; a percentile bootstrap of a threshold under-covers, which is
    why the bar is 8 and not 11) and the lower end is below the upper."""
    rng = np.random.default_rng(config.SEED + 3)
    held = 0
    for _ in range(12):
        z = band_process(rng, SHORT, band=2.0, rho=-0.3)
        found = threshold.search(z, k=1, m=1, grid=GRID)
        draws = [threshold.lam_draw(z, found, rng, grid=GRID) for _ in range(79)]
        low, high = threshold.interval(draws)
        assert low < high
        held += low <= 2.0 <= high
    assert held >= 8


def test_the_unit_root_scheme_builds_a_random_walk_and_the_stationary_scheme_does_not():
    """On a persistent but stationary autoregression (phi 0.9, so the level slope is about
    -0.1) the stationary scheme's draws keep that reversion and the Wald statistic of a zero
    level slope is large; the unit-root scheme leaves the level out and sums, so the statistic is
    small (the ratio of the medians was 2.4 to 3.9 over five seeds, and about 1 if the scheme kept
    the level). Guards the unit-root scheme from quietly keeping the lagged level."""
    rng = np.random.default_rng(config.SEED + 8)
    z = linear_ar(rng, SHORT, phi=0.9)

    def middle(scheme):
        draws = [
            threshold.null_statistics(z, 1, 1, scheme, rng, grid=GRID)["r2"]
            for _ in range(40)
        ]
        return np.median(draws)

    assert middle("stationary") > 2 * middle("unit_root")


def test_the_slope_estimates_and_t_statistics_match_an_independent_regression():
    """`rho_in` and `rho_out`, their t statistics, `sup_wald` and `r2` equal those of ordinary
    regressions whose columns are built here, row by row, from the definition: the delay is the
    number of periods the gate lies behind z_t, `r2` leaves the two level slopes out and
    `sup_wald` replaces every regime by one. Guards the column order, the standard errors and
    the restricted models that `fit` and `statistics` use."""
    z = band_process(np.random.default_rng(config.SEED + 5), 800)
    k, m = 1, 2
    seen = threshold.statistics(z, k=k, m=m, grid=GRID)
    found = seen["fit"]
    lam = found["lam"]
    y, x = [], []
    levels, lags = [], []
    for t in range(max(k, m) + 1, len(z)):
        gate, level, lag = z[t - m], z[t - 1], z[t - 1] - z[t - 2]
        low, high = gate < -lam, gate > lam
        inside = not (low or high)
        y.append(z[t] - z[t - 1])
        levels.append(level)
        lags.append(lag)
        x.append(
            [low, inside, high, level * inside, level * (not inside)]
            + [lag * inside, lag * (not inside)]
        )
    fitted = sm.OLS(np.array(y), np.array(x, dtype=float)).fit()
    no_slopes = sm.OLS(np.array(y), np.array(x, dtype=float)[:, [0, 1, 2, 5, 6]]).fit()
    linear = sm.OLS(np.array(y), np.column_stack([np.ones(len(y)), levels, lags])).fit()
    assert seen["r2"] == pytest.approx(
        len(y) * (no_slopes.ssr - fitted.ssr) / fitted.ssr
    )
    assert seen["sup_wald"] == pytest.approx(
        len(y) * (linear.ssr - fitted.ssr) / fitted.ssr
    )
    assert found["nobs"] == len(y)
    assert found["rho_in"] == pytest.approx(fitted.params[3])
    assert found["rho_out"] == pytest.approx(fitted.params[4])
    assert found["t_in"] == pytest.approx(fitted.tvalues[3])
    assert found["t_out"] == pytest.approx(fitted.tvalues[4])


@pytest.mark.parametrize("m", [2, 3, 4])
def test_the_switching_variable_is_the_level_lagged_by_the_delay_less_one(m):
    """The regression explains dz_t by the level z_{t-1} and switches on z_{t-m}, so the gate
    is the level m - 1 rows earlier. A search that ignored the delay would return the level."""
    z = band_process(np.random.default_rng(config.SEED + 2), 300)
    _, level, _, gate = threshold.rows(z, k=3, m=m)
    assert np.array_equal(gate[m - 1 :], level[: len(level) - (m - 1)])
    assert not np.array_equal(gate, level)


def synthetic_fit(*coef):
    """A fit with the seven coefficients of one lag, an identity covariance of 0.01."""
    return {
        "coef": np.array(coef, dtype=float),
        "cov": 0.01 * np.eye(len(coef)),
        "n_low": 1,
        "n_high": 1,
    }


def test_the_decomposition_tests_each_group_against_the_other_regime():
    """With coefficients and covariance chosen by hand: a slope of 0.5 inside and 0 outside has
    Wald 0.25 / 0.02, equal lagged changes give 0 and equal constants give 0; and a lag
    coefficient of 0.5 inside against 0 outside is 12.5, not 25, which is what comparing it
    with zero would give. Constants (0.5, 0, 0) leave two restrictions, 0.5 and 0, whose
    statistic is 0.25 * 0.02 / 0.0003."""
    slope = threshold.decomposition(synthetic_fit(0, 0, 0, 0.5, 0, 0.3, 0.3))
    assert slope["level"] == pytest.approx(12.5)
    assert slope["lags"] == pytest.approx(0, abs=1e-9)
    assert slope["intercept"] == pytest.approx(0, abs=1e-9)
    lags = threshold.decomposition(synthetic_fit(0, 0, 0, 0, 0, 0.5, 0))
    assert lags["lags"] == pytest.approx(12.5)
    constants = threshold.decomposition(synthetic_fit(0.5, 0, 0, 0, 0, 0, 0))
    assert constants["intercept"] == pytest.approx(0.25 * 0.02 / 0.0003)


def test_the_intercept_test_ignores_an_outer_side_that_is_empty():
    """A random walk started at 30 never goes below the band, so the below-band constant is a
    placeholder zero. The test must compare the inside constant with the one populated outer
    constant and not with that zero (6.6 against 2.3 on this series)."""
    z = 30 + np.cumsum(np.random.default_rng(config.SEED + 5).normal(size=300))
    found = threshold.search(z, k=1, m=1)
    assert found["n_low"] == 0 and found["n_high"] > 0
    cov = found["cov"]
    gap = found["coef"][2] - found["coef"][1]
    expected = gap**2 / (cov[2, 2] + cov[1, 1] - 2 * cov[1, 2])
    assert threshold.decomposition(found)["intercept"] == pytest.approx(expected)


def test_resampling_in_blocks_keeps_neighbours_together_and_a_block_of_one_does_not():
    """Resampling the residuals 0, 1, ..., 1999: with a block length of one the next draw is the
    next residual in about 0 per cent of cases; with a mean block of 20 in about 95."""
    residuals = np.arange(2000.0)
    rng = np.random.default_rng(config.SEED + 2)

    def kept(block):
        return np.mean(np.diff(threshold.resample(residuals, rng, block)) == 1)

    assert kept(1) < 0.05
    assert kept(20) > 0.85


def test_the_bootstraps_pass_their_block_length_to_the_resampling(monkeypatch):
    """The null draws and the threshold draw hand `block` to `resample`, so a stage can lead at
    `config.BLOCK` and report the independent resampling (a block of one) beside it."""
    blocks = []
    real = threshold.resample

    def record(residuals, rng, block=1):
        blocks.append(block)
        return real(residuals, rng, block)

    monkeypatch.setattr(threshold, "resample", record)
    rng = np.random.default_rng(config.SEED + 4)
    z = strong_band(rng)
    found = threshold.search(z, k=1, m=1, grid=GRID)
    threshold.null_statistics(z, 1, 1, "stationary", rng, grid=GRID, block=20)
    threshold.lam_draw(z, found, rng, grid=GRID, block=20)
    threshold.null_statistics(z, 1, 1, "unit_root", rng, grid=GRID)
    assert blocks == [20, 20, 1]


@pytest.mark.parametrize(("start", "edge"), [(8.0, 2.0), (-8.0, -2.0)])
def test_a_noiseless_band_series_settles_at_the_edge_its_constants_imply(start, edge):
    """Outside the band the model is dz = c + rho z with rho -0.5 and a constant of 1 above and
    -1 below: with no shocks a series started far outside settles at c / -rho = 2, the band
    edge, on whichever side it began. Ignoring the outer constants would settle it at zero."""
    fitted = {"k": 1, "m": 1, "lam": 1.5, "coef": np.array([-1, 0, 1, 0, -0.5, 0, 0.0])}
    z = np.full(80, start)
    star = threshold.simulate_band(z, fitted, np.zeros(len(z) - 2))
    assert star[-1] == pytest.approx(edge, abs=1e-3)


def lagged_changes(rng, size=N, slope=-0.05, phi=(0.5, -0.3)):
    """A mean-reverting series whose change depends on the two changes before it, so the
    right lag count is the number of non-zero entries of `phi`."""
    z = np.zeros(size)
    for t in range(3, size):
        change = (
            slope * z[t - 1]
            + phi[0] * (z[t - 1] - z[t - 2])
            + phi[1] * (z[t - 2] - z[t - 3])
        )
        z[t] = z[t - 1] + change + rng.normal()
    return z


def test_lag_selection_finds_the_planted_lags():
    """With two lagged changes planted, the Schwarz criterion picks two in at least 90 per
    cent of 20 series and the Akaike criterion never picks fewer, picking exactly two in at
    least half (over six seeds: 100 per cent, 70 to 90 per cent); with none planted, the
    Schwarz criterion picks none in at least 90 per cent (100 per cent over six seeds)."""
    rng = np.random.default_rng(config.SEED + 6)
    two = [threshold.select_lag(lagged_changes(rng), kmax=6) for _ in range(20)]
    assert np.mean([r["bic"] == 2 for r in two]) >= 0.9
    assert min(r["aic"] for r in two) >= 2
    assert np.mean([r["aic"] == 2 for r in two]) >= 0.5
    none = [
        threshold.select_lag(lagged_changes(rng, phi=(0, 0)), kmax=6) for _ in range(20)
    ]
    assert np.mean([r["bic"] == 0 for r in none]) >= 0.9


def test_lag_selection_agrees_with_an_independent_information_criterion():
    """On the rows every lag count can use (those from `kmax` on), `select_lag` picks the
    count that minimises the information criterion statsmodels reports for the same
    regression, for both criteria. Guards the penalty, the sample and the lag columns."""
    rng = np.random.default_rng(config.SEED + 7)
    for _ in range(10):
        z = lagged_changes(rng, 600, phi=(0.3, 0.1))
        kmax = 5
        dz = np.diff(z)
        y = dz[kmax:]
        aic, bic = [], []
        for k in range(kmax + 1):
            columns = [np.ones(len(y)), z[kmax:-1]]
            columns += [dz[kmax - j : len(dz) - j] for j in range(1, k + 1)]
            fitted = sm.OLS(y, np.column_stack(columns)).fit()
            aic.append(fitted.aic)
            bic.append(fitted.bic)
        chosen = threshold.select_lag(z, kmax)
        assert chosen["aic"] == int(np.argmin(aic))
        assert chosen["bic"] == int(np.argmin(bic))


def asymmetric_band(rng, size=N, low=-1.5, high=3.0, rho=-0.3):
    """A random walk inside `[low, high]` that reverts to the nearest edge outside it."""
    z = np.zeros(size)
    for t in range(1, size):
        g = z[t - 1]
        edge = np.clip(g, low, high)
        z[t] = g + rho * (g - edge) + rng.normal()
    return z


def test_the_unrestricted_fit_finds_an_asymmetric_band():
    """A band from -1.5 to 3 is not symmetric about zero. Over 20 series the lower threshold is
    below zero and the upper above it in at least 75 per cent, the lower is nearer to zero than
    the upper in at least 65, and the mean width is within 1.5 of the planted 4.5; the outer
    slopes average within 0.1 of the planted -0.3, the inside slope within 0.2 of zero and each
    outer slope at least 0.08 below it (the means over six seeds: -0.27 to -0.34, -0.01 to
    -0.15, gaps of 0.12 or more). Over six seeds the shares were 85 to 100 and 75 to 95 per cent and the width 3.7 to 4.2: it reads
    low because the 10/90 trimming caps the upper threshold near the 90th percentile of the
    series, which sits below the planted 3."""
    rng = np.random.default_rng(config.SEED + 8)
    found = [threshold.unrestricted(asymmetric_band(rng), k=1, m=1) for _ in range(20)]
    assert np.mean([r["lam1"] < 0 < r["lam2"] for r in found]) >= 0.75
    assert np.mean([-r["lam1"] < r["lam2"] for r in found]) >= 0.65
    assert abs(np.mean([r["lam2"] - r["lam1"] for r in found]) - 4.5) < 1.5
    low, mid, high = (
        np.mean([r[k] for r in found]) for k in ("rho_low", "rho_mid", "rho_high")
    )
    assert abs(low + 0.3) < 0.1 and abs(high + 0.3) < 0.1
    assert abs(mid) < 0.2 and low < mid - 0.08 and high < mid - 0.08


def test_the_unrestricted_fit_reports_ordered_thresholds_and_its_regimes():
    """The thresholds are ordered, the width is their difference, the three regime counts add
    up to the rows used, and the inside holds the bulk of a series that is a random walk
    there; each regime has its own slope."""
    z = asymmetric_band(np.random.default_rng(config.SEED + 9))
    r = threshold.unrestricted(z, k=1, m=1)
    assert r["lam1"] < r["lam2"]
    assert r["width"] == pytest.approx(r["lam2"] - r["lam1"])
    assert r["n_low"] + r["n_mid"] + r["n_high"] == r["nobs"]
    assert min(r["n_low"], r["n_mid"], r["n_high"]) >= threshold.MIN_OBS
    assert set(r) >= {"rho_low", "rho_mid", "rho_high"}


def test_the_unrestricted_regime_slopes_match_a_regression_in_each_regime():
    """Each regime's slope equals that of an ordinary regression on that regime's rows, built
    here from the definition (the gate is the series two periods before z_t, with one lag).
    The constant and the slope of a regime differ on real data, so reading the wrong column
    or the wrong regime fails here."""
    z = asymmetric_band(np.random.default_rng(config.SEED + 10), 1200)
    k, m = 1, 2
    r = threshold.unrestricted(z, k=k, m=m)
    gate, y, x = [], [], []
    for t in range(max(k, m) + 1, len(z)):
        gate.append(z[t - m])
        y.append(z[t] - z[t - 1])
        x.append([1.0, z[t - 1], z[t - 1] - z[t - 2]])
    gate, y, x = np.array(gate), np.array(y), np.array(x)
    regimes = {
        "low": gate < r["lam1"],
        "mid": (gate >= r["lam1"]) & (gate <= r["lam2"]),
        "high": gate > r["lam2"],
    }
    assert r["nobs"] == len(y)
    for name, mask in regimes.items():
        assert r[f"n_{name}"] == mask.sum()
        assert r[f"rho_{name}"] == pytest.approx(
            sm.OLS(y[mask], x[mask]).fit().params[1]
        )


def test_the_unrestricted_thresholds_stay_between_the_trimming_quantiles():
    """Both thresholds lie between the 10th and 90th percentile of the switching variable, the
    pre-registered trimming, in each of 20 series. The planted upper edge, 3, is above the 90th
    percentile of the series, so an untrimmed search would put it there."""
    rng = np.random.default_rng(config.SEED + 11)
    for _ in range(20):
        z = asymmetric_band(rng)
        gate = threshold.rows(z, 1, 1)[3]
        r = threshold.unrestricted(z, k=1, m=1)
        assert (
            np.quantile(gate, 0.10) <= r["lam1"] <= r["lam2"] <= np.quantile(gate, 0.90)
        )


def test_a_threshold_draw_is_the_best_threshold_of_the_simulated_series_and_fits_nothing(
    monkeypatch,
):
    """A draw of the threshold needs only the threshold that minimises the residual sum of squares
    of the simulated series, so it does not fit the regression: `fit` is never called (a fit on a
    degenerate simulated series divides by a zero standard error), and the draw equals the threshold
    `search` finds on the same series."""
    rng = np.random.default_rng(config.SEED + 12)
    z = strong_band(rng)
    found = threshold.search(z, k=1, m=1, grid=GRID)
    y, level, lags, switch = threshold.rows(z, 1, 1)
    residuals = y - threshold.design(level, lags, switch, found["lam"]) @ found["coef"]
    star = threshold.simulate_band(
        z, found, threshold.resample(residuals, np.random.default_rng(7))
    )
    expected = threshold.search(star, 1, 1, grid=GRID)["lam"]

    def refuse(*args, **kwargs):
        raise AssertionError("the draw fitted a regression")

    monkeypatch.setattr(threshold, "fit", refuse)
    drawn = threshold.lam_draw(z, found, np.random.default_rng(7), grid=GRID)
    assert drawn == expected


def reference_profile(z, k, m, trim, grid, min_obs):
    """The residual sum of squares at every candidate threshold by a full regression at each, as
    `profile` computed them before it used running sums. Kept here as the answer it must equal."""
    y, level, lags, switch = threshold.rows(z, k, m)
    tried, sums = [], []
    for lam in threshold.candidates(switch, trim, grid):
        low, inside, high = threshold.regimes(switch, lam)
        if min(inside.sum(), (low | high).sum()) < min_obs:
            continue
        x = threshold.design(level, lags, switch, lam)
        residual = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
        tried.append(lam)
        sums.append(float(residual @ residual))
    return np.array(tried), np.array(sums)


def profile_cases():
    """Series that exercise the profile: a band, a linear series, and a random walk started far
    from zero, which never goes below the band (an empty side), at several lags and delays."""
    rng = np.random.default_rng(config.SEED + 13)
    series = {
        "band": band_process(rng, 700),
        "linear": linear_ar(rng, 700),
        "one-sided": 30 + np.cumsum(rng.normal(size=300)),
    }
    return [
        (name, z, k, m, grid)
        for name, z in series.items()
        for k, m in ((0, 1), (1, 1), (3, 2), (2, 4))
        for grid in (None, 40)
    ]


@pytest.mark.parametrize(
    ("name", "z", "k", "m", "grid"),
    profile_cases(),
    ids=lambda v: v if isinstance(v, str) else None,
)
def test_the_profile_equals_a_full_regression_at_every_threshold(name, z, k, m, grid):
    """For every candidate threshold the residual sum of squares from the running sums equals that
    of a full regression to eight digits, the same thresholds are tried, and the best is the same."""
    tried, sums = threshold.profile(z, k, m, 0.10, grid)
    want_tried, want_sums = reference_profile(z, k, m, 0.10, grid, threshold.MIN_OBS)
    assert np.array_equal(tried, want_tried)
    assert sums == pytest.approx(want_sums, rel=1e-8)
    assert np.argmin(sums) == np.argmin(want_sums)


def test_the_profile_fits_no_regression_for_each_candidate(monkeypatch):
    """The running sums replace one regression per threshold; `_ols`, which fits one, is not called."""

    def refuse(*args, **kwargs):
        raise AssertionError("the profile fitted a regression")

    monkeypatch.setattr(threshold, "_ols", refuse)
    z = band_process(np.random.default_rng(config.SEED + 14), 400)
    tried, sums = threshold.profile(z, 1, 1, 0.10, 40)
    assert len(tried) == len(sums) > 0


def reference_recurse(z, k, start, intercept, rho, alphas, shocks):
    """The recursion of the null draws, element by element, as it was written before it kept a
    list of the latest changes. Kept here as the answer the faster loop must equal."""
    out = np.empty(len(z))
    out[: start + 1] = z[: start + 1]
    for t in range(start + 1, len(z)):
        lagged = sum(alphas[j] * (out[t - 1 - j] - out[t - 2 - j]) for j in range(k))
        out[t] = (
            out[t - 1] + intercept + rho * out[t - 1] + lagged + shocks[t - start - 1]
        )
    return out


def reference_simulate_band(z, fitted, shocks):
    """`simulate_band` element by element, as it was written before it kept a list of the latest
    changes."""
    k, m, lam = fitted["k"], fitted["m"], fitted["lam"]
    c, rho, alphas = fitted["coef"][:3], fitted["coef"][3:5], fitted["coef"][5:]
    start = max(k, m)
    star = z.copy()
    for t in range(start + 1, len(z)):
        gate = star[t - m]
        side = 0 if gate < -lam else (2 if gate > lam else 1)
        inner = side == 1
        lagged = sum(
            alphas[j + (0 if inner else k)] * (star[t - 1 - j] - star[t - 2 - j])
            for j in range(k)
        )
        star[t] = star[t - 1] + c[side] + rho[0 if inner else 1] * star[t - 1] + lagged
        star[t] += shocks[t - start - 1]
    return star


@pytest.mark.parametrize(("k", "m"), [(0, 1), (1, 1), (3, 2), (2, 4)])
def test_the_null_recursion_equals_the_element_by_element_one(k, m):
    rng = np.random.default_rng(config.SEED + 15)
    z = band_process(rng, 300)
    start = max(k, m)
    alphas = rng.normal(scale=0.2, size=k)
    shocks = rng.normal(size=len(z) - 1 - start)
    got = threshold._recurse(z, k, start, 0.05, -0.1, alphas, shocks)
    want = reference_recurse(z, k, start, 0.05, -0.1, alphas, shocks)
    assert got == pytest.approx(want, rel=1e-12, abs=1e-12)


@pytest.mark.parametrize(("k", "m"), [(0, 1), (1, 1), (3, 2), (2, 4)])
def test_the_band_simulation_equals_the_element_by_element_one(k, m):
    """With a different constant, slope and lagged changes in every regime, so a swapped column or a
    stale list of changes shows."""
    rng = np.random.default_rng(config.SEED + 16)
    z = band_process(rng, 300)
    coef = np.concatenate(
        [[-0.6, 0.0, 0.7, -0.05, -0.4], rng.normal(scale=0.15, size=2 * k)]
    )
    fitted = {"k": k, "m": m, "lam": 1.5, "coef": coef}
    shocks = rng.normal(size=len(z) - 1 - max(k, m))
    got = threshold.simulate_band(z, fitted, shocks)
    assert got == pytest.approx(reference_simulate_band(z, fitted, shocks), rel=1e-12)


def test_a_simulated_series_that_runs_away_gives_no_threshold():
    """When the fitted model is unstable the simulated series leaves any range the data had, and a
    threshold estimated on it means nothing. A draw whose series passes `limit` times the observed
    range returns nan, a stable model returns a threshold, and the limit is the caller's: a stable
    series is dropped too under a limit of a thousandth of the range."""
    rng = np.random.default_rng(config.SEED + 17)
    z = band_process(rng, 400)
    found = threshold.search(z, k=1, m=1, grid=GRID)
    stable = threshold.lam_draw(z, found, np.random.default_rng(1), grid=GRID)
    assert np.isfinite(stable)
    unstable = {**found, "coef": found["coef"].copy()}
    unstable["coef"][4] = 0.6
    assert np.isnan(
        threshold.lam_draw(z, unstable, np.random.default_rng(1), grid=GRID)
    )
    assert np.isnan(
        threshold.lam_draw(z, found, np.random.default_rng(1), grid=GRID, limit=0.001)
    )


def test_the_profile_skips_thresholds_that_leave_a_regime_too_small():
    """With 200 rows required inside and outside of a 700-row series, the thresholds near either end
    of the 10/90 range are not tried: the same ones as a full regression would try, and fewer than
    with the default."""
    z = band_process(np.random.default_rng(config.SEED + 18), 700)
    tried, sums = threshold.profile(z, 1, 1, 0.10, None, min_obs=200)
    want_tried, want_sums = reference_profile(z, 1, 1, 0.10, None, 200)
    assert np.array_equal(tried, want_tried)
    assert sums == pytest.approx(want_sums, rel=1e-8)
    assert len(tried) < len(threshold.profile(z, 1, 1, 0.10, None)[0])
