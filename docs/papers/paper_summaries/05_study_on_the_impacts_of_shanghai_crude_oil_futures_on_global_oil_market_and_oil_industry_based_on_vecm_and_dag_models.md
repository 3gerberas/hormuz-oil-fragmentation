# Study on the impacts of Shanghai crude oil futures on global oil market and oil industry based on VECM and DAG models

---

## Citation

- **Title:** Study on the impacts of Shanghai crude oil futures on global oil market and oil industry based on VECM and DAG models
- **Authors:** Peng Di, Qi Zhang (School of Economics and Management & Academy of Chinese Energy Strategy, China University of Petroleum-Beijing), Arash Farnoosh (IFP Energies nouvelles, IFP School, Rueil-Malmaison, France)
  - *Note:* the HAL citation block lists the authors as "Qi Zhang, Peng Di, Arash Farnoosh" while the article's own title page lists "Peng Di, Qi Zhang, Arash Farnoosh". Check the journal version for the definitive order.
- **Year:** 2021
- **Source:** ***Energy***, 2021, Volume 223, article 120050. DOI: 10.1016/j.energy.2021.120050. Open-access copy via HAL (hal-03151102), submitted 24 February 2021.
- **Peer-reviewed:** yes — *Energy* is a well-established Elsevier journal.
- **Funding:** National Natural Science Foundation of China (No. 71974197, No. 71774171) and Beijing Social Science Fund (No. 18GLC084).
- **Keywords:** Shanghai crude oil futures; price transmission; vector error correction model; directed acyclic graph; hedging risk

---

## Plain-language summary

China is the world's largest oil importer and has long been a price taker, paying what it calls an "Asian Premium". In March 2018 it launched its own crude futures contract on the Shanghai International Energy Exchange (INE) to build a benchmark for medium sour crude. This paper asks, after roughly two years of trading, whether that worked. Using daily prices for nine crudes — the international benchmarks, Asian references and Chinese domestic grades — the authors run three complementary analyses. Granger causality tests, including a rolling-window version, show who leads whom. A vector error correction model measures the long-run relationships and which prices actually adjust when the system falls out of line. A directed acyclic graph (a statistical method for extracting causal direction from same-day correlations) maps how a price shock travels through the markets within a single day, before and after the Shanghai launch. The verdict is mixed but clear: WTI and Brent still lead everything; Shanghai does **not** adjust to long-run disequilibrium, so its long-run pricing power is weak; but it has acquired real same-day influence in Asia, particularly on Dubai, and it is a much better hedging instrument for Chinese crude than WTI or Brent. It is on the road to becoming a regional Asian benchmark, but it is not one yet.

---

## Research question

**After two years of trading, what role does the Shanghai crude oil futures contract play in global oil price transmission, and is it an effective hedging tool for Chinese market participants?**

Broken into the four questions the authors pose in the introduction:

1. Has the Shanghai contract integrated into the global oil markets?
2. If so, how does its price affect and get affected by other markets — what is the transmission structure?
3. Has it become the benchmark for medium sour crude, regionally or globally?
4. Is it an efficient risk-hedging instrument?

Why it matters: China imports over 70% of its oil, much of it from the Middle East. Having no domestic pricing benchmark means paying prices set elsewhere. The INE contract was launched explicitly to build a medium-sour benchmark and provide a hedging venue.

---

## Key points

1. **Shanghai is weakly exogenous in the long run.** Its VECM adjustment coefficient α is **not significant** — it does not correct back toward equilibrium. The authors read this as limited long-run pricing efficiency. **⚠ This directly contradicts Fanelli, Fontana & Rotondi, who find Shanghai's α = 0.419 significant at 1%. See "Relevance" below — this contradiction is useful to the thesis.**
2. **WTI and Brent remain the global price setters** in every test the paper runs.
3. **But Shanghai has gained contemporaneous (same-day) influence.** After its listing, the DAG shows a new edge **SC → Dubai**, and transmission onward to Shengli, Daqing and the OPEC basket.
4. **Shengli crude's role changed.** Before the launch, Shengli received prices; after, the direction Shengli → Tapis appears, and Shengli's contribution to Brent and WTI variance increases.
5. **Shanghai is a far better hedge for Chinese crude**: hedge ratio 0.702 and hedging effectiveness 0.359 against Shengli, versus 0.109 (Brent) and 0.090 (WTI).
6. **Two cointegrating relationships among nine series** (r = 2, so seven common stochastic trends) — a much lower rank than the "one great pool" papers report.
7. **Shengli is excluded from the cointegrating vectors** (its β is insignificant), while Shanghai's β *is* significant — so Shanghai does belong to the long-run system even though it does not adjust within it.
8. **Methodological contribution:** combining VECM (long run), DAG (same-day causality) and forecast error variance decomposition (dynamic contribution), rather than relying on any one of them.

---

## Methods, step by step

### Step 1 — Granger causality, full sample and rolling window

A standard Granger test asks whether past values of one series help predict another. Run on all 72 ordered pairs of the nine series; 38 pairs show causality.

The **rolling-window** version re-runs the test on a moving window (sizes 25, 30 and 35 days; results reported for 25) and **counts how many times the null is rejected**. This turns a single static answer into a measure of how persistently one market leads another.

### Step 2 — The VECM

```
ΔY_t = Π·Y_{t−1} + Σ_{i=1}^{p−1} Γ_i·ΔY_{t−i} + ε_t
```

with

```
Π = Σ_{i=1}^{p} A_i − I        and        Γ_i = − Σ_{j=i+1}^{p} A_j
```

- `Y_t` = K×1 vector of the nine prices; `A_i` = K×K parameter matrices from the underlying VAR(p); `I` = identity matrix
- `ε_t` = K×1 disturbance vector, zero mean, covariance Σ, i.i.d. normal
- `Δ` = first difference

If the series are cointegrated, `Π` has reduced rank and factors as `Π = α·β'`:

```
ΔY_t = α·β'·Y_{t−1} + Σ Γ_i·ΔY_{t−i} + ε_t
```

- **`β` (K×r)** = the **cointegration parameters** — the long-run relationships
- **`α` (K×r)** = the **adjustment parameters** — how fast each series corrects when the system is out of equilibrium
- **`β'·Y_{t−1}`** = the **error correction term**, the thing that distinguishes a VECM from a plain VAR
- `Γ` = short-run dynamics; `r` = number of cointegrating equations; `p−1` = lag order

**Rank selection** by Johansen's trace statistic:

```
−T · Σ_{i=r+1}^{K} ln(1 − λ̂_i)
```

- `T` = sample size, `λ̂_i` = the i-th estimated eigenvalue, `r` = the hypothesised number of cointegrating vectors
- Null: at most r cointegrating vectors

**Lag selection** by LR, FPE, AIC, HQIC and SBIC, with a final choice made by Lagrange Multiplier diagnostics.

**Two restriction tests** they run, which are the methodologically interesting part:

- **Exclusion test (β = 0 for a given variable):** does this series belong in the long-run relationship at all?
- **Weak exogeneity test (α = 0 for a given variable):** does this series respond to disequilibrium, or does it drive the system from outside?

### Step 3 — Directed Acyclic Graph (DAG) via the PC algorithm

A VECM tells you about lagged relationships but leaves **same-day** (contemporaneous) causality hidden inside the residual correlation matrix. The DAG extracts it.

The **PC algorithm** (Spirtes, Glymour & Scheines) works on the correlation matrix of the VECM residuals:

1. Start with a **complete undirected graph** — every pair of residuals connected. Remove edges that fail an unconditional correlation test.
2. **Condition on third variables:** for each remaining edge, test the partial correlation given other variables, removing edges that become insignificant. Repeat with larger conditioning sets.
3. **Orient the edges** using the collider rule: if X–Y and Y–Z are adjacent but X and Z are not, the structure is X → Y ← Z (if and only if Y is not in the separating set of X and Z), and further rules propagate directions until the graph is fully directed and acyclic.

Significance is tested with **Fisher's z statistic**:

```
z(ρ_{XY.C}, n) = (1/2)·√(n − |C| − 3) · ln( |1 + ρ_{XY.C}| / |1 − ρ_{XY.C}| )
```

- `ρ_{XY.C}` = partial correlation between X and Y conditioning on the set C
- `|C|` = number of variables in C; `n` = sample size
- The `ln((1+ρ)/(1−ρ))` part is **Fisher's transformation**, which turns a correlation (bounded in [−1, 1]) into something approximately normally distributed so a standard test can be applied

*Intuition:* if A and B are correlated but that correlation vanishes once you control for C, then C is probably the common cause, and there is no direct A–B link. The PC algorithm does this systematically and then uses the pattern of what survives to infer arrow directions.

Because only 461 observations are available, they use a **10% significance level** for the graph, following Spirtes et al.'s advice for small samples. The restrictions pass Sims' likelihood ratio test for over-identification.

### Step 4 — Forecast error variance decomposition (FEVD)

Once the DAG gives a contemporaneous ordering of the variables, that ordering is used for the variance decomposition. FEVD answers: *of the uncertainty in forecasting market X, what percentage traces back to shocks originating in each market?* Reported at horizons of 1, 15 and 30 days.

### Step 5 — DCC-GARCH hedge ratios

```
H_t | I_{t−1} = Cov(R_{s,t}, R_{f,t} | I_{t−1}) / Var(R_{f,t} | I_{t−1})
```

- `H_t` = the **hedge ratio**: how many units of futures to hold per unit of spot exposure
- `R_{s,t}` = spot return, `R_{f,t}` = futures return, `I_{t−1}` = information available yesterday
- This is the **minimum-variance hedge ratio**, the same object the thesis's risk chapter is built around

```
HE_t = ( Var(R_{s,t}) − Var(R'_{s,t}) ) / Var(R_{s,t})
```

- `HE` = **hedging effectiveness**: the fraction of spot-return variance removed by hedging
- `R'_{s,t}` = the hedged portfolio's return
- HE = 0.359 means the hedge removed 35.9% of the variance

**DCC-GARCH** (Dynamic Conditional Correlation GARCH) lets the covariance and variance in the ratio change over time, so the hedge ratio is dynamic rather than a single fixed number.

---

## Data

- **Nine series**, daily settlement prices in **US dollars**, representing five geographic markets:

| Market | Series |
|---|---|
| America | WTI |
| Europe | Brent |
| Africa | OPEC basket |
| Middle East | Dubai |
| Asia-Pacific | Tapis, Minas |
| China | Daqing spot, **Shengli spot**, **Shanghai crude futures (SC)** |

- **Main period:** **26 March 2018 – 31 December 2019**, **461 trading days**.
- **Comparison period (pre-launch):** **13 January 2016 – 23 March 2018**, chosen because 13 January 2016 was China's latest refined-oil price reform.
- **Currency:** SC is settled in RMB and converted using the daily exchange rate.
- **Sources:** the **Wind terminal**, the **Energy Information Administration** and the **Federal Reserve**.
- **Missing data handling:** where trading calendars differ, **the previous trading day's observation is carried forward**. (See Limitations — the thesis explicitly forbids this.)
- **Why Shengli and OPEC:** Shengli is the only Chinese grade deliverable against the SC contract; the OPEC basket is China's main import source. This is a deliberate departure from earlier studies that used Daqing.
- **Software:** not stated. The output formatting (HQIC, SBIC, LM diagnostics) is characteristic of **Stata** or **EViews**, but that is inference, not something the paper says.

---

## Results

**Descriptive statistics (Table 1, returns in % = 100·ln(p_t/p_{t−1})):**

| | Mean | Max | Min | S.D. | Kurtosis | Skewness |
|---|---|---|---|---|---|---|
| Brent | −0.011 | 13.303 | −7.251 | 1.958 | 6.147 | −0.021 |
| WTI | −0.015 | 13.694 | −8.234 | 2.077 | 5.535 | 0.065 |
| Daqing | 0.009 | 8.617 | −9.939 | 2.076 | 2.436 | −0.303 |
| Dubai | 0.006 | 9.062 | −7.801 | 1.875 | 2.476 | −0.237 |
| Tapis | 0.008 | 7.075 | −7.728 | 1.755 | 1.817 | −0.282 |
| Minas | 0.010 | 8.250 | −9.582 | 2.021 | 2.285 | −0.257 |
| OPEC | 0.004 | 10.147 | −4.999 | 1.504 | 4.553 | 0.336 |
| **SC** | 0.003 | 7.161 | −5.249 | **1.471** | 1.907 | −0.041 |
| Shengli | 0.032 | 8.401 | −9.887 | 2.064 | 2.091 | −0.366 |

SC has the **lowest volatility** in the sample. All returns are non-normal (Jarque-Bera), and ADF rejects a unit root in returns. Cross-market return correlations run from **0.751 to 0.992**, which the authors take as evidence of a highly integrated world market.

**Granger causality:** 38 of 72 pairs significant. SC ↔ Daqing is bidirectional; Shengli → SC is one-way; SC ↔ Dubai is bidirectional; SC has causal effects on Tapis and Minas. **SC does not Granger-cause Brent or WTI.**

**Rolling window (window 25, count of rejections):** Brent and WTI dominate everything (400+ rejections against most series). SC's outward counts are small (5 against Brent, 17 against WTI, 28–37 against the Asian and Chinese grades) while inward counts are large (396 from Brent, 403 from WTI, 244 from Dubai). **Dubai has a notably strong effect on SC.**

**Cointegration:** VAR(4) chosen; trace test finds **r = 2** among nine variables.

**Exclusion test (β = 0):** all series significant except **Shengli**, which is excluded from the cointegrating vectors. **SC is significant** in both vectors.

**Weak exogeneity test (α = 0):** **OPEC, SC and Shengli are not significant** — all three are weakly exogenous and do not adjust. Brent, WTI, Daqing, Dubai, Tapis and Minas do adjust. A joint test of all restrictions gives statistic 10.353, p = 0.241 — restrictions not rejected.

**The two cointegrating equations:**

```
Brent_{t−1} = 21.594 − 0.456·Daqing + 1.818·Dubai − 2.046·Tapis + 1.006·Minas + 1.01·OPEC − 0.498·SC
WTI_{t−1}   = 62.112 + 1.547·Daqing + 0.973·Dubai − 6.938·Tapis + 0.745·Minas + 4.637·OPEC − 0.365·SC
```

**Adjustment coefficients (Appendix Table 1):** Brent −0.215 / 0.074; WTI −0.196 / 0.047; Daqing 0.055 / −0.017; Dubai 0.127 / −0.045; Tapis 0.064 / −0.034; Minas 0.123 / −0.048; **OPEC, SC and Shengli restricted to zero**. Brent, WTI and Dubai have the largest absolute values, i.e. they correct fastest.

**DAG results:**

- **Before the SC launch (2016–2018):** WTI leads Brent and Dubai; OPEC is a price receiver; Chinese prices are pure receivers, with Shengli → Daqing internally, and Minas → Shengli, Tapis → Shengli, Minas → Daqing, Tapis → Daqing from outside.
- **After the SC launch (2018–2019):** **SC → Dubai** appears, with onward transmission to Shengli and Daqing and finally to the OPEC basket; and **Shengli → Tapis** replaces the earlier reverse direction. The authors attribute this to SC being a medium-sour contract physically deliverable against seven grades, including Dubai and Shengli.

**Variance decomposition (Table 9, selected):** SC explains **5.24%** of Dubai's forecast error variance at 1 day, falling to 1.94% at 15 days and 1.88% at 30 days; **5.60%** of Tapis at 1 day; **2.22%** of OPEC and **2.19%** of Shengli at 1 day. SC explains **100%** of itself at day 1 and still **16.49%** at 30 days — better self-determination than Daqing or Shengli, but WTI explains **71.17%** of SC's variance at 30 days.

**Hedging (Table 10):**

| Pair | Mean hedge ratio | Min | Max | Hedging effectiveness |
|---|---|---|---|---|
| **SC / Shengli** | **0.702** | 0.639 | 0.846 | **0.359** |
| Brent / Shengli | 0.163 | 0.011 | 0.418 | 0.109 |
| WTI / Shengli | 0.144 | 0.011 | 0.388 | 0.090 |
| **SC / OPEC** | **0.527** | 0.032 | 0.550 | **0.280** |
| Brent / OPEC | 0.405 | 0.026 | 0.534 | 0.270 |
| WTI / OPEC | 0.364 | 0.020 | 0.525 | 0.113 |

**Robustness (Table 8):** eigenvalue condition satisfied (7 eigenvalues are 1, consistent with r = 2 among 9 series); LM test statistic 86.177, p = 0.326 (no residual autocorrelation); normality test rejected (p = 0.000).

**Industry observations:** SC trading volume grew steadily, on some Asian trading days exceeding Brent; CNPC traded on the listing day; Chambroad Petrochemical adopted SC prices as its benchmark; Freepoint Commodities used SC to lock in prices after the COVID crash; China Airlines used SC for a long hedge against aviation kerosene costs.

---

## Limitations

**Acknowledged by the authors:**

- The dynamic impacts of SC on hedging crude oil market risk are not studied.
- Asset allocation using the new contract is not investigated.
- SC is "still in its initial development stage", so results reflect an immature market.
- The small sample (461 observations) forced them to use a 10% significance level for the DAG.
- Exchange rate risk and global systemic shocks are flagged as practical concerns for users of SC, but are not modelled.

**Additional ones worth noting:**

1. **⚠ Missing data are filled by carrying the previous day forward.** The thesis explicitly warns against this: forward-filling creates artificial zero returns, biases volatility downward, manufactures serial correlation, and pushes ADF toward spurious non-stationarity. With nine series from markets that trade on different days (the paper divides the world market into five regions), a great many observations are affected. **This is a real threat to the paper's results and a good example to cite when justifying the shortest-calendar, preserve-nulls rule.**
2. **The α = 0 result for SC contradicts FFR.** Both cannot be describing the same phenomenon. Plausible reconciling factors: different sample (2018–2019 vs 2018–2023), different frequency (daily vs weekly), different system (nine mixed spot and futures series vs three futures), and the forward-filling issue above. **Working out which explanation holds would be a genuine contribution in your literature chapter.**
3. **The system mixes futures with spot prices.** SC, WTI and Brent enter as futures; Daqing, Shengli, Dubai, Tapis, Minas and OPEC are spot or basket assessments. These have different settlement conventions, different timing and different microstructure; treating them in one VECM is a strong assumption not discussed.
4. **Nine variables, VAR(4), 461 observations.** That is roughly 9 × 9 × 4 = 324 autoregressive coefficients plus deterministic terms, estimated from 461 observations. The degrees of freedom are stretched very thin, and the paper's own literature review criticises Markov-switching VECMs for precisely this reason.
5. **The cointegrating equations are hard to interpret.** A coefficient of −6.938 on Tapis in the WTI equation, for prices of the same commodity that trade within a few dollars of each other, does not correspond to any sensible arbitrage relationship. Cointegrating vectors are only identified up to normalisation and rotation when r > 1, and with r = 2 the two reported equations are one arbitrary choice among infinitely many. The paper does not discuss this.
6. **Residual normality is rejected (p = 0.000)** while the VECM assumes i.i.d. normal disturbances, and the DAG's Fisher z test assumes joint normality of X, Y and C. Neither consequence is addressed.
7. **No structural break testing**, despite a sample spanning the 2018 oil price fall and the early-2019 recovery, and a comparison design that implicitly assumes March 2018 is the only relevant break.
8. **The DAG is estimated at 10% significance on 461 observations.** Graph structure inferred from partial correlations is known to be unstable in small samples; a different significance level could produce a different graph, and no sensitivity analysis is reported.
9. **No transaction costs** in the hedging analysis.
10. **Sample ends December 2019**, so nothing about COVID, the 2022 Russia-Ukraine shock, or anything relevant to the 2026 event.

---

## Math difficulty

**Medium.**

| Concept | Effort |
|---|---|
| Granger causality, rolling window version | easy |
| VAR, lag selection by information criteria | easy |
| VECM, Π = αβ' decomposition | medium |
| Johansen trace test and eigenvalues | medium |
| **Restriction tests on β (exclusion) and α (weak exogeneity)** | **medium, and directly relevant to the thesis** |
| Forecast error variance decomposition | medium |
| **Directed acyclic graphs and the PC algorithm** | **medium-hard** — a new framework (causal discovery), but the logic is conditional independence, not heavy mathematics |
| Fisher's z transformation, partial correlation | easy |
| **DCC-GARCH** | **medium-hard** — multivariate volatility modelling; usable from a package without deriving it |
| Minimum-variance hedge ratio and hedging effectiveness | **easy, and the risk chapter needs exactly these two formulas** |

No stochastic calculus, no measure theory, no filtering. Harder than the "one great pool" papers, easier than FFR.

---

## Replicability

**Partially. The VECM half: yes, comfortably. The full paper: no.**

**Easy:**

- **VECM pipeline:** `statsmodels` has `VAR`, `select_order`, `coint_johansen` and `VECM`, and the VECM class supports the exclusion and weak-exogeneity restriction tests needed.
- **Granger causality, including rolling windows:** `grangercausalitytests` in a loop.
- **FEVD:** built into `statsmodels` VAR/VECM results objects.
- **Hedge ratios and hedging effectiveness:** two formulas, trivial once a covariance estimate exists.
- **DCC-GARCH:** the `arch` package gives univariate GARCH; DCC itself needs `mgarch`, a small custom implementation, or R's `rmgarch`. A simpler rolling-covariance hedge ratio gets 80% of the way.
- **PC algorithm for DAGs:** `causal-learn` (from CMU, the successors of the original authors) implements PC directly; `pgmpy` and `py-tetrad` are alternatives. This is easier to run than to interpret.

**Hard:**

- **Data.** Brent, WTI, Dubai and OPEC basket are obtainable free. **Daqing, Shengli, Tapis and Minas are not** — those come from the Wind terminal, a Chinese commercial data service. Without them it is not possible to reproduce the nine-variable system, and the Chinese domestic grades are the whole point of the paper.
- **Wind access** is unlikely to be available.
- **Exact replication** would additionally require matching their forward-filling scheme and exchange-rate conversion.

**What to simplify:**

1. **Drop the Chinese spot grades** and run Brent, WTI, Dubai, SC and OPEC — five series, all obtainable (SC via `akshare`). This loses the domestic-transmission story but keeps the international one, which is what the thesis needs.
2. **The two restriction tests are directly usable in the thesis.** The β-exclusion and α-weak-exogeneity tests are exactly the tools the headline test requires, and this paper is a clean worked example of both, including the joint test for robustness.
3. Use a rolling-covariance or OLS hedge ratio instead of DCC-GARCH unless time-varying hedging is specifically wanted.
4. Treat the DAG as optional. It is interesting, but it is a separate literature and the thesis's scope discipline argues against adding one.

---

## Relevance to this thesis

**High — the second most directly useful paper in the folder after FFR, and the single best source for the weak-exogeneity machinery the headline test depends on.**

- **It gives a pre-2020 benchmark for the Shanghai contract's role**, against which the post-2026 results can be compared. The thesis argues Shanghai's behaviour changed after March 2026; this establishes what it looked like in 2018–2019.
- **⚠ It contradicts the number the entire headline test is built on.** The thesis's Q2 and headline test rest on FFR's finding that **Shanghai's α = 0.419, significant at 1%**, and ask whether it collapsed after the Hormuz closure. **This paper finds Shanghai weakly exogenous — α not significantly different from zero — in 2018–2019.** If Shanghai's adjustment coefficient was already insignificant in one published study on an overlapping sample, then:
  - The baseline chapter must reconcile the two, the same way it reconciles FFR's r = 1 with Zanatta's r = 3. **This is a second contested baseline.**
  - The falsifiable claim needs a fallback: "α fell from 0.419 to insignificant" is weaker evidence if a prior study already found it insignificant on different data.
  - The likely reconciling factors — frequency (daily here, weekly in FFR), system composition (nine mixed series vs three futures), sample end date (2019 vs 2023), and this paper's forward-filling — can all be tested directly with the same pipeline. Running the VECM on Brent/Shanghai/WTI at daily as well as weekly frequency, and on the 2018–2019 subsample, shows whether the contradiction is a frequency artifact or a real disagreement.
- **It supplies the exact restriction-test apparatus the headline test needs.** The questions "has Shanghai's α fallen? Have Brent and WTI stopped being weakly exogenous?" are precisely the α = 0 and β = 0 tests demonstrated here, including the joint test for robustness. It can be cited as methodological precedent.
- **It supplies the risk-chapter formulas.** The minimum-variance hedge ratio and the hedging-effectiveness measure are given explicitly, with a published application to crude benchmarks. The risk chapter proposes exactly this for an Asian refiner hedging with Brent futures, and this paper shows the same comparison (Chinese spot hedged with SC vs Brent vs WTI) with concrete numbers that serve as a pre-war baseline: **SC/Shengli HE = 0.359 vs Brent/Shengli HE = 0.109**.
- **It is evidence for why Shanghai is the right treatment variable.** The DAG's post-launch **SC → Dubai** edge, attributed to SC's physical deliverability against seven Middle East grades including Dubai, is direct support for the claim that "INE SC is physically settled against a deliverable basket of Middle East medium sour grades... whose supply was directly hit" by the Hormuz closure. **This is a citable justification for the N = 3 design, not just an assertion.**
- **It is a negative example for the data chapter.** The forward-filling of nine series across markets that trade on different days is exactly the practice the thesis forbids. This paper can be cited, respectfully, as an illustration of why the shortest-calendar rule with preserved nulls was chosen.
- **A useful reference to chase:** Liu, Chen & Wan (2013), "Is world oil market 'one great pool'?: an example from China's and international oil markets," *Economic Modelling* 35, 364–373. That is a "one great pool" paper focused on China, and it sits exactly at the intersection of the two literatures. Also Ji & Fan (2016), "Evolution of the world crude oil market integration: a graph theory analysis," *Energy Economics* 53, 90–100, which the proposal lists with a 2015 date — the correct date should be checked.

---

## Glossary

- **Shanghai crude oil futures (INE SC)** — China's crude futures contract, launched 26 March 2018 on the Shanghai International Energy Exchange, quoted in RMB, physically deliverable against a basket of medium sour grades.
- **Medium sour crude** — crude of middling density with high sulphur content; harder to refine than light sweet crude, and the dominant Middle East export type.
- **Asian Premium** — the extra price Asian buyers have historically paid for Middle East crude relative to Western buyers.
- **Price taker / price setter** — a market that follows prices set elsewhere, versus one that determines them.
- **Benchmark crude** — a reference grade against which other crudes are priced.
- **Spot vs futures price** — price for immediate delivery versus price agreed now for delivery later.
- **Granger causality** — X Granger-causes Y if past values of X improve the prediction of Y. It is predictive precedence, **not** true causation.
- **Rolling window test** — re-running a test on a moving slice of data and counting or tracking results over time.
- **VAR (vector autoregression)** — each variable regressed on lags of all variables.
- **VECM (vector error correction model)** — a VAR for cointegrated series, containing an explicit error-correction term.
- **Cointegration** — non-stationary series sharing a long-run relationship, so some combination of them is stationary.
- **Cointegrating rank (r)** — the number of independent long-run relationships; with K series there are K − r common stochastic trends.
- **β (cointegration parameters)** — the weights defining the long-run relationships.
- **α (adjustment parameters / loading matrix)** — how fast each series corrects deviations from equilibrium.
- **Error correction term** — `β'·Y_{t−1}`, the measured deviation from long-run equilibrium that pulls the system back.
- **Weak exogeneity** — a variable whose α is not significantly different from zero: it does not respond to disequilibrium, so it drives the system rather than being driven by it.
- **Exclusion test (β = 0)** — tests whether a variable belongs in the long-run relationship at all.
- **Johansen trace test** — the likelihood-ratio test for cointegrating rank.
- **Eigenvalue (λ)** — in the Johansen procedure, larger eigenvalues indicate stronger cointegrating relationships.
- **Directed Acyclic Graph (DAG)** — a graph of causal arrows with no cycles; here used to represent same-day causal structure among price innovations.
- **Contemporaneous causality** — causal influence within the same time period, which lagged models cannot capture.
- **PC algorithm** — a causal-discovery procedure (Spirtes–Glymour–Scheines) that starts from a fully connected graph and removes edges using conditional independence tests, then orients what remains.
- **Partial correlation** — the correlation between two variables after removing the influence of others.
- **Fisher's z transformation** — converts a correlation into an approximately normally distributed quantity so it can be tested with standard critical values.
- **Collider** — in a DAG, a variable with two arrows pointing into it (X → Y ← Z); the pattern that makes edge orientation identifiable.
- **Innovation / residual** — the unpredictable part of a variable, once the model's predictions are removed.
- **Forecast Error Variance Decomposition (FEVD)** — the share of a variable's forecast uncertainty attributable to shocks in each variable in the system.
- **GARCH** — a model where volatility depends on past volatility and past shocks; captures volatility clustering.
- **DCC-GARCH** — a multivariate extension allowing correlations between series to change over time.
- **Hedge ratio** — units of futures held per unit of spot exposure. The minimum-variance ratio is Cov(spot, futures)/Var(futures).
- **Hedging effectiveness (HE)** — the proportion of spot-return variance eliminated by hedging.
- **Lagrange Multiplier (LM) test** — here, a diagnostic for leftover autocorrelation in model residuals.
- **AIC / HQIC / SBIC / FPE / LR** — information criteria and tests used to choose lag order.
- **Jarque-Bera test** — tests normality using skewness and kurtosis.
- **Daqing / Shengli** — major Chinese domestic crude grades. Shengli is the only Chinese grade deliverable against the SC contract.
- **Tapis / Minas** — Asia-Pacific reference crudes (Malaysia and Indonesia).
- **OPEC basket** — a weighted average of OPEC member countries' crude prices.
