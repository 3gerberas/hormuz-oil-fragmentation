# Errata and outstanding items

Two things live here: **corrections** -- something written down that turned out
to be wrong -- and **outstanding items** that are known, accepted and waiting.

Created 6 October 2026 by consolidating three files that had been written into
`docs/research/<date>/` and did not belong there. That folder is for
investigation reports, and those three were a tracker and two status notes.
Their content is below, with each item's status brought up to date rather than
preserved as it was written; §6 records which file each item came from.

**What does not belong here**

| Content | Goes to |
|---|---|
| A choice, its rationale and its cost | `decision_log.md` |
| An imperfection we accept and keep to submission | `limitations.md` |
| A question investigated, with findings | `docs/research/<date>/` |
| Work someone must do | **Jira (THS)**, not a Markdown list |

The detailed prose for each correction stays in `decision_log.md`, next to the
decision it corrects. §1 indexes those rather than copying them, so there is one
place to answer "did any reported number change, and why?" without duplicating
14 KB.

---

## 1. Corrections: written down, then found wrong

Every case where a figure or a claim had been committed and turned out to be
wrong. "Shipped value" means the number a reader would have seen.

| Found | What was wrong | Shipped | Correct | Detail |
|---|---|---|---|---|
| 2026-09-28 | PR #13/#14 review | — | — | D-001 Errata |
| 2026-09-29 | PR #18 review, and the Brent New Year carve-out tested `day == 31` instead of "the month is December" | misdated expiry | — | D-011 Errata |
| 2026-10-05 | Weekly ranges grouped by calendar year, not ISO year, so a week's high came from a price a year earlier | `brent_high` 76.51 | 61.94 | D-016 Errata |
| 2026-10-05 | The "verified pair" justifying the conversion direction quoted `SC0`, the one series D-009 says not to use | 696.1 | 695.7 | D-015 |
| 2026-10-05 | A rate nulled by the fill cap was counted as carried, in a figure the manuscript quotes | carried 4 of 5 | 2 of 3 | D-015 |
| 2026-10-06 | PR #41 review: a `git check-ignore` assertion that no `.gitignore` change could falsify, and a cited-path report blind to folder moves | — | — | D-021 Errata |
| 2026-10-07 | THS-24's Urals half was recorded as a scope conflict; the plan's priority list makes the 2022 validation case a MUST and only the Urals/ESPO *chapter* a WON'T | — | — | D-017, §5 below |
| 2026-10-05 | A 303-row appendix table rendered as ~40 rows: Typst figures are not breakable, so the deliverable was absent from the PDF while the build succeeded | 40 rows | 303 | D-013 |
| 2026-10-05 | "Mostly Chinese New Year and National Day" described 20 of 41 | "mostly" | 49% | D-016 Errata |
| 2026-10-06 | `#num` completeness regex missed every call passing `digits:`, so the guard was blind in the case it exists for | guard passed | 2 keys caught | D-017, PR #35 |
| 2026-10-06 | The roll-gap asymmetry was asserted, not tested: "one-directional" and "therefore does not hold" on 79 of 97 with no test beside it | no test | sign test, p < 0.001 | D-018 Errata |
| 2026-10-06 | `THIN_VOLUME_LOTS` typed into the manuscript as "a hundred lots" while the count it produces came from `#num` | typed | `sc_thin_volume_lots` | D-018 Errata |
| 2026-10-06 | Golden Week attributed to the nearest festival, filing four closures under Mid-Autumn instead of National Day | 35 / 16 | 40 / 11 | D-019 Errata |
| 2026-10-06 | "The Atlantic gaps are more numerous" when they are fewer, with all three figures quoted two sentences earlier | "more numerous" | 79, 80 vs 155 | D-019 Errata |
| 2026-10-07 | PR #46 review: the post-break sample held the closure's own return, since `with_logs` differenced the whole panel before `table` windowed it | 147 returns | 146 | D-024 Errata |
| 2026-10-07 | The windows were described as separated by three days; a weekend separates them, so no trading day falls outside both | "three days" | none | D-024 Errata |
| 2026-10-07 | "Normality is rejected almost everywhere" while 3 of 4 post-break log-level rows do not reject | "almost everywhere" | returns only | D-024 Errata |
| 2026-10-09 | `PROPOSAL.md` §5 dated Brent's first close above $100 to a **Sunday** | 8 Mar | 12 Mar | D-026, R2 |
| 2026-10-09 | §5's "intraday high" is a settlement, and is not the post-break peak | 29 Apr, $118 | 31 Mar, $118.35 | D-026, R2 |
| 2026-10-09 | §5's post-break Brent low is not the low | 26 Jun, $72 | 1 Jul, $71.57 | D-026, R2 |
| 2026-10-09 | §5 dated the US-Iran memorandum a day early; the EIA STEO says 18 June. A **candidate break date** | 17 Jun | 18 Jun | D-026, R2 |
| 2026-10-09 | §5's September Brent level is about $5 out, against the panel's own September mean | "about $97" | $101.87 | D-026, R2 |
| 2026-10-09 | §5 called the Platts action a suspension of Hormuz-transit nominations; OEF 149 says the eligible basket was cut from five grades to two | "suspends" | 5 grades to 2 | D-026, R2 |
| 2026-10-09 | D-026 counted a blank filler page in Chapter 3's length, and the chapter's growth was described against that count | 16 pages, was 14 | 15 of content, was 13 | D-026 Errata |
| 2026-10-09 | The research report said the August and September rows have no source; T5 has no August row | "August and September" | September only | D-026 Errata |
| 2026-10-09 | `ch2.typ`'s placeholder note said Weiner (1991) frames the question with the Saudi Light example; the paper opens from Adelman's "one great pool" and the policy cases, and Saudi Light is one panel of its Tables 1 and 2 | frames with Saudi Light | one of six crudes | D-028 |
| 2026-10-09 | The chapter plan placed Liu, Chen and Wan (2013) and Gronwald et al. (2024) in "the cointegration wave"; the first reports results that do not support one great pool, the second does not use cointegration | both in the wave | against; fractional integration | D-028 |
| 2026-10-10 | A first reading of Di et al. took "VECM with 4 lags and 1 cointegration equation" as their rank; that is a sub-period model, and the full-sample trace test reports two relationships among nine series. Caught before commit while building the rank table (draft; never merged) | r = 1 | r = 2 | D-029 |
| 2026-10-10 | Chapter 3 section 3.3 (merged in PR #49), ARCHITECTURE.md, PROPOSAL.md and paper summary 05 say Di et al. forward-fill across five trading calendars; their paper divides the world market into five regions, says trading times vary between markets, and does not count calendars | five calendars | different trading days, not counted | D-029 |
| 2026-10-10 | Section 2.4 of the first draft of PR #55 called Galay (2019) not found; the record was already in `paper_gap_check.md` and in two held reference lists, and the title says spot prices. Caught in review (draft; never merged) | not found | found, not held | D-029 |
| 2026-10-10 | The same draft "corrected" summary 03 on Fattouh's futures result and on where reversion falls; the summary was right on both (futures remove the threshold among similar-quality pairs, and most reverting-regime observations are in the last years). Caught in review (draft; never merged) | summary 03 wrong | summary 03 right | D-029 |
| 2026-10-10 | Chapter 3 section 3.1 (merged) said Fattouh finds that when both sides of a pair have liquid futures no threshold effect appears, and that light-heavy pairs show bands "several dollars wide"; one-sided similar-quality pairs are also linear (WTI-Sahara), WTI-Dubai has paper contracts on both sides and still shows threshold effects (through lagged differences), and the light-heavy thresholds are \$11.70 to \$14.70. Found in the re-review of PR #55 | "both sides"; "several dollars" | one side suffices for similar quality; \$11.70 to \$14.70 | D-029 |
| 2026-10-10 | Chapter 3 (Data) said annualised volatility was measured "on a 30-session window"; the figure is the standard deviation of daily returns over each whole window, times the square root of 252. The 30-session window is Figure 3 only. Right number, wrong label. Review of 2026-10-10 | "30-session window" | whole-window | D-030 |
| 2026-10-10 | Chapter 3 (Data) said "seven Middle East grades" for Di et al.'s set; the seven include Dubai and Shengli, and Shengli is Chinese | Middle East | include Dubai and Shengli | D-030 |
| 2026-10-10 | Table 2.2's caption used "SC" for the Schwarz criterion while SC means Shanghai crude elsewhere | SC | SIC | D-030 |
| 2026-10-10 | Finished chapters shipped scaffold sentences ("study of .", "runs from to ,", "See .") and tracker language (issue keys, decision numbers, `panel_daily`, "VERIFY") in final mode; tests and the build passed | broken in final mode | none | D-030 |
| 2026-10-12 | Chapter 3 sections 3.6 and 3.4 (THS-32, PR #57), caught in review before merge: the band of inaction was said to answer an objection about speed of correction, which is the adjustment coefficient's job; the reconciliation was promised for "the two disagreements" where the plan covers the alpha dispute; Dauphas et al. was cited as Gautier et al. from the SSRN listing, where the paper prints Dauphas first; Caporin et al.'s later relationship was written as "regained" where the paper says a new one that includes shale oil output | as listed | as corrected | D-031 |
| 2026-10-10 | Round-two review of the fixes: the Introduction called a wording convention "pre-registered"; Chapter 4 offered SC2610's last date as proof of the exchange rule when the archive ends at the cutoff; "every date tested" hid n = 6 and n = 10; F3's axis said "30-day" for 30 sessions; the roll date was defined as the switch day for rows where it is the last day on the old contract; Table 3.3 said Yang and Zhou do not report the lag order (AIC, VECM(1)) | as listed | as corrected | D-030 |
| 2026-10-16 | PR #62 peer review, caught before merge: statsmodels `coint_johansen` pairs the change with the level at `t`, not `t - 1`, when `k_ar_diff = 0`, so T8's four zero-lag cells were wrong, and so were the counts built on them. USD levels, training, no lagged difference: rank 3; logs, same cell: rank 3; dollars at rank one: 3 of 6 | rank 3; rank 3; 3 of 6 | rank 1; rank 2; 4 of 6 | D-034 Errata |
| 2026-10-17 | THS-35 review, caught before merge: T9's first version ran one and two lagged differences only, and D-035 said zero were not run because the rank test finds no single relation there, which was false (USD levels, training window, no lagged difference is rank one); and the logarithm conclusion, that Shanghai's adjustment is significant in none, left out the one cell where the trace test finds a single relation. Dollar cells with the adjustment pattern: 4; logarithm cells with Shanghai significant: 0 | 4 dollar cells; 0 logarithm cells | 6 dollar cells; 3 of 8 logarithm cells | D-035 Errata |
| 2026-10-18 | The committed `thesis.pdf` carried the text from before THS-37's review fixes: the merge shipped a PDF built before its own last edits, and nothing noticed for a day | stale PDF on `main` | rebuilt; `tests/test_thesis_pdf.py` now fails on it | D-041 |
| 2026-10-18 | Sections 6.1 and 6.5 called the four replication-window price series "dollar" series; one of them is Shanghai SC in yuan | "dollar prices", 4 of 4 | price levels in dollars and, for Shanghai SC, in yuan | D-041 |
| 2026-10-19 | The Gate 2 entry (D-042) was thinner than its evidence: SIC picks zero lagged differences on the full window, where the trace test finds rank two (20.2593 against 15.4943); the weekly forward-filled anchor cell has block-20 bootstrap p 0.0950; the spread constant is -0.7575 and -0.2016 against the published +0.4322; "smallest p 0.41" is the likelihood-ratio p, and the smallest t-test p is 0.364. The Pass stands | not stated; "smallest p 0.41" | as listed | D-042 Errata |
| 2026-10-19 | An earlier first-table caption said "The published window is the full one"; the training window tracks the published values more closely (trace r = 0: 35.78 training, 43.80 full, 35.51 published), so the window is ambiguous. Corrected in the pull request that closes the S3 review. The same change removed a sentence "The data gate was passed three days after its date": true, but a verdict, which a caption does not state | "the full one" | ambiguous; training closer | D-042 Errata |
| 2026-10-23 | PR #73 review: D-047 forecast THS-43 as cheap from one 9-second run, and the stage takes about 8 minutes | "cheap" | about 8 minutes | D-047 Errata |
| 2026-10-25 | Audit of THS-44 and THS-45 (D-054): D-049's spread dispersion "x2.0" was the day-dropped cell, and its break near the closure came without the false-alarm rate; the T24 critical values moved by under 1 per cent at 10,000 draws and no sup-F decision changed | "x2.0"; no rate | 1.91 in the headline cell; 8.6 and 43 per cent (daily) | D-049 Errata |
| 2026-10-26 | Review of the THS-46 prose, reproduced before it was believed: the z of T26's shift test was read against the normal, which rejects 12 to 23 per cent of the time when nothing moved at that bandwidth; D-054 and the chapters called the shift against the last two years "z about 3" | `p_normal` under 0.01; "z about 3" | `p_sim` 0.04 to 0.08 against the last 250 rows (50 weeks), 0.24 to 0.27 against all pre-war rows; placebo 3 (daily) and 6 to 7 per cent (weekly); the shift is in the weeks after the ceasefire | D-054 Errata, D-056 |
| 2026-12-10 | PR #136 review: section 6.4 said every estimate spanning the negative WTI settlement is also reported without it; the rolling windows mark the day instead | "the estimates that span it are reported beside the same estimates without it" | the same, "except the rolling windows ..., which mark it" (sections 2.4 and 6.4) | D-093, second section |
| 2026-12-10 | THS-119 drafting of section 2.2: it said the risk chapter uses returns "from which the roll gap has been removed"; Chapter 7's headline arm drops every row on which either leg rolled, because the Brent and WTI gaps cannot be measured | removed roll gaps | roll rows dropped | D-093, third change |
| 2026-12-11 | THS-119 drafting of section 2.5 and the review of its PR: the knowledge scan (row C21) and section 6.8 described the half-life interval as delta-method; the code takes the interval of the adjustment rate, a weighted sum whose standard error is exact at the estimated vector, and converts its ends, with no linearisation of the half-life | "delta method"; "the delta-method one at the estimated vector" | the adjustment rate's interval with its ends converted | D-093, fourth change |
| 2026-12-11 | THS-119 Chapter 2 review: the reading of the adjustment coefficient of SC: a positive value was said to mean that SC moves back, without the condition that SC's weight is negative, which Chapter 5 says fails after the closure | a positive $alpha_"SC"$ means SC moves back | holds only while SC's weight is negative; after the closure the sign no longer gives the direction (sections 2.7.1 and 5.3) | D-093, closing paragraph |
| 2026-12-11 | THS-119 Chapter 2 review: the lag rule: "the thesis chooses by SIC" read as governing the headline, which keeps the replicated study's order in both windows | chosen by SIC | the pre-registered rule chooses by SIC; the headline departs from it (sections 2.5.7, 2.7.1, 5.1) | D-093, closing paragraph |
| 2026-12-11 | THS-119 Chapter 2 review: disjoint intervals were called a stricter standard than a test of the difference without the condition that the intervals have their stated coverage; the threshold intervals have none, and section 6.10 says the rule favours a widening | stricter standard | stricter only for intervals with their stated coverage (section 2.5.3) | D-093, closing paragraph |
| 2026-12-11 | THS-119 Chapter 2 review: the bootstrap test was described only as fitting the model under the null; the headline bootstrap fits each window freely and centres on the estimate | null imposed | two kinds, named with where each is used (section 2.5.5) | D-093, closing paragraph |
| 2026-12-11 | THS-119 Chapter 2 review: the threshold delay was said to be "searched over"; delay 1 is fixed in advance and the others are reported beside it | searched over | fixed at one period for the headline, every other delay reported (section 2.9) | D-093, closing paragraph |
| 2026-12-11 | THS-119 Chapter 2 review: KPSS was said to expose a stationary series with a root close to one; it tends to reject such a series too, so the rule classes it I(1) | KPSS exposes the conflict | guards against some failures of power, not a root very close to one (section 2.6) | D-093, closing paragraph |
| 2026-12-11 | THS-119 Chapter 2 review: the strong law of one price was said to be tested directly; the test asks whether the single estimated relation is a pair's equal-weight difference | the thesis tests it | a rejection is about the relation, not the pair (sections 2.3 and 5.4) | D-093, closing paragraph |
| 2026-12-11 | THS-119 Chapter 2 review: section 2.10 (PR #143) read a failed VaR backtest after the closure as the closure showing as a change in risk; Chapter 7 does not attribute it to the closure | the closure shows as a change in risk | risk differed from what the model expected, not attributed to the closure alone (section 2.10) | D-093, closing paragraph |
| 2026-12-11 | THS-119 Chapter 2 review: smaller statements in sections 2.3, 2.5, 2.6 and 2.7: SC called the most affected (no chapter compares that), Brent described as North Sea crude only (WTI Midland joined the basket in 2023), the Zivot--Andrews rejection, the range of slopes that revert, all three departures said to make standard errors too small, and the roots "exactly" on the unit circle in an unrestricted model | as listed | reworded in each place (D-093, closing paragraph) | D-093, closing paragraph |
| 2026-12-11 | THS-119 Chapter 2 adversarial review, checked against INE's rules (`docs/research/2026-12-11/ine_trading_day_check.md`): section 2.1 called 2 March 2026 "the first trading session under the closure"; for SC that trading day began with the Friday 27 February night session, before the operations, and its settlement averages over the whole day | first trading session under the closure | the first trading day after the operations began; the SC settlement on it mixes earlier and later trades (sections 2.1 and 4.2) | D-093, INE night session |
| 2026-12-11 | THS-119 review of PR #144: section 5.2 said some characteristic roots of the levels autoregression lie on the unit circle "by construction"; the autoregression is fitted unrestricted, so they lie near it (smallest moduli `jo_min_root_full`, `jo_second_root_full`, as section 6.2 reports) | on the unit circle by construction | on or very near the unit circle (sections 2.7.2 and 5.2) | D-093, closing paragraph |
| 2026-12-12 | Whole-thesis review (V1): the band was said to have widened "at most delays", counting delays at which the test of linearity after the closure does not reject, so no threshold is identified there; that test was reported nowhere | 8 and 5 of 10 delays | 4 and 3 of the 5 with a band | D-094 |
| 2026-12-12 | Whole-thesis review (V3): Chapter 7, D-073 (2) and the `returns.py` docstring said no hedge return is formed across a forward-filled price; the returns keep carried Brent and WTI prices | "no return across a fill" | about 6 per cent of returns touch one | D-094 |
| 2026-12-12 | Whole-thesis review (V4): Chapter 7 said the arm that keeps every row is reported beside the headline; for the measures of risk it was not, and three readings change in it | "reported beside it" | three readings named | D-094 |
| 2026-12-12 | Whole-thesis review (V5): Chapter 4 said an Atlantic gap carries the contract's last settlement; it carries the previous Shanghai row's value, which differs on 19 February 2024 | last settlement | previous Shanghai row | D-094 |
| 2026-12-12 | Whole-thesis review (V6): Chapter 4 called the FRED spot series robustness comparisons; no stage uses them | "robustness comparison" | archived, unused | D-094 |
| 2026-12-14 | Chapter 6 typed "Di et al." four times for Zhang, Di and Farnoosh (2021), cited everywhere else as "Zhang et al. (2021)" | "Di et al." | "Zhang et al. (2021)" | D-094 Errata |
| 2026-12-15 | Review of the PDF (H1): the abstract credited the count of delays at which the band claim stands to "the rule fixed in advance"; that count also needs the reliability condition added later. Written by the correction of 12 December. Chapters 1, 6 and 8 were right | 8 under the rule fixed in advance | 8 with the added condition (9 under the rule alone) | D-096 |
| 2026-12-15 | Review of the PDF: Chapter 7 introduced the readings of the arm that keeps every row as holding "only with the roll rows dropped"; the numbers were right | readings with the roll rows dropped | readings with every row kept | D-096 |
| 2026-12-15 | Review of the PDF: Chapter 7 cited Table 7.3 for the hedge ratios, and its column "Pre-war ratio" holds effectiveness | hedge ratios | effectiveness | D-096 |
| 2026-12-15 | Review of the PDF: Chapter 6 announced "four checks" of the headline and gave five, and cited a rank table that does not exist | four; "the rank table above" | five; the count of ranks in the text | D-096 |

### The pattern, which is the reason this section exists

Four consecutive writing pull requests shipped prose whose **generated numbers
were all correct and whose English was wrong**: "mostly" for 49%, "one
directional" for 81% with no test, "more numerous" for fewer, and a docstring
giving a weekend count of 2,200 where the window holds 888.

A passing test suite, a clean linter and a successful Typst build caught **none**
of them, because tests do not read English. What did catch them: reproducing a
published number, inspecting a joined tail by eye, and an independent reviewer.
Before Gate 2, where the numbers begin carrying conclusions, the habit worth
keeping is a code review on *writing* pull requests and not only code ones, and
checking every quantifier against its own number.

---

## 2. Open: needs a decision from the author

- **Does the thesis reconcile one baseline dispute or two?** PROPOSAL section 3
  (original contribution 5) says it reconciles "two contested pre-war
  baselines", but the plan's reconciliation task (T10) covers only the alpha
  dispute: frequency, sample and calendar treatment. The rank disagreement
  (r = 1 against r = 3) has a replication step and no task that separates its
  sources. Chapter 3 now promises only the alpha reconciliation (D-031). Either
  add a rank task or cut the proposal's wording to one dispute.
- **Thin front-line prints.** The front-line contract traded under
  `sc_thin_volume_lots` lots on `sc_thin_days` of `sc_trading_days` days and not
  at all on `sc_zero_volume_days`, so on those days the level is an exchange
  mark rather than a discovered price. Nothing is filtered, because §6 rule 4
  pre-registers unadjusted front-line levels and the replication target's own
  series has the same property (D-013). The literature alternative is to roll a
  fixed number of days before cessation, or when the next contract's volume
  overtakes. Either changes the series. **Decided: keep unfiltered. Revisit only
  if Gate 2 fails** -- not a defect, a pre-registered trade-off.
- **What does the thesis do with an ambiguous unit-root verdict?** (THS-33,
  D-033) Five of the eight verdicts on the thesis's own panels are ambiguous at
  the baseline, because DF-GLS rejects where ADF and PP do not; all eight read
  I(1) with a constant and trend. The rule says to report them as ambiguous,
  which T6 does. Whether the later stages then proceed with the ambiguity stated
  as a limitation, as the replication does, or treat those series as outside the
  I(1) system is not decided. (The I(0) outcome of the rule, which D-008's text does
  not state, was approved on 19 October: D-045, section 5.) Owner: the author,
  before the Results chapter is finalised.

- **Gate 2 caveats carried forward (THS-40, D-042).** (1) The headline lag order was chosen
  after a preliminary run showed it closest to the published statistics, so the six-cell grid
  is the evidence. (2) The full-window $r \le 1$ statistic (15.16) is 0.33 below its critical
  value, and the trace test finds one relation in four of the six dollar cells; one is imposed
  in all. (3) Our Shanghai standard errors (0.108, 0.117) are a little below the published
  0.121. (4) The training window, not the full one, tracks the published table (the $r = 0$
  statistic is 35.78 against 35.51 published and 43.80 on the full window), so an earlier
  caption "the published window is the full one" was wrong and now says the window is
  ambiguous (corrected 19 Oct, section 1). When the thesis is written, Chapter 6 states the window
  ambiguity and the narrow margin. Owner: the author.
- **All writing is deferred (D-043).** When it starts: Chapter 6 states the three
  treatments of D-043 (the one day, the bootstrap, the two windows) in plain words, the Data
  and Methodology chapters name the two windows and their roles, and the Limitations chapter
  takes the nine-series entry as it stands. Owner: the author, who sets the date.
- **One decision owed before the estimation work** (close of the third phase). The definition of
  the post-break N (the thesis quotes 147 daily and 29 weekly observations).
  THS-36 did not need it. Owner: the author, before the post-break estimates. The
  half-life formula, owed with it, was settled by D-040 (section 5).

- **Prose slips: typed design constants and other prose slips (writing deferred, D-043).** Found in the
  S3 review of the written chapters; registered, not fixed, because all thesis writing waits
  for the author's date. When writing resumes:
  - `ch5.typ` near line 94 says "zero to eight" lagged differences, a typed
    `johansen.MAXLAGS`.
  - `ch6.typ` near line 495 says "the ten cells" (`reconcile_cells` exists); near line 583
    "four orders" (`alpha_checks.DI_ORDERS`); near lines 163, 393 and 476 "zero, one and two
    lagged differences" (`johansen.LAGS`). Each should come from `#num` or `#cnt`.
  - "ARCH" is not expanded at `ch6.typ` near line 498 and is missing from the abbreviation
    list in `main.typ` (near line 81).
  - The cointegrating vector and the sum of the betas are quoted without a standard error
    (`ch6.typ` near lines 346 to 361 and 535 to 542); `beta_se` exists in T9.
  - Section 6.4's unlabelled bootstrap $p$-values 0.34 and 0.011 are the independent-resampling
    ones; block 20 gives 0.070 for the dropped-day cell.
  - Sections 6.2 and 6.3 say the chapter does not judge the replication, which the Pass
    (D-042) now does.
  - `ch6.typ` near lines 555 to 560 calls the 20 April treatment pending; it was settled in
    D-043.
  - Two issues from the reviews: the refutation criterion is not stated (issue E), and
    Appendix C is out of date (issue G): the frozen archive is the 7 October vintage and not
    the 19 October one, it gives no data location, hash or versions, and the in-house Johansen
    code is not disclosed. Also the 2 March announcement is sourced "To be confirmed", and
    `refs.bib` carries 26 `VERIFY` notes (25 at the S3 review, plus the Lütkepohl entry added on 21 October).
  **Status 14 Nov 2026 (THS-66, D-083).** Fixed: "the ten cells" and the other typed counts for which a
  key exists; ARCH expanded and listed; standard errors added to the cointegrating vectors and to the
  weight of WTI (the sum of the betas stays without one, and the text says so); both groups of bootstrap
  $p$-values labelled; both sentences that said the chapter does not judge the replication removed; the
  20 April treatment stated as settled; Appendix C states the archive of the 19 October vintage. Not
  fixed: the typed design constants that have no key ("zero to eight", "four orders", "zero, one and
  two", the Bai-Perron cap, the bandwidths and the trimming), which are accepted as stated design
  constants because a key needs a pipeline change after the analysis freeze. The refutation criterion
  (issue E), the source of the 2 March announcement and the `VERIFY` notes are not addressed by this
  pass (the notes belong to the bibliography issue).
  Owner: the author.

## 3. Open: owed by a named issue

- **THS-24's levels plot is owed by THS-26 as F1.** DATA-08 requirement 3 asks
  for a "levels plot 2018-2026 with a 2 Mar line". That is the same artefact as
  **F1**, which THS-26 (LIT-02) owns alongside F2 and F3, with event lines on
  all three (the plan's list of deliverables). Building it under THS-24 would produce it twice,
  and neither issue can build it yet: **`src/style.py` does not exist** and
  `src/outputs.py` has `write_table` but no figure writer. So THS-26 is the
  first issue that has to build the whole figure path, which its 3h 15m
  estimate does not obviously allow for. Dropped from THS-24 on 7 Oct; not
  dropped from the thesis -- F1 is a planned deliverable and is due in
  the second phase.

- **Chapter 4 owes the roll-yield contradiction.** The replication target
  ignores roll effects because its cointegrating coefficients sum to about
  −0.04, so roll yields "largely cancel"; our own gaps reject symmetry at
  p < 0.001. That belongs in Chapter 4's reconciliation, not only in
  `limitations.md` and §3.2. First suspect if `alpha_SC` fails to replicate.
- **Appendix A's narrative** is still a `#phnote`: tie the flagged Brent and WTI
  dates to the Chapter 4 chronology, and state that no detected break coincides
  with a roll date. Scheduled S7.
- **Two unexplained closures to confirm before the final build.** 2018-12-05,
  where both Atlantic venues closed while Shanghai traded, and 2019-04-22, where
  Shanghai alone closed with no Chinese holiday within a week. A `#phnote` in
  §3.3 asks for the first against exchange notices and the second against a
  second SC source. The second matters more: an unrecorded vendor gap would mean
  the front-line series is missing a day the exchange actually traded, which no
  later stage could detect.
- **The April 2026 Dated Brent premium** quoted in §3.1 owes its primary EIA
  citation; flagged with a `#phnote`, due with the `VERIFY` items in
  `refs.bib` at S7.

- **Four sources behind Chapter 3 section 3.2 are described from abstracts only**
  (THS-30, D-028): Sauer (1994), Gülen (1997, 1999), Kleit (2001) and Liu, Chen
  and Wan (2013). None of the PDFs is held. Each carries `VERIFY` in `refs.bib`,
  and §3.2 says in a sentence that they are described from abstracts. **Owner:
  the author; THS-31 owned it until it was closed unread on 12 Oct (D-032).** Gülen (1997) is the one PROPOSAL §14 warns a survey misstates, and its
  abstract agrees with how Fattouh (2010) reports it, so nothing found so far
  contradicts the text. **Checked 12 Oct (THS-32, D-031)** against the IDEAS and
  Crossref abstracts: the text agrees, no misattribution; the full text is
  paywalled and still unread, so `VERIFY` stays.
- **Works behind Chapter 3 sections 3.3 and 3.4 are not read in the published
  text** (D-029, D-031). Hammoudeh, Ewing and Thompson (2008) is described from
  its abstract. Balke and Fomby (1997) were read in the 1992 Dallas Fed working
  paper and Caporin, Fontini and Talebbeydokhti (2019) in the authors' pre-print,
  neither the published article. Bai and Perron (1998, 2003) are cited as the
  method and are not held; their metadata matches Crossref and they no longer
  carry `VERIFY`. Galay (2019) is paywalled and not held; its record is
  confirmed, its findings are known only from how Yang and Zhou and Fanelli et
  al. cite it, and they describe it differently. Fattouh's figures were checked
  against the held working paper, not the 2010 journal text. Hammoudeh et al.,
  Galay, Balke and Fomby, Caporin et al., Fattouh and Plante and Strickler keep
  `VERIFY`. THS-32's citation pass matched metadata to Crossref (D-031) but could
  not obtain the paywalled texts. **Owner: the author.** THS-31 named
  the six sources (Gülen, Sauer, Kleit, Liu, Chen and Wan, Hammoudeh et al.,
  Galay) and every `VERIFY` note, including the four read only in an earlier
  version, but was moved to Done on 12 Oct with them unread (D-032), so no
  open issue holds them.

- **Four rows of T5 carry `VERIFY` and have no open owner** (THS-32's citation
  pass could not close them; D-031, D-032).
  Their primary records are the IEA *Oil Market Report* and Platts subscriber
  notes, neither of which this project holds: the IRGC's closure announcement
  of 2 March, the March Platts consultation on Dubai deliverability and the
  suspended negative Murban quality adjustment, April's renewed restriction on
  passage, and September's strikes on Gulf energy infrastructure. The last one
  cannot be closed by either source already held --- OEF 149 ends "as of 4 May"
  and the EIA STEO is July. Kept rather than dropped, because a chronology
  silent on those dates would read as though nothing happened on them
  (D-026). **Not closed by THS-32 (D-031):** iea.org returns 403 to automated
  requests and Platts is subscriber-only, so the four rows need a person with
  access.

- **Three works in PROPOSAL's 2026 event literature are not held** (D-031):
  Rafi, Ali and Hasan (SSRN 7180599), Mishra (SSRN 6419138) and Ghaghda (SSRN
  6379218). The proposal's reference list gives the IDs; they were missed on the
  first pass, and a search by ID does not resolve them. Chapter 3 does not cite
  them. They need downloading from SSRN in a browser; the owner is the author and
  no Jira issue exists for it. D'Orazio et al. (2026), cited by a VoxEU column,
  could not be located and has no owner either. Kilian et al., Dauphas et al. and
  Mertzanis are held and read. **The Dauphas paper prints its authors as
  Dauphas, Gautier, Prat**; PROPOSAL section 3 and its reference list say
  "Gautier, Dauphas & Prat" and were left for the author to correct.
- **A same-pipeline alpha-pre is owed** (D-030). The author chose to keep the
  pre-registered headline and add, as one more reported specification, an alpha-pre
  estimated by this pipeline over 2018 to 27 February 2026, so that the z-test
  can be read both with and without Fanelli et al.'s sample and calendar
  convention. Not computed; belongs with the replication and reconciliation work
  in the results chapter.
- **The Background chapter is a placeholder** (D-030). Until it is written the
  thesis defines each abbreviation in the chapter that first uses it, and no
  chapter may reference a `@sec-...` label from it.
- **Two things the text now avoids claiming** (D-030): that the headline
  adjustment test is powerful at the realised sample, and that a break search can
  locate the closure date. A power figure for the z-test and a statement of how
  the design uses the search against 2 March are the author's to supply.
- **The Gregory-Hansen critical-value columns rest on an OCR reading** (THS-42, D-047). The nine
  values for two regressors in `core_lib/gregory_hansen.py` were checked on 22 October against the
  held journal reprint of Gregory and Hansen (1996), which is local only (D-032): OCR of page 109
  shows the "m=2 ADF*, Z*" panel carrying all nine, in the rows of the three models. The OCR did
  not recover the column headings, so which value belongs to the 1, 5 and 10 per cent columns was
  read from the order (the first four values of each row rise in the order of the significance
  levels). A simulation at 200 rows agrees with the 5 per cent column (D-047); the 1 and 10 per
  cent columns are not simulated. Owner: the author, who can confirm the headings by eye on
  page 109 before THS-43 quotes a critical value in the thesis.

## 4. Open: housekeeping

- **Summary 07, Table 1 header (reported 26 November, not re-checked).** The summary of Rodriguez and
  Williams says the header of Table 1 reads January 1981 against a text that starts in January 1982. A
  reading of the page image gave January 1982, while the PDF's text layer reads 1981. Check the
  printed page before quoting either. Owner: the author.
- **Third-phase review fixes (THS-40, D-046).** The twelve hygiene findings of the third-phase
  review are fixed, and the fix confirmed complete on the author's machine on 21 October (a full
  `src.run_all`, both PDFs rebuilt). The seven larger
  issues: A and B are stated as facts under D-042, F is D-045, C and D (size and power, a placebo
  split, a roll-adjusted reconciliation arm) are planned for S4 and not started, E and G are
  writing tasks registered in section 2. The task list that held the fixes was deleted on
  21 October once its work was done.

- **The script that drew the illustrative events chart duplicates the CNY-to-USD conversion** that
  `src/currency.py` owns, with no cross-reference either way. It also plots the
  **main** SC contract (`SC0`) rather than the nearest-delivery series the
  analysis uses (D-009). Neither matters for an illustrative chart, and
  `docs/GUIDE.md` section 2.8 discloses both where it embeds the output, but a
  reader must not mistake that line for the analytical series.
- **Chapter 3 is over its page budget** (THS-27, D-025). The plan's page budget gives it
  8 pp with §3.3 at 1.5 pp; measured as prose words, §3.3 is near 3 pp and the
  chapter near 11, before §3.4's chronology and before tables and figures take
  space. THS-27 closed its two placeholders and deliberately did not trim, since
  the material over budget was delivered and reviewed under THS-20 and THS-21.
  A trim pass is owed before the Gate 4 full draft. **Measured on 9 Oct, with
  §3.4 complete (THS-28, THS-29):** Chapter 3 is 15 pages of content in the draft
  build (pages 21 to 35, plus a blank filler page before Chapter 4) against the
  8 of the plan's page budget, so THS-29's acceptance criterion "Chapter 3 = 8 pages" is
  not met and cannot be met by writing; only a trim can meet it. The chronology
  table and its caption take roughly one page of the 15.
- **Chapter 6 is over its page budget with two sections unfinished** (THS-38, D-041; remeasured 30 Oct). `ch6.typ` targets 12 pp. In a final-mode build on 30 October the chapter runs about 17 pages (pages 47 to 63): sections 6.1 to 6.5 and Break Dates, The 2022 Validation and The Band of Inaction (pre-war only) are written, and the Post-Break VECM and the pre/post comparison in the band section are still placeholders. Meeting the budget needs a trim or a revised target, as for Chapter 3 (above); which one is the author's call. Owner: the author, before the Gate 4 full draft.
- **Two optional S4 items were not done** (close of the fourth phase, 30 Oct). Both were optional in the plan or outside what THS-49 asked, and both are parked here. (1) The comparison with Liao and Wang's Table 4 (their 2022 pre-intervention estimates): the validation reproduces 17 of 18 statistics of Table 2 and the three trace statistics of Table 3 but not Table 4 at any lag (D-060, D-061), and checking our figures against the paper's Table 4 needs the PDF, which the project does not read. Owner: the author. (2) A Chapter 5 method paragraph for the 2022 validation, which THS-49 was closed without (it was delivered under THS-47); reopen THS-49 if it is wanted.
- **Nine pre-existing `ruff` findings** outside `src/` and `tests/`:
  `notebooks/01` (1), `notebooks/03` (4), and four in working scripts that are not part of this
  repository. `ruff check src/ tests/` is clean.

## 5. Resolved, kept for the reasoning that led there

- **The `g2-replication` tag** (THS-40, D-042). The tag was reported as a local annotated tag
  that was not in the repository (origin had only `g1-data`). **Resolved 5 Nov (THS-57):**
  origin carries an annotated `g2-replication` on `e03bba1`, the merge commit of the pull
  request that carries the verdict; `g3-core` is likewise on `8282652`.
- **Four decisions owed at Gate 2.** **Resolved 19 Oct (THS-40, D-043):**
  - *20 April 2020* (D-016, D-036, D-037): kept, and every estimate that spans it is
    reported beside the one without it. The dropped-day cell stays the Gate 2 anchor. An
    impulse dummy was rejected as new, unregistered analysis.
  - *Which window the VECM carries forward* (D-034): the replication window for fidelity
    and Gate 2, the pre-war window as the baseline for the break comparison.
  - *Which bootstrap leads* (D-038): the pre-registered block length, with independent
    resampling beside it.
  - *The OPEC basket file* (D-039): not chased; N stays 3. This supersedes D-039's plan
    to add it as a fourth series.

- **The half-life formula** (close of the third phase: the Results scaffold had `ln 2 / |ln(1 + alpha beta')|`,
  the proposal `-ln 2 / rho`). **Resolved 18 Oct (THS-37, D-040):** the exact discrete form
  `ln 2 / |ln(1 + beta'alpha)|`, which Chapter 5's half-life equation carries.
- **The "I(0)" outcome of the unit-root rule** (THS-33, D-033; D-008's text does not state it).
  **Resolved 19 Oct (THS-40, D-045):** the author approved it as disclosed in Chapters 5 and 6,
  an extension that changes no pre-registered rule and no code. What the thesis does with the
  five ambiguous series stays open in section 2.

- **`tests/simulated.planted_panels` ignored its `outlier` argument** (found in THS-38's
  review, introduced in THS-36). The body hard-coded -60.0, so
  `tests/test_alpha_checks.py` line 131, which passes -400.0, ran with -60; and the
  replication pair ran to whatever `end` was asked for, which made a test of which
  panels a stage reads vacuous. **Resolved 18 Oct (THS-38, D-041):** the argument is used,
  the replication pair ends at `config.FFR_END`, and `tests/test_simulated.py` pins both.
  No test changed its verdict.
- **The pre-registration's `k_ar_diff`, `det_order` and levels-not-logs** were carried open from
  4 October as pre-registered and unamended. **Resolved 16 Oct (THS-34, D-034):**
  the author chose USD levels and two lagged differences as the headline cell of
  T8 and an unrestricted constant throughout, with logs and one lagged
  difference in the grid beside it. The pre-registration was deliberately left
  as written, so its "VAR(2)" still reads as a levels order; D-034 is the record
  that the replication is estimated with two lagged differences. The window
  decision that remained was settled on 19 October (D-043, first item above).
- **The Gregory and Hansen (1996) PDF had no text layer, so §3.4 described it
  from the methods notes and the entry carried `VERIFY`.** Resolved
  12 Oct (THS-31, D-032): the held scan, which is the journal reprint (*Journal
  of Econometrics* 70, 99 to 126), was rendered and OCR'd locally and read. The
  three alternatives, the null, the single unknown break and the loss of power of
  the ordinary test all match; the paper's search range of 15 to 85 per cent of
  the sample is now cited in §3.4. The caveat sentence and the `VERIFY` note are
  gone.
- **The literature review ended on a placeholder sentence** saying the
  cointegration wave "runs from" Liao (2012) to Gronwald et al. (2024).
  Gronwald is not a cointegration paper and Liao (2012) had no venue.
  **Resolved 12 Oct (THS-32, D-031):** the last section of the review is
  written, Liao (2012) is no longer cited, and Crossref shows a published
  article under another title. The first review of that section then found
  the band of inaction described as answering an objection about speed, which
  is the adjustment coefficient's job; the sentence now gives both.

- **The cutoff's dollar price rested on a carried FX rate exactly at
  `config.FILL_CAP`.** `DEXCHUS` is daily data released in weekly batches, so
  three successive pulls (27 Sep, 4 Oct, 5 Oct) left it at 2026-09-25, five days
  short of the cutoff and exactly at the cap with no margin; the 5 Oct pull
  returned byte-identical data and `src.freeze` refused the vintage.
  **Resolved 2026-10-07 (THS-25, D-023):** a pull timed after the weekly release
  reached `DEXCHUS` through 2026-09-30, so `fx_last_obs` now equals the sample
  end and the cutoff takes a same-day rate at lag 0. The longest carry anywhere
  fell from 3 business days to 2. Kept here because the diagnosis was the
  valuable part: the failure looked like a stale pull and was actually a release
  calendar, and "pull again later" was the wrong fix three times running.

- **THS-24's Urals half was filed as a scope conflict; it was a source
  problem.** This register said the Urals half conflicted with the project's out-of-scope list and
  that the standing suggestion was to retitle the issue and close it. Wrong on
  both counts: the plan's priority list puts the *2022 validation case* under **MUST (never
  cut)** and only the *Urals/ESPO chapter* under **WON'T**, and `PROPOSAL.md`
  §9 says in the same row that Urals is used "only in the 2022 validation
  case". The series was in scope all along. What had never been established was
  the source, and there is no free, citable, machine-readable one --
  investigated in `docs/research/2026-10-07/urals_data_sources.md`.
  **Resolved 7 Oct by the author: Urals is cut** and the validation case runs
  against Liao & Wang's published FRED-based 2022 estimates instead (D-022).
  The Brent–Urals leg is parked as optional in the plan. Kept here because
  the two-things-one-word confusion sat in the record for two days and is the
  kind that repeats.

- **T2 could silently mix data vintages.** `src.rolls` resolved Brent/WTI and SC
  independently, and because `--sc-contracts` is opt-in and costs ~35 minutes,
  the natural workflow refreshes the six series often and the archive rarely --
  so a table built from two vintages was the default outcome, not an edge case.
  **Resolved by D-014**, `src/snapshot.py`, which resolves one date carrying
  every series a stage needs and reports what fresher data it ignored.
- **The SC per-day cache never invalidated.** Keyed on the trading date alone,
  so an INE revision to a settled day would survive every rerun, and because the
  manifest sha256 is taken over the concatenated cache it could not distinguish
  "vendor unchanged" from "cache stale". **Resolved by `--refresh-sc-cache`.**
- **`src/run_all.py` did not exist**, making Definition of Done point 2
  unsatisfiable for every issue closed before 5 October. **Resolved by THS-24's
  rebuild half (D-017)**, which also added the `#num` completeness guard.
- **Monday 2019-04-22 absent from the SC archive.** **Investigated by THS-23**:
  confirmed to fall in no Chinese public holiday, with Shanghai alone closed.
  Now a named limitation rather than an open question, though its cause is still
  unresolved -- see §3.
- **The directional roll gap** is now measured, tested and reported in §3.2
  with `roll_gap_sign_test_p`, closing D-011's option (B) for SC.
- **T2's read-back dtype.** `roll_gap_pct` is null for every Brent and WTI row
  and those sort first, so Polars' 100-row inference typed the column `String`.
  Documented in `src/outputs.py`; Typst reads every cell as text, so the thesis
  was never affected.
- **D-009's qualitative wedge is quantified** (nearest equals highest-volume on
  48.3% of days), and the five `SC0` zero settlements are nulled at the
  normalisation seam.
- **The illustrative events chart (`docs/images/events_2026.png`) was stale** since the yfinance exclusive-`end`
  fix extended Brent and WTI to the cutoff. **Regenerated 2026-10-08**: all three
  series now end on 2026-09-30. It also gained a second consumer, `docs/GUIDE.md`
  §2.8, which is the more durable fix — a committed image with one consumer and
  no reason to be rebuilt is how it went stale in the first place.

- **§5's $35 Dated Brent premium is unsupported and is not in T5.** The project's
  data rule 1 cites the EIA for "more than $25/bbl in April 2026"; OEF 149
  documents the *Dubai* physical premium peaking in mid-March, a different
  series; nothing read states $35, and this project holds no Dated Brent data.
  Either find the source or drop the claim from §5 before the final build
  (D-026).
  **Resolved 14 Nov 2026 (THS-75).** The EIA article the project cited
  (Today in Energy, 7 April 2026) was read in full. It reports that the
  Brent-WTI futures spread peaked at $25 a barrel on 31 March and attributes it
  to a larger rise in Brent, and it does not mention Dated Brent at all. Chapter
  3 states only what the article says. The claim that Dated Brent traded more
  than $25 over Brent futures in April has no source and is not made anywhere in
  the thesis; the draft-only note in Chapter 4 that asked for one is deleted.
  The project's data rule 1 still carries the unsupported parenthesis.

## 6. Provenance

Consolidated on 6 October 2026 from three files removed from `docs/research/`:

| Source file | Contributed |
|---|---|
| `2026-10-04/ths19_open_items.md` | §2 thin prints and the roll gap, §4 housekeeping, most of §5 |
| `2026-10-05`, a status note | §1's pattern, the Gate 2 risks now in §3, §4 |
| `2026-10-06`, a status note | §1's later rows, §2 Urals, §3 FX and the unexplained closures |

Material in those files that was **process rather than record** was not carried
over: the command sequence for the next working day, with its two ordering
traps; issue status, which is in Jira; and working notes that are not a thesis
artifact.
