# A Hidden Markov Model for Statistical Arbitrage in International Crude Oil Futures Markets

> **Note on versions.** The folder contains two files of this paper: arXiv:2309.00875**v1** (2 September 2023) and arXiv:2309.00875**v3** (13 February 2026). This summary is based on **v3**, the newer one. A dedicated section at the end ("Appendix: what changed between v1 and v3") records the differences, because one of them reverses a headline conclusion.

---

## Citation

- **Title:** A Hidden Markov Model for Statistical Arbitrage in International Crude Oil Futures Markets
- **Authors:** Viviana Fanelli (University of Foggia), Claudio Fontana (University of Padova), Francesco Rotondi (Bocconi University)
- **Year / version:** arXiv:2309.00875v3 [q-fin.GN], dated 13 February 2026 (paper's own date line: 16 February 2026). v1 was 2 September 2023.
- **Source:** arXiv preprint. The PDF does not state a journal of publication. A "*Journal of Banking and Finance* 2026 version" is **not** verifiable from this PDF and is treated as unconfirmed.
- **Keywords given by the authors:** pairs trading; crude oil futures; cointegration; spread process; mean-reverting process; regime switching; stochastic filtering; EM algorithm. JEL: C51, C58, G11, G15.

---

## Plain-language summary

Brent, WTI and the Shanghai (INE) crude oil futures are all contracts on roughly the same thing — a barrel of oil — so their prices cannot drift apart forever. The authors build a portfolio of the three whose value ("the spread") tends to wander away from zero and then come back. Trading it is simple in principle: when the spread is far from zero, bet that it will return; close when it crosses zero again. The novelty is that the authors do not assume the spread always behaves the same way. They let it switch between two hidden "moods" (regimes) — one calmer, one more volatile — and use a filtering algorithm that re-estimates the model every two weeks as new prices arrive, so the model stays tuned to current conditions. Trading rules that use the model's *forecast* of tomorrow's spread beat rules that only look at the spread's past, and the strategies stay profitable after realistic trading costs. Their most striking finding is structural rather than profit-related: among the three contracts, only Shanghai actually moves to close the gap when the three prices fall out of line.

---

## Research question

**Can international investors earn profits from statistical arbitrage strategies that include the Shanghai crude oil futures (launched March 2018), alongside the two established benchmarks Brent and WTI — and does modelling the spread as a regime-switching process beat simpler rules?**

Why it matters:

- Shanghai INE crude is institutionally different from Brent and WTI: it is quoted in Chinese yuan, has trading restrictions, and its deliverable basket is Middle Eastern and Asian grades. Those differences can cause temporary segmentation from the Atlantic benchmarks — and temporary segmentation is exactly what a relative-value trader wants.
- Pairs trading profits are known to decay as markets mature (Do & Faff, 2010). A newly introduced contract is therefore a natural place to look for opportunities that still exist.
- Methodologically, prior work assumed a fixed relationship between the prices. Earlier studies (Caporin et al. 2019; Lee & Papanicolaou 2016) show the relationship suffers structural breaks and depends heavily on the sample window. The authors' response is to hold the long-run vector fixed but let the *spread's dynamics* switch regimes.

---

## Key points

1. **Three contracts jointly, not pairwise.** They claim to be the first to test cointegration on Brent + Shanghai + WTI together, rather than two at a time.
2. **A regime-switching model for the spread.** The spread follows an AR(1) process whose intercept, persistence and volatility are all controlled by an unobservable two-state Markov chain (an "AR-HMM").
3. **Online estimation.** Parameters are re-estimated recursively with a filter-based EM algorithm — each new observation updates the estimate without re-running everything, so the model is continuously current.
4. **Forward-looking beats backward-looking.** Strategies built on the model's one-step-ahead forecast (PredI, PI) consistently outperform strategies built only on the spread's historical distribution (ProbI, RI).
5. **Three legs can rescue a dead pair.** Brent–WTI, WTI–Dubai and Shanghai–WTI showed **no** cointegration over the training sample (checked with both Johansen and Engle–Granger). Yet three-contract combinations including those same legs were tradable. Adding a third contract can create a cointegrating relationship where no pair has one.
6. **Shanghai is the adjusting series.** The error-correction coefficient is significant only for Shanghai (0.419, 1% level); Brent and WTI do not adjust. Causality runs from Brent and WTI into Shanghai in the long run. This is the paper's explanation for why strategies containing Shanghai pay: the leg that corrects itself is the leg that makes mean reversion tradable.
7. **Honest statistics.** Ledoit–Wolf Sharpe test, White's Reality Check for data snooping, stationary bootstrap for risk measures, and 100 randomised initialisations to rule out EM local optima.

---

## Methods, step by step

### Step 1 — Establish that the prices are I(1)

They run ADF, Phillips–Perron and the Perron (1997) breakpoint unit-root test on each price series.

- p-values on levels (Table 2): Brent 0.9434 / 0.8535 (Shanghai) / 0.9423 (WTI) for ADF, similar for PP and breakpoint Perron — i.e. **cannot reject a unit root**, so the levels are non-stationary.
- On first differences, all p-values ≤ 1% — so one difference is enough.
- Conclusion: all three series are **I(1)** (integrated of order one).

*Intuition:* a price level wanders like a random walk and never settles; its day-to-day *changes* do settle. "I(1)" is the label for that.

### Step 2 — Test for cointegration with Johansen's trace test

A VAR(2) (two lags, chosen by the Schwarz information criterion) is fitted:

```
F_t = a0 + A1·F_{t-1} + A2·F_{t-2} + u_t
```

- `F_t` = the 3-vector of prices (Brent, Shanghai, WTI) at time t
- `A1, A2` = 3×3 coefficient matrices; `a0` = intercept vector; `u_t` = white-noise errors

Johansen trace results (Table 3):

| Null hypothesis | Trace statistic | Critical value | p-value | Reject? |
|---|---|---|---|---|
| r = 0 | 35.5106 | 29.7976 | 0.0099 | yes |
| r ≤ 1 | 10.0981 | 15.4948 | 0.3074 | no |
| r ≤ 2 | 0.8131 | 3.8415 | 0.5153 | no |

So **r = 1**: exactly one cointegrating relationship among three series, hence **two common stochastic trends**.

*Intuition:* `r` counts the independent long-run "tethers" holding the prices together. With three series and one tether, the system is only partially tied together.

### Step 3 — Estimate the VECM and extract the spread

```
ΔF_t = π0 + Π0·F_{t-1} + Π1·ΔF_{t-1} + Π2·ΔF_{t-2} + ε_t
```

- `Δ` = first difference (today minus yesterday)
- `Π0` has rank 1, so it factors as `Π0 = α·βᵀ`
- `β` = the long-run (cointegrating) vector — the recipe for the spread
- `α` = the **adjustment coefficients** — how fast each series is pulled back toward equilibrium

Estimated adjustment coefficients (their equation 4.1; standard errors in parentheses):

| Series | α | s.e. | Significant? |
|---|---|---|---|
| Brent | 0.059 | 0.151 | no |
| **Shanghai** | **0.419** | 0.121 | **yes, 1%** |
| WTI | 0.063 | 0.149 | no |

Resulting spread (their equation 4.2):

```
S_t = F_t^B − 0.6982·F_t^S − 0.3402·F_t^W + 0.4322
```

- `F^B, F^S, F^W` = Brent, Shanghai and WTI futures prices
- The coefficients are the portfolio weights: long 1 Brent, short 0.6982 Shanghai and 0.3402 WTI, plus a cash constant
- Note the coefficients sum to roughly −0.04 — the authors use this near-zero sum to argue that roll yields largely cancel inside the spread

ADF and PP reject a unit root in `S_t`; KPSS cannot reject stationarity. So the spread is stationary — a tradable object.

### Step 4 — Model the spread as a regime-switching AR(1)

```
S_{t+1} = γ(X_t) + α(X_t)·S_t + η(X_t)·z_t
```

- `S_t` = the spread today
- `X_t` = the hidden regime at time t — an unobservable Markov chain with N states and transition matrix Π
- `γ_i` = intercept in regime i (with `α_i`, it sets the level the spread is pulled toward)
- `α_i` = persistence in regime i. **`|α_i| < 1` is what makes the spread mean-revert**: each step, the spread keeps only a fraction `α_i` of its current distance, so it decays back toward its long-run level
- `η_i` = volatility (size of random shocks) in regime i
- `z_t` = independent standard normal noise ("a random draw, mean 0, variance 1")

In plain terms: *tomorrow's spread = a regime-specific anchor + a regime-specific fraction of today's spread + regime-specific random noise.*

The authors note (Remark 2.1) that this is the discrete-time version of a **regime-switching Ornstein–Uhlenbeck process**:

```
dS_t = a(X_t)·(β(X_t) − S_t)·dt + ξ(X_t)·dW_t
```

- `a` = speed of mean reversion, `β` = long-run mean, `ξ` = volatility, `W_t` = Brownian motion
- Mapping: `α = e^{−a·Δ}`, `γ = β·(1 − e^{−a·Δ})`, `η = ξ·√((1 − e^{−2aΔ})/(2a))`, where Δ is the observation interval

They deliberately work in discrete time, because the continuous-time EM algorithm relies on measure changes under which volatility is invariant — so volatility could not be estimated at all in continuous time.

### Step 5 — Filter the hidden regime and estimate parameters (filter-based EM)

The regime `X_t` is never observed, so it has to be inferred from the spread. The machinery (from Elliott, Aggoun & Moore 1995; Erlwein & Mamon 2009):

- Change measure from P to an equivalent P̃ under which the observations are independent of the chain; the Radon–Nikodym derivative is a product of likelihood ratios `λ_t`, collected in a diagonal matrix `D_t`.
- Track three running quantities: `J_t^{ij}` (number of jumps from state i to state j), `O_t^i` (time spent in state i), `T_t^i(f)` (sums of observation functions while in state i).
- Recursive filters: `X̂_{t+1} = Π·D_{t+1}·X̂_t`, with analogous recursions for J, O, T.
- Parameter updates (their equation 2.7), e.g. `π̂_{ij} = Ĵ^{ij}/Ô^j` — the estimated transition probability is literally *jumps from i to j divided by time spent in j*, which is the intuitive counting estimator.

Numerical practicalities they document (Remark 2.2): asymmetric initial guesses for Π (symmetric ones cause instability); initial γ, α, η from an OLS AR(1) fit on the first 20 observations; truncation of any update that moves more than 10× from the previous estimate; and a **batch update every m = 10 steps** (≈ two weeks) rather than every day, to stabilise estimates.

**Choosing N:** they fit N ∈ {1, 2, 3} and pick the N minimising mean forecast error. **N = 2** wins.

Estimated parameters at end of training (Table 4, baseline): π̂11 = 0.8588, π̂22 = 0.9732; regime 1 (γ̂ = 0.4705, α̂ = 0.6214, η̂ = 1.8343) and regime 2 (γ̂ = 0.0855, α̂ = 0.8164, η̂ = 1.2187). Both regimes are persistent; regime 1 has higher long-run level and higher volatility.

### Step 6 — Five trading strategies

All use the cointegration vector as portfolio weights, normalised by **gross notional exposure** `G_t = |λ0| + Σ_k |λ_k|·F_t^k`, so results do not depend on how the vector is scaled. A position is opened when a signal fires and closed when the spread changes sign.

| # | Name | Rule | Type |
|---|---|---|---|
| 1 | **PV** (plain vanilla) | Open whenever S_t ≠ 0 | benchmark |
| 2 | **ProbI** (probability interval) | Open when S_t falls outside `μ̂ ± |q_{α/2}|·σ̂` estimated on a rolling window (equivalent to a z-score / Bollinger rule) | backward-looking |
| 3 | **PredI** (prediction interval) | Open when S_t falls outside the model's forecast interval `E[S_t | F_{t−1}] ± |q_{α/2}|·√Var[S_t | F_{t−1}]` | **model-based** |
| 4 | **RI** (realized increment) | Open when the realised increment `x_t = S_t/S_{t−1} − 1` exceeds empirical quantiles | backward-looking |
| 5 | **PI** (predicted increment) | Open when the *predicted* increment `x̂_t = E[S_{t+1}|F_t]/S_t − 1` exceeds those quantiles | **model-based** |

`α` here is the "bandwidth level" (confidence level setting band width), **not** the AR coefficient — the paper reuses the symbol. Baseline α = 0.20; they sweep 0.05–0.30. Smaller α = wider bands = less trading.

Benchmarks: buy-and-hold S&P 500 and the Invesco DB Oil Fund ETF, both in excess of the risk-free rate.

### Step 7 — Performance measurement

Daily mark-to-market return (their equation 3.1):

```
r_t = Σ_k [ I_t^k · (F_t^k − F_{t−1}^k)/F_{t−1}^k · (F_{t−1}^k|λ_k| / G_{t−1}) ] − Σ_k [ |ΔI_t^k| · (c_k·F_t^k|λ_k| / G_t) ]
```

- `I_t^k` ∈ {1, −1, 0} = long / short / flat in contract k; `ΔI_t^k` is non-zero only on days a position opens or closes
- `c_k` = transaction cost for contract k
- First term = mark-to-market P&L weighted by each leg's share of gross exposure; second term = costs
- If no position is open, `r_t = 0`

Aggregate return `R = Π(1 + r_t) − 1`, annualised by multiplying by 250/n. Sharpe ratio is computed on these excess returns (no risk-free subtraction, since returns are already excess).

Because the daily series is full of zeros when flat (Remark 4.2 — the zeros dilute the mean and attenuate the Sharpe ratio), they also report **trading-window returns** `R_j^TW`: the compounded return between the opening and closing of trade j.

Transaction costs are **contract-specific**, estimated as the average effective daily half bid–ask spread following Hain et al. (2018) — Table 1:

| Contract | cost (bps) |
|---|---|
| Brent | 5.80 |
| Shanghai | 53.71 |
| WTI | 20.24 |
| Dubai | 1.52 |

---

## Data

- **Series:** daily and weekly nearest-maturity continuous futures prices for Brent, WTI, Shanghai (converted CNY→USD) and, in the contract-choice section, Dubai.
- **Source:** Datastream, with mnemonics stated: `LLCC.01` (Brent), `NCLC.01` (WTI), `SICC.01` (Shanghai), `OLDUB1M` (Dubai).
- **Period:** 26 March 2018 (Shanghai INE launch) to 30 June 2023 — **1,373 daily** and **273 weekly** observations.
- **Train/test split:** training to 30 June 2022; test sample **1 July 2022 – 30 June 2023** (261 daily / 52 weekly observations).
- **Frequency choice:** cointegration analysis on **weekly** data (daily is noisier); filtering and trading on **daily** data. Daily-frequency cointegration results are in Supplementary Material; conclusions unchanged but performance is better with weekly cointegration.
- **Software:** not stated anywhere in the PDF. The output tables resemble EViews/MATLAB conventions, but that is a guess, not something the paper says.
- **Roll handling:** continuous nearest-maturity series; they argue roll yield largely cancels because the cointegrating coefficients nearly sum to zero. No explicit roll-date table is reported.

---

## Results

**Main test sample (Brent–Shanghai–WTI, α = 0.20), Table 5:**

| | PV | ProbI | PredI | RI | PI | S&P | Oil ETF |
|---|---|---|---|---|---|---|---|
| Annualised return R | −0.91% | 10.43% | **15.18%** | −2.44% | 2.30% | 11.74% | −28.47% |
| Annualised Sharpe | −0.0025 | 0.8335* | **1.1792*** | −0.1508 | 0.2359 | 0.6729 | −0.7436 |
| p-value (Ledoit–Wolf) | 0.5125 | 0.0765 | 0.0615 | 0.635 | 0.3790 | 0.2360 | 0.8710 |
| Number of trades | 37 | 24 | 12 | 30 | 35 | — | — |
| Mean trade return | −0.02% | 0.42%** | **1.20%**** | −0.08% | 0.07% | — | — |
| % winning trades | 51.35% | 66.67% | **83.33%** | 40.00% | 57.14% | — | — |

(*, **, *** = 10%, 5%, 1% significance.)

**Bandwidth sensitivity:** PredI is best at α = 0.30 (SR 1.1010), 0.25 (1.2562), 0.20 (1.1792) and 0.15 (1.3032); at α = 0.05 PI takes over (SR 1.3136). White's Reality Check rejects "no superior strategy" and names PredI (or PI at the smallest α) as best, with p-values 0.0650, 0.0745, 0.0360, 0.0335, 0.0110 across the α grid.

**Risk (Table 7, stationary bootstrap, 2,000 replications, expected block length 20):** PredI has the mildest tail — daily VaR95% −1.3178%, ES95% −1.8155%, maximum drawdown −5.7282%, against −15.5447% for the S&P and −39.4747% for the oil ETF.

**Different contract sets (Table 8, α = 0.20):**

| Combination | best Sharpe (strategy) |
|---|---|
| Brent–Shanghai–WTI | 1.1792* (PredI) |
| Brent–Shanghai | **1.7738*** (PredI)**, R = 36.21% |
| Brent–Dubai | 1.8156*** (PI) / 1.8001*** (PV) |
| Brent–Shanghai–Dubai | 1.3569** (PI) |
| Brent–WTI–Dubai | 1.5607*** (PredI) |
| Brent–Shanghai–WTI–Dubai | 1.5781*** (PI) |

**Robustness:** returns and Sharpe decline roughly linearly as costs are scaled 80%–120% of Table 1 values; performance degrades when the training sample is shortened (moving `t0` forward), with some windows failing the cointegration test altogether; sensitivity to the split date `tB` is mild.

**Initialisation robustness (Tables 4 and 6):** over 100 random initialisations, PredI's mean R = 0.1679 (s.d. 0.0349) and mean SR = 1.2718 (s.d. 0.254), t-ratios ≈ 4.8–5.0 — so results are not an artifact of one lucky EM starting point.

---

## Limitations

**Acknowledged by the authors:**

- The Shanghai contract is young, so the sample is short and unavoidably dominated by COVID-19 and the Russia–Ukraine shock (they show performance degrades as the training window shrinks).
- EM converges slowly; early filtered estimates are unstable, and the likelihood is non-concave with possible local maxima (addressed, not eliminated, by the 100-run check).
- Numerical instabilities require ad hoc truncation and batching.
- Daily returns are diluted by long flat stretches, weakening Sharpe-based tests (Remark 4.2).
- The strategies are not pure arbitrage: there is no guarantee the spread ever reverts, and margin calls can make a position expensive to hold.
- Estimates of γ in regime 2 are close to zero and comparatively unstable across initialisations.

**Additional ones worth noting:**

- **The cointegrating vector λ is held fixed while only the spread's dynamics switch regimes.** The authors themselves cite evidence (Caporin et al. 2019; Lee & Papanicolaou 2016) that the vector has structural breaks — but they do not test it. This is the gap this thesis addresses.
- **Currency.** Shanghai prices are converted CNY→USD, which embeds the exchange rate — an additional I(1) process — into the series. The paper does not test whether the cointegration is partly a currency relationship.
- **Roll yield is argued away, not tested.** The "coefficients sum to ≈ 0 so roll effects cancel" argument is plausible but is not backed by an explicit robustness check in the paper.
- **The test sample is one year (52 weekly / 261 daily observations).** Sharpe ratios estimated on one year are noisy, which the Ledoit–Wolf p-values (several only at the 10% level) reflect.
- **Version instability of a headline claim** — see the appendix below. The same data produced opposite conclusions about the Brent–WTI–Dubai trio in v1 and v3.

---

## Math difficulty

**Hard** — this is the most mathematically demanding paper in the folder.

Concepts needed:

| Concept | Where it appears | Rough effort |
|---|---|---|
| Unit roots, ADF / PP / KPSS | Step 1 | easy |
| VAR and VECM, Johansen trace test | Steps 2–3 | medium |
| AR(1) processes and stationarity conditions | Step 4 | easy |
| Markov chains, transition matrices | Step 4 | medium |
| Hidden Markov models, filtering, forward recursions | Step 5 | medium |
| **Measure change / Radon–Nikodym derivative** | Step 5 | **hard** — this is measure-theoretic probability |
| **Martingale increments, filtrations** | Step 5 | **hard** |
| **Filter-based (online, recursive) EM** | Step 5 | **hard** — quite different from off-the-shelf `hmmlearn` EM |
| Ornstein–Uhlenbeck / SDEs | Remark 2.1 | hard (but only needed for the interpretation, not for implementation) |
| Bootstrap methods (stationary, circular block) | Results | medium |

The good news: **Steps 1–3 and 6–7 involve no hard mathematics at all**, and they are where the thesis-relevant content sits. Only Step 5 (the filtering derivation) is genuinely hard, and it can be replaced by a standard HMM library at the cost of losing the "online" property.

---

## Replicability

**Partially, yes — with a substitution.**

**Easy (3–5 days):**

- Downloading Brent and WTI (FRED) and Shanghai INE (via `akshare`) — free.
- Unit-root tests, VAR lag selection, Johansen trace test, VECM: all one-liners in `statsmodels` (`adfuller`, `VECM`, `coint_johansen`).
- Constructing the spread and checking its stationarity.
- Implementing the five trading rules — they are simple threshold rules; PV/ProbI/RI need no model at all.
- Performance measurement: equation (3.1) is arithmetic.

**Hard:**

- **The filter-based EM algorithm.** Implementing equations (2.6)–(2.7) from scratch, including the measure change and the numerical guards, is a research-engineering task on its own.
- **Exact replication of their numbers.** They use Datastream series; free sources (FRED, akshare, Investing.com) differ in settlement conventions, so expect close-but-not-identical figures. Dubai (`OLDUB1M`) is effectively unobtainable without a licence.
- White's Reality Check and the Ledoit–Wolf test require careful bootstrap implementation (though both have public reference code).

**What can be simplified without losing the substance:**

1. **Replace the online filter-based EM with an offline HMM fit** — `hmmlearn`'s `GaussianHMM`, or a Markov-switching AR via `statsmodels.tsa.regime_switching.MarkovAutoregression`, which fits exactly the model in equation (2.2). This loses the "updates with each new observation" feature but keeps regimes, forecasts and the PredI/PI signals. The model can be re-fitted on an expanding window every 10 observations to approximate the batch update with m = 10.
2. **Use N = 2 directly** rather than searching over N.
3. **Drop Dubai** and work with Brent, WTI and Shanghai only (the base case of this thesis).
4. **Report trading-window returns** alongside daily ones — cheap to compute and it fixes the zero-dilution problem.


---

## Relevance to this thesis

**Very high — this is the single most important paper in the folder for this work.**

- It is the **direct predecessor** of the thesis, referred to throughout as "FFR".
- It supplies the **replication gate**: Brent/Shanghai/WTI, weekly, 2018-03-26 → 2023-06-30, VAR(2) by Schwarz, target r = 1 and Shanghai α = 0.419***. Every number needed for that check is in this summary's Results section.
- It supplies the **headline test**: the thesis's Q2 asks whether Shanghai's α = 0.419 collapses after March 2026. That number comes from here.
- It supplies the **gap the thesis fills**: FFR regime-switch the *spread dynamics* while holding the cointegrating vector λ fixed, explicitly citing evidence that λ has breaks. The thesis tests the stability of λ itself with Gregory–Hansen / Bai–Perron. This paper is the reason that gap exists.
- It supplies **reusable apparatus** the thesis adopts: contract-specific transaction costs (Table 1), Ledoit–Wolf Sharpe testing, White's Reality Check, stationary bootstrap, 100 randomised initialisations, and trading-window returns.
- It supplies the **justification for N ≥ 3**: Brent–WTI showed no cointegration in their training sample, confirmed with Engle–Granger both ways, so Brent + WTI alone is not a sufficient system.

---

## Glossary

- **Statistical arbitrage** — a trade that is expected to profit on average over many repetitions, but can lose on any single occasion. Not a riskless arbitrage.
- **Pairs trading** — the classic version: buy one asset, sell a related one, bet the gap between them closes.
- **I(1) / integrated of order one** — the series itself is non-stationary (wanders), but its first difference is stationary.
- **Stationary** — statistical properties (mean, variance) do not change over time.
- **Unit root** — the technical property that makes a series non-stationary in the random-walk sense. ADF and PP test for it; KPSS tests the opposite null.
- **Cointegration** — two or more non-stationary series share a long-run relationship, so some fixed combination of them *is* stationary.
- **Cointegrating rank (r)** — the number of independent long-run relationships in a system. With N series, there are **N − r common stochastic trends**.
- **Johansen trace test** — a likelihood-ratio test for how many cointegrating relationships exist.
- **VAR(p)** — vector autoregression: each variable regressed on p lags of all variables.
- **VECM** — vector error correction model: a VAR rewritten so it contains an explicit "pull back toward equilibrium" term.
- **Adjustment coefficient (α)** — in a VECM, how strongly a series is pulled back when the system is out of equilibrium. α ≈ 0 means the series ignores the disequilibrium; it *leads*.
- **Weakly exogenous** — a series with α not significantly different from zero: it drives the system rather than responding to it.
- **Spread** — here, the stationary linear combination of the three futures prices; the thing actually traded.
- **Hidden Markov model (HMM)** — a model where the system occupies one of several unobserved "states", jumping between them with fixed probabilities, and each state produces different observable behaviour.
- **Regime switching** — allowing model parameters to change depending on which hidden state is active.
- **Ornstein–Uhlenbeck (OU) process** — the standard continuous-time mean-reverting process; the continuous-time twin of an AR(1).
- **EM algorithm** — Expectation–Maximisation: an iterative method for fitting models with unobserved variables. Alternates "guess the hidden states" and "re-estimate the parameters".
- **Filter-based / online EM** — a version that updates estimates recursively with each new observation instead of re-processing the whole history.
- **Filtering** — estimating the current hidden state from observations up to now.
- **Filtration (F_t)** — the formal name for "all information available up to time t".
- **Radon–Nikodym derivative** — the ratio that converts probabilities under one measure into probabilities under another; the technical device that makes the filtering recursions tractable.
- **Martingale increment** — a random step whose expected value, given the past, is zero.
- **Sharpe ratio** — mean return divided by standard deviation of returns; return per unit of risk.
- **Ledoit–Wolf Sharpe test** — a bootstrap test of whether a Sharpe ratio is significantly different from zero, robust to non-normal, serially correlated returns.
- **White's Reality Check (WRC)** — a test for data snooping: given a whole set of strategies tried on the same data, does the best one genuinely beat the benchmark, or is it just the luckiest?
- **Stationary bootstrap** — resampling in random-length blocks, preserving serial dependence in the data.
- **VaR / Expected Shortfall** — Value-at-Risk: the loss not exceeded with a given probability. ES: the average loss *given* that the VaR level is breached.
- **Maximum drawdown (MDD)** — the largest peak-to-trough fall in cumulative value.
- **Gross notional exposure** — total market value of all long and short legs; used here to normalise returns so they do not depend on the arbitrary scale of the cointegrating vector.
- **Bandwidth level (α in the strategy rules)** — the confidence level setting how wide the no-trade band is. Careful: the paper also uses α for the AR coefficient and for the VECM adjustment coefficients.
- **Roll yield** — the price gap created when a continuous futures series switches from an expiring contract to the next one.

---

## Appendix: what changed between v1 and v3

Both PDFs are held in the folder and the difference matters, because it is a documented case of the same data producing opposite conclusions under different measurement conventions.

| | **v1** (2 Sep 2023) | **v3** (13 Feb 2026) |
|---|---|---|
| Transaction costs | A single flat cost for all contracts: **c = 80 bps** in the main analysis, **c = 20 bps** in the Dubai comparison | **Contract-specific** costs estimated as average effective half bid–ask spread (Table 1): Brent 5.80, Shanghai 53.71, WTI 20.24, Dubai 1.52 bps |
| Claim about the traditional trio | Abstract: strategies on the three traditional futures (Brent, WTI, Dubai) "**do not yield profitable investment opportunities**"; conclusion says profitable statistical arbitrage in those three "seems to have been exhausted". Table 6: R between −0.01% and 7.22%, Sharpe 0.6195 (PV) / 0.7115 (ProbI) / 0.6852 (PredI) | Table 8: **Brent–WTI–Dubai reaches Sharpe 1.5607*** (PredI)** and Brent–Dubai reaches 1.8156*** (PI)** — both significant at 1% |
| Normalisation | Cointegration vector used directly | Normalised by **gross notional exposure** `G_t`, making performance invariant to the vector's scale |
| Headline framing | Shanghai is profitable, traditional benchmarks are not | (i) Shanghai strategies are profitable under conservative costs; (ii) **model-based strategies beat model-free ones**; (iii) three contracts enable arbitrage even without pairwise cointegration |
| Extra apparatus in v3 | — | Trading-window returns `R^TW`, White's Reality Check, Ledoit–Wolf test, 100-run initialisation robustness (Tables 4 and 6), bootstrap VaR/ES/MDD (Table 7) |

**The lesson:** a flat 80 bps cost assumption crushed Dubai, whose real cost is 1.52 bps. Measurement conventions — cost treatment and return normalisation — flipped a published conclusion. Every convention should be declared explicitly in the methodology chapter.
