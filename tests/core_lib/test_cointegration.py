"""Tests for lag order, the Johansen trace test and its correction
(core_lib.cointegration), THS-34.

Every system here is simulated with a known answer, so these prove the method
and not today's output (`ARCHITECTURE.md` §9). The trace test has a 5 per cent
size and finite power, so, as in `test_integration`, a test asks for the right
answer in most draws and for the wrong extreme in none.
"""

from __future__ import annotations

import numpy as np
import pytest
from scipy.optimize import minimize
from scipy.stats import chi2, norm
from statsmodels.tsa.vector_ar.vecm import VECM

from core_lib import cointegration
from tests.simulated import (
    ALPHA,
    BETA,
    adjusting_system,
    draws,
    one_cointegrating_relation,
)

N = 300
DRAWS = 30


def independent_walks(rng, size: int) -> np.ndarray:
    """Three unrelated random walks. Rank 0."""
    return np.cumsum(rng.normal(size=(size, 3)), axis=0)


def stationary_system(rng, size):
    """Three stationary AR(1)s. Full rank, 3."""
    y = np.zeros((size, 3))
    shocks = rng.normal(size=(size, 3))
    for t in range(1, size):
        y[t] = 0.4 * y[t - 1] + shocks[t]
    return y


def var(rng, size, a1, a2=0.0):
    """Three independent series, each AR(2) with the given coefficients."""
    y = np.zeros((size, 3))
    shocks = rng.normal(size=(size, 3))
    for t in range(2, size):
        y[t] = a1 * y[t - 1] + a2 * y[t - 2] + shocks[t]
    return y


def rank_of(y, k_ar_diff=1):
    t = cointegration.johansen_trace(y, k_ar_diff)
    return cointegration.rank_from_trace(
        t["trace"], t["trace_cv"][:, cointegration.CV_5]
    )


@pytest.mark.parametrize(
    ("make", "expected", "share"),
    [
        (one_cointegrating_relation, 1, 0.7),
        (independent_walks, 0, 0.7),
        (stationary_system, 3, 0.9),
    ],
)
def test_the_rank_is_recovered(make, expected, share):
    out = [rank_of(y) for y in draws(make)]
    assert out.count(expected) >= share * DRAWS


def test_a_system_with_one_relation_is_never_read_as_full_rank_or_no_relation_at_300():
    out = [rank_of(y) for y in draws(one_cointegrating_relation)]
    assert 3 not in out
    assert 0 not in out


def test_the_trace_test_reproduces_the_published_5_per_cent_critical_values():
    """The unrestricted constant: 29.7961 / 15.4943 / 3.8415, which match the
    table the replication targets to the fourth figure. A constant with a linear
    trend (statsmodels' `det_order=1`) would give 35.01 at the first null instead.
    """
    t = cointegration.johansen_trace(independent_walks(np.random.default_rng(1), N), 1)
    np.testing.assert_allclose(
        t["trace_cv"][:, cointegration.CV_5], [29.7961, 15.4943, 3.8415], atol=1e-4
    )


def dickey_fuller_trace(x):
    """The Johansen trace of ONE series with no lagged difference and a constant,
    in closed form: `-T ln(1 - r^2)`, with `r` the correlation between the change
    `dX_t` and the lagged level `X_{t-1}`. With a single series the reduced-rank
    regression has one canonical correlation, and it is this one."""
    r = np.corrcoef(np.diff(x), x[:-1])[0, 1]
    return -(len(x) - 1) * np.log(1 - r**2)


def test_the_trace_at_no_lagged_difference_is_the_dickey_fuller_form_for_one_series():
    """A known answer at `k_ar_diff = 0`, the case statsmodels 0.15 gets wrong: it
    pairs the change with the level at t and not at t - 1, so its statistic is
    not this one. Many seeds, because a misaligned statistic can agree by chance
    on one draw.
    """
    for walk in draws(independent_walks, n=10, size=200):
        y = walk[:, 0]
        got = cointegration.johansen_trace(y[:, None], 0)["trace"][0]
        assert got == pytest.approx(dickey_fuller_trace(y), rel=1e-9)


@pytest.mark.filterwarnings("ignore::numpy.exceptions.ComplexWarning")
@pytest.mark.parametrize("k_ar_diff", [1, 2, 3])
def test_the_trace_matches_statsmodels_where_its_alignment_is_right(k_ar_diff):
    """For one or more lagged differences statsmodels' regression is correct (its
    lagged level differs from the level at t - 1 only by terms in the span of the
    lagged differences), so it is an independent check on the regression here."""
    from statsmodels.tsa.vector_ar.vecm import coint_johansen

    for y in draws(one_cointegrating_relation, n=5, size=250):
        theirs = coint_johansen(y, det_order=0, k_ar_diff=k_ar_diff)
        ours = cointegration.johansen_trace(y, k_ar_diff)
        np.testing.assert_allclose(ours["trace"], theirs.lr1, rtol=1e-6)
        np.testing.assert_allclose(ours["max_eig"], theirs.lr2, rtol=1e-6)
        np.testing.assert_allclose(ours["trace_cv"], theirs.cvt)


def test_the_statistic_is_computed_on_the_sample_the_lags_leave():
    t = cointegration.johansen_trace(independent_walks(np.random.default_rng(1), N), 2)
    assert (t["nobs"], t["t_eff"]) == (N, N - 1 - 2)


@pytest.mark.parametrize(
    ("trace", "critical", "rank"),
    [
        ([40.0, 20.0, 5.0], [30.0, 15.0, 4.0], 3),
        ([40.0, 10.0, 5.0], [30.0, 15.0, 4.0], 1),
        ([20.0, 10.0, 2.0], [30.0, 15.0, 4.0], 0),
        # A rejection after a non-rejection cannot rescue a higher rank.
        ([40.0, 10.0, 99.0], [30.0, 15.0, 4.0], 1),
        ([20.0, 99.0, 99.0], [30.0, 15.0, 4.0], 0),
        # A statistic exactly on its critical value is not a rejection.
        ([30.0, 99.0, 99.0], [30.0, 15.0, 4.0], 0),
    ],
)
def test_the_rank_rule_stops_at_the_first_non_rejection(trace, critical, rank):
    assert cointegration.rank_from_trace(np.array(trace), np.array(critical)) == rank


def test_sic_finds_a_planted_second_lag_and_never_none():
    """An AR(2) with a strong second lag: SIC must pick one lagged difference
    (a VAR(2)), and never zero, which would be a VAR(1)."""
    out = [
        cointegration.select_lag(y, maxlags=6)["selected"]["bic"]
        for y in draws(lambda rng, size: var(rng, size, 0.3, 0.4), size=400)
    ]
    assert out.count(1) >= 0.8 * DRAWS
    assert 0 not in out


def test_sic_finds_no_lag_in_a_system_with_none():
    out = [
        cointegration.select_lag(y, maxlags=6)["selected"]["bic"]
        for y in draws(lambda rng, size: var(rng, size, 0.5), size=400)
    ]
    assert out.count(0) >= 0.8 * DRAWS


def test_select_lag_reports_every_order_for_every_criterion():
    y = independent_walks(np.random.default_rng(1), 200)
    got = cointegration.select_lag(y, maxlags=5)
    assert got["k_ar_diff"] == [0, 1, 2, 3, 4, 5]
    for name in ("aic", "bic", "hqic", "fpe"):
        assert len(got[name]) == 6
        # The reported pick is the argmin of the reported column.
        assert got["selected"][name] == int(np.argmin(got[name]))


def test_roots_of_independent_walks_sit_at_modulus_one():
    """Three unit roots by construction: the check reports them, it does not
    expect stability."""
    y = independent_walks(np.random.default_rng(1), 1000)
    roots = cointegration.var_roots(y, k_ar_diff=0)
    assert len(roots) == 3
    np.testing.assert_allclose(roots, 1.0, atol=0.05)


def test_roots_of_a_stable_ar1_are_the_reciprocal_of_its_coefficient():
    """A coefficient of 0.5 has a characteristic root at 2, not 0.5: the
    moduli are of the polynomial's roots, which stable means above 1."""
    y = var(np.random.default_rng(1), 3000, 0.5)
    roots = cointegration.var_roots(y, k_ar_diff=0)
    np.testing.assert_allclose(roots, 2.0, atol=0.2)


def test_an_explosive_system_has_a_root_inside_the_unit_circle():
    """Three series all growing at 1.2 share one direction, so only that one is
    identified: its root is 1 / 1.2, inside the circle."""
    y = np.zeros((60, 3))
    shocks = np.random.default_rng(1).normal(size=(60, 3))
    for t in range(1, 60):
        y[t] = 1.2 * y[t - 1] + shocks[t]
    assert cointegration.var_roots(y, k_ar_diff=0).min() == pytest.approx(
        1 / 1.2, abs=0.05
    )


def test_the_correction_factor_is_the_published_arithmetic():
    """273 weeks, three series, two lags: (273 - 6) / 273 = 0.978, the worked
    example in the knowledge base (B3)."""
    assert cointegration.reinsel_ahn_factor(273, 3, 2) == pytest.approx(267 / 273)
    assert cointegration.reinsel_ahn_factor(273, 3, 1) == pytest.approx(270 / 273)


def test_the_correction_reduces_the_size_distortion_of_the_raw_test():
    """Three unrelated walks at T = 60: no relation exists, so every rejection
    of `r = 0` is a false one. The raw test rejects more than 5 per cent of the
    time; the corrected statistic, against the same critical value, less often,
    and strictly closer to 5 per cent."""
    raw = corrected = 0
    systems = draws(independent_walks, n=400, size=60)
    for y in systems:
        t = cointegration.johansen_trace(y, 1)
        cv = t["trace_cv"][0, cointegration.CV_5]
        factor = cointegration.reinsel_ahn_factor(t["nobs"], 3, 2)
        raw += t["trace"][0] > cv
        corrected += factor * t["trace"][0] > cv
    n = len(systems)
    assert raw / n > 0.05
    assert abs(corrected / n - 0.05) < abs(raw / n - 0.05)


# ---- the error-correction model and the weak-exogeneity test (THS-35) ----


def by_hand_vecm(levels, k, exog=None):
    """The one-relation VECM by reduced-rank regression, written out here as an
    independent check: beta from the largest canonical correlation, then alpha and
    its standard error from the regression conditional on beta."""
    changes = np.diff(levels, axis=0)
    t = len(changes) - k
    extra = [] if exog is None else [exog[1:][k:]]
    controls = np.hstack(
        [np.ones((t, 1))]
        + [changes[k - j : len(changes) - j] for j in range(1, k + 1)]
        + extra
    )

    def resid(a):
        return a - controls @ np.linalg.lstsq(controls, a, rcond=None)[0]

    r0, r1 = resid(changes[k:]), resid(levels[k:-1])
    s00, s11, s01 = r0.T @ r0 / t, r1.T @ r1 / t, r0.T @ r1 / t
    values, vectors = np.linalg.eig(
        np.linalg.solve(s11, s01.T) @ np.linalg.solve(s00, s01)
    )
    beta = vectors[:, np.argmax(values.real)].real
    beta = beta / beta[0]
    regressors = np.hstack([(levels[k:-1] @ beta)[:, None], controls])
    coefficients = np.linalg.lstsq(regressors, changes[k:], rcond=None)[0]
    errors = changes[k:] - regressors @ coefficients
    sigma = errors.T @ errors / t
    alpha_se = np.sqrt(np.diag(sigma) * np.linalg.inv(regressors.T @ regressors)[0, 0])
    return coefficients[0], beta, alpha_se, errors


@pytest.mark.parametrize("k_ar_diff", [0, 1, 2])
def test_the_vecm_estimates_equal_the_independent_regression(k_ar_diff):
    """At zero lagged differences too, which is where statsmodels' Johansen
    statistic is wrong: its VECM is not, and this is the check that says so."""
    for y in draws(adjusting_system, n=3, size=250):
        got = cointegration.vecm_rank_one(y, k_ar_diff)
        alpha, beta, alpha_se, _ = by_hand_vecm(y, k_ar_diff)
        np.testing.assert_allclose(got["alpha"], alpha, rtol=1e-6, atol=1e-9)
        np.testing.assert_allclose(got["beta"], beta, rtol=1e-6)
        np.testing.assert_allclose(got["alpha_se"], alpha_se, rtol=1e-6)
        assert got["beta_se"][0] == 0


def test_the_vecm_recovers_a_planted_relation_and_its_adjustment():
    y = draws(adjusting_system, n=1, size=4000)[0]
    got = cointegration.vecm_rank_one(y, 1)
    np.testing.assert_allclose(got["beta"], BETA, atol=0.05)
    np.testing.assert_allclose(got["alpha"], ALPHA, atol=0.05)
    assert got["t_eff"] == 4000 - 1 - 1


def test_the_p_values_are_the_two_sided_normal_ones():
    y = draws(adjusting_system, n=1, size=300)[0]
    got = cointegration.vecm_rank_one(y, 1)
    np.testing.assert_allclose(
        got["alpha_p"], 2 * norm.sf(np.abs(got["alpha_t"])), rtol=1e-6, atol=1e-12
    )


def restricted_lr(levels, k, series, rank=1, exog=None):
    """The LR statistic by direct maximisation of the restricted likelihood: with
    `alpha_i = 0` the model is block-recursive, the change in series `i` on the
    controls and the other changes on that change, the error-correction term and
    the controls, so each block is least squares for a given `beta`; maximise over
    the free elements of `beta`, which has `rank` columns and the identity above them."""
    changes = np.diff(levels, axis=0)
    t = len(changes) - k
    others = [i for i in range(levels.shape[1]) if i != series]
    extra = [] if exog is None else [exog[1:][k:]]
    controls = np.hstack(
        [np.ones((t, 1))]
        + [changes[k - j : len(changes) - j] for j in range(1, k + 1)]
        + extra
    )
    lagged = levels[k:-1]

    def log_det(y, x):
        e = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
        return np.log(np.linalg.det(e.T @ e / t))

    marginal = log_det(changes[k:, [series]], controls)

    n = levels.shape[1]

    def basis(free):
        return np.vstack([np.eye(rank), free.reshape(n - rank, rank)])

    def objective(free):
        x = np.column_stack([lagged @ basis(free), controls, changes[k:, series]])
        return log_det(changes[k:, others], x) + marginal

    fit = VECM(
        levels, k_ar_diff=k, coint_rank=rank, deterministic="co", exog=exog
    ).fit()
    start = fit.beta @ np.linalg.inv(fit.beta[:rank])
    best = minimize(
        objective,
        start[rank:].ravel(),
        method="Nelder-Mead",
        options={"xatol": 1e-10, "fatol": 1e-14, "maxiter": 20000},
    )
    unrestricted = log_det(changes[k:], np.column_stack([lagged @ start, controls]))
    return t * (best.fun - unrestricted)


@pytest.mark.parametrize("k_ar_diff", [0, 1, 2])
def test_the_weak_exogeneity_lr_equals_the_restricted_likelihood_maximised_directly(
    k_ar_diff,
):
    y = draws(adjusting_system, n=1, size=200)[0]
    for series in range(3):
        got = cointegration.lr_weak_exogeneity(y, k_ar_diff, series)
        assert got["lr"] == pytest.approx(restricted_lr(y, k_ar_diff, series), abs=2e-3)
        assert got["df"] == 1
        assert got["p"] == pytest.approx(chi2.sf(got["lr"], 1))


def test_the_weak_exogeneity_test_keeps_a_series_that_does_not_adjust_and_rejects_the_others():
    """The third series is planted weakly exogenous, the first two adjust. Over
    40 systems the 5 per cent test rejects the third in few and the others in
    nearly all, which a statistic that ignored the conditioning would not do."""
    rejects = np.zeros(3)
    for y in draws(adjusting_system, n=40, size=300):
        for series in range(3):
            rejects[series] += (
                cointegration.lr_weak_exogeneity(y, 1, series)["p"] < 0.05
            )
    assert rejects[2] / 40 <= 0.2
    assert rejects[0] / 40 >= 0.9
    assert rejects[1] / 40 >= 0.8


def test_the_weak_exogeneity_lr_agrees_with_the_squared_t_value_in_a_long_sample():
    """The LR and Wald tests are asymptotically the same; the t-value is the
    package's, so this ties the new statistic to something computed elsewhere."""
    y = draws(adjusting_system, n=1, size=4000)[0]
    fit = cointegration.vecm_rank_one(y, 1)
    for series in (0, 1):
        lr = cointegration.lr_weak_exogeneity(y, 1, series)["lr"]
        assert lr == pytest.approx(fit["alpha_t"][series] ** 2, rel=0.1)


# ---- weak exogeneity at rank two, and exogenous dummies (THS-36 review) ----


def two_relations_one_trend(rng, size):
    """Three series sharing one stochastic trend, the third, which is a random
    walk and adjusts to nothing. The first two are that trend plus their own
    stationary AR(1) deviation, so there are two cointegrating relations, and the
    third is weakly exogenous for both: its row of `alpha` is zero. Rank 2."""
    trend = np.cumsum(rng.normal(size=size))
    deviations = np.zeros((size, 2))
    shocks = rng.normal(size=(size, 2))
    for t in range(1, size):
        deviations[t] = 0.6 * deviations[t - 1] + shocks[t]
    return np.column_stack([trend + deviations[:, 0], trend + deviations[:, 1], trend])


@pytest.mark.parametrize("k_ar_diff", [0, 1])
def test_the_weak_exogeneity_lr_at_rank_two_equals_the_restricted_likelihood_maximised_directly(
    k_ar_diff,
):
    y = draws(two_relations_one_trend, n=1, size=200)[0]
    for series in range(3):
        got = cointegration.lr_weak_exogeneity(y, k_ar_diff, series, rank=2)
        assert got["lr"] == pytest.approx(
            restricted_lr(y, k_ar_diff, series, rank=2), abs=5e-3
        )
        assert got["df"] == 2
        assert got["p"] == pytest.approx(chi2.sf(got["lr"], 2))


def test_the_rank_two_test_keeps_the_planted_exogenous_series_and_rejects_the_others():
    systems = draws(two_relations_one_trend, n=40, size=300)
    kept = rejected = 0
    for y in systems:
        trend = cointegration.lr_weak_exogeneity(y, 1, 2, rank=2)["p"]
        first = cointegration.lr_weak_exogeneity(y, 1, 0, rank=2)["p"]
        kept += trend > 0.05
        rejected += first < 0.05
    assert kept / len(systems) > 0.85
    assert rejected / len(systems) > 0.95


def test_the_default_rank_is_one_and_gives_the_one_relation_test():
    y = draws(adjusting_system, n=1, size=200)[0]
    assert cointegration.lr_weak_exogeneity(y, 1, 0) == (
        cointegration.lr_weak_exogeneity(y, 1, 0, rank=1)
    )


@pytest.mark.parametrize("k_ar_diff", [0, 1, 2])
def test_exogenous_regressors_enter_the_vecm_as_the_independent_regression_has_them(
    k_ar_diff,
):
    y = draws(adjusting_system, n=1, size=250)[0]
    exog = cointegration.impulse_dummies(len(y), 100, 3)
    got = cointegration.vecm_rank_one(y, k_ar_diff, exog=exog)
    alpha, beta, alpha_se, _ = by_hand_vecm(y, k_ar_diff, exog=exog)
    np.testing.assert_allclose(got["alpha"], alpha, rtol=1e-6, atol=1e-9)
    np.testing.assert_allclose(got["beta"], beta, rtol=1e-6)
    np.testing.assert_allclose(got["alpha_se"], alpha_se, rtol=1e-6)


@pytest.mark.parametrize("k_ar_diff", [0, 1])
def test_the_lr_with_exogenous_dummies_equals_the_restricted_likelihood_with_them(
    k_ar_diff,
):
    y = draws(adjusting_system, n=1, size=200)[0]
    exog = cointegration.impulse_dummies(len(y), 90, 3)
    for series in range(3):
        got = cointegration.lr_weak_exogeneity(y, k_ar_diff, series, exog=exog)
        assert got["lr"] == pytest.approx(
            restricted_lr(y, k_ar_diff, series, exog=exog), abs=2e-3
        )


def test_dummies_absorb_a_planted_additive_outlier_that_otherwise_moves_alpha():
    """A one-period spike in the level of one series moves the estimated adjustment
    coefficients, by whole units in some draws. Impulse dummies for the spike and the
    periods that carry it return the estimate to what it was without the spike."""
    k = 1
    bare, absorbed = [], []
    for y in draws(adjusting_system, n=6, size=300):
        clean = cointegration.vecm_rank_one(y, k)["alpha"]
        spiked = y.copy()
        spiked[150, 2] -= 150.0
        exog = cointegration.impulse_dummies(len(y), 150, k + 2)
        moved = cointegration.vecm_rank_one(spiked, k)["alpha"]
        kept = cointegration.vecm_rank_one(spiked, k, exog=exog)["alpha"]
        bare.append(np.abs(moved - clean).max())
        absorbed.append(np.abs(kept - clean).max())
    assert max(absorbed) < 0.03
    assert np.mean(bare) > 20 * np.mean(absorbed)


def test_impulse_dummies_are_ones_on_the_diagonal_from_the_start():
    got = cointegration.impulse_dummies(6, 2, 3)
    assert got.shape == (6, 3)
    assert got.sum() == 3
    assert got[2, 0] == got[3, 1] == got[4, 2] == 1


# ---- the residuals and the bootstrap of the weak-exogeneity test (THS-36 review) ----


def test_the_vecm_returns_the_residuals_of_the_independent_regression():
    y = draws(adjusting_system, n=1, size=250)[0]
    for k in (0, 1, 2):
        got = cointegration.vecm_rank_one(y, k)["resid"]
        _, _, _, errors = by_hand_vecm(y, k)
        np.testing.assert_allclose(got, errors, rtol=1e-6, atol=1e-9)


def boot(y, series, n_boot=99, seed=7, block=5):
    return cointegration.bootstrap_lr_weak_exogeneity(
        y, 1, series, n_boot=n_boot, block=block, seed=seed
    )


def test_the_bootstrap_distribution_under_the_null_is_chi_squared_with_one_degree_of_freedom_in_a_long_sample():
    """The third series is planted weakly exogenous: the restricted model is true, so
    the bootstrap statistics should be draws from the asymptotic distribution, whose
    mean is one and whose 95th percentile is 3.84."""
    y = draws(adjusting_system, n=1, size=900)[0]
    got = boot(y, 2, n_boot=400, block=3)
    assert got["lr_boot"].shape == (400,)
    assert abs(got["lr_boot"].mean() - 1.0) < 0.25
    assert 2.5 < np.quantile(got["lr_boot"], 0.95) < 5.5


def test_the_bootstrap_p_value_is_reproducible_from_its_seed_and_changes_with_it():
    y = draws(adjusting_system, n=1, size=150)[0]
    assert boot(y, 2)["p"] == boot(y, 2)["p"]
    assert boot(y, 2, seed=8)["lr_boot"].tolist() != boot(y, 2)["lr_boot"].tolist()


def test_the_bootstrap_p_value_is_the_share_of_statistics_at_least_the_observed_one():
    y = draws(adjusting_system, n=1, size=150)[0]
    got = boot(y, 0)
    exceed = (got["lr_boot"] >= got["lr"]).sum()
    assert got["p"] == pytest.approx((1 + exceed) / (len(got["lr_boot"]) + 1))
    assert got["lr"] == pytest.approx(cointegration.lr_weak_exogeneity(y, 1, 0)["lr"])


def test_the_bootstrap_rejects_a_series_that_adjusts_and_keeps_one_that_does_not():
    systems = draws(adjusting_system, n=10, size=150)
    adjusting = [boot(y, 0)["p"] for y in systems]
    exogenous = [boot(y, 2)["p"] for y in systems]
    # The bootstrap is generated from the restricted model, which is false for a series
    # that adjusts, so it is more conservative than the chi-squared test, which rejects
    # all ten here; with 99 draws its smallest p-value is 0.01.
    assert np.mean([p < 0.05 for p in adjusting]) >= 0.7
    assert np.mean([p > 0.05 for p in exogenous]) >= 0.7


def test_a_long_block_inflates_the_bootstrap_distribution_when_the_null_is_true_and_independent_resampling_does_not():
    """The planted third series is weakly exogenous and the innovations are independent,
    so the bootstrap statistics should look like a chi-squared variable with one degree
    of freedom, whose median is 0.455. A mean block length of 20 on 270 rows (the
    project's pre-registered `BLOCK`) pushes the median well above it on average (by more than half here), though by
    different amounts in different draws: the p-values are conservative. This pins why the stage reports both."""
    medians = {1: [], 20: []}
    for y in draws(adjusting_system, n=8, size=270):
        for block, found in medians.items():
            got = boot(y, 2, n_boot=199, block=block, seed=3)
            found.append(np.median(got["lr_boot"]))
    assert abs(np.mean(medians[1]) - 0.455) < 0.15
    assert np.mean(medians[20]) > 1.5 * np.mean(medians[1])


@pytest.mark.parametrize("k_ar_diff", [0, 1, 2])
def test_the_restricted_model_fed_its_own_residuals_regenerates_the_data(k_ar_diff):
    """The fitted restricted model plus its residuals is the data: the recursion that
    the bootstrap runs, given the residuals in their original order, must return the
    observed levels. This checks the marginal and the conditional models, the
    error-correction term and the contemporaneous term together."""
    y = draws(adjusting_system, n=1, size=120)[0]
    for series in range(3):
        model = cointegration._restricted_model(y, k_ar_diff, series)
        paths = cointegration._restricted_paths(
            y, k_ar_diff, series, model, model["residuals"][None]
        )
        np.testing.assert_allclose(paths[0], y, atol=1e-8)
