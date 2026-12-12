# Testing for Smooth Structural Change in Cointegrated Systems

> **⚠ Read the "Relevance to this thesis" section of this file carefully.** This paper is a method for exactly the question this thesis asks — did a cointegrating relationship change after a known event date, and did it change abruptly or gradually — published six weeks before the plan was written. It is the most consequential paper in the folder for the thesis design, alongside FFR.

---

## Citation

- **Title:** Testing for Smooth Structural Change in Cointegrated Systems
- **Authors:** Haofeng Liao and **Xing Wang** (corresponding author), Department of Economics, **Durham University**
- **Date:** **August 2026** (arXiv:2608.03773v1 [econ.EM], submitted 4 August 2026)
- **Source:** arXiv preprint. **Not peer-reviewed**, and at six weeks old it is very unlikely to have a journal version yet.
- **Keywords:** Cointegration, structural change, functional parameters. **JEL:** C32, C14, C12, G15.
- **Note:** the conclusion slips into the first person singular ("I also introduce two tests") in a two-author paper — a sign of a preprint that has not been through editorial review.

---

## Plain-language summary

Standard cointegration analysis assumes the long-run relationship between prices is fixed for the whole sample. When something big happens — a war, a policy change — that assumption breaks. The usual response is a "break test" that asks whether the relationship jumped at some date. But a jump is often the wrong picture: markets frequently *drift* into a new configuration over months as participants learn and adapt. This paper builds a method for the case where **you already know the date of the shock**. Before that date, you estimate the relationship the ordinary way and treat it as a benchmark. After that date, you let both the long-run relationship itself and the speed at which prices correct toward it **change smoothly over time**, estimating them locally with kernel weighting — essentially re-running the Johansen procedure at each point in time, weighting nearby observations most heavily. Two bootstrap tests follow. Test 1 asks: is the post-event structure different from the pre-event benchmark at all? Test 2 asks: is the post-event path smooth, or does it contain a sudden jump or kink? The authors apply this to Brent crude, the USD/EUR exchange rate and a gold index around Russia's invasion of Ukraine on 24 February 2022, and find that the long-run relationship did change (Test 1 rejects, p = 0.036) but changed **gradually rather than abruptly** (Test 2 does not reject, p = 0.591).

---

## Research question

**How can you test whether, and how, a cointegrating relationship changes after a known intervention date — distinguishing a discrete regime shift from smooth post-event evolution, and distinguishing a change in the equilibrium relation from a change in the speed of adjustment?**

Why the existing tools are inadequate, in the authors' framing:

- **Gregory & Hansen (1996)**: residual-based tests allowing one break at an unknown date. Designed to *detect cointegration in the presence of* a regime shift, not to model what happens afterwards. Assumes the change is immediate and one-time.
- **Seo (1998)**: sup-LM tests within a VECM for a one-time break in β or in α. Genuinely system-based and able to distinguish the two, but still one discrete break, with non-standard critical values, and **power degrades if the change is gradual rather than immediate**.
- **Kejriwal & Perron (2010)**: sup-Wald for an unknown number of breaks. Better, but approximating a smooth transition by a sequence of small jumps is "statistically inefficient and difficult to interpret economically".
- **Park & Hahn (1999), Juhl (2005)**: smoothly time-varying cointegrating coefficients, but the form of variation is specified in advance, so a wrong functional form means a misspecified model. Also single-equation, so no α/β decomposition.
- **Bierens & Martins (2010)**: time-varying VECM with β approximated by Chebyshev polynomials — a genuine system-based treatment, but still a global parametric form.
- **Phillips, Li & Gao (2017)**: kernel-based, fully nonparametric, flexible — but formulated as a time-varying cointegrating *regression* rather than a VECM, so it cannot separate changes in the equilibrium from changes in adjustment speed. It also treats time variation as an inherent process across the whole sample, **without a defined pre- and post-event structure**, and so is "weakly linked to empirical events".

**The gap:** an *event-anchored* framework combining the interpretability of discrete-break models with the flexibility of functional-coefficient methods.

---

## Key points

1. **The intervention date t\* is treated as known**, which is the situation in most applied work and which the existing smooth-variation literature does not exploit.
2. **The pre-intervention sample is the benchmark.** Rank, β₀ and α₀ are estimated there under standard assumptions, then used as the reference against which the post-event path is judged.
3. **Both α and β are allowed to vary after the event**, as functions of **rescaled time** δ = t/T.
4. **The decomposition Π(δ) = α(δ)·β(δ)' is preserved**, so you can say whether the *equilibrium relation* changed, the *adjustment speed* changed, or both. This is the paper's central interpretive advantage.
5. **Kernel-weighted local Johansen estimation:** at each point in post-event time, re-run a reduced-rank estimation with observations near that point weighted most heavily.
6. **Two bootstrap tests, with different questions**: baseline constancy (Test 1) and C¹-smoothness (Test 2).
7. **The empirical application is a geopolitical shock with a known date** — the Russia–Ukraine invasion — and the finding is "changed, but smoothly".
8. **The rank is assumed fixed** at its pre-intervention value throughout the post-intervention period. This is an assumption, not a result.

---

## Methods, step by step

### Step 1 — Setup

Let `{X_t}` be a p-dimensional I(1) process and `t*` a **known** intervention date, with `δ* = t*/T` its sample fraction.

**Pre-intervention (t = 1, …, t\*):** a standard, stable VECM.

```
ΔX_t = α₀·β₀'·X_{t−k} + Σ_{i=1}^{k−1} Γ_i·ΔX_{t−i} + μ + ε_t
```

**Post-intervention (t = t\*+1, …, T):**

```
ΔX_t = Π(δ)·X_{t−k} + Σ_{i=1}^{k−1} Γ_i·ΔX_{t−i} + μ + ε_t ,       δ = t/T
```

- `Δ` = first difference; `k` = lag order
- `Γ_i` and `μ` are held **constant** over the post-intervention period — only the long-run matrix moves
- **`δ = t/T` is "rescaled time"**: instead of indexing by calendar date, you index by *position in the sample*, from 0 to 1. This is what lets asymptotic theory work: as the sample grows, more and more observations fall near each fixed δ, so a local estimate at that point becomes more precise.
- `Π(δ) = α(δ)·β(δ)'` with rank r fixed on [δ*, 1]
- `α(δ) ∈ R^{p×r}`, `β(δ) ∈ R^{p×r}`

The innovations follow a linear process `ε_t = Φ(L)e_t = Σ_j Φ_j·e_{t−j}` with `{e_t}` i.i.d., mean zero, positive definite covariance `V_e`, finite 4+η moments, and `Σ_j j·‖Φ_j‖ < ∞` (a summability condition ensuring the dependence dies out fast enough for the theory to hold).

### Step 2 — Identification and normalisation

β is only identified up to a rotation, so a normalisation is imposed:

```
β(δ) = [ I_r ; C(δ) ]
```

- `I_r` = the r×r identity matrix — the first r elements of the cointegrating vector are pinned to 1
- `C(δ)` = the remaining, freely varying coefficients

This is the same device FFR and Zanatta use when they normalise a cointegrating vector on one price; here it is what makes "β changed" a meaningful statement rather than an artifact of rotation.

### Step 3 — Kernel-weighted local estimation

At each evaluation point δ in the post-intervention window, observations are weighted by how close their own rescaled time is to δ, using a **kernel function** with **bandwidth h**.

*Intuition:* a kernel is a weighting curve, highest at the centre and falling away to the sides. To estimate the relationship "as it was around time δ", you fit the VECM using mainly the observations near δ. A **Gaussian kernel** is used in the application. The **bandwidth h** sets the width of that window: small h means very local (responsive but noisy), large h means broad (smooth but potentially missing real variation).

The estimation is a **local reduced-rank / kernel-WLS Johansen procedure**: at each grid point, the same reduced-rank machinery as ordinary Johansen, but on kernel-weighted data. The theory requires the usual local-smoothing conditions: bandwidth shrinks as T grows, the effective local sample size still increases, and the local cointegration rank stays well defined.

### Step 4 — Test 1: post-intervention baseline constancy

```
H₀^Base :  α(δ) = α₀  and  β(δ) = β₀   for all δ ∈ [δ*, 1]
H₁^Base :  there exists some δ where they differ
```

**Mechanism:** at each point on an evaluation grid `G_N = {g₁, …, g_M}` inside the post-intervention window, compute two local fits — an **unrestricted** one where the long-run matrix is free, and a **baseline-restricted** one where the pre-intervention β₀ and α₀ are imposed. Compare the **loss of local fit**.

*Intuition:* if the event changed nothing, forcing the old relationship onto the new data should not hurt the fit. If it consistently does, the structure has moved. This is a fit-loss specification test.

Critical values come from a **block bootstrap** (residual blocks of length ℓ, resampled to generate post-intervention pseudo-samples, recomputing the statistic B times), because the asymptotic distribution is non-standard.

### Step 5 — Test 2: smoothness of the post-intervention path

```
H₀^smo :  Π(·) ∈ C¹([δ*, 1])
H₁^smo :  Π(·) ∉ C¹([δ*, 1])
```

- **C¹** means "continuously differentiable": both `Π(δ)` and its derivative `dΠ(δ)/dδ` are continuous. In plain terms, **the path has no sudden jumps and no sharp corners**.
- The alternative allows interior level shifts (jumps) or slope kinks.

**Mechanism:** compare a **pooled local-linear fit** of the estimated Π path against **separate left-sided and right-sided local-linear fits** at each interior point. If the path is genuinely smooth, fitting from the left and fitting from the right should agree. A jump or kink makes them disagree. Again bootstrapped, with its own bandwidth `h_smo`.

**The two tests answer different questions and are meant to be read together:**

| | Test 1 rejects | Test 1 does not reject |
|---|---|---|
| **Test 2 rejects** | structure changed, and changed abruptly (a genuine break) | — |
| **Test 2 does not reject** | **structure changed, gradually** ← their empirical finding | no evidence of any change |

### Step 6 — Simulation design

A bivariate VECM with r = 1 and k = 2:

```
ΔX_t = α(·)·β(·)'·X_{t−2} + Γ·ΔX_{t−1} + μ + ε_t
```

with `β(·) = (1, C(·))'`. Three DGP scenarios are used to assess size and power of each test separately.

---

## Data

**Simulation:** bivariate VECM, sample sizes N = 200, 500, 1,000, 5,000 and 10,000.

**Empirical application:**

- **Variables** (all in logs):
  - `X₁` = spot price of **Brent crude oil**, USD per barrel
  - `X₂` = spot **USD/EUR** exchange rate
  - `X₃` = **Credit Suisse NASDAQ Gold FLOWS103 Price Index**
- **Source:** **FRED** (Federal Reserve Bank of St. Louis) — free and public.
- **Period:** **4 January 2016 – 1 January 2026**, daily.
- **Intervention date:** **24 February 2022**, Russia's invasion of Ukraine.
- **Sample split:** T = 2,453 total; **t\* = 1,514** pre-intervention; **N = 939** post-intervention; δ* = 0.6172.
- **Specification:** p = 3, k = 3, r = 1; Gaussian kernel; **h = 0.075**, **h_smo = 0.12**; **bootstrap block length = 24**.
- **Calendar handling:** "the three series are synchronised on a common daily calendar, with non-trading days and missing observations filtered" — i.e. non-common days are **dropped**, not filled. (Compare with the thesis's preserve-nulls rule; dropping is the more conservative choice.)
- **Rationale for the three variables:** Brent for the energy-supply channel (Kilian 2009); USD/EUR for the currency and international-adjustment channel, since Europe was far more exposed to Russian energy than the US (Chen, Rogoff & Rossi 2010; Habib & Stracca 2012); gold for the safe-haven and store-of-value channel (Baur & McDermott 2010).
- **Software:** not stated.

---

## Results

**Simulation (Table 1), 5% nominal level:**

| Sample size | Mean h | Mean h_smo | Test 1 size | Test 1 power | Test 2 size | Test 2 power |
|---|---|---|---|---|---|---|
| **N = 200** | 0.400 | 0.600 | **0.101** | 0.252 | 0.084 | 0.127 |
| N = 500 | 0.160 | 0.240 | 0.046 | 0.524 | 0.075 | 0.536 |
| N = 1,000 | 0.080 | 0.120 | 0.032 | 0.817 | 0.073 | 0.802 |
| N = 5,000 | 0.044 | 0.065 | 0.038 | 0.952 | 0.078 | 0.883 |
| N = 10,000 | 0.043 | 0.065 | 0.039 | 0.981 | 0.062 | 0.923 |

**⚠ Read the N = 200 row carefully.** At 200 post-intervention observations, Test 1 rejects a true null **10.1%** of the time at a nominal 5% level (twice too often) and detects a true alternative only **25.2%** of the time. Test 2 is worse on power (12.7%). **Both tests are unreliable at small post-intervention sample sizes**, and the authors say so: Test 2's "size distortion remains somewhat oversized in the reported designs".

**Empirical application:**

*Pre-intervention unit root diagnostics (Table 2, t = 1…1,514):*

| | Level ADF | Level PP | Level KPSS | Diff. ADF | Diff. PP | Diff. KPSS | Verdict |
|---|---|---|---|---|---|---|---|
| X₁ (Brent) | −2.385 | −2.045 | 2.448 | −12.465 | −40.749 | 0.073 | I(1) |
| X₂ (USD/EUR) | −2.211 | −2.357 | 3.032 | −14.485 | −37.075 | 0.104 | I(1) |
| X₃ (Gold) | −2.019 | −2.125 | 3.859 | −14.573 | −37.716 | 0.080 | I(1) |

(5% critical values ≈ −2.86 ADF, −2.864 PP, 0.463 KPSS.) All three are I(1) — ADF and PP fail to reject a unit root in levels while KPSS rejects stationarity, and both flip after differencing. **This is a textbook example of the confirmatory unit-root cross-check.**

*Pre-intervention Johansen trace test (Table 3, k = 2):*

| Null | Trace statistic | 5% critical value | Decision |
|---|---|---|---|
| r ≤ 0 | 35.666 | 31.520 | Reject |
| r ≤ 1 | 14.051 | 17.950 | Accept |
| r ≤ 2 | 5.631 | 8.180 | Accept |

**r = 1.**

*Pre-intervention baseline estimates under r = 1 (Table 4):*

| Variable | α̂₀ | β̂₀ |
|---|---|---|
| X₁ (Brent) | −0.0119 | 1.0000 |
| X₂ (USD/EUR) | −0.0004 | −2.4418 |
| X₃ (Gold) | −0.0012 | 1.5337 |

All α values are small in magnitude — slow adjustment toward equilibrium before the war.

*Test results (Table 5):*

| Hypothesis | Statistic | Critical value | p-value |
|---|---|---|---|
| H₀^Base: α(δ) = α₀, β(δ) = β₀ | 0.00139 | 0.00133 | **0.036** (reject at 5%) |
| H₀^smo: Π(δ) is C¹ smooth | 0.01413 | 0.05696 | **0.591** (do not reject) |

**Interpretation:** the post-war cointegrating structure differs from the pre-war benchmark, and the change was **gradual re-pricing rather than a sequence of sharp internal breaks**. From the figures, both the speed and the *direction* of error correction change through the post-war window — some variables take a larger share of re-equilibration at particular times and others become less responsive — and the cointegrating vector itself drifts, so the relative contributions of the exchange rate and the gold index to the long-run relation are not constant after the invasion.

---

## Limitations

**Acknowledged by the authors:**

- **Test 2 is oversized** (rejects a true null too often) across the reported designs, because its statistic inherits both first-stage local estimation error and second-stage split-fit error.
- **Both tests need large post-intervention samples** to be reliable; the simulation shows this explicitly.
- Inference for smooth post-intervention evolution is inherently difficult.
- The rank and pre-intervention structure must be identifiable from a genuinely stable pre-event subsample.
- Test 1's conclusions are explicitly **conditional** on the maintained pre-intervention long-run structure.

**Additional ones worth noting:**

1. **⚠ The cointegration rank is *assumed* fixed at its pre-intervention value throughout the post-intervention period.** This is stated as an assumption (equation 4) and never tested. **For this thesis this matters enormously**: Q1 asks precisely whether the rank *fell* after the Hormuz closure, i.e. whether the number of common trends increased. This method cannot answer that question — it assumes it away. It answers Q2 (did α change) and a stronger version of the β-stability question, but not Q1.
2. **The pre-intervention period must be stable**, and this is assumed rather than tested. Their pre-war sample (Jan 2016 – Feb 2022) contains the 2020 COVID crash and the April 2020 negative-price episode in oil. No test for stability within the pre-period is reported.
3. **Bandwidth and block length are chosen, not selected by a data-driven rule** in the application (h = 0.075, h_smo = 0.12, block = 24). Kernel results are sensitive to bandwidth, and no sensitivity analysis appears.
4. **Test 1 rejects marginally**: statistic 0.00139 against a critical value 0.00133, p = 0.036. That is a close call on 939 observations, and with an oversized-in-small-samples testing procedure it invites caution.
5. **Γ and μ are held constant** after the intervention. A geopolitical shock that changes long-run structure would plausibly also change short-run dynamics; this is a modelling convenience.
6. **Not peer-reviewed, six weeks old, with visible drafting errors** ("Test 1 is Test 1 approaches the nominal 5% size", "conintegration" in the abstract, singular first person in a two-author paper). The method may change materially before publication.
7. **No code or replication package is mentioned**, and the estimator is not in any standard package.
8. **The empirical application's economic interpretation is loose.** Brent, USD/EUR and a gold index sharing one cointegrating relation is asserted via three transmission channels, but there is no arbitrage or no-arbitrage argument for why a stationary linear combination of these three should exist at all — unlike crude benchmarks, where physical arbitrage supplies the mechanism. **The application in this thesis is on firmer economic ground than theirs.**

---

## Math difficulty

**Hard** — the hardest econometrics in the folder, though not the hardest mathematics (FFR's filtering theory is deeper).

| Concept | Effort |
|---|---|
| I(1), unit roots, ADF/PP/KPSS | easy |
| VECM, Π = αβ', Johansen trace | medium |
| Normalisation of β | medium |
| **Rescaled time δ = t/T** | **medium — the key conceptual device, and it is simpler than it looks** |
| **Kernel weighting and bandwidth choice** | **medium** — the idea is intuitive; choosing h well is an art |
| **Local / nonparametric regression (Nadaraya–Watson, local linear)** | **medium-hard** |
| **Kernel-weighted local reduced-rank (local Johansen) estimation** | **hard** — this is the paper's technical core |
| **Functional parameters (α(δ), β(δ) as functions)** | **hard conceptually**, though easy to visualise from their figures |
| **Block bootstrap for non-standard critical values** | **medium-hard** |
| C¹ smoothness, derivatives of matrix-valued functions | medium |
| Asymptotic theory: convergence rates in different directions of the parameter space | **very hard** — Section 3 is ~35 pages of it |
| Linear process representation, summability conditions | hard |

**The saving grace:** Sections 3 (asymptotic theory) and parts of 4 are there to justify the method, not to use it. **A practitioner needs Sections 2, 4 (algorithms), 5 and 6 — roughly 25 pages — and can treat the rest as the warranty card.** The algorithms in the appendix are written as numbered steps and are implementable without following the proofs.

---

## Replicability

**The empirical application: yes, the data is free and the pipeline is standard up to the kernel step. The method itself: this is the hard part, and it is a real project.**

**Easy:**

- **All three series are on FRED** — Brent (`DCOILBRENTEU`), USD/EUR (`DEXUSEU`), and a gold index. Free, immediate.
- Unit root suite, VAR lag selection, pre-intervention Johansen and VECM: all `statsmodels`.
- Constructing the rescaled-time grid, Gaussian kernel weights: a few lines of numpy.
- Block bootstrap: straightforward to implement, just slow.

**Hard:**

- **Kernel-weighted local Johansen estimation is not in any package.** `statsmodels`' `VECM` does not accept observation weights. The reduced-rank regression would have to be implemented from scratch — which means writing the Johansen eigenvalue problem (two auxiliary regressions, then a generalised eigenvalue decomposition of the residual moment matrices) with a weight matrix inserted. That is genuinely doable — it is about 40 lines of linear algebra — but it requires understanding the Johansen procedure at the level of its matrix algebra, not just as a function call.
- **Running it at M grid points × B bootstrap replications** multiplies the cost: with M = 50 grid points and B = 999 bootstrap draws, that is ~50,000 local reduced-rank estimations per test. Feasible but needs care about efficiency.
- **Bandwidth selection** has no rule given for the empirical case.
- **The asymptotic theory cannot be independently verified**, so a user would be trusting a six-week-old unreviewed preprint.

**What can be simplified:**

1. **Their estimator need not be implemented to use their idea.** The insight that matters is: *estimate the pre-event structure, then track α and β through the post-event period, then ask (a) is it different and (b) is the change smooth.* A **rolling-window Johansen/VECM** — re-estimating on a moving window through the post-event period and plotting α̂(t) and β̂(t) with bootstrap confidence bands — captures most of the interpretive value at a fraction of the cost, using only `statsmodels`. A rolling window is, in fact, a kernel estimate with a rectangular (uniform) kernel, so it is a cruder version of the same idea, which can be stated explicitly.
2. **Even simpler and still defensible:** split-sample Johansen pre and post, plus a rolling-window plot of α̂ through the post-event period as a descriptive figure.
3. **This paper can be cited as the state of the art being approximated**, with the limitation noted that a kernel-weighted functional estimator would be the ideal tool but that the post-event window (~130 observations) is far below the N ≥ 500 where their own simulations show the tests become reliable.

---

## Relevance to this thesis

**Very high — arguably the single most important find in this folder for the thesis's methodology chapter, for two opposite reasons: it validates the framing, and it constrains the claims.**

### 1. It is the thesis's question, formalised

The thesis's second contribution is that the state of the art models time-varying spread dynamics under an assumed-stable λ, and that neither FFR nor the Padova thesis runs Gregory–Hansen or Bai–Perron on the cointegrating relation. That is the gap.

This paper does exactly that kind of work, on a known-date geopolitical shock, published August 2026. **It does not scoop the thesis** — different event, different markets, and it is a methods paper — but it demonstrates that **the gap is real and that the econometrics profession agrees it is worth filling**. Chapter 2 can now say: *"the instability of the cointegrating vector is an active question in the 2026 econometrics literature (Liao & Wang, 2026), yet it has not been applied to crude benchmarks."* That is a much stronger gap statement than asserting it without support.

### 2. It gives a better conceptual frame than "break or no break"

The thesis already notes **"This is not a single break"** — closure 2 March, partial reopening 8 April, re-restriction 19 April, MOU 17 June, re-escalation September — and concludes that Bai–Perron with multiple breaks is the right tool. This paper suggests a third possibility: **the transition may be smooth rather than a sequence of jumps**, and approximating gradual adjustment by multiple small breaks is "statistically inefficient and difficult to interpret economically".

**That reframing is valuable.** "Did the relationship break, or did it drift?" is a more interesting question than "when did it break?", and it fits the event better: bypass pipelines kept partial arbitrage alive, so the link was *throttled, not severed*. A throttled link producing gradual structural adjustment is precisely the smooth-change case.

### 3. ⚠ It also warns about the sample size — the most actionable point in this file

Their simulation shows **Test 1 has size 0.101 and power 0.252 at N = 200**. The thesis's post-break window is **~130 daily observations**. That is **below** the smallest sample size at which they report results, and at that size their tests are already unreliable in both directions.

**Three consequences for the thesis:**

- **This method should not be implemented as the main result.** It would not have the power to detect anything, and a rejection could not be trusted.
- **This strengthens the existing decision** to make the rank result descriptive and the **adjustment coefficients the formal claim**. A coefficient with a standard error is estimable from a short window; a functional path is not.
- **It gives a citable, quantitative justification for that decision.** Instead of "the window is short, so the inference leans on α", the methodology chapter can state: *"Liao & Wang (2026) report empirical power of 0.252 for a functional-coefficient test of post-intervention structural change at N = 200; with N ≈ 130 post-break daily observations, functional estimation is not viable here, and inference is therefore based on split-sample adjustment coefficients."*

### 4. ⚠ It cannot answer Q1

Their framework **assumes the cointegration rank stays fixed** at its pre-intervention value. Q1 — *does the rank fall, do the common trends go from one to two?* — is exactly what they hold constant. So this method complements rather than replaces the split-sample Johansen. It is worth a sentence in the limitations.

### 5. It offers a validation-case template

The thesis runs the **2022 Russia-Ukraine shock as a validation case** for the break-detection machinery. **This paper runs a structural-change analysis on the same event, same date (24 Feb 2022), with Brent in the system, using free FRED data, and reports every number needed for comparison**: pre-intervention I(1) diagnostics, r = 1, α₀ and β₀ estimates (Table 4), and its test outcome. **That makes the validation case cheaper and more defensible** — a published design is replicated on public data before the machinery is pointed at 2026.

### 6. It supplies references beyond those already listed

The thesis already lists Gregory & Hansen (1996) and Kejriwal & Perron (2010). This paper adds the ones between and beyond:

- **Seo (1998)** — LM tests for a one-time break in **β or α separately** within a VECM, with unknown break date, implemented as sup-LM / mean-LM / exp-LM. **This is the closest existing test to Q2.**
- **B. E. Hansen (1992a, 1992b)** — LM tests for parameter instability in cointegrating regressions.
- **H. Hansen & Johansen (1999)** — parameter-constancy testing in cointegrated VARs.
- **Bierens & Martins (2010)** — time-varying VECM via Chebyshev polynomials, with an LR test of time-invariant against smoothly time-varying cointegration. **A more tractable middle path than kernel methods.**
- **Phillips, Li & Gao (2017)** — kernel-based time-varying cointegration.
- **Park & Hahn (1999)**, **Juhl (2005)**, **Martins (2018)**, **Andrews (1993)**.

---

## Glossary

- **Cointegration** — non-stationary series sharing a long-run relationship, so some linear combination of them is stationary.
- **I(1)** — integrated of order one: non-stationary in levels, stationary after differencing.
- **VECM (vector error correction model)** — a VAR containing an explicit error-correction term for cointegrated series.
- **Π = αβ'** — the long-run impact matrix, decomposed into adjustment coefficients (α) and cointegrating vectors (β).
- **β (cointegrating vector)** — defines the **long-run equilibrium relation**: which combination of prices is stationary.
- **α (adjustment coefficient / loading)** — the **speed of error correction**: how fast each variable moves back toward equilibrium.
- **Cointegration rank (r)** — the number of independent long-run relations; with p series there are p − r common stochastic trends.
- **Structural change / structural break** — a change in a model's parameters partway through the sample.
- **Discrete break vs smooth change** — a sudden jump at a point in time, versus gradual evolution over a period.
- **Intervention date (t\*)** — the known date of the event whose effect is being studied.
- **Rescaled time (δ = t/T)** — time expressed as a fraction of the sample, running 0 to 1. Lets "local in time" have a meaning that stays coherent as the sample grows.
- **Functional parameter** — a parameter that is a *function* of time, α(δ), rather than a single number.
- **Kernel** — a weighting function, largest at the centre and decaying outward, used to give nearby observations more influence.
- **Bandwidth (h)** — the width of the kernel window. Small h = local and noisy; large h = smooth and potentially biased.
- **Gaussian kernel** — a bell-curve-shaped weighting function.
- **Local / nonparametric estimation** — estimating a relationship separately at each point using nearby data, without assuming a global functional form.
- **Nadaraya–Watson estimator** — the basic kernel-weighted local average.
- **Local linear fit** — fitting a straight line locally instead of a constant; reduces bias at the edges of the data.
- **Reduced-rank regression** — the estimation problem underlying Johansen's procedure, where the coefficient matrix is constrained to have rank r.
- **Kernel-WLS** — weighted least squares with kernel weights.
- **C¹ smoothness** — continuously differentiable: no jumps and no sharp corners.
- **Kink** — a point where a path is continuous but its slope changes abruptly.
- **Block bootstrap** — resampling in contiguous blocks to preserve serial dependence; used here to get critical values for non-standard distributions.
- **Size (of a test)** — how often it rejects when the null is actually true. Should equal the nominal level (5%). Above it = "oversized" = too many false positives.
- **Power (of a test)** — how often it correctly rejects when the alternative is true. Higher is better.
- **Sup-LM / sup-Wald test** — the maximum of a test statistic over all candidate break dates, used when the break date is unknown.
- **Weak exogeneity** — α not significantly different from zero: the variable leads rather than adjusts.
- **Linear process representation** — writing errors as an infinite weighted sum of i.i.d. shocks; a general way to allow serial dependence.
- **Summability condition** — a technical requirement that dependence decays fast enough for asymptotic theory to hold.
- **Grid / evaluation points** — the set of time points at which the local estimates are computed.
- **Normalisation of β** — fixing some elements of the cointegrating vector (usually to 1) so the rest are uniquely identified.
