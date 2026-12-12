"""Tests for the Gregory-Hansen test (core_lib.gregory_hansen), THS-42.

Every system is simulated with a planted answer, so these prove the method and
not today's output (`ARCHITECTURE.md` §9). The test has a 5 per cent size and
finite power, so, as in `test_cointegration`, a test asks for the right answer in
most draws and for the wrong extreme in none.
"""

from __future__ import annotations

import numpy as np
import pytest
import statsmodels.api as sm
from arch.unitroot import ADF

from core_lib import gregory_hansen
from tests.simulated import draws, shifted_system

N = 200
BREAK = 100
DRAWS = 20
LAGS = 2


def system(rng, size, level=0.0, slope=(0.0, 0.0)):
    """The shifted system with its break at row `BREAK`."""
    return shifted_system(rng, size, BREAK, level, slope)


def level_shift(rng, size):
    return system(rng, size, level=8.0)


def regime_shift(rng, size):
    return system(rng, size, level=4.0, slope=(-1.5, 1.0))


def no_cointegration(rng, size):
    """Three unrelated random walks."""
    return np.cumsum(rng.normal(size=(size, 3)), axis=0)


def run(make, model):
    return [
        gregory_hansen.gregory_hansen(y, model, lags=LAGS)
        for y in draws(make, DRAWS, N)
    ]


def near_break(results, tolerance=10):
    return sum(abs(r["adf_break"] - BREAK) <= tolerance for r in results)


@pytest.mark.parametrize("model", ["C", "CT", "CS"])
def test_a_level_shift_is_found_and_the_relation_accepted(model):
    """Cointegration with a level shift at row 100: every model rejects the null of
    no cointegration, and the break it picks sits within ten rows of the planted one."""
    results = run(level_shift, model)
    assert sum(r["reject_5_adf"] for r in results) >= 0.9 * DRAWS
    assert near_break(results) >= 0.9 * DRAWS


def test_a_regime_shift_is_best_seen_by_the_regime_shift_model():
    """With the slopes breaking too, the C/S model finds the relation and the break in
    nearly every draw. The C model's residual keeps the shift in the slopes, so its
    statistic is weaker in every draw and it rejects less often, though not never:
    half the sample is still well described, so a rejection by the C model alone
    does not say the slopes held still."""
    regime = run(regime_shift, "CS")
    level = run(regime_shift, "C")
    assert sum(r["reject_5_adf"] for r in regime) >= 0.9 * DRAWS
    assert near_break(regime) >= 0.9 * DRAWS
    gaps = [c["adf_star"] - s["adf_star"] for s, c in zip(regime, level, strict=True)]
    assert min(gaps) > 0
    assert np.median(gaps) > 2
    assert sum(r["reject_5_adf"] for r in level) <= 0.7 * DRAWS


@pytest.mark.parametrize("model", ["C", "CT", "CS"])
def test_unrelated_walks_are_not_cointegrated(model):
    """Searching over the break date must not make a rejection easy: the critical
    values are for the infimum, so three unrelated walks should reject about once in
    20 draws. Six or more of 20 would happen in about 0.03 per cent of runs at a true
    5 per cent size, so it means the search is making rejection too easy. This is a
    guard against that and not a measure of the size, which notebook 11 estimates
    from 150 draws."""
    results = run(no_cointegration, model)
    assert sum(r["reject_5_adf"] for r in results) <= 5
    assert sum(r["reject_5_zt"] for r in results) <= 5


def test_the_statistic_is_the_minimum_over_the_trimmed_breaks():
    """The statistic is the infimum of the path, taken at the break it reports, over
    rows 15 to 85 per cent of the sample and no others."""
    y = regime_shift(np.random.default_rng(1), N)
    r = gregory_hansen.gregory_hansen(y, "CS", lags=LAGS)
    assert r["adf_star"] == r["adf"].min()
    assert r["adf_break"] == r["breaks"][np.argmin(r["adf"])]
    assert r["zt_star"] == r["zt"].min()
    assert r["breaks"].min() == int(0.15 * N)
    assert r["breaks"].max() == int(0.85 * N)
    assert len(r["adf"]) == len(r["zt"]) == len(r["breaks"])


@pytest.mark.parametrize(
    ("model", "columns"),
    [("C", ["const", "dummy", "y2"]), ("CT", ["const", "dummy", "trend", "y2"])],
)
def test_the_statistic_at_one_break_is_the_adf_of_the_ols_residual(model, columns):
    """Rebuild the design matrix by hand at one break and the statistic must be the
    ADF (no deterministic terms, fixed lags) of the residual of that regression."""
    y = level_shift(np.random.default_rng(2), N)
    r = gregory_hansen.gregory_hansen(y, model, lags=LAGS)
    b = int(r["breaks"][37])
    dummy = (np.arange(N) >= b).astype(float)
    parts = {
        "const": np.ones(N),
        "dummy": dummy,
        "trend": np.arange(N, dtype=float),
        "y2": y[:, 1:],
    }
    x = np.column_stack([parts[c] for c in columns])
    resid = sm.OLS(y[:, 0], x).fit().resid
    assert r["adf"][37] == pytest.approx(ADF(resid, lags=LAGS, trend="n").stat)


def test_the_regime_shift_design_lets_the_slopes_break():
    """Under C/S the regressors are also multiplied by the dummy."""
    y = regime_shift(np.random.default_rng(3), N)
    r = gregory_hansen.gregory_hansen(y, "CS", lags=LAGS)
    b = int(r["breaks"][10])
    dummy = (np.arange(N) >= b).astype(float)
    x = np.column_stack([np.ones(N), dummy, y[:, 1:], y[:, 1:] * dummy[:, None]])
    resid = sm.OLS(y[:, 0], x).fit().resid
    assert r["adf"][10] == pytest.approx(ADF(resid, lags=LAGS, trend="n").stat)


def test_critical_values_are_gregory_and_hansens_table_1_for_two_regressors():
    cv = gregory_hansen.CRITICAL_VALUES
    assert cv["C"] == {0.01: -5.44, 0.05: -4.92, 0.10: -4.69}
    assert cv["CT"] == {0.01: -5.80, 0.05: -5.29, 0.10: -5.03}
    assert cv["CS"] == {0.01: -5.97, 0.05: -5.50, 0.10: -5.23}


def test_the_verdict_compares_with_the_5_per_cent_value_of_its_own_model():
    y = regime_shift(np.random.default_rng(4), N)
    for model in ("C", "CT", "CS"):
        r = gregory_hansen.gregory_hansen(y, model, lags=LAGS)
        cv = gregory_hansen.CRITICAL_VALUES[model][0.05]
        assert r["critical_values"] == gregory_hansen.CRITICAL_VALUES[model]
        assert r["reject_5_adf"] == (r["adf_star"] < cv)
        assert r["reject_5_zt"] == (r["zt_star"] < cv)


def test_lags_default_to_the_information_criterion():
    """With no `lags` given the ADF lag is chosen by BIC at each break, so the path
    differs from the fixed-lag one but stays the same length."""
    y = level_shift(np.random.default_rng(5), N)
    chosen = gregory_hansen.gregory_hansen(y, "C")
    fixed = gregory_hansen.gregory_hansen(y, "C", lags=LAGS)
    assert len(chosen["adf"]) == len(fixed["adf"])
    assert not np.allclose(chosen["adf"], fixed["adf"])
    assert chosen["reject_5_adf"]


def test_the_adf_lag_used_is_reported_at_every_break():
    """A table that quotes a BIC-chosen statistic must say what lag chose it. With a
    fixed lag the path is that lag everywhere; with none it is whatever BIC picked at
    each break, it varies, and the one reported for the infimum is the one at its break."""
    y = level_shift(np.random.default_rng(7), N)
    fixed = gregory_hansen.gregory_hansen(y, "C", lags=LAGS)
    assert (fixed["adf_lags"] == LAGS).all()
    assert fixed["adf_lag"] == LAGS
    chosen = gregory_hansen.gregory_hansen(y, "C")
    assert len(chosen["adf_lags"]) == len(chosen["breaks"])
    assert np.unique(chosen["adf_lags"]).size > 1
    assert chosen["adf_lag"] == chosen["adf_lags"][np.argmin(chosen["adf"])]


def test_only_two_regressors_and_the_three_models_are_supported():
    """Table 1's values are held for two regressors only, so another number of series
    must fail loudly and not borrow a wrong critical value."""
    rng = np.random.default_rng(6)
    with pytest.raises(ValueError, match="three series"):
        gregory_hansen.gregory_hansen(rng.normal(size=(N, 2)), "C")
    with pytest.raises(ValueError, match="model"):
        gregory_hansen.gregory_hansen(rng.normal(size=(N, 3)), "CTS")
