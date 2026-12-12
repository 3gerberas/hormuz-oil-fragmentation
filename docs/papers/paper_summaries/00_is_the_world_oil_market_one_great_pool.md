# Is the World Oil Market "One Great Pool"?

> **Identity check (THS-16, 28 Sep 2026): confirmed.** `docs/papers/precedented_papers/00_is_the_world_oil_market_one_great_pool.pdf` is **Weiner (1991) itself**, the JSTOR scan of *The Energy Journal* 12(3): 95–107. It is the paper the proposal (§14) said was missing. It is *not* the Rodriguez & Williams paper (summary 07) or the Weiner reply (summary 04), which carry similar titles.
>
> **Two things in this paper differ from how the folder's other summaries describe it.** See "Corrections to the secondary sources" below. Read them before writing Chapter 2 §2.1.

---

## Citation

- **Title:** Is the World Oil Market "One Great Pool"?
- **Author:** Robert J. Weiner, Department of Economics, Brandeis University, and Business-Government Center, Kennedy School of Government, Harvard University. Funded by the US Department of Energy; an earlier version was presented at the 10th IAEE International Meeting, Luxembourg, July 1988.
- **Year:** 1991
- **Source:** *The Energy Journal*, Vol. 12, No. 3, pp. 95–107. International Association for Energy Economics. JSTOR stable URL: `http://www.jstor.org/stable/41322430`
- **Predecessor:** Brandeis University Discussion Paper (Weiner 1990), which holds the raw data and the correlations of price *levels*.
- **Position in the debate:** the opening move. Adelman (1984) asserted the "one great pool"; Weiner (1991) is the first systematic empirical test of it and finds *regionalization*. Rodriguez & Williams (1993) and Weiner (1993) are the later exchange.

---

## Plain-language summary

Adelman said the world oil market is like the ocean: a shock anywhere moves prices everywhere. Weiner says nobody had ever checked. He defines a market as *unified* if a supply or demand change among any participants registers among all buyers and sellers, and *regionalized* as the opposite. He then tests it two ways on monthly landed (c.i.f.) prices of the same crude delivered to four import regions (US, Japan, northern Europe, southern Europe), January 1980 to March 1987. First, he correlates month-on-month percentage price changes across regions for each crude. The correlations are often low (for Mexican Isthmus, US–Japan is -0.01). Second, because common shocks can create correlation without a shared market, he fits a switching regression borrowed from Spiller & Huang (1986). In it the two regions' price gap either sits exactly at the transport ("transactions") cost, meaning arbitrage is binding and the regions are one market, or sits inside that cost, meaning arbitrage is not profitable and the regions are separate. The estimated probability of being separate is high for many pairs. He concludes the market is "by no means unified" and offers price discrimination by exporters as the likely reason. The policy point is that SPR drawdowns, IEA sharing and Japan's supplier diversification only make sense if markets are regionalized.

---

## Research question

**Is there one global crude oil market, or a set of regional ones, judged by how prices move?**

The stakes are policy, not theory. Weiner lists four policies that silently assume regionalization: keeping the benefit of SPR drawdowns at home, supplier diversification (Japan), "secure vs insecure" import sourcing and tariffs that exempt Western Hemisphere producers, and IEA emergency sharing. If the market is unified, none of them helps, because a disruption raises the price for every importer whatever its supplier mix.

---

## Key points

1. **Definition first.** *Unified* means changes register everywhere. It does **not** mean equal prices. A 10% shock in one region of a unified market gives 10% everywhere (p.98). *Regionalization* is the opposite.
2. **Trade flows are explicitly rejected as the criterion.** Weiner shows the shift in US import shares from the Middle East (31% in 1980, 20% in 1986) and then says such changes "cannot tell us whether there is one, unified world oil market", citing Stigler & Sherwin (1985): two regions can be one market with no trade between them if trade *could* start when prices change. Markets are defined by where prices are determined (p.97).
3. **Crude-specific comparisons.** Correlations are computed one crude at a time across importing regions, to avoid quality differences producing spurious low correlations. Logs of landed prices are used so changes are percentages.
4. **Levels are set aside, changes are used.** Correlations of price *levels* are high but so is serial correlation, so he calls them "meaningless" and uses month-to-month log changes. There is **no unit-root or cointegration testing** anywhere in the paper.
5. **Why monthly.** Transport takes about 2–4 weeks, landed prices are monthly, long-term contract prices adjust monthly, and 30 days is the realistic horizon for SPR or IEA decisions (p.99). Weiner concedes the market might be integrated at three months but not at one.
6. **Correlation is not enough, so a regression.** High correlation can come from common shocks (a global demand boom, an OPEC-wide cut). The switching regression asks a sharper question: does the price gap ever sit at the arbitrage boundary?
7. **The model** (p.104), with prices in logs, $p_2 - p_1$ the gap, $\beta$ the log transactions cost, $\lambda$ the probability the pair is unified:

   - Unified, with probability $\lambda$: $p_2 - p_1 = \beta + v$
   - Regionalized, with probability $1 - \lambda$: $p_2 - p_1 = \beta - u$, with $u > 0$ unobserved and half-normal

   Estimated by maximum likelihood on the mixture $\sum \log[\lambda f_1 + (1-\lambda) f_2]$. The paper's Table 2 reports the estimated cost ($/bbl) and "probability the two regions are in different markets".
8. **The result:** a "surprisingly high degree of regionalization". The market is "by no means unified", and the explanation offered is exporter price discrimination, supported by anecdotes (Mexico uses different pricing formulae for Far East, European and North American buyers).
9. **He flags his own weakness.** The likelihood is often very flat in $\beta$ and $\lambda$, so quite different parameter values fit almost as well, and 96 observations are "not enough to distinguish among nonlinear models with great accuracy".

---

## Methods, step by step

### Step 1: Correlation of log price changes

For each crude and each pair of importing regions, correlate month-on-month percentage changes in landed price, January 1980 to March 1987. Check the serial correlation of the changes too (the right-hand column of Table 1). Pairs with minimal trade are left blank.

Selected Table 1 values (verified against the printed table, p.100–101):

| Crude | Pair | Correlation |
|---|---|---|
| Mexican Isthmus | US–Japan | -0.01 (not significant) |
| Mexican Isthmus | US–southern Europe | 0.71 |
| Mexican Isthmus | Japan–southern Europe | 0.24 |
| Nigerian Bonny Light | northern–southern Europe | 0.82 |
| Saudi Light | northern–southern Europe | 0.79 |
| U.K. generic | US–northern Europe | 0.84 |
| Saudi Light | US–Japan | 0.20 (not significant) |

Reading rule Weiner gives: 0.9 very high, 0.5 moderate, 0.1 very low. The pattern is not uniformly low: North Sea and European pairs are high, US–Japan pairs are low.

### Step 2: Rule out the other explanations for low correlation

He lists them himself: period length (monthly may be too short), measurement error (three data sources, some monthly averages "based on as little as one cargo"), and transport-cost artefacts. On the last he argues transport is a small share of the landed price and tanker capacity was in excess in the 1980s, and checks that lagging the distant destination by a month gives *lower* correlations than the contemporaneous ones.

### Step 3: Switching regression by maximum likelihood

Assume $v \sim N(0, \sigma_v^2)$ and $u$ half-normal, independent and serially uncorrelated. Four parameters ($\beta$, $\lambda$, $\sigma_u$, $\sigma_v$) are estimated jointly. No constraints were imposed, and nearly all $\lambda$ estimates land in $[0,1]$.

---

## Data

- **Landed (c.i.f.) monthly crude prices by importing region**, in logs. Regions: US, Japan, northern Europe, southern Europe.
- **Sources:** US Energy Information Administration, Petroleum Association of Japan, International Energy Agency.
- **Crudes:** Mexican Isthmus, Nigerian Bonny Light, Saudi Light, U.K. generic, Indonesia generic; Soviet Urals appears in Table 1 only.
- **Sample:** January 1980 to March 1987 (Table 1 caption). Raw data are in Weiner (1990), not in this paper.
- These are **actual import prices from cargoes**, not exchange settlements and not assessments. The paper does not use futures prices at all.

---

## Results

- **Correlations (Table 1):** wide spread. Very low for US–Japan on Mexican Isthmus (-0.01) and Saudi Light (0.20, not significant); high for European pairs (0.79–0.84 for Saudi Light, Bonny Light and U.K. generic). Serial correlation of changes is mostly low but reaches 0.55 for Bonny Light (northern Europe) and Indonesia (Japan), which is not "low".
- **Switching regression (Table 2):** transactions costs mostly $0.66–$1.72/bbl, "the plausible range of a dollar or two". Two large ones: $3.71 (Isthmus, Japan–southern Europe) and $2.45 (Isthmus, northern–southern Europe).
- **Headline in the text:** "11 out of 23" region-pairs are in different markets more than half the time, and "19 out of 23" at least a quarter of the time. Southern Europe "stands out" as fluctuating independently.
- **Conclusion:** the world market is "far from completely unified", "not one great pool". Weiner's own hedge: "whether they actually do make sense depends on much more than whether the world crude oil market is unified".

---

## Limitations

1. **The text's counts do not match the printed tables.** Table 2 as printed has **20** region-pairs, of which **10** have estimated $\lambda > 0.5$ and **16** have $\lambda \ge 0.25$. The text says 11 of 23 and 19 of 23. Table 1 also has 20 pairs. (Checked against the page images, not just the text layer.) Quote the table, not the prose, or cite "about half".
2. **A likely mislabelled row.** Table 2's Indonesia panel has an entry in the northern–southern Europe column (cost $1.18, $\lambda$ 0.89), but Table 1's Indonesia panel has only US–Japan, and Table 1 has a Soviet Urals panel (northern–southern Europe) that Table 2 lacks. That entry probably belongs to Urals. This is an inference, not confirmed.
3. **$\lambda$ estimates above 1.** Table 2 has 1.07 (Bonny Light) and 1.14 (Saudi Light), both impossible as probabilities. The text says "nearly all lie between zero and one".
4. **Sample length is stated two ways.** Table 1 covers January 1980 to March 1987 (87 months); the regression section says "a maximum of 96 (eight years of monthly data)".
5. **Flat likelihood.** By Weiner's own account several quite different $(\beta, \lambda)$ fit almost equally well. The reported $\lambda$ has no standard errors or confidence intervals. Under this thesis's own pre-registered rule (every reported number has an SE or CI), none of Table 2 could be quoted as a precise estimate.
6. **No unit-root or cointegration testing.** The log gap $p_2 - p_1$ is treated as if stationary without a test, and correlating differenced series discards the long-run information cointegration uses. This is my assessment of the method, not a claim Weiner makes. Weiner (1993, summary 04) argues instead that cointegration cannot answer his question, because it is silent on the short run.
7. **Landed, monthly-averaged, three-source prices.** Some monthly values rest on one cargo; the three agencies may construct averages differently.
8. **Price discrimination is asserted, not tested.** The evidence is anecdotal (trade press, PIW stories about formula differences).

---

## Math difficulty

**Medium.** The correlation half is easy. The switching regression needs a mixture likelihood with a half-normal term, which is the only hard object.

| Concept | Effort |
|---|---|
| Correlation, serial correlation, log differences | easy |
| Transactions-cost arbitrage bound | easy (economic idea, one line of algebra) |
| Two-regime mixture likelihood (Spiller & Huang 1986) | medium |
| Half-normal and normal composed error | medium |

---

## Replicability

**The correlation half: yes. The switching regression: partly, and not to the paper's numbers.**

- **Data:** the three source series are not free or convenient in landed-price form for 1980–87. Weiner (1990) has the raw data but is a discussion paper. Not reproducible to the decimal.
- **Method:** the mixture likelihood is a short custom function (`scipy.optimize`); the flat likelihood means results will depend on starting values.
- **What is useful instead:** re-running the *idea* on today's futures (see the next section) is cheap and needs no landed prices.

---

## Relevance to this thesis

**High for Chapter 2 §2.1 and for the conceptual framing of the threshold chapter. Low for the empirical design.**

- **Definitions to cite as the source.** "Unified" = shocks register everywhere; it is not the same as equal prices. Chapter 2 can define *fragmentation* as Weiner's regionalization, with the caveat that "no cointegration" alone does not establish it (which is already a §7 rule).
- **The switching regression is a conceptual ancestor of the thesis band-TAR / M-TAR (Q2b).** Both say the price gap moves freely inside a band set by the cost of arbitrage and is pinned at the boundary otherwise. Weiner's $\lambda$ (probability the pair is regionalized) corresponds informally to the share of observations in TAR's inner regime, and his $\beta$ to the band edge. The differences matter: in TAR the regime is observed through a lagged threshold variable, in Weiner it is latent; TAR estimates a band width with bootstrap CIs, Weiner has no CIs. Frame the connection as "same economics, different estimator", not as equivalence.
- **Arbitrage-cost benchmark.** Weiner reports $0.66–$1.72/bbl typical transport costs in the 1980s. It is a historical anchor when comparing an estimated band with war-risk insurance plus freight in 2026, alongside the $1.15/bbl figure in summary 07.
- **Corrects the frame for the R&W exchange** (below), which Chapter 2 should present accurately.
- **Horizon argument supports the frequency choice.** His 2–4 week transport-time argument for monthly data has a mirror image here: physical rerouting around Hormuz takes weeks, so adjustment in a daily or weekly futures system may be slow. That is a reason to report several lag orders (already a §7 rule) rather than only the SIC winner.
- **Do not use it for numbers.** Its estimates come from landed prices in 1980–87, have no standard errors, and the printed counts do not reconcile.
- **Bibliography:** cite as `weiner1991pool` (entry added to `reports/thesis/refs.bib`). Adelman's "one great pool" quotation is given here as *The Energy Journal*, July 1984, p.5; Adelman (1984) itself is still not in the folder, so cite it through Weiner or obtain it.

### Corrections to the secondary sources

| Where | What it says | What the primary source says |
|---|---|---|
| Summary 07 (Rodriguez & Williams), key point 1 | Weiner "defines regionalization as absent trade in specific crudes, finds absent trade, and concludes regionalization" (their charge of circularity) | Weiner 1991 explicitly says trade-flow changes "cannot tell us" whether the market is unified (p.97, citing Stigler & Sherwin). He defines it by *price co-movement* and uses trade only to blank out pairs with minimal trade. R&W's second complaint, that he treats single crude grades as markets, **is** accurate: his correlations are crude by crude. So present the circularity charge as R&W's characterisation, not as a fact about Weiner 1991. |
| Summary 04 (Weiner 1993) | Weiner (1991) used "averages of all transactions for oil actually imported, both through spot purchases and ongoing contracts" | That wording is Weiner's 1993 description. This paper says only "landed (c.i.f.) prices", monthly averages, from EIA, PAJ and IEA. Consistent, but 1993's phrase is not in 1991. |
| Summary 03 (Fattouh) | Weiner (1991) found regionalization "using correlations and a switching regression" | Confirmed. |
| Proposal §14 and detailed plan §9 | "Not in the folder. Obtain it" | Now in the folder; update both at the next plan revision. |

---

## Glossary

- **Unified market** — a market where a supply or demand change among any participants registers among all buyers and sellers, as price and trade-flow changes or as excess demand where prices are rigid. Weiner's term for "one great pool".
- **Regionalization** — the opposite of unification: regions can be hit by shocks that do not register elsewhere.
- **Landed price (c.i.f.)** — the price of crude delivered at the importer's port, including cost, insurance and freight.
- **Transactions (arbitrage) cost** — freight, insurance and other costs of moving oil between two regions. A price gap larger than this triggers shipments; a smaller one does not.
- **Price discrimination** — charging different buyers different prices for the same product, which is only sustainable if buyers cannot resell to each other.
- **Serial correlation** — correlation of a series with its own past values.
- **Switching regression** — a model where each observation comes from one of two regression equations, with the regime unobserved and estimated as a probability.
- **Half-normal distribution** — a normal distribution truncated at zero; used here for $u > 0$, the amount by which the gap sits inside the arbitrage band.
- **SPR** — the US Strategic Petroleum Reserve.
- **IEA sharing agreement** — the International Energy Agency's emergency oil-sharing system.
- **Stigler & Sherwin (1985)** — "The Extent of the Market": regions belong to one market if potential trade disciplines prices, even without actual trade.
