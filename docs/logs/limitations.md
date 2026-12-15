# Limitations

A rolling file: every time something is imperfect (short window, currency, session
timing, a data-source compromise), add a bullet here. Chapter 7 is assembled from
this file (detailed plan section 6).

- **Roll expiry calendar uses no holiday table (THS-18, D-011).** `src/ingest/rolls.py`
  computes Brent and WTI contract expiry dates on a plain Monday-Friday calendar.
  CME's rule is stated in London business days for Brent and (implicitly) US
  business days for WTI; neither is implemented, so an expiry can be misdated by a
  day or two around a UK or US holiday. Checked against three published 2026 dates
  per series (none near a holiday), which confirms the core arithmetic but not the
  holiday-adjacent cases. The roll-date search window absorbs a small date error.
- **Roll-gap size is not measured, only an approximate roll date (THS-18, D-011).**
  yfinance has no per-contract history for `BZ=F`/`CL=F` (every expired monthly
  contract ticker tried returned zero rows), so `T02_roll_dates.csv` records when a
  roll likely happened, detected as an anomalous jump against a local baseline, not
  the size of the gap. Roll-gap-adjusted returns for the risk chapter are deferred
  to whichever issue first estimates hedge ratios or VaR. The hedge ratios (THS-59,
  D-073) take option A of D-011 and drop the roll rows of both legs.
- **A real market move can be indistinguishable from a roll gap using price data
  alone (THS-18, D-011).** The jump detector cannot tell a genuine roll splice from
  a real event that happens to fall in the same window; of 206 contract months
  checked, 18 were flagged, clustering around independently dateable events (the
  Dec 2018 sell-off, the COVID crash, the 2026 war) rather than evenly. A contract
  month with no flagged jump uses the computed expiry date itself.
- **The SC front-line series carries 97 unadjusted contract splices (THS-19,
  D-013).** The series required by the project's data rule 4 and used by FFR is the
  nearest monthly maturity, spliced unadjusted at each switch. The roll gap --
  the two contracts compared on the last day both are quoted, so no market move
  contaminates it -- has a median absolute size of 1.75% (mean 2.34%, 90th
  percentile 4.61%); 42 of the 97 exceed 2% and 10 exceed 5%. **The error is
  directional, not symmetric**, which makes it worse than noise of the same
  size: the signed gap is positive at 79 of the 97 rolls, median +1.38%, because
  SC was in contango for most of 2018-2025 so the contract rolled into is priced
  above the one expiring; the gaps turn negative mainly in the 2026 war period,
  when the curve flipped to backwardation. Separately, the spliced series prints
  a median absolute return of 2.38% on a roll date against 1.04% on an ordinary
  day, but that figure is the gap PLUS the day's genuine move and is reported as
  `spliced_return_pct`, not as the gap. Not corrected: adjusting the levels would
  depart from a pre-registered rule and from the object the replication target
  itself used. This is the first thing to examine if the Gate 2 alpha_SC
  replication misses.
- **FFR's roll-yield argument is contradicted, not confirmed, by our own data
  (THS-19, D-013).** FFR sets roll effects aside on the grounds that its
  cointegrating coefficients sum to about -0.04, so roll yields "largely
  cancel" -- an argument, not a test (paper summary 1, limitation 261). SC's
  rolls are measured here for the first time and they do not cancel: 79 of 97
  are positive with a median of +1.38%. A one-directional artefact does not
  average away with more observations, so the cancellation premise does not hold
  for the SC leg. Stated as a limitation of the replication target rather than a
  correction to our own series, which stays unadjusted by rule.
- **The SC front-line contract is sometimes barely traded (THS-19, D-013).** On
  241 of 2,068 trading days (11.7%) the nearest contract traded fewer than 100
  lots, and on 39 of those it traded none at all, so its settlement is a mark
  rather than a discovered price. INE liquidity concentrates in deferred months,
  which is the same fact that makes `SC0` the wrong series (D-009); taking the
  nearest contract trades a liquidity problem for a maturity-matching one. The
  thin days are reported (`volume` travels with the series) but not filtered.
- **"Front month" is not always the next calendar month for SC (THS-19, D-013).**
  On 156 days (7.5%), concentrated in SC's first year, the nearest listed
  delivery is more than one month ahead because the intervening months were not
  listed. The selection records this as `months_ahead` rather than forcing a
  one-month assumption, but the series is not a constant-maturity object.
- **The SC build cannot be cross-checked against Datastream `SICC.01` (THS-19,
  D-013).** FFR's SC series is `SICC.01`; there is no Datastream access here, so
  the construction is verified against INE's own per-contract listing and the
  published FFR statistics, never against the vendor series FFR actually used.
- **`SC0` carries five zero settlements, now nulled (THS-19, D-013).** Sina
  reports `settle = 0.0` for the SC0 main-contract series on 2018-03-26,
  2019-04-30, 2021-12-30, 2023-08-28 and 2024-09-25, on days with normal
  open/high/low/close and 40,000-243,000 lots of volume. They are missing values
  encoded as zero and are nulled in `src.ingest.download._normalise_sc`; the archived
  raw file keeps the vendor's `0.0`. No headline result depends on this: `SC0` is
  a robustness comparison, not a system series (D-009), and the per-contract
  archive used for cointegration, VECM and TAR has no non-positive values in any
  of its 41,135 contract-days. Anything quoting an `SC0`-derived settlement
  statistic should state the denominator as 2,063 of 2,068 days.
- **The SC calendar makes the FFR replication panel shorter than the published
  one (THS-19, D-013).** FFR draws Shanghai from Datastream, which pads
  non-trading days onto a weekday calendar: over 2018-03-26 to 2023-06-30 it
  reports 1,373 daily and 273 weekly observations. The project's data rule 3 requires
  the exchange's own calendar with nulls preserved, which gives 1,278 trading
  days (6.9% fewer) across 269 distinct ISO weeks of a possible 275. The six
  missing weeks are whole-week INE closures -- Chinese New Year 2019, 2020, 2022
  and 2023, and the National Day holiday in 2018 and 2022 -- so they cannot be
  forward-filled from SC's own data at any `FILL_CAP`. The Gate 2 replication
  therefore runs on a shorter weekly panel than the published one by
  construction. Not a defect to fix: padding to a weekday calendar would breach
  a pre-registered data rule. Flagged because a 4-week shortfall against the
  published N is a candidate explanation for any replication mismatch, and it is
  better known before the gate than after.
- **`DEXCHUS` is a New York noon rate, not a Shanghai close (THS-20, D-015).**
  The SC leg is converted to dollars with FRED `DEXCHUS`, which is the
  Federal Reserve's noon buying rate in New York. INE's trading day closes
  hours before that rate is struck, so the dollar SC price on any date pairs a
  Shanghai settlement with an exchange rate set later the same calendar day.
  The mismatch is a session-timing artefact, not a mispricing, and it cannot be
  removed from free data -- an intraday Shanghai-close CNY/USD fix is not
  available here. Its direction is predictable: on days when the yuan moved
  between the Shanghai close and New York noon, the converted price absorbs
  that move. This is also why the project's data rule 5 requires every Stage A-D test
  in **both** currencies rather than treating USD as canonical, and why the CNY
  series is kept in `data/processed/sc_cny.parquet` alongside the USD one.
- **4.1% of dollar SC prices use a carried exchange rate (THS-20, D-015).** FX
  prints on US business days while SC trades on the Shanghai calendar, so the
  two disagree on 85 of 2,068 days; those days take the most recent rate on or
  before them, bounded at `config.FILL_CAP` business days. 1,983 days (95.9%)
  have a same-day rate, and the longest carry is **2** business days, arising
  where a United States market holiday falls inside a week Shanghai trades
  through: 2018-12-25, 2020-11-27 and 2020-12-25. Kept rather than fixed,
  because no free source publishes a Shanghai-close fix; the CNY series is
  retained alongside so every Stage A-D test can run in both currencies
  (the project's data rule 5).
  The cutoff is **not** among the carried days: its dollar price rests on a
  same-day quotation. It was carried, at exactly `FILL_CAP`, until 2026-10-07;
  that half of this entry was fixed rather than accepted, so it lives in
  `errata.md` §5 and D-023 rather than here.
- **WTI's negative settlement has no logarithm (THS-26, D-024).** WTI settled
  at -$37.63 on 20 April 2020, the only non-positive price in the panel. Every
  statistic in T4 is of log levels or log differences, so that observation and
  the two differences either side of it are absent from WTI's columns: three of
  1,921 pre-war observations, published as `desc_wti_log_excluded` so the
  difference against Brent's $n$ is explained rather than noticed. Kept rather
  than fixed, because the alternatives are worse -- removing the day would
  discard a real settlement, and shifting the series to make it positive would
  change every return. All three fall in the pre-war window, so no post-break
  statistic is affected. The price itself remains in the panel (D-016). The unit-root suite (T6) removes
  that one observation and joins the series across the gap instead (THS-33, D-033).

- **Two closures in the sample are unexplained (THS-23, D-019).** Every gap in
  the three series is attributed to a public holiday except three venue-closures
  on two days. On 2018-12-05 both Atlantic venues closed while Shanghai traded,
  with no US or UK public holiday; on 2019-04-22 Shanghai alone closed with no
  Chinese holiday inside a week. The first looks like a one-off closure of the
  US exchanges, the second as much like a hole in the vendor's history as a real
  closure, and price data cannot tell those apart. Neither is reclassified on a
  guess. The second matters more than the first, because an unrecorded vendor
  gap in SC would mean the front-line series is missing a day the exchange
  actually traded, which no later stage could detect.
- **Gap attribution uses PUBLIC holidays, not exchange calendars (THS-23,
  D-019).** The `holidays` package supplies national public-holiday calendars,
  and an exchange may close when the country does not, or trade when it does.
  This is why one closure is classified as an exchange extension and three
  remain unexplained rather than every gap resolving cleanly. It also means a
  gap could in principle be attributed to a public holiday that happened to
  coincide with a closure having a different cause. 153 of 155 Shanghai gaps and
  78 of 79 for each Atlantic series are accounted for, so the residual risk is
  small, but it is attribution by coincidence of date, not by an exchange notice.
- **A re-pull between midnight and 07:00 local fetches nothing (THS-23,
  D-019).** `src.ingest.download` names each vintage folder for the **UTC** date and
  skips a series already present for that date. The author's clock is UTC+7, so
  in that window the current vintage is still the previous UTC day's and a
  re-pull is silently skipped rather than attempted. Pull after 07:00 local, or
  the data will appear not to have updated when in fact nothing was requested.
  Compounding this, FRED's weekly H.10 exchange-rate release lands about
  20:15 UTC, which is 03:15 the next morning local -- inside exactly that window.
- **A daily row is not one synchronous observation (THS-22).** INE, ICE and
  NYMEX trade in different and only partly overlapping sessions, so the three
  settlements in a single panel row are struck at different clock times and
  therefore under different information sets. Yang & Zhou (2020) find SC
  *adjusts* to overnight Atlantic information while *leading* during INE's own
  daytime session, so the offset has a direction: a Shanghai-referenced daily
  panel will tend to show SC responding, because the Atlantic close preceding it
  is already in SC's information set. No alignment available here removes this --
  it would need intraday data, which the project does not have. The weekly
  frequency absorbs a session offset that a day cannot, which is one reason
  Chapter 5 reports both. The practical consequence is a bound on
  interpretation, not a correctable error: a short-horizon difference in
  adjustment speed between venues must not be read as evidence about market
  structure without stating that session timing could produce it.
- **The staleness cap counts Monday-to-Friday with no holiday table (THS-20,
  D-015).** `src.ingest.currency` measures how old a carried rate is in business days
  using a plain weekday calendar, the same simplification `src.ingest.rolls` makes for
  contract expiry and for the same reason: this repo has neither a US nor a
  Chinese holiday calendar. Around a US holiday the measured staleness can
  therefore understate the true gap by a day, which could admit a rate one day
  older than the cap intends. Checked over the full sample: the measured lag
  never exceeds 3, and only one day reaches it.
- **Our weekly panel has 404 of 445 Mondays (THS-21, D-016).** The weekly
  series is the Monday observation, anchored to match the replication target.
  41 Mondays in the 2018-03-26 to 2026-09-30 span were not SC trading days --
  Chinese public holidays spread across the calendar, of which the Spring
  Festival and National Day account for 20, not the majority an earlier version
  of this entry claimed -- and no value is invented for them, because filling a
  Shanghai non-trading day from another
  calendar is what §6 rule 3 forbids. Weekly estimates therefore run on 404
  observations rather than the 445 a padded calendar would show, which is the
  same divergence from FFR's padded panel already recorded for the daily
  frequency.
- **139 Atlantic observations are carried, not traded (THS-21, D-016).** Brent
  is carried forward on 69 of 2,068 panel days and WTI on 70, where SC traded
  and the Atlantic contract did not. Each is bounded at `config.FILL_CAP` days
  and flagged in a `brent_filled` / `wti_filled` column, so any stage can
  exclude them; past the cap the value is null instead. This is the bounded
  fill §6 rule 3 permits, under the reading that its "never forward-fill across
  calendars" clause forbids inferring one series from another's values rather
  than carrying a series forward from its own. The fill runs along the Shanghai
  rows, so the value carried is the one on the previous Shanghai trading day. On
  every carried day but one that is the contract's own last settlement. The
  exception is 19 February 2024, the first session after the Spring Festival and
  also a US holiday, on which Brent and WTI carry their 8 February settlements,
  six Atlantic sessions old, and not those of 16 February (found by the
  whole-thesis review of 12 December 2026, D-094). One row per series is
  affected, and no result changes.
- **The weekly range is built from daily closes, not intraday data (THS-21,
  D-016).** `panel_weekly` keeps each ISO week's high and low so figures and
  descriptives retain the week's range, but these are extrema of daily
  settlements rather than true weekly OHLC: no intraday series exists for the
  SC front-line contract, and a weekly open would merely restate the Monday
  value the panel already carries.
- **The FFR-faithful panels carry unmarked stale values (THS-21, D-016).**
  `panel_ffr_daily` and `panel_ffr_weekly` pad every weekday with an unbounded
  forward-fill and carry no `brent_filled`-style flags, so a carried value
  there cannot be told from a traded one. This is deliberate: they reproduce
  the replication target's own panel, which applies no calendar alignment and
  no fill cap, and matching it is the only way Gate 2 can compare observation
  counts and coefficients against the published figures. They are an explicit
  exception to §6 rule 3 and must never feed Chapters 4-6, which read
  `panel_daily` and `panel_weekly` instead. The exceptions are the
  replication-window rows of T6, which test the integration order of the panel
  Gate 2 estimates on (THS-33, D-033), the lag-order and rank tables T7 and
  T8, which estimate on it (THS-34, D-034), the error-correction table T9
  (THS-35, D-035), and the forward-filled arm of the alpha reconciliation T10
  (THS-36, D-036).
- **T4 and F3 describe unadjusted front-line returns (THS-26, D-024).** The
  descriptive statistics and the rolling-volatility figure difference the
  unadjusted front-line levels, so each contract roll contributes a jump of its
  own to the return series. The project's data rule 4 reserves roll-gap-adjusted
  returns for the hedge ratios and the VaR/ES work -- where a roll jump would
  bias an estimate rather than describe the traded series -- so this is within
  the rule rather than an exception to it. It still matters for one reading: SC
  rolls more often than the Atlantic legs, so the finding that Shanghai is the
  least volatile leg is made against a series carrying *more* roll jumps, not
  fewer. The gaps themselves are measured and tested in §3.2.
- **The descriptive windows include carried Atlantic days (THS-26, D-024).**
  T4, F3 and the annualised volatilities read `panel_daily` as it stands, so the
  139 carried Brent and WTI observations above enter them as observations: a
  carried day contributes a zero return, and the first real print after a run of
  them a multi-day one. Both pull the Atlantic standard deviations down a little
  relative to SC, which is never carried. The flags exist (`brent_filled`,
  `wti_filled`) and a later stage may exclude them; the descriptive table
  deliberately does not, because its job is to describe the panel the rest of
  the thesis actually uses rather than a filtered variant of it.
- **Five of eight unit-root verdicts on the thesis's own panels are "ambiguous"
  at the baseline specification (THS-33, D-033).** Brent and WTI on the daily and
  weekly panels, and Shanghai SC in USD on the daily panel, fail the rule only
  because DF-GLS rejects at 5 per cent while ADF and PP do not and KPSS rejects.
  With a constant and trend all eight read I(1), and two of the three I(1)
  verdicts at the baseline have a DF-GLS p-value within 0.01 of the line. The
  thesis reports the ambiguity as the rule requires; it does not claim the
  full-sample series are cleanly integrated of order one. The tests also take as
  they come: the 97 unadjusted SC contract splices recorded above; the
  forward-filled Brent and WTI days kept in the panels (69 and 70 of the 2,068
  daily observations, 38 and 38 of the 404 weekly); one WTI observation, removed
  and spliced because its price has no logarithm; and the full sample only, since
  the post-break sample is too short for these tests to carry weight. The
  replication-window rows rest on the replication study's own panel, with its
  unmarked unbounded forward-fill, and are reported apart from the thesis's own.
- **The lag-order and rank tests are on the replication panel, in levels, with a
  headline chosen in view of the result (THS-34, D-034).** T7 and T8 read
  `panel_ffr_weekly`, so they rest on the replication study's own padded
  weekdays and unbounded forward-fill, and say nothing about the thesis's own
  panels. The headline is raw USD levels, while the first unit-root evidence for
  the same panel (T6, D-033) was on log prices; dollar rows were added (all four
  series are I(1) in dollars on both windows), and the rank changes with the
  transform: rank one in four of six USD-levels cells and in one of the eight log
  cells, the one at a long AIC-selected order. The headline cell, two lagged differences on USD levels, is the
  equation the replication target prints, but the author fixed it after a probe
  had shown it came nearest the published trace, so it should not be read as a
  specification fixed before the data were seen; the full grid is reported
  beside it. The deterministic term is not searched: the unrestricted constant
  was kept because its critical values are the published ones, although the
  study's text and the proposal place the constant in the cointegrating relation.
  The panel omits the week of 20 April 2020 so that its counts equal the
  published ones; the omission was inferred from those counts, which therefore
  cannot also confirm it. SIC picks no lagged difference on the full window, so "VAR(2) by
  SIC" is reproduced on the 221-week training window only. The criteria are
  statsmodels' per-observation forms, no p-values are reported because the
  package gives critical values only, and the Reinsel and Ahn correction rests on
  the factor as Johansen (2002) states it, the original paper not having been
  read; it is shown under two readings of its lag count.
- **The error-correction estimates are asymptotic, on the replication panel, and
  not reproduced in logarithms (THS-35, D-035).** T9 reads `panel_ffr_weekly`,
  with its padded weekdays, unbounded forward-fill and the omitted week of 20
  April 2020, and says nothing about the thesis's own panels. The standard errors
  of the adjustment coefficients are conditional on the cointegrating vector and
  the likelihood-ratio and t tests are asymptotic on 221 to 273 observations, with
  no simulated critical values or bootstrap, although the trace test over-rejects
  in samples of this length (D-034). The spread constant is minus the mean of the
  spread, a convention, and the published 0.4322 is not reproduced. In
  logarithms the trace test mostly finds rank two and, with one relation
  imposed, the adjustment of Shanghai is significant in three of eight cells (no
  lagged difference, and the long full-window order where the rank is one) and
  not in the others: the published pattern holds for dollar prices at every
  order and for logarithms at some.
- **Six of the nine series of Di et al. are not in the data (THS-36, D-039).** The
  archive holds Brent, WTI and Shanghai SC (and the yuan rate); Di et al. also use the
  OPEC basket, Dubai, Tapis, Minas and the Daqing and Shengli spot prices, from the Wind
  terminal. What could be found on 18 October 2026: Dubai only as monthly and annual
  IMF averages (FRED `POILDUBUSDM`), too coarse for the daily and weekly cells; the OPEC
  basket as a daily history compiled by a third party (Dataful, dataset 327, a sign-in
  is needed) while OPEC's own feed answers with HTTP 402 and a Cloudflare challenge;
  Tapis and Minas as weekly averages (Trend.az, from Energy Intelligence) and monthly
  tables behind access controls; nothing free for Daqing or Shengli. The design is three
  series (PROPOSAL section 9.1 keeps Dubai as an optional extension), so whether the
  composition of their system explains their result is not tested here. The OPEC basket,
  once planned as a fourth series, is not being added (D-043), and the data gap stays unless
  the supervisor can offer access to the Wind or Datastream terminals.
- **The alpha reconciliation is a three-series result, sensitive to one day
  (THS-36, D-036, D-037).** T10 crosses frequency, sample and the calendar for
  Brent, Shanghai and WTI, where Di et al. use nine series, so it shows what these
  three do under their frequency, sample and calendar and does not reproduce their
  number. Shanghai adjusts in 27 of 30 runs at the fixed orders, which are 10 cells
  at three orders on the same data; the exceptions are one cell that keeps
  20 April 2020, when WTI settled at -$37.63, which FFR's panel drops and the
  thesis's keeps (D-016). One observation therefore reverses the finding in a
  levels VECM on the thesis's own panels: no other week does, and impulse dummies
  for that week agree with dropping it. One cointegrating relation is imposed
  throughout although the trace test supports it in 7 of 35 runs, and the tests are
  asymptotic with conditional standard errors, reported beside a bootstrap, of which the
  one at the pre-registered block length of 20 leads (D-038, D-043). In Di et al.'s setting
  (rank two, three lagged differences, 461 rows) Shanghai still adjusts, and so it does
  in logarithms and in yuan except in a few weekly runs (D-038). The residuals are
  serially correlated in 11 of 30 equations and heteroskedastic in 19, and a bootstrap
  gives larger p-values than the chi-squared test in the weekly cells: with independent
  resampling Shanghai is significant in 9 of 10 cells, and at the pre-registered block
  length in 3, a block that inflates the null distribution on simulated data. The nine
  series are not examined.
- **The pre-war model imposes one relation where the trace test finds three, and one day
  decides who adjusts weekly (THS-38, D-041).** The extended VECM covers 26 March 2018 to
  27 February 2026 on the thesis's own panels. One cointegrating relation is imposed, as in
  the replication, but the trace test finds full rank in 15 to 17 of the 17 dollar
  specifications, depending on the small-sample correction, and rank one in at most one,
  so the coefficients describe an imposed relation. As in the
  reconciliation, 20 April 2020 decides the weekly pattern: without it Shanghai adjusts in
  every dollar specification and Brent and WTI in none, and with it the weekly cell has WTI
  adjusting and Shanghai not. Daily, Shanghai adjusts either way and the day adds Brent
  and WTI. Both are reported, no bootstrap has been run on this window,
  and the weekly sample ends on 9 February 2026 because Shanghai was closed for the Spring
  Festival.
- **The Gregory-Hansen test is calibrated on simulated systems, not on oil prices (THS-42,
  D-047).** The test uses the asymptotic critical values for two regressors, and its size and
  power were checked only on simulated I(1) systems of 200 rows with white-noise shocks and a
  stationary AR(1) error: it rejects about as often as its nominal 5 per cent on three unrelated
  walks, and the regime-shift model finds a break in the slopes far more reliably than the
  level-shift models do. The post-break window is 147 daily and 29 weekly observations, where
  power will be lower, and real crude prices have heavy tails and volatility clustering that the
  simulations do not include. The 1 and 10 per cent values were not simulated. A failure to reject
  on the post-break window is therefore weak evidence about the relation and is not read as
  fragmentation, which is also the pre-registered rule.
- **The Gregory-Hansen test cannot place the closure, and its dated minima are weakly
  identified (THS-43, D-048).** The search keeps 15 per cent of the rows clear of each end, so
  on the full sample the last break tried falls in June 2025 and the 147 daily and 29 weekly rows
  from 2 March 2026 lie after it: the test says whether a one-break relation holds over 2018 to
  2026 and nothing about whether it survived the closure. Every one of the 120 specifications
  rejects the null of no cointegration, but the daily statistic is below its critical value at
  every break tried, so the break at which it is lowest is not a detection, and for the ADF statistic 86 of the 120 minima (64 for
  `Zt`) lie within 60 days of an edge of the search range. The dates are reported and not
  read as break dates. Brent is the only series regressed on, and the critical values are
  asymptotic.
- **Bai and Perron's number of breaks is not a finding, and a break near the closure is one of
  up to five (THS-44, D-049).** The pre-registered BIC assumes uncorrelated errors and, on a
  persistent series with no break, finds one in almost every simulated draw; on the pre-war
  spread it selects four or five breaks in every one of the 24 cells, so the count is reported
  beside the sup-F tests and is not read. Only a minimum regime of 5 per cent can isolate the
  147 daily rows after 2 March 2026 (15 per cent, the pre-registered value, cannot), and there
  a break falls within 60 days of the date in every cell, with a 90 per cent interval that holds it, and is neither forced against the
  trimming nor clipped by the sample, in seven of the eight cells (77 to 119 days wide). That is a statement about the mean of the spread
  and not about whether Shanghai still adjusts. The spread is the static pre-war regression;
  the intervals assume one long-run variance and are conditional on the number of breaks; the
  sequential sup-F tests are not run; and the critical values are simulated and not Bai and
  Perron's tables.
- **The roll cross-check cannot discriminate, and a match with an event is one of up to five breaks
  (THS-45, D-050).** The roll windows of the three futures series cover 84 per cent of the daily rows and 81
  per cent of the weekly ones, so a break lies inside one almost wherever it falls (100 of 107 Bai-Perron
  breaks, against a base rate of about 82 per cent, and the dates repeat across cells), and every break is
  within 9 days of some roll. T25 reports the distance, the window flag and the base rate; it does not show
  that a break is, or is not, a roll artefact. Repeating the search on a roll-gap-adjusted series, or splitting
  by the size of the nearest roll's gap, would, and is not done. The chronology holds four candidate dates in
  2026, so the eight 5 per cent breaks within 60 days of one say where the spread's mean moved, not why.
- **The calibration of the break search is for gaussian noise with one change of level (THS-44, D-054).** T27 says how
  often the 5 per cent search puts a break within 60 days of 2 March when nothing moved there: 8.6 per cent (daily) and 1.6
  (weekly) with the pre-war noise, 43 and 15 per cent with the noise 2.4 and 2.1 times as loud after the closure as the data
  show. The noise is an autoregression fitted to the pre-war residuals, gaussian, with the one change of level, so volatility
  clustering is not reproduced and the rates are, if anything, low; the structure is the 5 per cent partition's breaks before late
  2025, taken as true; the BIC chooses the maximum of five breaks in almost every series, so the count it picks is censored;
  and the eight cells of T12 are one dataset. The shift at the known date (T26) is $2.5 against the last two years
  and $1.3 against all pre-war rows, and the thesis reports both, each against a reference simulated for it (D-056): the z of the
  first is borderline (p 0.04 to 0.08), the second is not significant.
- **The reference of the shift test is a gaussian autoregression, and the placebo has few independent windows (THS-44, D-056).** A Newey-West z with a
  bandwidth that is a large share of the window rejects 12 to 23 per cent of the time when nothing moved, so T26 reads each z against a reference
  simulated for its own window (`p_sim`, `crit_05`) and beside a placebo of the same statistic at every pre-war date. The reference takes the 5 per
  cent partition's breaks as true and the noise as gaussian, so volatility clustering is not reproduced; the placebo's windows overlap (about thirteen
  disjoint ones in the pre-war daily sample) and a real shift in the pre-war spread is in it. The two sub-windows hold as few as 26 daily and 5 weekly rows.
- **The band is not estimated on a spread without Shanghai's roll gaps (THS-123, D-096).** Only the test of the shift and the 5 per
  cent break search were repeated with the gaps taken out. The threshold before and after the closure comes from unadjusted
  levels, so it may carry some of those steps. Section 8.2 says so; nothing was rerun, because the analysis is frozen.
- **Only the SC leg of the spread can be adjusted for roll gaps (THS-44, D-011, D-056).** T29 takes the measured gaps of the SC rolls out and finds the
  shift and a break near the closure still there; the gaps of Brent's and WTI's rolls are not measurable, because only their continuous series are held,
  so an artefact in either is not excluded. The roll on 2 March itself carries a gap of +1.96 per cent in the Shanghai leg and the six later ones compound to
  +14.4 per cent, so the unadjusted spread is lowered after the closure, and the date of the nearest break moves with the adjustment (14 January against 17
  March, daily), so it is not read closely.
- **The stationarity tests of the spread allow no break, are sensitive to the lag, and the critical values that allow for persistence are for 300 rows (THS-44, D-056).**
  T28's Engle-Granger test finds the pre-war spread stationary in 7 of 8 cells with the lag the Schwarz criterion chooses and in 4 of 8 with the longer
  one the Akaike criterion chooses, and Phillips and Ouliaris's, which takes no lag, in 8 of 8; the weekly yuan cell with the day dropped fails the first
  at either lag. Neither allows a break in a window in which T12 finds several shifts in the mean, which lowers their power. The sup-F critical values
  for a persistent series (T24) are for the six headline cells, 1,000 draws and 300 rows, which is conservative for the daily samples of about 2,000 rows.
- **Liao and Wang's Table 4 is not reproduced, and the reason is not known (THS-47, D-059, D-060).** With the data, the unit-root statistics (17 of 18) and
  the three trace statistics reproduced exactly, the rank-one estimates are not: our cointegrating vector is (1, 1.91, 5.54) against their (1, -2.44, 1.53),
  our adjustment coefficients are -0.0011, -0.0003 and -0.0028 against -0.0119, -0.0004 and -0.0012, and none of the lags 0 to 8 with an unrestricted constant gives theirs (T30
  keeps them all; a restricted constant, no constant and the second and third eigenvectors were also tried, at lags 1 to 3, in the exploratory notebook
  work and did not give it either, and are not in the table). The published figures were typed from the summary of the paper and not from the paper, so a transcription error is
  possible and the author should check them against it. The validation is therefore of the data and of the tests of integration order and rank, not of the
  estimates, and its critical values are the asymptotic ones, which differ from the three they print (31.52, 17.95, 8.18). The one other miss is the
  Phillips-Perron statistic of the USD/EUR differences, -37.070 against -37.075.
- **The date test of 24 February 2022 is calibrated in one cell, with gaussian noise, and its rates are for the search of this sample (THS-47, D-060).** The
  chance rate of a break near the date (T13) is simulated for the headline cell of each frequency and trimming only, from the partition found in that
  cell with the breaks within 180 days of the date removed and autoregressive noise fitted to its residuals, so volatility clustering is not reproduced and
  the rates are, if anything, low; the other 18 cells have the break nearest the date but no rate. The 24 cells share one sample and are not independent
  checks. The Gregory-Hansen search has no simulated rate: its dates are set against a placebo in time, which is uninformative when none is near the event,
  and what it says is that its dates cover only 17 to 25 per cent of the search range.
- **The validation inputs are spot prices and a gold index that FRED marks for approval before redistribution, and they have an archive of their own (THS-47, D-059, D-061).**
  Brent spot is the series the thesis otherwise uses for robustness only (D-001), the gold index carries FRED's "Pre-Approval Required" tag, and the three files
  are downloaded by `uv run -m src.ingest.download --validation` into the raw folder, which is not committed, with their sha256 in the manifest. `freeze` keeps them
  out of the vintage's archive and `uv run -m src.ingest.freeze --validation` writes them an archive of their own (`VALIDATION_SNAPSHOT` in the manifest), so a restored
  checkout can rebuild T30 offline once that archive is unpacked into the raw folder. Neither archive is uploaded by a script; the gold index's terms of redistribution
  have not been read, and the second archive should not be shared without reading them. T30 gives the same figures only while FRED's histories do not change; the
  rows it uses are from 2016 to 2026 and the pre-invasion ones have not been revised.

- **The band is weakly identified, and the threshold is often pinned at the trimming bound (THS-48, D-062).** In T17, 18 of 56 specifications have the least-squares threshold within 2 points of the 10/90 trimming bound, 9 daily and 9
  weekly, and the weekly profile of the residual sum of squares falls to the 90 per cent bound at every delay (notebook 18). On daily data the profile is nearly flat (the whole range is within about 15 per cent of the minimum) and its minimum
  moves with the delay, so the threshold runs from $0.18 to $2.87/bbl. An interval that sits at the bound (the independent one at the daily headline is narrow, while the blocked one is several times wider) is not evidence of precision, and
  a width in dollars should not be read as a measured arbitrage cost without this.
- **The interval for the threshold is a percentile bootstrap from an estimated model, and it fails where the model is unstable (THS-48, D-062).** A percentile bootstrap of a threshold is not known to be consistent (Hansen 2000). The draws are
  simulated from the fitted band model, which at weekly delay 2 has an outside slope of -1.57 on 37 rows and runs away in 38 per cent of the independent and 59 per cent of the blocked draws; those are dropped, their share is in T17
  (`lam_dropped`, `lam_dropped_block`), and above 5 per cent the interval is marked `lam_unreliable`. Dropping them selects the stable part of the bootstrap distribution.
- **The unit-root statistics are read against bootstraps, and the unit-root one is an analogue of Caner and Hansen's (THS-48, D-062).** Theirs has a switching variable that is a lagged change; here it is a level, so the series is built by
  summing and the threshold is not identified under that null either. The larger of the two p-values is used for linearity, and the unit-root statistics are read against the unit-root draws alone. The estimated threshold is not
  allowed for in the Wald decomposition's chi-squared, so it is read against the bootstrap too; the outside regime at the trimming bound has as few as 37 weekly rows.
- **The spread is a fitted regression and the unrestricted fit is descriptive (THS-48, D-062).** The spread is Brent less a static relation on Shanghai and WTI fitted on the pre-war rows, so its three coefficients are estimated and their
  uncertainty is not carried into the threshold. The unrestricted two-threshold fit has no interval and finds a very thin middle regime at the daily headline (0.82 to 1.03), so it is not comparable with the symmetric band; M-TAR is not built.
- **20 April 2020 moves the headline, and the first step of Fattouh's procedure does not stop the search (THS-48, D-062).** The headline keeps the negative day, and the spread then has one point 36 dollars from its mean; the weekly threshold is
  $2.57 with it and $0.34 without, and the daily $2.87 and $2.24. The thesis-wide treatment of the day is still the author's decision. The spread's integration order is ambiguous in all eight cells, so there is no stationary case in
  which the threshold test would be skipped.
- **The post-break rank rests on 147 daily and 29 weekly rows and is descriptive (THS-50, D-063).** The Johansen critical values are asymptotic, and the Reinsel-Ahn correction, the only allowance for a short sample, is
  read under two lag counts that disagree in six of the post-break specifications (daily with no lagged difference, the corrected rank is 1 under one reading and 2 under the other; weekly at five lagged differences, 1 and 3), and where they agree they can still part from the raw rank: at two lagged differences the weekly corrected rank is 0 under both while the raw rank is 1. The window holds one regime and one event. The thesis reports
  the post-break rank as a description of this sample, beside the raw and corrected statistics, and does not write a change in rank as the loss of a long-run relation, since the pre-war window's full raw rank on USD levels is also what
  stationary series produce (the spread's integration order is ambiguous, D-062).
- **The order the criteria pick on the 29 weekly post-break rows cannot be estimated (THS-50, D-063).** Schwarz and Akaike both choose 5 lagged differences there, which leaves 23 rows for 16 regressors per equation; the
  statistic is large (raw rank 3) and means nothing. T14 keeps the row and flags it `thin` (more than half the rows used by regressors; a tuning choice of the stage) instead of capping the search, so that every order searched
  is reported.
- **The headline test has little power on the post-break sample (THS-51, D-064).** On the daily headline cell the post-break standard error of Shanghai's adjustment is 0.071 against the pre-war 0.018, so a fall from 0.073 to zero and no change at all give
  almost the same `z` (1.01, one-sided p 0.157, bootstrap p 0.20). The thesis reports that the test does not reject, and that its likelihood-ratio test of `alpha_post = 0` does not reject either (p 0.99); it does not write either as evidence that Shanghai adjusts
  or does not adjust after the closure.
- **The result depends on the specification and on the vector (THS-51, D-064).** Across the ten daily specifications `z` runs from 0.86 to 4.41 and five reject at 5 per cent, none at the headline order with the day kept; none of the nine weekly ones reject. Each window
  has its own cointegrating vector, and Shanghai's coefficient in it moves from -0.32 to 0.06, so the two adjustment coefficients are speeds of different spreads; the common-vector arm (`z` 0.54) holds the pre-war one and is reported beside the headline, not instead of it.
  Every specification is in T31, and none is picked. The headline order of two lagged differences is the replication's and is not selected by either criterion (Schwarz picks 4 before the closure and 1 after, Akaike 7 in both windows); the two specifications at p of 0.050 are the Schwarz order after the closure and the Akaike order, so the failure to reject at the criteria's own picks is a failure at the margin (THS-56, D-070).
- **The post-break weekly estimates, the half-life intervals and the standard errors rest on little (THS-51, D-064).** The weekly post-break window has 29 rows, `alpha_post` has a standard error of 1.34, the interval of the difference spans -3.5 to 1.5 and the half-life
  interval is 0 to 1.5 weeks. The standard errors of `alpha` and `rho` are conditional on the cointegrating vector, and the half-life interval is the delta-method interval of `rho` mapped through the half-life, so it understates the uncertainty that estimating the
  vector adds. The bootstrap of `z` and of the likelihood-ratio test run on the headline cells only, at a block length of 20 and with independent draws beside it, because the block length inflates the null distribution (D-038).
- **The post-break band rests on 147 daily rows, and its outer regimes are thin (THS-52, D-065).** At the headline delay the band model has 5 rows below the band and 13 above it of 144; over the ten delays the lower outer regime holds 4 to 31 rows, two thresholds are at the trimming bound, and the interval of the headline delay is
  not reliable (71.5 per cent of its draws ran away). The weekly post-break window has 29 rows and its smaller outer regime holds 1 to 5, so no weekly post-break threshold is estimated. The thesis reports the daily rows with their flags and does not quote an interval marked unreliable as a 90 per cent one.
- **The evidence that the band widened depends on the delay and on the interval (THS-52, D-065).** The post-break threshold is above the pre-war one at all ten delays, and the intervals do not overlap at 8 of them on the independent draws and 5 on the block ones when both are reliable, but at the headline delay neither reading gives a claim. The pre-war intervals are narrow
  because the pre-war threshold is weakly identified (D-062), and the comparison does not carry that into the post-break one, so the overlap test favours a finding of widening more than the precision of either band supports. A threshold that is higher is not by itself a higher arbitrage cost: the post-break spread is 1.9 times as dispersed (standard deviation 3.72 against 1.95).
- **The post-break spread is the pre-war relation applied out of sample (THS-52, D-065).** It carries a mean of +1.30 dollars, which the re-centred arm removes (its threshold at delay 1 is 5.39, so the shift is not what raises it), and the coefficients of the relation are the static pre-war regression's, estimated and without a standard error (D-049). A relation fitted on the post-break rows would be another object, with
  a different Shanghai coefficient (D-064), and its threshold would not be in the pre-war band's dollars.
- **The headline's pre-war adjustment depends on the currency (THS-53, D-066).** In dollars Shanghai adjusts before the closure (`alpha_SC` 0.073, t 4.15); in yuan it does not (0.056, t 0.58), and the exchange rate, which ran from 6.27 to 7.35 CNY per USD over the window, is the whole difference (the dollar price times a constant gives the dollar `t` exactly). The
  headline test does not reject in either currency, but in yuan it has no adjustment to lose, so the two non-rejections do not mean the same. The thesis reports both and does not pick the dollar one as the truth: the dollar price mixes a Shanghai settlement with a New York noon rate, and the yuan one leaves out the currency in which the other two prices are quoted.
- **There is no law-of-one-price test in yuan (THS-53, D-066).** The restriction to equal weights is not scale-free, so in yuan it rejects by construction. T16 is dollars only (Brent-WTI is currency-free). A yuan version would need a vector that carries the exchange rate, which is a different hypothesis.
- **The two currencies do not run the same specifications everywhere (THS-53, D-066).** SIC and AIC pick slightly different orders in yuan, so T14 has 132 rows against 129 and T31 19 against 21; a specification is compared across currencies only where both exist.
- **The interval for the pre-war threshold is conditional on the cell, and the cells differ by more than the interval (THS-53, D-066).** The daily threshold is 2.87 at the headline, 2.24 with 20 April 2020 dropped, 3.32 in yuan and 3.34 in yuan with the day dropped, and their independent 90 per cent intervals (2.68 to 2.95, 2.14 to 2.32, 3.24 to 3.37, 2.52 to 3.40) are
  disjoint in four of the six pairs: the day dropped in dollars stands clear of the headline's and of both yuan cells', and the yuan cell that keeps the day clear of the headline's. The bootstrap resamples the residuals of one fitted band model, so it measures the precision within a specification and not the choice of day or currency. The thesis quotes the headline interval with the three beside it and does not call the headline interval the uncertainty of the pre-war band.
- **The evidence that the band widened is weaker in yuan and differs at the headline delay (THS-53, D-066).** In yuan the post-break threshold is above the pre-war one at all ten delays, but the claim (higher, intervals disjoint, both reliable) stands at 4 delays on independent draws and 1 on blocks, against 8 and 5 in dollars, and 4 of the 10 post-break intervals are unreliable. At delay 1 the yuan claim holds on independent draws and the
  dollar one does not (its post-break interval is unreliable); neither holds on blocks. The yuan claim at delay 1 rests on a lower outer regime of one observation (141 in all), so it is a statement about a regime that the estimate can barely see. The same holds across the delays: the outside slope after the closure rejects a unit root at 5 delays in yuan, and at every one the lower outer regime holds one observation and three of the slopes are below minus one, so the yuan estimates say nothing about whether the outer regime reverts. In dollars the slope rejects at 4 delays and not at the headline delay. The post-break window is one regime and one event, so the thesis reports both currencies and does not write "widened" as a result of the dollar cell alone.
- **Only the pre-war thresholds have intervals in the cells other than the headline, and the post-break band is daily only (THS-53, D-066).** There is no post-break arm that drops 20 April 2020 (the day is before it), the weekly cells that are not the headline carry point estimates, and no weekly post-break threshold is estimated in either currency (29 rows).
- **A window as long as the sample after the closure cannot tell a fall in adjustment from noise (THS-55, D-069).** Before the war the rolling `alpha_SC` runs from -0.24 to 0.69 across 24 windows of 147 days (0.02 to 0.68 with the vector held), and the estimate after the closure, -0.001 with a 90 per cent band of -0.15 to 0.13, lies inside that range: 6 of the 24 earlier windows are as low or lower (3 with the vector held). The windows overlap by half, so the points are dependent and the bands, each a window's own, do not carry that. The figure is a description, not a test, and the thesis does not read a trend or a break from it.
- **The post-break end of the rolling figure is one window, and the windows around it mix regimes (THS-55, D-069).** Two windows straddle 2 March, one of them with a single row after it, and only the last is wholly after the closure, because its length was set to that sample; two windows hold 20 April 2020 and carry its spike. Both kinds are flagged in the table and marked in the figure, and the estimate after the closure is descriptive.
- **The residuals of the headline cell are serially correlated before the war, and the specifications that reject are the ones that are not white (THS-57, D-072).** In the daily dollar levels with two lagged differences the pre-war residuals of Shanghai's equation fail Ljung and Box's test (p of 0.0001), so the pre-war standard error is the usual one at a specification that does not describe its own residuals. All five of the daily specifications that reject have residuals that fail it before the war, and the two whose residuals are white in both windows do not reject; the highest of the orders, 7 lagged differences, gives z of 1.6415 (p 0.0503), at the margin. The residual tests of the reconciliation (T23) are on other windows, so this is reported only in T35. The test is read as not detecting a fall in this sample, and the headline order is not read as the best specified of those searched.
- **The pre-war adjustment of Shanghai depends on a cointegrating vector that roll days help to shape (THS-57, D-072).** With a dummy on every roll day in the Johansen step and the regression, the pre-war `alpha_SC` goes from 0.073 to 0.005 and Shanghai's weight in the vector from -0.32 to -0.07, where the same number of dummies on days that are not roll days leave it at a median of 0.075. With the vector held the dummies change nothing before the war, so it is the vector and not the regression. No arm rejects the test, so the result does not depend on the roll days, but the contrast it draws, from a pre-war adjustment that is significant in dollars, is a contrast within the convention of unadjusted front-line levels. The Brent and WTI roll gaps cannot be measured from the front line alone, and most of their roll dates are assumed from the expiry rule.
- **The comparison with Di et al.'s hedge effectiveness is of order of magnitude only (THS-59, D-073, D-001).** Their pre-war benchmarks are the effectiveness of SC, Brent and WTI futures as hedges of Shengli spot, a Chinese crude, estimated with a dynamic ratio on their own sample. Shengli is unavailable from any free source (D-001), so the exposure here is Shanghai futures in dollars, and effectiveness, which is a squared correlation, depends on the exposure as much as on the hedge. The risk chapter says so wherever it sets an estimate beside theirs, and reads the comparison as one of size, not as a test.
- **Roll days are dropped, not adjusted, in the hedge ratios (THS-59, D-073, D-011).** The Brent and WTI roll gaps cannot be measured from the front line, so every row on which Shanghai or the hedge instrument rolled is dropped from the regression, and with it whatever genuine move that day carried. Most Brent and WTI roll dates are assumed from the expiry rule, so where the continuous series switches a day later than the date T2 records, the step lands on a row that is kept. The unadjusted arm, which keeps every row, is reported beside the headline so that a reader can see how much the drop matters.
- **The post-break hedge ratio rests on one short window, and most of the estimates are in-sample (THS-59, D-073).** The post-break window holds one regime and one event and has one return fewer than the post-break rows, because the return that spans the closure belongs to neither window. Hedge effectiveness at the ratio estimated on the same rows is an R squared and cannot be negative; only the effectiveness after the closure of the pre-war ratio is out of sample. The rolling windows overlap by half, so the points of the rolling figure are dependent and their bands, each a window's own, do not carry that.
- **A 99 per cent value at risk can hardly be backtested on the window after the closure (THS-61, D-074).** The window has 134 returns in the headline arm (133 for WTI), so a correct 99 per cent model expects 1.34 exceedances. By exact enumeration over the binomial, Kupiec's test then rejects at 5 per cent only for five or more exceedances, cannot reject a model with none however cautious it is (p of 0.101), has a true size of 1.2 per cent rather than 5, and rejects a model whose true exceedance rate is twice the nominal one in 13 per cent of samples and one at three times it in 38 per cent (recomputed on 12 November for 134 returns; the earlier figures were for 147). A failure to reject coverage at 99 per cent after the closure is therefore not evidence that the model is right, and the 95 per cent level carries what power there is. Neither Kupiec's nor Christoffersen's test looks at the size of an exceedance, and Christoffersen's sees only first-order clustering.
- **Two spot checks of the risk chapter are not pipeline results (THS-62, review of 12 November).** (1) *Timing.* On the daily panel with roll rows kept, the squared correlation of Shanghai's return with the same day's Brent return is 0.05 before the war and 0.06 after, with the previous day's 0.29 and 0.33, and on returns over five complete rows (about weekly) it is 0.53 and 0.58. The three markets close at different times of day, so the daily effectiveness of the chapter probably understates what the hedge does over a longer horizon; the chapter says so as a caveat on the measure and quotes none of these figures. (2) *Placebo.* The pre-war value at risk at 95 per cent, held fixed and scored on non-overlapping pre-war windows of 134 returns (14 of them, roll rows kept), is exceeded more often than the exact test allows in two windows on each side: the one beginning in November 2019 (20 hits on the refiner's side, 22 on the holder's) and the one beginning in February 2022 (16 and 17). The holder's 17 and 20 hits after the closure are therefore not unlike a pre-war stress window, and only the refiner's 26 and 27 exceed every one. The chapter says only that it does not show the failure to be peculiar to the closure. Neither check is a stage, a table or a key; a placebo stage would be new analysis after the freeze.
- **The 99 per cent value at risk after the closure rests on two returns (THS-60, D-075).** On the 134 post-break returns the 1 per cent tail holds two of them (the WTI window, 133, also two), so the 99 per cent expected shortfall is the mean of the two worst days and the value at risk interpolates between the second- and third-worst, their bootstrap intervals are wide (Brent unhedged, 3.76 to 8.24 dollars per barrel) and the upper bound of an interval for the expected shortfall cannot lie above the worst day of the sample. The 95 per cent tail holds seven. Losses in dollars are the return loss times one reference price, the last pre-war Shanghai price, so they are a scale and not a forecast of what a barrel is worth after the closure.
- **The last two 52-week hedge-ratio windows blend the regimes (THS-59, D-076).** A 52-week window is longer than the 147 rows after the closure, so none lies wholly after it: the windows ending on 8 April and 30 September 2026 hold days from both sides, and their ratios are neither pre-war nor post-break estimates (the post-break row of T18 is the one). Neighbouring windows share half their returns, so the points of the rolling figure are dependent and their bands do not carry that.
- **The hedge returns keep carried Atlantic prices (THS-59, D-073, D-094).** The risk stages form
  returns on the complete rows of the daily panel, and a complete row can hold a Brent or WTI price
  carried forward for up to `config.FILL_CAP` days. Such a price is kept, so on the carried day the
  hedge leg returns zero and on the next day it returns two sessions' move. In the headline arm about
  6 per cent of the returns of each window run into or out of a carried Atlantic price (for Brent,
  111 before the war and 8 after the closure, counted by the whole-thesis review of 12 December 2026). The effect on the
  hedge ratio and its effectiveness is small and not of one sign: removing those rows leaves the
  pre-war effectiveness about unchanged and raises the post-closure one a little (measured by the
  review of PR #177, 12 December 2026). The value at risk of the unhedged
  position is untouched, because the Shanghai price is never carried. Chapter 7 says so.
- **The backtests test a static pre-war value at risk on one regime, and the two tests of the 99 per cent rate disagree in the Brent cells of the headline arm, on the price-fall side (THS-61, D-077; the price-rise side is the next bullet).** The forecast is the pre-war window's value at risk held through the closure, not one re-estimated as the war went on, so the rejection at 95 per cent on the price-fall side (17 to 21 hits against about 7 expected, Kupiec's p of at most 0.0006) says the February number was too small for March to September, not that the method cannot adapt. At 99 per cent the post-break window expects 1.34 hits and has 3 or 4, Kupiec's test does not reject at 5 per cent (p from 0.062 to 0.262) and the exact one-sided binomial test rejects for Brent in the headline arm (4 hits, p of 0.046) and not for WTI (3 hits, 0.149), so one day separates the two and the thesis reports both without declaring a level the primary one. The return across the closure itself (27 February to 2 March) belongs to neither window and is not scored; it is a gain and no price-fall hit at either level (for the price-rise side see the next bullet). The hit sequence is that of the kept returns: the headline arm drops 12 post-break rows for Brent and 13 for WTI, so independence is read on neighbours in the kept sample, and it never rejects (at most four pairs of consecutive hits). The 16 rows of the side share their days and the 99 per cent hits are a subset of the 95 per cent ones, so they are not 16 independent tests and no adjustment is made.
- **The refiner's tail rests on a few weeks of price rises, and the exposure is a proxy for the refiner's cost (THS-62, D-078).** The price-rise hits of the pre-war value at risk (25 to 27 at 95 per cent, 13 to 15 at 99 per cent, headline arm) cluster in March and again from July to September (F8), with 7 to 11 pairs of consecutive hits at 95 per cent, and independence rejects at 1 per cent in four cells at that level, two in each arm (WTI hedged and unhedged with the roll rows dropped; Brent and WTI unhedged with every row kept), so they are fewer events than their number suggests. The return across the closure, a gain of 6.95 per cent that is a hit for a refiner at both levels, though at 99 per cent only because of the 1.96 per cent step of the Shanghai roll on 2 March, is not scored (D-077): in the unadjusted arm, which keeps roll rows, each price-rise count is one short for that reason, and the headline arm would drop it as a roll row in any case. The loss is that of a long position in Shanghai crude in dollars with its sign reversed, a proxy for a refiner's input cost, not a refiner's book: forward purchases, product prices and pass-through are not in it. A hedge of one side is the hedge of the other, so one ratio serves both tails.
- **The first post-break SC settlement includes pre-war trades (THS-119, D-093).** An INE
  trading day begins with a night session on the evening of the previous working day, and
  the daily settlement the SC series uses (`PRICE_COLUMN = "settle"`) is the volume-weighted
  average of the whole trading day. The trading day of 2 March 2026 therefore began with the
  night session of Friday 27 February (13:00 to 18:30 UTC), about 12 hours before the
  operations of 28 February, so the first post-break SC value mixes pre- and post-strike
  trades, while the 2 March Brent and WTI values are post-strike. The first settlement made
  only of post-strike trades is 3 March. The split was not moved and no re-estimate was run
  (analysis freeze, author's choice of 11 December); one daily observation of 147 is
  affected. Evidence and what stayed unverified: `docs/research/2026-12-11/ine_trading_day_check.md`.
