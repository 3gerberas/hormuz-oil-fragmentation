# Paper gap check (THS-16), 28 Sep 2026

**Question:** is paper 0 the paper we needed, and which other papers are still missing?

**Sources compared:** `docs/papers/precedented_papers/` (17 PDFs incl. `others/`; `01b` is an earlier version of paper 01), the "Papers to obtain" list ("list A"), the proposal's §14 bibliography, `reports/thesis/refs.bib`, the project's software stack and its pre-registered methods.

**How DOIs were obtained:** each was looked up in the Crossref API by title and author on 28 Sep 2026 and the returned title, journal, volume and pages were compared with the list's citation. Open PDFs were downloaded only from author homepages, the publisher, a central bank or an institute, and each file was opened and checked against its first page.

## 1. Paper 0

`00_is_the_world_oil_market_one_great_pool.pdf` is **Weiner (1991)**, "Is the World Oil Market 'One Great Pool'?", *The Energy Journal* 12(3): 95-107, DOI `10.5547/ISSN0195-6574-EJ-Vol12-No3-7` (JSTOR stable URL 41322430). It is the entry the proposal §14 and list A mark "not in the folder". Summary: `docs/papers/paper_summaries/00_is_the_world_oil_market_one_great_pool.md`.

## 2. Downloaded

Saved in `docs/papers/precedented_papers/to_read/` (gitignored, like the rest of that folder). Files are numbered 16-22, continuing from `others/` (which ends at 15), in the order they are needed, and named after the paper's title as in the rest of the folder. The version (working paper or journal) is in the Note column, not the filename. Nothing here is summarised yet.

| File | What it is | Note |
|---|---|---|
| `16_unpacking_the_hormuz_crisis_implications_for_energy_markets_and_the_energy_transition.pdf` | *Oxford Energy Forum* Issue 149, May 2026, "Unpacking the Hormuz Crisis: Implications for energy markets and the energy transition" (95 pp.), OIES | Chronology source, list A. |
| `17_short_term_energy_outlook_july_2026.pdf` | EIA, *Short-Term Energy Outlook*, July 2026 (56 pp.) | Chronology source, list A. |
| `18_closer_to_one_great_pool_evidence_from_structural_breaks_in_oil_price_differentials.pdf` | Plante & Strickler, "Closer to One Great Pool? Evidence from Structural Breaks in Oil Price Differentials", Federal Reserve Bank of Dallas Working Paper 1901 (60 pp.). DOI `10.24149/wp1901` | **Working-paper version, not the published article** (*Energy Journal* 42(2): 1-30, DOI `10.5547/01956574.42.2.mpla`). Cite the journal version; check the two agree before quoting numbers. |
| `19_residual_based_tests_for_cointegration_in_models_with_regime_shifts.pdf` | Gregory & Hansen (1996), *Journal of Econometrics* 70(1): 99-126 | Bruce Hansen's own homepage copy (scanned; no text layer). Not the Oxford Bulletin note that sits next to it on the same page. |
| `20_threshold_autoregression_with_a_unit_root.pdf` | Caner & Hansen (2001), *Econometrica* 69(6): 1555-1596 | Hansen's homepage copy of the published article (42 pp.). |
| `21_evaluating_interval_forecasts.pdf` | Christoffersen (1998), *International Economic Review* 39(4): 841-862 | Published version (22 pp., scanned). Copy hosted on Hansen's course page, so treat as a personal-use copy. |
| `22_efficient_tests_for_an_autoregressive_unit_root.pdf` | Elliott, Rothenberg & Stock, NBER Technical Working Paper 130, Dec 1992. DOI `10.3386/t0130` | **Working paper, not the 1996 *Econometrica* article** (DOI `10.2307/2171846`). Cite the journal version. |

## 3. List A: full citations, DOIs, and where to get each

"Paywalled" means the publisher wants payment; institutional library access may cover it. "Not fetched" means it could not be downloaded, with the reason.

| Full citation | DOI | Access |
|---|---|---|
| *Oxford Energy Forum* Issue 149, "Unpacking the Hormuz Crisis: Implications for energy markets and the energy transition" (introduction by B. Fattouh and M. Meidan), OIES, May 2026 | none; `https://www.oxfordenergy.org/wpcms/wp-content/uploads/2026/05/OEF-149.pdf` | **Downloaded** |
| IEA, *Oil Market Report*, March 2026 (and May 2026) | none; March: `https://www.iea.org/reports/oil-market-report-march-2026`. The May page URL is inferred from the same pattern and not confirmed | Not fetched: iea.org returns 403 to scripted requests. Open in a browser; whether the full report needs a subscription not checked |
| EIA, *Short-Term Energy Outlook*, July 2026 | none; `https://www.eia.gov/outlooks/steo/archives/jul26.pdf` | **Downloaded** |
| S&P Global Platts notes (2, 16, 20 Mar; 21 Apr 2026) | none | Paywalled; no public source found |
| Weiner, R.J. (1991), "Is the World Oil Market 'One Great Pool'?", *The Energy Journal* 12(3): 95-107 | `10.5547/ISSN0195-6574-EJ-Vol12-No3-7` | **In folder (paper 0)** |
| Plante, M. & Strickler, G. (2021), "Closer to One Great Pool? Evidence from Structural Breaks in Oil Price Differentials", *The Energy Journal* 42(2): 1-30 | `10.5547/01956574.42.2.mpla` (Dallas Fed WP 1901: `10.24149/wp1901`; SSRN: `10.2139/ssrn.3334609`) | **WP version downloaded**; journal version paywalled |
| Gülen, S.G. (1997), "Regionalization in the World Crude Oil Market", *The Energy Journal* 18(2): 109-126 | `10.5547/ISSN0195-6574-EJ-Vol18-No2-6` | Paywalled (SAGE) |
| Liu, L., Chen, C. & Wan, J. (2013), "Is world oil market 'one great pool'?: An example from China's and international oil markets", *Economic Modelling* 35: 364-373 | `10.1016/j.econmod.2013.07.027` | Paywalled (Elsevier) |
| Gregory, A.W. & Hansen, B.E. (1996), "Residual-based tests for cointegration in models with regime shifts", *Journal of Econometrics* 70(1): 99-126 | `10.1016/0304-4076(69)41685-7` | **Downloaded** |
| Bai, J. & Perron, P. (1998), "Estimating and Testing Linear Models with Multiple Structural Changes", *Econometrica* 66(1): 47-78 | `10.2307/2998540` | Paywalled; no author copy found |
| Bai, J. & Perron, P. (2003), "Computation and analysis of multiple structural change models", *Journal of Applied Econometrics* 18(1): 1-22 | `10.1002/jae.659` | Paywalled; no author copy found |
| Balke, N.S. & Fomby, T.B. (1997), "Threshold Cointegration", *International Economic Review* 38(3): 627-645 | `10.2307/2527284` | Paywalled; no author copy found |
| Caner, M. & Hansen, B.E. (2001), "Threshold Autoregression with a Unit Root", *Econometrica* 69(6): 1555-1596 | `10.1111/1468-0262.00257` | **Downloaded** |
| Enders, W. & Siklos, P.L. (2001), "Cointegration and Threshold Adjustment", *Journal of Business & Economic Statistics* 19(2): 166-176 | `10.1198/073500101316970395` | Paywalled; an SSRN working version exists (`10.2139/ssrn.62008`), not fetched |
| Fattouh, B. (2010), "The dynamics of crude oil price differentials", *Energy Economics* 32(2): 334-342 | `10.1016/j.eneco.2009.06.007` | OIES working-paper version already in folder (summary 03); cite the journal version |
| Reinsel, G.C. & Ahn, S.K. (1992), "Vector Autoregressive Models with Unit Roots and Reduced Rank Structure: Estimation, Likelihood Ratio Test, and Forecasting", *Journal of Time Series Analysis* 13(4): 353-375 | `10.1111/j.1467-9892.1992.tb00113.x` | Paywalled; no author copy found |
| Kupiec, P.H. (1995), "Techniques for Verifying the Accuracy of Risk Measurement Models", *The Journal of Derivatives* 3(2): 73-84 | `10.3905/jod.1995.407942` | Free Federal Reserve version (FEDS Working Paper 95-24): `https://fraser.stlouisfed.org/title/finance-economics-discussion-series-1491/techniques-verifying-accuracy-risk-measurement-models-717921`. **Not fetched**: the host refused the connection; open in a browser |
| Christoffersen, P.F. (1998), "Evaluating Interval Forecasts", *International Economic Review* 39(4): 841-862 | `10.2307/2527341` | **Downloaded** |
| Seo, B. (1998), "Tests for structural change in cointegrated systems", *Econometric Theory* 14(2): 222-259 | `10.1017/S0266466698142044` | Paywalled. Pages 222-259 confirmed, which resolves the ⚠ in proposal §14 |
| Hansen, H. & Johansen, S. (1999), "Some tests for parameter constancy in cointegrated VAR-models", *The Econometrics Journal* 2(2): 306-333 | `10.1111/1368-423X.00035` | Paywalled; no author copy found |

## 4. Gaps in list A itself

Found by comparing the plan and the pre-registered methods against list A. These are **open suggestions**; none has been added to the list.

**Named in the plan as important, but not on list A**

| Paper | DOI | Access | Why |
|---|---|---|
| Galay, G. (2019), "Are crude oil markets cointegrated? Testing the co-movement of weekly crude oil spot prices", *Journal of Commodity Markets* 16: 100088 | `10.1016/j.jcomm.2019.02.003` | Paywalled (Elsevier) | Proposal §14 calls it "the closest design template" but it is neither on list A nor in `refs.bib`. Plante & Strickler is also called the closest prior design, so one label is probably loose. Note the full title has a subtitle the proposal omits |
| Adelman, M.A. (1984), "International Oil Agreements", *The Energy Journal* 5(3): 1-10 | `10.5547/ISSN0195-6574-EJ-Vol5-No3-1` | Paywalled | Origin of "one great pool". Weiner quotes it (July 1984, p.5), so it can be cited through him |
| Rodriguez, A.E. & Williams, M.D. (1994), "The World Oil Market is 'One Great Pool:' A Response", *Energy Studies Review* 5(3) | `10.15173/esr.v5i3.310` | **Open access**: `https://journals.mcmaster.ca/esr/article/view/310`. Not fetched: the site shows a bot check, which I did not try to bypass. Download in a browser | Proposal §14 says "obtain if cited" |
| Ji, Q. & Fan, Y. (2016), "Evolution of the world crude oil market integration: A graph theory analysis", *Energy Economics* 53: 90-100 | `10.1016/j.eneco.2014.12.003` | Paywalled | Resolves the ⚠ in proposal §14: the year is **2016** (the old proposal's 2015 is wrong) |
| Gülen, S.G. (1999), "Regionalization in the World Crude Oil Market: Further Evidence", *The Energy Journal* 20(1): 125-139 | `10.5547/ISSN0195-6574-EJ-Vol20-No1-7` | Paywalled | Follow-up to Gülen 1997 |
| Kleit, A.N. (2001), "Are Regional Oil Markets Growing Closer Together?: An Arbitrage Cost Approach", *The Energy Journal* 22(2): 1-15 | `10.5547/ISSN0195-6574-EJ-Vol22-No2-1` | Paywalled | Arbitrage-cost approach; same idea as Weiner's transactions cost |
| Sauer, D.G. (1994), "Measuring Economic Markets for Imported Crude Oil", *The Energy Journal* 15(2): 107-123 | `10.5547/ISSN0195-6574-EJ-Vol15-No2-6` | Paywalled | Proposal gives only the volume; the title is from Crossref |

**A year to check.** The plan and `refs.bib` date Weiner's reply (in the folder, summary 04) 1993. Crossref dates *Energy Studies Review* 5(3), the issue holding both that reply and Rodriguez & Williams' "Response", **1994**; the folder's copy of Rodriguez & Williams' "A Test" prints "Vol. 5, No. 2, 1993", and the reply's scan does not print its own date. If Crossref is right, the proposal's "Weiner (1994)" **is the reply we already hold** and only Rodriguez & Williams (1994) is still missing. `refs.bib` carries a note for this.

**Method references that the pre-registered rules use but no bibliography lists**

The unit-root rule (decision D-008), the Johansen rank rule and the project's software stack name tests without a reference. These are standard and **cite-only**: you do not need to read them, but the final bibliography should list them.

| Method | Full citation | DOI |
|---|---|---|
| Johansen rank test | Johansen, S. (1988), "Statistical analysis of cointegration vectors", *Journal of Economic Dynamics and Control* 12(2-3): 231-254 | `10.1016/0165-1889(88)90041-3` |
| Johansen rank test | Johansen, S. (1991), "Estimation and Hypothesis Testing of Cointegration Vectors in Gaussian Vector Autoregressive Models", *Econometrica* 59(6): 1551-1580 | `10.2307/2938278` |
| Engle-Granger | Engle, R.F. & Granger, C.W.J. (1987), "Co-Integration and Error Correction: Representation, Estimation, and Testing", *Econometrica* 55(2): 251-276 | `10.2307/1913236` |
| ADF | Dickey, D.A. & Fuller, W.A. (1979), "Distribution of the Estimators for Autoregressive Time Series With a Unit Root", *Journal of the American Statistical Association* 74(366): 427-431 | `10.1080/01621459.1979.10482531` |
| PP | Phillips, P.C.B. & Perron, P. (1988), "Testing for a unit root in time series regression", *Biometrika* 75(2): 335-346 | `10.1093/biomet/75.2.335` |
| DF-GLS | Elliott, G., Rothenberg, T.J. & Stock, J.H. (1996), "Efficient Tests for an Autoregressive Unit Root", *Econometrica* 64(4): 813-836 | `10.2307/2171846` |
| KPSS | Kwiatkowski, D., Phillips, P.C.B., Schmidt, P. & Shin, Y. (1992), "Testing the null hypothesis of stationarity against the alternative of a unit root", *Journal of Econometrics* 54(1-3): 159-178 | `10.1016/0304-4076(92)90104-Y` |
| Zivot-Andrews (via `arch`) | Zivot, E. & Andrews, D.W.K. (1992), "Further Evidence on the Great Crash, the Oil-Price Shock, and the Unit-Root Hypothesis", *Journal of Business & Economic Statistics* 10(3): 251-270 | `10.1080/07350015.1992.10509904` |
| Stationary bootstrap (via `arch`) | Politis, D.N. & Romano, J.P. (1994), "The Stationary Bootstrap", *Journal of the American Statistical Association* 89(428): 1303-1313 | `10.1080/01621459.1994.10476870` |
| Minimum-variance hedge ratio (Ch 6) | Ederington, L.H. (1979), "The Hedging Performance of the New Futures Markets", *The Journal of Finance* 34(1): 157-170 | `10.1111/j.1540-6261.1979.tb02077.x` |

Free working versions exist for two of these (not fetched): Zivot & Andrews as Cowles Foundation Discussion Paper 944, `https://cowles.yale.edu/sites/default/files/files/pub/d09/d0944.pdf` (the server returned a web page, not the PDF, to a scripted request); DF-GLS as the NBER working paper already downloaded above.

## 5. What already covers Johansen

The textbook *Machine Learning for Algorithmic Trading* (MLAT, Ch. 9) covers Johansen and Engle-Granger at the practitioner level (proposal §14). That is enough to run the tests; it is not a citable source for the method.

## 6. Not done here (yours, per THS-16's acceptance criteria)

THS-16 has two acceptance criteria: "Alerts active" and "Request list sent". This PR closes neither.

- **Alerts** (Scholar / SSRN / RePEc for "Hormuz", "Iran war oil", "crude benchmark cointegration") need personal accounts.
- **Request list**: the "Paywalled", "Not fetched" and "not found" rows in sections 3 and 4, plus whichever gaps you accept. Drafting and sending the request is yours.
