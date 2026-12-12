# From Trends to Transitions: ARIMA Powered by Hidden Markov Regimes for Adaptive Forecasting

---

## Citation

- **Title:** From Trends to Transitions: ARIMA Powered by Hidden Markov Regimes for Adaptive Forecasting
- **Authors:** Jyoti Badge (Assistant Professor, Department of Mathematics, VIT Bhopal University, India), Badrikanath Praharaj (undergraduate, School of Electronics and Electrical Engineering, VIT Bhopal), Dnyanesh Kavate (undergraduate, School of Computer Sciences, VIT Bhopal)
- **Year:** 2025
- **Source:** *IAENG International Journal of Applied Mathematics*, Volume 55, Issue 12, December 2025, pages 4229–4240. Manuscript received 7 July 2025; revised 11 October 2025.
- **Keywords:** ARIMA, Hidden Markov Model, Regime-Switching, Indian Stock Market, S&P BSE Sensex, Quantitative Finance

---

## Plain-language summary

This paper tries to make a simple forecasting model smarter by letting it know what kind of market it is in. First it fits an ARIMA model — a standard statistical tool that predicts tomorrow from a few recent days — to daily returns of India's Sensex index. Whatever the ARIMA model fails to explain (its "residuals") is then fed to a Hidden Markov Model, which sorts the days into three unobserved market moods: bull, bear and sideways. The trading rule is deliberately simple: be fully invested in a bull regime, half invested sideways, and out of the market in a bear regime. A refined version blends the three regimes by probability instead of picking one, so the portfolio shifts gradually. The authors report a spectacular backtest — 3,040.88% total return, 40.44% annualised, Sharpe 4.63 — against 141.41% for plain ARIMA. They themselves flag possible overfitting and the absence of transaction costs, and there is a further problem they do not name: the allocation uses probabilities computed with knowledge of the entire sample, including the future.

---

## Research question

**Can combining ARIMA's short-term linear forecasting with HMM-based regime detection produce a regime-sensitive allocation strategy that outperforms ARIMA, HMM, ARIMA-ANN and static hybrids in an emerging market (India)?**

Why the authors say it matters:

- ARIMA assumes constant variance and ignores regime shifts; emerging markets like India experience frequent structural breaks and policy shocks.
- HMMs detect regimes but, on their own, do not forecast.
- Prior Indian work is mostly ARIMA–ANN or ARIMA–ML, which is accurate but not interpretable and gives no probabilistic regime tracking.
- Their stated gap: nobody has directly studied a hybrid ARIMA–HMM regime-switching framework for the Indian stock market.

---

## Key points

1. **HMM is applied to ARIMA residuals, not raw returns** — the idea is that ARIMA removes the linear structure so the HMM can concentrate on what is left.
2. **Three regimes (bull / sideways / bear)**, selected as the best risk-return trade-off by a sensitivity sweep over 2–5 states.
3. **A regime-based allocation rule**: 100% / 50% / 0% equity exposure.
4. **The "adaptive" upgrade**: replace the hard regime label with a probability-weighted blend, `w_t = Σ_i P(S_t = i | X_{1:T})·α_i`, so exposure moves smoothly instead of jumping.
5. **The adaptive version is the only profitable one.** The plain hybrid ARIMA-HMM loses money (−26.65%); the adaptive version returns 3,040.88%. The difference comes entirely from how regime information is turned into weights — which the authors present as their main insight.
6. **The reported performance is implausibly good** and the paper's own conclusion admits as much.

---

## Methods, step by step

### Step 1 — Transform prices to log returns

```
r_t = log( P_t / P_{t−1} )
```

- `r_t` = log return on day t; `P_t` = Sensex closing level on day t
- Log returns stabilise variance and behave more like a normal distribution than raw price changes

### Step 2 — Fit ARIMA(1,0,1)

```
r_t = μ + φ₁·r_{t−1} + θ₁·ε_{t−1} + ε_t
```

- `μ` = constant mean return
- `φ₁` = AR(1) coefficient — how much of yesterday's return carries into today
- `θ₁` = MA(1) coefficient — how much of yesterday's *shock* carries into today
- `ε_t` = white-noise error, `ε_t ~ N(0, σ²)`

In plain words: *today's return = an average level + a bit of yesterday's return + a bit of yesterday's surprise + a fresh surprise.* "(1,0,1)" means one AR term, no differencing (returns are already stationary), one MA term.

Estimates: μ = 0.0004 (p = 0.057, marginal), φ₁ = −0.2256 and θ₁ = 0.2009, **both statistically insignificant**; residual variance 0.0001. The authors concede the predictive power is weak.

Diagnostics (Table II): Ljung-Box Q(1) = 0.00, p = 0.99 (no residual autocorrelation); Jarque-Bera = 44,882.86, p = 0.001 (strongly non-normal); skewness −1.33; kurtosis 23.35; heteroskedasticity test H = 1.13, p = 0.07.

### Step 3 — Fit a three-state Gaussian HMM to the residuals

The HMM is defined by three objects:

1. **Initial state distribution:** `π_i = P(S₁ = i)` — probability of starting in regime i
2. **Transition probabilities:** `a_ij = P(S_{t+1} = j | S_t = i)`, with each row summing to 1 — the chance of moving from regime i to regime j tomorrow
3. **Emission densities:** `X_t | S_t = i ~ N(μ_i, σ_i²)` — in regime i, observations are normally distributed with that regime's own mean and variance

- `S_t` = the hidden regime on day t, taking values in {1, 2, 3}
- The feature set combines log returns with the ARIMA(1,0,1) residuals

**Estimation:** the **Baum–Welch algorithm** (maximum likelihood via Expectation–Maximisation). **Decoding:** the **Viterbi algorithm** recovers the single most likely sequence of regimes.

### Step 4 — Allocation rule

Discrete version (equation 7):

```
w_t = 1.0  if S_t = Bull
w_t = 0.5  if S_t = Sideways
w_t = 0.0  if S_t = Bear
```

Adaptive version (equation 9):

```
w_t = Σ_{i=1}^{3} P(S_t = i | X_{1:T}) · α_i        with α_i ∈ {0.0, 0.5, 1.0}
```

- `P(S_t = i | X_{1:T})` = the **smoothed** probability of regime i at time t **given the whole sample X₁ to X_T**
- The weight is a confidence-weighted blend of the three regime weights rather than a hard choice

**⚠ Note the conditioning set.** `X_{1:T}` includes observations *after* time t. See Limitations.

### Step 5 — Performance evaluation

```
R_t^p = w_t · r_t
```

Portfolio return = allocation weight × index return that day. Metrics: total return, annualised return, Sharpe ratio, maximum drawdown.

### Step 6 — Sensitivity analysis

Repeat everything with 2, 3, 4 and 5 hidden states, comparing total return, annualised return, Sharpe and maximum drawdown.

---

## Data

- **Series:** daily closing values of the **S&P BSE Sensex** (India's main equity index).
- **Period:** **January 2015 – May 2025**. Regime tables report 2,558–2,562 days in total.
- **Source:** BSE India's official website.
- **Market:** Indian equities. **No commodity, oil or futures data at all.**
- **Software/tools:** **not stated**. The methods (Baum-Welch, Viterbi, Gaussian HMM, ARIMA) are all available in `statsmodels` and `hmmlearn`, but the paper names no package or language.
- **Transaction costs:** **none modelled** (acknowledged).
- **Out-of-sample split:** **none reported.** The paper describes no train/test division; results appear to be computed over the full sample.

---

## Results

**Descriptive statistics of Sensex log returns (Table I):** mean 0.000420; standard deviation 0.010536; skewness −1.363898; kurtosis 20.944393; min −0.141017; max 0.085947; median 0.000631.

**HMM regime distribution (Table III):** Bull 1,226 days (47.93%), Sideways 1,226 days (47.93%), Bear 106 days (4.14%).

**Regime summary (Table IV):** Bear mean −0.0013, s.d. 0.0340; Sideways mean 0.0003, s.d. 0.0082; Bull mean 0.0006, s.d. 0.0081.

**HMM transition matrix (Table V):**

| From → To | Bear | Sideways | Bull |
|---|---|---|---|
| Bear | 0.00 | 1.00 | 0.00 |
| Sideways | 0.989 | 0.00 | 0.011 |
| Bull | 0.142 | 0.00 | 0.858 |

**Model performance comparison (Table XII) — the headline table:**

| Model | Total return | Annualised return | Sharpe | Max drawdown |
|---|---|---|---|---|
| ARIMA | 141.41% | 9.09% | 0.56 | −38.34% |
| HMM | −27.30% | −3.10% | −0.31 | −38.81% |
| ARIMA–HMM (static hybrid) | −26.65% | −3.01% | −0.32 | −37.00% |
| ARIMA–ANN | 134.09% | 8.76% | 0.73 | −28.95% |
| **Adaptive ARIMA–HMM** | **3040.88%** | **40.44%** | **4.63** | **−19.62%** |

**Sensitivity to the number of hidden states (Table XIII):**

| States | Total return | Annualised | Sharpe | Max drawdown |
|---|---|---|---|---|
| 2 | 97.11% | 6.91% | 1.29 | −8.57% |
| **3** | 3040.88% | 40.44% | **4.63** | −19.62% |
| 4 | **5803.82%** | 49.45% | 4.44 | −18.39% |
| 5 | 3651.01% | 42.91% | 3.57 | −20.34% |

The authors read this as three states giving the best risk-return balance, four states being the aggressive choice, and five states showing overfitting.

---

## Limitations

**Acknowledged by the authors:**

- "The exceptionally high cumulative returns observed (3040.88% for three regimes and 5803.82% for four) suggest possible **overfitting**."
- **No transaction costs** are modelled, which "may overstate the practical applicability of the results."
- Smoothed probabilities **delay reaction** to abrupt shifts.
- **Misclassification during extreme events** such as the 2020 crash.
- Dependence on "complete historical data."
- Future work should add transaction costs, **out-of-sample validation**, and macroeconomic indicators.

**Serious problems to note:**

1. **Look-ahead bias in the headline strategy.** The adaptive weight uses `P(S_t = i | X_{1:T})` — the *smoothed* probability, conditioned on the **entire sample including the future**. A real investor on day t only has `X_{1:t}` (the *filtered* probability). The Viterbi decoding used in the discrete version has the same problem: it is a whole-path decoding. This alone can explain a Sharpe of 4.63, and it is not a small technicality — it is the difference between a result and an artifact. The paper's oblique phrase "dependence on complete historical data" is the closest it comes to naming this.
2. **No out-of-sample test.** Everything appears to be in-sample. A Sharpe of 4.63 on in-sample data with a look-ahead signal is not evidence of anything.
3. **The regime labels in the ARIMA-HMM tables are internally inconsistent.** Table VIII labels "Bull" as the state with mean −0.00176 and the *highest* volatility (0.03402) — that is a bear regime by every definition used earlier in the paper. Table VII gives Bear 1,227 days (47.97%) and Bull 104 days (4.07%), the mirror image of Table III. The labels appear to have been swapped somewhere, and the text then describes "the Bull state... exhibiting negative skewness and excess kurtosis, indicating pronounced downside risk despite its optimistic label" without resolving it.
4. **Impossible-looking transition matrices.** In Tables V and IX, the diagonal entries for Bear and Sideways are exactly **0.00**, meaning those regimes can never persist for two consecutive days — while the tables also report the Sideways regime occupying 1,226 consecutive-ish days of the sample. These two facts cannot both be true. Something is mis-specified or mis-reported.
5. **The ARIMA model is statistically empty.** Both AR and MA coefficients are insignificant, and the Ljung-Box test shows no autocorrelation to model in the first place. So the "residuals" the HMM is fitted to are essentially the raw returns minus a constant. The two-stage structure does little work.
6. **The Sharpe ratio is not tested for significance**, and no data-snooping correction is applied even though five model variants and four state-counts were tried.
7. **The comparison is not like-for-like.** ARIMA, HMM and ARIMA-ANN are evaluated as allocation strategies too, but it is not clear they were given the same smoothing and probability-weighting advantage.
8. **No relevance to commodities.** Equity index, single market, no futures, no cointegration.

---

## Math difficulty

**Easy to Medium** — the easiest paper in the folder.

| Concept | Effort |
|---|---|
| Log returns | easy |
| ARIMA(p,d,q), AR and MA terms | easy — standard undergraduate time series |
| Stationarity | easy |
| Gaussian HMM: initial distribution, transition matrix, emissions | medium |
| Baum-Welch (EM for HMMs) | medium to use, harder to derive; `hmmlearn` does it in one line |
| Viterbi algorithm | medium — dynamic programming, no calculus |
| Smoothed vs filtered probabilities | **medium and conceptually important** — this is the distinction the paper gets wrong |
| Ljung-Box, Jarque-Bera, heteroskedasticity tests | easy |
| Sharpe ratio, drawdown | easy |

There is no measure theory, no SDEs, no cointegration. If FFR is a 9/10 in difficulty and Zanatta a 6/10, this is a 3/10.

---

## Replicability

**Yes, easily — probably in two or three days.** But reproducing it is not the same as it being worth reproducing.

**Easy:**

- Sensex daily data is freely downloadable (BSE India, Yahoo Finance as `^BSESN`).
- `statsmodels.tsa.arima.model.ARIMA(order=(1,0,1))` — one line.
- `hmmlearn.hmm.GaussianHMM(n_components=3)` gives Baum-Welch fitting, `.predict()` gives Viterbi, `.predict_proba()` gives smoothed probabilities — one line each.
- The allocation rule is three if-statements.
- Performance metrics are arithmetic.

**Hard:**

- **Reproducing 3040.88% exactly** will depend on details the paper does not give (feature scaling, HMM initialisation, random seed, exact date range). Expect a different number.
- Nothing else is hard. There is no computational challenge here.

**What is worth doing instead of a straight replication:**

Run it **twice** — once as published (smoothed probabilities over the full sample) and once honestly (filtered probabilities `P(S_t = i | X_{1:t})`, expanding-window re-fitting, plus transaction costs). The gap between the two numbers is a genuine, publishable-quality finding for a bachelor thesis, and it is a clean, cheap demonstration of exactly the methodological discipline the thesis is built around. **This would make a strong illustrative box in a literature or methodology chapter.**

---

## Relevance to this thesis

**Low as a source; moderate as a cautionary example.**

- The thesis is about **cointegration and structural breaks in crude oil benchmarks**. This paper has no oil, no futures, no cointegration and no structural-break testing. It is off-topic for the main line of argument.
- The thesis **explicitly excludes** machine-learning-style trading strategies and "Sharpe ratios as the primary metric." This paper is exactly what the thesis does not do.
- Where it *is* useful: as a **worked example of the failure modes the thesis is designed to avoid** — no out-of-sample test, no cost model, no significance test, no trial counting, and a headline number that is too good to be true. Trial counting and the point that measurement conventions can flip a conclusion both have a natural illustration here.
- It is also a legitimate citation for the **general regime-switching literature** if the background chapter needs a sentence on HMM applications outside commodities, or if a reviewer asks why a simple ARIMA-HMM was not applied.
- Concretely useful: the **smoothed vs filtered probability distinction**. Applying `predict_proba` on a full fitted sample rather than an expanding window is a look-ahead error that this paper makes.

---

## Glossary

- **ARIMA(p, d, q)** — AutoRegressive Integrated Moving Average. `p` = number of past values used, `d` = number of times the series is differenced to make it stationary, `q` = number of past error terms used. ARIMA(1,0,1) = one lag, no differencing, one error term.
- **AR (autoregressive) term** — predicts today from past *values*.
- **MA (moving average) term** — predicts today from past *errors*.
- **Residual** — what the model failed to explain: actual minus predicted.
- **Log return** — `log(P_t/P_{t−1})`; the standard return measure in finance because it adds up over time.
- **Stationarity** — statistical properties do not change over time.
- **Hidden Markov Model (HMM)** — a model with unobserved states that switch by fixed probabilities, each producing observations with its own distribution.
- **Regime** — one of the hidden states; here bull, bear or sideways.
- **Transition matrix** — the table of probabilities of moving from each regime to each other regime.
- **Emission density** — the distribution of observations produced by a given regime.
- **Baum-Welch algorithm** — the EM algorithm specialised to HMMs; finds the parameters that maximise likelihood.
- **Viterbi algorithm** — finds the single most likely *sequence* of hidden states over the whole sample.
- **Filtered probability** — `P(S_t = i | X_{1:t})`: the probability of regime i using **only information up to t**. This is what a real-time trader can use.
- **Smoothed probability** — `P(S_t = i | X_{1:T})`: the probability of regime i using the **entire sample**, including the future. Better estimates, but **not available in real time**.
- **Look-ahead bias** — using information in a backtest that would not have been available at the time. The single most common way a backtest produces fake profits.
- **Overfitting** — a model that fits the specific sample's noise rather than a repeatable pattern.
- **Out-of-sample validation** — testing on data not used to fit the model.
- **Sharpe ratio** — mean excess return divided by standard deviation of returns.
- **Maximum drawdown** — the largest peak-to-trough fall in portfolio value.
- **Ljung-Box test** — tests whether a series has any remaining autocorrelation.
- **Jarque-Bera test** — tests whether data is normally distributed, using skewness and kurtosis.
- **Skewness / kurtosis** — asymmetry of a distribution; how fat its tails are. Kurtosis of 20.9 (vs 3 for a normal distribution) means extreme days are far more common than a bell curve predicts.
- **Heteroskedasticity** — variance that changes over time; in finance, volatility clustering.
- **Sensex (S&P BSE Sensex)** — the benchmark index of the Bombay Stock Exchange, 30 large Indian companies.
- **ANN / LSTM** — artificial neural network / long short-term memory network; machine-learning alternatives used as comparison models.
