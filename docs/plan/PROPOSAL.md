# Thesis Proposal (revised)

## Did the 2026 Strait of Hormuz closure fragment the world crude oil market?

Testing for structural change in the cointegration and error-correction structure of Brent, WTI and Shanghai INE crude oil futures

Nguyen Dong Truong Duc, Hanoi University of Science and Technology, School of Electrical and Electronic Engineering
Supervisor: Dr. La Tai Anh
Revised proposal, 25 September 2026. Scope: **Tier B**.

> **Supersedes an earlier proposal (9 Sep 2026).** It was written with an incomplete paper set. The research question is unchanged. The design has been tightened by what the 15 paper summaries in `docs/papers/paper_summaries/` showed.
>
> **What changed from the previous proposal, in one list:**
> 1. **$N = 3$ (Brent, WTI, Shanghai INE) is now the chosen design, not a fallback.** Dubai has been dropped, and the Platts confound goes with it (§6.2, §8). A Dubai check is kept as an **optional extension for later** (§9.1).
> 2. **There are now two contested baselines, not one:** the cointegrating rank *and* Shanghai's adjustment coefficient $\alpha$ (§4).
> 3. **The threshold model is now compulsory.** It is the formal answer to Weiner's (1993) objection (§7 Stage D, §8).
> 4. **The gap is now backed by a citation:** Liao & Wang (2026). Their power figures justify why $\alpha$ is the formal claim and rank is only descriptive (§3, §4).
> 5. **Fewer break tests.** Only Gregory–Hansen and Bai–Perron remain; CUSUM and SADF are dropped (§9).
> 6. **New data warning: spot vs futures.** The FRED Brent series is a *spot* (Dated) price. In April 2026 Dated Brent traded at a \$35/bbl premium to ICE futures. **Futures are now the primary series** (§6.1).
> 7. **Out of scope and moved to future work:** the Urals/ESPO extension chapter, ★4 (insurance/freight validation) and ★6 (bypass-capacity dose-response).

---

## 1. Positioning

This thesis applies **financial risk methods to an energy economics question.**

- **The literature** supplies the hypothesis, now 40 years old: Adelman's (1984) "one great pool". It also supplies a well-developed econometric toolkit.
- **The 2026 Iran war** supplies an exogenous physical shock that no earlier study could have used.
- **The contribution** is to test whether the cointegrating and error-correction structure itself stayed stable. The existing work models the dynamics of a spread while *assuming* that structure is stable.

The core of the work is cointegration, structural-break and threshold econometrics. The payoff chapter is a risk-management result: what happened to cross-hedge basis risk for an Asian refiner hedging with Brent futures. That chapter is what makes this read as quantitative finance rather than energy economics.

**The governing principle is scope discipline.** **This thesis has one moving part:** a three-series cointegrated system, examined before and after a known shock. Each step is checked on its own before the next one starts. The replication of a published result (§7 Stage A) is the first such check.

**Why the design cannot fail on its result.** The outcome variable is a parameter, not a profit.

- **If adjustment collapses or the rank falls:** that documents fragmentation of the world oil market under the largest supply disruption on record.
- **If the structure holds:** cointegration survived the throttling of the main physical arbitrage channel. That is the more surprising result, and it speaks directly to the Weiner–Adelman dispute.

---

## 2. Research questions

**Primary.** Did the effective closure of the Strait of Hormuz from 2 March 2026 change the long-run equilibrium and error-correction structure linking the Atlantic-basin benchmarks (Brent, WTI) to the Gulf-linked Asian benchmark (Shanghai INE SC)?

It breaks down into four testable sub-questions, listed from the most formal claim to the least:

| # | Question | Status of the claim | Instrument | Pre-war reference value |
|---|---|---|---|---|
| **Q2** | **Adjustment.** Has Shanghai's adjustment coefficient $\alpha$ fallen towards zero? Have Brent and WTI stopped being weakly exogenous, or has the direction of adjustment flipped? | **Formal, falsifiable.** Estimated with a standard error from a short window. | Split-sample VECM; LR tests of weak exogeneity; difference-in-$\alpha$ test | FFR: $\alpha_{SC} = \mathbf{0.419}$\*\*\* (se 0.121) |
| **Q2b** | **Band of inaction.** Did the no-arbitrage band widen, and did the spread develop a partial unit root inside it? | **Formal**, with bootstrap confidence intervals. The answer to Weiner (§8). | Balke–Fomby band-TAR / M-TAR; Fattouh's four-step procedure | Fattouh: futures-traded pairs show **no threshold**; light/heavy pairs show bands of **\$11.70–\$13.30/bbl** |
| **Q1** | **Rank.** Did the cointegrating rank fall, i.e. did the number of common stochastic trends $N - r$ rise? | **Descriptive only.** Johansen asymptotics are unreliable on about 140 post-break observations. | Split-sample Johansen trace test with small-sample correction | FFR: $r = 1$ (two common trends) |
| **Q3** | **Risk.** How much did cross-hedge basis risk rise for an Asian refiner hedging Gulf-linked exposure with Brent futures? | Applied; the quantitative-finance payoff | Minimum-variance hedge ratio, hedge effectiveness, VaR/ES with Kupiec and Christoffersen backtests | Di et al.: HE for Brent/Shengli = **0.109** vs SC/Shengli **0.359** |

**Hypotheses, written down before any post-break estimate is computed:**

The headline test statistic, fixed in advance:

$$
z = \frac{\hat\alpha_{SC}^{\text{pre}} - \hat\alpha_{SC}^{\text{post}}}{\sqrt{\mathrm{se}_{\text{pre}}^{2} + \mathrm{se}_{\text{post}}^{2}}}
$$

- **$H_2$ (Q2):** $\alpha_{SC}^{\text{post}} < \alpha_{SC}^{\text{pre}}$. Use $z$ above, one-sided at 5%, with a bootstrap check. A separate LR test of $H_0: \alpha_{SC}^{\text{post}} = 0$.
- **$H_{2b}$ (Q2b):** $\hat\lambda_{\text{post}} > \hat\lambda_{\text{pre}}$, where $\lambda$ is the threshold in \$/bbl. The claim needs the bootstrap 90% confidence intervals not to overlap. **A point estimate alone does not count as evidence.**
- **$H_1$ (Q1):** $r_{\text{post}} < r_{\text{pre}}$. This is reported descriptively; no inferential claim is made.
- **$H_3$ (Q3):** $HE_{\text{post}} < HE_{\text{pre}}$ for the Brent cross-hedge, and the VaR model estimated on the pre-war sample fails Kupiec coverage after the break.

**Out of scope (future work):** whether Russian grades (Urals, ESPO) absorbed the displaced Gulf supply into Asia. This was the "secondary extension chapter" in the previous proposal.

---

## 3. The gap

Two literatures exist, and neither answers the question.

**The market-integration literature** has asked since 1984 whether world crude prices form a single pool. Contributors include Adelman, Weiner, Rodriguez & Williams, Gülen, Kleit, Fattouh, Plante & Strickler, and Gronwald, Wadud & Dogah. The most recent contributions come before the event. The closest in design is **Plante & Strickler (2021)**, "Closer to one great pool? Evidence from structural breaks in oil price differentials". Obtain it in Sprint 2.

**The 2026 war literature** is already substantial, but it is all macro and asset pricing:

- Kilian, Plante, Richter & Zhou on US inflation
- Gautier, Dauphas & Prat on BGVAR transmission
- Mertzanis on inflation compensation
- Rafi, Ali & Hasan on equity returns
- Mishra on SVAR scenarios

**None of them addresses benchmark integration.** The practitioner account, *Oxford Energy Forum* 149 (May 2026), describes the Brent–Dubai dislocation but does not test it. Aluigi et al. (2026) confirm the stress chronology from option-market data, but they study pricing, not integration.

**The modelling state of the art assumes a stable cointegrating vector.**

- Fanelli, Fontana & Rotondi (FFR, arXiv v3, Feb 2026) acknowledge, citing Caporin, Fontini & Talebbeydokhti (2019) and Lee & Papanicolaou (2016), that the vector has breaks and depends on the window. They then regime-switch the *spread dynamics* while holding $\lambda$ fixed.
- Zanatta (Padova, 2024/25) estimates $\beta$ once and applies it across COVID and the Ukraine shock.
- Neither runs Gregory–Hansen or Bai–Perron on the cointegrating relation.

**The gap is now open in the current econometrics literature.** Liao & Wang (Durham, arXiv, August 2026) develop kernel-weighted tests for smooth change in $\alpha(\delta)$ and $\beta(\delta)$ after a known intervention date. Their application is the 2022 Russia–Ukraine shock. So the instability of the cointegrating structure around a known geopolitical event is an active 2026 question, **but it has not been applied to crude benchmarks, nor to 2026.**

> **Contribution statement.** *Existing work models time-varying spread dynamics under an assumed-stable cointegrating structure. The 2026 Hormuz closure is an exogenous physical shock to the arbitrage channel linking Atlantic and Gulf/Asian crude. It allows a direct test of whether that structure — the adjustment coefficients, the band of inaction and, descriptively, the rank — survived.*

**Original contributions, stated with care:**

- **★1.** The first formal test of benchmark integration around the 2026 disruption. *Caveat: a negative cannot be proved.*
- **★2.** A test of the stability of the error-correction structure itself, rather than modelling the spread under an assumed-stable vector.
- **★5.** A reconciliation of **two** contested pre-war baselines (§4). The $\alpha$ dispute is new to this proposal.
- **Promoted from stretch:** the threshold band estimated pre- and post-shock in \$/bbl, as the formal answer to Weiner's short-run objection.

**Replication, which is necessary but not original:** FFR's $r = 1$ and $\alpha_{SC} = 0.419$, and the 2022 Russia–Ukraine validation case.

---

## 4. The pre-war baseline is contested twice, and that is useful

### 4.1 First dispute: how many pools?

| Study | Series | Sample | Freq | Lag | Rank $r$ | $N - r$ | Reading |
|---|---|---|---|---|---|---|---|
| Rodriguez & Williams (1993) | 4 crudes | 1982–1992 | monthly | — | 3 | 1 | One great pool |
| **Fanelli, Fontana & Rotondi** (arXiv 2309.00875v3, Feb 2026) | Brent, Shanghai, WTI | 2018-03-26 → 2023-06-30 | weekly (273 obs) | VAR(2), SIC | **1** | 2 | Partial fragmentation |
| Zanatta (Padova MSc, 2024/25) | Brent, Shanghai, Dubai, WTI | 2018-03-26 → 2025-03-24 | weekly (358 obs) | VAR(2), SIC | 3 | 1 | One great pool |

$r = N - 1$ is the maximum possible rank for $I(1)$ series. **Two of the three studies report exactly that.** Rodriguez & Williams also say it was their prior expectation. A near-full rank from a trace test is the classic sign of over-rejection. Zanatta's text also claims that ADF, PP and DF-GLS all fail to reject a unit root, yet his DF-GLS p-values (0.0496, 0.0237, 0.0478, 0.0162) all reject at 5%.

### 4.2 Second dispute: does Shanghai adjust at all?

| Study | Data | Finding on Shanghai's $\alpha$ |
|---|---|---|
| **Yang & Zhou (2020)**, *J. Futures Markets* 40(6) | 5-minute intraday, Mar–Jun 2018 | **Significant**: INE adjusts, Brent and WTI do not. *But in INE daytime trading Shanghai leads.* |
| **FFR (2026)** | Weekly, 2018-03 → 2023-06 | **Significant,** $\alpha = 0.419$\*\*\* (se 0.121); Brent 0.059 (0.151) and WTI 0.063 (0.149) not significant |
| **Di, Zhang & Farnoosh (2021)**, *Energy* 223 | Daily, 2018-03 → 2019-12, nine series, forward-filled across markets that trade on different days | **Not significant**: SC is weakly exogenous |

Two of three studies say Shanghai adjusts. **The headline test (Q2) is built on the FFR number, so this dispute has to be settled before the post-break comparison means anything.** There are three possible reasons for the disagreement, and each can be tested directly and cheaply in Sprint 3:

- **frequency:** re-estimate the VECM at daily as well as weekly frequency
- **sample:** re-estimate on the 2018–2019 subsample
- **calendar treatment:** preserved nulls vs forward-fill

That is one afternoon on a pipeline that will already exist, and it is a real contribution in its own right.

### 4.3 A third possibility neither side considers

Fattouh (2008/2010) finds **partial unit roots** in oil differentials: a random walk inside a band, mean reversion outside it. **Brent–Shanghai is a light/heavy pair** in his taxonomy, because INE settles against medium-sour Middle East grades. So both $r = 1$ and $r = 3$ could be artefacts of imposing linearity. The practical consequence: if the post-break Johansen test finds no cointegration on about 140 observations, the honest reading may be **"low power against a non-linear alternative"**, not "the market fragmented". The threshold model (Stage D) is the remedy, and the decision rule in §10 anticipates this case.

### 4.4 Why Q2 carries the formal claim

- **Adjustment coefficients** can be estimated with a standard error from a short window.
- **Johansen trace statistics** rely on asymptotics that about 140 daily or about 30 weekly post-break observations cannot support.
- **Liao & Wang (2026)** report size 0.101 and **power 0.252** for their structural-change test at **$N = 200$** post-intervention observations. This sample is smaller still.

So the rank result is descriptive and the adjustment result is the falsifiable claim. The FFR spread that the replication must reproduce:

$$
S_t = \text{Brent}_t - 0.6982\,\text{Shanghai}_t - 0.3402\,\text{WTI}_t + 0.4322, \qquad \textstyle\sum\beta \approx -0.04
$$

---

## 5. Event chronology

This table is both the set of candidate break dates and a section of Chapter 3. **Every entry needs a primary citation in the final draft**: IEA *Oil Market Report* (March and May 2026), EIA (July 2026), OIES *Oxford Energy Forum* 149, Platts subscriber notes. Aluigi et al. (2026, arXiv 2607.19030) independently pick out 2 Feb 2026 as calm, 21 Apr 2026 as highly stressed and 26 May 2026 as a later reference date, using ICE data.

| Date | Event |
|---|---|
| 28 Feb 2026 | US and Israel launch joint air strikes on Iran |
| **2 Mar 2026** | **IRGC announces closure of the Strait to US and allied shipping.** Platts suspends Dubai MOC nominations for cargoes requiring Hormuz transit |
| 8 Mar 2026 | Brent passes \$100/bbl |
| 16 / 20 Mar 2026 | Platts consultation on Dubai deliverability; negative Murban quality adjustment suspended |
| 8 Apr 2026 | Pakistan-brokered ceasefire; partial reopening |
| 19 Apr 2026 | Iran restricts most passage again |
| mid-Apr 2026 | Dated Brent premium to ICE Brent futures hits a record **\$35/bbl** |
| 29 Apr 2026 | Brent intraday high **\$118/bbl** |
| early May 2026 | Dated premium to ICE futures collapses to about \$3/bbl |
| 17 Jun 2026 | US–Iran Memorandum of Understanding seeking to resume Hormuz traffic |
| 26 Jun 2026 | Brent low **\$72/bbl** |
| Aug 2026 | Transits 8–15 a day on some early-August days, against about 130 a day before the war |
| Sep 2026 | Renewed strikes; Brent about \$97, WTI about \$92 |

**This is not a single break.** Bai–Perron with multiple breakpoints is the right tool.

**Proposed data cutoff: Wednesday 30 September 2026.** It is the last trading day before China's National Day holiday closes INE; confirm this on the INE calendar. The cutoff is fixed at Gate 1 (Sun 4 Oct), stated in the abstract, and held in a single constant in the code. **The thesis analyses a window, not a finished event.**

---

## 6. Data plan

### 6.1 Core system ($N = 3$), plus supporting series

| Series | Role | **Primary (futures)** | Datastream, if the library grants access | Secondary / robustness |
|---|---|---|---|---|
| **Brent** | Atlantic marker | ICE Brent front month: Yahoo `BZ=F` or Investing.com | `LLCC.01` (datatype `PS`) | FRED `DCOILBRENTEU` (**spot / Dated**) |
| **WTI** | US marker | NYMEX WTI front month: Yahoo `CL=F` | `NCLC.01` | FRED `DCOILWTICO` (Cushing spot) |
| **Shanghai INE SC** | **Treatment variable:** Asian contract, Gulf medium-sour deliverable | `akshare` (verify which contract "SC0" returns); SHFE/INE daily reports | `SICC.01` | CNY series kept for the currency check |
| CNY/USD | Currency conversion and robustness | FRED `DEXCHUS` | — | — |
| ~~Urals (monthly)~~ | **Cut 7 Oct 2026 (D-022)**: no free, citable, machine-readable source exists. The 2022 validation case runs on FRED instead | ~~Russian MoF / SPIMEX~~ | — | — |
| Dubai (monthly) | Context only; too coarse for dating breaks | FRED `POILDUBUSDM` | — | — |

> **⚠ Spot vs futures: new in this proposal.** The FRED Brent and WTI series are **EIA spot series.** FRED's Brent is Europe Brent Spot FOB, i.e. a Dated-type physical price. In April 2026 Dated Brent traded up to **\$35/bbl above ICE Brent futures** (§5). Mixing spot Brent with INE *futures* would count that physical–financial dislocation as "fragmentation". FFR's replication targets were also estimated on Datastream **futures**. **Rule: futures for every system variable. FRED spot is used only as a labelled robustness check.**
>
> **⚠ akshare "main" contract.** `futures_main_sina("SC0")` returns the *main* (most active) continuous contract, which for SC is often not the nearest month. FFR used the nearest contract (`SICC.01`). Record which contract each date refers to, build the roll table from it, and state the choice in Chapter 3.

**Ask the library for Datastream once, then stop chasing it.** If access exists, all three series come from citable mnemonics in one afternoon. If not, the free route above is enough, and Pasula (2023) uses the same FRED series in published, award-winning work.

### 6.2 Why $N = 3$ is the design, not a compromise

1. **Weiner (1993):** assessed prices may be quoted relative to other markers ("Dubai at Brent less \$1.50"). That produces "relationships" that are *"artifacts of the price-reporting process."* Platts Dubai is an assessed price, and its methodology changed three times inside the event window.
2. **Fattouh (2008/2010):** when **both sides have liquid futures, there is no threshold effect at all**; adjustment is continuous (WTI–Brent). Brent, WTI and INE SC are all exchange-settled.
3. **Yang & Zhou (2020):** the DME Oman contract barely trades and is essentially uncorrelated with everything at intraday frequency. That is a cited reason to exclude it.
4. **Di et al. (2021):** INE SC is physically deliverable against seven Middle East grades. Their DAG finds an **SC → Dubai** edge after launch. **This is the citable basis for treating SC as the treated series.**
5. **Brent + WTI alone is not a thesis.** Both are Atlantic-basin and neither transits Hormuz. FFR find **no cointegration for Brent–WTI** in their training sample, confirmed with Engle–Granger in both directions.

Chapter 3 presents $N = 3$ as a considered choice. This also removes the Platts confound (old ★3) and the Zanatta $r = 3$ replication from the schedule.

### 6.3 Contract mechanics: four traps

**The roll.** Cointegration is a statement about *levels*.

- **Back-adjusted (Panama) series** shift historical levels by the accumulated roll gaps and corrupt $\beta$. **For cointegration, use unadjusted front-line series, record every roll date in a table, and check that no detected break falls on a roll date.**
- For **returns, volatility and hedge ratios** (Stage E), roll-gap-adjusted returns are correct. Aluigi et al. (2026) subtract cumulative roll gaps for exactly that reason, rolling two to three business days before expiry.
- **Same data, opposite correct choice**, depending on the quantity being estimated. That is one paragraph of Chapter 4.
- **Diagnostic (from FFR):** contracts on essentially the same underlying give cointegrating coefficients that sum to near zero, so roll yields largely cancel. FFR's $\sum\beta \approx -0.04$. **Compute your own $\sum\beta$.**

**Currency.** SC is priced in RMB. Converting it to USD embeds a second $I(1)$ process, CNY/USD. **Run every Stage A–D test in both USD and CNY.** Yang, Liu & Shao (2024) are a published example of the opposite error: comparing SC in RMB with Brent and WTI in USD on a scale-dependent measure.

**Session timing.** Yang & Zhou (2020) find that SC *adjusts* overnight but *leads* in INE daytime trading. Daily settlements are struck at different times in different information regimes, so **which settlement is used is not a neutral choice.** State it in Chapter 3 and pre-empt the examiner.

**Dubai averaging.** No longer relevant to the core system. One sentence in §9 explains why monthly-averaged Dubai would have biased ADF and the VECM adjustment speeds.

### 6.4 Calendar synchronisation

Follow the Zanatta rule:

- Derive the reference calendar from the **shortest series** (Shanghai).
- Align the others to it.
- **Preserve nulls**; cap any fill at 3 days.

Forward-filling manufactures zero returns and serial correlation, biases volatility down and pushes ADF towards spurious non-stationarity. **Di et al. forward-fill across markets that trade on different days, and theirs is also the outlying $\alpha$ result.** Cite them, respectfully, as the reason for this rule.

### 6.5 Frequency and samples

| Sample | Window | Frequency | Approx. obs | Used for |
|---|---|---|---|---|
| Replication | 2018-03-26 → 2023-06-30 | weekly | 273 | Gate 2: reproduce FFR |
| $\alpha$ reconciliation | 2018-03-26 → 2019-12-31 | daily and weekly | ~430 / ~92 | settle the §4.2 dispute |
| Pre-war (extended) | 2018-03-26 → 2026-02-27 | weekly and daily | ~415 / ~1,900 | pre-break VECM and TAR |
| **Post-break** | 2026-03-02 → 2026-09-30 | **daily** (weekly reported) | **~140** / ~30 | Q1–Q3 |
| 2022 validation | 2018 → cutoff | monthly | ~100 | Break dating against Liao & Wang's FRED-based 2022 estimates; Brent–Urals cut 7 Oct (D-022) |

Weekly data is used for comparability with FFR and Zanatta. Pasula (2023) independently shows that daily crude data gives unstable regime estimates while weekly data works. **Daily data is used wherever power matters in the post-break window.** Tick data is not needed.

### 6.6 Transaction costs, now used as context rather than as a trading input

These are FFR's contract-specific effective half-spreads (Hain et al., 2018 method): **Brent 5.80 bps, Shanghai 53.71 bps, WTI 20.24 bps.** They matter for interpreting the threshold. Fattouh predicts that futures liquidity shrinks the band, so the *pre-war* Brent–Shanghai band should be smaller than the \$11–13/bbl light/heavy bands he reports for physical pairs. That is a cheap and interesting secondary result.

---

## 7. Methodology

The stages map to thesis chapters as follows.

### Stage A: pre-war baseline and replication (Ch 4 §4.1–4.2, Ch 5 §5.1–5.2; Gate 2)

1. **Unit-root suite** on log levels and first differences: ADF, PP, DF-GLS, KPSS, plus Perron (1997) for a unit root under an unknown break. **The decision rule is written in the decision log before the first test is run** (§10).
2. **VAR lag order** by Schwarz IC (both predecessors found $p = 2$). Check stability: roots of the characteristic polynomial.
3. **Johansen trace test**, with a constant in the cointegrating relation.
4. **VECM:** $\beta$, $\alpha$, and LR tests of weak exogeneity ($\alpha_i = 0$). The restriction-test apparatus follows Di et al. (2021).
5. **Replicate FFR**, with numeric pass criteria (Gate 2):
   - $r = 1$ at 5%, and
   - $\alpha_{SC}$ significant at 5% with a point estimate within $0.419 \pm 2\,\mathrm{se}$, i.e. $\mathbf{[0.177,\ 0.661]}$, and
   - $\alpha_{\text{Brent}}$ and $\alpha_{\text{WTI}}$ not significant at 5%.
   - Report $\sum\beta$.
6. **Settle the $\alpha$ dispute** (§4.2): daily vs weekly, 2018–2019 subsample, nulls vs forward-fill.
7. **Pre-war threshold baseline, moved earlier on Fattouh's advice.** Estimate a band-TAR on the pre-war spread now. It fixes the baseline that the post-war comparison needs and shows early whether threshold effects exist at all. That takes the risk out of Gate 3.

### Stage B: break detection and validation (Ch 4 §4.3, Ch 5 §5.3–5.4)

1. **Gregory–Hansen (1996):** cointegration with one unknown break (level, level-with-trend and regime-shift models).
2. **Bai–Perron (1998, 2003):** multiple breaks in the cointegrating regression / spread, with a 15% trimming and a maximum of 5 breaks. Report the break dates with 90% confidence intervals.
3. Compare the detected dates with the §5 chronology. Do the tests find 2 March? 17 June? **The chronology is prior context, not an assumption.**
4. **Check every detected break against the roll-date table.**
5. **2022 validation case:** run the identical procedure around 24 Feb 2022, where the decoupling is documented and the post-event window is more than three years.
   > **Amended 7 Oct 2026 (author's decision, D-022).** The pair is **no longer Brent–Urals**. The Urals series has no free, citable, machine-readable source: the Russian MoF publishes it one press release per month and is unreachable from the build environment, and every machine-readable route is a paid redistributor (`docs/research/2026-10-07/urals_data_sources.md`). The case is instead run against **Liao & Wang's (2026) own 2022 estimates on free FRED data** — their Table 4 — which was listed here as "optional if cheap" and is now the primary route. This is a **stronger** validation, not a weaker one: it gives published numbers to land on rather than a decoupling to rediscover, the same standard Gate 2 applies to FFR. The case remains compulsory. The Brent–Urals leg is parked as optional.
   > **Clarified 27 Oct 2026 (D-059).** Liao & Wang's Table 4 is the pre-invasion baseline and their date is assumed, so it cannot test dating. The case is now a date test on the thesis system, set against the chance rate, plus a replication of their Tables 2 to 4 on FRED; see D-059.

**Why the validation case is compulsory:** it shows the machinery works when the answer is known, before it is applied to a short 2026 window where it is not.

### Stage C: post-break structure (Ch 4 §4.4, Ch 5 §5.5; Gate 3)

1. **Split-sample Johansen**, pre and post estimated *separately*. A test on the full sample assumes the very stability in question. Report the post-break rank **descriptively**, with the small-sample correction of Reinsel & Ahn (1992): scale the trace statistic by $(T - Np)/T$.
2. Compare $\beta$, $\alpha$ and the rank across regimes. **Headline test:** $H_2$ (§2), plus LR tests of weak exogeneity in each regime.
3. Test **$\beta = (1, -1)$** on the relevant pairs: the strong form of the law of one price.
4. Translate the adjustment speed into a **half-life**. Regress $\Delta S_t = c + \rho\,S_{t-1} + \varepsilon_t$, where $\rho \approx \beta'\alpha$ in the VECM, then compute $\text{HL} = -\ln 2 / \rho$ (MLAT Ch. 9, p. 290). "The spread corrects half a deviation in X weeks" is easier to defend than a raw $\alpha$.
5. **Currency robustness:** repeat everything in CNY.
6. **Rolling-window $\hat\alpha_{SC}$ figure**, 2018–2026, with bootstrap bands and 2 March 2026 marked. It is the practical stand-in for Liao & Wang's functional $\alpha(\delta)$. Down-sample overlapping windows before reading off any "trend" (Aluigi et al.).

### Stage D: threshold cointegration, the answer to Weiner (Ch 4 §4.5, Ch 5 §5.6; Gate 3)

1. **Fattouh's four steps:** standard unit-root tests → linearity test → threshold unit-root test (Caner & Hansen 2001) → TAR estimates with cross-regime Wald tests.
2. **Specification:** a three-regime band-TAR (Balke & Fomby 1997), because the spread oscillates around zero, plus M-TAR (Enders & Siklos 2001). Grid search $\lambda$ over a trimmed range with $\pi_1 = 0.10$, $\pi_2 = 0.90$. Choose the lag by AIC.
3. **Partial unit root:** the $t_1$ and $t_2$ statistics. Is the spread a random walk inside the band and mean-reverting outside it?
4. **Report the results across every delay m**, not just the one that maximises sup-Wald.
5. **Bootstrap confidence intervals for $\hat\lambda$** (Hansen 1996-type), pre and post, in **\$/bbl**. *A widening claim requires non-overlapping 90% CIs.*
6. **Cross-regime Wald test:** what drives the non-linearity — the lagged level, the lagged differences or only the intercept?

### Stage E: risk application (Ch 6; Gate 4)

1. **Minimum-variance hedge ratio** $h^{*} = \mathrm{Cov}(R_s, R_f)\,/\,\mathrm{Var}(R_f)$, where $R_s$ is the exposure return and $R_f$ the Brent futures return. It is estimated by OLS pre and post (rolling OLS for a time-varying version). The exposure is Shanghai SC, in USD, as the proxy for a Gulf-linked Asian refiner's cost. The hedge is Brent futures, using roll-adjusted returns.
2. **Hedge effectiveness** in both regimes:

   $$
   HE = 1 - \frac{\mathrm{Var}(R_s - h^{*} R_f)}{\mathrm{Var}(R_s)}
   $$

   **Benchmark against Di et al.'s pre-war figures:** SC/Shengli 0.359, Brent/Shengli 0.109, WTI/Shengli 0.090.
3. **VaR and Expected Shortfall** of the unhedged and hedged basis at 95% and 99%, computed by historical simulation and by stationary bootstrap (Politis & Romano 1994; block length 20; 2,000 replications).
4. **Backtests:** Kupiec (1995) unconditional coverage; Christoffersen (1998) independence and conditional coverage. The VaR model is estimated pre-war and evaluated post-war.
5. **Interpretation:** how much extra capital would a refiner have needed against basis risk that a pre-war model said did not exist?

**Fallback if the scope is cut**: Stage E shrinks to steps 1–2 plus one VaR table, as a four-page section of Chapter 5 (Tier A).

---

## 8. The Weiner objection and the Platts confound: both handled by design

### 8.1 "Cointegration analysis is silent on short-term issues" (Weiner 1993)

This is the strongest published objection to the design, and it comes from the author the research question is named after. Weiner says the long run *"tells us nothing about the short run, the relevant time-frame for energy security decisions, which is at most a few months."* Chapter 4 therefore has a named subsection, **"What cointegration can and cannot establish about a crisis"**, with a three-part answer:

- **(a) The outcome variable is the right one.** The question is not whether prices *converged* during the crisis. It is whether the **error-correction structure** changed. $\alpha$ is estimated *from the post-break window itself*, so it is a statement about that window. The disruption has also lasted seven months so far, longer than Weiner's crisis horizon.
- **(b) Weiner's mechanism is the foundation of the hypothesis, not a refutation of it.** In a crisis, undisrupted capacity is strained, marginal cost curves go vertical and arbitrage cannot work. Here, bypass pipelines carry 3.5–5.5 mb/d against about 20 mb/d of normal flow. **Cite him for the mechanism.**
- **(c) The threshold model is the formal answer.** Weiner says arbitrage switches off under capacity constraints. A band-TAR estimates exactly that switch, and its width measures how expensive arbitrage has become. **This is why Stage D is compulsory.**

### 8.2 The Platts confound, now removed

The Dubai benchmark's construction changed on 2, 16 and 20 March 2026, with a further consultation on 21 April. A break found in Dubai would be partly a methodology break. **Excluding Dubai (§6.2) removes the confound instead of trying to model it.** Chapter 7 names "separating benchmark-construction breaks from market breaks, using Murban futures" as future work.

---

## 9. Explicitly excluded, and why

Writing down why something was excluded is itself a sign of rigour.

| Excluded | Reason |
|---|---|
| **Dubai / Oman as a fourth series** | Assessed-price circularity (Weiner); three methodology changes inside the window; monthly-average settlement biases ADF and adjustment speeds (Pasula 2023 shows the smoothing); Oman barely trades (Yang & Zhou). §6.2. **An optional, strictly limited Dubai check is described in §9.1, for after everything else is done** |
| **Urals and ESPO in the core system** | No independent stochastic trend (priced as differentials to Brent / Dubai); netback circularity after 2022; not treated by the event (none transit Hormuz). Urals is used **only** in the 2022 validation case |
| **Urals/ESPO substitution chapter** | Future work (scope) |
| **CUSUM and SADF** | They are explosiveness / bubble tests (AFML Ch. 17). The event is a break in a *relationship*, not a price bubble |
| **Liao & Wang's kernel tests as the main method** | Power 0.252 at $N = 200$ post-event observations; this sample has ~140. Their framework also holds the rank fixed, so it cannot address Q1. Approximated by the rolling $\hat\alpha$ figure |
| **Seo (1998) LM test for a break in $\alpha$** | Closest existing test to Q2. **Cited and discussed, not implemented.** A candidate for extra time after 15 Nov |
| **★4: validating the band against insurance and freight** | The most novel stretch idea, but it needs a new, carefully sourced data series (Lloyd's List, Baltic Exchange). Future work |
| **★6: bypass capacity dose-response** | Needs monthly throughput data (IEA/Kpler). Future work |
| **Correlation, copulas, visibility graphs, fractional-integration efficiency** | **The common-shock trap:** the war raised all prices together, so dependence *rises* in the crisis and points the wrong way. These measure similarity of *behaviour*, not a broken *relationship* |
| **Machine learning, trading backtests, Sharpe ratios as the main metric** | Not the question. |

**Dimensionality:** VECM parameters grow roughly as $N^2 p$. $N = 3$ with VAR(2) on about 140 observations is already tight, so **$N = 3$ is also a statistical ceiling.**

### 9.1 Optional extension for later: Dubai as a fourth series

> **Status: optional. It is not scheduled, not a MUST/SHOULD/COULD item and not on the cut list.** Start it only once the rest of the thesis is complete and a usable **daily** Dubai series exists (Datastream `OLDUB1M`, or a verified Investing.com / Barchart series covering 2018-03-26 → 2026-09-30).

**Why it is tempting.** Dubai is the benchmark geographically closest to the event. It prices Gulf crude sold to Asia, so an examiner may well ask "why not Dubai?".

**Why it is optional and not part of the core design:**

1. **After March 2026 Dubai stopped pricing Hormuz crude.**
   - On 2 March Platts suspended Dubai nominations for cargoes that need to transit Hormuz.
   - From 20 March only Murban (ex-Fujairah) and Oman stayed deliverable, and both load *outside* the Strait.
   - So the post-war "Dubai" price is set mostly by crude that never passes through Hormuz. The benchmark was redesigned during the crisis so that it no longer measures the channel the thesis tests.
2. **A break in Dubai cannot be identified.** The methodology changed on 2, 16 and 20 March, with a further consultation on 21 April. Any break found in Dubai mixes market fragmentation with benchmark redesign. This is Weiner's (1993) warning about assessed prices producing "relationships" that are *"artifacts of the price-reporting process."*
3. **The treated Gulf barrel is already in the system.** INE SC is physically deliverable against a basket of Middle East medium-sour grades, Dubai included, most of which load inside the Gulf. Di et al. (2021) find SC → Dubai. Shanghai carries the treatment without the assessment problems.
4. **Measurement distortion.** Dubai's final settlement is a monthly average of daily assessments. The averaging biases ADF towards a unit root and distorts VECM adjustment speeds; Pasula (2023) shows the smoothing.
5. **Data cost.** Without Datastream there is no clean, free, citable daily series. Obtaining one could eat days of the first phase, which is the Gate 1 risk.
6. **Dimensionality.** With $N = 4$ and VAR(2) on about 140 post-break observations, the VECM becomes too thin to support the headline $\alpha$ test.

**What it would add, if done:** evidence on the contested rank baseline, and a documented answer to "why not Dubai?" instead of an argument alone.

**Scope, if done (about 6–8 h, all on existing code):**

| Step | What | Status of the result |
|---|---|---|
| 1 | Pre-war $N = 4$ system (Brent, Shanghai, Dubai, WTI), weekly, 2018-03-26 → 2025-03-24: try to reproduce **Zanatta's $r = 3$** (358 obs), with the Reinsel–Ahn correction | Robustness evidence on the pre-war rank dispute (§4.1) |
| 2 | Post-war Brent–Dubai spread figure with the Platts dates (2, 16, 20 Mar; 21 Apr) and the detected break dates marked | **Descriptive only.** It states that market and methodology breaks cannot be separated |
| 3 | Decision log entry written *before* running: "Dubai results are robustness/descriptive and do not enter the headline tests" | Pre-registration |

**Rules if it is done:** Dubai **never** enters the headline $\alpha$ test (Q2) or the threshold test (Q2b). It is reported in an appendix or in one robustness subsection of Chapter 5, with a limitation in Chapter 7. If it is never done, Chapter 7 lists it as future work, together with Murban futures as a methodologically stable Gulf marker.

---

## 10. Statistical practice

1. **Decision rules are written into `decision_log.md` before the tests they govern are run:**
   - **Unit roots:** $I(1)$ if ADF, PP and DF-GLS fail to reject at 5% *and* KPSS rejects at 5%. If the tests conflict, the result is reported as **ambiguous**, not chosen. (This is Zanatta's error, not to be repeated.)
   - **Rank:** trace test at 5%, with Reinsel–Ahn-corrected statistics reported alongside. The post-break rank is always labelled descriptive.
   - **"No cointegration post-break":** this is never reported as fragmentation unless the threshold test also fails to find a mean-reverting outer regime (§4.3).
   - **Headline $\alpha$:** the one-sided z-test in §2, at 5%, plus a bootstrap check.
2. **Every reported number carries a standard error, confidence interval or critical value.** Any plotted rolling estimate carries bootstrap bands.
3. **Report across specification searches:** VAR lag (SIC vs AIC), TAR delay m, trimming, and break-test trimming. Never report only the winner.
4. **Sensitivity sweeps (late phase, from existing code only):** sample start, break date (2 Mar vs the Bai–Perron date), data cutoff, currency, frequency, fill cap.
5. **Risk-model evaluation:** stationary bootstrap for VaR and ES; Kupiec and Christoffersen for coverage.
6. **Reproducibility:**
   - One constant sets the data cutoff.
   - `requirements.txt` is pinned (statsmodels 0.15 → 0.16 changes the `adfuller`/`kpss` return type).
   - Every table and figure is written by code straight into `writing/`.
   - Random seeds are fixed and logged.
7. **Not needed any more:** Ledoit–Wolf Sharpe tests, White's Reality Check and the Deflated Sharpe Ratio. No trading-performance claim is made. Chapter 2 mentions them in one paragraph as the apparatus behind FFR's trading results.

---

## 11. Omitted from this public copy

---

## 12. Risks and mitigations

| Risk | Likelihood | Mitigation |
|---|---|---|
| Shanghai INE data unobtainable or unverifiable | 25% | Spot-check 10 dates against INE daily reports. Escalate to the supervisor if Gate 1 fails. Fallback: Datastream request, or Brent–Dubai–WTI monthly (World Bank) with an explicitly stated loss of power |
| **Free futures series differ from Datastream (spot vs futures, main vs front contract)** | 35% | Futures for all system variables (§6.1). Record the contract identity and build a roll table. If replication misses, check these first |
| Replication misses the Gate 2 criteria | 30% | Debug roll → calendar → frequency → logs vs levels → data source. Escalate before going further. Do not go on to break tests |
| Post-break window too short for Johansen | 60% (expected) | Rank is descriptive; $\alpha$ is the formal claim; the 2022 case carries the methodological weight; Liao & Wang's power figure is cited |
| No cointegration found post-break | 40% | May be low power against a non-linear alternative (Fattouh). The threshold model is the remedy, and the §10 decision rule forbids reading it as fragmentation on its own |
| Break dates ambiguous | 35% | Report CIs; the chronology is context, not an assumption |
| Rank unchanged / $\alpha$ unchanged | 50% | **Not a failure.** "The structure survived the throttling of the main arbitrage channel" is the more surprising finding |
| Scooped | 15% | Scholar / SSRN / RePEc alerts for "Hormuz", "Iran war oil", "crude benchmark cointegration". Cite and compare |
| Topic drifts political | low | Write about market mechanics and price relationships only |

---

## 13. Omitted from this public copy

---

## 14. Bibliography

**[F]** = PDF or summary already in this folder. **⚠** = verify the details before citing.

### Origin of the hypothesis and the 1991–94 exchange
- Adelman, M.A. (1984). "International Oil Agreements." *The Energy Journal* 5(3).
- Weiner, R.J. (1991). "Is the World Oil Market 'One Great Pool'?" *The Energy Journal* 12(3): 95–107. **⚠ Not in the folder. Obtain it; the file named for it is Rodriguez & Williams.**
- **[F]** Rodriguez, A.E. & Williams, M.D. (1993). "Is the World Oil Market 'One Great Pool'? A Test." *Energy Studies Review* 5(2): 121–130.
- **[F]** Weiner, R.J. (1993). "The World Oil Market is not 'One Great Pool': A Reply to Rodriguez and Williams." *Energy Studies Review* 5(3): 225–230.
- Rodriguez & Williams (1994); Weiner (1994). **⚠ Obtain them if cited.**

### Integration and cointegration
- Sauer, D.G. (1994). *The Energy Journal* 15(2).
- Gülen, S.G. (1997). "Regionalization in the World Crude Oil Market." *The Energy Journal* 18(2): 109–126. *(At least one survey misstates this paper. Read the original.)*
- Gülen, S.G. (1999). *The Energy Journal* 20(1).
- Kleit, A.N. (2001). Arbitrage-cost approach. *The Energy Journal*.
- Liu, L., Chen, C. & Wan, J. (2013). "Is world oil market 'one great pool'?: An example from China's and international oil markets." *Economic Modelling* 35: 364–373.
- Ji, Q. & Fan, Y. (2016). "Evolution of the world crude oil market integration: a graph theory analysis." *Energy Economics* 53: 90–100. **⚠ The old proposal gives 2015. Check.**
- Bravo Caro, J.M., Golpe, A.A., Iglesias, J. & Vides, J.C. (2020). *Energy Economics* 85.
- **[F]** Gronwald, M., Wadud, S. & Dogah, K. (2024). "Informational Efficiency of World Oil Markets: One Great Pool, but with Varying Depth." CESifo WP 11017.
- **[F]** Liao, H.-C., Huang, H.-C. & Lin, S.-C. (c. 2012). "The Story behind the Wider Spread between WTI and Brent." **⚠ Venue unknown; cite as a working paper or find the published version.**

### Non-linearity and thresholds
- **[F]** Fattouh, B. (2008). "The Dynamics of Crude Oil Price Differentials." OIES WPM 36; published as *Energy Economics* 32(2): 334–342 (2010). **Cite the journal version.**
- Balke, N.S. & Fomby, T.B. (1997). "Threshold Cointegration." *International Economic Review* 38(3): 627–645.
- Enders, W. & Siklos, P.L. (2001). "Cointegration and Threshold Adjustment." *Journal of Business & Economic Statistics* 19(2): 166–176.
- Caner, M. & Hansen, B.E. (2001). "Threshold Autoregression with a Unit Root." *Econometrica* 69(6): 1555–1596.
- Hansen, B.E. (1996). "Inference When a Nuisance Parameter Is Not Identified Under the Null Hypothesis." *Econometrica* 64(2): 413–430.
- Milonas, N. & Henker, T. (2001); Hammoudeh, S., Ewing, B. & Thompson, M. (2008). *The Energy Journal* 29(4): 79–95.

### Structural change
- Gregory, A.W. & Hansen, B.E. (1996). "Residual-based tests for cointegration in models with regime shifts." *Journal of Econometrics* 70(1): 99–126.
- Bai, J. & Perron, P. (1998). *Econometrica* 66(1): 47–78; (2003). *Journal of Applied Econometrics* 18(1): 1–22.
- Perron, P. (1997). *Journal of Econometrics* 80(2): 355–385.
- Kejriwal, M. & Perron, P. (2010). Sup-Wald test for cointegrated systems.
- Seo, B. (1998). "Tests for structural change in cointegrated systems." *Econometric Theory* 14(2): 222–259. **⚠ Verify the pages.**
- Hansen, H. & Johansen, S. (1999). "Some tests for parameter constancy in cointegrated VAR-models." *Econometrics Journal* 2(2): 306–333.
- Bierens, H.J. & Martins, L.F. (2010). "Time-varying cointegration." *Econometric Theory* 26(5): 1453–1490.
- **[F]** Liao, H. & Wang, X. (2026). "Testing for Smooth Structural Change in Cointegrated Systems." arXiv:2608.03773 (Durham). *Not peer reviewed.*
- Plante, M. & Strickler, G. (2021). "Closer to one great pool? Evidence from structural breaks in oil price differentials." *The Energy Journal* 42(2).
- Maslyuk, S. & Smyth, R. (2009); Wilmot, N. (2013).
- Galay, G. (2019). "Are Crude Oil Markets Cointegrated?" *Journal of Commodity Markets* 16: 100088. The closest design template.
- Caporin, M., Fontini, F. & Talebbeydokhti, E. (2019). *Energy Economics* 79: 21–31.

### Immediate predecessors: Shanghai INE
- **[F]** Fanelli, V., Fontana, C. & Rotondi, F. (2026). "A Hidden Markov Model for Statistical Arbitrage in International Crude Oil Futures Markets." arXiv:2309.00875v3. **⚠ The old plan claims a *J. Banking & Finance* version. That is unverified; cite arXiv v3 unless a journal version is found.**
- **[F]** Zanatta, T. (2025). "Statistical Arbitrage: Crude Oil Futures Market Pairs Trading." MSc thesis, Università degli Studi di Padova.
- **[F]** Di, P., Zhang, Q. & Farnoosh, A. (2021). "Study on the impacts of Shanghai crude oil futures on global oil market and oil industry based on VECM and DAG models." *Energy* 223: 120050. **⚠ Author order differs between HAL and the article.**
- **[F]** Yang, J. & Zhou, Y. (2020). "Return and Volatility Transmission between China's and International Crude Oil Futures Markets: A First Look." *Journal of Futures Markets* 40(6): 860–884.
- **[F]** Yang, Y.-H., Liu, Y.-L. & Shao, Y.-H. (2024). "Visibility graph analysis of crude oil futures markets." arXiv:2310.18903v3.
- Lee, S. & Papanicolaou, A. (2016). *IJTAF* 19(8). Yang, C. et al. (2020). *FRL* 36. Huang & Huang (2020). *IRFA* 72. Niu, Ma & Chang (2023).

### Methods, risk and data
- Johansen, S. (1988). *Journal of Economic Dynamics and Control* 12: 231–254; (1995). *Likelihood-Based Inference in Cointegrated VAR Models.* OUP.
- Engle, R.F. & Granger, C.W.J. (1987). *Econometrica* 55: 251–276.
- Reinsel, G.C. & Ahn, S.K. (1992). *Journal of Time Series Analysis* 13(4): 353–375. Small-sample correction.
- Kupiec, P. (1995). "Techniques for verifying the accuracy of risk measurement models." *Journal of Derivatives* 3(2): 73–84.
- Christoffersen, P.F. (1998). "Evaluating interval forecasts." *International Economic Review* 39(4): 841–862.
- Politis, D.N. & Romano, J.P. (1994). "The stationary bootstrap." *JASA* 89(428): 1303–1313.
- Hain, M., Hess, J. & Uhrig-Homburg, M. (2018). *Energy Economics* 69: 140–154.
- **[F]** Aluigi, F., Caramellino, L., Pigato, P. & Scrima, E. (2026). "Pricing options on illiquid assets using liquid market benchmarks." arXiv:2607.19030.
- **[F]** Pasula, P. (2023). "Real World Time Series Benchmark Datasets with Distribution Shifts: Global Crude Oil Price and Volatility." IJCAI AI4TS workshop.
- **[F]** Grazian, C. & McInnes, A. (2023). Copulas and OPEC. arXiv:2303.17184. *(The "why not copulas" answer.)*

### Textbooks used to double-check methods
- López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley. Ch. 17 (structural breaks: why CUSUM/SADF were excluded); Ch. 11 and 14 (backtest honesty).
- Jansen, S. *Machine Learning for Algorithmic Trading*. Ch. 9 (cointegration, Johansen, Engle–Granger, half-life, Kalman).
- Hilpisch, Y. *Python for Finance*. Ch. 8 (financial time series, resampling, rolling statistics); Ch. 12 (VaR); Ch. 13 (statistics).

### 2026 event literature (macro; none on integration)
- Kilian, Plante, Richter & Zhou, Dallas Fed WP 2609; Gautier, Dauphas & Prat, SSRN 6657583; Mertzanis, SSRN 6728704; Rafi, Ali & Hasan, SSRN 7180599; Mishra, SSRN 6419138; Ghaghda, SSRN 6379218.

### Institutional sources (cite in the chronology)
- OIES *Oxford Energy Forum* 149 (May 2026).
- IEA *Oil Market Report*, March and May 2026. EIA, July 2026.
- S&P Global Platts subscriber notes: 2 Mar, 16 Mar, 20 Mar and 21 Apr 2026.
- INE SC contract specification and deliverable grades; ICE Brent and NYMEX WTI contract specifications (for the roll calendar).

---

## 15. Abstract (draft)

> Since Adelman (1984) described the world oil market as "one great pool", a large literature has debated whether crude prices worldwide form a single integrated market or fragment into regional pools. This thesis uses the effective closure of the Strait of Hormuz from March 2026 — the largest supply disruption in the history of the oil market, according to the IEA — as an exogenous shock to the physical arbitrage channel linking Atlantic-basin and Gulf/Asian crude. Using daily and weekly front-month futures prices for Brent, WTI and Shanghai INE crude from March 2018 to **30 September 2026**, we first reproduce a published pre-war baseline (one cointegrating relation, with Shanghai as the only adjusting market) and reconcile the conflicting evidence on Shanghai's adjustment speed. We then date structural breaks endogenously (Gregory–Hansen, Bai–Perron), validate the procedure on the 2022 Russia–Ukraine shock, and compare error-correction and threshold-cointegration structures before and after the closure. We find [$\alpha$ result] and [band result]. For an Asian refiner cross-hedging with Brent futures, hedge effectiveness [result] and pre-war VaR models [pass/fail] coverage tests after the break. The findings speak directly to Weiner's objection that cointegration is silent on the short run: the threshold model estimates the arbitrage switch his mechanism predicts.

