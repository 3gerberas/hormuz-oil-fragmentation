# Informational Efficiency of World Oil Markets: One Great Pool, but with Varying Depth

---

## Citation

- **Title:** Informational Efficiency of World Oil Markets: One Great Pool, but with Varying Depth
- **Authors:** Marc Gronwald (International Business School Suzhou, Xi'an Jiaotong-Liverpool University, China), Sania Wadud (Leeds University Business School, University of Leeds, UK), Kingsley Dogah (Department of Finance, Accounting and Economics, University of Nottingham Ningbo, China)
- **Year:** March 2024
- **Source:** **CESifo Working Paper No. 11017**, Center for Economic Studies and ifo Institute (CESifo), Munich. Distributed via EconStor (https://hdl.handle.net/10419/296106), SSRN and RePEc. ISSN 2364-1428.
- **Status:** **Working paper — not peer-reviewed** at the time of this version. Worth checking whether a journal version has since appeared.
- **JEL codes:** C220, E300, G140, Q020, Q310. **Keywords:** world oil markets, efficient market hypothesis, market integration, fractional integration.

---

## Plain-language summary

Most papers asking whether the world oil market is one integrated pool compare price *levels* — do Brent and Dubai move together? This paper asks a different question: do the different crude markets *process information* in the same way? It measures, for each of seven crude oils, how far the price behaves from a pure random walk. A random walk is the textbook signature of an efficient market where prices already reflect all available information; the further from a random walk, the more inefficient. Running that measure through a rolling window gives a time series of "how inefficient is this market right now". Three findings follow. Inefficiency moves around over time and does not simply fall as markets mature. It spikes during oil price crashes — 2008, 2014, early 2020. And most importantly, before about 2006 the seven markets had visibly different inefficiency levels, while after 2006–2008 they converge. Since the measure is derived purely from price behaviour, markets that behave more similarly are more integrated — so the authors conclude the world oil market is indeed one great pool, but one whose "depth" (degree of efficiency) varies by location and over time.

---

## Research question

**Do different regional crude oil markets differ in their degree of informational (in)efficiency, and does that difference change over time?**

And the bridging question that gives the paper its contribution: **can a measure of informational efficiency be used as evidence about market integration?**

Why it matters:

- The oil-market-integration literature (Adelman 1984 onwards) works almost entirely through cointegration and the law of one price on *price levels*. Nobody had asked whether crude markets differ in *informational* efficiency.
- Market efficiency is not a yes/no property. Following Lo's (2004) Adaptive Market Hypothesis and Rösch, Subrahmanyam & Van Dijk (2017), efficiency evolves over time and varies across markets — so a *quantitative degree* is more informative than a binary test.
- Crude oil is a good test case: it is close to homogeneous, so its price "should" be consistent everywhere, yet some markets are global benchmarks and others serve regional demand.

---

## Key points

1. **A new angle on an old question.** Integration is inferred from similarity of *price behaviour* (specifically, of the memory structure of prices), not from cointegration of levels.
2. **The measure:** `D = |1 − d|`, where `d` is the estimated fractional integration order. `d = 1` is a random walk, hence an efficient market, hence `D = 0`.
3. **Estimation by the Feasible Exact Local Whittle (FELW) estimator** of Shimotsu (2010), which handles an unknown mean and a polynomial time trend.
4. **Rolling windows** (4-year baseline, 2-year and 10-year as robustness) turn a single estimate into a time series of inefficiency.
5. **Seven crudes across five producing regions**: North America, the North Sea, West Africa, the Persian Gulf, Asia Pacific.
6. **Finding 1:** inefficiency varies over time with **no systematic downward trend** — markets do not simply become more efficient as they mature.
7. **Finding 2:** inefficiency **spikes during price collapses** (2008, 2014, early 2020).
8. **Finding 3 (the contribution):** inefficiency levels **differ markedly across regions before 2006 and converge afterwards** — read as increasing integration.
9. **Closely related U.S. grades behave more alike** than the WTI–Brent benchmark pair, which the authors take as internal validation that the measure tracks integration.

---

## Methods, step by step

### Step 1 — The idea: efficiency as distance from a random walk

Fama (1970): *"a market in which prices always 'fully reflect' all available information is called 'efficient'."* The weak form of the Efficient Market Hypothesis is usually tested as the random walk hypothesis: if prices are a random walk, past prices carry no exploitable information.

Rather than testing "random walk: yes or no", this paper measures **how far from a random walk** the price is.

### Step 2 — Fractional integration

Ordinary integration orders are whole numbers: I(0) is stationary, I(1) is a random walk. **Fractional integration** allows `d` to be any number, including between 0 and 1.

The memory interpretation (their Table 1, adapted from Duan et al. 2021):

| d value | Persistence of shocks | Market efficiency | Information transmission | Closeness to efficient market |
|---|---|---|---|---|
| d > 1 | expansionary memory, explosive over time | inefficient | excessive transmission | — |
| **d = 1** | **permanent memory** | **efficient** | **complete transmission** | **efficient market** |
| 0.5 ≤ d < 1 | long memory | inefficient | partial transmission | high degree |
| 0 < d < 0.5 | long memory | inefficient | partial transmission | lower degree |
| d = 0 | short memory | inefficient | none | zero degree |
| d < 0 | long memory | inefficient | reverse transmission | — |

*Intuition:* `d` measures how long a shock's effect lingers. At `d = 1` a shock is absorbed permanently and immediately, which is what full information transmission looks like. If `d` is below 1, shocks decay — meaning the market partly "un-does" news, i.e. news was not fully priced at once.

### Step 3 — The inefficiency index

```
D_t = |1 − d_t|
```

- `d_t` = the fractional integration order estimated at time t
- `D_t` = the absolute distance from the efficient benchmark; **higher D = more inefficient**

### Step 4 — Estimating d: the FELW estimator

The paper uses **Shimotsu's (2010) semiparametric Feasible Exact Local Whittle estimator**, a two-step modification of the Exact Local Whittle estimator designed for economic data with an unknown mean and a polynomial time trend. It complements the fully extended local Whittle estimator of Abadir, Distaso & Giraitis (2007); the fully extended version is built on a Type I process, FELW on a Type II process.

**Bandwidth:** set to **0.6** — a moderate choice, because overly high or low bandwidths change the number of valid observations and destabilise the estimate.

In plain terms: a local Whittle estimator looks at the *spectrum* of the series — how much of its variation sits at low frequencies (slow, long-lasting movements) versus high frequencies (fast wiggles). Long memory shows up as a particular shape near frequency zero, and the estimator fits `d` to that shape. You do not need to specify the full model, only the behaviour near zero frequency, which is why it is called semiparametric.

### Step 5 — Rolling windows

`d` is re-estimated on a moving window to produce `D_t` over time:

- **4-year window** — the baseline.
- **2-year window** — captures short-term fluctuations, at the cost of precision.
- **10-year window** — more stable, less responsive; individual extreme observations matter proportionally less.

### Step 6 — Relation to the Hurst exponent

The authors position `D` against the older Hurst exponent `H` (Hurst 1951): `H = 0.5` means uncorrelated (random walk, no long memory), `H > 0.5` persistent, `H < 0.5` anti-persistent. They cite Duan et al. (2021) that the FELW estimator mitigates the known weaknesses of Hurst-based estimation.

Other comparable approaches they name: Kristoufek & Vosvrda (2013, 2014), using Hurst exponents; Sattarhoff & Gronwald (2022), using a multifractal approach.

---

## Data

- **Seven crude oil price series**, daily, spot:

| Series | Region | Source (as listed in the paper) |
|---|---|---|
| WTI Cushing | US benchmark | `USCRWTIC`, Bloomberg |
| WTI Midland | US regional | `USCRWTIM`, Bloomberg |
| West Texas Sour | US regional | `USCRWTSM`, Bloomberg |
| Brent | North Sea benchmark | `EUCRBRDT` (Europe Brent Spot FOB), Bloomberg |
| Bonny Light | West Africa | `OILMSBD` (W. Africa Bonny Light FOB), Refinitiv |
| Dubai | Persian Gulf | `OLDUB1M` (Crude Oil Dubai 1Mth FOB Asia), Refinitiv |
| Tapis | Asia Pacific (Malaysia) | `APCRTAPI` (Tapis FOB Malaysia), Bloomberg |

- **Period:** 2 January 1997 – 2 September 2022, **daily frequency**.
- **Prices are spot, not futures.**
- **Software:** **not stated.**
- Note: the Dubai mnemonic `OLDUB1M` is the **same Datastream/Refinitiv code that Fanelli, Fontana & Rotondi use**, which is a useful cross-check if access is ever obtained.

---

## Results

The results are presented graphically (Figures 2–5); the paper reports ranges and patterns rather than a table of point estimates.

1. **Range of the inefficiency measure:** `D` fluctuates mainly **between 0 and 0.2** for WTI Cushing and Brent on the 4-year window. On the 2-year window it exceeds 0.2 more often; on the 10-year window it stays consistently below 0.2.
2. **No long-term trend in inefficiency** — it does not systematically decline as markets mature.
3. **Before 2006, WTI is notably more inefficient than Brent.** Between 2009 and 2017 the relative positions swap twice. Only in 2008 and 2018–2020 are the two similarly low.
4. **Inefficiency spikes during price downturns:** 2008, 2014, early 2020. Most visible on the 2-year window.
5. **Post-2020 divergence** between WTI Cushing and Brent, attributed to **WTI's negative prices in April 2020** — the authors stress that the `d` estimate is sensitive to such extreme movements. WTI Cushing, WTI Midland and West Texas Sour all went briefly negative; the other four series did not.
6. **The two US regional grades (WTI Midland, West Texas Sour) show much smaller differences in inefficiency than the WTI Cushing–Brent pair** — exactly what you would expect if the measure tracks integration, since those two are the most closely linked markets in the sample.
7. **The three non-US regional grades (Bonny Light, Dubai, Tapis) show clear heterogeneity before 2008 and very similar behaviour after**, despite being geographically distant.
8. **Price-level narrative from Figure 1:** near-perfect co-movement up to 2008; synchronised collapse 2008–09 and stabilisation 2010; **substantial divergence 2010–2014 (the WTI–Brent spread era)**, with the three US series well below Brent and the other regional series; convergence again in 2014; a smaller and shorter-lived spread from 2017; the 2020 COVID collapse; synchronised recovery and the 2022 Russian invasion disturbance.
9. **Conclusion:** "the world oil market is indeed one great pool, but one with varying depths."

---

## Limitations

**Acknowledged by the authors:**

- **The `d` estimate is highly sensitive to extreme movements** — the negative WTI prices of April 2020 distort post-2018 results.
- **Rolling-window artifacts:** results change considerably when the 2008 episode drops out of the window, making it hard to draw conclusions about the 2010–2014 spread on a 4-year window. The 2-year window reduces precision; the 10-year window makes pre-2008 conclusions impossible because the sample starts in 1997.
- Bandwidth choice affects stability; 0.6 is a judgement call.

**Additional ones worth noting:**

1. **No formal statistical testing of the central claim.** "Convergence after 2006" is asserted from visual inspection of rolling-window plots. There is no test of whether the difference between two `D` series is significantly different from zero, no confidence bands on the rolling estimates, and no formal break test on the convergence date. For a paper whose whole contribution is "these series converged", that is a substantial gap.
2. **Rolling-window estimates are mechanically smooth and serially correlated**, so two adjacent windows share most of their data. Visual "co-movement" of two such series is much easier to find than it looks.
3. **The date of convergence drifts in the paper's own text** between 2006 and 2008, depending on the paragraph.
4. **Similarity of inefficiency is not the same as integration.** Two entirely separate markets could have the same `d` by coincidence — this measure has no notion of a *relationship* between the series, unlike cointegration, which is about a shared trend. The authors' inference is suggestive rather than demonstrative.
5. **Only two of the seven series are reported in detail** (WTI Cushing and Brent get their own figures); the other five are discussed in aggregate.
6. **Data is proprietary** (Bloomberg and Refinitiv), so replication requires a licence.
7. **No Shanghai INE.** The sample ends September 2022 and includes Dubai but not the Shanghai contract, which is the central series for this thesis.

---

## Math difficulty

**Hard** — but hard in a *narrow* way: one unfamiliar estimator sits on top of otherwise simple logic.

| Concept | Effort |
|---|---|
| Efficient Market Hypothesis, random walk | easy |
| Integration order, I(0) / I(1) | easy |
| **Fractional integration, I(d) with non-integer d** | **medium** — conceptually approachable |
| Long memory / persistence | medium |
| Hurst exponent | medium |
| **Spectral analysis / frequency domain** | **hard** if new — this is what Whittle estimation operates in |
| **Local Whittle and Exact Local Whittle estimation** | **hard** — semiparametric spectral estimation, Type I vs Type II processes, bandwidth choice |
| Rolling window estimation | easy |
| Fractionally Cointegrated VAR (FCVAR, mentioned only in a footnote) | hard, and not actually used here |

**The key mitigation:** the FELW derivation does **not** need to be understood to use the method. `d` can be estimated with existing packages, and everything downstream of `d` is `|1 − d|` and a plot.

---

## Replicability

**Partially — about one week for a version of it, but data is the binding constraint.**

**Easy:**

- The whole pipeline after `d` estimation is trivial: take absolute difference from 1, plot rolling series.
- WTI and Brent daily spot prices are free from FRED (`DCOILWTICO`, `DCOILBRENTEU`) back to the 1980s, covering the whole 1997–2022 sample.
- Rolling-window machinery is a few lines of pandas.

**Hard:**

- **Five of the seven series are proprietary** (WTI Midland, West Texas Sour, Bonny Light, Dubai, Tapis — all Bloomberg or Refinitiv). Without them it is not possible to test the cross-regional convergence claim, which is the paper's contribution.
- **Implementing the Feasible Exact Local Whittle estimator.** Python support is thin. `arfima`-style packages exist, and R has `LongMemoryTS` and `fracdiff`, but the specific two-step FELW of Shimotsu (2010) may need to be coded from the paper. This is the real work — plausibly a week on its own.
- Reproducing exact `D` values requires matching their bandwidth, window alignment and data vendor, none of which will line up perfectly.

**What to simplify:**

1. **Use the Hurst exponent instead of FELW.** `H` has mature implementations (`hurst`, `nolds` in Python) and the paper itself says the two approaches are directly comparable — `D ≈ |H − 0.5|·2` in spirit. This loses statistical refinement but keeps the economics.
2. Or use **GPH (Geweke–Porter-Hudak) estimation of `d`**, which is simpler, widely implemented, and a standard alternative to local Whittle.
3. Run it on the free series only — **WTI and Brent** — and frame it as "a partial replication of Gronwald et al. (2024) on publicly available benchmarks".
4. Add what they omitted: bootstrap confidence bands on the rolling `D` series, and a formal break test on the convergence date.

---

## Relevance to this thesis

**Medium — it is not the thesis's method, but it is a valuable secondary angle, a recent literature anchor, and a source of citations that will be needed.**

- **It is the most recent "one great pool" paper in the folder** (March 2024) and it sits squarely in the literature the thesis extends. The proposal's §14 lists the integration literature from Adelman (1984) to Ji & Fan (2015); this paper brings that thread to 2024 and gives a modern citation to show the debate is still live.
- **It supplies references that are missing from the bibliography**, several of which matter directly:
  - **Plante & Strickler (2021), "Closer to one great pool? Evidence from structural breaks in oil price differentials," *Energy Journal* 42(2)** — this is a **structural-break paper on oil price differentials**, which is remarkably close to the thesis design.
  - **Bravo Caro, Golpe, Iglesias & Vides (2020), "A new way of measuring the WTI–Brent spread: globalization, shock persistence and common trends," *Energy Economics* 85** — directly about common trends in the WTI–Brent spread.
  - **Gronwald & Jin (2024), "Measuring world oil market integration with a Thick Pen," *Energy Economics* 130** — another new integration method.
  - **Kristoufek (2019), "Are the crude oil markets really becoming more efficient over time?"** — and Kristoufek & Vosvrda (2014), already cited by FFR.
- **It gives an answer to a likely question.** "Why cointegration rather than some other integration measure?" — because the alternatives (fractional integration, Hurst exponents, thick pen, differentials) measure similarity of *behaviour*, whereas the thesis question is about the *relationship* and specifically about whether that relationship **broke**. Rank and adjustment coefficients answer that; `|1 − d|` does not.
- **It is also a possible robustness section**: computing `D` for Brent, WTI and Shanghai before and after March 2026 would be a cheap secondary check on whether the *behaviour* of the Asian benchmark diverged, independent of the cointegration result. It is strictly optional.
- **Its 2010–2014 WTI–Brent spread narrative is directly useful background** for the discussion of when the benchmarks have decoupled before. It is the same episode the "Story behind the Wider Spread" paper in the folder examines.
- **Methodological caution to take away:** this paper's central claim rests on eyeballing two smoothed rolling series. The thesis insists that every output have a standard error or critical value. This is a published-adjacent example of what happens without that discipline, and a reason to put confidence bands on anything plotted.

---

## Glossary

- **Efficient Market Hypothesis (EMH)** — Fama's proposition that prices fully reflect all available information. The **weak form** says past prices contain no exploitable information, which is usually tested as the random walk hypothesis.
- **Random walk** — a series where each change is unpredictable from the past. The textbook signature of an efficient market.
- **Informational efficiency** — how completely and quickly a market's prices incorporate available information.
- **Adaptive Market Hypothesis (AMH)** — Lo's (2004) view that efficiency is not fixed but evolves as market participants and conditions change.
- **Integration order (d)** — how many times a series must be differenced to become stationary. I(0) = already stationary, I(1) = random walk.
- **Fractional integration, I(d)** — allowing `d` to be a non-integer, which captures behaviour "between" stationary and random walk.
- **Long memory** — dependence that decays slowly, so shocks influence the series for a long time without lasting forever.
- **Short memory** — dependence that dies out quickly.
- **Persistence** — how long a shock's effect lasts.
- **Anti-persistent** — a series that tends to reverse itself (H < 0.5).
- **Hurst exponent (H)** — a classic measure of long-run memory. H = 0.5 is a random walk, H > 0.5 persistent, H < 0.5 anti-persistent.
- **Local Whittle estimator** — a semiparametric method for estimating `d` from the behaviour of the series' spectrum near frequency zero, without specifying the full model.
- **Exact / Feasible Exact Local Whittle (ELW / FELW)** — refinements (Shimotsu 2010) that handle an unknown mean and a polynomial time trend, making the estimator usable on real economic data.
- **Semiparametric** — a method that specifies only part of the model (here, low-frequency behaviour) rather than the whole thing.
- **Bandwidth** — how many frequencies near zero the estimator uses. Too few gives noisy estimates; too many introduces bias. Set to 0.6 here.
- **Spectrum / frequency domain** — a way of describing a time series by how much of its variation occurs at each speed of oscillation, rather than by its values over time.
- **Type I / Type II processes** — two technical conventions for defining fractionally integrated processes, differing in how they handle the pre-sample past.
- **Rolling window** — re-estimating a quantity on a moving fixed-length slice of data to see how it changes over time.
- **Market integration** — the degree to which geographically separate markets behave as a single market.
- **Structural break** — a point at which a statistical relationship changes.
- **Law of one price** — identical goods should trade at the same price everywhere, allowing for transport costs.
- **FCVAR (Fractionally Cointegrated VAR)** — a cointegration framework allowing fractional integration orders. Mentioned in a footnote here, not used.
- **Benchmark vs regional crude** — a benchmark (WTI, Brent) is a globally referenced price; a regional crude (Bonny Light, Tapis) primarily serves local demand.
