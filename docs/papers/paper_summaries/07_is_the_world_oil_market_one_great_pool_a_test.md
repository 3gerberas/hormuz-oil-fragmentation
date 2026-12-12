# Is the World Oil Market "One Great Pool"? A Test

> **⚠ Identity check — read this first.** The file name matches Weiner's famous 1991 paper "Is the World Oil Market 'One Great Pool?'" (*The Energy Journal* 12(3): 95–107), but **this PDF is not Weiner's paper**. It is the **Rodriguez & Williams (1993) reply** to Weiner, published in *Energy Studies Review*. Weiner's original is cited inside it as a reference. **Update (THS-16): Weiner (1991) is now in the folder as paper 0; see summary `00_`.** Note that the primary source does not define regionalization by absent trade, contrary to key point 1 below; see the corrections table in summary 00.

---

## Citation

- **Title:** Is the World Oil Market "One Great Pool"? A Test
- **Authors:** A.E. Rodriguez and Mark D. Williams — both economists at the **US Federal Trade Commission**, Washington. (The paper carries the standard disclaimer that the opinions are the authors' and not the FTC's.)
- **Year:** 1993
- **Source:** *Energy Studies Review*, Vol. 5, No. 2, 1993, pp. 121–130. Printed in Canada. Includes a French-language abstract.
- **Position in the debate:** this is one entry in the 1991–94 exchange between Weiner on one side and Rodriguez & Williams (and Adelman) on the other. The proposal's §14 lists the whole exchange under "The 1993–94 exchange".

---

## Plain-language summary

In 1984 Adelman said the world oil market is "one great pool" — a shock anywhere moves prices everywhere. In 1991 Weiner said no, oil markets are regional. This paper is two economists from the US Federal Trade Commission telling Weiner he is wrong, on two counts. First, conceptually: Weiner's definition of "regional" is circular. He defines regionalization as a lack of trade in *specific* crude grades between regions, observes little such trade, and declares regionalization proven — but that only matters for policy if it creates market power, which is a question for antitrust-style market definition, not trade flows. Second, empirically: the authors take monthly spot prices for four marker crudes (WTI, Brent, Alaskan North Slope, Dubai Fateh) over 1982–1992 and test whether they move together in the long run. The prices are highly correlated (0.90–0.95) and Johansen's test finds **three cointegrating relationships among four series** — the maximum possible — which they read as strong support for a single world market. Their policy punchline: an oil import tariff on only some suppliers would not reduce US dependence on foreign oil, because other suppliers would simply take their place.

---

## Research question

**Do the prices of the world's marker crude oils share a long-run equilibrium relationship — and if so, does that refute Weiner's claim that crude oil markets are regionalized?**

Underneath sits a second, methodological question: **what is the right definition of a "market" for judging energy policy?** The authors argue for the antitrust definition — *the smallest set of products and smallest geographic area over which a hypothetical monopolist could profitably impose a small but significant and non-transitory price increase* (the standard from the 1992 US Horizontal Merger Guidelines; the conventional benchmark price rise is 5% or 10%).

Why it matters: several energy policies presuppose regional markets to be effective.

- **Strategic Petroleum Reserve (SPR) drawdowns** — Weiner argues that the more regionalised the world market, the smaller the spillover of an SPR release to other regions, hence the greater the price reduction at home.
- **Supplier diversification and "secure vs insecure" supply policies** — Weiner says these make no sense in an integrated market.
- **Oil import tariffs** — only bite if crude cannot simply be re-routed.

---

## Key points

1. **Weiner's argument is tautological** (a point they credit to Adelman's 1992 comment): he defines regionalization as absent trade in specific crudes, finds absent trade, and concludes regionalization.
2. **Weiner's product market is too narrow.** He treats individual crude grades (Isthmus, Bonny Light, Saudi Light) as if each were its own antitrust market. Crudes are substitutes for one another, so this is not a defensible market definition.
3. **Arbitrage need not occur in the same grade.** If the WTI–Brent differential widens, the correcting flow can come from Mexican Isthmus, South American, North African, Texan or Canadian crude — not necessarily Brent. Weiner's binary region-and-grade comparisons miss this.
4. **Formula pricing ties the whole system together.** Most crudes are priced by formula off marker crudes, so showing that markers share a long-run relationship effectively shows that the system does.
5. **Physical trade is not required for market integration** (citing Stigler & Sherwin 1985): regions can discipline each other's prices without any cargo moving.
6. **Transport costs are small relative to the antitrust threshold.** Moving Mexican Isthmus from Northern Europe to the US averaged **$1.15/bbl** against an average landed cost of **$28.90/bbl** — about 4%, so a 5% price rise would make arbitrage profitable. For Saudi Light transport costs are ~6% of landed cost, so Saudi Light might not arbitrage a 5% move, but Isthmus certainly would.
7. **Empirically: r = 3 among four markers**, plus pairwise correlations of 0.896–0.949.
8. **Policy conclusion:** a US import tariff exempting Canada and Mexico would raise little revenue and would not cut reliance on foreign oil, because untaxed barrels would simply be diverted into the US.
9. **A careful caveat:** they explicitly do *not* claim to show whether producers have *global* market power. Even one great pool can be manipulated by a cartel. They test only whether markets are *regional*, which is a necessary precondition for regional market power.

---

## Methods, step by step

### Step 1 — Correlation of price changes (the Stigler–Sherwin test)

Monthly log prices are deflated by the US GDP deflator, then logged, and the analysis is run on monthly **changes** in logs (i.e. growth rates).

**Table 1 — correlations of changes in log monthly marker crude prices (Jan 1981 – Dec 1992):**

| | Brent | Dubai | ANS | WTI |
|---|---|---|---|---|
| Brent | 1.000 | | | |
| Dubai | 0.904 | 1.000 | | |
| ANS | 0.903 | 0.916 | 1.000 | |
| WTI | 0.900 | 0.896 | 0.949 | 1.000 |

- Every pairwise null of *no correlation* is rejected at 5% (the critical sample correlation is 0.112).
- A joint test (Pindyck & Rotemberg 1990) that the whole correlation matrix equals the identity matrix gives `−2·log Λ = 806.2`, compared against a chi-square with (1/2)·p·(p−1) = 6 degrees of freedom. Here `Λ = |R|^{N/2}`, with `|R|` the determinant of the sample correlation matrix, `N` the sample size and `p` the number of series. Overwhelming rejection.

*Intuition:* if four prices were in separate markets, their month-to-month moves would not track each other this closely.

They note the standard criticism of correlation-based market definition (it implicitly assumes shocks are region-specific), but argue it still suffices to reject Weiner's implicit claim that regional prices are uncorrelated.

### Step 2 — Unit root tests

Augmented Dickey–Fuller tests on levels and first differences:

| Crude | ADF, levels | ADF, first differences |
|---|---|---|
| Brent | −2.5 | −9.8* |
| Dubai | −2.3 | −7.9* |
| ANS | −2.4 | −8.0* |
| WTI | −2.3 | −8.0* |

(* significant at 5%; asymptotic 5% critical value −3.41.)

Conclusion: all four series have a unit root in levels and are stationary in first differences — i.e. **I(1)**, the precondition for cointegration testing.

*Why this matters to their argument:* if a shock to one crude's price has permanent effects, and the same shock does not similarly affect another crude, the two are in different markets. Cointegration is the test of whether the permanent components are shared.

### Step 3 — Johansen cointegration test

They choose Johansen over Engle–Granger explicitly because with four series a pairwise-residual approach is inadequate. VAR lag order selected by both AIC and the Schwarz Criterion: **4 months**.

The underlying idea, in their notation: in a frictionless world, perfect (if not instantaneous) arbitrage would make log prices equal, e.g. `log(P^WTI_t) = log(P^Brent_t) + μ_t` with `μ_t` a zero-mean stationary process. Because transport costs, quality differentials and measurement error exist, they estimate a more general linear relationship and ask whether the residual `μ_t` is stationary.

- `μ_t` = the deviation from the long-run relationship. If it is stationary, the prices can diverge in the short run but must come back — that *is* cointegration.

**Likelihood ratio tests on the number of cointegrating relationships:**

| Null hypothesis | −2·ln(Q) | 90% | 95% | 99% |
|---|---|---|---|---|
| r ≤ 3 | 0.08 | 6.69 | 8.80 | 11.58 |
| r ≤ 2 | 41.50 | 15.58 | 17.84 | 21.96 |
| r ≤ 1 | 65.86 | 28.44 | 31.26 | 37.21 |
| r = 0 | 210.30 | 45.25 | 48.42 | 55.55 |

Result: reject r = 0, r ≤ 1 and r ≤ 2; fail to reject r ≤ 3. So **r = 3** with N = 4, leaving **one common stochastic trend** — the "one great pool" reading. The authors state this was their *prior expectation*.

---

## Data

- **Series:** monthly spot prices for four high-volume marker crudes: **WTI, Brent, Alaskan North Slope (ANS), Dubai Fateh**.
- **Period:** January 1982 – December 1992. (Table 1's header says January 1981, an inconsistency with the text's stated start of January 1982.)
- **Sources:** Brent and Dubai from the **US Department of Energy** for 1982–1990, updated to December 1992 from ***Oil Daily***; ANS and WTI from the **State of Alaska Department of Revenue**.
- **Why 1982 and not earlier:** most series exist back to 1971, but the spot market only expanded significantly from the early 1980s — until 1985 most traded oil moved under long-term contracts at OPEC official prices. By 1985 the spot market accounted for 80–89% of internationally traded oil.
- **Transformations:** deflated by the **US GDP deflator** (monthly series interpolated from quarterly figures using monthly CPI changes), then logged.
- **Software:** **not stated.**
- **Prices are spot, not futures**, and **monthly, not daily**.

---

## Results

1. **Correlations of monthly log price changes between 0.896 and 0.949** across all six marker pairs; joint independence rejected with a test statistic of 806.2 against a χ²(6).
2. **All four series are I(1)** by ADF.
3. **Three cointegrating relationships among four markers** (r = 3, one common trend) at 5%.
4. **Transport cost evidence:** Isthmus Northern Europe → US, $1.15/bbl against $28.90/bbl landed (~4%); Saudi Light ~6% of landed cost.
5. **Conclusion:** the marker crude prices share a long-run equilibrium relationship, most plausibly due to arbitrage, which supports Adelman's "one great pool" conjecture and undermines Weiner's regionalization claim.
6. **Policy:** an oil import fee that exempts Canada and Mexico would raise little revenue and not reduce foreign dependence; taxed suppliers would simply be swapped for untaxed ones unless the arbitrage in both crude and finished products were also blocked.

No returns, Sharpe ratios or forecast errors — this is a market-structure paper, not a trading paper.

---

## Limitations

**Acknowledged by the authors:**

- Correlation-based market definition is criticised in the literature because it implicitly assumes supply and demand shocks are region-specific.
- There is no agreed threshold for how high a correlation must be to imply the same market (they cite a suggestion of 0.5 as a rough qualitative benchmark).
- Prices in a single market will *not* differ exactly by transport costs, for at least four reasons they list: transport costs vary over time; stochastic demand and supply shocks create temporary divergences; refined product prices feed back into crude pricing; and quality mix, credit risk, quantity discounts, inventory and seasonality all cause price differences.
- **They do not test for global market power.** Even a unified world market can be manipulated by a cartel; their analysis cannot distinguish that.
- The product market may extend beyond crude to refined products and to inventories (storability implies intertemporal arbitrage), which they do not model.

**Additional ones worth noting:**

1. **r = 3 out of N = 4 is the maximum possible rank for I(1) series.** As the proposal argues about the Zanatta result, near-full rank from a trace test is a classic signature of **over-rejection**. That the authors state r = 3 was their *prior expectation* does not make the result more reliable — if anything it is a warning that the test was run to confirm a prior.
2. **Monthly data over 11 years is 132 observations** with a VAR(4) on four series — a lot of parameters for the sample size.
3. **Deflating by the GDP deflator injects a macroeconomic series into all four prices.** Any common trend in the deflator becomes a common trend in all four deflated prices, which biases toward finding cointegration. This is structurally the same problem as the CNY/USD rate contaminating the Shanghai series.
4. **No structural break testing.** The sample spans the 1986 price collapse and the 1990–91 Gulf War, either of which could shift the relationship. This is exactly the omission this thesis is built to address — and it was already an omission in 1993.
5. **No formal error-correction analysis.** They report the *number* of cointegrating vectors but not the vectors themselves, and no adjustment coefficients, so nothing is said about which price leads and which follows.
6. **Table header inconsistency** (January 1981 vs January 1982).
7. **The correlations are of changes, the cointegration is of levels** — two different questions, presented as mutually reinforcing without comment.
8. **The authors are advocates in a live policy dispute** (US oil import tariff), and are FTC economists arguing for an FTC-style market definition. The paper is a reply in an academic argument, not a neutral survey.

---

## Math difficulty

**Easy to Medium** — the easiest econometrics in the folder.

| Concept | Effort |
|---|---|
| Correlation matrices, likelihood ratio test on a correlation matrix | easy |
| Unit roots, ADF test | easy |
| I(1), stationarity | easy |
| Cointegration concept | easy — conceptually simpler here than anywhere else in the folder |
| Johansen procedure, cointegrating rank | medium |
| VAR lag selection by AIC/SC | easy |
| Antitrust market definition (the SSNIP test) | not mathematics at all — it is a legal-economic concept, and worth ten minutes of time |

There is no stochastic process theory, no filtering, no regime switching. The hardest object is the Johansen test itself.

**This paper is a good on-ramp**: it explains why cointegration answers a market-structure question, in plain economic language, without the modelling apparatus that FFR piles on top.

---

## Replicability

**Yes, in about three days — and a modernised version of it is a plausible chapter of the thesis.**

**Easy:**

- Four monthly spot price series, 1982–1992. Brent and WTI are free from FRED (`DCOILBRENTEU`, `DCOILWTICO`) back to 1987 and 1986 respectively; the World Bank Pink Sheet has monthly Brent/Dubai/WTI back decades. ANS is the awkward one, but it can be substituted.
- Deflating by a GDP deflator: FRED series, one line.
- Correlations, ADF tests, VAR lag selection, Johansen trace test: all `statsmodels`.

**Hard:**

- **Reproducing their exact numbers** is unlikely: the Department of Energy and Alaska Department of Revenue series they used are not the same as today's public series, and monthly spot assessments have been revised over the decades.
- **Alaskan North Slope** monthly spot prices for 1982–1992 are not conveniently available for free.

**What to simplify or change:**

1. Substitute Dubai (World Bank monthly) for ANS and run a three- or four-series system.
2. **Re-run their design with break tests.** Running Gregory–Hansen or Bai–Perron over 1982–1992 on the same four markers and asking whether their r = 3 survives break-adjustment would be a direct, cheap demonstration of the thesis's central methodological claim, on a dataset where the answer is not politically charged.
3. Report the cointegrating vectors and adjustment coefficients they omitted.

---

## Relevance to this thesis

**High — this is a founding document of the literature the thesis sits in, and it is also a template for the thesis design.**

- The thesis question — *"Did the 2026 Strait of Hormuz closure fragment the world crude oil market?"* — is a direct descendant of this exact dispute. The proposal's §14 lists this paper's context under "Origin of the hypothesis" (Adelman 1984, Weiner 1991) and "The 1993–94 exchange" (Rodriguez & Williams 1993; Weiner 1993; Rodriguez & Williams 1994; Weiner 1994).
- **It is the earliest paper in the folder to use exactly the thesis's method**: I(1) testing → Johansen → count the cointegrating rank → interpret N − r as the number of pools. The logical chain's Step 3 ("Rank counts the pools") is precisely this paper's argument, and this is where it can be cited as established practice.
- It supplies a **pre-war historical baseline**: r = 3 with N = 4 in 1982–1992. Set alongside Zanatta's r = 3 with N = 4 for 2018–2025 and FFR's r = 1 with N = 3 for 2018–2023, it gives a three-point historical series of rank estimates to discuss in the baseline chapter.
- It gives the **arbitrage-cost framing** the threshold "band of inaction" rests on. Their $1.15/bbl transport cost against $28.90/bbl landed cost — a ratio below the 5% antitrust threshold — is the 1993 version of the idea of validating an estimated threshold band against observable physical arbitrage costs (war-risk insurance plus freight). **This paper can be cited as precedent for comparing an econometric market-definition result against an independently observed cost.** That strengthens contribution ★4, because it shows the move is established, not novel-and-therefore-suspicious.
- It provides **caution about the thesis's own conclusions**: these authors expected r = 3 and found it, using a test now known to over-reject. Writing the decision rule before running the test is the right defence, and this paper is a citable illustration of why.
- **Reading note from the proposal:** it warns that at least one published survey misstates Gülen's findings, and instructs that originals be read. That caution applies here too — this file is *not* Weiner's paper, despite its title. A citation of Weiner (1991) must be to Weiner (1991).

---

## Glossary

- **"One great pool"** — Adelman's (1984) metaphor: the world oil market is a single integrated body, so a change anywhere quickly affects prices everywhere.
- **Regionalization** — Weiner's counter-claim: oil markets are geographically segmented, so supply or demand shocks in one area do not fully register in others.
- **Marker crude / benchmark crude** — a widely traded grade whose price other crudes are priced against by formula. Here: WTI, Brent, Alaskan North Slope, Dubai Fateh.
- **Formula pricing** — selling crude at a marker price plus or minus a differential, rather than at a separately negotiated price. It is the mechanism that ties the global price system together.
- **Spot market** — trading for immediate or near-term delivery, as opposed to long-term contracts.
- **Arbitrage** — buying where cheap and selling where dear, which forces prices back into line. "Market-defeating arbitrage" here means arbitrage that prevents a would-be regional market from being separate.
- **Antitrust market** — the smallest set of products and smallest geographic area over which a hypothetical monopolist could profitably impose a small but significant, non-transitory price increase (conventionally 5–10%). Also called the SSNIP test.
- **Economic market** — a group of buyers and sellers among whom prices tend to equalise. Not the same as an antitrust market.
- **Market power** — the ability to affect the price of a good rather than take it as given.
- **Product market / geographic market** — the "what" and the "where" of a market definition.
- **Stationary** — statistical properties constant over time.
- **Unit root** — the property that makes a series behave like a random walk, so shocks are permanent.
- **I(1)** — integrated of order one: non-stationary in levels, stationary after one difference.
- **ADF (Augmented Dickey–Fuller) test** — the standard test for a unit root.
- **Cointegration** — two or more I(1) series sharing a long-run relationship, so some linear combination of them is stationary.
- **Cointegrating vector** — the weights of that stationary linear combination.
- **Cointegrating rank (r)** — how many independent long-run relationships exist. With N series there are **N − r common stochastic trends**; r = N − 1 means a single trend, i.e. one pool.
- **Johansen procedure** — a full-system maximum-likelihood method for finding the cointegrating rank, appropriate when there are more than two series.
- **Engle–Granger** — the two-step alternative: regress one series on another and test the residual for a unit root. Requires choosing a dependent variable, which is why Johansen is preferred here.
- **VAR (vector autoregression)** — each variable regressed on lags of all variables; the starting point for the Johansen procedure.
- **AIC / Schwarz Criterion** — information criteria for choosing lag length; both suggested 4 months here.
- **GDP deflator** — a broad price index used to convert nominal prices into real (inflation-adjusted) ones.
- **Strategic Petroleum Reserve (SPR)** — a government crude oil stockpile held against supply disruptions.
- **Netback pricing / countertrading** — older mechanisms for linking contract crude prices to prevailing market conditions.
- **Distillates / finished products** — refined outputs (gasoline, jet fuel, asphalt). Their trade also links crude prices across regions.
