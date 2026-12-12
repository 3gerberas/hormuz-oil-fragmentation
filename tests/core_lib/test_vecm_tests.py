"""Tests for the rank-one error-correction tests (core_lib.vecm_tests), THS-51.

Every system is simulated with a known answer (`ARCHITECTURE.md` §9): three series, one
relation `x1 - x2`, adjustment coefficients planted. The estimator is checked against the
package's own VECM, the restriction test against the determinants of two fitted models,
the recursion against the data it was fitted to, and the bootstrap against a planted
difference and a planted equality.
"""

from __future__ import annotations

import numpy as np
import pytest
from scipy.stats import chi2, norm

from core_lib import cointegration, vecm_tests
from tests.simulated import ALPHA, BETA, adjusting_system, draws

N = 300
SC = 1


def planted(alpha) -> callable:
    """A generator of the planted system with adjustment coefficients `alpha`."""

    def make(rng, size: int) -> np.ndarray:
        x = np.zeros((size, 3))
        shocks = rng.normal(size=(size, 3))
        for t in range(1, size):
            x[t] = x[t - 1] + np.asarray(alpha) * (BETA @ x[t - 1]) + shocks[t]
        return x

    return make


@pytest.fixture(scope="module")
def systems() -> list[np.ndarray]:
    return draws(adjusting_system, n=40, size=N)


@pytest.mark.parametrize("k", [0, 1, 2])
def test_given_the_package_beta_the_estimates_are_the_packages(systems, k):
    """`ecm_given_beta` at the VECM's own `beta` returns its `alpha` and its standard
    errors, and the reduced-rank `beta` is the VECM's: the bootstrap runs the same estimator."""
    for y in systems[:5]:
        want = cointegration.vecm_rank_one(y, k)
        beta = vecm_tests.reduced_rank_beta(y, k)
        got = vecm_tests.ecm_given_beta(y, k, want["beta"])
        np.testing.assert_allclose(beta, want["beta"], rtol=1e-6, atol=1e-8)
        for name in ("alpha", "alpha_se", "alpha_t", "alpha_p"):
            np.testing.assert_allclose(got[name], want[name], rtol=1e-5, atol=1e-8)
        assert got["t_eff"] == want["t_eff"]


def test_the_estimator_recovers_the_planted_adjustment(systems):
    mean = np.mean(
        [vecm_tests.ecm_given_beta(y, 1, BETA)["alpha"] for y in systems], axis=0
    )
    np.testing.assert_allclose(mean, ALPHA, atol=0.04)


def test_the_restriction_statistic_is_two_determinants(systems):
    """The test compares the residual covariance of the fit with `beta` given and of the
    package's free rank-one fit: `T (ln |S_restricted| - ln |S_free|)`."""
    k = 1
    for y in systems[:5]:
        free = cointegration.vecm_rank_one(y, k)["resid"]
        for beta in (BETA, np.array([1.0, 0.0, -1.0])):
            fixed = vecm_tests.ecm_given_beta(y, k, beta)["resid"]
            t = len(fixed)
            want = t * (
                np.linalg.slogdet(fixed.T @ fixed / t)[1]
                - np.linalg.slogdet(free.T @ free / t)[1]
            )
            got = vecm_tests.lr_beta_restriction(y, k, beta)
            assert got["lr"] == pytest.approx(want, rel=1e-6, abs=1e-8)
            assert got["df"] == 2
            assert got["p"] == pytest.approx(chi2.sf(want, 2))


def test_the_true_relation_is_not_rejected_more_often_than_its_size(systems):
    p = np.array([vecm_tests.lr_beta_restriction(y, 1, BETA)["p"] for y in systems])
    assert (p < 0.05).mean() <= 0.15
    assert all(vecm_tests.lr_beta_restriction(y, 1, BETA)["lr"] >= 0 for y in systems)


def test_a_false_relation_is_rejected(systems):
    false = np.array([1.0, 0.0, -1.0])
    p = np.array([vecm_tests.lr_beta_restriction(y, 1, false)["p"] for y in systems])
    assert (p < 0.05).mean() >= 0.95


def test_the_recursion_given_its_own_residuals_returns_the_data(systems):
    y = systems[0]
    for k in (0, 1, 2):
        beta = vecm_tests.reduced_rank_beta(y, k)
        fit = vecm_tests.ecm_given_beta(y, k, beta)
        path = vecm_tests.simulate_ecm(y, k, beta, fit["coef"], fit["resid"][None])[0]
        np.testing.assert_allclose(path, y, atol=1e-8)


def pair(alpha_pre, alpha_post, size=N, seed=7):
    rng = np.random.default_rng(seed)
    return planted(alpha_pre)(rng, size), planted(alpha_post)(rng, size)


def test_a_planted_fall_in_adjustment_is_found():
    pre, post = pair([-0.3, 0.2, 0.0], [-0.3, 0.0, 0.0])
    got = vecm_tests.bootstrap_alpha_z(pre, post, 1, SC, 199, 5, 11)
    assert got["z"] > 1.645 and got["p"] < 0.05
    assert got["diff_lo"] < got["diff"] < got["diff_hi"]
    assert got["n_valid"] == 199
    assert got["p_normal"] == pytest.approx(norm.sf(got["z"]))
    lo, hi = np.percentile(got["diff_boot"], [5, 95])
    assert (got["diff_lo"], got["diff_hi"]) == (lo, hi)
    assert got["diff_se"] == pytest.approx(np.std(got["diff_boot"], ddof=1))


def test_the_statistic_is_the_centred_draw_over_its_own_standard_error_and_p_counts_it():
    """`z*` is the draw's difference less the estimate, over that draw's own standard error
    (not the estimate's), and `p` is `(1 + #{z* >= z}) / (n_valid + 1)`."""
    pre, post = pair([-0.3, 0.2, 0.0], [-0.3, 0.1, 0.0], seed=5)
    got = vecm_tests.bootstrap_alpha_z(pre, post, 1, SC, 199, 5, 11)
    np.testing.assert_allclose(
        got["z_boot"] * got["se_boot"], got["diff_boot"] - got["diff"], atol=1e-12
    )
    assert np.ptp(got["se_boot"]) > 0
    counted = (1 + np.sum(got["z_boot"] >= got["z"])) / (got["n_valid"] + 1)
    assert got["p"] == pytest.approx(counted)


def test_an_unchanged_adjustment_is_not_found_and_the_statistic_is_centred():
    pre, post = pair([-0.3, 0.2, 0.0], [-0.3, 0.2, 0.0], seed=3)
    got = vecm_tests.bootstrap_alpha_z(pre, post, 1, SC, 199, 5, 11)
    assert got["p"] > 0.05
    assert abs(np.median(got["z_boot"])) < 0.4


def test_the_bootstrap_p_value_is_not_far_above_its_size_when_nothing_moved():
    """The studentised bootstrap read at 5 per cent, over twenty planted equalities."""
    rejected = 0
    for seed in range(20):
        pre, post = pair([-0.3, 0.2, 0.0], [-0.3, 0.2, 0.0], size=150, seed=100 + seed)
        p = vecm_tests.bootstrap_alpha_z(pre, post, 1, SC, 99, 5, seed)["p"]
        rejected += p < 0.05
    assert rejected <= 4


def test_the_bootstrap_is_reproducible_and_the_block_length_changes_it():
    pre, post = pair([-0.3, 0.2, 0.0], [-0.3, 0.0, 0.0])
    a = vecm_tests.bootstrap_alpha_z(pre, post, 1, SC, 99, 5, 11)
    b = vecm_tests.bootstrap_alpha_z(pre, post, 1, SC, 99, 5, 11)
    c = vecm_tests.bootstrap_alpha_z(pre, post, 1, SC, 99, 1, 11)
    np.testing.assert_array_equal(a["z_boot"], b["z_boot"])
    assert not np.array_equal(a["z_boot"], c["z_boot"])
    assert a["z"] == c["z"]


def test_rho_is_the_inner_product_and_its_standard_error_is_the_spread_of_its_estimates(
    systems,
):
    """`rho = beta' alpha`, and the reported standard error is about the standard deviation of
    the estimates across planted systems, whose `beta` is the true one in every draw."""
    fits = [vecm_tests.ecm_given_beta(y, 1, BETA) for y in systems]
    for fit in fits:
        assert fit["rho"] == pytest.approx(BETA @ fit["alpha"])
    spread = np.std([f["rho"] for f in fits], ddof=1)
    mean_se = np.mean([f["rho_se"] for f in fits])
    assert mean_se == pytest.approx(spread, rel=0.25)
    assert np.mean([f["rho"] for f in fits]) == pytest.approx(BETA @ ALPHA, abs=0.04)


def test_the_half_life_is_the_exact_discrete_form_and_none_where_nothing_decays():
    assert vecm_tests.half_life(-0.1) == pytest.approx(np.log(2) / abs(np.log(0.9)))
    assert vecm_tests.half_life(-1.5) == pytest.approx(np.log(2) / abs(np.log(0.5)))
    assert vecm_tests.half_life(-1.0) == 0.0
    assert vecm_tests.half_life(0.0) is None
    assert vecm_tests.half_life(0.2) is None
    assert vecm_tests.half_life(-2.0) is None


def test_the_half_life_interval_orders_its_ends_and_is_unbounded_when_it_reaches_zero():
    lo, hi = vecm_tests.half_life_interval(-0.2, 0.02)
    assert lo < vecm_tests.half_life(-0.2) < hi
    z = 1.6448536269514722
    assert lo == pytest.approx(vecm_tests.half_life(-0.2 - z * 0.02))
    assert hi == pytest.approx(vecm_tests.half_life(-0.2 + z * 0.02))
    lo, hi = vecm_tests.half_life_interval(-0.05, 0.05)
    assert hi is None and lo > 0
    lo, hi = vecm_tests.half_life_interval(-1.0, 0.05)
    assert lo == 0.0


def test_rho_and_its_standard_error_do_not_depend_on_the_units_of_the_series(systems):
    """Prices in cents and in dollars give the same speed of adjustment and the same standard
    error: the residual variance and the error-correction term scale together."""
    y = systems[0]
    beta = vecm_tests.reduced_rank_beta(y, 1)
    one = vecm_tests.ecm_given_beta(y, 1, beta)
    scaled = vecm_tests.ecm_given_beta(
        3.0 * y, 1, vecm_tests.reduced_rank_beta(3.0 * y, 1)
    )
    assert scaled["rho"] == pytest.approx(one["rho"], rel=1e-6)
    assert scaled["rho_se"] == pytest.approx(one["rho_se"], rel=1e-6)
    np.testing.assert_allclose(scaled["alpha_se"], one["alpha_se"], rtol=1e-6)


def test_the_band_surrounds_the_estimate_and_covers_the_planted_adjustment_about_as_often_as_it_says():
    """The studentised band of one window is centred on its own estimate, and over twenty
    planted systems the 90 per cent band holds the planted adjustment of Shanghai (0.2) in most."""
    held = 0
    for y in draws(adjusting_system, n=20, size=300):
        got = vecm_tests.alpha_band(y, 1, SC, 99, 5, np.random.default_rng(3))
        assert got["lo"] < got["alpha"] < got["hi"]
        held += got["lo"] <= ALPHA[SC] <= got["hi"]
    assert held >= 14


def test_a_planted_fall_in_adjustment_separates_the_bands_of_two_windows():
    """A fall from 0.2 to 0 is separated at 600 rows (it was in all four seeds tried); at 300
    rows it is borderline, which is the power the rolling window has to live with."""
    pre, post = pair([-0.3, 0.2, 0.0], [-0.3, 0.0, 0.0], size=600)
    a = vecm_tests.alpha_band(pre, 1, SC, 199, 5, np.random.default_rng(1))
    b = vecm_tests.alpha_band(post, 1, SC, 199, 5, np.random.default_rng(2))
    assert a["lo"] > b["hi"] and a["alpha"] > b["alpha"]


@pytest.mark.parametrize("held", [False, True])
def test_the_band_is_the_estimate_less_the_draws_studentised_quantiles(held):
    """`lo = alpha - q_hi se` and `hi = alpha - q_lo se` with `t* = (alpha* - alpha) / se*`, the draws
    of the arm asked for: re-estimating the vector in every draw when none is given, holding it when
    one is. Reading the quantiles the wrong way round, centring on the draws, or running the draws
    of the other arm would not give these."""
    y, _ = pair([-0.3, 0.2, 0.0], [-0.3, 0.0, 0.0])
    own = vecm_tests.reduced_rank_beta(y, 1)
    beta = own if held else None
    got = vecm_tests.alpha_band(y, 1, SC, 99, 5, 11, beta=beta)
    fit = vecm_tests.ecm_given_beta(y, 1, own)
    draws_, errors = vecm_tests._alpha_draws(y, 1, SC, 99, 5, 11, beta=beta)
    t = (draws_ - fit["alpha"][SC]) / errors
    q_lo, q_hi = np.percentile(t[np.isfinite(t)], [5, 95])
    assert got["alpha"] == pytest.approx(fit["alpha"][SC])
    assert got["se"] == pytest.approx(fit["alpha_se"][SC])
    assert got["lo"] == pytest.approx(got["alpha"] - q_hi * got["se"])
    assert got["hi"] == pytest.approx(got["alpha"] - q_lo * got["se"])
    np.testing.assert_allclose(got["beta"], own)


def test_the_vector_is_re_estimated_in_every_draw_unless_it_is_given(monkeypatch):
    """The review of the rolling estimate found `alpha_band` resolving `beta` to the window's own
    vector and handing that on, so the arm that was to re-estimate it in every draw held it: the
    reduced-rank regression ran once. It must run in every draw when no vector is given, and never
    when one is."""
    y, _ = pair([-0.3, 0.2, 0.0], [-0.3, 0.0, 0.0])
    real = vecm_tests.reduced_rank_beta
    calls = []

    def counting(*args, **kwargs):
        calls.append(1)
        return real(*args, **kwargs)

    monkeypatch.setattr(vecm_tests, "reduced_rank_beta", counting)
    vecm_tests.alpha_band(y, 1, SC, 30, 5, 11)
    assert len(calls) >= 30
    calls.clear()
    vecm_tests.alpha_band(y, 1, SC, 30, 5, 11, beta=real(y, 1))
    assert calls == []


def test_holding_the_windows_own_vector_changes_the_band_and_not_the_estimate():
    """At the window's own vector the two arms have the same estimate and standard error and bands from
    different draws. Which band is wider is a tendency (the re-estimated one in 6 of 8 planted systems),
    not a property, so it is not asserted."""
    y, _ = pair([-0.3, 0.2, 0.0], [-0.3, 0.0, 0.0])
    own = vecm_tests.reduced_rank_beta(y, 1)
    free = vecm_tests.alpha_band(y, 1, SC, 199, 5, 11)
    held = vecm_tests.alpha_band(y, 1, SC, 199, 5, 11, beta=own)
    assert free["alpha"] == held["alpha"] and free["se"] == held["se"]
    assert (free["lo"], free["hi"]) != (held["lo"], held["hi"])


def test_a_wider_level_gives_a_wider_band_and_the_block_length_changes_it():
    y, _ = pair([-0.3, 0.2, 0.0], [-0.3, 0.0, 0.0])
    narrow = vecm_tests.alpha_band(y, 1, SC, 199, 5, 11, level=0.80)
    wide = vecm_tests.alpha_band(y, 1, SC, 199, 5, 11, level=0.95)
    assert wide["lo"] < narrow["lo"] and wide["hi"] > narrow["hi"]
    blocked = vecm_tests.alpha_band(y, 1, SC, 199, 20, 11)
    independent = vecm_tests.alpha_band(y, 1, SC, 199, 1, 11)
    assert (blocked["lo"], blocked["hi"]) != (independent["lo"], independent["hi"])
    assert blocked["alpha"] == independent["alpha"]


def test_a_generator_seed_reproduces_the_band_and_another_seed_changes_it():
    y, _ = pair([-0.3, 0.2, 0.0], [-0.3, 0.0, 0.0])
    one = vecm_tests.alpha_band(y, 1, SC, 99, 5, np.random.default_rng([5, 34, 1]))
    again = vecm_tests.alpha_band(y, 1, SC, 99, 5, np.random.default_rng([5, 34, 1]))
    other = vecm_tests.alpha_band(y, 1, SC, 99, 5, np.random.default_rng([5, 34, 2]))
    assert (one["lo"], one["hi"]) == (again["lo"], again["hi"])
    assert (one["lo"], one["hi"]) != (other["lo"], other["hi"])


def test_a_given_vector_is_held_in_the_fit_and_in_every_draw(monkeypatch):
    """With `beta` given nothing re-estimates it: the estimate is `ecm_given_beta` at that vector
    and the reduced-rank regression is never called, in the draws either."""
    y, _ = pair([-0.3, 0.2, 0.0], [-0.3, 0.0, 0.0])
    want = vecm_tests.ecm_given_beta(y, 1, BETA)["alpha"][SC]

    def refuse(*args, **kwargs):
        raise AssertionError("beta was re-estimated")

    monkeypatch.setattr(vecm_tests, "reduced_rank_beta", refuse)
    got = vecm_tests.alpha_band(y, 1, SC, 49, 5, 11, beta=BETA)
    assert got["alpha"] == pytest.approx(want)
    np.testing.assert_array_equal(got["beta"], BETA)
    assert got["lo"] < got["alpha"] < got["hi"]


def lagged_design(y, k):
    """The constant and the `k` lagged changes for the rows that remain, built from scratch."""
    ch = np.diff(y, axis=0)
    cols = [np.ones((len(ch) - k, 1))] + [
        ch[k - j : len(ch) - j] for j in range(1, k + 1)
    ]
    return ch, np.hstack(cols)


def beta_deleting(y, k, rows):
    """Johansen's rank-one vector with the equations of the given level rows left out, by
    separate code (numpy only, plain row deletion), to compare with a dummy on those rows."""
    ch, ctrl = lagged_design(y, k)
    keep = np.ones(len(ch) - k, dtype=bool)
    keep[[r - 1 - k for r in rows]] = False
    d0, d1, c = ch[k:][keep], y[k:-1][keep], ctrl[keep]
    r0 = d0 - c @ np.linalg.lstsq(c, d0, rcond=None)[0]
    r1 = d1 - c @ np.linalg.lstsq(c, d1, rcond=None)[0]
    t = len(r0)
    s00, s11, s01 = r0.T @ r0 / t, r1.T @ r1 / t, r0.T @ r1 / t
    m = np.linalg.solve(s11, s01.T) @ np.linalg.solve(s00, s01)
    values, vectors = np.linalg.eig(m)
    v = np.real(vectors[:, np.argmax(np.real(values))])
    return v / v[0]


ROWS = [40, 41, 90, 150, 151, 152, 230]


def test_the_impulse_columns_mark_each_row_once_and_leave_out_rows_no_change_uses():
    """A level row `r` enters the change that ends on it, so a row of the first `k_ar_diff + 1`
    levels reaches none of the rows estimated on and gets no column; a row given twice gets one."""
    cols = vecm_tests.impulse_columns(10, [0, 2, 3, 3, 7], 2)
    assert cols.shape == (10, 2)
    assert cols[:, 0].tolist() == [0, 0, 0, 1, 0, 0, 0, 0, 0, 0]
    assert cols[:, 1].tolist() == [0, 0, 0, 0, 0, 0, 0, 1, 0, 0]
    assert vecm_tests.impulse_columns(10, [], 1).shape == (10, 0)


@pytest.mark.parametrize("k", [0, 1, 2])
def test_no_dummies_changes_nothing(systems, k):
    y = systems[0]
    none = np.zeros((len(y), 0))
    beta = vecm_tests.reduced_rank_beta(y, k)
    np.testing.assert_array_equal(beta, vecm_tests.reduced_rank_beta(y, k, exog=none))
    a = vecm_tests.ecm_given_beta(y, k, beta)
    b = vecm_tests.ecm_given_beta(y, k, beta, exog=none)
    for name in ("alpha", "alpha_se", "rho", "rho_se", "resid"):
        np.testing.assert_array_equal(a[name], b[name])


@pytest.mark.parametrize("k", [0, 1, 2])
def test_a_dummy_on_a_row_is_the_same_as_leaving_that_equation_out(systems, k):
    """Frisch and Waugh: a column that is one on a single row fits that row exactly and
    leaves the rest as they were, so the vector and the adjustment with the dummies are those of
    the data without the rows' equations (the lagged changes elsewhere keep their values)."""
    y = systems[1]
    dummies = vecm_tests.impulse_columns(len(y), ROWS, k)
    assert dummies.shape[1] == len(ROWS)
    np.testing.assert_allclose(
        vecm_tests.reduced_rank_beta(y, k, exog=dummies),
        beta_deleting(y, k, ROWS),
        rtol=1e-7,
        atol=1e-9,
    )
    fit = vecm_tests.ecm_given_beta(y, k, BETA, exog=dummies)
    ch, ctrl = lagged_design(y, k)
    keep = np.ones(len(ch) - k, dtype=bool)
    keep[[r - 1 - k for r in ROWS]] = False
    x = np.column_stack([y[k:-1] @ BETA, ctrl])[keep]
    want = np.linalg.lstsq(x, ch[k:][keep], rcond=None)[0][0]
    np.testing.assert_allclose(fit["alpha"], want, rtol=1e-7, atol=1e-9)
    drop = [r - 1 - k for r in ROWS]
    np.testing.assert_allclose(fit["resid"][drop], 0.0, atol=1e-9)


def contaminated(rng, size=600, share=0.14):
    """The planted system plus a jump on a share of the rows that moves the two adjusting series
    against the lagged spread, as a roll gap that follows the term structure would: it fakes a
    faster adjustment than the planted one. Returns the levels and the rows of the jumps."""
    x = np.zeros((size, 3))
    shocks = rng.normal(size=(size, 3))
    rows = np.sort(rng.choice(np.arange(5, size), int(share * size), replace=False))
    jump = np.zeros(size, dtype=bool)
    jump[rows] = True
    for t in range(1, size):
        step = ALPHA * (BETA @ x[t - 1]) + shocks[t]
        if jump[t]:
            step = step + np.array([-1.0, 1.0, 0.0]) * 0.8 * (BETA @ x[t - 1])
        x[t] = x[t - 1] + step
    return x, rows


def test_dummies_on_the_planted_jump_rows_recover_the_planted_adjustment():
    """The jumps load on the lagged spread, so without the dummies the estimated adjustment is
    pulled away from the planted one; with a dummy on each jump row it is the planted one again."""
    rng = np.random.default_rng(11)
    naive, dummied = [], []
    for _ in range(20):
        y, rows = contaminated(rng)
        d = vecm_tests.impulse_columns(len(y), rows, 1)
        naive.append(vecm_tests.ecm_given_beta(y, 1, BETA)["alpha"])
        dummied.append(vecm_tests.ecm_given_beta(y, 1, BETA, exog=d)["alpha"])
    assert abs(np.mean(naive, axis=0)[0] - ALPHA[0]) > 0.1
    np.testing.assert_allclose(np.mean(dummied, axis=0), ALPHA, atol=0.04)


def white_by_hand(y, k, beta):
    """The White standard error of the error-correction coefficient of each equation, from a
    sandwich written out with numpy on a design built from scratch."""
    ch, ctrl = lagged_design(y, k)
    x = np.column_stack([y[k:-1] @ beta, ctrl])
    coef = np.linalg.lstsq(x, ch[k:], rcond=None)[0]
    e = ch[k:] - x @ coef
    inv = np.linalg.inv(x.T @ x)
    out = []
    for i in range(e.shape[1]):
        meat = (x * e[:, [i]]).T @ (x * e[:, [i]])
        out.append(np.sqrt((inv @ meat @ inv)[0, 0]))
    return np.array(out)


@pytest.mark.parametrize("k", [0, 1, 2])
def test_the_white_errors_are_the_sandwich_of_the_residuals(systems, k):
    y = systems[2]
    got = vecm_tests.robust_alpha_se(y, k, BETA)
    np.testing.assert_allclose(got, white_by_hand(y, k, BETA), rtol=1e-9)


def test_the_white_errors_match_the_usual_ones_when_the_shocks_are_even_and_exceed_them_when_not():
    """Planted: with independent shocks of one variance the two agree on average; when the
    variance of the shock grows with the lagged spread, the usual error is too small and the
    White one is larger."""
    rng = np.random.default_rng(5)

    def system(scale):
        x = np.zeros((400, 3))
        for t in range(1, 400):
            s = 1.0 + scale * abs(BETA @ x[t - 1])
            x[t] = x[t - 1] + ALPHA * (BETA @ x[t - 1]) + s * rng.normal(size=3)
        return x

    def ratio(scale):
        r = []
        for _ in range(30):
            y = system(scale)
            r.append(
                vecm_tests.robust_alpha_se(y, 1, BETA)[1]
                / vecm_tests.ecm_given_beta(y, 1, BETA)["alpha_se"][1]
            )
        return float(np.mean(r))

    assert 0.9 < ratio(0.0) < 1.1
    assert ratio(1.5) > 1.3


def test_the_white_errors_with_dummies_are_those_of_the_data_without_the_rows(systems):
    """The dummies fit their rows exactly, so the sandwich with them is the sandwich of the
    equations that remain; leaving `exog` out of the function would not give that."""
    y, k = systems[3], 1
    d = vecm_tests.impulse_columns(len(y), ROWS, k)
    ch, ctrl = lagged_design(y, k)
    keep = np.ones(len(ch) - k, dtype=bool)
    keep[[r - 1 - k for r in ROWS]] = False
    x = np.column_stack([y[k:-1] @ BETA, ctrl])[keep]
    dy = ch[k:][keep]
    e = dy - x @ np.linalg.lstsq(x, dy, rcond=None)[0]
    inv = np.linalg.inv(x.T @ x)
    want = np.array(
        [
            np.sqrt((inv @ ((x * e[:, [i]]).T @ (x * e[:, [i]])) @ inv)[0, 0])
            for i in range(3)
        ]
    )
    got = vecm_tests.robust_alpha_se(y, k, BETA, exog=d)
    np.testing.assert_allclose(got, want, rtol=1e-7)
    assert not np.allclose(got, vecm_tests.robust_alpha_se(y, k, BETA), rtol=1e-3)


@pytest.mark.parametrize("k", [0, 1, 2])
def test_the_row_contributions_add_up_to_the_estimated_adjustment(systems, k):
    """Frisch and Waugh: the adjustment is the sum over rows of the error-correction term and the
    change, each with the other regressors taken out, over the sum of the squared terms. The
    contributions are those products, so they add to `alpha` of `ecm_given_beta`, one for each row
    the model estimates on, and with dummies a dummied row contributes nothing."""
    y = systems[4]
    for series in range(3):
        contrib, scale = vecm_tests.alpha_contributions(y, k, BETA, series)
        want = vecm_tests.ecm_given_beta(y, k, BETA)["alpha"][series]
        assert len(contrib) == len(y) - 1 - k
        np.testing.assert_allclose(contrib.sum() / scale, want, rtol=1e-9)
    d = vecm_tests.impulse_columns(len(y), ROWS, k)
    contrib, scale = vecm_tests.alpha_contributions(y, k, BETA, 1, exog=d)
    np.testing.assert_allclose(
        contrib.sum() / scale,
        vecm_tests.ecm_given_beta(y, k, BETA, exog=d)["alpha"][1],
        rtol=1e-9,
    )
    np.testing.assert_allclose(contrib[[r - 1 - k for r in ROWS]], 0.0, atol=1e-9)
