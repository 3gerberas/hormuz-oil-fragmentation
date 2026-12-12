# Bibliography check: entries in `refs.bib` carrying a VERIFY note

THS-69. Nothing in `reports/thesis/refs.bib` was edited; what changes is decided separately.

## How this was done, and its limit

The shell's outbound proxy refused every bibliographic host (Crossref, OpenAlex, doi.org, arXiv API, IDEAS, ScienceDirect, the McMaster ESR site): HTTP 403 on CONNECT, recorded as a policy denial in the proxy status. A direct page fetch could not resolve `api.crossref.org` or `prod-mulpress.lib.mcmaster.ca` either. To use those hosts, they would have to be allowed in the network settings.

Every fact below therefore comes from web search, which returns summaries of RePEc (IDEAS and EconPapers), EconBiz, publisher and repository pages. These are secondary records, not the publisher page or the DOI landing page, and no PDF was opened. The "Source" lines give the page that carried each fact. Where a fact rests on one summary only, the section says so. No access barrier was bypassed.

## Summary

There are 20 entries with a VERIFY note (26 lines contain the word, because some notes are repeated in comments or sit in the file header).

| Key | Verdict | One-line finding |
|---|---|---|
| fanelli2026hmm | correct as follows | Journal of Banking and Finance 188 (2026), art. 107714, DOI 10.1016/j.jbankfin.2026.107714 (single-source) |
| fattouh2010dynamics | matches | Energy Economics 32(2), 334-342, 2010 confirmed; journal text not read, so the question stays open |
| weiner1993reply | could not verify | year 1993 or 1994 not settled from what was reachable |
| di2021shanghai | correct as follows | author order is Zhang, Di, Farnoosh in both the HAL and Energy records; DOI 10.1016/j.energy.2021.120050 |
| liao2012spread | correct as follows | working paper confirmed (3rd IAEE Asia conference); the 2014 article has the same three authors, so likely the published version, but not proven |
| kejriwal2010testing | matches | citation confirmed; the Sup-Wald content is confirmed from the working-paper abstract |
| kupiec1995techniques | could not verify | volume and pages seen in secondary lists; issue number and DOI not confirmed |
| christoffersen1998evaluating | matches | volume, issue, pages and DOI all confirmed |
| reinsel1992vector | matches | title, volume, issue, pages and DOI all confirmed |
| sauer1994measuring | matches | page end still disputed (107-123 or 107-124); first name Douglas confirmed |
| gulen1997regionalization | matches | volume, issue, pages confirmed; abstract says the market is unified |
| gulen1999further | matches | title "Further Evidence" confirmed; Fattouh's "Further Results" is the odd one out |
| kleit2001regional | matches | volume, issue, pages, DOI confirmed |
| liu2013pool | matches | authors, volume, pages, DOI confirmed |
| plante2019closer | matches | published version confirmed; the quoted counts were not checked |
| balke1997threshold | matches | pages 627-645 per IDEAS; the EconBiz 646 is the lone dissent |
| hammoudeh2008threshold | matches | all records agree on 79-96 |
| caporin2019persistence | correct as follows | add DOI 10.1016/j.eneco.2018.08.022; volume and pages confirmed |
| galay2019cointegrated | matches (partly) | volume and DOI confirmed; article number 100088 and what the paper finds not confirmed |
| lutkepohl2005new | could not verify | section 4.3 confirmed as order selection; section 2.1.1 and the book DOI not confirmed |

Counts: 20 entries; matches 13 (one of them only partly), correct as follows 4, could not verify 3, blocked 0 as an outcome (but the blocked hosts above are why several items stop at secondary sources).

---

## fanelli2026hmm

VERIFY note: "a Journal of Banking and Finance version is claimed but unconfirmed; cite the arXiv v3 until found".

Found: the search results say the paper is published in the Journal of Banking and Finance, volume 188 (2026), article 107714, DOI 10.1016/j.jbankfin.2026.107714, in a special issue on commodity and energy markets, open access under CC BY 4.0. Authors Viviana Fanelli (Foggia), Claudio Fontana and Francesco Rotondi (Bocconi). The arXiv entry 2309.00875 carries the same title, last revised February 2026. Sources: https://research.unipd.it/handle/11577/3609998 , https://iris.unibocconi.it/handle/11565/4083016 , https://arxiv.org/abs/2309.00875v3 .

Question answered? Yes, a published version exists, but the DOI and article number come from one search summary and were not seen on the publisher page. Confirm the DOI before switching the entry from the arXiv v3 to the journal. Also check whether the text quoted in the thesis from v3 is unchanged in the journal version.

Verdict: correct as follows (journal article, JBF 188, 107714, 2026).

## fattouh2010dynamics

VERIFY note: "journal version of OIES WPM 36 (2008). The held file is the working paper, and every figure quoted in the literature review was checked against it, not against the journal text".

Found: Fattouh, B., "The dynamics of crude oil price differentials", Energy Economics 32(2), 334-342, 2010; a 2008 OIES working paper of the same title exists. The paper uses the Caner-Hansen two-regime threshold autoregression. Sources: https://econpapers.repec.org/RePEc:eee:eneeco:v:32:y:2010:i:2:p:334-342 , https://www.oxfordenergy.org/?p=28336 . The DOI was not shown in the results.

Question answered? No. Whether the quoted figures survive in the journal text needs the journal text. The bibliographic fields match.

Verdict: matches (fields); the content question is open.

## weiner1993reply

VERIFY note: "Crossref (DOI 10.15173/esr.v5i3.312) dates ESR 5(3) 1994, not 1993; the paper's own page footer reads Vol. 5, No. 3, 1993, which the text follows".

Found: the article page exists (title, DOI 10.15173/esr.v5i3.312, pages in the reply's text around 225-228, which fits the bib's 225-230). A search summary describes Rodriguez and Williams as "(1993)", which supports 1993 for the same volume, but another record (INIS) gives their response as pp. 231-235 of the same issue. I could not read the McMaster page's date field. Sources: https://prod-mulpress.lib.mcmaster.ca/esr/article/view/312 , https://inis.iaea.org/records/0bkhc-wk768 .

Question answered? No. The 1993 against 1994 conflict stays unresolved. A cited 1993 will match the footer; Crossref says 1994.

Verdict: could not verify (year). The author can keep 1993 and say so, or take 1994 from the DOI record.

## di2021shanghai

VERIFY note: "author order differs between the HAL preprint and the article".

Found: both RePEc records, the HAL post-print (hal-03151102) and the Energy article (vol. 223, 2021, art. 120050), list the authors as Qi Zhang, Peng Di, Arash Farnoosh. I found no record with Di first. Journal DOI 10.1016/j.energy.2021.120050. The bib has Di first and omits the DOI. Sources: https://ideas.repec.org/a/eee/energy/v223y2021ics0360544221002991.html , https://ideas.repec.org/p/hal/journl/hal-03151102.html .

Question answered? Partly. The two RePEc records agree on Zhang first, so the difference in the note was not reproduced; a first-hand look at the HAL PDF and the publisher page would close it. Note that the thesis text and the project rules say "Di et al. (2021)"; if the order becomes Zhang, Di, Farnoosh, the in-text citation becomes "Zhang et al." and the key may want renaming.

Verdict: correct as follows (authors Zhang, Di, Farnoosh; add DOI).

## liao2012spread

VERIFY note: a published article with a similar subtitle exists, "Liao, Lin and Huang, Applied Economics Letters 21(4): 235--241, 2014 ... settle whether it is this paper before citing".

Found: the working paper "The Story behind the Wider Spread between WTI and Brent: Are Crude Oil Market Globalized or Regionalized?" by Huei-Chu Liao, Ho-Chuan Huang and Shu-Chuan Lin was presented at the 3rd IAEE Asia conference (Source: https://eneken.ieej.or.jp/3rd_IAEE_Asia/pdf/paper/018p.pdf ). The published article is Liao, Lin and Huang, "Are crude oil markets globalized or regionalized? Evidence from WTI and Brent", Applied Economics Letters 21(4), 235-241, 2014, DOI 10.1080/13504851.2013.851766 (Sources: https://econpapers.repec.org/RePEc:taf:apeclt:v:21:y:2014:i:4:p:235-241 , https://ideas.repec.org/a/taf/apeclt/v21y2014i4p235-241.html ). The published abstract uses a quantile unit root test with structural breaks and finds universally mean-reverting differentials, supporting globalisation. A fragment of the working paper reads as finding regionalisation in the lower quantiles, so the two may conclude differently. The conference year (2012 in the bib) was not seen.

Question answered? Partly. Same three authors and the same question, so the article is very probably the later version, but the titles and the headline conclusion differ, so a reader should not assume they are the same paper. The bib's "Working paper" journal field should name the conference. The bib gives Liao, Huang, Lin (matching the working paper).

Verdict: correct as follows (conference paper, IAEE Asia; the 2014 article is a separate, related record).

## kejriwal2010testing

VERIFY note: "matched to the proposal's 'Sup-Wald test for cointegrated systems' by author, year and test type; confirm against the original".

Found: Kejriwal and Perron, JBES 28(4), 503-522, 2010 confirmed. The working-paper abstracts derive the limiting distribution of the Sup-Wald test for multiple structural changes in cointegrated regressions, and propose a sequential procedure. Sources: https://econpapers.repec.org/RePEc:pur:prukra:1216 , https://www.econbiz.de/Record/testing-for-multiple-structural-changes-in-cointegrated-regression-models/10004994222 . DOI 10.1198/jbes.2009.07220 was not shown.

Question answered? The match by test type is plausible (Sup-Wald, cointegrated regressions). That this is the paper the proposal means is the author's call, because the proposal's wording cannot be read from here. Note that this is a single-equation regression test; whether it applies to a three-variable system is a design question, not a bibliographic one.

Verdict: matches (citation); confirmation of the proposal's intent left to the author.

## kupiec1995techniques

VERIFY note: "metadata from Crossref; formulas checked by simulation and a secondary source, original text not read".

Found: R documentation cites "Kupiec, P., Techniques for Verifying the Accuracy of Risk Management Models, Journal of Derivatives, Vol. 3, 1995, pp. 73-84". The Federal Reserve Board has a discussion paper of the same period, FEDS 95-24, titled "Techniques for verifying the accuracy of risk measurement models", published in the central-bank conference volume. The issue number (2) and DOI 10.3905/jod.1995.407942 were not seen. Sources: https://econpapers.repec.org/RePEc:fip:fedgfe:95-24 , https://search.r-project.org/CRAN/refmans/segMGarch/html/kupiec-methods.html .

Question answered? No. Note the title wording: journal citations in secondary lists say "Risk Management Models" while the bib and the Fed paper say "Risk Measurement Models". Check the journal's own title.

Verdict: could not verify (issue, DOI, exact title in the journal).

## christoffersen1998evaluating

VERIFY note: "metadata from Crossref; formulas checked by simulation and a secondary source, original text not read".

Found: Christoffersen, P. F., "Evaluating Interval Forecasts", International Economic Review 39(4), 841-862, November 1998, DOI 10.2307/2527341; sole author. Sources: https://econpapers.repec.org/RePEc:ier:iecrev:v:39:y:1998:i:4:p:841-62 , https://academicnewsletter.sufe.edu.cn/info/322292 .

Question answered? The metadata question, yes. The original text still has not been read.

Verdict: matches.

## reinsel1992vector

VERIFY note: "metadata from Crossref; the factor (T-Np)/T was checked in Johansen (2002), original not read".

Found: Reinsel and Ahn, "Vector Autoregressive Models with Unit Roots and Reduced Rank Structure: Estimation, Likelihood Ratio Test, and Forecasting", Journal of Time Series Analysis 13(4), 353-375, 1992, DOI 10.1111/j.1467-9892.1992.tb00113.x. Sources: https://ideas.repec.org/a/bla/jtsera/v13y1992i4p353-375.html , https://econpapers.repec.org/RePEc:bla:jtsera:v:13:y:1992:i:4:p:353-375 .

Question answered? The metadata, yes. The factor itself was not re-checked here.

Verdict: matches.

## sauer1994measuring

VERIFY note: "abstract only; Crossref gives pages 107--123 and IDEAS 107--124, unresolved; first name from IDEAS, reference list of Plante and Strickler gives D. G."

Found: Douglas G. Sauer, The Energy Journal 15(2), 1994, DOI 10.5547/ISSN0195-6574-EJ-Vol15-No2-6. EconPapers lists the SAGE record as 107-123 and the Association for Energy Economics record as 107-124. The same disagreement as in the note remains. Sources: https://econpapers.repec.org/RePEc:sae:enejou:v:15:y:1994:i:2:p:107-123 , https://ideas.repec.org/a/aen/journl/1994v15-02-a06.html . The first name Douglas comes from the same IDEAS listing, which is the note's own source.

Question answered? No for the last page; it needs the printed issue.

Verdict: matches (all but the last page, which stays unresolved).

## gulen1997regionalization

VERIFY note: "abstract only ... fifteen crudes in three groups by gravity and sulphur, 1980 to 1995, market found unified. PROPOSAL section 14 warns that a survey misstates this paper ... full text is still to be read".

Found: Gülen, The Energy Journal 18(2), 109-126, 1997. Fifteen crudes, three groups by API gravity and sulphur, cointegration on spot and contract prices, 1980-95, "results indicate that the world crude oil market is unified". Gülen's 1999 paper describes the earlier results as rejecting regionalisation, which agrees. Sources: https://econpapers.repec.org/RePEc:sae:enejou:v:18:y:1997:i:2:p:109-126 , https://econpapers.repec.org/RePEc:aen:journl:1997v18-02-a06 .

Question answered? The abstract-level claim is confirmed again; the full text has not been read, so the survey warning cannot be settled here.

Verdict: matches.

## gulen1999further

VERIFY note: "The title is confirmed as 'Further Evidence' ... Fattouh (2010) lists it as 'Further Results', which disagrees with both records".

Found: "Regionalization in the World Crude Oil Market: Further Evidence", The Energy Journal 20(1), 125-139, 1999, DOI 10.5547/ISSN0195-6574-EJ-Vol20-No1-7. Weekly data 1991-96. Sources: https://econpapers.repec.org/RePEc:sae:enejou:v:20:y:1999:i:1:p:125-139 , https://ideas.repec.org/a/sae/enejou/v20y1999i1p125-139.html . Oddly, the 1999 abstract cites the earlier study as "Gillen (1997)", which appears to be a misspelling of Gülen.

Question answered? Yes: "Further Evidence" is right; Fattouh's "Further Results" is a slip.

Verdict: matches.

## kleit2001regional

VERIFY note: "abstract only".

Found: Kleit, The Energy Journal 22(2), 1-15, 2001, DOI 10.5547/ISSN0195-6574-EJ-Vol22-No2-1. An arbitrage-cost approach in the style of Spiller and Wood, light crude, 1991-98; the convergence hypothesis found substantial but mixed support. Sources: https://econpapers.repec.org/RePEc:sae:enejou:v:22:y:2001:i:2:p:1-15 , https://ideas.repec.org/a/aen/journl/2001v22-02-a01.html .

Question answered? The metadata, yes; the paper itself remains abstract-only.

Verdict: matches.

## liu2013pool

VERIFY note: "abstract only, via IDEAS; full text paywalled".

Found: Li Liu, Ching-Cheng Chen and Jieqiu Wan, Economic Modelling 35, 364-373, 2013, DOI 10.1016/j.econmod.2013.07.027. Nonlinear correlation, threshold VECM and BEKK-GARCH; the abstract concludes the results do not support "one great pool". Source: https://ideas.repec.org/a/eee/ecmode/v35y2013icp364-373.html .

Question answered? Metadata yes; full text still paywalled.

Verdict: matches.

## plante2019closer

VERIFY note: "the held version is the February 2019 working paper. The published version is The Energy Journal 42(2): 1--30, 2021, DOI 10.5547/01956574.42.2.mpla ... check the quoted counts against it before the final build".

Found: the published version is confirmed as The Energy Journal 42(2), 1-30, 2021, DOI 10.5547/01956574.42.2.mpla; Dallas Fed WP 1901, 5 February 2019. The published summary keeps the main finding (breaks in or around 2008). The quoted counts were not compared, because the journal text is paywalled. Sources: https://econpapers.repec.org/RePEc:sae:enejou:v:42:y:2021:i:2:p:1-30 , https://www.dallasfed.org/research/papers/2019/wp1901 , https://www.iaee.org/ej/ejexec/ej422_ExecutiveSummaries.pdf .

Question answered? No for the counts. The IAEE executive summary, which is free, may help, but only the article settles the numbers.

Verdict: matches (identity of the published version); counts unchecked.

## balke1997threshold

VERIFY note: "Crossref confirms the start page and gives no end page, and EconBiz lists 627--646".

Found: Balke and Fomby, International Economic Review 38(3), 627-645 (IDEAS and EconPapers handle "627-45"), 1997. The Dallas Fed working paper 9209 (1992) is the earlier version. The description (reverts outside a range, unit root inside) matches the note. Sources: https://ideas.repec.org/a/ier/iecrev/v38y1997i3p627-45.html , https://econpapers.repec.org/RePEc:ier:iecrev:v:38:y:1997:i:3:p:627-45 .

Question answered? Mostly: two of three records give 645. The printed issue would settle 645 against 646.

Verdict: matches.

## hammoudeh2008threshold

VERIFY note: "abstract only; pages from Crossref, which agrees with the index that lists 79--96".

Found: Hammoudeh, Ewing and Thompson, The Energy Journal 29(4), 79-96, 2008, DOI 10.5547/ISSN0195-6574-EJ-Vol29-No4-4; WTI, Brent, Dubai and Maya; long-run link with asymmetric adjustment. All records agree. Sources: https://econpapers.repec.org/RePEc:sae:enejou:v:29:y:2008:i:4:p:79-96 , https://ideas.repec.org/a/aen/journl/2008v29-04-a04.html .

Verdict: matches.

## caporin2019persistence

VERIFY note: "read in the authors' pre-print (revision R1 of ENEECO-D-17-00377 ...); the published article's wording and pages are unchecked".

Found: Caporin, Fontini and Talebbeydokhti, Energy Economics 79, 21-31, 2019, DOI 10.1016/j.eneco.2018.08.022 (missing from the bib). Monthly data 2000-2017, breaks in February 2011 and October 2014. Sources: https://econpapers.repec.org/RePEc:eee:eneeco:v:79:y:2019:i:c:p:21-31 , https://iris.unisalento.it/handle/11587/531322 .

Question answered? The pages and volume, yes. The wording of the published article against the pre-print was not compared.

Verdict: correct as follows (add the DOI).

## galay2019cointegrated

VERIFY note: "record confirmed by the reference lists of Yang and Zhou and of Fanelli et al. and by the THS-16 Crossref lookup; the paper is paywalled and not held, so what it finds is known only from how those two papers cite it".

Found: Galay, Journal of Commodity Markets 16, 2019, DOI 10.1016/j.jcomm.2019.02.003; IDEAS gives the author as Gregory Galay. The article number 100088 and the abstract were not retrieved. Source: https://ideas.repec.org/a/eee/jocoma/v16y2019ics2405851317302015.html .

Question answered? No: what the paper finds is still known only secondhand.

Verdict: matches (volume, DOI, author); article number and findings unverified.

## lutkepohl2005new

VERIFY note: "cited by the `select_lag` and `var_roots` docstrings in core_lib (sections 4.3 and 2.1.1); the section numbers and the DOI were not checked against the book".

Found: the table of contents lists chapter 4 "VAR Order Selection and Checking the Model Adequacy" (p. 135) with 4.3 "Criteria for VAR Order Selection" (p. 146), which fits the `select_lag` reference. Section 2.1.1 was not confirmed (chapter 2 is "Stable Vector Autoregressive Processes"). Springer chapter DOIs follow the pattern 10.1007/978-3-540-27752-1_N, which suggests a book DOI 10.1007/978-3-540-27752-1, but it was not shown. Sources: https://econpapers.repec.org/RePEc:spr:sprchp:978-3-540-27752-1_4 , https://toc.uni.li/FLMF037939.pdf .

Question answered? Half: 4.3 yes, 2.1.1 no, DOI not directly.

Verdict: could not verify (2.1.1 and the DOI).


## Disposition on 14 November 2026

The check was repeated with network access against Crossref and IDEAS (THS-66, D-084). Of the twenty-one entries that carried a note, eighteen lost it.

| Entry | Disposition |
|---|---|
| `fanelli2026hmm` | Applied: Crossref gives Journal of Banking & Finance 188, article 107714, July 2026, DOI 10.1016/j.jbankfin.2026.107714. The text says its account follows the arXiv preprint, version 3. |
| `di2021shanghai` | Applied: IDEAS lists the authors as Zhang, Di, Farnoosh, and the thesis now writes Zhang et al. DOI 10.1016/j.energy.2021.120050 added. |
| `liao2012spread` | Unchanged: not cited in the thesis; the Applied Economics Letters article is still not proven to be this paper. |
| `caporin2019persistence` | Applied: DOI 10.1016/j.eneco.2018.08.022 added; Crossref confirms volume 79, pages 21-31, March 2019. |
| `weiner1993reply` | Decided: stays 1993, as the paper's own page footer prints it. Crossref dates the issue March 1994. |
| `kupiec1995techniques` | Confirmed by Crossref (volume 3, issue 2, pages 73-84, DOI). |
| `lutkepohl2005new` | Unchanged: cited only by the code, and the section numbers cannot be checked against the book. |
| Ederington, Christoffersen, Reinsel and Ahn, Sauer, Plante and Strickler, Fattouh | Confirmed against Crossref; DOIs added for Ederington and the Dallas Fed working paper. The text says that the figures quoted from Plante and Strickler and from Fattouh are those of the working papers. |
