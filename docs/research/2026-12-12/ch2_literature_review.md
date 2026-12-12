# Chapter 2, sections 2.1 to 2.8: source review

THS-123. Two questions: are the 46 sources cited in sections 2.1 to 2.8 correct and do they say what
they are cited for, and which methods or claims in those sections carry no source although a
standard one exists. Search was metadata and abstracts only (Crossref, OpenAlex, arXiv). No PDF was
downloaded or opened, so "fits" below means the abstract supports the attribution, not that the full
text was checked. `refs.bib` has not been changed.

## 1. Candidate sources for the gaps (weighted table)

Grade: A should be cited, B worth citing, C optional. "In refs.bib" means the entry already exists
and only a citation would be added.

| Grade | Author year | Short title | Where in Chapter 2 | Access | DOI |
|---|---|---|---|---|---|
| A | Andrews 1993 | parameter-instability | 2.4.4 sup-Wald; 2.7.2 sup-F with trimming | paywalled | [10.2307/2951764](https://doi.org/10.2307/2951764) |
| A | Hansen 1996 | nuisance-not-identified | 2.4.4 "exists only under the alternative"; 2.8.4 bootstrap of the threshold sup-Wald | paywalled | [10.2307/2171789](https://doi.org/10.2307/2171789) |
| A | Obstfeld and Taylor 1997 | commodity-points | 2.3.3 band of inaction, 2.8 opening | OA | [10.1006/jjie.1997.0385](https://doi.org/10.1006/jjie.1997.0385) |
| A | Bai 1997b | change-point | 2.7.2 interval for a break date (see section 2.2, first row) | OA | [10.1162/003465397557132](https://doi.org/10.1162/003465397557132) |
| A | MacKinnon, Haug and Michelis 1999 | (in refs.bib) | 2.6.4 trace test "its own critical values" | OA | already cited in ch5:117 |
| B | Davies 1977 | nuisance-alternative | 2.4.4, the original statement of the problem | paywalled | [10.2307/2335690](https://doi.org/10.2307/2335690) |
| B | Berk 1974 | autoregressive-spectral | 2.4.5 long-run variance from an autoregression | OA | [10.1214/aos/1176342709](https://doi.org/10.1214/aos/1176342709) |
| B | Dunn 1961 | multiple-comparisons | 2.4.7 Bonferroni correction | paywalled | [10.1080/01621459.1961.10482090](https://doi.org/10.1080/01621459.1961.10482090) |
| B | MacKinnon 1996 | numerical-distribution | 2.5.3 Dickey-Fuller critical values; 2.6.6 residual-based critical values | OA | [10.1002/(SICI)1099-1255(199611)11:6<601::AID-JAE417>3.0.CO;2-T](https://doi.org/10.1002/(SICI)1099-1255(199611)11:6%3C601::AID-JAE417%3E3.0.CO;2-T) |
| B | Lütkepohl 2005 | (in refs.bib) | 2.6.3 VAR and VECM | book | not cited in Chapter 2 yet |
| B | Protopapadakis and Stoll 1983 | (in refs.bib) | 2.3.1 law of one price, tested on futures | paywalled | not cited in Chapter 2 yet |
| B | Kleit 2001 | (in refs.bib) | 2.3.3 transaction costs as the test of integration | paywalled | cited in ch3 only |
| C | Dixon and Mood 1946 | sign-test | 2.4.7 sign test | paywalled | [10.1080/01621459.1946.10501898](https://doi.org/10.1080/01621459.1946.10501898) |
| C | Cook 1977 | influential-observation | 2.4.7 leaving one observation out | paywalled | [10.1080/00401706.1977.10489493](https://doi.org/10.1080/00401706.1977.10489493) |
| C | Andrews and Monahan 1992 | prewhitened-HAC | 2.4.5, alternative to Berk | paywalled | [10.2307/2951574](https://doi.org/10.2307/2951574) |
| C | Kiefer and Vogelsang 2005 | fixed-b | 2.7.1 statistic poor in a short sample, simulated instead | OA | [10.1017/S0266466605050565](https://doi.org/10.1017/S0266466605050565) |
| C | Leamer 1983 | con-out-of-econometrics | 2.4.7 specification search | JSTOR | AER 73(1), 31-43; Crossref returns only a 2026 reprint, DOI not confirmed |
| C | Abadie, Diamond and Hainmueller 2015 | comparative-politics | 2.4.6 placebo test in time | paywalled | [10.1111/ajps.12116](https://doi.org/10.1111/ajps.12116) |

Not proposed: Sims 1980 for the VAR (Lütkepohl, already in `refs.bib`, covers it), Holm 1979 (no
DOI; Dunn is the usual Bonferroni citation), Simonsohn et al. 2020 (another field).

Each abstract was read against its sentence. Andrews 1993 and Hansen 1996 are the two sources a
referee is most likely to ask for, because the thesis rests on sup-Wald tests and their p-values.

## 2. Verification of the 46 sources cited in sections 2.1 to 2.8

Method: each DOI was resolved on Crossref (title, year, venue, volume, pages) and its abstract fetched from OpenAlex where one exists;
entries without a DOI were searched on Crossref by title and author. Each abstract was then set against the Chapter 2 sentence that
cites it. No PDF was downloaded or opened, so "fits" means the abstract supports the attribution, not that the claim was checked
against the full text.

### 2.1 Metadata

| Result | Keys |
|---|---|
| DOI resolves to the cited work, title and year match (28) | akaike1974new, bai1997estimating, bai1998estimating, balke1997threshold, davison1997bootstrap, di2021shanghai, dickey1979distribution, elliott1996efficient, engle1982autoregressive, engle1987cointegration, fattouh2010dynamics, granger1974spurious, gregory1996residual, johansen1988statistical, johansen1991estimation, kwiatkowski1992testing, ljung1978measure, newey1987simple, perron1989great, phillips1987time, phillips1988testing, phillips1990asymptotic, politis1994stationary, reinsel1992vector, schwarz1978estimating, stock1987asymptotic, white1980heteroskedasticity, zivot1992further |
| Matches, cosmetic difference only (2) | bai2003computation (Crossref "issued" 2002 is the online date; volume 18, 2003, pp. 1-22, as cited); weiner1991pool (quotation marks differ) |
| Found, DOI missing from refs.bib (3) | caner2001threshold: 10.1111/1468-0262.00257; mertzanis2026inflation: 10.2139/ssrn.6728704; hamilton1994time: 10.1515/9780691218632 (reissue DOI, optional) |
| Year confirmed (1) | weiner1993reply: Crossref dates it to 1994, but that is its online date; the journal's own page gives "Vol. 5 No. 3 (1993)" and a citation date of 1993, so refs.bib is right. DOI 10.15173/esr.v5i3.312 can be added |
| Not indexed in Crossref, not verified here (4) | fattouh2026shock, tchilinguirian2026brentdubai (Oxford Energy Forum), pasula2023benchmark (arXiv; lookup rate-limited), yang2020transmission (lookup rate-limited) |
| Web sources, not re-checked today (7) | aljazeera2026closed, aljazeera2026control, eia2026chokepoints, eia2026steo, ice2026brent, ine2024crudemanual, spglobal2023midland |
| Book, no abstract (1) | hull2017options |

### 2.2 Does each abstract fit what Chapter 2 cites it for?

All abstracts available fit their attribution: AIC and SIC (Akaike, Schwarz), the portmanteau test (Ljung and Box), ARCH (Engle 1982),
White's covariance, the Bartlett-weighted HAC (Newey and West), the stationary bootstrap (Politis and Romano), Dickey-Fuller, PP,
DF-GLS (Elliott, Rothenberg and Stock), Perron's break argument, Zivot-Andrews, cointegration (Engle and Granger), Johansen's rank
test, super-consistency (Stock), the residual-based tests (Phillips and Ouliaris), Gregory-Hansen, Phillips's Z_t, the Bai-Perron
search and its computation. Three points:

| Severity | Where | Point |
|---|---|---|
| Medium (plausible, not confirmed) | 2.7.2 (ch2 "Each date comes with an interval"), also ch5:251. ch3:328 cites it for the sequential test, which is correct | `bai1997estimating` is "Estimating Multiple Breaks One at a Time" (Econometric Theory 13, 1997), a paper on sequential estimation that also derives limiting distributions. The code builds the interval from "Bai 1997, equation 2.4" (`core_lib/bai_perron.py:239-268`), which matches the usual source of break-date intervals, Bai (1997), "Estimation of a Change Point in Multiple Regression Models", Review of Economics and Statistics 79(4). Which paper is meant cannot be settled without the papers. |
| Low | 2.5.3 | "the critical values of Dickey and Fuller (1979)": that paper derives the distributions; the familiar tables are Fuller's (1976), and the software uses MacKinnon's response surfaces. |
| Low | 2.5.2 | Engle and Granger (1987) is cited beside Granger and Newbold (1974) for spurious regression; the abstract is about cointegration and error correction. The pairing is defensible (they discuss it) but Granger and Newbold alone carries the claim. |

Also found: `caner2001threshold` lacks the DOI that Crossref has (10.1111/1468-0262.00257), and
`mertzanis2026inflation` has an SSRN DOI (10.2139/ssrn.6728704) that could be added.

## 3. What was not done, and why

- No separate bibliography files were written: this repository keeps reports in
  `docs/research/<date>/` and the bibliography in `reports/thesis/refs.bib`.
- No full text was read. The point on Bai (1997) cannot be closed from abstracts.
- The seven web sources and four sources outside Crossref were not re-checked today.

## 4. Search log

Crossref `works/{doi}` for the 30 DOIs; Crossref `query.bibliographic` for the entries without a DOI
and the classic sources; OpenAlex `works?search=` by method term (not by author) for 15 gaps: sup
test with an unknown break date, nuisance parameter only under the alternative, autoregressive
long-run variance, Bonferroni, specification search, sign test, influential observations, Monte
Carlo tests, placebo in time, transaction-cost bands, law of one price, break-date intervals,
Dickey-Fuller critical values, VAR, fixed-b; OpenAlex `works/doi:{doi}` for abstracts. Two queries
(influential observations, Monte Carlo tests) returned nothing on OpenAlex and were resolved on
Crossref by title.
