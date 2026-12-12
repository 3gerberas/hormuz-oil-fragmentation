# Visibility graph analysis of crude oil futures markets: Insights from the COVID-19 pandemic and Russia-Ukraine conflict

---

## Citation

- **Title:** Visibility graph analysis of crude oil futures markets: Insights from the COVID-19 pandemic and Russia-Ukraine conflict
- **Authors:**
  - **Yan-Hong Yang** — SILC Business School, Shanghai University
  - **Ying-Lin Liu** (corresponding) — School of Financial Technology, Shanghai Lixin University of Accounting and Finance
  - **Ying-Hui Shao** (corresponding) — School of Statistics and Information, Shanghai University of International Business and Economics
- **Date:** **arXiv:2310.18903v3 [q-fin.ST], 12 June 2024** (preprint dated 13 June 2024; v1 was October 2023)
- **Source:** arXiv preprint, marked **"Preprint submitted to Elsevier"** — target journal not named. Check for a published version.
- **Funding:** Shanghai Planning Office of Philosophy and Social Science (2022EJB006)
- **Keywords:** Crude oil futures, Visibility graph, Network structure, COVID-19 pandemic, Russia-Ukraine conflict
- **Field:** **econophysics / complex networks**, not econometrics.

---

## Plain-language summary

This paper converts price series into networks and then studies the networks. The trick is the **visibility graph**: imagine the price series drawn as a bar chart, and stand on top of each bar. Two bars are "connected" if you can see one from the other without any intervening bar blocking the line of sight. Do that for every pair, and a time series becomes a network of nodes and edges. The shape of that network — how many connections each point has, how tightly clustered they are, whether highly connected points attach to other highly connected points — is then read as a description of the market's behaviour. The authors do this for WTI, Brent and Shanghai (SC) crude futures from the SC launch in March 2018 to July 2023, at daily, 5-minute, 15-minute and 30-minute frequencies, splitting the sample around COVID-19 and the Russia-Ukraine invasion. Their findings: all three markets produce networks with power-law degree distributions, strong clustering (~0.7), small-world structure, and complex assortative mixing. WTI and Brent behave almost identically; Shanghai behaves differently, which they attribute to its distinct trading mechanics. COVID-19 flattened Shanghai's assortativity to nearly zero, while WTI and Brent were most disturbed during the Russia-Ukraine period.

---

## Research question

**How did the COVID-19 pandemic and the Russia-Ukraine conflict affect the network topology of the WTI, Brent and Shanghai crude oil futures markets, and how do the emerging Shanghai market and the established Western benchmarks differ?**

Why the authors think it matters:

- Crude oil price volatility transmits risk to foreign exchange, equity and other markets.
- The literature on COVID-19 and oil is large but concentrated on WTI and Brent; Shanghai is under-studied.
- The Russia-Ukraine conflict is not intrinsically energy-centric but resonated through crude markets via sanctions and supply fears.
- **The claimed novelty: this is the first study to analyse the Shanghai crude oil market through a visibility graph.**
- The stated contribution is methodological: examining crisis effects "through the lens of network topology evolution", offering "a fresh perspective for risk mitigation".

---

## Key points

1. **Visibility graphs turn a price series into a network**, so complex-network tools (degree, clustering, path length, assortativity) can be applied to financial time series.
2. **Degree distributions follow a power law** with scaling exponent **α between 2 and 3.5** across most graphs.
3. **Clustering coefficients are consistently around 0.7** (peak 0.7442) at every frequency and in every subsample — a very stable structural feature.
4. **Clustering coefficient falls as node degree rises**, and 1/c is positively linear in k: low-degree nodes sit in dense local cliques.
5. **All graphs satisfy the small-world property**: high clustering plus average shortest path length growing like ln N.
6. **Complex (non-monotone) assortative mixing**: the average nearest-neighbour degree falls with k, then rises to a critical value, then falls again.
7. **WTI and Brent track each other closely; Shanghai does not**, which the authors attribute to SC's distinct trading mechanics.
8. **The assortativity coefficient r is the most informative single statistic** for crisis response.
9. **⚠ The two crises hit the markets differently:** COVID-19 drove **Shanghai's** daily assortativity almost to zero (0.0205 and 0.0611 for the two SC price series), while **WTI and Brent** had their lowest r during the **Russia-Ukraine** subsample. In the **short run** (5/15/30-minute data around each event), both events affected all three markets similarly.

---

## Methods, step by step

### Step 1 — Building the visibility graph

Given a price series `P = {(t₁,p₁), …, (t_n,p_n)}`, two points `(t_i, p_i)` and `(t_j, p_j)` are connected by an edge if every intermediate point `(t_k, p_k)` satisfies:

```
p_k < p_j + (p_i − p_j) · (t_j − t_k)/(t_j − t_i)
```

- Each time point becomes a **node**
- An **edge** exists between two nodes if no bar in between blocks the straight line of sight between the tops of their bars
- The result is an **undirected graph** G(V, E)

*Intuition:* draw the series as a bar chart. Stand on the top of each bar. You can "see" another bar's top if nothing between them blocks the view. A tall isolated spike sees a long way and gets many connections; a point buried between higher neighbours sees very little.

The method comes from **Lacasa et al. (2008)**, and it has the property that structure in the time series (trends, volatility clustering, extremes) shows up as structure in the network.

### Step 2 — Degree distribution

The **degree k** of a node is the number of edges attached to it. The paper plots the degree distribution on log-log axes and fits a **power law**:

```
P(k) ~ k^{−α}
```

A straight line on log-log axes indicates a power law. A power-law degree distribution means most nodes have few connections while a small number have very many — a "scale-free" network. Measured **α ranges from about 2 to 3.5**.

### Step 3 — Clustering coefficient

For a single node:

```
c_i = 2·E_i / ( k_i·(k_i − 1) )
```

- `E_i` = number of edges that exist **among node i's neighbours**
- `k_i` = node i's degree
- `k_i(k_i−1)/2` = the number of edges that *could* exist among those neighbours

So `c_i` is **the fraction of a node's neighbours that are also connected to each other** — "do my friends know each other?", between 0 and 1.

The global coefficient is the average:

```
C = ⟨c_i⟩ = (1/N)·Σ_i c_i
```

### Step 4 — Small-world property

Two conditions (Watts & Strogatz 1998):

1. Clustering coefficient C is high (satisfied: ~0.7).
2. Average shortest path length grows only logarithmically with network size:

```
L(N) ∝ ln N ,     where    L(N) = [1/(N(N−1))] · Σ_{i≠j} d(i,j)
```

- `d(i,j)` = the shortest number of steps between nodes i and j

*Intuition:* "small world" = highly clustered locally, yet any two points reachable in few steps — the "six degrees of separation" structure. In a price series, it implies efficient information transfer.

### Step 5 — Mixing pattern and assortativity

**Average nearest-neighbour degree ⟨k_nn | k⟩**: for nodes of degree k, the average degree of their neighbours. Rising with k = assortative (hubs attach to hubs); falling = disassortative (hubs attach to peripheral nodes).

**Newman's assortativity coefficient:**

```
r = [ M⁻¹·Σ_i j_i·k_i − (M⁻¹·Σ_i ½(j_i + k_i))² ] / [ M⁻¹·Σ_i ½(j_i² + k_i²) − (M⁻¹·Σ_i ½(j_i + k_i))² ]
```

- `j_i`, `k_i` = the degrees of the two nodes at the ends of edge i
- `M` = number of edges
- **r is the Pearson correlation between the degrees of connected nodes, ranging from −1 to +1**

`r > 0`: similar-degree nodes connect (assortative). `r < 0`: dissimilar connect (disassortative). `r ≈ 0`: no pattern.

In price terms, high r means price points with similar "visibility" characteristics tend to be linked — i.e. similar pricing behaviour clusters together. **r ≈ 0 means that structure has dissolved**, which is how the paper reads Shanghai's COVID-19 result.

### Step 6 — Sample splitting

**Daily data, four subsamples** around the two crises:

| Subsample | Period |
|---|---|
| Sub1 | 26 Mar 2018 – 30 Dec 2019 (pre-COVID) |
| Sub2 | 31 Dec 2019 – 23 Feb 2022 (COVID) |
| Sub3 | 24 Feb 2022 – 31 Dec 2022 (Russia-Ukraine) |
| Sub4 | 1 Jan 2023 – 20 Jul 2023 (after) |

**High-frequency data, five one-month windows** — three "normal" and two "crisis":

| Window | Period | Character |
|---|---|---|
| M1 | 1–30 Dec 2019 | normal (pre-COVID) |
| **M2** | **31 Dec 2019 – 30 Jan 2020** | **COVID onset** |
| M3 | 25 Jan – 23 Feb 2022 | normal (pre-invasion) |
| **M4** | **24 Feb – 25 Mar 2022** | **invasion** |
| M5 | 1–31 Jan 2023 | normal (after) |

**This before/after paired-window design is clean and is the most transferable thing in the paper.**

---

## Data

- **Markets:** WTI, Brent, and Shanghai INE (SC). SC is included twice — **SC-SP (settlement price)** and **SC-CP (closing price)** — for the daily analysis.
- **Source:** the **Wind database** (Chinese commercial data provider).
- **Frequencies:** daily, 5-minute, 15-minute, 30-minute.
- **Period:** **26 March 2018 – 20 July 2023.**
- **Contracts:** front-month futures, spliced into continuous closing price series.
- **⚠ Data gaps:** the 5/15/30-minute SC series are **missing 26 Mar 2018 – 3 Sep 2019 and 3 Jul 2021 – 5 Dec 2021** "due to data availability".
- **Currency:** WTI and Brent in USD, SC in **RMB — not converted.**
- **Observation counts (daily, whole sample):** SC 1,293; WTI 1,373; Brent 1,375. At 5-minute frequency: SC 63,034; WTI 378,723; Brent 361,046.
- **Software:** not stated.

---

## Results

**Descriptive statistics (Table 1), daily, whole sample:**

| | SC-SP (CNY) | WTI (USD) | Brent (USD) |
|---|---|---|---|
| Observations | 1,293 | 1,373 | 1,375 |
| Mean | 469.3 | 66.1 | 71.0 |
| Maximum | 805.0 | 124.8 | 129.5 |
| **Minimum** | 203.9 | **−13.1** | 19.5 |
| Std. Dev. | 126.02 | 19.59 | 19.50 |
| ADF p-value | 0.575 | 0.446 | 0.527 |

All series are **non-stationary** (ADF fails to reject a unit root everywhere) and **non-normal** (Jarque-Bera rejects at 5% throughout). Note WTI's minimum of −13.1 — the paper discusses the April 2020 negative settlement of **−$37.63**, though the figure in the table is the front-month continuous series value.

**Global clustering coefficient C and assortativity r (Table 2), daily:**

| | Sub1 | Sub2 (COVID) | Sub3 (Ukraine) | Sub4 | Whole |
|---|---|---|---|---|---|
| **SC-SP** C | 0.7229 | 0.6649 | 0.7203 | 0.7152 | 0.6873 |
| **SC-SP** r | 0.2473 | **0.0205** | 0.1208 | 0.1746 | 0.1106 |
| **SC-CP** C | 0.7282 | 0.6776 | 0.7205 | 0.7306 | 0.7001 |
| **SC-CP** r | 0.1475 | **0.0611** | 0.1645 | 0.1190 | 0.1103 |
| **WTI** C | 0.7020 | 0.6797 | 0.7352 | 0.7308 | 0.6898 |
| **WTI** r | 0.2632 | 0.1219 | **0.1062** | 0.1753 | 0.1782 |
| **Brent** C | 0.7005 | 0.6747 | 0.7442 | 0.7291 | 0.1799 |
| **Brent** r | 0.1657 | 0.1080 | **0.0762** | 0.1642 | 0.6873 |

*(Note: the Brent "Whole" column appears to have C and r transposed in the source table — C = 0.1799 and r = 0.6873 are inconsistent with every other cell. Treat those two values as a typesetting error.)*

**5-minute assortativity (Table 2, Panel B):**

| | M1 | M2 (COVID) | M3 | M4 (Ukraine) | M5 |
|---|---|---|---|---|---|
| SC r | −0.0615 | −0.1184 | 0.0675 | **0.2041** | 0.0162 |
| WTI r | 0.0441 | 0.0311 | 0.1421 | **0.3353** | 0.2476 |
| Brent r | 0.1470 | 0.0853 | 0.2080 | 0.1737 | 0.2416 |

**Main findings:**

1. **Power-law degree distributions** with α between 2 and 3.5 in most graphs.
2. **Clustering ≈ 0.7 everywhere**, peak 0.7442 — remarkably stable across markets, frequencies and regimes.
3. **Inverse relationship between clustering coefficient and node degree**, confirmed at all frequencies; crises have "negligible" effect on this relationship.
4. **Small-world property confirmed** — strong positive linear relation between ln N and L(N) at every frequency.
5. **Complex, non-monotone assortative mixing** — ⟨k_nn|k⟩ declines, rises to a critical value, then declines again.
6. **⚠ Asymmetric crisis impact in the long run:** COVID-19 drove **Shanghai's** daily assortativity to near zero (0.0205, 0.0611), i.e. "virtually nonexistent assortative mixing", while its Russia-Ukraine values were much less disturbed. For **WTI and Brent** the reverse holds: their **lowest** r values occur in the Russia-Ukraine subsample (0.1062 and 0.0762), with COVID-19 intermediate.
7. **Short-run symmetry:** at 5/15/30-minute frequency in the crisis windows M2 and M4, both events affected all three markets similarly, with **r rising** — price points more likely to link to others with similar pricing behaviour.
8. **WTI and Brent move together; SC deviates**, attributed to SC's distinct trading mechanics.

---

## Limitations

**Acknowledged by the authors:**

- A full understanding of the events' influence on market volatility "would require an expanded study considering other factors like price shifts, trading duration, volumes, and more."
- The method should be extended to other crude futures markets to verify universality.
- Future work should relate extreme events to network properties with more advanced statistical or machine learning methods.

**Additional ones worth noting:**

1. **⚠ Prices are not currency-converted.** SC is analysed in RMB while WTI and Brent are in USD. Visibility is a **scale-dependent** geometric property — it depends on the actual numerical heights of the bars — so comparing network statistics between a series with mean 469 and series with means 66 and 71 is not obviously meaningful. Since SC's differences are the paper's headline finding, this is a serious concern, and it is never discussed.
2. **⚠ The high-frequency SC series is missing about two of its five years** (Mar 2018 – Sep 2019 and Jul – Dec 2021). Visibility graphs are built on *sequences*; splicing across a 17-month gap creates spurious visibility links between points nearly two years apart. The paper acknowledges the gaps but does not say how they were handled.
3. **No statistical inference anywhere.** No standard errors, no confidence intervals, no formal tests that any two r values differ. The entire argument — that Shanghai's r of 0.0205 in Sub2 is meaningfully lower than 0.2473 in Sub1 — rests on comparing point estimates.
4. **Subsamples have very different lengths** (432, 519, 210, 132 daily observations for SC), and network statistics such as assortativity and average path length are known to be sensitive to network size. No size correction or normalisation is reported.
5. **Power-law fitting is not done rigorously.** Clauset, Shalizi & Newman (2009) — cited in the reference list — is the standard reference precisely because fitting power laws by eye on log-log axes is unreliable. No goodness-of-fit test or comparison with alternative distributions (lognormal, stretched exponential) is reported.
6. **The economic interpretation is thin.** What it means economically for assortativity to fall from 0.25 to 0.02 is asserted rather than derived, and the network statistics are not connected to any standard financial quantity (volatility, liquidity, spreads).
7. **Trading mechanics are invoked but not modelled.** SC's difference is repeatedly attributed to "its unique trading mechanics" — daily price limits, different session structure, margin rules — but none of these enters the analysis.
8. **The clustering coefficient is essentially constant (≈0.7) in every condition**, which suggests it is a property of the visibility construction rather than of the market, and so carries little information.
9. **Not peer-reviewed** in this version, and the table transposition noted above went uncaught through three arXiv versions.

---

## Math difficulty

**Medium** — the individual formulas are simple, but the framework is an unfamiliar one.

| Concept | Effort |
|---|---|
| Visibility graph construction | **easy** — one inequality, and the intuition is immediate |
| Node degree, degree distribution | easy |
| **Power laws, scale-free networks, log-log fitting** | **medium** |
| Clustering coefficient | easy |
| Shortest path length, small-world property | medium |
| **Assortativity, average nearest-neighbour degree** | **medium** |
| Newman's assortativity coefficient | medium (it is a Pearson correlation in disguise) |
| ADF, Jarque-Bera | easy |
| Complex network theory generally | **medium-hard as a field**, easy to use at this level |

**There is no calculus, no stochastic processes, no measure theory, and no econometric asymptotics.** It is graph theory plus descriptive statistics. Conceptually it is the most *different* paper in the folder, but not the hardest.

---

## Replicability

**The daily analysis: yes, in about a week. The high-frequency analysis: no, because of the data.**

**Easy:**

- **The visibility graph algorithm is about 15 lines of Python**, or use the `ts2vg` package (fast C implementation, handles both natural and horizontal visibility graphs).
- **All network statistics are one-liners in `networkx`**: `degree_histogram`, `average_clustering`, `average_shortest_path_length`, `degree_assortativity_coefficient`, `average_neighbor_degree`.
- **Power-law fitting** is handled properly by the `powerlaw` package (which implements Clauset–Shalizi–Newman), and would be an improvement on the paper.
- **Daily WTI and Brent** are free from FRED; **daily SC** is free via `akshare` — exactly the sources the thesis relies on.

**Hard:**

- **5/15/30-minute data for all three markets comes from Wind**, a Chinese commercial terminal. Not obtainable.
- The high-frequency analysis is where the paper's most distinctive results sit (the M2/M4 short-run symmetry).
- `average_shortest_path_length` is O(N·E) and will be slow on graphs with hundreds of thousands of nodes; sampling would be needed at high frequency.

**What to simplify:** run the daily analysis only, on free data, and **add what the paper lacks** — bootstrap confidence intervals on r, size-matched subsamples, and proper power-law goodness-of-fit. That would be a genuinely better piece of work than the original, at a cost of about a week.

---

## Relevance to this thesis

**Low-to-medium. It is not the thesis's method and the thesis explicitly excludes this kind of approach — but it has one finding that is directly useful and one design element worth borrowing.**

### 1. ⚠ It is a direct precedent for the event study, on the previous shock

**This is the closest paper in the folder to the thesis's basic design**: take WTI, Brent and Shanghai, split the sample at a geopolitical shock with a known date, compute a structural statistic before and after, and compare across markets. The thesis does that with cointegration rank and adjustment coefficients; this does it with network topology. **The parallel is worth one paragraph in the literature review**, because it shows the event-study design is standard practice in the crude futures literature, and because the finding is relevant:

**Their result is that the Russia-Ukraine conflict disturbed WTI and Brent more than Shanghai, while COVID-19 disturbed Shanghai more than WTI and Brent.** That is a "differential sensitivity of the emerging Asian benchmark to global versus European-centred shocks" result. The thesis predicts the *opposite* asymmetry for 2026 — a Gulf-centred shock should hit the Gulf-linked Asian contract hardest. **Having a prior paper establish that these markets do respond asymmetrically to different shock types makes the hypothesis more credible, not less.**

### 2. It gives a citable structural difference between SC and the Western benchmarks

The paper's repeated finding that **WTI and Brent track each other closely while SC deviates**, "attributed to its distinct trading procedures", is a second independent source (alongside Yang & Zhou 2020 and Di et al. 2021 in the folder) for the claim that Shanghai is institutionally different. The thesis asserts this when justifying N ≥ 3 and when arguing that SC is the treatment variable. **More citations, less assertion.**

### 3. The paired crisis/normal window design is worth borrowing

The **M1–M5 design** — three normal one-month windows and two crisis one-month windows, with each crisis window immediately preceded by a matched normal window — is a clean way to isolate short-run effects. The event has **at least five candidate dates** (closure 2 Mar, reopening 8 Apr, re-restriction 19 Apr, MOU 17 Jun, re-escalation Sep) and it is not a single break.

**A matched-window design could sharpen the data chapter:** for each event date, compare a one-month window immediately before with the month immediately after, on the same statistic. It complements Bai-Perron (which finds breaks endogenously) by testing pre-specified dates directly, and it works in short samples where Bai-Perron struggles.

### 4. ⚠ Its currency problem is a warning for the data chapter

This paper compares network statistics computed on SC **in RMB** against WTI and Brent **in USD**, on a geometric measure that is scale-dependent, without comment. The thesis already flags the mirror-image problem: converting SC to USD embeds a second I(1) process (CNY/USD), so part of any cointegration found may be exchange rate rather than oil, and the defence is to run tests in both currencies and compare.

**This paper is a published example of the other horn of that dilemma — not converting, and thereby comparing incomparable scales.** Citing it as the reason for the currency robustness check turns a routine sensitivity analysis into a considered methodological choice.

### 5. It supplies references for the graph-theory strand the bibliography already touches

The proposal's §14 lists **Ji, Q. & Fan, Y. (2015), "Evolution of the World Crude Oil Market Integration: A Graph Theory Analysis", *Energy Economics*** under "Partial integration, nonlinearity". This paper is in the same tradition and updates it. The reason network methods are not used can be named: **network topology describes how a single series behaves, not whether two series share a long-run equilibrium.** Rank and adjustment coefficients answer the thesis question; degree distributions do not.

Useful references it supplies: **Lacasa et al. (2008)** (the original visibility graph, PNAS), **Newman (2002, 2003)**, **Watts & Strogatz (1998)**, **Clauset, Shalizi & Newman (2009)** on fitting power laws properly, and **Pan & Sun (2023)** on volatility leverage and spillover changes from the 2022 conflict — the last of which is relevant background for the 2022 validation case.

### 6. What it is NOT useful for

- No cointegration, no rank, no error correction, no market integration in the "one great pool" sense.
- The thesis excludes this kind of exploratory pattern-finding, and its governing principle is **one moving part**. Adding a network chapter would violate that.
- The statistics have no standard errors, which conflicts with the thesis requirement that every output have a standard error or critical value.

**This is literature-review material and a source of one design idea, not a method to adopt.**

---

## Glossary

- **Visibility graph (VG)** — a network built from a time series by connecting any two points whose tops can "see" each other without an intervening point blocking the line.
- **Node / vertex** — a point in a network; here, one time point.
- **Edge** — a connection between two nodes; here, mutual visibility.
- **Undirected graph** — a network whose edges have no direction.
- **Degree (k)** — the number of edges attached to a node.
- **Degree distribution P(k)** — how node degrees are spread across the network.
- **Power law** — a relationship of the form P(k) ~ k^{−α}; appears as a straight line on log-log axes.
- **Scaling exponent (α)** — the power-law slope. Lower α = more extreme hubs.
- **Scale-free network** — one with a power-law degree distribution: most nodes have few links, a few have very many.
- **Clustering coefficient (c_i)** — the fraction of a node's neighbours that are also connected to each other.
- **Global clustering coefficient (C)** — the average of c_i over all nodes.
- **Triadic closure** — the tendency for two nodes with a common neighbour to be connected.
- **Shortest path length d(i,j)** — the fewest steps between two nodes.
- **Average shortest path length L(N)** — the mean over all node pairs.
- **Small-world property** — high clustering combined with short average path lengths (L growing like ln N). Implies efficient information transfer.
- **Assortative mixing** — the tendency of nodes to connect to others with similar degree.
- **Disassortative mixing** — the opposite: hubs connect to peripheral nodes.
- **Assortativity coefficient (r)** — Newman's measure, the Pearson correlation between the degrees of connected nodes; from −1 to +1. **r ≈ 0 means no degree-based structure at all.**
- **Average nearest-neighbour degree ⟨k_nn | k⟩** — the mean degree of the neighbours of nodes with degree k; rising with k indicates assortativity.
- **Complex network** — a network with non-trivial topological structure, as opposed to a regular lattice or a purely random graph.
- **Econophysics** — the application of statistical-physics methods to economic and financial data.
- **Front-month contract** — the nearest-to-expiry futures contract, normally the most liquid.
- **SC-SP / SC-CP** — the Shanghai contract's settlement price and closing price series, analysed separately.
- **Wind database** — a Chinese commercial financial data provider, the domestic analogue of Bloomberg or Refinitiv.
- **ADF test / Jarque-Bera test** — tests for a unit root, and for normality.
- **Multifractal analysis** — a related econophysics method, cited repeatedly here, that characterises how a series' scaling properties vary across scales.
