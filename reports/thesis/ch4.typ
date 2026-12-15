#import "template.typ": phnote, num, longdate, nums, commas, cnt

// Chapter 4: the data. Counts of 1,000 or more get thousands separators.
#let pct(s) = str(calc.round(float(s), digits: 2))
#let iso-long(s) = {
  let p = s.split("-").map(int)
  datetime(year: p.at(0), month: p.at(1), day: p.at(2)).display("[day padding:none] [month repr:long] [year]")
}
// The SC row of the roll table that falls on the split date (T02 columns:
// 6 roll date, 9 roll gap in per cent, 10 spliced return in per cent).
#let split-roll = csv("tables/T02_roll_dates.csv").slice(1).find(r => r.at(0) == "SC" and r.at(6) == nums.break_date)
// The two expiry dates quoted in the contract-mechanics section are read from T02: the build stops if they move.
#let sc-expiry(y, m) = csv("tables/T02_roll_dates.csv").slice(1).find(r => r.at(0) == "SC" and r.at(1) == y and r.at(2) == m).at(3)
#assert(sc-expiry("2025", "10") == "2025-09-30" and sc-expiry("2018", "10") == "2018-09-20", message: "the SC2510 or SC1810 expiry date quoted in the contract mechanics has changed")

// T03, pivoted from one row per (series, reason) to one row per reason.
#let missing = csv("tables/T03_missing_data.csv").slice(1)
#let reasons = missing.map(r => r.at(1)).dedup().filter(x => x != "Unexplained") + ("Unexplained",)
#let missing-days(series, reason) = {
  let m = missing.find(r => r.at(0) == series and r.at(1) == reason)
  if m == none { [--] } else { m.at(2) }
}
#let missing-total(series) = missing.filter(r => r.at(0) == series).map(r => int(r.at(2))).sum()

= Data <ch-data>

This chapter describes the data on which the rest of the thesis rests.
@sec-sources lists the series and why each is a futures price, and
@sec-contract-mechanics explains how a continuous front-line series is built from
expiring contracts. @sec-panel sets out the panels and audits their missing days.
@sec-chronology gives the event chronology against which the break tests are
read, and @sec-descriptives describes the series before any model is estimated.

== Sources and Access <sec-sources>

The system estimated in this thesis consists of Brent, WTI and SC, the crude oil contract of the INE, observed from #longdate("sample_start") to
#longdate("sample_end"). Brent and WTI are read from Yahoo Finance, SC from the
INE through a data vendor's feed of the exchange's daily settlements, and the exchange rate and two spot series
from Federal Reserve Economic Data (FRED). @tab-sources lists every series of the main analysis,
with the coverage found in the archived files and not the coverage requested. The three series of the check
on the invasion of Ukraine in 2022 are described with it (@sec-validation).

#figure(
  text(size: 9pt, table(
    columns: 7,
    align: (left, left, left, left, left, left, right),
    table.header(
      repeat: true,
      [Series], [Role], [Instrument], [Identifier], [Vendor], [Coverage],
      [Observations],
    ),
    ..csv("tables/T01_data_sources.csv")
      .slice(1)
      .map(r => (
        r.at(0),
        r.at(1).replace(regex(" \(D-\d+\)"), ""),
        r.at(2),
        raw(r.at(3).replace("SC_ALL", "per contract")),
        r.at(4),
        [#r.at(5) -- #r.at(6)],
        [#commas(r.at(7)) #r.at(8)],
      ))
      .flatten(),
    table.hline(),
  )),
  caption: [Every series downloaded for the main analysis, with coverage and observations measured from the
    archived files. The role is the one planned for the series. The two spot series were meant for a robustness
    comparison that was not made.],
) <tab-sources>

Coverage and observations count dates that carry a value, not rows, because FRED
pads non-trading days with blanks. SC is counted in contract-days, since its
source is the per-contract listing from which @sec-contract-mechanics builds one
front-line series of #cnt("sc_trading_days") trading days. Only the three system
variables enter the cointegration system: the two spot series are archived but
enter no estimate, and the main-contract series `SC0` is a cross-check that enters no
headline result.
=== Futures rather than spot

Every system variable is an exchange-traded futures contract. The alternative,
common in the integration literature, is an assessed spot price.
#cite(<weiner1993reply>, form: "prose") objects to such prices. Agencies may
quote one grade at a fixed difference from another, as in his example of Dubai at
Brent less \$1.50 a barrel. A regression of one assessed series on another
can then return an artefact of the price-reporting process. Exchange settlement
removes that channel. What it implies for the width of a band of inaction is set
out once, at @sec-thresholds.

Physical and financial prices of the same crude can diverge sharply in a
disruption. The premium of physical Dubai cargoes over the Dubai swap for the second month ahead, a paper
contract settled in cash against the Dubai price, peaked in March 2026 (@tab-chronology). The two FRED spot series were downloaded for a comparison with the
futures that was not made. They enter no table, figure or estimate, and @tab-sources lists them because
they are in the archive.

=== Why three series

Three series is the design, and the reasons concern the series left out. Dubai is
the obvious fourth candidate, but Platts Dubai is an assessed price. The
composition of the benchmark itself also changed inside the event window: Platts cut
the basket of eligible grades from five to two in March 2026, as
#cite(<tchilinguirian2026brentdubai>, form: "prose", supplement: [p. 40])
reports. A break found in Dubai would be partly a break in how Dubai is
measured, which the price series cannot separate. Oman, the Dubai Mercantile
Exchange's futures contract on a crude similar to SC's underlying, is exchange
settled but thin: #cite(<yang2020transmission>, form: "prose") describe earlier
Asian crude futures as discontinued or thinly traded and report that Oman futures
have not attracted much liquidity. Russian grades (Urals and Eastern Siberia--Pacific Ocean, ESPO) are outside the
scope of the thesis. A VECM has a parameter count
that grows with the square of the number of variables, and the post-break sample
is short, so a fourth series would cost precision in exactly the comparison the
thesis exists to make.

SC is the series the closure is most likely to have affected, since its
deliverable grades include Dubai, as #cite(<di2021shanghai>, form: "prose")
report, but whether its link to the other two changed is what the tests assess.
Even so, @sec-descriptives shows it as the least volatile of the three in both windows, possibly in part
because of how its settlement price is struck.

=== Access and archive

`BZ=F` is Brent Last Day Financial futures on NYMEX, not a contract of ICE. It is
cash-settled against the ICE Brent settlement. Its prices matched the ICE
Brent series used by the study replicated in @ch-results on the dates checked against that study's chart, so "Brent" throughout this thesis means that contract.

Every download is archived under its calendar date with a manifest of source,
identifier, row count and SHA-256 digest. Every table and figure is rebuilt
from the archive without the network, so a result can be reproduced even if a
vendor revises its history. The raw data are not distributed with the thesis, for licensing
reasons, and @app-code gives the procedure.

== Contract Mechanics <sec-contract-mechanics>

Brent and WTI enter the system as vendor-maintained continuous front-month
series. SC has no equivalent on the same terms. The vendor's continuous series for SC, `SC0`, is the
main contract: on each date it tracks the INE contract that is most actively
traded, not the one closest to delivery. A cross-check against the exchange's daily
records, as a second vendor feed reports them, found that `SC0` reported the prices of
the highest-volume contract on every sampled date. A later check on 22 September
2026 found it reporting SC2611, the main contract, and not SC2610, the nearest. On the day a roll crosses over,
the series can lag the exchange's volume ranking by one session. The main contract enters no headline result, and its effect on the headline test is reported as a check (@sec-postbreak), so how much the choice of the nearest contract matters is measured for that test alone.
That matters because the cointegration, VECM and TAR stages are specified on unadjusted front-line levels, and a main-contract series
moves between maturities on a liquidity criterion, so part of its variation is
movement along the forward curve. The SC leg is therefore rebuilt from primary
data. Every contract INE listed on every SC trading day from
#longdate("sc_first_date") to #longdate("sc_last_date") is archived
(#cnt("sc_contract_days") contract-days across #num("sc_distinct_contracts")
distinct contracts). The front-line series is the listed contract with the
earliest delivery month strictly after the current month. It is taken on each of the
#cnt("sc_trading_days") trading days and uses #num("sc_contracts_used") contracts.

The price taken for each contract is INE's daily settlement, the volume-weighted
average of all the trades of a trading day, and an INE trading day begins with a
night session on the evening of the previous working day @ine2024crudemanual. The
trading day of #longdate("break_date") therefore began on the evening of Friday 27
February, a night session INE did not cancel @ine2025holidays, before the
operations of 28 February. The first settlement of SC after the split mixes trades
made before the operations with trades made after them. The prices of Brent
and WTI on that date, by contrast, come from sessions that opened after the operations.
The settlement of SC on the following trading day is the first made only of later trades. The split is not moved for this one observation.

The switch date is read off the listing and not derived from INE's published
rule, under which trading ceases on the last trading day of the month before the
delivery month. The rule describes recent contracts: SC2510 last appears on 30
September 2025. It does not describe the earliest. SC1810 last appears on 20
September 2018, well before the end of that month's trading, so a
rule-derived date would have misdated that roll and spliced the series
at the wrong price. @tab-roll-dates records each switch and the return it
introduces. The three legs roll on different schedules, so on a given day their front months can be for different delivery
months. Each spread between two legs therefore contains the difference between two points of the term structure, and a widening
of a spread after the closure may be partly a change in the term structure.

=== Brent and WTI roll dates

The vendor does not publish the convention behind the Brent and WTI series, so
their splice dates are inferred from the exchanges' rules. WTI terminates three
business days before the twenty-fifth calendar day of the month before delivery,
or four if the twenty-fifth is not a business day. Brent terminates on the last business
day of the second month before delivery, with an adjustment at the New Year. A
short window around each computed date is searched for a return large enough to
be a splice, and @app-roll-dates reports every contract month and the method. Both
rules are evaluated on a Monday-to-Friday calendar without a holiday table, so an
expiry near a public holiday can be misdated by a day.

The asymmetry with SC bounds what can be claimed. For SC the switch is observed
and the size of each splice is measurable. For Brent and WTI only the approximate
date is recoverable, because without per-contract history there is no second
price on the switch day to compare against. Every roll-gap figure in this thesis
is therefore an SC figure.
=== Unadjusted levels and adjusted returns

The cointegration, VECM and TAR stages use unadjusted front-line levels, whereas
the hedge ratios and risk measures of @ch-risk use returns from which the roll gap is removed. #cite(<aluigi2026illiquid>, form: "prose") subtract the gap. This thesis instead drops the
rows on which either leg rolled, because the gap of the Brent and WTI series cannot be measured (@sec-hedging). Cointegration
is a statement about levels, and back-adjusting a series shifts every historical
level by the accumulated gaps, whereas a return is distorted only on the roll
day.

#cite(<fanelli2026hmm>, form: "prose"), whose study is replicated in
@ch-results, set roll effects aside. They accept that a rolled series carries a
non-negligible roll yield, the gain or loss from replacing an expiring contract with a cheaper or dearer one.
They argue, however, that it is common to the three legs, so that
it largely offsets within a cointegrating combination whose coefficients sum to
about zero. Across the #num("roll_switches_sc") SC switches the median absolute
gap between the expiring and the incoming contract is
#num("roll_gap_abs_median_pct_sc", digits: 2) per cent of price, and
#num("roll_gap_positive_sc") of the gaps are positive, the incoming contract
trading above the one it replaces. A two-sided binomial sign test against a gap
equally likely to fall either way rejects, with $p$ #num("roll_gap_sign_test_p").
The test treats the signs as independent, however, and a persistent term-structure slope
would make them dependent, so the $p$ value overstates the evidence.

The count is consistent with a systematic SC roll yield rather than noise, which Fanelli
et al. allow. It does not test whether the yield cancels across legs, because the
Brent and WTI splice sizes are not observable here. The levels stay unadjusted, as
the research design specifies and as the replication requires, and the per-switch
gaps in @app-roll-dates let a reader judge the adjusted construction.
=== The front-line contract is sometimes thin

Taking the nearest contract rather than the most active one has a cost. On
#num("sc_thin_days") of the #cnt("sc_trading_days") trading days fewer than
#num("sc_thin_volume_lots") lots, the exchange's unit of trading, of the front-line SC contract changed hands.
On #num("sc_zero_volume_days") of those none did, so the settlement is the
exchange's calculated price and not the record of a transaction. On
#num("sc_months_ahead_gt1_days") days the nearest listed delivery was more than
one month out, because no nearer contract was listed: at the launch the nearest delivery was September 2018, and later some contracts left the listing early. Switching
to the liquid contract on those days would reintroduce the main-contract
behaviour rejected above, so the design keeps the front-line contract and
reports its volume. SC is also the costliest of the three to trade. The effective half bid-ask spread is an estimate, from daily
prices, of half the gap between the prices at which a contract can be bought and sold.
#cite(<fanelli2026hmm>, form: "prose") put it at 53.71 basis points, or hundredths of a per cent, for SC,
against 5.80 for Brent and 20.24 for WTI. This cost
bears on how the width of a threshold band is read and not on the levels.

== Panel Construction and Missing Data <sec-panel>

=== Currency

SC settles in yuan and Brent and WTI in dollars, so one leg must be converted.
Converting SC puts a second integrated process, the exchange rate, into the
Shanghai leg alone. A break in the dollar price of SC could then be a break in the
yuan--dollar rate and not in the oil market. Leaving SC in yuan instead gives up
comparability of levels. Because neither choice dominates, the system is
estimated in both currencies, and a result that appears in only one is reported
as such. The dollar system is the headline and the yuan system a check on it (@ch-methods).
The conversion uses the Federal Reserve's yuan--dollar rate, quoted as yuan per
dollar, so the dollar price is the yuan settlement divided by it. That direction was
confirmed against a known pair and not taken from the series name. Two
imperfections remain. The rate is a noon New York quotation, struck after the
Shanghai settlement on the same calendar day, and no free source offers a
Shanghai-close rate. And it prints on United States business days while SC trades
on the Shanghai calendar, so #cnt("sc_fx_same_day_days") of the
#cnt("sc_trading_days") trading days have a same-day quotation and
#num("sc_fx_carried_days") do not. Those take the most recent rate on or before
them, at most #num("fill_cap") business days old, and each observation carries its
rate's own date so that the substitution can be audited. The longest carry is
#num("sc_fx_max_lag_business_days") business days, and the cutoff is not a carried
day, because the rate's last observation, on #longdate("fx_last_obs"), is the
sample end. #if nums.sc_usd_missing_days == 0 [No dollar price is missing.] else [Where no
quotation lies within the bound the dollar price is left missing, which happens
on #num("sc_usd_missing_days") days.]

=== Calendars and frequency

The three series do not trade on the same days, so one calendar must be the
reference. This thesis takes Shanghai's, the shortest of the three, as #cite(<zanatta2025statarb>, form: "prose")
does for a system that contains the same three markets. A day on which Shanghai did not trade has no row.
Zanatta leaves an Atlantic gap empty. This thesis instead carries a value forward for a short time, as
described next, and would leave a longer gap empty; no gap in this sample is longer. The tables call this calendar "Nulls preserved", because a day on which
Shanghai did not trade is left out and not padded, as it is in the replication's calendar. The daily panel's
#cnt("panel_daily_rows") rows, one per Shanghai trading day, all carry four prices: Brent, WTI, and SC in
both currencies. Where an Atlantic contract did not trade on a Shanghai trading day, its value on the previous
Shanghai trading day is carried forward, for at most #num("fill_cap") Shanghai trading days. The carried value is flagged in
its own column so that any stage can exclude it. On almost every carried day that value is the contract's
own last settlement. The exception is the first session after the Spring Festival of 2024, which fell on a US
holiday, so that the value carried is the one from before the festival and not the Atlantic settlement of the
previous Friday. A carried value contributes a return
of exactly zero, which lowers measured volatility and adds serial correlation
that belongs to the filling rule and not to the market. That is the reason for
the cap and the flag. Carrying values forward without a bound is the alternative
discussed in @sec-baselines.

The weekly series is the Monday observation, neither a Friday close nor an
average, which gives #num("panel_weekly_rows") observations: a week whose Monday
is not a Shanghai trading day has no weekly observation, and none is invented.
Monday is dictated by the replicated study, whose weekly figures are
reproducible only on Mondays and whose test window is the final year of its sample, held back for testing. The study reports
#num("ffr_test_mondays") weekly observations in that window. That count equals the number of Mondays in
it and not the number of Fridays, #num("ffr_test_fridays"), which rules out a Friday sampling.

A second pair of panels, the replication panels, follows that study's own convention: every weekday is present and a non-trading day carries the
previous value. Two days are left out. One is the first day of trading of SC, #longdate("sample_start"), which
the study's published counts show it dropped. The other is #longdate("wti_negative_settlement"), the day on
which WTI settled below zero, which the thesis's own panels keep. The pair holds #cnt("panel_ffr_daily_rows")
daily and #num("panel_ffr_weekly_rows") weekly observations, matching the published figures. The thesis therefore uses three calendars:

- its own panels follow the Shanghai calendar, keep gaps and cap the carry-forward;
- the replication panels follow the replicated study, with padded weekdays that carry the previous value
  without limit and leave out the two days above;
- the thesis's own panel without that day is used where a comparison needs it (@sec-reconciliation).

The study's sample,
#longdate("sample_start") to #longdate("reconcile_end_replication"), is called here the replication window.
Over that window SC traded on
#cnt("sc_days_ffr_window") days and in #num("sc_weeks_ffr_window") of the
window's calendar weeks, because INE closes for a whole week at the Spring
Festival and at National Day. That leaves #num("sc_weeks_closed_ffr_window") weeks
with no Shanghai observation that no fill cap can supply.
INE, ICE and NYMEX trade in different, partly overlapping sessions, so the three
settlements in one daily row are struck at different clock times.
#cite(<yang2020transmission>, form: "prose"), using five-minute data from the
first three months of INE trading, find that SC adjusts to deviations from its
relationship with Brent and WTI in INE's overnight session, when the Atlantic
markets are open. They also find that SC leads them in its daytime session. A daily panel referenced
to Shanghai is therefore likely to show SC responding, because the Atlantic close
that preceded it is already in SC's information set. The weekly frequency absorbs
a session offset that a day cannot, but it does not remove the offset. That is part of the
reason @ch-results reports daily and weekly results side by side.
=== The missing-data audit

Completeness is measured against the calendar weekday: every Monday to Friday in
the sample window, of which there are #cnt("audit_weekdays"). Against that
reference Shanghai did not trade on #num("audit_gaps_sc") weekdays, Brent on
#num("audit_gaps_brent") and WTI on #num("audit_gaps_wti"), and @tab-missing gives
the reason for every one. Almost all are public holidays. The Spring Festival and
National Day close the exchange for runs of consecutive days, which is why some
weeks have no Shanghai observation, whereas the Atlantic venues lose single days
that the fill rule bridges.

The audit also checks the panel. An Atlantic gap becomes a carried value only if
Shanghai traded that day. On the #num("audit_closed_everywhere") weekdays of an Atlantic gap
when Shanghai was closed as well, there is no panel row to carry anything into. Subtracting
those from each Atlantic gap count predicts #num("audit_carried_brent") carried
values for Brent and #num("audit_carried_wti") for WTI, and the panel's own flags
count #num("panel_brent_filled") and #num("panel_wti_filled"). The two counts come
by separate calculations on the same raw files, so their agreement is a check and not
a restatement.
What remains is small. Across the three series, #num("audit_unexplained") venue
closures fall outside every public-holiday calendar consulted, on
#num("audit_unexplained_days") distinct days
(#nums.audit_unexplained_dates.split(", ").map(iso-long).join(" and ")), one of
which closed two venues at once. One further Shanghai closure, on
#longdate("audit_adjacent_dates"), sits immediately before a Spring Festival
block and is read as the exchange extending that holiday by a day. Of the two
unexplained days, one appears against both Atlantic series and not Shanghai, the
signature of a one-off closure of the US exchanges. The other appears against
Shanghai alone with no Chinese holiday near it, which is as consistent with a gap
in the vendor's history as with a genuine closure. Price data cannot distinguish
the two, so neither is reclassified.

#figure(
  text(size: 9pt, table(
    columns: 4,
    align: (left, right, right, right),
    table.header([Reason], [Brent], [WTI], [SC]),
    ..reasons
      .map(reason => (
        reason,
        ..("Brent", "WTI", "SC").map(series => missing-days(series, reason)),
      ))
      .flatten(),
    table.hline(),
    [*Weekdays closed*],
    ..("Brent", "WTI", "SC").map(series => [*#missing-total(series)*]),
    table.hline(),
  )),
  caption: [Weekdays on which each series did not trade, by reason. Labor Day is the holiday in early September for
    Brent and WTI and the one around 1 May for SC.],
) <tab-missing>

Reasons come from the Chinese, US and UK public-holiday calendars. Substituted
working days, which China schedules around a holiday block, are attributed to the
festival they bridge, and "Unexplained" means that no calendar consulted accounts
for the closure.

== Event Chronology <sec-chronology>

@tab-chronology sets out what happened between a calm-market reference date shortly before
the first military operations and the data cutoff. Read as a narrative, it describes the window this thesis
analyses. Read as a list of dates, it is what the structural-break tests are held
against, as every detected break is held against the roll dates of
@sec-contract-mechanics. Of its #num("chron_events_n") rows,
#num("chron_candidates_n") carry an exact date and a mechanism that could
plausibly move a long-run relationship, and are flagged as candidates. The
chronology draws on four sources: commentary in issue 149 of the Oxford Energy Forum (OEF), the
Short-Term Energy Outlook (STEO) of July 2026 of the EIA @eia2026steo, the reference dates of
#cite(<aluigi2026illiquid>, form: "prose"), chosen independently of this thesis
on ICE data, and a news report of the announcement of the closure @aljazeera2026closed.
Of the rows, #num("chron_cited_n") are sourced to those publications, and
#num("chron_verify_n") have a source still to be confirmed: the Platts
consultation on Dubai deliverability in March, the renewed restriction on passage in April and the renewed strikes in September.
Their primary records are the International Energy Agency (IEA) #emph[Oil Market
Report] and Platts subscriber notes, which this thesis does not cite. The rows
are kept because a chronology silent on those dates would read as though nothing
happened on them. The other rows are dated from this thesis's own panel. The
split date used throughout, #longdate("break_date"), is the first trading session after the weekend on which
the EIA outlook dates the effective closure, 28 February. The announcement of the closure by the IRGC on
#longdate("break_date"), reported by Al Jazeera @aljazeera2026closed, is consistent with that date. The date is fixed by
the research design.
#figure(
  text(size: 9pt, table(
    columns: (auto, 1fr, auto, auto),
    align: (left, left, left, center),
    table.header(repeat: true, [Date], [Event], [Source], [Candidate]),
    ..csv("tables/T05_event_chronology.csv")
      .slice(1)
      .map(r => (
        r.at(0),
        r.at(1),
        r.at(2)
          .replace("This thesis, panel_daily", "This thesis, from the panel")
          .replace("VERIFY", "To be confirmed"),
        r.at(3),
      ))
      .flatten(),
    table.hline(),
  )),
  caption: [The 2026 closure window, event by event.],
) <tab-chronology>

A date of the form YYYY-MM is a row whose source gives a month and no day, and
such a row is never a break candidate, since a month cannot be compared against a
break estimate. OEF 149 is #cite(<fattouh2026shock>, form: "prose"),
#cite(<fattouh2026benchmarks>, form: "prose") and
#cite(<tchilinguirian2026brentdubai>, form: "prose"). GCC is the Gulf Cooperation
Council, OPEC the Organization of the Petroleum Exporting Countries and mb/d
million barrels per day.

The rows dated from the panel are the three Brent price landmarks and the data
cutoff. Brent's front month first settles above \$#num("chron_brent_threshold") on
#longdate("chron_brent_first_100_date"), reaches its highest post-break settlement
of \$#num("chron_brent_post_max", digits: 2) on
#longdate("chron_brent_post_max_date") and its lowest of
\$#num("chron_brent_post_min", digits: 2) on
#longdate("chron_brent_post_min_date"). The landmarks are read from the
unadjusted front-line series, and two of them sit on contract changes. The highest
settlement falls on the last day of the Brent contract that @app-roll-dates computes to
expire that day, and the lowest on the first session after the August contract's
roll. They are properties of the front-line series as well as of the market.

The split date also falls on a roll. Brent's front-month contract is computed to
expire on #longdate("prewar_end"), the last pre-war session, so the first
post-break session is the first on the next contract. The SC series itself
changes contract on #longdate("break_date"), with a gap of
#pct(split-roll.at(9)) per cent between the old and new contracts and a spliced
return of #pct(split-roll.at(10)) per cent that day (@app-roll-dates). The first
post-break return of the unadjusted series therefore carries a roll as well as
the closure. The descriptive statistics below leave that return out, but a model
estimated on the levels sees the splice.

The closure is not a single event. The chronology records hostilities, an
announced closure, a ceasefire with partial reopening, a renewed restriction on
passage in April, a memorandum to end the conflict and open the Strait, and
renewed strikes in September. A single split at #longdate("break_date") treats as
one regime a period in which passage was closed, partly reopened, restricted
again and, on the EIA's account, reopened after the memorandum. The candidate
dates are used to read what the break tests find, not to choose the date. The
EIA dates the closure from 28 February, a Saturday, but the last pre-war session
is #longdate("prewar_end"), so the first post-break session is the same under
either account.
The sample is also a window and not a finished event. It ends on
#longdate("sample_end"). The EIA outlook records flows resuming after the
memorandum, but the sources do not record the status of the Strait after July,
and the Oxford Energy Forum issue is dated May. Neither source therefore closes the row for the
renewed strikes of September. The #num("desc_n_post") post-break trading days, and
the #num("desc_n_post_weekly") weekly observations drawn from them, against
#num("desc_n_pre_weekly") before the war, are all the post-break evidence there
is. Whatever they show is therefore a statement about this window, and for the same reason the post-break
cointegrating rank is reported as descriptive and not as a finding about the
closure's eventual outcome.
== Descriptive Statistics <sec-descriptives>

@fig-levels plots the three system series in dollars over the whole sample. WTI
settles below zero once, on #longdate("wti_negative_settlement"), the single
non-positive price in the panel. The price stays in the panel because the day was
a real settlement. Its logarithm does not exist, however, so that observation and the
two log returns either side of it are absent from WTI's log statistics
(#num("desc_wti_log_excluded") observations in all, which is why WTI's counts in
@tab-descriptives are lower). The three series track each other closely for most
of the sample, and after the closure Brent is further on average from both SC and WTI.

#figure(
  image("figures/F01_levels.svg", width: 70%),
  caption: [Front-line settlement prices in dollars per barrel, #longdate("sample_start")
    to #longdate("sample_end"). SC is converted at the rate described in
    @sec-panel. The dashed lines mark the closure and the negative WTI
    settlement.],
) <fig-levels>

@fig-spreads shows the same information as differences. Brent minus SC averaged
\$#num("desc_spread_brent_sc_pre") per barrel in the pre-war window and
\$#num("desc_spread_brent_sc_post") in the post-break window, while Brent minus
WTI moved less, from \$#num("desc_spread_brent_wti_pre") to
\$#num("desc_spread_brent_wti_post"). The spreads are plotted in dollars because
that is the unit in which published threshold bands are reported
(@sec-thresholds). The statistics that follow are of logarithms, and the units in
which the cointegrating relationship is estimated are fixed in @ch-methods. The
spread means are descriptions and not tests: they are averages over windows of
very different length and carry no standard error here.

#figure(
  image("figures/F02_spreads.svg", width: 70%),
  caption: [Price differences in dollars per barrel. A positive value means Brent
    is the dearer leg. The 2020 spike in Brent minus WTI is the negative WTI
    settlement and not a dislocation in Brent.],
) <fig-spreads>

Volatility rose across the closure in all three series, though not by the same
amount. It is measured as the standard deviation of daily log returns over each whole
window, scaled by the square root of 252 trading days. Annualised in this way, pre-war volatility was
#num("desc_vol_pre_brent") per cent for Brent,
#num("desc_vol_pre_wti") per cent for WTI and #num("desc_vol_pre_sc") per cent for
SC, and after the closure it was #num("desc_vol_post_brent"),
#num("desc_vol_post_wti") and #num("desc_vol_post_sc") per cent. The pre-war
window opens on #longdate("sample_start") and so includes the spring of 2020. SC
is the least volatile series in both windows. Part of this may come from how the prices are struck. The
settlement of SC averages a whole trading day's trades, while that of Brent averages two minutes near the
close (@sec-futures), and an average over a longer period moves less from one day to the next. These are returns on the unadjusted
front-line series, so each contract roll contributes a jump of its own: the
volatilities describe the traded front line and not a single continuous contract.

#figure(
  image("figures/F03_volatility.svg", width: 70%),
  caption: [Rolling #num("desc_vol_window_days")-session standard deviation of
    daily log returns, annualised. The window tolerates the two undefined returns
    around the negative settlement: requiring every observation would leave WTI
    blank for more than a month, beginning on the most volatile day in the
    sample.],
) <fig-volatility>

@tab-descriptives reports the moments and a normality test for each series in
each window, for log levels and log returns, with SC in dollars (USD) and in
yuan (CNY). Every return series rejects normality in both windows, which is
ordinary for daily commodity prices and is reported so that later tests are not
read as if it held. The log levels do not behave uniformly: all reject before the
war, while after the closure most do not. That split is not interpreted here: the normality test assumes stationary observations, which integrated levels are not,
so its outcome for levels carries no information.

#figure(
  text(size: 9pt, table(
    columns: 10,
    align: (left, left, left) + (right,) * 7,
    table.header(
      repeat: true,
      [Series], [Window], [Quantity], [$n$], [Mean], [SD], [Skew],
      [Exc. kurt.], [JB], [$p$],
    ),
    ..csv("tables/T04_descriptives.csv").slice(1).flatten(),
    table.hline(),
  )),
  caption: [Descriptive statistics of log levels and log differences, split at
    the closure.],
) <tab-descriptives>

The pre-war window runs to #longdate("prewar_end") and the post-break window
starts on #longdate("break_date"), separated only by a weekend. Each window's
opening return is excluded, because a difference reaches back to the price before
the window. The closure's own return is therefore a member of neither sample. `SD`
is the standard deviation and `JB` the Jarque--Bera statistic, and excess kurtosis
is reported, so zero and not three is the Gaussian value.

Two features bear on what follows. The post-break sample is short, with
#num("desc_n_post") sessions against #cnt("desc_n_pre") before the war, so every
post-break estimate in the later chapters carries less information than its
pre-war counterpart. And volatility rises on all three legs. This tends to widen
the interval around an adjustment speed estimated after the closure, and so makes
a weakened adjustment harder to tell apart from one that is merely measured with
less precision.
