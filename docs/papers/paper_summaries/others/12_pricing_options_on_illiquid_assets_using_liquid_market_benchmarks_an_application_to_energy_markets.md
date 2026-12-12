# Pricing options on illiquid assets using liquid market benchmarks: an application to energy markets

---

## Citation

- **Title:** Pricing options on illiquid assets using liquid market benchmarks: an application to energy markets
- **Authors:**
  - **F. Aluigi** — Enel Global Energy and Commodity Management
  - **L. Caramellino** — Dipartimento di Matematica, Università di Roma Tor Vergata; INdAM-GNAMPA
  - **P. Pigato** — Dipartimento di Economia e Finanza, Università di Roma Tor Vergata; INdAM-GNAMPA
  - **E. Scrima** — Enel Global Energy and Commodity Management; Università di Roma Tor Vergata
- **Date:** **July 2026** (arXiv:2607.19030v1 [q-fin.CP], 21 July 2026)
- **Source:** arXiv preprint. **Not peer-reviewed.** Two of the four authors work at **Enel**, a major European energy utility, so this is industry-plus-academia collaborative work with a practical motivation.
- **Funding:** MUR Excellence Project MatMod@TOV (CUP E83C23000330006); Research Project MLFGTSRL, Tor Vergata (CUP E83C25000470005).

> **⚠ Note for this thesis:** this paper's validation dates are **2 February, 21 April and 26 May 2026**, explicitly chosen around "the escalation of the crisis caused by the USA-IRAN conflict". It is a second independent 2026 source documenting the market stress your thesis studies. See "Relevance" below.

---

## Plain-language summary

To price an option you need to know how volatile the underlying is expected to be — the "implied volatility surface", a map of volatility across strike prices and maturities. For Brent crude that surface is easy to build: Brent options trade constantly. For Gasoil (diesel/heating oil), options barely trade, so quotes are sparse, irregular and surrounded by wide bid-ask spreads, and fitting a surface directly is unstable. This paper's answer: build the Gasoil surface **without using Gasoil option prices at all**. Model Brent and Gasoil futures jointly, with Gasoil's volatility set equal to Brent's plus a correction that depends on the **crack spread** — the price gap between the refined product and the crude, which is the refining margin. The correction is learned from history by clustering past market states into six representative configurations of (crack-spread level, volatility spread) and interpolating between them. Since the resulting model has no closed-form option price, they simulate. Validated against actual Gasoil quotes on three 2026 dates, the method reproduces the real Gasoil smile with relative errors of about 3–11%, against 24–34% for simply reusing the Brent surface unmodified.

---

## Research question

**How can an implied volatility surface be constructed for an illiquid asset (Gasoil options) using only information from a liquid, economically related market (Brent options) plus the illiquid asset's futures prices?**

Why it matters:

- In liquid markets, a volatility surface is inferred directly from option quotes. In illiquid markets, quotes are sparse and wide, so **direct calibration becomes unstable and model uncertainty dominates**.
- Energy markets are a sharp case: crude benchmarks like Brent have liquid futures and options, while refined products like Gasoil do not.
- **Crack spreads** — the price difference between a refined product and crude — are the natural economic link, and are already central to refining-margin analysis, hedging and risk management.
- The transformation is **not a level shift**. Practitioners expect the **right wing** of the Gasoil smile to sit further from Brent's than the at-the-money point does, so **skew and curvature** change too. Any acceptable model must reproduce that.

---

## Key points

1. **Gasoil option prices are never used as an input** — only ex post, to score the reconstruction. That is the paper's central claim to validity.
2. **A correlated two-dimensional Bachelier (normal) model**, not lognormal. Normal dynamics are natural in commodities, where price changes are modelled in absolute terms and **negative prices cannot be ruled out** (April 2020 WTI being the obvious precedent).
3. **Brent is modelled as a normal-mixture local volatility diffusion**, adapting Brigo–Mercurio's lognormal mixture framework, which reproduces smiles while staying tractable.
4. **The Gasoil correction h depends on the crack spread**, and is learned from history via **k-medians clustering** with k = 6 representative market configurations.
5. **The final surface preserves the liquid market's level**: the Brent *market* surface plus the *model-implied* Gasoil–Brent spread.
6. **Monte Carlo pricing**, since the Gasoil dynamics admit no closed form.
7. **Roll-adjusted rolling futures series** are constructed for both commodities using identical contract-switching rules, with cumulative roll gaps removed.
8. **Validation on three 2026 dates spanning calm, stressed and partially stabilised conditions** during the USA–Iran crisis.

---

## Methods, step by step

### Step 1 — The joint model

Brent futures with maturity T:

```
dB(t,T) = σ^B(t, B(t,T)) · dW^B_t ,     B(0,T) given
```

Gasoil futures with maturity T:

```
dG(t,T) = σ^G(t,T) · dW^G_t ,           G(0,T) given
```

with the two Brownian motions correlated:

```
d⟨W^G, W^B⟩_t = ρ^{G,B}_T · dt ,    |ρ^{G,B}_T| ≤ 1
```

- `B(t,T)`, `G(t,T)` = the Brent and Gasoil futures prices at time t for delivery at T
- `dW_t` = a Brownian increment — the random shock over an instant
- `σ^B(t, x)` = **local volatility**: volatility that depends on both time and the current price level (as opposed to a single constant, as in Black–Scholes)
- `ρ` = the correlation between the two markets' shocks

**Note this is additive, not multiplicative.** `dB = σ·dW` (Bachelier / normal) rather than `dB = σ·B·dW` (Black–Scholes / lognormal). In the normal model, volatility is measured in dollars per barrel rather than in percent, and **prices can go negative**.

### Step 2 — The key structural assumption

```
σ^G(t,T) = σ^B(t, B(t,T)) + h( t, G(t,T) − B(t,T) )
```

In words: **Gasoil volatility equals Brent volatility plus a correction driven by the crack spread.** Brent supplies the market-wide uncertainty; `h` supplies the Gasoil-specific extra, reflecting refining-margin dynamics. `h` is deterministic — it adds no new source of randomness.

### Step 3 — Brent as a Gaussian mixture (Proposition 2.1)

The idea: choose the local volatility function `σ^B` so that the *distribution* of the Brent futures price at each time is a **mixture of Gaussians**.

Given weights `λ₁,…,λ_N` summing to 1, drift functions `μ_i`, and volatility functions `σ_i`, let `p^i_t` be the Gaussian density with

```
M^{i,T}_t = B(0,T) + ∫₀ᵗ μ_i(s) ds        (mean)
V^i_t = ∫₀ᵗ σ_i²(s) ds                    (variance)
```

Then the mixture density `p_t(y) = Σ_i λ_i · p^i_t(y)` is the transition density of the model when

```
(σ^B(t,y))² = [ Σ_i λ_i p^i_t(y) σ_i(t)² ] / [ Σ_i λ_i p^i_t(y) ]
              + [ Σ_i 2 λ_i μ_i(t) ∫_y^{+∞} p^i_t(x) dx ] / [ Σ_i λ_i p^i_t(y) ]
```

*What this is doing:* a mixture of several simple normal models produces a fat-tailed, smile-generating distribution, and the formula above tells you what single local volatility function reproduces exactly that distribution. The proof verifies that the mixture density solves the **Fokker-Planck equation** (the PDE describing how a diffusion's probability density evolves).

**Constraint (Remark 2.2):** `Σ_i λ_i μ_i(t) = 0` for all t. This is required because a futures price must be a martingale — its expected future value equals today's value — so the drifts must cancel in the mixture.

**Why a mixture prices options easily:** for any European payoff Φ, with zero interest rate,

```
O(0; K, T) = E[Φ(X_T)] = Σ_i λ_i · O^{(i)}(0; K, T)
```

The price of an option under the mixture is just the **weighted average of its prices under each simple component**. Since each component is a Bachelier model with closed-form prices, calibration is fast.

**Term structure:** each `σ_i` is taken **piecewise constant** across tenor buckets, `σ_{i,m}(t) = Σ_j γ_{i,j}·1_{(T_{j−1}, T_j]}(t)`, so volatility is constant within each maturity bucket and may jump at bucket boundaries. This captures different volatility conditions at short, medium and long horizons.

### Step 4 — Rolling futures series (worth reading closely)

Futures expire, so a continuous historical series must be spliced together. Formally, with `F(t,T)` the price at t of the contract delivering at T, a rule `R(t)` picks which contract to use at each date, giving `F̃(t) := F(t, R(t))`. The rule is piecewise constant and changes at **roll dates**, usually two or three business days before expiry (contracts lose liquidity near delivery).

**Crucially:** "the raw series obtained by simply switching from one contract to the next may contain **artificial jumps at roll dates**, because the two contracts usually have different prices. Following [Pra18], these jumps can be removed by computing **cumulative roll gaps and subtracting them** from the raw spliced price series."

One rolling series is built **per tenor**, giving M series per commodity, and **Brent and Gasoil use identical contract-switching rules** so that crack spreads are consistent.

### Step 5 — Constructing h: features and clustering

**Step 5a — Returns and crack spreads.** For each tenor `T_m` and date `t_k`, arithmetic (not log) returns:

```
r_B(t_k, T_m) = B_m(t_k) − B_m(t_{k−1})
r_G(t_k, T_m) = G_m(t_k) − G_m(t_{k−1})
S(t_k, T_m)   = G_m(t_k) − B_m(t_k)        (the crack spread level)
```

**Step 5b — Rolling descriptors** over a window of length n:

```
σ̂_B(t_k, T_m) = std{ r_B over the last n dates }
σ̂_G(t_k, T_m) = std{ r_G over the last n dates }
S̄(t_k, T_m)   = mean crack level over the last n dates
V(t_k, T_m)   = σ̂_G(t_k, T_m) − σ̂_B(t_k, T_m)        (the volatility spread)
```

`V > 0` means Gasoil has recently been more volatile than Brent at that tenor.

**Step 5c — Feature vector.** Each date becomes a point in 2M-dimensional space:

```
x_t = ( V(t,T₁), …, V(t,T_M), S̄(t,T₁), …, S̄(t,T_M) ) ∈ R^{2M}
```

— the term structure of volatility spreads, plus the term structure of crack levels.

**Step 5d — Downsampling.** Because rolling windows overlap, consecutive feature vectors are mechanically correlated. They keep **one observation every n₂ ≈ n/2 dates** to reduce this before clustering. *(A neat, cheap fix for a problem that also affects rolling-window work generally — see below.)*

**Step 5e — k-medians clustering with cityblock distance.** With binary allocation variables `z_ij` and representative vectors `c_j`, minimise

```
Σ_i Σ_j z_ij · d₁(x_i, c_j)      where      d₁(ξ,η) = Σ_ℓ |ξ_ℓ − η_ℓ|
```

- `d₁` = **cityblock (Manhattan / L1) distance** — sum of absolute coordinate differences, rather than straight-line distance
- Under L1, the optimal representative is the **coordinate-wise median**, hence **k-medians rather than k-means**
- **This is deliberately robust**: medians and absolute distances are far less sensitive to extreme observations than means and squared distances

**k = 6** clusters: "large enough to capture different market configurations and not so large as to produce noticeable overfitting."

**Step 5f — The correction function.** Each centroid decomposes as `c̄_j = (c^V_j(T₁),…,c^V_j(T_M), c^S_j(T₁),…,c^S_j(T_M))`, and

```
h(t, S(t,T_m)) = Interp( {c^S_j(T_m)}_{j=1..6} , {c^V_j(T_m)}_{j=1..6} , S(t,T_m) )
```

i.e. **given today's crack spread, linearly interpolate between the six historical configurations to read off the appropriate volatility spread.**

### Step 6 — Calibrating the correlation

ρ cannot come from option prices (there are no reliable Gasoil option quotes), so it is estimated from history: the **standard sample correlation of daily changes in the two roll-adjusted series over a window of q = 90 days**, computed per tenor and held fixed during simulation. The short window is chosen deliberately "to account for changes across different market regimes and structural conditions".

### Step 7 — Monte Carlo pricing and the final surface

The joint system is simulated by **Euler discretisation**: at each step, generate correlated Gaussian shocks for Brent and Gasoil and update both processes with their current volatilities. Gasoil option prices follow from the simulation; implied volatilities follow from **inverting the Bachelier pricing formula**.

The final surface anchors to the real market:

```
σ^{G,final}_IV(K,T) = σ^{B,mkt}_IV(K,T) + [ σ^{G,mod}_IV(K,T) − σ^{B,mod}_IV(K,T) ]
```

**In words: take the observed Brent market surface, and add the model's predicted Gasoil-minus-Brent spread.** This preserves the level of the liquid market and uses the model only for the difference — a sensible piece of engineering that limits the damage model error can do.

---

## Data

- **Instruments:** ICE Brent futures and options; ICE Gasoil futures and options.
- **Source:** **ICE (Intercontinental Exchange) end-of-day settlement data.**
- **Tenor grid:** **M = 11** maturities, with a discrete set of strikes at each.
- **Validation dates:** **2 February 2026** (pre-stress benchmark, "relatively calm market conditions before the escalation of the crisis caused by the USA-IRAN conflict"), **21 April 2026** ("the highly stressed market configuration observed around late April"), and **26 May 2026** ("a later phase, when market conditions had partially stabilized but uncertainty was still significant").
- **Correlation window:** q = 90 days.
- **Clustering window:** rolling window of length n (value not stated in the extracted text), downsampled every n/2 dates.
- **Software:** not stated. The "cityblock" terminology is MATLAB's (`kmedoids`/`kmeans` distance option), which hints at MATLAB.
- **Data is proprietary** — ICE settlement data and option surfaces require a subscription.

---

## Results

**Global error metrics against the observed Gasoil market surface (Table 1):**

| Date | Specification | RMSE | MAE | Relative error |
|---|---|---|---|---|
| **2 Feb 2026** | **Full model** | **0.1132** | **0.0760** | **3.28%** |
| | Brent-only (h = 0) | 0.5215 | 0.5002 | 23.76% |
| | Fixed spread | 0.2310 | 0.1983 | 8.98% |
| **21 Apr 2026** | Full model | 0.2959 | 0.2735 | 10.97% |
| | Brent-only (h = 0) | 0.9674 | 0.8479 | 27.79% |
| | **Fixed spread** | **0.2293** | **0.1963** | **7.91%** |
| **26 May 2026** | **Full model** | **0.2174** | **0.1630** | **3.87%** |
| | Brent-only (h = 0) | 1.3472 | 1.2872 | 33.67% |
| | Fixed spread | 0.3696 | 0.3260 | 8.33% |

**Readings:**

1. **Transferring Brent volatility directly to Gasoil fails badly** — 24% to 34% relative error, and the error grows across the three dates as conditions get more unusual.
2. **Adding any crack-spread correction helps enormously**, cutting error to roughly 3–11%.
3. **The full (dynamic) model wins on the calm and partially-stabilised dates**, achieving 3.28% and 3.87%.
4. **⚠ On the stressed date (21 April 2026), the simple fixed-spread benchmark beats the full model** (7.91% vs 10.97%) and outperforms it at several maturities. The authors attribute this to the interpolated correction already providing "a very effective level adjustment" that day. **This is an honest negative result, and it is the most informative number in the table**: the sophisticated model loses to the simple one precisely in the stressed regime.
5. **All three models degrade on 21 April** relative to 2 February — the stressed date is harder for everything.
6. Qualitatively, the full model reproduces the **stronger right-wing behaviour** of the Gasoil smile that the fixed-spread version cannot.
7. The authors emphasise that the Gasoil surface was never an input, only an ex post benchmark, and conclude the fit is "remarkably good" given that.

---

## Limitations

**Acknowledged by the authors:**

- No closed-form pricing, so everything requires Monte Carlo.
- ρ cannot be calibrated from option prices and must come from history.
- The correction `h` is deterministic and introduces no additional randomness — a modelling simplification.
- The fixed-spread benchmark beats the full model on 21 April 2026.
- k = 6 is chosen empirically as a compromise between expressiveness and overfitting.

**Additional ones worth noting:**

1. **Three validation dates is a very small out-of-sample test.** Three dates, however well chosen, cannot establish that the method works across regimes.
2. **The stressed-date failure is under-explored.** If the full model loses to a static correction exactly when markets are stressed, the natural question is whether the historical clusters contain anything resembling April 2026 — and if not, whether the interpolation is extrapolating outside its training range. The paper does not investigate.
3. **No uncertainty quantification.** No confidence intervals on the errors, no Monte Carlo standard errors, no sensitivity to the number of simulation paths.
4. **The historical sample period is never stated** — neither the start date nor the window length n appears in the text. Given that `h` is built entirely from history, this is a significant gap for replication.
5. **No sensitivity analysis on k.** k = 6 is asserted; nothing shows what k = 4 or k = 8 would do.
6. **The correlation is estimated on a 90-day window and then held fixed** through the simulation, in a period when correlations were plainly unstable.
7. **The volatility spread `V` is a difference of rolling standard deviations of arithmetic changes**, so it is scale-dependent (dollars per barrel). Comparing it across very different price levels — Brent moved from roughly $72 to $118 in 2026 — is not obviously stable, and this is not discussed.
8. **Not peer-reviewed**, and with two authors employed by the energy firm whose trading desk would use the method.

---

## Math difficulty

**Hard — this is the most mathematically demanding paper in the folder after FFR, and it is demanding in a different way: continuous-time finance rather than econometrics.**

| Concept | Effort |
|---|---|
| Futures and options basics, strikes, maturities | easy |
| Crack spread | easy |
| **Stochastic differential equations, Brownian motion** | **hard** if new |
| **Bachelier (normal) vs Black-Scholes (lognormal) models** | **medium-hard** |
| **Local volatility** | **hard** |
| **Implied volatility surface, smile, skew, curvature** | **medium-hard** |
| **Mixture diffusion models** | **hard** |
| **Fokker-Planck equation** | **hard** — a PDE for how a probability density evolves |
| Martingale condition on futures prices | medium-hard |
| Risk-neutral measure | hard |
| **Monte Carlo simulation, Euler scheme** | **medium** |
| Implied volatility inversion | medium |
| **Rolling futures construction, roll gap adjustment** | **easy-medium — and directly relevant to this thesis** |
| Rolling volatility, correlation estimation | easy |
| **k-medians clustering, cityblock distance** | **medium** |
| Linear interpolation | easy |
| RMSE / MAE | easy |

Concepts to learn from scratch: SDEs and stochastic calculus, local volatility, implied volatility surfaces, risk-neutral pricing, and the Fokker-Planck equation. **That is most of a first MSc course in mathematical finance — realistically two to three months.**

---

## Replicability

**No. This is the least accessible paper in the folder, on both data and mathematics.**

**Easy:**

- Rolling futures construction with roll-gap adjustment — genuinely useful, and implementable in an afternoon.
- Rolling volatilities, crack spreads, volatility spreads.
- k-medians clustering (`sklearn` has `KMeans`; k-medians needs `pyclustering` or a short custom loop; `scipy.spatial.distance.cityblock` supplies the metric).
- Linear interpolation, RMSE/MAE.

**Hard or impossible:**

- **ICE Brent and Gasoil option implied volatility surfaces are proprietary.** Without them there is neither the input (Brent surface) nor the benchmark (Gasoil surface). This alone ends any replication attempt.
- **Calibrating a normal-mixture local volatility model** to a full option surface requires implementing Bachelier pricing, the mixture decomposition, and a stable optimiser over `λ_i`, `μ_i` and the piecewise-constant `γ_{i,j}` grid.
- **The historical sample period is not stated**, so `h` cannot be rebuilt as specified.
- The Monte Carlo layer is straightforward but only after everything above works.

**What to take instead of replicating:** the **rolling futures / roll-gap adjustment procedure** (Step 4) and the **downsampling fix for overlapping rolling windows** (Step 5d). Both are small, portable, and directly useful to this thesis. The rest is a different field.

---

## Relevance to this thesis

**Low-to-medium as a method; genuinely valuable for three specific things.**

### 1. ⚠ It independently corroborates the event chronology, and it is a 2026 paper doing so

The proposal's §5 dates the crisis: Hormuz closure 2 March 2026, Brent past $100 on 8 March, **Dated premium to ICE Brent futures hitting a record $35/bbl mid-April**, **Brent intraday high $118 on 29 April**, then partial stabilisation. This paper — written by an energy trading desk at Enel with an Italian university, using ICE data — independently chose **2 February 2026 as "relatively calm... before the escalation of the crisis caused by the USA-IRAN conflict"**, **21 April 2026 as "the highly stressed market configuration observed around late April"**, and **26 May 2026 as "partially stabilized but uncertainty still significant"**.

**That is a citable, independent confirmation of the stress chronology from market practitioners, in a paper about option markets rather than about the war.** The proposal says "Every entry needs a proper citation in the final draft" — this is one, and an unusual one, because it comes from people pricing derivatives through the event rather than commenting on it.

It also records something not otherwise documented: **the crisis was visible in the options market's volatility surfaces, not only in prices.** That is worth a sentence in the chronology.

### 2. ⚠ It gives a proper citation for roll-gap adjustment — which the thesis flags as a critical trap

The thesis's data rules say: *"Cointegration is a statement about levels. Back-adjusted (Panama) series shift historical levels by accumulated roll gaps and will corrupt β. Use unadjusted first-line series, record every roll date."*

**This paper does the opposite and explains exactly why**, for a different purpose: "the raw series obtained by simply switching from one contract to the next may contain artificial jumps at roll dates... these jumps can be removed by computing cumulative roll gaps and subtracting them."

**That contrast is the substance of a strong methodology paragraph.** For *volatility and correlation* estimation roll-adjusted series are wanted, because the artificial jump at each roll contaminates returns. For *cointegration* unadjusted series are wanted, because adjustment shifts the price levels that cointegration is a statement about. **Same data, opposite correct choice, determined by what quantity is being estimated.** This paper can be the citation for one side.

It also confirms the practical detail needed: **rolls are performed two or three business days before expiry**, because contracts lose liquidity near delivery.

### 3. It supplies a useful technical fix for overlapping rolling windows

Step 5d — **downsampling to one observation every n/2 dates before clustering, because overlapping rolling windows make consecutive observations mechanically correlated** — is a small, precise remedy for a problem that appears elsewhere in the literature. The Gronwald et al. informational-efficiency paper in this folder plots overlapping 4-year rolling windows and reads "convergence" off them without addressing this at all. For any rolling-window figure in the thesis, this is the fix, and this is the citation.

### 4. It is a possible, strictly optional, angle on the risk chapter

The risk chapter asks what happens to **basis risk** when benchmarks decouple. This paper is about a structurally similar problem: how to price risk in an instrument whose own market is too illiquid to price it directly, by borrowing from a liquid benchmark and correcting via a spread. **If the finding is that Brent-based cross-hedging of Asian exposure deteriorated after March 2026, the same logic applies: the liquid benchmark stops being a reliable proxy for the illiquid exposure, and the correction term becomes large and unstable.**

**But this is a conceptual parallel to mention in one sentence, not a method to adopt.** Option pricing is explicitly excluded from the thesis scope, and this paper's mathematics is far from the thesis's econometric toolkit.

### 5. What it is NOT useful for

- No cointegration, no rank, no structural break testing, no market integration.
- Gasoil is a refined product, not a crude benchmark; the crack spread is a refining margin, not an arbitrage relation between geographically separated crudes.
- The paper takes the Brent–Gasoil relationship as given and models volatility around it; the thesis asks whether an analogous relationship **survived**.

---

## Glossary

- **Implied volatility** — the volatility figure which, put into a pricing formula, reproduces the option's observed market price. It is the market's forward-looking view of uncertainty.
- **Implied volatility surface** — the map of implied volatility across strike prices and maturities.
- **Smile / skew / curvature** — the shape of implied volatility across strikes. A "smile" is higher volatility for far-from-the-money options; skew is its asymmetry; curvature is how sharply it bends.
- **Right wing** — the high-strike side of the smile.
- **At-the-money (ATM)** — strike equal to the current underlying price.
- **Strike (K)** — the price at which an option can be exercised.
- **Maturity / expiry (T)** — when the option or futures contract comes due.
- **European option** — exercisable only at maturity.
- **Call / put** — the right to buy / to sell.
- **Illiquid market** — few trades, sparse quotes, wide bid-ask spreads; prices are unreliable.
- **Crack spread** — the price difference between a refined product and crude oil; a measure of refining margin.
- **Gasoil** — a refined middle distillate (diesel/heating oil), traded on ICE.
- **Local volatility** — volatility modelled as a deterministic function of time and current price, rather than a constant.
- **Stochastic differential equation (SDE)** — an equation describing a process driven by random shocks.
- **Brownian motion / Wiener process (W_t)** — the canonical continuous random walk of finance.
- **Bachelier model** — the normal (arithmetic) model `dF = σ dW`: price changes are absolute, and prices can go negative.
- **Black-Scholes / lognormal model** — `dF = σF dW`: price changes are proportional, prices stay positive.
- **Mixture diffusion / Gaussian mixture** — a distribution built as a weighted average of several normals; produces fat tails and smiles from simple components.
- **Fokker-Planck equation** — the partial differential equation describing how a diffusion's probability density evolves over time.
- **Transition density** — the probability distribution of where the process will be at a future time.
- **Martingale** — a process whose expected future value equals its current value. Futures prices are martingales under the risk-neutral measure, which is why the mixture drifts must cancel.
- **Risk-neutral measure** — the probability measure under which discounted asset prices are martingales; the setting in which derivatives are priced.
- **Monte Carlo simulation** — pricing by simulating many random paths and averaging the payoffs.
- **Euler scheme** — the simplest way to simulate an SDE: step forward in small increments.
- **Term structure** — how a quantity varies across maturities.
- **Tenor** — a specific maturity on the curve.
- **Rolling futures series** — a continuous synthetic price series built by splicing successive contracts.
- **Roll date** — when the series switches from one contract to the next.
- **Roll gap** — the price difference between the expiring and the next contract, which creates an artificial jump unless adjusted.
- **Back-adjusted (Panama) series** — a rolling series with cumulative roll gaps removed. Good for returns and volatility; **bad for cointegration**, because it shifts historical price levels.
- **k-means / k-medians** — clustering into k groups. k-means minimises squared Euclidean distance to cluster means; **k-medians** minimises absolute (cityblock) distance to cluster medians and is **more robust to outliers**.
- **Cityblock / Manhattan / L1 distance** — the sum of absolute coordinate differences.
- **Centroid** — a cluster's representative point.
- **Downsampling** — keeping only every nth observation, here to reduce the mechanical correlation induced by overlapping rolling windows.
- **Calibration** — choosing model parameters so the model reproduces observed market prices.
- **RMSE / MAE** — root mean squared error and mean absolute error; standard accuracy measures.
- **Incomplete market** — a market where not every risk can be perfectly hedged with traded instruments.
- **Proxy hedging** — hedging an untraded or illiquid risk with a related liquid instrument.
