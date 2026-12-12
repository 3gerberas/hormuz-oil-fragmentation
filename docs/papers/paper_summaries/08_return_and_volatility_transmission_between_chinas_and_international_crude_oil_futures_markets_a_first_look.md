# Return and Volatility Transmission between China's and International Crude Oil Futures Markets: A First Look

> The file name uses a typographic apostrophe in "China's"; this file uses a plain one so the name is safe to type and script against.

---

## Citation

- **Title:** Return and Volatility Transmission between China's and International Crude Oil Futures Markets: A First Look
- **Authors:**
  - **Jian Yang** — J.P. Morgan Endowed Chair & Research Director, J.P. Morgan Center for Commodities, University of Colorado Denver, USA
  - **Yinggang Zhou** — Senior Research Fellow of IMI; Professor of Finance & Associate Director, Center for Macroeconomic Research and Department of Finance, School of Economics, and Wang Yanan Institute for Studies in Economics (WISE), Xiamen University, China (corresponding author)
- **Year:** 2020
- **Source:** This PDF is **IMI Working Paper No. 2003 [EN]** (International Monetary Institute, Renmin University of China). The title page states **"Journal of Futures Markets (the final version)"**. The published version is **Yang, J. & Zhou, Y. (2020), *Journal of Futures Markets* 40(6), 860–884** — which is how the proposal lists it, and how FFR cite it.
- **Funding:** National Natural Science Foundation of China (71571106, 71871195, 71988101), Humanities and Social Sciences grant of the Chinese Ministry of Education (18YJA790121), Mindu Educational Fund.
- **Keywords:** oil futures, cointegration, conditional correlation, asymmetry. **JEL:** G12, G15, E44.

---

## Plain-language summary

China launched its yuan-denominated crude oil futures contract on the Shanghai INE on 26 March 2018, aiming to create an Asian benchmark for medium sour crude. This paper looks at the contract's **first three months** to ask whether it is genuinely connected to the world oil market or standing apart from it. Instead of daily closing prices, the authors use **5-minute intraday data**, which matters because INE trades in three sessions including a night session that overlaps with New York and London hours. They find the four futures markets — WTI, Brent, INE and Oman — are cointegrated, meaning they share a long-run relationship. When that relationship is disturbed, **it is INE and Oman that move back, not WTI or Brent**: the big two lead. But the split by session is the interesting part. During INE's **overnight** session, when US and UK news is flowing, INE absorbs information from WTI and Brent and correlations with them run near 79%. During INE's **daytime** session, when Chinese news is released, the relationship reverses — INE returns predict WTI and Brent returns, and INE does not adjust to disequilibrium. The authors also find INE's volatility rises more after bad news than the Western benchmarks' does, and that INE — three months old — was already more tightly linked to the world market than Oman's contract, which had been running for over a decade.

---

## Research question

**Is the newly launched Chinese INE crude oil futures contract integrated with the international crude oil futures markets, in returns and in volatility — and how does that compare with the Oman contract, its Asian competitor?**

Why it matters:

- China became the world's largest crude importer in 2017, but Asia had no leading crude futures market. Earlier attempts in Singapore, Japan, India and Dubai were discontinued or thinly traded; only the Dubai Mercantile Exchange's Oman contract survived, and even that lacks liquidity.
- INE's underlying is a basket of **medium and heavy sour** crudes from the Middle East and China — close to Oman's underlying, and unlike the light sweet crude behind WTI and Brent. So INE competes directly with Oman for the Asian benchmark role.
- The law of one price for a commodity traded across countries is, following Protopapadakis & Stoll (1983), best examined "in its purest form" using **futures** prices. The "one great pool" literature has almost always used **cash** market data — so this is a futures-based contribution to that debate.
- Policy angle: the contract also serves China's ambition to move more global trade into yuan.

---

## Key points

1. **First evidence of cointegration among WTI, Brent, INE and Oman futures.** One cointegrating vector in each three-series system tested, with no series excluded from the vector.
2. **INE and Oman adjust; WTI and Brent do not.** The error correction term is significant for China's futures returns and not for the two global benchmarks — so the big two are weakly exogenous and lead in the long run.
3. **⚠ But the direction depends on the trading session.** During INE **daytime** trading, INE's reaction to disequilibrium is **not** significant, and **lagged INE returns predict WTI and Brent returns**. During INE **overnight** trading, the whole-sample pattern reappears.
4. **The proposed explanation is information production.** Chinese macroeconomic news arrives during INE daytime; US and UK news during INE overnight. Whichever economy is producing news that day is the one whose market leads.
5. **Asymmetric volatility, stronger in China.** All returns show volatility rising more after negative shocks; the asymmetry coefficient is **largest for INE**.
6. **Asymmetric correlations.** Negative shocks make INE and Oman co-move *more* strongly with WTI and Brent — a downside-risk finding, since diversification fails exactly when you need it.
7. **INE beat Oman comprehensively.** Three months old, INE was already better integrated with the world market than a contract over ten years its senior.
8. **INE trading volume is highly concentrated and speculative**: 99.9% of volume in the first nearby contract, and open interest only 15.7% of volume.
9. **Correlations are much higher overnight than in the daytime** — 78.8% vs 67.2% against WTI, 78.1% vs 63.6% against Brent.

---

## Methods, step by step

### Step 1 — Cointegration testing

Johansen's (1991) procedure, with the **lag order chosen by AIC**, running both the **trace** and the **λ-max** tests, and using **Johansen's (1992) sequential procedure** to decide whether a linear trend belongs in the model. Hypotheses are tested in the order H₀(0)*, H₀(0), H₁(1)*, H₁(1), …, where the starred versions are the restricted (no linear trend) cases; testing stops at the first non-rejection.

**Result: one cointegrating vector** in each of the three-series systems (WTI–Brent–INE; WTI–Brent–Oman; Brent–INE–Oman), with no market excluded from the vector.

### Step 2 — The VECM

```
ΔX_t = α·β'·X_{t−1} + Σ_{i=1}^{k−1} Γ_i·ΔX_{t−i} + μ + ε_t ,    ε_t ~ N(0, H_t)
```

- `X_t` = n×1 vector of log futures prices
- `β'·X_{t−1}` = **the one-period-lagged deviation from long-run equilibrium** — the error correction term
- `α` = n×1 vector measuring **how strongly each market responds** to that deviation. This is the paper's central quantity.
- `Γ_i` = short-run dynamics; `μ` = intercept; `ε_t` = innovations
- `H_t` = the **conditional variance-covariance matrix** — which, unlike in a standard VECM, is modelled explicitly rather than assumed constant

### Step 3 — Modelling the time-varying covariance: AG-DCC-GJR-GARCH

The covariance matrix is decomposed as:

```
H_t = D_t · R_t · D_t
```

- `D_t = diag(h_it^{1/2})` — a diagonal matrix of each series' conditional standard deviation
- `R_t` — the matrix of **conditional correlations**, which is allowed to change over time

Each variance follows a **GJR-GARCH(1,1)** process (Glosten, Jagannathan & Runkle 1993):

```
h_it = ω_i + a_i·ε²_{i,t−1} + b_i·h_{i,t−1} + γ_i·{min(ε_{i,t−1}, 0)}²
```

- `h_it` = today's conditional variance for market i
- `ω_i` = a constant floor
- `a_i` = reaction to yesterday's squared shock ("news")
- `b_i` = carry-over of yesterday's variance ("persistence"). **a + b close to 1 means volatility is very persistent.**
- **`γ_i` = the asymmetry term.** The `min(ε, 0)²` construction means this term is zero after a positive shock and positive after a negative one, so `γ_i > 0` says **bad news raises volatility more than good news of the same size** — the leverage effect.

Conditional correlations come from:

```
ρ_ij,t = q_ij,t / √(q_ii,t · q_jj,t)
```

which is just the standard correlation formula applied to the model's time-varying covariance terms `q`.

**AG-DCC** (Asymmetric Generalised Dynamic Conditional Correlation; Cappiello, Engle & Sheppard 2006) extends Engle's DCC by letting the *correlations themselves* respond asymmetrically to negative shocks — not just the variances.

### Step 4 — A second volatility model: VECM-GARCH-BEKK

The BEKK model (Engle & Kroner 1995) parameterises the whole covariance matrix directly, which makes **cross-market spillovers** explicit through off-diagonal coefficients:

- **`a_ij`** = the effect of a *return shock* in market j on the *volatility* of market i ("information spillover")
- **`b_ij`** = the effect of market j's *past volatility* on market i's volatility ("volatility persistence spillover")

Reading the significance pattern of these off-diagonals is how the paper establishes the direction of volatility transmission.

### Step 5 — Session splitting

The sample is split into **INE daytime** and **INE overnight** subsamples and every analysis is repeated, because the two sessions differ in which economy's news is being released and in who is trading.

### Step 6 — Robustness and extension

- Repeat the full analysis with the Oman contract in place of, or alongside, INE.
- Extend the sample to **11 July – 21 August 2018**, just before the first physical delivery in September 2018.
- A note on estimation: including **all four** markets in one model "often presented estimation difficulty related to a lack of convergence", so the analysis is run on three-series systems.

---

## Data

- **Frequency:** **5-minute intraday** prices — the paper's main data contribution.
- **Source:** **Bloomberg**.
- **Contracts:** nearby (front-month) futures for **WTI, Brent, INE and Oman** (Dubai Mercantile Exchange).
- **Baseline sample:** **26 March – 26 June 2018** — the contract's first three months.
- **Observations:** **6,075** matched 5-minute observations for WTI/Brent/INE; only **3,744** when Oman is added, because of limited Oman data. Subsamples: 2,520 daytime, 3,556 overnight (Oman: 614 daytime, 3,130 overnight).
- **Extended sample:** **11 July – 21 August 2018.** The gap 27 June – 10 July exists because **Bloomberg only retains high-frequency data for several months** and it had already expired when the authors updated in 2019; data after 21 August is thin because of the approaching delivery month.
- **Trading hours:**
  - **INE:** 09:00–11:30, 13:30–15:00, and 21:00–02:00 next day (Beijing time)
  - **WTI:** 18:00–17:00 next day (New York time), 23 hours
  - **Brent:** 01:00–23:00 (London time)
- **Returns:** first differences of log prices, in percent.
- **Software:** not stated.

---

## Results

**Summary statistics (Table 1, 5-minute returns in %):**

| Sample | Series | N | Mean | Std | Skew | Excess kurtosis |
|---|---|---|---|---|---|---|
| Whole | WTI | 6075 | 0.002 | 0.116 | −0.748 | 22.413 |
| Whole | Brent | 6075 | 0.002 | 0.112 | −0.773 | 24.851 |
| Whole | **INE** | 6075 | 0.001 | **0.128** | **−1.645** | 21.901 |
| Daytime | WTI | 2520 | −0.000 | 0.058 | −0.278 | 17.961 |
| Daytime | Brent | 2520 | 0.000 | 0.062 | 0.521 | 12.970 |
| Daytime | **INE** | 2520 | 0.001 | **0.105** | −0.733 | 17.840 |
| Overnight | WTI | 3556 | 0.003 | 0.143 | −0.684 | 15.208 |
| Overnight | Brent | 3556 | 0.003 | 0.137 | −0.784 | 17.982 |
| Overnight | INE | 3556 | 0.001 | 0.142 | −1.123 | 20.596 |
| Whole | **Oman** | 3744 | 0.002 | **0.151** | **−5.580** | **153.695** |

All returns are heavily fat-tailed; INE is the most negatively skewed of the three main contracts, and Oman is extreme on every dimension. Squared returns are strongly autocorrelated everywhere — clear ARCH effects.

**Raw correlations (Table 1, Panel C):**

| Pair | Whole | INE daytime | INE overnight |
|---|---|---|---|
| WTI–Brent | 0.859 | 0.836 | 0.860 |
| WTI–INE | 0.780 | 0.664 | 0.793 |
| Brent–INE | 0.788 | 0.637 | 0.802 |
| WTI–Oman | −0.002 | 0.021 | −0.003 |
| Brent–Oman | −0.007 | 0.032 | −0.009 |
| INE–Oman | 0.048 | 0.022 | 0.050 |

**Oman's correlations with everything are essentially zero** — the striking negative result of the paper.

**Trading activity (Table 1, Panel D), nearby contracts:**

| | WTI | Brent | INE | Oman |
|---|---|---|---|---|
| Mean volume | 622,613 | 281,995 | 148,339 | 2,913 |
| Mean open interest | 368,143 | 391,656 | 23,301 | 11,987 |

INE was the **third largest crude futures market by volume**, with 99.9% of volume and 99.7% of open interest in the first nearby contract. Open interest is only ~15.7% of volume, which the authors read as **mainly speculative trading**.

**Error correction (Table 3, Panel A):**

- **Whole sample:** the error correction term is **significant for INE, not for WTI or Brent**. WTI returns are unpredictable from any lag; Brent is predicted by its own lag and lagged WTI; INE is predicted by lagged Brent.
- **Overnight:** same pattern as the whole sample.
- **Daytime:** **INE's error correction is not significant at 5%**, INE's own return predictability disappears, and **lagged INE returns strongly predict WTI and Brent returns**.

**GARCH results (Table 3, Panel B):** `a + b` close to unity everywhere — highly persistent volatility. **All series show asymmetric volatility (γ > 0), with INE's asymmetry the largest.** During the daytime subsample, WTI's `b` and `γ` become insignificant while INE's asymmetry is even stronger; the pattern reverses overnight.

**Conditional correlations (Table 5, Panel B, AG-DCC means):**

| Pair | Whole | Daytime | Overnight |
|---|---|---|---|
| WTI–Brent | 0.851 | 0.849 | 0.850 |
| WTI–INE | 0.728 | 0.672 | 0.788 |
| Brent–INE | 0.707 | 0.636 | 0.781 |

Ranges over the three-month sample are wide: WTI–Brent 22.8% to 96.9%; WTI–INE 22.4% to 95.9%; Brent–INE 32.0% to 97.4%. All conditional correlations are highly persistent by Ljung-Box tests.

**Conditional volatilities (Table 5, Panel A):** INE has the highest mean conditional volatility in the full sample (0.125 vs 0.114 WTI, 0.108 Brent) and is dramatically higher in the daytime session (0.101 vs 0.057 and 0.058).

**Volatility transmission (Table 6, BEKK):**

- Two-way shock and volatility transmission **between WTI and Brent** (a₁₂, a₂₁, b₁₂, b₂₁ all significant).
- **a₁₃ and a₂₃ significant, but not the reverse** — one-way dependence of INE's volatility on past return shocks from WTI and Brent. Same for b₁₃ and b₂₃.
- b₃₁ is also significant, so there is two-way persistent volatility transmission between WTI and INE.

**Extended sample (Tables 9–10):** cointegration still holds with one vector. INE and Oman react to disequilibrium while WTI and Brent do not — **except** in the Brent–INE–Oman system, where **Brent** is the adjusting market. In BEKK, two-way information spillover between WTI and INE appears, plus **new evidence of spillover from INE to Brent** (a₃₂, b₃₂ significant). Oman shows **neither** information spillover nor volatility transmission with the two majors. Average conditional correlations for INE remain far above Oman's (Oman's run around 4.5–6.5%).

**Conclusion:** the markets are cointegrated despite large quality differences in the underlying crude; INE and Oman adjust while WTI and Brent lead; and INE, at three months old, was already better integrated with the world market than Oman after more than ten years. The authors read this as "an indication of initial success of China's crude oil futures market toward becoming a regional benchmark first and eventually a global benchmark", while noting that international linkage is **necessary but not sufficient** for benchmark status.

---

## Limitations

**Acknowledged by the authors:**

- The baseline sample is **three months** of a contract in its infancy.
- Models with **all four markets at once often failed to converge**, forcing three-series systems.
- A **data gap (27 June – 10 July 2018)** exists because Bloomberg's high-frequency history had expired before the update.
- Oman data is limited, especially during INE daytime (only 614 observations).
- Cash-futures price discovery is left for future research because only daily cash data is public and the contract had only three months of history.
- The institutional-versus-individual trading explanation is explicitly a **conjecture** requiring trade-by-trade data to test.
- International linkage is necessary but not sufficient for benchmark status.

**Additional ones worth noting:**

1. **Three months of a brand-new contract is a very thin basis for cointegration inference**, whatever the number of intraday observations. Cointegration is a statement about long-run relationships; 6,075 five-minute observations spanning 92 calendar days give a lot of data about high-frequency co-movement and very little about long-run equilibrium. **High-frequency observation count is not the same as long-run information.** Johansen critical values assume asymptotics in *time span*, not in sampling frequency.
2. **The contract's first three months are its least representative.** Volume grew tenfold over that period; open interest was 15.7% of volume; and the authors themselves say trading was mainly speculative. Everything estimated here describes a market that no longer exists in that form.
3. **No structural break testing**, despite a sample that is by construction a structural novelty.
4. **Overlapping-hours matching is non-trivial and under-described.** Three exchanges in three time zones with different session boundaries, plus holidays, require decisions about alignment that are not fully specified.
5. **Session splitting creates a mechanical difference in information content.** The overnight session has both more observations and higher volatility; comparing coefficient significance across subsamples of different size and different volatility regimes is not straightforward, and no formal test of the *difference* between sessions is reported.
6. **The intraday "INE leads WTI and Brent in daytime" result is about 5-minute predictability**, not economic leadership. At that horizon, microstructure effects — stale quotes, non-synchronous trading, differing tick sizes and liquidity — can generate exactly this pattern. The paper's information-production story is plausible but is not tested against the microstructure alternative.
7. **No transaction costs**, so none of the predictability results is claimed or shown to be tradable.
8. **Oman's near-zero correlations with everything** should perhaps raise a data-quality question rather than only an economic one. A contract that is genuinely priced off Middle East crude cannot plausibly have a −0.007 correlation with Brent at 5-minute frequency unless the price series is mostly stale — 2,913 average contracts of daily volume suggests long stretches with no trades. The paper treats this as a finding about market integration; it may partly be a finding about illiquidity.

---

## Math difficulty

**Hard** — the second hardest paper in the folder after FFR, though for different reasons.

| Concept | Effort |
|---|---|
| Cointegration, Johansen trace and λ-max | medium |
| Johansen's (1992) sequential trend-testing procedure | medium — a procedural detail, easy to follow, fiddly to implement |
| VECM, α and β | medium |
| Log returns, skewness, kurtosis, Ljung-Box | easy |
| **GARCH(1,1)** | **medium** — essential background |
| **GJR-GARCH (asymmetric volatility)** | **medium** — one extra term, big conceptual payoff |
| **Multivariate GARCH (MGARCH)** | **hard** — parameter counts explode, convergence is genuinely difficult (the authors hit this themselves) |
| **DCC and AG-DCC** | **hard** |
| **BEKK** | **hard** — quadratic-form parameterisation, many parameters |
| Intraday data handling, session alignment | medium as mathematics, **hard as data engineering** |

Concepts to learn: the whole conditional-volatility family (GARCH → GJR → MGARCH → DCC/BEKK), plus enough about quasi-maximum-likelihood estimation to understand why these models fail to converge.

**Relation to regime-switching models:** this paper's volatility machinery is a different and complementary toolkit to regime-switching — regime-switching says "the world is in one of k states"; GARCH says "volatility evolves continuously from yesterday's shock".

---

## Replicability

**No. This is the least replicable paper in the folder, and the obstacle is data, not mathematics.**

**Easy:**

- The VECM and cointegration half is standard `statsmodels`.
- Univariate GARCH and GJR-GARCH: the `arch` package (Kevin Sheppard) handles both in a few lines, with good documentation.
- Descriptive statistics, Ljung-Box, correlations: trivial.

**Hard or impossible:**

- **The data cannot be obtained.** 5-minute intraday futures prices for WTI, Brent, INE and Oman come from Bloomberg, and the authors state that **Bloomberg only retains high-frequency data for several months**. The 2018 data is gone from that source. Reconstructing it would require a paid tick-data vendor, and INE intraday history is particularly hard to source outside China.
- **MGARCH estimation is genuinely difficult.** The authors — experienced researchers with institutional support — could not get four-variable models to converge. Python's multivariate GARCH support is thin; `mgarch` is minimal, and serious work is usually done in R (`rmgarch`) or MATLAB (the MFE toolbox). AG-DCC specifically is implemented in `rmgarch` but requires care.
- **Session alignment across three exchanges** at 5-minute frequency, handling holidays and partial sessions, is a substantial data-engineering task even with the data in hand.

**What to simplify:** the honest answer is **do not attempt this one**. The substance without the cost is available as follows:

1. Run the **VECM half at daily frequency** on free data (Brent, WTI from FRED; INE via `akshare`). This loses the session split — which is the paper's main contribution — but it allows testing whether the adjustment pattern (INE adjusts, WTI and Brent do not) holds over a longer sample. **That is directly useful to this thesis.**
2. Add a **univariate GJR-GARCH** on each series to check the asymmetric-volatility claim. This is cheap and needs only the `arch` package.
3. Skip DCC/BEKK entirely, or use a **rolling correlation** as a crude stand-in.

**The thesis already holds that tick data "is not needed and would be a mistake".** This paper is the clearest illustration of why: it is a fine paper, and its data requirements are completely out of reach.

---

## Relevance to this thesis

**High — it is one of the two direct predecessors' key citations, it corroborates the number the headline test depends on, and it is the strongest available justification for one of the design choices.**

- **It is cited by FFR** (as Yang & Zhou 2020) as one of the two papers establishing that Shanghai is cointegrated with Brent and with WTI, which is what licensed FFR's three-series analysis in the first place. The proposal's §14 lists it under "Immediate predecessors".
- **⚠ It corroborates FFR against the Di/Zhang/Farnoosh paper.** There are three findings on Shanghai's adjustment behaviour:

| Study | Data | Finding on Shanghai's α |
|---|---|---|
| **Yang & Zhou (2020)** — this paper | 5-min intraday, Mar–Jun 2018 | **Significant** — INE adjusts, WTI and Brent do not |
| **FFR (v3)** | Weekly, 2018-03 to 2023-06 | **Significant, α = 0.419*** ** |
| **Di, Zhang & Farnoosh (2021)** | Daily, 2018-03 to 2019-12 | **Not significant** — SC weakly exogenous |

  Two of three say Shanghai adjusts. That strengthens the headline test considerably — the FFR number is not an isolated result — and it sharpens the reconciliation task: the odd one out is the nine-variable daily study that forward-fills missing days. **This table belongs in the literature chapter.**
- **⚠ But this paper also adds a warning: the adjustment result may be session-dependent.** In INE daytime trading, Shanghai does *not* adjust and actually leads. The thesis uses daily settlement prices, which are struck at the close of a particular session. **Which session's close is used is therefore not a neutral choice.** If the INE settlement reflects daytime trading while Brent and WTI settlements reflect their own daytime (INE's overnight), the comparison is between prices formed under different information regimes. This is worth a paragraph in the data chapter.
- **It is the strongest available justification for treating Shanghai as the Gulf-exposed contract.** The paper explains that INE's underlying is a basket of medium and heavy **sour** crudes from the Middle East, close to Oman's underlying and unlike light sweet WTI and Brent — which is exactly why INE is described as "a Gulf-crude-in-Asia contract whose supply was directly hit" by the Hormuz closure. This can be cited rather than asserted.
- **It adds the Oman contract.** Dubai is considered as the Gulf marker, with a fallback to N = 3 if Dubai is unobtainable. This paper shows the DME Oman contract is an alternative Gulf marker — but also that it was essentially uncorrelated with everything at intraday frequency because it barely trades. **That is useful: it allows excluding Oman with a citation rather than by omission**, and it reinforces the preference for Murban futures over illiquid Gulf assessments.
- **Its framing is directly quotable for the introduction**: cointegration among futures markets is a futures-based contribution to the "one great pool" debate, which "is always examined using cash market data but not futures market data (see, e.g., Galay, 2019; Plante and Strickler, 2019)". The thesis uses futures. **That sentence is the justification, pre-written by a JFM paper**, and it names Galay (2019) — the "closest design template" — and Plante & Strickler, the structural-break paper the Gronwald summary also flagged.
- **Methodological option for the risk chapter:** the AG-DCC finding that **negative shocks make INE co-move more strongly with WTI and Brent** is a downside-risk result with direct hedging implications — correlations rise exactly when a hedger needs diversification. If the risk chapter finds hedge effectiveness deteriorating after March 2026, asymmetric correlation is a mechanism that can be pointed to, with a citation.
- **Scope warning:** the MGARCH literature is out of scope. The governing principle is one moving part. This paper is a good illustration of a well-executed project with many moving parts, run by two senior researchers with three national grants, that still hit convergence failures.

---

## Glossary

- **INE (Shanghai International Energy Exchange)** — subsidiary of the Shanghai Futures Exchange; launched China's yuan-denominated crude futures on 26 March 2018.
- **Oman futures** — the Dubai Mercantile Exchange contract, the Middle East benchmark for crude sold to Asia; launched 2007, persistently illiquid.
- **Sour / sweet, heavy / light crude** — high vs low sulphur content, high vs low density. Sour and heavy crude is harder to refine, so it trades at a discount. INE and Oman are medium-to-heavy sour; WTI and Brent are light sweet.
- **Nearby (front-month) contract** — the futures contract closest to delivery; normally the most liquid.
- **Open interest** — the number of contracts outstanding. A low ratio of open interest to volume suggests positions are opened and closed intraday, i.e. speculation rather than hedging.
- **Intraday / high-frequency data** — prices sampled within the trading day; here every 5 minutes.
- **Daytime vs overnight session** — INE's 09:00–15:00 Beijing sessions vs its 21:00–02:00 session, which overlaps with Western trading hours.
- **Law of one price** — identical goods should trade at the same price everywhere, net of transport costs.
- **Cointegration** — non-stationary prices sharing a long-run relationship.
- **Cointegrating vector (β)** — the weights of the stationary combination.
- **Error correction term (β'X_{t−1})** — the measured distance from long-run equilibrium.
- **Adjustment coefficient (α)** — how strongly a market moves back toward equilibrium. **α ≈ 0 means the market leads rather than follows.**
- **Weakly exogenous** — a variable that does not respond to disequilibrium; a price setter.
- **λ-max test** — a Johansen test statistic complementary to the trace test, testing r against exactly r+1 cointegrating vectors.
- **ARCH effects** — autocorrelation in squared returns; the signature of volatility clustering.
- **Volatility clustering** — calm periods follow calm periods, turbulent follow turbulent.
- **GARCH(1,1)** — today's variance depends on yesterday's squared shock and yesterday's variance.
- **GJR-GARCH** — adds a term that activates only after negative shocks, capturing the fact that bad news raises volatility more than good news.
- **Asymmetric volatility / leverage effect** — the tendency for volatility to rise more after price falls than after price rises.
- **MGARCH** — multivariate GARCH: modelling the whole covariance matrix of several series jointly.
- **Conditional correlation** — the correlation between two series estimated as of a given moment, given the information available then; allowed to change over time.
- **DCC (Dynamic Conditional Correlation)** — Engle's model for time-varying correlations.
- **AG-DCC (Asymmetric Generalised DCC)** — Cappiello, Engle & Sheppard's extension in which correlations, not just variances, respond asymmetrically to bad news.
- **BEKK** — a multivariate GARCH parameterisation whose off-diagonal terms directly measure cross-market spillovers.
- **Information spillover (a_ij)** — a return shock in one market raising the volatility of another.
- **Volatility persistence spillover (b_ij)** — one market's past volatility carrying into another's.
- **Price discovery** — the process by which markets incorporate information into prices; the market that "discovers" first is the leader.
- **Ljung-Box Q test** — tests for autocorrelation in a series (or in squared returns, to detect ARCH).
- **Skewness / excess kurtosis** — asymmetry of a return distribution; how much fatter its tails are than a normal distribution's (where excess kurtosis = 0).
