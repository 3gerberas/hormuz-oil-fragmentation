# Statistical Arbitrage: Crude Oil Futures Market Pairs Trading

> Exact title as printed on the title page: **"Statistical Arbitrage: Crude Oil Futures Market Pairs Trading"**. The colon is replaced by " - " in the filename because a colon is unsafe in file names.

---

## Citation

- **Title:** Statistical Arbitrage: Crude Oil Futures Market Pairs Trading
- **Author:** Tommaso Zanatta
- **Supervisor:** Prof. Claudio Fontana
- **Year:** Academic Year 2024/2025
- **Source:** Master's thesis in Computational Finance (class LM-16), Dipartimento di Matematica "Tullio Levi-Civita", Università degli Studi di Padova. 120 pages including code appendix.
- **Type:** Student thesis, **not peer-reviewed**. Note the supervisor is Claudio Fontana, a co-author of the Fanelli–Fontana–Rotondi (FFR) paper this thesis extends.

---

## Plain-language summary

This is a master's thesis that takes the Fanelli–Fontana–Rotondi crude oil statistical arbitrage framework and pushes it in three directions: it adds a fourth contract (Dubai), it extends the data three years further (to March 2025), and it swaps the discrete regime-switching model for a continuous-time Ornstein–Uhlenbeck process whose parameters switch between hidden regimes. The author finds that all four benchmarks — Brent, WTI, Dubai and Shanghai — are tied together by **three** long-run relationships, and that the spread moves between **three** market regimes (calm, uncertain, crisis). When he backtests the five trading strategies over October 2023 to March 2025, none of them beats simply buying and holding, which returned 16.30% during what was a rising market. But the active strategies lose far less in bad scenarios: the worst-1%-of-cases loss is about 1.6–1.8% for the best strategies against 33.5% for buy-and-hold. His conclusion is that in a bull market these strategies are risk-reduction tools, not profit engines — and that whether statistical arbitrage looks good or bad depends heavily on which market regime you happen to backtest in.

---

## Research question

**Can the FFR statistical arbitrage framework be improved by (a) adding the Dubai contract, (b) extending the sample to March 2025, and (c) replacing the discrete-time regime-switching AR model with a continuous-time Ornstein–Uhlenbeck Hidden Markov Model?**

Why it matters, in the author's framing:

- Static cointegration assumes the spread's mean, reversion speed and volatility never change. Real oil markets go through calm periods, uncertain periods and crises (COVID-19, Russia–Ukraine), so the assumption is clearly wrong.
- FFR's sample ended June 2023. Extending it to March 2025 tests whether their conclusions survive into a different market phase.
- Four contracts instead of three widens the system, which changes what the cointegration rank can tell.

---

## Key points

1. **Four benchmarks, one system.** Brent, WTI, Dubai and Shanghai log-prices are tested jointly with Johansen.
2. **Cointegrating rank r = 3 out of N = 4** — near-maximum rank, implying only **one common stochastic trend**, i.e. a highly integrated "one great pool" reading. (This directly contradicts FFR's r = 1 out of N = 3. See "Limitations".)
3. **An OU-HMM with N = 3 regimes**, selected by BIC, identified as: (1) low volatility, strong mean reversion; (2) moderate volatility, persistent deviations; (3) high volatility and shocks including COVID-19.
4. **A practical estimation recipe:** K-Means clustering of the lagged spread provides a warm start, then online EM filtering updates parameters recursively; a Kullback–Leibler divergence constraint keeps regimes distinguishable.
5. **The regime conditions the conclusion.** In this thesis's bull-market test window, buy-and-hold wins on return; in FFR's falling-oil-price window, the arbitrage strategies won. The author makes this comparison the centrepiece of his discussion rather than hiding it.
6. **Market-neutral strategies are risk tools here.** VaR and CVaR are an order of magnitude below the benchmark's.
7. **Full Python code is published in the appendix** (Appendix A, ~35 pages), which is unusual and very useful for replication.

---

## Methods, step by step

### Step 1 — Data preparation

- Daily settlement prices, 26 March 2018 (INE launch) to 26 March 2025.
- Shanghai converted CNY→USD using daily exchange rates.
- **Calendar synchronisation:** the Shanghai Futures Exchange calendar is used as the reference because it is the shortest series; all other series are aligned to it and **nulls are preserved** for non-trading days rather than forward-filled.
- **Weekly aggregation** preserving OHLC structure: first open of the week, weekly high and low, last close, summed daily returns, last log price. The author stresses that no synthetic data is created.
- Final panel: 358 weekly observations per series, zero nulls, 2018-03-26 to 2025-03-24 (Table 3.1).
- **Train/test split:** 70/30, chronological, no shuffling.

### Step 2 — Unit root tests

Four tests on log-price levels (Table 3.2): ADF, PP, DF-GLS (null = unit root) and KPSS (null = stationarity).

| Series | ADF stat | ADF p | PP stat | PP p | DF-GLS stat | DF-GLS p | KPSS stat | KPSS p |
|---|---|---|---|---|---|---|---|---|
| Brent | −1.9610 | 0.3039 | −2.0490 | 0.2655 | −1.9604 | **0.0496** | 1.8958 | 0.0001 |
| WTI | −2.2621 | 0.1845 | −2.5705 | 0.0992 | −2.2628 | **0.0237** | 2.1310 | 0.0001 |
| Shanghai | −1.9826 | 0.2942 | −1.8262 | 0.3675 | −1.9765 | **0.0478** | 2.0604 | 0.0001 |
| Dubai | −2.5471 | 0.1044 | −2.0675 | 0.2578 | −2.4073 | **0.0162** | 2.0092 | 0.0001 |

The author concludes all four series are I(1). **⚠ See Limitations — the DF-GLS column does not support that conclusion, and the accompanying text quotes different numbers from the ones in its own table.**

### Step 3 — VAR lag selection

Lag order chosen by minimising the Schwarz Information Criterion:

```
SIC(p) = T · log|Σ̂_u| + (N·p² + N) · log T
```

- `T` = number of observations, `N` = number of series, `p` = lag order
- `Σ̂_u` = estimated residual covariance matrix; `|·|` = determinant
- First term rewards fit, second penalises complexity — minimising trades one off against the other

Result: **p = 2** (same as FFR). Log-likelihood 2208.02; FPE = 2.32·10⁻¹²; residual correlation between Brent and WTI equations ρ = 0.93.

### Step 4 — Johansen trace test

| r | Reject H₀? | Trace stat. | Critical value | p-value |
|---|---|---|---|---|
| 0 | yes | 157.792 | 47.854 | <0.05 |
| 1 | yes | 48.622 | 29.796 | <0.05 |
| 2 | yes | 20.225 | 15.494 | <0.05 |
| 3 | no | 3.225 | 3.842 | >0.05 |

Conclusion: **r = 3** with N = 4, so N − r = **1 common stochastic trend**. Specification includes an intercept in the cointegrating relations.

### Step 5 — VECM and spread construction

```
ΔY_t = μ + Π·Y_{t−1} + Σ_{i=1}^{p−1} Γ_i·Y_{t−i} + ε_t
```

- `Y_t` = vector of log-prices [Brent, Shanghai, Dubai, WTI]
- `μ` = drift, `ε_t` = white-noise residuals, `Γ_i` = short-run dynamics
- `Π = α·βᵀ` when rank(Π) = r < N: `β` holds the cointegrating vectors, `α` the adjustment speeds

Estimated eigenvalues: λ = (0.3201, 0.0955, 0.0583, 0.0113). The spread uses the **leading eigenvector β₁** (associated with λ₁ = 0.3201):

```
S_t = β₁ᵀ · Y_t ,   then mean-adjusted:  S_t − S̄
```

The reported (un-normalised) cointegration matrix β is given in the thesis as a 4×4 array with first column (2.63, 3.90, 28.50, −35.24)ᵀ for (Brent, Shanghai, Dubai, WTI).

A daily spread is then built by applying the **weekly-estimated** β₁ to daily log-prices, standardised by subtracting its mean and dividing by its standard deviation.

### Step 6 — The OU-HMM

The continuous-time process, with parameters switching by hidden regime `Z_t`:

```
dS_t = θ(Z_t)·(μ(Z_t) − S_t)·dt + σ(Z_t)·dW_t
```

- `θ_i` = mean-reversion speed in regime i — how hard the spread is pulled back
- `μ_i` = long-run mean of the spread in regime i
- `σ_i` = volatility in regime i
- `W_t` = Brownian motion (continuous random noise)

The implied one-step transition density (equation 3.13), which is what the filter actually uses:

```
(S_t | S_{t−1}, Z_t = i) ~ Normal( μ_i + (S_{t−1} − μ_i)·e^{−θ_i} ,  (σ_i²/2θ_i)·(1 − e^{−2θ_i}) )
```

In words: *given regime i, tomorrow's spread is normally distributed around a point that has moved a fraction `e^{−θ_i}` of the way back from today's value toward the regime's long-run mean, with a variance that depends on the regime's volatility and reversion speed.*

**Number of regimes** chosen by BIC (Table 3.4): N = 1 → BIC 2241.40; N = 2 → 696.53; **N = 3 → 488.48 (best)**; N = 4 → 1050.97; N = 5 → 2000.34.

**Initialisation (the practical part):**

1. K-Means clustering on the lagged daily spread during a burn-in period gives K preliminary regimes.
2. Per-cluster AR(1) coefficient by regression: `α̂_i = Σ S_t·S_{t−1} / Σ S²_{t−1}` (sums over observations in cluster i).
3. Mean-reversion speed: `θ̂_i = −log(α̂_i)` — this is the bridge from discrete AR(1) persistence to continuous-time decay.
4. Long-run mean: `μ̂_i = m_i/(1 − α_i)` where `m_i = E[S_t] − α_i·E[S_{t−1}]`.
5. Volatility: `σ̂_i = √( 2θ_i·η_i² / (1 − α_i²) )`, with `η_i` the standard deviation of the AR(1) residuals in regime i.
6. Transition matrix from empirical counts: `p_ij = (transitions i→j) / (total transitions from i)`, rows normalised, with **Laplacian smoothing** so rare transitions do not produce zeros.

**Filtering and updating:**

Forward recursion by Bayes' rule (equation 3.14):

```
α_t^i  ∝  Σ_j α_{t−1}^j · p_ji · p(S_t | S_{t−1}, Z_t = i)
```

normalised so the probabilities sum to one. `α_t^i` is the probability of being in regime i at time t given everything seen so far. Sufficient statistics `J_ij^t, O_i^t, G_i^t(f)` are updated incrementally with a decaying learning rate `ρ_t = t^{−0.5}` (citing Cappé & Moulines 2009). A **KL-divergence floor (threshold ≈ 0.2)** between regime emission distributions prevents mode collapse — if two regimes become too similar, their parameters are perturbed apart.

### Step 7 — Trading strategies

The same five as FFR, plus buy-and-hold as the benchmark: Plain Vanilla, Probability Interval (ProbI), Realized Increment (RI), Prediction Interval (PredI), Predicted Increment (PI). All are backtested in a **walk-forward** setup, with entries on threshold crossings and exits when the spread crosses zero in the signal's direction; position sizing is beta-weighted.

---

## Data

- **Instruments:** Brent, WTI, Dubai and Shanghai (INE) crude oil futures — daily settlement prices.
- **Period:** 26 March 2018 – 26 March 2025 (weekly panel 2018-03-26 → 2025-03-24, 358 observations each).
- **Backtest window:** **27 October 2023 – 25 March 2025** — described by the author as "a persistent bull market period".
- **Currency:** Shanghai converted to USD with daily CNY/USD rates.
- **Data provider: not stated.** The thesis says the series "were sourced" and mentions heterogeneous date formats in source files (ISO and MM/DD/YYYY), implying manual downloads from more than one provider, but names no vendor. **This is a real gap for anyone wanting to replicate.**
- **Tools:** Python. The code listings use **Polars** (`pl.DataFrame`) and **NumPy**; the OU-HMM class is hand-written. No econometrics package is named in the listings shown, though Johansen/VAR output formatting suggests `statsmodels`.

---

## Results

**Strategy performance, 27 Oct 2023 – 25 Mar 2025 (Table 4.1):**

| Strategy | Cumulative return | Max drawdown | Sharpe | Calmar |
|---|---|---|---|---|
| **Buy and Hold** | **16.30%** | 19.35% | **1.54** | **3.24** |
| Plain Vanilla | −0.03% | 0.03% | −1.12 | −0.77 |
| Probability Interval | 1.40% | 0.84% | 0.90 | 1.28 |
| Realized Increment | 2.17% | 1.19% | 1.12 | 1.39 |
| Prediction Interval | 0.87% | **0.40%** | 0.69 | 1.67 |
| Predicted Increment | 0.20% | 0.99% | 0.15 | 0.16 |

**Risk analysis (Table 4.2, Monte Carlo KDE):**

| Metric | Buy & Hold | Plain Vanilla | ProbI | RI | PredI | PI |
|---|---|---|---|---|---|---|
| Mean simulated return | 86.25% | −2.14% | −2.14% | 1.66% | 0.66% | 0.15% |
| Std. dev. | 78.20% | 1.86% | 1.86% | 1.50% | 0.97% | 1.06% |
| Skewness | 1.430 | 0.031 | 0.031 | 0.018 | 0.002 | 0.005 |
| Kurtosis | 4.948 | 0.075 | 0.075 | 0.072 | 0.070 | 0.071 |
| VaR 99% | 33.49% | 6.41% | 6.41% | 1.79% | **1.59%** | 2.31% |
| CVaR 99% | 41.52% | 7.02% | 7.02% | 2.28% | **1.91%** | 2.67% |

**Other findings:**

- Cointegration rank r = 3 among four benchmarks (see Step 4).
- Three regimes identified, with regime 3 capturing COVID-19-type shocks.
- The spread shows a sharp, atypical excursion in 2020–2021, which the author attributes to the pandemic and flags as a period when the stationarity assumption weakens.
- ACF of the spread decays slowly, PACF cuts off after lag 1 — consistent with AR(1)-type mean reversion.
- **Comparison with FFR:** the author reports FFR's PredI and ProbI as returning **72.77% and 56.37%**, and explains the divergence by market regime — FFR's test window had falling oil prices (good for market-neutral relative value), his had rising prices (good for long-only). *Note: those two numbers do not appear in either version of FFR held in this folder; v3's Table 5 reports 15.18% and 10.43%. The figures may come from an intermediate version or a different table. Treat them as unverified.*

---

## Limitations

**Acknowledged by the author:**

- The backtest window is short (17 months) and one-directional (bull market), so results are regime-specific by construction.
- The initial OU parameters are method-of-moments estimates, not maximum likelihood — they are starting values only.
- Regime identifiability is fragile enough to require KL-divergence regularisation and parameter clipping.
- The 2020–2021 COVID excursion violates the stationarity assumption underlying the whole approach.
- PredI and PI "could potentially improve with further parameter tuning".

**Problems worth noticing (two of these are flagged elsewhere in the thesis documents):**

1. **The unit-root conclusion contradicts the thesis's own table.** The text says ADF, PP *and DF-GLS* all fail to reject the unit root, but the reported DF-GLS p-values (0.0496, 0.0237, 0.0478, 0.0162) **all reject at the 5% level**. The text also quotes "0.0097 and 0.0191" for Dubai and WTI — neither number appears in Table 3.2. The thesis's rule is not to repeat this: the unit-root decision rule is written *before* running the tests.
2. **r = 3 out of N = 4 is the maximum possible rank for I(1) series**, and near-full rank from a trace test is a classic signature of over-rejection. The thesis treats this baseline as contested, and rightly so.
3. **"We refit a VECM... under the chosen cointegration rank r = 4"** — an internal inconsistency, since the chosen rank is 3 and r = 4 would mean no cointegration at all (stationary series).
4. **No data provider is named.** Without that, exact replication is impossible, and Dubai in particular cannot be sourced reliably for free.
5. **No transaction costs are reported anywhere in the results.** FFR estimate contract-specific costs (Brent 5.80, Shanghai 53.71, WTI 20.24, Dubai 1.52 bps). Returns of 0.2–2.2% over 17 months would be very sensitive to costs, and Shanghai's cost alone could erase them.
6. **No statistical significance testing of performance.** There is no Sharpe ratio test, no data-snooping correction, no confidence interval — unlike FFR, who run Ledoit–Wolf and White's Reality Check. The Sharpe ratios in Table 4.1 are point estimates from 17 months of data.
7. **The spread uses only the first eigenvector** when r = 3 relationships were found. Two-thirds of the estimated long-run structure is discarded without discussion.
8. **Dubai's settlement mechanics are not discussed.** The ICE Dubai contract settles against monthly averages of Platts assessments, which induces a moving-average structure that biases unit-root tests toward non-rejection — plausibly part of why the rank came out so high.
9. **Weekly β applied to daily prices** (Step 5) is assumed valid rather than tested.
10. **Not peer-reviewed**, and supervised by a co-author of the paper it extends.

---

## Math difficulty

**Medium.**

| Concept | Effort |
|---|---|
| Unit root tests (ADF, PP, DF-GLS, KPSS) | easy |
| VAR, SIC lag selection | easy |
| Johansen trace test, VECM, α/β decomposition | medium |
| Generalised eigenvalue problem behind Johansen | medium (it can be used without deriving it) |
| Ornstein–Uhlenbeck process and its transition density | medium — the formula is given explicitly, no derivation needed |
| HMM forward filtering (Bayes recursion) | medium |
| Method-of-moments estimation, AR(1) regression | easy |
| K-Means | easy |
| KL divergence | easy to use, medium to reason about |
| Online EM with decaying learning rate | medium |
| Monte Carlo / KDE, VaR, CVaR | easy |

This is **markedly easier than FFR v3**: there is no measure change, no Radon–Nikodym derivative, no martingale theory. The hardest object is the OU transition density, and it is given ready to code.

---

## Replicability

**Yes — this is the most replicable paper in the folder, and the closest thing to a worked template for this thesis.**

**Easy:**

- The entire econometric pipeline (unit roots → VAR lag selection → Johansen → VECM → spread) is standard `statsmodels`.
- The OU-HMM is only a Gaussian HMM with a specific transition density; it can be implemented directly from equation (3.13), or approximate it with `statsmodels`' `MarkovAutoregression`.
- K-Means warm start is `sklearn.cluster.KMeans`.
- **The complete Python source is in Appendix A of the thesis** (~35 pages: data preprocessing, the OUHMM class, all five strategies). That removes most of the implementation risk.
- Risk metrics (VaR, CVaR, drawdown, Sharpe, Calmar) are straightforward.

**Hard:**

- **Getting the same data.** No provider is named, and Dubai is the hard one. The fallback (Brent + WTI + Shanghai from FRED and `akshare`) drops Dubai, which means r = 3 cannot be reproduced exactly — FFR's three-series system is reproduced instead.
- **Reproducing r = 3 specifically** is contingent on Dubai, and given the over-rejection concern it may not be desirable.
- The online EM with decaying learning rate and KL regularisation has fiddly numerical behaviour; expect to spend time on stability.

**What to simplify:**

1. Run the three-series system (Brent, WTI, Shanghai) and treat Dubai as a bonus.
2. Fit the regime model offline on an expanding window rather than implementing streaming EM.
3. Skip the Monte Carlo KDE and report empirical VaR/CVaR plus a bootstrap.
4. **Add what he omitted** — transaction costs and a Sharpe significance test. Doing that would already be an improvement on this thesis, and is cheap.

---

## Relevance to this thesis

**High — second only to FFR, and arguably more useful as a model of scope and structure.**

- This is the "**Zanatta baseline**" referred to throughout the proposal: four series, 358 weekly observations to 2025-03-24, VAR(2) by Schwarz, **r = 3, one common trend, "one great pool"**. The baseline chapter has to reconcile this with FFR's r = 1 (two common trends, partial fragmentation) — that reconciliation is contribution ★5.
- It is the source of the warning about the DF-GLS contradiction. The exact numbers are available to cite when explaining why a unit-root decision rule is fixed in advance.
- It is a **second target for the replication gate** ("if N = 4, also attempt Zanatta's r = 3").
- The thesis's data rules — **shortest-calendar synchronisation (Shanghai as reference), preserve nulls, weekly aggregation preserving OHLC** — come directly from this thesis's Section 3.1.2. This file records where they came from.
- It confirms the judgement that **neither predecessor tests the stability of the cointegrating vector**. Zanatta lets the spread's *parameters* switch regimes, but β₁ is estimated once on the full weekly sample and then applied to everything, including across COVID and the Ukraine shock. That is precisely the assumption the Gregory–Hansen / Bai–Perron chapter attacks.
- **Its weaknesses are opportunities.** No transaction costs, no significance tests, one short bull-market window, a contradicted unit-root conclusion, and a rank result that looks like over-rejection. A thesis that fixes these is a contribution, and this document is the evidence for arguing that in the literature chapter.

---

## Glossary

- **Statistical arbitrage** — a strategy expected to profit on average across many trades, without any single trade being risk-free.
- **Cointegration** — non-stationary series that share a long-run relationship, so some fixed combination of them is stationary.
- **I(1)** — integrated of order one: non-stationary in levels, stationary after one difference.
- **Unit root** — the property that makes a series behave like a random walk. ADF, PP and DF-GLS test for its presence; KPSS tests the opposite.
- **DF-GLS** — a more powerful variant of the ADF test that removes deterministic terms by generalised least squares first.
- **KPSS** — a test whose null hypothesis is stationarity, used to cross-check ADF-type tests.
- **VAR(p)** — vector autoregression with p lags.
- **VECM** — VAR rewritten with an explicit error-correction term, appropriate for cointegrated series.
- **Π = αβᵀ** — the long-run matrix factored into cointegrating vectors (β) and adjustment speeds (α).
- **Cointegrating rank (r)** — number of independent long-run relationships; with N series there are N − r common stochastic trends.
- **Schwarz Information Criterion (SIC/BIC)** — a model-selection score that penalises extra parameters; lower is better.
- **Eigenvalue / eigenvector (in Johansen)** — the Johansen procedure solves an eigenvalue problem; larger eigenvalues indicate stronger cointegrating relationships, and the corresponding eigenvectors define the stationary spreads.
- **Ornstein–Uhlenbeck (OU) process** — the canonical continuous-time mean-reverting process; the continuous analogue of AR(1).
- **Mean-reversion speed (θ)** — how fast the process is pulled back to its long-run mean. Linked to AR(1) persistence by θ = −log(α).
- **Hidden Markov Model (HMM)** — a model with unobserved states that switch according to fixed probabilities, each state producing different observable behaviour.
- **Emission / transition density** — the probability distribution of the next observation given the current state.
- **Forward filtering** — computing the probability of each hidden state given all observations up to now, recursively.
- **Expectation–Maximisation (EM)** — iterative fitting for models with unobserved variables. "Online" EM updates as data arrives instead of re-running on the whole history.
- **Sufficient statistics** — running summaries (sums, cross-products) that contain everything needed to update parameter estimates.
- **K-Means clustering** — partitioning data into K groups by proximity to group centres; here used to produce sensible starting parameters.
- **Kullback–Leibler (KL) divergence** — a measure of how different two probability distributions are. A minimum KL distance between regimes keeps them from collapsing into each other.
- **Laplacian smoothing** — adding a small constant to counts so that never-observed transitions get non-zero probability.
- **Mode collapse** — when a multi-state model degenerates because its states become indistinguishable.
- **Walk-forward backtest** — simulating trading so that at each point only past information is used.
- **Sharpe ratio** — return per unit of volatility.
- **Calmar ratio** — return divided by maximum drawdown; a return-per-unit-of-worst-loss measure.
- **Maximum drawdown** — largest peak-to-trough decline in portfolio value.
- **VaR / CVaR** — Value-at-Risk: loss not exceeded with a given probability. Conditional VaR (Expected Shortfall): average loss when VaR is exceeded.
- **Kernel Density Estimation (KDE)** — a way of drawing a smooth estimated distribution from simulated or observed data.
- **Market-neutral** — a portfolio constructed so overall market direction should not affect it; here, long and short legs of the spread.
- **Skewness / kurtosis** — third and fourth moments: asymmetry of a distribution, and how fat its tails are.
