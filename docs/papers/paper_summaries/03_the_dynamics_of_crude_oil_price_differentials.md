# The Dynamics of Crude Oil Price Differentials

---

## Citation

- **Title:** The Dynamics of Crude Oil Price Differentials
- **Author:** **Bassam Fattouh** — Centre for Financial and Management Studies, SOAS, and the **Oxford Institute for Energy Studies (OIES)**
- **Date of this version:** **January 2008**
- **Source:** **OIES Working Paper WPM 36**, Oxford Institute for Energy Studies. ISBN 978-1-901795-70-7. 42 pages. Carries the standard OIES disclaimer that the contents are the author's sole responsibility.
- **⚠ Published version:** this working paper was later published as **Fattouh, B. (2010), "The dynamics of crude oil price differentials", *Energy Economics* 32(2): 334–342**, which is the reference listed under "Partial integration, nonlinearity". **The journal version is the one to cite**; the working paper is longer and has fuller tables, but the *Energy Economics* version is the citable one and the numbers may differ slightly.
- **Author note:** Fattouh is the Director of the OIES and the leading academic authority on crude oil benchmarks and pricing systems. **The OIES is also the publisher of *Oxford Energy Forum* issue 149 (May 2026).**

---

## Plain-language summary

Instead of asking whether two oil prices are cointegrated — a yes/no question — this paper asks *how* the gap between them behaves. Take the price difference between two crudes and model it as a process that can switch between two modes depending on how large the gap currently is. Below some threshold, the gap may just wander with no force pulling it back; above that threshold, arbitrage kicks in and pulls it back. This is a **threshold autoregressive (TAR)** model, and the point is that standard unit root tests like ADF have poor power when the real process is non-linear like this. Fattouh tests ten pairs of crudes, and the results are clean: for crudes of *similar* quality, the differential is stationary in the ordinary way. For crudes of *very different* quality — light against heavy — ADF often cannot reject a unit root, but the threshold test rejects it strongly. Those pairs show a **partial unit root**: below the threshold the differential is a random walk, above it the differential mean-reverts. Sahara–Maya switches on at $11.90; Bonny–Maya at $13.30; WTI–Maya at $11.70. And the presence of a liquid futures contract on one side of a pair tends to *eliminate* the threshold, which he reads as futures markets lowering transaction costs enough that arbitrage operates continuously. His conclusion is deliberately two-sided: the world oil market is one great pool at a general level, **but within that pool, markets are not integrated in every time period, and arbitrage is neither costless nor risk-free.**

---

## Research question

**Do crude oil price differentials revert to equilibrium continuously, or only once they exceed a threshold — and does the answer depend on crude quality and on whether a liquid futures contract exists?**

Why it matters:

- The "one great pool" literature is split. Weiner (1991) found regionalization using correlations and a switching regression; Gülen (1997, 1999) found globalization using cointegration; Kleit (2001) found markets becoming more unified but with **important transaction costs remaining**; Milonas & Henker (2001) concluded Brent and WTI are **not fully integrated**.
- **A linear framework forces a binary answer.** Either the differential is stationary (integrated market) or it is not (regionalized). Threshold models allow the economically obvious middle case: **integrated when the gap is large enough to pay for arbitrage, disconnected when it is not.**
- Standard unit root tests have **low power when the true process is non-linear**, so a finding of "no cointegration" may be a testing failure rather than a market fact.
- Policy relevance, via Weiner (1991): whether an SPR release stays regional or spills over depends on integration. Via Gülen (1999): regionalization creates arbitrage opportunities and may render markets inefficient.

---

## Key points

1. **⚠ The central idea: arbitrage has a cost, so it switches on only beyond a threshold.** Following **Balke & Fomby (1997)**, transaction and adjustment costs mean movement toward long-run equilibrium "does not need to occur instantaneously and in a linear fashion."
2. **Threshold unit root tests beat ADF when the process is non-linear** — ADF is inconclusive for several pairs where **Caner & Hansen's (2001)** test rejects a unit root at 1%.
3. **⚠ Partial unit root is the key finding for light/heavy pairs:** stationary in one regime, random walk in the other. **This is precisely "the band of inaction" your thesis plan wants to estimate.**
4. **The thresholds are large and economically interpretable:** $11.90 (Sahara–Maya), $13.30 (Bonny–Maya), $11.70 (WTI–Maya) per barrel.
5. **Similar-quality pairs are stationary outright**, but often still show threshold effects — error correction gets *stronger* above a much smaller threshold ($0.25 for Sahara–Bonny, $0.32 for Maya–Lloyd Blend).
6. **⚠ A liquid futures contract tends to eliminate threshold effects.** WTI–Sahara and WTI–Brent show **no** threshold — adjustment is linear and continuous. He reads this as futures markets reducing transaction costs enough that arbitrage is always on.
7. **The economic mechanism is refinery configuration, not just freight.** Refiners will take heavy crude only if the discount to light crude is large enough to compensate for running less suitable feedstock; producers may cut heavy supply if the discount gets too deep.
8. **The stationary-regime observations cluster in the last years of the sample** (roughly 2005–2007), when differentials were widest.
9. **Conclusion is explicitly both/and:** one great pool at a general level; not integrated in every time period; regional influences have not disappeared.

---

## Methods, step by step

### Step 1 — The economic relationship being tested

For the Brent–WTI complex (citing Kinnear 2001; Alizadeh & Nomikos 2004):

```
P_BR,t + C_BR + D = P_WTI,t
```

- `P_BR,t`, `P_WTI,t` = prices of dated Brent and WTI at time t
- `C_BR` = **carrying costs** of moving physical Brent: insurance, losses, customs duty, pipeline tariff
- `D` = the **quality discount**, usually about $0.30

If the WTI–Brent differential adjusted for carrying costs exceeds zero, the **trans-Atlantic arbitrage window opens** — US refiners increase imports of Brent and Brent-priced crudes — and stays open until the relationship is restored.

**Without transaction costs, any deviation from zero triggers arbitrage. With them, it does not.** That gap is the paper's subject.

### Step 2 — The two-regime TAR model

```
Δy_t = θ₁'·x_{t−1}·I{Z_{t−1} < λ} + θ₂'·x_{t−1}·I{Z_{t−1} ≥ λ} + u_t
```

- `y_t` = the oil price differential
- `x_{t−1} = (intp_t, y_{t−1}, Δy_{t−1}, …, Δy_{t−k})'` — an intercept, the lagged level, and k lagged differences
- **`I{·}` = the indicator function** — equals 1 when the condition holds, 0 otherwise. This is the switch.
- **`Z_{t−1} = y_{t−m}` = the threshold variable** — the differential m periods ago. **`m` is the delay order: how long the market takes to respond to a deviation.**
- **`λ` = the threshold** — the value of the differential at which behaviour changes. **Unknown, and estimated.**
- `θ₁ = (ρ₁, β₁, α₁)'` and `θ₂ = (ρ₂, β₂, α₂)'`: `ρ` = slope on the lagged level, `β` = slope on the intercept, `α` = slopes on lagged differences, one set per regime
- `u_t` = i.i.d. mean-zero errors

**Reading it in plain words:** *if the differential m periods ago was below λ, the differential evolves one way; if it was above λ, it evolves another way.* The crucial parameter is **ρ**, the slope on the lagged level: **ρ = 0 means a random walk (no pull back); ρ < 0 means mean reversion.** A regime with ρ = 0 is a regime in which arbitrage is switched off.

**Why two regimes and not three:** in a frictionless world you would want a band around zero with three regimes (below, inside, above). Fattouh uses two because "in many cases the differential takes either a positive or a negative value", so a second threshold would be spurious.

### Step 3 — Estimation

For each candidate λ in a trimmed range Λ = [λ₁, λ₂], estimate θ₁ and θ₂ by least squares. **The estimated threshold λ̂ is the one minimising the residual sum of squares** — i.e. try every plausible threshold and keep the one that fits best.

**Trimming:** bounds set so that Prob(Z ≤ λ₁) = 0.10 and Prob(Z ≤ λ₂) = 0.90, following Caner & Hansen's recommended trade-off between test power and size. Fattouh reports results are robust to this choice.

**Lag order k** by AIC. **Delay parameter m** chosen to maximise the sup-Wald statistic, which is equivalent to minimising residual variance.

### Step 4 — The four test statistics

**Test for threshold effects (is the model non-linear at all?):**

- **Sup-Wald statistic W_T** tests H₀: θ₁ = θ₂ (linearity) against threshold effects. λ is **unidentified under the null** (if there are no regimes, there is no threshold to estimate), so the asymptotic distribution is non-standard — the Davies (1987) problem. **Caner & Hansen supply two bootstrap procedures**, one valid if the data are stationary and one if they have a unit root. **When the order of integration is unknown, compute both and use the more conservative (larger) p-value.**

**Tests for a unit root:**

- **R₂T** (two-sided Wald): H₀: ρ₁ = ρ₂ = 0 against H₁: ρ₁ ≠ 0 or ρ₂ ≠ 0
- **R₁T** (one-sided Wald): H₀: ρ₁ = ρ₂ = 0 against H₁: ρ₁ < 0 or ρ₂ < 0

Both can reject a unit root, but **neither can tell full stationarity apart from a partial unit root.**

**Tests for a partial unit root — the interesting case:**

- **t₁**: unit root against stationarity **only in regime 1** (ρ₁ < 0, ρ₂ = 0)
- **t₂**: unit root against stationarity **only in regime 2** (ρ₁ = 0, ρ₂ < 0)

Under threshold effects, **Dickey–Fuller critical values are a conservative bound** for t₁ and t₂.

### Step 5 — The four-step empirical procedure

1. **Standard unit root tests first** — ADF, Phillips–Perron, and **ADF-GLS (Ng & Perron 2001)**. If the differential is already stationary, stop; no threshold unit root test needed.
2. **Test linearity** with the sup-Wald statistic. Lags by AIC, delay parameter maximising W_T.
3. **Test for a unit root** with R₂T and R₁T; use t₁ and t₂ to check for a partial unit root.
4. **Report OLS estimates of the TAR**, and use a **joint Wald test for equality of coefficients across regimes** to identify which parameters drive the non-linearity — the lagged level (ρ), the lagged differences (α), or the intercept (β).

**That fourth step matters and is often skipped elsewhere:** it distinguishes a real change in adjustment dynamics from a mere level shift. Fattouh uses it to show that WTI–Bonny's apparent threshold effects are driven by the **constant term**, not the lagged level — so adjustment is actually similar in both regimes.

---

## Data

- **Seven crude streams imported into the USA**, with API gravity:

| Crude | API | Quality | Futures contract |
|---|---|---|---|
| WTI | 40° | light/sweet (0.24% sulphur) | **active** |
| Brent | 38° | light/sweet (0.37% sulphur) | **active** |
| Dubai Fateh | 32° | medium-heavy/sour (~2% sulphur) | OTC tradable |
| Nigerian Bonny Light | 37° | light | none |
| Algerian Saharan Blend | 44° | light | none |
| Mexican Maya | 22° | heavy | none |
| Canadian Lloyd Blend | 22° | heavy | none |

- **Ten pairs** (Table 1), chosen to cross two dimensions — quality match and futures availability:

| Pair | Futures | Quality |
|---|---|---|
| Sahara–Maya | none / none | light/heavy |
| Bonny–Maya | none / none | light/heavy |
| Bonny–Sahara | none / none | light/light |
| Maya–Lloyd Blend | none / none | heavy/heavy |
| WTI–Maya | active / none | light/heavy |
| WTI–Lloyd Blend | active / none | light/heavy |
| WTI–Sahara | active / none | light/light |
| WTI–Bonny | active / none | light/light |
| WTI–Brent | active / active | light/light |
| WTI–Dubai | active / active | light/heavy |

- **Frequency and period:** **weekly, 1 January 1997 – 26 October 2007**, **563 observations**.
- **Source:** **Energy Information Administration (EIA)** — free and public. All in USD per barrel.
- **Differentials** are simple arithmetic differences between the two prices.
- **One data caveat stated:** Canadian Lloyd Blend was discontinued in June 2007, so the series is augmented with **Canada's Heavy Hardisty**, which has the same API.
- **Software:** not stated. Caner–Hansen TAR code is distributed in **GAUSS** by Bruce Hansen, and implementations exist in R (`tsDyn`) and MATLAB.

---

## Results

**Light/heavy pairs — the headline result:**

| Pair | ADF verdict | Threshold test | λ̂ | Regime 1 (below λ) | Regime 2 (above λ) |
|---|---|---|---|---|---|
| **Sahara–Maya** | cannot reject unit root | linearity rejected at 1% | **$11.90** | **random walk** (74.5% of observations) | **mean-reverting** |
| **Bonny–Maya** | cannot reject at 1% | linearity rejected at 1% | **$13.30** | random walk | mean-reverting |
| **WTI–Maya** | cannot reject at 5% | linearity rejected at 1% | **$11.70** | random walk | mean-reverting |
| WTI–Lloyd Blend | similar | similar | — | random walk | mean-reverting |

Sahara–Maya specifics: lag order p = 5, delay m = 2. Both R₂T and R₁T reject the unit root at 1%. **t₁ cannot reject a unit root in Regime 1; t₂ rejects it in Regime 2** — the definition of a partial unit root. Joint Wald tests show the non-linearity is driven by **both** the lagged level (rejected at 1%) and the lagged differences (lags 1, 3, 4, 5).

**Similar-quality pairs:**

| Pair | Conventional unit root test | Threshold effects | λ̂ | Interpretation |
|---|---|---|---|---|
| **Sahara–Bonny** (light/light) | **stationary** | linearity rejected | **$0.25** | error correction in *both* regimes, **stronger above** λ |
| **Maya–Lloyd Blend** (heavy/heavy) | **stationary** | linearity rejected | **$0.32** | same pattern |

Note the magnitudes: **thresholds of $0.25–$0.32 for similar-quality pairs against $11.70–$13.30 for light/heavy pairs.** Roughly a fortyfold difference.

**Pairs involving a futures contract:**

| Pair | Result |
|---|---|
| **WTI–Sahara** (light/light, one active) | stationary at 1%, **no significant threshold effects — adjustment is linear** |
| **WTI–Bonny** (light/light, one active) | stationary at 1%, threshold effects present **but driven by the constant term, not the lagged level** — so adjustment dynamics are effectively the same in both regimes |
| **WTI–Brent** (light/light, both active) | strongly stationary, **no threshold effects, linear adjustment** |
| **WTI–Dubai** (light/heavy, both active) | unit root rejected; threshold effects present, but **driven by lagged differences (lags 2 and 3), not by adjustment dynamics** |
| **Sahara–Dubai** (light/medium sour, Dubai OTC-traded) — footnote 11 | stationary, **linearity cannot be rejected** — adjustment is linear despite the quality gap |

**Robustness footnote 10:** Maya–Saudi Arabia heavy showed stationarity but **threshold effects could not be rejected**, so the pattern is not universal.

**Timing:** for both Sahara–Maya and Sahara–Bonny, **observations in the stationary / strong-error-correction regime cluster in the final years of the sample**, when differentials were at their widest.

**Descriptive context (Figure 1 discussion):**

- Light/sweet (WTI, Brent) normally trade at a premium to heavy/sour (Dubai), **with exceptions**: in September 2000 a successful **squeeze of the Brent market** pushed Brent about **$3 above WTI**, despite WTI's better quality.
- In 2007, a large stockpile build-up driven by **infrastructure logistics** decoupled WTI not only from the rest of the world but from other US regions, with **WTI at more than a $6.50 discount to Brent in April 2007**.
- Heavy-to-light discounts widened considerably in the decade before 2008: rising gasoline demand, constrained conversion capacity, tightened product specifications, and refiners choosing to buy sweeter crude rather than invest in desulphurisation.

**Overall conclusion:** one great pool at a general level; **not integrated in every time period**; regional influences have not disappeared; futures markets have unified some distant markets, but **arbitrage is not costless or risk-free.**

---

## Limitations

**Acknowledged by the author:**

- **Two regimes rather than three.** In principle arbitrage should trigger on deviations in either direction, implying two thresholds and three regimes. He uses two because differentials mostly sit on one side of zero, and a second threshold would be spurious.
- **The trimming range (π₁ = 0.10, π₂ = 0.90) is "somewhat arbitrary"**; he reports robustness but does not tabulate it.
- **The futures-market conclusion "cannot be generalized"** (footnote 11) — Sahara–Dubai behaves linearly despite Dubai having only an OTC contract.
- Threshold effects could not be rejected for Maya–Saudi Arabia heavy, breaking the pattern (footnote 10).
- Existing evidence on differentials between crudes of very different quality is "very thin", so there is little to benchmark against.

**Additional ones worth noting:**

1. **The thresholds are estimated, not tested against observable arbitrage costs.** $11.90 for Sahara–Maya is interpreted as transaction costs plus refinery-compensation, but no independent cost series is used to check it. **This is exactly the gap the ★4 contribution proposes to fill** — see Relevance below.
2. **The sample ends October 2007**, just before the 2008 price collapse and well before shale, the 2020 negative prices, and everything since. The WTI dislocation it describes was only beginning.
3. **The futures/no-futures comparison is confounded with everything else about those crudes.** WTI–Brent has no threshold; so does Sahara–Dubai, which has no futures on one side. Pair characteristics (geography, freight, quality, liquidity, contractual links) all vary together across only ten pairs.
4. **Two-regime TAR with an estimated threshold, five lags and a delay parameter is a lot of specification search** on 563 weekly observations, and the delay parameter is explicitly chosen to *maximise* the test statistic — which inflates the apparent significance of threshold effects. No correction for this search is applied.
5. **All series are US import prices from EIA.** These are assessments or customs-derived values, not exchange settlements, so **Weiner's (1993) critique (also in this folder) — that assessed prices may be quoted off other markers and manufacture relationships — applies here too**, and is not addressed.
6. **No structural break testing**, despite a sample spanning 1997–2007 and a described regime change in US logistics in 2007.
7. **Threshold estimates have no reported confidence intervals.** Hansen's later work provides them; this paper reports λ̂ as a point estimate only, which matters for any claim that a band *widened*.
8. **Arithmetic differentials, not log ratios**, so the thresholds are in dollars and are not scale-invariant across a sample where crude went from roughly $20 to roughly $90.

---

## Math difficulty

**Medium-Hard** — harder than the "one great pool" papers, easier than FFR or Liao & Wang.

| Concept | Effort |
|---|---|
| Price differentials, cost of carry, quality discount | easy, and worth knowing |
| Stationarity, unit root, ADF, Phillips–Perron | easy |
| **ADF-GLS (Ng & Perron 2001)** | easy to run, medium to understand — **the thesis's unit root suite includes DF-GLS** |
| **Threshold autoregressive (TAR) model** | **medium — the core idea is intuitive and the payoff is high** |
| Indicator functions, regime switching by observable state | easy |
| **Delay parameter (m)** | medium — a nice concept: how long the market takes to notice |
| **Estimating an unknown threshold by minimising RSS** | medium |
| **Partial unit root** | **medium, and conceptually the most valuable idea in the paper** |
| **Sup-Wald statistic, Davies' unidentified-nuisance-parameter problem** | **hard** — but only the reason matters the distribution is non-standard |
| **Bootstrap critical values, stationary vs unit-root bootstrap** | medium-hard |
| Joint Wald tests for coefficient equality across regimes | medium |

**Crucially, TAR is conceptually simpler than regime-switching HMMs**: the regime here is determined by an **observable** variable (the lagged differential relative to λ), not by a hidden state that must be inferred. TAR is the same idea with the hidden part removed.

---

## Replicability

**Yes — comfortably, and this is one of the two or three most worthwhile replications in the folder.**

**Easy:**

- **All data is free from the EIA.** Weekly spot prices for WTI, Brent and several imported streams are published series. Brent and WTI are also on FRED.
- **Standard unit root suite** — `statsmodels` gives ADF and KPSS; `arch.unitroot` gives **DFGLS**, PhillipsPerron and ZivotAndrews in one package.
- **TAR estimation by grid search over λ** is genuinely simple to code: loop over candidate thresholds in the trimmed range, split the sample by the indicator, run OLS on each regime, keep the λ minimising total RSS. **About 30 lines.**
- **R's `tsDyn` package** implements `setar()` (self-exciting TAR) with threshold estimation directly, and `Balke-Fomby`-style threshold cointegration is available via `tsDyn::TVECM`.
- Joint Wald tests for coefficient equality: standard `statsmodels` output.

**Hard:**

- **The Caner–Hansen bootstrap critical values.** The two bootstrap schemes (stationary case and unit-root case) must be implemented; **Bruce Hansen publishes GAUSS and MATLAB code on his website**, which is the practical route. Expect a few days.
- **Matching his exact numbers** would require his specific EIA vintages and the Lloyd Blend / Heavy Hardisty splice.

**What to simplify:**

1. Use **`tsDyn::TVECM`** or a hand-rolled grid search and report threshold estimates with **bootstrap confidence intervals constructed independently**, rather than reproducing Caner–Hansen exactly.
2. **Focus on the pairs relevant to the thesis** — Brent–Shanghai, Brent–Dubai, WTI–Shanghai — rather than his ten.
3. Report λ̂ in both **dollars and as a percentage of the price level**, which fixes his scale-invariance problem and matters far more in 2026 (Brent $72–$118) than in his sample.

---

## Relevance to this thesis

**Very high — this is the methodological blueprint for the threshold chapter, and it is the paper that makes the ★4 contribution (validating the band against insurance and freight costs) possible.**

### 1. ⚠ It is the template for the "band of inaction"

The proposal's threshold step is: *"Threshold cointegration (Balke–Fomby TAR/M-TAR) to estimate the band of inaction, interpretable as an implied arbitrage cost."*

**This paper is that method, applied to crude oil differentials, by the leading authority on oil benchmarks, with the economics worked out and the thresholds reported in dollars per barrel.** It cites Balke & Fomby (1997) as its foundation, the same reference the thesis names. It is the single best model for how the threshold chapter can be structured, argued and reported.

**Concretely, it gives:**
- The **four-step procedure** (standard unit root tests → linearity test → threshold unit root test → TAR estimates with cross-regime Wald tests).
- The **partial unit root** concept, which is the precise statistical expression of "arbitrage switches off below the threshold". **This is a better framing than "the band widened", because it is testable with a named statistic (t₁ and t₂).**
- The habit of testing **which coefficients drive the non-linearity** — lagged level, lagged differences, or intercept. This is what supports saying the *adjustment dynamics* changed rather than merely the *level*, and it is the distinction the headline claim depends on.

### 2. ⚠ It makes the ★4 contribution concrete — and shows it is genuinely open

★4 (marked STRETCH): *"The threshold band width is an estimate of arbitrage cost. This war provides an independently observable counterpart... If the estimated band widens by close to the observed rise in insurance plus freight, that is a validation nobody has been able to perform."*

**Fattouh estimates exactly such thresholds — $11.90, $13.30, $11.70 — and interprets them as transaction costs plus refinery compensation, but never validates them against an independent cost series.** He could not: in normal times those costs are not separately observable.

**So the claim that this validation has not been done is verified against the most authoritative paper in that literature.** That materially strengthens ★4: it is not a speculative add-on, it is the missing step in a published research programme. It is conditional on obtaining the war-risk insurance and freight series.

### 3. It gives the economic mechanism, not just the statistic

Fattouh's explanation for why light/heavy thresholds are so large is **refinery configuration**: refiners take heavy crude only if the discount compensates them for running unsuitable feedstock, and producers may cut heavy supply if the discount gets too deep. **This matters for the Shanghai analysis**, because INE SC settles against **medium sour** Middle East grades while Brent and WTI are light sweet. **The Brent–Shanghai spread is a light/heavy pair in Fattouh's taxonomy**, which predicts:

- a **larger threshold** than for a light/light pair,
- **partial unit root behaviour** — random walk inside the band,
- and therefore that **any finding of "no cointegration" in a short window may be a testing artifact** rather than evidence of fragmentation.

**That last point is a serious warning for Q1.** If the post-break Johansen test fails to find cointegration on 130 observations for a light/heavy pair, Fattouh's results suggest the honest reading may be "low power against a non-linear alternative", not "the market fragmented". **The decision rule needs to anticipate this**, and the threshold test is the remedy.

### 4. It supports the instrument choice and the N = 3 design

The finding that **a liquid futures contract tends to eliminate threshold effects** — WTI–Brent and WTI–Sahara adjust linearly — is a direct argument for building the system from **exchange-traded futures** rather than assessed physical prices. Brent, WTI and Shanghai INE are all exchange-settled. Combined with **Weiner's (1993) critique of assessed prices** (also in this folder), there are two independent reasons, from opposite ends of the literature, to prefer the N = 3 futures design over adding Platts Dubai.

**It also gives a testable prediction:** if Shanghai INE's futures liquidity has genuinely lowered transaction costs, the Brent–Shanghai threshold should be *smaller* than a comparable light/heavy pair without futures. That is a cheap, interesting secondary result.

### 5. It is the right citation for the "contested baseline" section

The baseline chapter must reconcile FFR's r = 1 with Zanatta's r = 3. **Fattouh offers a third possibility neither considers: the relationship may be non-linear, so linear cointegration rank is the wrong question.** A paper that finds partial unit roots in oil differentials is evidence that both r = 1 and r = 3 could be artifacts of imposing linearity.

### 6. Bibliography additions it supplies

- **Caner, M. & Hansen, B.E. (2001), "Threshold Autoregression with a Unit Root", *Econometrica* 69: 1555–96** — the method itself. **Essential.**
- **Balke, N.S. & Fomby, T.B. (1997), "Threshold Cointegration", *International Economic Review* 38: 627–45** — the full citation and a worked application.
- **Ng, S. & Perron (2001)** — the ADF-GLS test the unit root suite uses.
- **Kleit, A.N. (2001)** — the arbitrage cost approach; Fattouh's threshold results are explicitly "consistent with Kleit's analysis".
- **Milonas, N. & Henker, T. (2001)** — Fattouh quotes their conclusion that Brent and WTI are "not fully integrated and this cannot be overcome with the operation of riskless arbitrage", plus their three reasons (non-overlapping trading hours, differing delivery instruments, costly physical delivery).
- **Bacon, R. & Tordo, S. (2005)**, World Bank ESMAP Technical Paper 081, on differentials and oil qualities.
- **Fattouh, B. (2006)**, "The Origins and Evolution of the Current International Oil Pricing System", in Mabro (ed.), *Oil in the Twenty-First Century* — **background reading on how benchmarks actually work.**
- **Horsnell, P. & Mabro, R. (1993)** — the classic on oil markets and pricing.
- **Davies (1987)** and **Hansen (1996)** — the unidentified-nuisance-parameter problem underlying all sup-type tests, including the Kejriwal–Perron sup-Wald.

---

## Glossary

- **Price differential** — the difference between the prices of two crude oils; here, simple arithmetic differences in USD per barrel.
- **API gravity** — a density measure. **Higher API = lighter crude.** WTI 40°, Brent 38°, Bonny 37°, Sahara 44°, Dubai 32°, Maya 22°, Lloyd Blend 22°.
- **Light / heavy crude** — low vs high density. Light crude yields more valuable light products (gasoline) by simple distillation; heavy crude needs coking and cracking.
- **Sweet / sour crude** — low vs high sulphur. Sulphur removal requires heavy refinery investment, so sour crude trades at a discount.
- **Quality discount** — the price gap attributable to differences in crude quality.
- **Cost of carry** — the costs of holding and transporting physical crude: insurance, losses, customs duty, pipeline tariff.
- **Trans-Atlantic arbitrage window** — the condition in which the WTI–Brent differential, adjusted for carrying costs, makes shipping Brent to US refiners profitable.
- **Transaction / arbitrage costs** — everything that must be paid to execute an arbitrage. Their existence is why adjustment is not instantaneous.
- **Threshold Autoregressive (TAR) model** — a model whose parameters switch between regimes depending on whether an observable variable is above or below a threshold.
- **Threshold (λ)** — the switching point. Estimated by minimising the residual sum of squares over candidate values.
- **Threshold variable (Z)** — the quantity compared against λ; here the differential lagged m periods.
- **Delay order / delay parameter (m)** — how many periods elapse before the market responds to a deviation.
- **Indicator function I{·}** — returns 1 when its condition holds, 0 otherwise; the mathematical switch.
- **Trimming range** — the restriction that candidate thresholds leave enough observations in each regime (here, 10th to 90th percentile).
- **Regime** — one of the states the process can be in. **Here the regime is observable, unlike in a hidden Markov model.**
- **ρ (slope on the lagged level)** — the adjustment parameter. **ρ = 0 means a random walk; ρ < 0 means mean reversion.**
- **Partial unit root** — **the key concept: stationary in one regime, random walk in the other.** Arbitrage switches on above the threshold and off below it.
- **Band of inaction** — the range of deviations within which arbitrage does not pay, so nothing corrects. Its width is an implied arbitrage cost.
- **Sup-Wald statistic** — the maximum Wald statistic over all candidate thresholds; used when the threshold is unknown.
- **Unidentified nuisance parameter** — λ does not exist under the null of linearity, so standard asymptotics fail. The Davies (1987) problem; the reason bootstrap critical values are needed.
- **Bootstrap critical values** — simulated critical values used when the asymptotic distribution cannot be tabulated.
- **ADF / Phillips–Perron / ADF-GLS** — unit root tests. ADF-GLS (Ng & Perron 2001) has better power than ADF.
- **Power (of a test)** — the probability of rejecting a false null. **Standard unit root tests have low power against non-linear alternatives — the paper's motivating point.**
- **Joint Wald test** — tests whether a set of coefficients is equal across regimes; identifies what drives the non-linearity.
- **Squeeze** — a market manipulation in which control of deliverable supply forces prices up. The September 2000 Brent squeeze pushed Brent ~$3 above WTI.
- **Netback / benchmark pricing** — pricing a crude at a differential to a benchmark rather than negotiating outright.
- **Conversion capacity** — refinery units (coking, cracking) that turn heavy fractions into light products. Constraints here widen light/heavy differentials.
- **Globalization vs regionalization** — whether shocks transmit across regional oil markets or stay local; the "one great pool" debate.
