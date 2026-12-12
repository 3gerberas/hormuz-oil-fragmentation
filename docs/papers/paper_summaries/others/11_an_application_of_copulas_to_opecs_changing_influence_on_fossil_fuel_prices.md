# An application of copulas to OPEC's changing influence on fossil fuel prices

---

## Citation

- **Title:** An application of copulas to OPEC's changing influence on fossil fuel prices
- **Authors:** **Clara Grazian** (corresponding author, University of Sydney, and The Data Analytics for Resources & Environments Centre) and **A. McInnes** (University of Sydney)
- **Year:** 2023 (arXiv:2303.17184v1 [stat.AP], 30 March 2023; preprint dated 31 March 2023)
- **Source:** arXiv preprint. **Not peer-reviewed** in this version. The template line reads "Preprint submitted to Journal of LATEX Templates", i.e. a placeholder — the target journal is not stated. Check for a published version.
- **Keywords:** copulas; tail dependence indices; Spearman's ρ; GARCH models; crude oil markets; OPEC
- **Funding:** none.

---

## Plain-language summary

Ordinary correlation says how strongly two prices move together on average. It says almost nothing about whether they crash together, which is the thing a risk manager actually cares about. **Copulas** fix this by separating two questions: how does each price behave on its own, and how are they linked? You model each series individually — here with GARCH models that allow fat tails and skewness — then choose a separate function, the copula, to describe the dependence. Different copulas encode different linkage shapes: one where extremes coincide at both ends, one where only crashes coincide, one where only booms do. The authors apply this to four energy futures (Brent, WTI, gasoline, natural gas) over 2001–2019, split at January 2010 — the point where OPEC stopped calling frequent emergency meetings after the financial crisis and returned to a regular schedule. The result: dependence fell substantially across every pair between the two periods, in the middle of the distribution *and* in the tails. Crude and gasoline stayed strongly linked; natural gas essentially decoupled. The risk-management reading is that in stressed periods, joint losses across energy markets become much more likely — exactly when diversification is supposed to help.

---

## Research question

**Did the dependence structure among energy futures prices change between the period of frequent extraordinary OPEC meetings (post-2008 crisis) and the period of regular OPEC meetings (from 2010), and if so, how?**

Why it matters:

- Existing work on OPEC announcements is **almost entirely univariate** — it asks what an announcement does to *one* price series. Nobody had asked what it does to the *dependence between* series.
- Linear correlation is a poor description of financial dependence, particularly in the tails.
- For risk management, what matters is whether losses arrive together. Tail dependence is the quantity that answers that, and it is invisible to correlation.
- The authors are explicit that they **do not claim a causal relationship** between OPEC meeting regularity and dependence strength. The meeting regularity is used as a marker for the stressed-versus-calm regime.

---

## Key points

1. **The changepoint is derived from the data, not assumed.** A t-test comparing the mean number of OPEC announcements in consecutive quarters found one significant difference, at the 37th quarter — **the first quarter of 2010**. That is the split date.
2. **Two-stage modelling:** fit each series' marginal distribution separately with a GARCH model, then fit a copula to the dependence.
3. **This dodges the curse of dimensionality.** Multivariate GARCH has parameter counts that explode with dimension; modelling one dimension at a time and joining with a copula does not. (Compare the Yang & Zhou paper in your folder, whose authors could not get four-variable MGARCH models to converge.)
4. **Six copulas compared** by BIC: Gaussian, Student-t, skew-t, Clayton, Frank, Gumbel — each encoding a different dependence shape.
5. **The Student-t copula wins almost everywhere**, meaning symmetric non-zero tail dependence: extremes coincide at both ends.
6. **Dependence fell across every pair** between Period 1 and Period 2, on every measure.
7. **Natural gas decoupled almost completely** — in Period 2, its Spearman's ρ with the crude benchmarks is around 0.10–0.13, and the selected copula becomes Clayton, meaning **zero upper-tail dependence**.
8. **Robustness to marginal specification:** the same copula is selected whether marginals are estimated parametrically or nonparametrically, and dynamic (time-varying-parameter) copulas were tried and rejected by BIC.
9. **Bootstrap standard errors** are reported for all dependence functionals — a discipline several other papers in your folder lack.

---

## Methods, step by step

### Step 1 — Marginal models: GARCH with flexible innovations

```
y_t = σ_t·ε_t
σ_t = √( α₀ + Σ_{i=1}^{p} α_i·y²_{t−i} + Σ_{j=1}^{q} β_j·σ²_{t−j} )
```

- `y_t` = log return at time t
- `σ_t` = conditional volatility — today's expected size of movement
- `α₀` = baseline volatility level
- `α_i` = how strongly recent squared returns (shocks) raise volatility
- `β_j` = how much of yesterday's volatility persists
- `ε_t` = the standardised innovation ("the random part")

Because oil returns have heavy tails, `ε_t` is allowed to follow a **Student-t** distribution with **ν degrees of freedom** rather than a normal. **Lower ν = fatter tails = extremes more likely.** A skew-t option adds a skewness parameter λ so the distribution can be asymmetric.

The t-innovation model has an equivalent "data augmentation" representation, `y_t = ε_t·√((ν−2)/ν · ω_t·σ²_t)` with `ε_t ~ N(0,1)` and `ω_t ~ InverseGamma(ν/2, ν/2)`. In plain terms: *a t-distribution is a normal distribution whose variance is itself random.* That is a genuinely useful thing to understand, because it explains why fat tails arise.

**Selection:** p, q from 0 to 10, four innovation families, chosen by **BIC**. Winner everywhere: **p = 1, q = 1 with Student-t innovations**, with skew-t preferred for Brent and WTI in Period 2 and for natural gas in both.

### Step 2 — Preliminary diagnostics

- **Engle's ARCH test** for heteroskedasticity: rejects "no ARCH effects" for every series at every lag up to 200 (p-values of order 10⁻¹⁶). Volatility clustering is overwhelming.
- **Ljung-Box Q test** for autocorrelation: no significant autocorrelation after lag 1 for Brent, WTI and natural gas; after lag 13 for gasoline.
- **Hill's estimator** for tail heaviness:

```
α̂ = [ (1/k)·Σ_{i=1}^{k−1} log(y_{T−i}) − log(y_{T−k}) ]^{−1}
```

- `k` = the number of largest observations used. The estimate is plotted for k from 1 to 1,000 and is always positive, indicating heavy tails.
- **QQ-plots** confirm non-normality.

### Step 3 — Copulas and Sklar's theorem

**Sklar's theorem** is the foundation:

```
F(y₁, …, y_d) = C( F₁(y₁), …, F_d(y_d) )
```

- `F` = the joint distribution of all d variables
- `F_j` = each variable's own (marginal) distribution
- **`C` = the copula** — a function on [0,1]^d that contains *all* of the dependence information and *none* of the marginal information

*Intuition:* transform each variable into its own percentile rank (0 to 1). The marginal shapes are now gone — every variable is uniform. Whatever structure remains in the joint distribution of those ranks is pure dependence. **That is the copula.** Sklar's theorem says this decomposition always exists, and is unique when the distributions are continuous.

In density form:

```
f(y₁,…,y_d) = c(F₁(y₁),…,F_d(y_d)) · f₁(y₁) · … · f_d(y_d)
```

so the joint density is the product of the marginal densities times the copula density `c`.

**The six copulas compared**, with `u_j = F_j(y_j)`:

| Copula | Form | Dependence shape |
|---|---|---|
| **Gaussian** | `Φ(Φ⁻¹(u₁),…,Φ⁻¹(u_d); R)` | symmetric, **zero tail dependence** — extremes do not coincide |
| **Student-t** | `T(T⁻¹(u₁;ν),…; ν, R)` | symmetric, **non-zero tail dependence at both ends** |
| **skew-t** | adds skewness vector δ | asymmetric tails |
| **Clayton** | `(Σ_j u_j^{−θ} − d + 1)^{−1/θ}` | **lower-tail dependence only** — crashes coincide, booms do not |
| **Gumbel** | `exp( −[Σ_j (−log u_j)^θ]^{1/θ} )` | **upper-tail dependence only** — booms coincide, crashes do not |
| **Frank** | `(1/θ)·log[1 + (Π_j exp(−θu_j) − 1)/(exp(−θ) − 1)^{d−1}]` | symmetric, **no tail dependence** |

- `Φ` = standard normal CDF; `R` = correlation matrix; `ν` = degrees of freedom; `θ` = the Archimedean copula parameter

**The Gaussian copula's zero tail dependence is the famous failure mode** — it was standard for financial modelling in the early 2000s and, by construction, says that extreme joint events essentially never happen.

### Step 4 — Estimation

Pairwise maximum likelihood on pseudo-observations:

```
ψ̂_jk = argmax_ψ  Σ_{t=1}^{T} log c( û_{j,t}, û_{k,t}; ψ_jk )
```

- `û_{j,t}` = **pseudo-observations**: each observation converted to its position on [0,1], either by plugging into the fitted marginal model (parametric) or via the empirical CDF (nonparametric)
- `ψ` = the copula's parameters

Both routes are run, as a robustness check on marginal misspecification — which is known to bias copula estimates, particularly in small samples.

### Step 5 — Dependence functionals

Five summary measures are computed from the fitted copulas, with **bootstrapped standard errors**:

- **Spearman's ρ_S** — rank correlation: monotonic association, not restricted to linear
- **Kendall's τ** — rank concordance: the probability that two observations agree in ordering, minus the probability they disagree
- **λ_L (lower tail dependence)** — roughly, *the probability that one asset is extremely low given the other is extremely low*
- **λ_U (upper tail dependence)** — the same at the top
- **δ² (mutual information index)** and **H² (Hellinger correlation coefficient)** — distances between the fitted joint distribution and independence

For the Student-t copula, **λ_L = λ_U by symmetry**, so only one number is reported. For the Clayton copula, **λ_U = 0 by construction**.

### Step 6 — Dynamic copulas

Time-varying copula parameters were fitted using the **Dynamic Copula Toolbox 3.0**, but the static version was preferred by BIC in every case, so those results are omitted.

---

## Data

- **Four assets**, daily prices:
  - **BZ** — Brent crude (North Sea; the benchmark OPEC crude is priced against)
  - **CL** — WTI crude (Cushing, Oklahoma; the North American benchmark)
  - **RB** — Reformulated Gasoline Blendstock for Oxygen Blending (a refined derivative of an OPEC-controlled product)
  - **NG** — Natural gas (chosen deliberately as an energy asset that **should not** be influenced by OPEC — effectively a control)
- **Source:** https://www.backtestmarket.com. All dates cross-matched so the series are synchronised.
- **Period:** **January 2001 – September 2019**, **4,608 observations**.
- **OPEC announcements:** from https://www.opec.org/opec_web/en/press_room/28.htm, coded as a **dummy variable** equal to 1 on any announcement day changing production, regardless of direction, and 0 otherwise.
- **Split:** **January 2010** (start of the 37th quarter), identified by t-tests on the mean number of announcements per quarter.
- **Context:** OPEC has thirteen members (Iran, Iraq, Kuwait, Saudi Arabia, Venezuela, Algeria, Angola, Congo, Equatorial Guinea, Gabon, Libya, Nigeria, UAE), holds ordinary meetings twice a year, and can call extraordinary meetings. Crude fell from **USD 133.88 in June 2008 to USD 39.09 in February 2009**; natural gas from **USD 12.69 to USD 4.52** over the same span.
- **Software:** the **Dynamic Copula Toolbox 3.0** is named (a MATLAB toolbox); nothing else is stated.

---

## Results

**Descriptive statistics of log returns (Table 1):**

| Asset | Mean | SD | Max | Min | Skewness | Kurtosis |
|---|---|---|---|---|---|---|
| BZ (Brent) | 2.068e−04 | 0.021 | 0.136 | −0.134 | −0.080 | 6.395 |
| CL (WTI) | 1.668e−04 | 0.023 | 0.157 | −0.165 | −0.131 | 7.123 |
| NG (Nat gas) | −2.598e−04 | 0.033 | 0.324 | −0.325 | 0.090 | 10.464 |
| RB (Gasoline) | 1.596e−04 | 0.025 | 0.249 | −0.150 | 0.116 | 8.404 |

Both crudes are negatively skewed (large falls more common than large rises); all four are strongly leptokurtic.

**Sample rank correlations over the whole period (Tables 2 and 3):**

| Kendall's τ | BZ | CL | NG | | Spearman's ρ | BZ | CL | NG |
|---|---|---|---|---|---|---|---|---|
| CL | 0.753 | | | | CL | 0.902 | | |
| NG | 0.164 | 0.161 | | | NG | 0.242 | 0.237 | |
| RB | 0.632 | 0.596 | 0.150 | | RB | 0.811 | 0.777 | 0.221 |

**Four-dimensional copula selection (Table 6, BIC, lower is better):**

| Copula | Period 1 | Period 2 |
|---|---|---|
| Gaussian | −3800.966 | −2611.677 |
| **Student-t** | **−4571.084** | **−7391.888** |
| skew-t | −2918.942 | −4345.774 |
| Clayton | −3132.900 | −2469.057 |
| Frank | −3450.927 | −2306.257 |
| Gumbel | −3439.927 | −2209.688 |

**Student-t wins in both periods.** Degrees of freedom fall slightly, 5.427 → 5.139.

**Correlation matrix R of the fitted t-copula (Table 7):**

| Period 1 | BZ | CL | NG | RB | | Period 2 | BZ | CL | NG | RB |
|---|---|---|---|---|---|---|---|---|---|---|
| BZ | 1.000 | 0.945 | 0.313 | 0.806 | | BZ | 1.000 | 0.922 | **0.121** | 0.871 |
| CL | | 1.000 | 0.312 | 0.808 | | CL | | 1.000 | **0.125** | 0.811 |
| NG | | | 1.000 | 0.290 | | NG | | | 1.000 | **0.110** |

**Pairwise copula selection:** Student-t is best for most pairs in Period 1. In Period 2, Student-t remains best for pairs **not** involving natural gas, while **Clayton** becomes best for pairs involving natural gas — implying **no upper tail dependence** for those pairs.

**Dependence functionals (Table 11, standard errors in brackets) — the headline table:**

| Pair | ρ_S | τ | λ_L | λ_U | δ² | H² |
|---|---|---|---|---|---|---|
| **Period 1** | | | | | | |
| BZ−CL | 0.926 (0.001) | 0.793 (0.008) | 0.697 (0.004) | 0.697 | 0.889 (0.001) | 0.923 |
| BZ−NG | 0.3430 (0.005) | 0.2343 (0.026) | 0.0379 (0.042) | 0.0379 | 0.174 (0.002) | 0.351 |
| BZ−RB | 0.8163 (0.001) | 0.6332 (0.010) | 0.5716 (0.025) | 0.5716 | 0.701 (0.005) | 0.809 |
| CL−NG | 0.3316 (0.001) | 0.2263 (0.027) | 0.0375 (0.037) | 0.0375 | 0.186 (0.010) | 0.382 |
| CL−RB | 0.8145 (0.002) | 0.6350 (0.012) | 0.5959 (0.010) | 0.5959 | 0.712 (0.012) | 0.825 |
| NG−RB | 0.3187 (0.002) | 0.2172 (0.027) | 0.0368 (0.042) | 0.0368 | 0.157 (0.016) | 0.362 |
| **Period 2** | | | | | | |
| BZ−CL | 0.8703 (0.013) | 0.7055 (0.015) | 0.4329 (0.162) | 0.4329 | 0.838 (0.016) | 0.890 |
| BZ−NG | 0.1178 (0.001) | 0.0786 (0.014) | 0.0172 (0.022) | **0.0000** | 0.080 | 0.135 |
| BZ−RB | 0.8124 (0.001) | 0.6354 (0.013) | **0.6054** (0.010) | 0.6054 | 0.741 | 0.818 |
| CL−NG | 0.1317 (0.001) | 0.0880 (0.013) | 0.0275 (0.022) | **0.0000** | 0.065 (0.024) | 0.147 |
| CL−RB | 0.7340 (0.000) | 0.5531 (0.013) | 0.5226 (0.020) | 0.5226 | 0.630 (0.002) | 0.760 |
| NG−RB | 0.1015 (0.000) | 0.0676 (0.019) | 0.0084 (0.008) | **0.0000** | 0.065 (0.009) | 0.075 |

**What this shows:**

- **Monotonic dependence (ρ_S, τ) falls for every pair.** The crude–natural gas pairs collapse from ~0.33 to ~0.12.
- **Tail dependence falls for every pair except Brent–gasoline**, which rises slightly from 0.5716 to 0.6054.
- Even where dependence is weak, every functional remains **significantly different from zero**, so independence is rejected throughout.
- Mutual information and Hellinger correlation fall between periods (again excepting Brent–gasoline).
- **Note the standard error on BZ−CL tail dependence in Period 2: 0.162 on an estimate of 0.4329.** That is a very imprecise estimate, and the apparent fall from 0.697 is within roughly 1.6 standard errors.

**Conclusion:** dependence — overall and in the tails — is higher in the stressed period of frequent extraordinary OPEC meetings and lower in the calm period of regular meetings. The risk-management implication the authors draw: **in periods of stress, joint losses across crude oil markets are more likely.**

---

## Limitations

**Acknowledged by the authors:**

- **No causal claim** is made between OPEC meeting regularity and dependence strength. Meeting regularity is a marker of the stressed/calm regime, not an identified cause.
- **BIC values across marginal models are similar**, so "data are not strongly supporting the selected models against the others" — hence the parametric/nonparametric robustness check.
- Misspecified marginals are known to bias copula estimation (increasing bias and MSE), though the effect shrinks with sample length.
- Multivariate dependence functionals are "problematic" because several competing definitions exist, which is why the analysis retreats to bivariate copulas for the main results.

**Additional ones worth noting:**

1. **The two periods are unequal and confounded.** Period 1 runs 2001–2009 and Period 2 2010–2019. The split is labelled as OPEC meeting regularity, but it also separates *pre-crisis plus crisis* from *post-crisis*, and it separates *before* from *after* the US shale boom — which is precisely the structural shift that decoupled WTI from Brent and, more importantly here, **decoupled US natural gas from oil**. The natural gas result is at least as plausibly a shale-gas story as an OPEC story.
2. **A single changepoint, chosen by sequential quarterly t-tests**, with no correction for multiple testing across the ~37 comparisons made, and no formal structural-break test on the price data itself.
3. **The OPEC announcement dummy discards direction.** Production increases and cuts are treated identically, explicitly to follow a prior paper. That throws away most of the economic content of an announcement.
4. **The dummy is never actually used in a model.** It is used only to locate the changepoint. So the paper's title — OPEC's "changing influence" — is supported by a subsample comparison, not by any model in which OPEC activity enters as a variable.
5. **Some estimates are very imprecise** (the BZ−CL λ estimate above), and the paper's narrative of uniform decline does not engage with that.
6. **Dependence is estimated pairwise**, so the four-asset structure is only summarised by one t-copula correlation matrix; higher-order dependence is not modelled.
7. **The data source is a commercial backtesting website** rather than an exchange or standard vendor, with no description of contract roll conventions for what are futures series.
8. **No structural break testing on the returns themselves**, and no consideration that GARCH parameters estimated across a changepoint may be unstable.
9. **Table 10 is referenced in the text but its caption in the PDF reads "chosen according to table —add table—"** — an unfinished draft artifact.

---

## Math difficulty

**Hard** — mostly because copulas require a genuinely new way of thinking rather than because any single formula is difficult.

| Concept | Effort |
|---|---|
| Log returns, skewness, kurtosis | easy |
| Ljung-Box, Engle ARCH test | easy |
| **GARCH(p,q)** | **medium** — worth learning properly |
| Student-t and skew-t innovations, degrees of freedom as a tail parameter | medium |
| Data augmentation representation of the t-distribution | medium-hard |
| Hill's estimator, extreme value tails | medium-hard |
| **Copulas and Sklar's theorem** | **medium conceptually, hard to use well** — the central idea is elegant and learnable in an afternoon |
| Gaussian / Student-t / skew-t / Archimedean (Clayton, Gumbel, Frank) copulas | medium |
| **Tail dependence coefficients λ_L, λ_U** | **medium — and genuinely worth knowing for risk work** |
| Spearman's ρ, Kendall's τ | easy |
| Mutual information, Hellinger distance | medium-hard |
| Pseudo-observations, two-stage (IFM) estimation | medium |
| BIC model selection | easy |
| Bootstrap standard errors | medium |

Concepts to learn from scratch: copulas, Sklar's theorem, tail dependence, and the Archimedean family.

---

## Replicability

**Most of it, yes — about a week — although the exact data source is awkward.**

**Easy:**

- **Brent and WTI** are free (FRED `DCOILBRENTEU`, `DCOILWTICO`); **gasoline (RB)** and **natural gas (NG)** front-month futures are available from EIA and from Yahoo Finance (`RB=F`, `NG=F`).
- **GARCH with Student-t and skew-t innovations:** the `arch` package (Kevin Sheppard) supports `dist='t'` and `dist='skewt'` directly, with BIC available from the results object. Model selection over p, q is a loop.
- **Copulas in Python:** `copulas` (Sdv-dev), `copulae`, and `statsmodels.distributions.copula` all provide Gaussian, Student-t, Clayton, Gumbel and Frank copulas with fitting and log-likelihood. R's `copula` and `VineCopula` packages are more complete if R is acceptable.
- **Spearman's ρ, Kendall's τ:** `scipy.stats`.
- **Pseudo-observations:** `rankdata(x)/(n+1)` — one line.
- **Bootstrap standard errors:** straightforward resampling.

**Hard:**

- **The exact data source (backtestmarket.com)** is a commercial backtesting site; matching their series precisely is unlikely.
- **skew-t copulas** are not well supported in Python; R's `sn` and `copula` packages handle them better.
- The **Dynamic Copula Toolbox 3.0** is MATLAB.
- **Tail dependence coefficients** need to be computed from the fitted copula parameters using the closed-form expressions (for t: a function of ρ and ν; for Clayton: 2^{−1/θ}); these are not always exposed by packages and may need coding from the formulas.

**What to simplify:**

1. Drop the skew-t copula; use Gaussian, t, Clayton, Gumbel and Frank. The paper's own results show skew-t was never selected in the pairwise analysis anyway.
2. Use nonparametric (empirical CDF) marginals for the copula stage — the paper shows this gives the same model selection.
3. Compute λ_L and λ_U from the closed-form expressions rather than by simulation.

---

## Relevance to this thesis

**Medium — it is not the thesis's method and not its question, but it is directly relevant to the risk chapter, and it gives a good answer to a predictable challenge.**

- **It is already in the bibliography's lineage.** The proposal's §14 lists **Reboredo, J.C. (2011), "Copula approach", *Energy Economics*** under "Partial integration, nonlinearity". This paper is a modern instance of that same strand, and it is a better-documented one.
- **It gives the answer to "why not copulas?"** The thesis tests whether a *cointegrating relationship* survived a shock. Copulas measure **dependence between returns**, not a long-run relationship between **levels**. The **"common-shock trap"** warning applies with full force here: the war raised all oil prices together, so return dependence would very likely *rise* through the crisis and point the wrong way. **A copula analysis of the event would probably show dependence increasing — and would say nothing at all about fragmentation.** This can be stated cleanly, with a citation, alongside the correlation argument in the methodology chapter.
- **The tail dependence concept is a real addition to the risk chapter.** The risk chapter covers minimum-variance hedge ratios, hedge effectiveness, and VaR/ES with Kupiec and Christoffersen backtests. **Tail dependence between the hedging instrument (Brent) and the hedged exposure (an Asian benchmark) is the precise quantity that determines whether a cross-hedge fails when it matters most.** If the finding is that Brent–Asian basis risk exploded after March 2026, the mechanism is plausibly a fall in tail dependence — the hedge stopped co-moving exactly in the extreme states. Computing λ_L for the Brent–Shanghai pair before and after March 2026 would make the risk chapter more sophisticated than a variance-reduction table; it is an optional enhancement, not a core deliverable.
- **This connects to the Yang & Zhou (2020) finding in the folder**, which used AG-DCC to show that negative shocks make Shanghai co-move *more* strongly with WTI and Brent. That is asymmetric tail dependence measured a different way. Two independent methods pointing at the same phenomenon is worth a paragraph.
- **The paper is also a template for how to compare two regimes rigorously**: derive the split date from data rather than assuming it, fit the same model family to both subsamples, report the same functionals with bootstrapped standard errors, and check robustness to specification choices. The thesis does the analogue of this with Johansen and VECM, and the reporting discipline transfers directly.
- **Cautionary parallel:** this paper's split date coincides with a second major structural event (the shale boom) that plausibly explains its headline result. **The thesis split date, March 2026, also coincides with other things** — the Platts Dubai methodology changes the proposal's §8 documents, and ongoing post-COVID and post-Ukraine adjustments. Separating market fragmentation from benchmark-construction change is a concern of the thesis; this paper is an example of what happens when that separation is not attempted.

---

## Glossary

- **Copula** — a function that captures the dependence structure of several variables, separately from their individual distributions. Formally, a joint distribution on [0,1]^d with uniform marginals.
- **Sklar's theorem** — every joint distribution can be written as a copula applied to its marginal distributions, uniquely so when the marginals are continuous.
- **Marginal distribution** — the distribution of one variable on its own, ignoring the others.
- **Pseudo-observations** — data converted to [0,1] by its rank or by its fitted CDF, so the marginals are removed and only dependence remains.
- **Tail dependence (λ_L, λ_U)** — the probability that one variable is extreme given the other is extreme, in the lower (L) or upper (U) tail. **Zero tail dependence means extremes occur independently, however high the ordinary correlation.**
- **Gaussian copula** — symmetric dependence with **zero tail dependence**; famously understates the probability of joint extremes.
- **Student-t copula** — symmetric dependence with **non-zero tail dependence at both ends**; λ_L = λ_U.
- **Archimedean copulas** — a family (Clayton, Gumbel, Frank) generated from a single function, each with a distinctive tail shape.
- **Clayton copula** — lower-tail dependence only: crashes coincide, booms do not.
- **Gumbel copula** — upper-tail dependence only: booms coincide, crashes do not.
- **Frank copula** — symmetric, no tail dependence.
- **Skew-t** — a t-distribution allowing asymmetry.
- **GARCH(p, q)** — a model of time-varying volatility: today's variance depends on p past squared returns and q past variances.
- **ARCH effects** — autocorrelation in squared returns; the statistical signature of volatility clustering.
- **Volatility clustering** — calm periods follow calm; turbulent follow turbulent.
- **Innovation** — the random shock term in a model.
- **Degrees of freedom (ν)** — in a t-distribution, the parameter controlling tail thickness. Low ν = fat tails.
- **Leptokurtic** — having fatter tails than a normal distribution; extreme values more likely.
- **Skewness** — asymmetry of a distribution. Negative skew = large falls more common than large rises.
- **Kurtosis** — tail heaviness. A normal distribution has kurtosis 3 (excess kurtosis 0).
- **Hill's estimator** — a nonparametric estimate of how heavy a distribution's tail is, computed from the largest observations.
- **Curse of dimensionality** — the explosion in the number of parameters as the number of variables grows; the reason multivariate GARCH becomes unusable.
- **Spearman's ρ** — rank correlation; measures monotonic association without assuming linearity.
- **Kendall's τ** — rank concordance; the probability two observations agree in ordering minus the probability they disagree.
- **Mutual information** — an information-theoretic measure of how far a joint distribution is from independence.
- **Hellinger distance / correlation** — another distance between distributions, here used to measure departure from independence.
- **BIC (Bayesian Information Criterion)** — a model-selection score penalising parameter count; lower is better.
- **Engle's ARCH test** — tests whether volatility clustering is present.
- **Ljung-Box Q test** — tests for autocorrelation up to a given lag.
- **Bootstrapping** — resampling the data to estimate the uncertainty of a statistic.
- **Dynamic copula** — a copula whose parameters change over time.
- **Changepoint** — the date at which a series' statistical behaviour shifts.
- **OPEC extraordinary meeting** — an unscheduled meeting, typically called to adjust production quotas in response to market stress, as opposed to the two regular annual conferences.
