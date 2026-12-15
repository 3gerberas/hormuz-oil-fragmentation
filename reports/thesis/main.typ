#import "template.typ": thesis, main-title, hust-logo, seee-logo, public, appendix, phs, num, cnt, longdate, nums, band-post

#show: thesis

// ---------------------------------------------------------------- title page
#set align(center)
#set par(justify: false, first-line-indent: 0pt)

#v(1cm)
#grid(
  columns: (1fr, 1fr),
  column-gutter: 20pt,
  align: (left + horizon, right + horizon),
  hust-logo(105pt),
  seee-logo(56pt),
)

#v(1.5cm)
#block(spacing: 5pt)[#text(size: 15pt)[HANOI UNIVERSITY OF SCIENCE AND TECHNOLOGY]]
#v(2pt)
#block(spacing: 5pt)[#text(size: 15pt)[SCHOOL OF ELECTRICAL AND ELECTRONIC ENGINEERING]]

#v(2cm)
#block(spacing: 5pt)[#text(size: 14pt)[Bachelor Thesis]]
#v(2pt)
#block(spacing: 5pt)[#text(size: 12pt)[Class ET-E9]]

#v(2cm)
#block(spacing: 0pt)[
  #main-title[Did the 2026 Strait of Hormuz Closure \ Fragment the World Crude Oil Market?]
]
#v(0.6cm)
#text(size: 13pt)[Evidence from Brent, WTI and Shanghai INE futures]

#v(3cm)
#set text(size: 11pt)
#grid(
  columns: (1.15fr, 0.85fr),
  column-gutter: 20pt,
  align: (left, right),
  [
    #text(weight: "semibold")[SUPERVISOR:] \
    Dr. La Tai Anh \
    Hanoi University of Science and Technology
  ],
  [
    #text(weight: "semibold")[CANDIDATE:] \
    Nguyen Dong Truong Duc
  ],
)

#set text(size: 12pt)

#v(1fr)
#v(3cm)
Hanoi, November 2026

// --------------------------------------------------------------- front matter
#set align(left)
#set par(justify: true, first-line-indent: 1.5em)

// The public copy skips this page until the text is written: drop the condition then.
#if not public [
  #heading(outlined: false, numbering: none)[Acknowledgements]

  // TODO S7 (Thu 12 Nov)
  #phs[#text(fill: luma(110))[_Placeholder: the acknowledgements, written in the final week._]]
]

#heading(outlined: false, numbering: none)[Abstract]

// The abstract states these outcomes in words; fail the build if a rerun changes them.
#{
  assert(nums.at("head_p_daily") > 0.05, message: "the headline test now rejects at 5 per cent")
  assert(nums.at("tarpost_higher") == nums.at("tarpost_delays"), message: "the threshold is no longer higher at every delay")
  assert(nums.at("tarpost_claim_headline") == 0 and nums.at("tarpost_claim_headline_block") == 0, message: "the widening claim now stands at the headline delay")
  assert(nums.at("head_rejected_daily") > 0, message: "no daily specification rejects any more, so the 'although' of the abstract is false")
  assert(nums.at("hedge_brent_he_diff_lo") < 0 and nums.at("hedge_brent_he_diff_hi") > 0, message: "the Brent change in effectiveness now excludes zero")
  assert(nums.at("bt_brent_unhedged_95_rise_es_extra_usd_lo") > 0, message: "the refiner's extra expected shortfall no longer excludes zero")
  assert(nums.at("split_rank_post_daily") < nums.at("split_rank_pre_daily"), message: "the rank after the closure is no longer lower")
  assert(nums.at("bt_brent_unhedged_95_kupiec_p") < 0.05 and nums.at("bt_wti_unhedged_95_kupiec_p") < 0.05 and nums.at("bt_brent_unhedged_95_rise_kupiec_p") < 0.05 and nums.at("bt_wti_unhedged_95_rise_kupiec_p") < 0.05, message: "Kupiec no longer rejects at 95 per cent on both tails and both instruments")
  assert(nums.at("bt_brent_unhedged_99_rise_kupiec_p") < 0.05 and nums.at("bt_wti_unhedged_99_rise_kupiec_p") < 0.05, message: "Kupiec no longer rejects at 99 per cent for the refiner")
}

This thesis asks whether the closure of the Strait of Hormuz in 2026 fragmented the world crude oil
market. It studies the futures prices of Brent, West Texas Intermediate (WTI) and Shanghai crude (SC) from
#longdate("sample_start") to #longdate("sample_end"), and compares the period before the closure with the window that begins on
#longdate("break_date"), using cointegration, structural-break and threshold tests, and a risk application in
which Brent and WTI futures hedge Shanghai crude.

The speed at which Shanghai crude corrects departures from its long-run relation with Brent and WTI is not
detectably lower after the closure (on daily data the statistic comparing that speed before and after the closure is
$z = #num("head_z_daily", digits: 2)$, with one-sided $p = #num("head_p_daily", digits: 2)$), although #cnt("head_rejected_daily") of the
#cnt("head_specs_daily") daily specifications tried do reject at 5 per cent. The threshold of the band within which arbitrage does
not act is higher after the closure at #cnt("tarpost_higher") of #cnt("tarpost_delays") delays (a delay is the number of periods
with which the market is allowed to respond to the gap), on a spread that is itself more dispersed. The evidence that the band
widened, however, is incomplete. The rule fixed in advance, together with a condition of reliability added later, is met at
#cnt("tarpost_claim") of the delays on one way of resampling and #cnt("tarpost_claim_block") on the other, and not at the
delay fixed in advance. A band is detected after the closure at only
#band-post.at("USD-linear") of the #cnt("tarpost_delays") delays, and of those the claim holds at #band-post.at("USD-claim") and
#band-post.at("USD-claim-block"). The cointegrating rank is lower after the closure, but it falls from full rank, which stationary series would also
produce, and the comparison is descriptive. The thesis therefore does not claim that the market fragmented, and a window of
#num("desc_n_post") daily sessions is too short to show that it stayed integrated.

The risk results part company. The minimum-variance hedge of Shanghai crude with Brent futures removed little of
the variance of its daily return before the closure or after it, and no fall in its effectiveness was detected. A value-at-risk model fitted before the closure, however, was exceeded more often than
its level allows: on the loss tails of both a refiner and a holder of crude at 95 per cent, and for a refiner at
99 per cent. A refiner that held the 95 per cent expected shortfall estimated before the closure as a buffer fell
short of the expected shortfall after the closure by \$#num("bt_brent_unhedged_95_rise_es_extra_usd", digits: 2) a barrel
(interval \$#num("bt_brent_unhedged_95_rise_es_extra_usd_lo", digits: 2) to \$#num("bt_brent_unhedged_95_rise_es_extra_usd_hi", digits: 2)). The refiner's tail was added after the planned date of
the analysis freeze, from which no new analysis was to be run.

#v(0.5em)
_Keywords_: Strait of Hormuz, crude oil, cointegration, structural break, threshold autoregression, Shanghai
crude, cross-hedging

#outline(title: [Contents], depth: 3, indent: auto)

#outline(title: [List of Tables], target: figure.where(kind: table))

#outline(title: [List of Figures], target: figure.where(kind: image))

#heading(outlined: false, numbering: none)[List of Abbreviations and Symbols]

// Every abbreviation and symbol used in the written chapters. Alphabetical;
// SC is Shanghai crude and SIC the Schwarz criterion. Re-check against the text
// whenever a chapter is written: a row for something no chapter uses is wrong.
#table(
  columns: (auto, 1fr),
  align: (left, left),
  inset: (x: 5pt, y: 2.6pt),
  table.header([Abbreviation], [Meaning]),
  [ADF], [Augmented Dickey--Fuller (unit-root test)],
  [AIC], [Akaike information criterion],
  [ARCH], [Autoregressive conditional heteroskedasticity],
  [bbl], [Barrel (of crude oil)],
  [BZ=F], [Yahoo Finance ticker of the NYMEX Brent Last Day Financial front-month futures],
  [CL=F], [Yahoo Finance ticker of the NYMEX front-month WTI futures],
  [CNY], [Chinese yuan (renminbi)],
  [DF-GLS], [Dickey--Fuller test with generalised least squares detrending (unit-root test)],
  [EFP], [Exchange of futures for physical],
  [EIA], [U.S. Energy Information Administration],
  [ES], [Expected shortfall: the mean loss on the days on which the value at risk is exceeded],
  [ESPO], [Eastern Siberia--Pacific Ocean (crude oil grade)],
  [FRED], [Federal Reserve Economic Data],
  [GARCH], [Generalised autoregressive conditional heteroskedasticity (model of time-varying variance)],
  [GCC], [Gulf Cooperation Council],
  [HE], [Hedge effectiveness],
  [ICE], [Intercontinental Exchange],
  [IEA], [International Energy Agency],
  [INE], [Shanghai International Energy Exchange],
  [IRGC], [Islamic Revolutionary Guard Corps],
  [JB], [Jarque--Bera (normality test statistic)],
  [KPSS], [Kwiatkowski--Phillips--Schmidt--Shin (stationarity test)],
  [LNG], [Liquefied natural gas],
  [LR], [Likelihood ratio],
  [mb/d], [Million barrels per day],
  [NYMEX], [New York Mercantile Exchange],
  [OEF], [Oxford Energy Forum],
  [OPEC], [Organization of the Petroleum Exporting Countries],
  [PP], [Phillips--Perron (unit-root test)],
  [SC], [Shanghai crude: the crude oil futures contract of the INE],
  [SD], [Standard deviation],
  [SIC], [Schwarz information criterion],
  [STEO], [Short-Term Energy Outlook (published by the EIA)],
  [sup-F], [Supremum F: the largest F statistic over candidate break dates],
  [sup-Wald], [Supremum Wald: the largest Wald statistic over candidate values of a parameter that exists only under the alternative],
  [TAR], [Threshold autoregressive (model)],
  [UK], [United Kingdom],
  [US], [United States],
  [USD], [United States dollar],
  [VaR], [Value at risk],
  [VAR], [Vector autoregression],
  [VECM], [Vector error-correction model],
  [WTI], [West Texas Intermediate],
  table.hline(stroke: 0.4pt),
  table.cell(colspan: 2)[#emph[Symbols]],
  [$alpha$], [Adjustment coefficient: how strongly a series responds to a deviation from the long-run relation],
  [$beta$], [Cointegrating vector: the coefficients of the long-run relation],
  [$gamma$], [Coefficient of a lagged change of the spread in the threshold model],
  [$lambda$], [Squared canonical correlation of the Johansen procedure, ordered from the largest; in @sec-stationarity and @sec-breaks, a break fraction; in @sec-inference, a parameter that exists only under the alternative],
  [$theta$], [Threshold of the band of inaction, in dollars per barrel],
  [$phi$], [Autoregressive coefficient of a series on its own lag; $phi = 1$ is a unit root],
  [$rho$], [Slope of the change of a series on its lagged level, $rho = phi - 1$],
  [$c$], [A constant: the mean of the weighted sum that centres the spread, and the constants of the regimes of the threshold model; in @sec-risk-background and @ch-risk, the confidence level of a value at risk],
  [$h$], [The half-life of a gap in @sec-cointegration and @ch-methods; the hedge ratio in @sec-risk-background and @ch-risk],
  [$H_1$, $H_2$, $H_(2"b")$, $H_3$], [The hypotheses on rank, adjustment, band and risk (@sec-hypotheses)],
  [$m$], [Delay with which the market responds to the spread in the threshold model, in observations],
  [$N$], [Number of series in the system],
  [$n$], [Number of observations],
  [$N - r$], [Number of common stochastic trends],
  [$p$], [$p$-value of a test; in the parameter count $N^2 p$ of a VAR, its lag order; in @ch-background, the price of a series],
  [$q$], [Number of breaks in the search for breaks of the mean of the spread],
  [Q1, Q2, Q2b, Q3], [Research questions (@sec-hypotheses)],
  [$r$], [Cointegrating rank; in @sec-risk-background and @ch-risk, a log return],
  [$s$], [Spread: the weighted gap between the three prices],
  [se], [Standard error],
  [$z$], [Test statistic of the comparison of adjustment coefficients and of the shift in the mean of the spread; in @app-roll-dates, the modified $z$-score of a return],
  table.hline(),
)

// Front matter ends on an odd page so that the physical and the logical page
// parity stay aligned once the counter restarts at Chapter 1.
#pagebreak(to: "odd", weak: true)
#set page(numbering: "1")
#counter(page).update(1)

// -------------------------------------------------------------------- chapters
#include "ch1.typ"
#include "ch2.typ"
#include "ch3.typ"
#include "ch4.typ"
#include "ch5.typ"
#include "ch6.typ"
#include "ch7.typ"
#include "ch8.typ"

// ------------------------------------------------------------------ appendices
#show: appendix

#include "appa.typ"
#include "appb.typ"
#include "appc.typ"

// ---------------------------------------------------------------- bibliography
#bibliography("refs.bib", title: [References], style: "apa")
