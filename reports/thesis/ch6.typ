#import "template.typ": ph, phnote, phcite, phref, phfig, phtab, phcode, phs, num, longdate, cnt, nums, band-post

// Chapter 6 - target 12 pp - written S3-S5
//
// Every section is written: Integration Order, Lag Order and Rank, Adjustment and Spread, Reconciling the Adjustment
// Estimates, The Pre-War Window, Break Dates, The 2022 Validation, The Error-Correction Model After the Closure, The
// Adjustment Through Time and The Band of Inaction.

= Results <ch-results>

This chapter reports the results in the order in which each rests on the one before. It first tests whether the
three prices are integrated of order one (@sec-integration). It then reproduces the pre-war baseline of
#cite(<fanelli2026hmm>, form: "prose") (@sec-rank, @sec-adjustment), separates the sources of the disagreement
about whether Shanghai adjusts (@sec-reconciliation) and estimates the same model on the whole pre-war window
(@sec-prewar). Two sections ask whether the data place a break at the closure (@sec-break-dates) and how the same
searches date a known event, the invasion of Ukraine in 2022 (@sec-validation). The headline comparison of
adjustment before and after the closure follows (@sec-postbreak), with its rolling counterpart (@sec-rolling), and
the chapter ends with the band within which the gap is left alone (@sec-band). A cell, as in @ch-methods, is
one combination of frequency, sample, calendar, currency and whether the day on which WTI settled below zero is
kept\; a specification adds the lag order.

// T06, one row per series, sample, form and specification. Columns: 0 series,
// 1 sample, 2 frequency, 3 form, 4 trend, 5 lag criterion, 6 n, 8 ADF p, 12 PP p,
// 16 DF-GLS p, 20 KPSS p, 24 Zivot-Andrews p, 28 verdict, 29 transform. The table
// below is of log prices on the thesis's own panels and the replication window;
// the price-level rows and the training window are reported in the text.
#let ur = csv("tables/T06_unit_roots.csv").slice(1).filter(r => (
  r.at(29) == "log" and r.at(1) != "Replication training"
))
#let ur-base = ur.filter(r => r.at(3) == "level" and r.at(4) == "c" and r.at(5) == "bic")
#let ur-own = ur-base.filter(r => r.at(1) == "Full")
// A number rounded to `d` places and padded with zeros to show all of them.
#let fixed(s, d: 2) = {
  let parts = str(calc.round(float(s), digits: d)).split(".")
  let frac = if parts.len() > 1 { parts.at(1) } else { "" }
  parts.at(0) + "." + frac + "0" * (d - frac.len())
}
#let ur-pval(s) = if float(s) < 0.001 { "<0.001" } else { fixed(s, d: 3) }
// A combination as the prose names it: "SC USD (daily)".
#let ur-name(r) = r.at(0).replace("Shanghai SC, ", "SC ") + " (" + r.at(2) + ")"
#let ur-list(rows) = rows.map(ur-name).join(", ", last: " and ")

// T08, one row per specification and null. Columns: 0 transform, 1 window,
// 2 lagged differences, 5 null, 6 5 per cent critical value, 7 trace, 9 trace
// with the Reinsel--Ahn factor, 15 rank, 18 headline flag, 19 published trace,
// 20 published critical value.
#let tr = csv("tables/T08_johansen.csv").slice(1)
#let tr-head = tr.filter(r => r.at(18) == "true")
#let tr-first = tr.filter(r => r.at(5) == "r = 0")
// The log-price cell at the order the Akaike criterion selects, beyond the three
// orders run in every cell: rank, with its number of lagged differences.
#let tr-extra(window) = {
  let r = tr-first.find(r => (
    r.at(0) == "Log levels" and r.at(1) == window and int(r.at(2)) > 2
  ))
  r.at(15) + " (" + r.at(2) + ")"
}
// T09, one row per specification and series. Columns: 1 window, 6 series, 7 alpha,
// 8 its standard error, 11 likelihood-ratio statistic, 17 headline flag, 18
// published alpha, 19 its published standard error.
#let vc = csv("tables/T09_vecm_replication.csv").slice(1)
#let vc-head = vc.filter(r => r.at(17) == "true")
// The replication verdict of the end of the replication section is stated in words: stop the build if the table changes it.
#{
  let usd-sc = vc.filter(r => r.at(0) == "USD levels" and r.at(6) == "Shanghai SC, USD")
  let usd-other = vc.filter(r => r.at(0) == "USD levels" and r.at(6) != "Shanghai SC, USD")
  let log-sc = vc.filter(r => r.at(0) == "Log levels" and r.at(6) == "Shanghai SC, USD")
  assert(usd-sc.len() == 6 and usd-sc.all(r => float(r.at(10)) < 0.05 and float(r.at(7)) > 0.177 and float(r.at(7)) < 0.661), message: "Shanghai no longer adjusts within the published range in every dollar cell")
  assert(usd-other.all(r => float(r.at(10)) >= 0.05), message: "Brent or WTI now adjusts in a dollar cell")
  assert(usd-sc.filter(r => r.at(5) == "1").len() == 4, message: "rank one is no longer found in four of the six dollar cells")
  assert(log-sc.len() == 8 and log-sc.filter(r => r.at(5) == "1").len() == 1, message: "rank one is no longer found in one of the eight logarithm cells")
}
// The standard error of the weight of a series in the headline vector of a window (T09, column beta_se).
#let vc-se(window, series) = fixed(vc-head.find(r => r.at(1) == window and r.at(6) == series).at(14), d: 3)
#let tr-rank(transform, window, k) = tr-first.find(r => (
  r.at(0) == transform and r.at(1) == window and r.at(2) == str(k)
)).at(15)

// The Zivot--Andrews test with a trend on the training weeks (T06): every combination rejects, on one date.
#let za-trend = csv("tables/T06_unit_roots.csv", row-type: dictionary).filter(r => (
  r.sample == "Replication training" and r.trend == "ct" and r.za_p != ""
))
#let za-date = {
  let d = za-trend.map(r => r.za_break_date).dedup()
  assert(d.len() == 1 and za-trend.all(r => float(r.za_p) < 0.05), message: "the Zivot-Andrews test with a trend no longer rejects on one date everywhere on the training weeks")
  let (y, m, dd) = d.first().split("-").map(int)
  datetime(year: y, month: m, day: dd).display("[day padding:none] [month repr:long] [year]")
}

== Integration Order <sec-integration>

Every later test assumes that the three prices are integrated of order one, so
the analysis begins by testing that assumption. A series is classified I(1) only
if the ADF, PP and DF-GLS tests all fail to reject a unit root at 5 per cent and
the KPSS test rejects stationarity, a rule fixed before any test was run. Every
other combination is reported as ambiguous rather than settled by counting which
way most tests lean. The mirror image, in which all three reject and KPSS does
not, is labelled I(0). It is an extension of that rule, and is what reads a first
difference as stationary. The tests are applied to log prices in levels and in first
differences, for Brent, WTI and Shanghai SC in dollars and in yuan, over the
full sample at daily and weekly frequency. The baseline includes a constant and
no trend, with lags chosen by the Schwarz criterion. The Akaike criterion and a
constant with a linear trend are reported alongside. The Zivot--Andrews test,
which allows one break at an unknown date, is reported next to each verdict and
does not enter it. The weekly window used in the replication is tested as well,
because the replication assumes integrated series there. It is built as that
study built it, with stale prices carried forward without a limit. Its
verdicts are therefore reported apart from those for the thesis's own panels, and the
counts of I(1) and ambiguous verdicts below leave them out.

#figure(
  text(size: 9pt, table(
    columns: 10,
    align: (left, left, left) + (right,) * 6 + (left,),
    table.header(
      repeat: true,
      [Series], [Sample], [Frequency], [$n$], [ADF], [PP], [DF-GLS], [KPSS],
      [Zivot--Andrews], [Verdict],
    ),
    ..ur-base.map(r => (
      r.at(0).replace("Shanghai ", ""), r.at(1).replace(" window", ""), r.at(2),
      r.at(6), ur-pval(r.at(8)), ur-pval(r.at(12)),
      ur-pval(r.at(16)), ur-pval(r.at(20)), ur-pval(r.at(24)), r.at(28),
    )).flatten(),
    table.hline(),
  )),
  caption: [Unit-root tests on log prices: $p$-values at the baseline
    specification (constant, Schwarz lag) and the verdict they imply. ADF, PP,
    DF-GLS and Zivot--Andrews take a unit root as the null and KPSS takes
    stationarity. The replication rows are built from the replication study's
    own data construction.],
) <tab-integration>

Of the #num("ur_own_series") series-and-frequency combinations on the thesis's
own panels in @tab-integration, #num("ur_own_i1") are I(1),
#num("ur_own_ambiguous") are ambiguous and #num("ur_own_i0") are I(0).
#ur-list(ur-own.filter(r => r.at(28) == "I(1)")) are I(1). The ambiguous
cases are #ur-list(ur-own.filter(r => r.at(28) == "ambiguous")). In each of
them ADF and PP fail to reject and KPSS rejects, which is the pattern of a unit
root. DF-GLS, however, rejects at 5 per cent, and the rule does not let the three
tests that share a null be outvoted. The first difference is stationary in all
#num("ur_diff_total") combinations, on every sample, so no series is integrated of
order two. All are in logarithms: the #num("ur_own_series") of the thesis's own panels and the #num("ur_rep_series") of the
replication window, both in @tab-integration, and the #num("ur_train_log_series") of the training weeks introduced below. The results for the first differences, for the
training weeks and under the other specifications quoted here are kept with the code (@app-code) and not in a table of this thesis.

The verdict depends on the deterministic term and not on the lag criterion.
Replacing the Schwarz criterion with the Akaike changes
#num("ur_changed_under_aic") of the #num("ur_own_series") verdicts on the
thesis's own panels. Adding a linear trend changes #num("ur_changed_under_trend"),
because with a trend #num("ur_i1_with_trend") of them read I(1). The thesis keeps
the constant as its baseline, and reports the trend specification beside it
instead of adopting whichever reads more cleanly. The I(1) verdicts are also close to the margin. In
#num("ur_own_i1_marginal") of the #num("ur_own_i1") I(1) verdicts on the
thesis's own panels, the DF-GLS $p$-value lies within
#num("ur_marginal_band", digits: 2) of the 5 per cent line, so a small change of
specification would make them ambiguous.

In the replication window, all #num("ur_rep_spec_rows") combinations of series and
specification are I(1), so that exercise proceeds on integrated series. That says nothing about the thesis's own panels, which were
built differently. @sec-rank estimates on dollar prices and on two windows: the whole replication window, and the training weeks,
which are the part of the window before the final year that the replicated study holds back for testing. The same
rule was therefore applied to those series as well.
On price levels, in dollars and, for Shanghai SC, in yuan, #num("ur_rep_lev_i1") of
#num("ur_rep_lev_series") series are I(1) over the whole window and #num("ur_train_lev_i1") of #num("ur_train_lev_series") over
the training weeks. In logarithms over the training weeks
#num("ur_train_log_i1") of #num("ur_train_log_series") are I(1) and
#num("ur_train_log_ambiguous") is ambiguous: Shanghai SC in yuan, where none of the
four tests rejects, KPSS included, so the data do not choose between the two readings. The Zivot--Andrews test does not reject a unit root in any of the
#num("ur_za_total") combinations at the baseline. With a trend it rejects in all #za-trend.len() combinations on
the training weeks, in logarithms and in levels. Each of them places the break on #za-date, so on that window one
break in a trend is an alternative the data do not rule out. The test sits beside the rule and changes no verdict.

Four qualifications apply. Shanghai SC enters as unadjusted front-line levels,
so each contract splice is treated by the tests as an ordinary movement. WTI
settled below zero on #longdate("wti_negative_settlement"), where the logarithm
does not exist, so that observation is removed and the series joined across the
gap. Forward-filled Brent and WTI days are kept in the daily and weekly panels,
as in the descriptive statistics (@sec-descriptives). And the verdicts describe
the full sample. The post-break sample is too short for these tests to carry
weight, so they are not reported for it, and they say nothing on their own about
whether the order of integration changed at the closure. The thesis therefore proceeds on the I(1) assumption: on its own panels it holds
under the rule for #num("ur_own_i1", digits: 0) of the #num("ur_own_series", digits: 0) combinations and for all #num("ur_i1_with_trend", digits: 0) with a trend. No combination
is I(0), and #num("ur_own_ambiguous", digits: 0) are ambiguous, which the rule does not let be resolved.

== Lag Order and Rank <sec-rank>

The replication of #cite(<fanelli2026hmm>, form: "prose") starts from a vector
autoregression in the levels of weekly Brent, Shanghai SC and WTI prices in
dollars, with a lag order chosen by the Schwarz criterion. It then applies a Johansen trace
test for the number of cointegrating relations. This section repeats both steps
on the replication panel, built to reproduce the study's published observation
counts, and sets the results beside the published ones. A model with $k$ lagged
differences is an autoregression of order $k + 1$ in levels, and the two
vocabularies are used together below. The estimates use raw dollar prices, as
the study does, and logarithms are reported as a check. The deterministic term
is an unrestricted constant: the study's text places the constant in the
cointegrating relation, but its tabulated critical values are those of an
unrestricted constant, and the restricted case is not searched. The study does
not say whether its estimates use the whole sample or only the training sample
that ends before the test sample begins, so both are used: the full
#num("jo_n_full") weeks and the #num("jo_n_train") weeks before the test
sample. It also describes its model as a second-order autoregression while
writing the error-correction form with two lagged differences. Zero, one and
two lagged differences are therefore all run, together with the orders the two criteria
select, and the headline is the two-lag form of its own equation. That
specification follows the equation the study prints, which is how it was first
chosen. A preliminary run on this panel then showed that it came closest to the
published statistics, so the headline is not an independent test of them. The
evidence is the table of every combination, not the headline alone, and
neither window was designated primary before the data were seen.

On the training window the Schwarz and Akaike criteria both select
#num("jo_sic_k_train") lagged difference, a second-order autoregression in
levels, as the study reports. On the full window the Schwarz criterion selects
#num("jo_sic_k_full") lagged differences, a first-order autoregression, but only
just: its value for one lagged difference is almost the same. The Akaike
criterion selects #num("jo_aic_k_full"). The criteria therefore do not settle the
lag order of the full window, and the trace test is run at each order searched,
with the lag order reported beside each result. The levels autoregressions are
not explosive: in no model estimated does a characteristic root lie inside the
unit circle. At the headline specification the three smallest root moduli are
#num("jo_min_root_full", digits: 2), #num("jo_second_root_full", digits: 2) and
#num("jo_third_root_full", digits: 2) on the full window, and
#num("jo_min_root_train", digits: 2), #num("jo_second_root_train", digits: 2) and
#num("jo_third_root_train", digits: 2) on the training window. Two lie close to
one, as two common trends in three series imply, and a third is clearly outside
it.

#block(breakable: false)[#figure(
  text(size: 9pt, table(
    columns: 7,
    align: (left, left) + (right,) * 5,
    table.header(
      repeat: true,
      [Window], [Null], [Trace], [5% critical value],
      [Corrected trace], [Published trace], [Published critical value],
    ),
    ..tr-head.map(r => (
      r.at(1), eval(r.at(5), mode: "math"), fixed(r.at(7)), fixed(r.at(6)),
      fixed(r.at(9)), fixed(r.at(19)), fixed(r.at(20)),
    )).flatten(),
    table.hline(),
  )),
  caption: [Johansen trace test on the replication panel at the headline
    specification: dollar prices, an unrestricted constant and two lagged
    differences. The corrected trace applies the small-sample factor of Reinsel
    and Ahn (#cite(<reinsel1992vector>, form: "year")), known here through
    #cite(<johansen2002small>, form: "prose"). The published values are those
    of #cite(<fanelli2026hmm>, form: "prose") and refer to the study's own
    window.],
) <tab-trace>]

@tab-trace gives the test at the headline specification. On the training
window the statistics are #num("jo_trace_r0_train", digits: 1) for no
cointegrating relation and #num("jo_trace_r1_train", digits: 1) for at most one,
against 5 per cent critical values of #num("jo_cv5_r0", digits: 1) and
#num("jo_cv5_r1", digits: 1). The first null is rejected and the second is not,
so the rank is #num("jo_rank_train"). The published statistics are
#num("jo_ffr_trace_r0", digits: 1) and #num("jo_ffr_trace_r1", digits: 1)\; the
estimates are above them by a small margin. On the full window the statistics
are #num("jo_trace_r0_full", digits: 1) and #num("jo_trace_r1_full", digits: 1),
and the rank is also #num("jo_rank_full"), although the second statistic falls
only just below its critical value. At this specification the small-sample
correction lowers every statistic and leaves the rank unchanged in both
windows, whichever of two readings of its lag count is used.

#block(breakable: false)[#figure(
  text(size: 9pt, table(
    columns: 4,
    align: (left, left, right, right),
    table.header(
      repeat: true,
      [Prices], [Lagged differences], [Full window], [Training window],
    ),
    ..for (name, transform) in (("Dollars", "USD levels"), ("Logarithms", "Log levels")) {
      (0, 1, 2).map(k => (
        name, str(k), tr-rank(transform, "Full", k), tr-rank(transform, "Training", k),
      )).flatten()
    },
    ..("Logarithms", [Akaike order], tr-extra("Full"), tr-extra("Training")),
    table.hline(),
  )),
  caption: [Cointegrating rank by the Johansen trace test at 5 per cent in every
    specification searched: dollar and logarithmic prices, zero to two lagged
    differences and the order the Akaike criterion selects for logarithms (shown
    with its number of lagged differences), in the two estimation windows. The
    headline is dollar prices with two lagged differences.],
) <tab-rank-grid>]

The rank depends on the specification (@tab-rank-grid). With dollar prices,
#num("jo_levels_rank1") of the #num("jo_levels_specs") combinations give rank
one: the training window at every order tried, and the full window only with two
lagged differences. With logarithms #num("jo_logs_rank1") of the
#num("jo_logs_specs") does, the full window at the long order the Akaike
criterion selects; the others give rank two, except the training window at its
Akaike order, which gives no cointegrating relation. The disagreement between a
single relation and several, which @sec-baselines reports across studies,
therefore also appears within this one panel when only the treatment of the
prices changes. Rank one holds in some specifications and not in others.

The replication was to be judged by three conditions fixed in advance:

- the trace test finds one relation at 5 per cent;
- the coefficient of Shanghai is significant at 5 per cent and lies within two published standard errors of the
  published #num("vecm_ffr_alpha_sc", digits: 3), from #num("vecm_gate_alpha_lo", digits: 3) to
  #num("vecm_gate_alpha_hi", digits: 3)\;
- and neither the coefficient of Brent nor that of WTI is significant.

Measured against the rank grid above, the result for the rank condition, rank one at 5 per cent, is
conditional. It holds for dollar prices on the training window at
every order tried, on the full window only with two lagged differences, and for
logarithms in one long-lag combination. The statistics are compared with the
published ones only descriptively. The published values come with no tolerance.
The trace test is also known to reject too often in samples of this length, and the
small-sample scaling lowers the statistics without supplying critical values
for them. Finally, the training window is one of several readings of the study's
sample.

Three qualifications apply. The replication panel carries stale prices forward
without a limit, as the study's does, so some weekly observations are not
trades. It omits the week of #longdate("wti_negative_settlement"), when WTI
settled below zero, so that its weekly count equals the published one. The
omission was inferred from the counts and is not documented in the study, and it
leaves a two-week step that the autoregression treats as one. The integration
orders of the previous section carry over to the dollar prices used here, on both
windows. Nothing in this section describes the thesis's own panels.

== Adjustment and Spread <sec-adjustment>

With one cointegrating relation imposed, as the replication does, the
error-correction model gives the adjustment coefficient of each series and the
vector that defines the spread. The cells and the windows are those of the
previous section, and the headline is again dollar prices with two lagged
differences. Whether a series adjusts at all is tested twice: by the $t$-test of
its coefficient, and by the likelihood-ratio test that the coefficient is zero.
The second asks whether the series is weakly exogenous for the long-run relation, and it
does not rest on a standard error taken conditional on the estimated spread. In every dollar cell the two give the same verdict.

#block(breakable: false)[#figure(
  text(size: 9pt, table(
    columns: 7,
    align: (left, left) + (right,) * 5,
    table.header(
      repeat: true,
      [Window], [Series], [$alpha$], [Standard error], [LR statistic],
      [Published $alpha$], [Published standard error],
    ),
    ..vc-head.map(r => (
      r.at(1), r.at(6).replace("Shanghai SC, USD", "Shanghai SC"),
      fixed(r.at(7), d: 3), fixed(r.at(8), d: 3), fixed(r.at(11)),
      fixed(r.at(18), d: 3), fixed(r.at(19), d: 3),
    )).flatten(),
    table.hline(),
  )),
  caption: [Adjustment coefficients on the replication panel at the headline
    specification: dollar prices, an unrestricted constant, two lagged
    differences and one cointegrating relation. The likelihood-ratio statistic
    tests that the coefficient is zero and is compared with a 5 per cent critical
    value of #num("vecm_lr_cv5", digits: 2). The published values are those of
    #cite(<fanelli2026hmm>, form: "prose").],
) <tab-adjustment>]

In both windows Shanghai SC adjusts and Brent and WTI do not. The coefficient for
Shanghai is #num("vecm_alpha_sc_train", digits: 2) on the training window, with
a standard error of #num("vecm_se_sc_train", digits: 2), and
#num("vecm_alpha_sc_full", digits: 2) on the full window, with
#num("vecm_se_sc_full", digits: 2), against the published
#num("vecm_ffr_alpha_sc", digits: 2) with #num("vecm_ffr_se_sc", digits: 2). Its
likelihood-ratio statistic is #num("vecm_lr_sc_train", digits: 1) and
#num("vecm_lr_sc_full", digits: 1), above the critical value, so weak exogeneity
is rejected. For Brent and WTI the statistics in @tab-adjustment are well below
it in both windows, and their coefficients are small beside their standard
errors. The same holds in each of the #num("vecm_levels_specs") dollar specifications,
which include zero and one lagged difference. In #num("vecm_sc_cells") of them the adjustment of Shanghai is
significant at 5 per cent and lies inside the band from
#num("vecm_gate_alpha_lo", digits: 3) to #num("vecm_gate_alpha_hi", digits: 3)
that the published estimate and its standard error set, and in #num("vecm_others_cells") neither Brent nor WTI
adjusts significantly. The trace test of the
previous section finds one relation in #num("jo_levels_rank1") of these specifications,
and two on the full window with fewer than two lagged differences, where one is
imposed here regardless.

In logarithms the pattern holds in part. Neither Brent nor WTI adjusts
significantly in any of the #num("vecm_logs_specs") specifications. The adjustment of
Shanghai, however, is significant in #num("vecm_logs_sc_cells") of them: with no lagged
difference in both windows, and at the long order that the Akaike criterion
selects on the full window. That full-window cell is the one logarithm specification where the trace test
finds a single relation. It is not significant at one and two lagged
differences, where the trace test finds two relations, nor at the Akaike order
on the training window, where it finds none. The published adjustment pattern
is therefore found for dollar prices at every order, and for logarithms at some
orders only.

The cointegrating vector, normalised on Brent, is
(1, #num("vecm_beta_sc_train", digits: 3), #num("vecm_beta_wti_train", digits: 3))
on the training window and
(1, #num("vecm_beta_sc_full", digits: 3), #num("vecm_beta_wti_full", digits: 3))
on the full window, against the published
(1, #num("vecm_ffr_beta_sc", digits: 4), #num("vecm_ffr_beta_wti", digits: 4)).
The standard errors of the weights of Shanghai and WTI are
#vc-se("Training", "Shanghai SC, USD") and #vc-se("Training", "WTI") on the training window and
#vc-se("Full", "Shanghai SC, USD") and #vc-se("Full", "WTI") on the full window. The coefficients sum to #num("vecm_sum_beta_train", digits: 3) and
#num("vecm_sum_beta_full", digits: 3), against #num("vecm_ffr_sum_beta", digits: 3)
for the published ones: close to zero in each case, although the sums carry no standard error here. The constant that centres the
spread is not estimated when the constant of the model lies outside the
relation. Here it is minus the mean of the spread, #num("vecm_constant_train", digits: 3)
and #num("vecm_constant_full", digits: 3), and it is not compared with the
published #num("vecm_ffr_constant", digits: 3).

The standard errors of the adjustment coefficients are conditional on the
cointegrating vector. The tests are asymptotic, on between
#num("jo_n_train") and #num("jo_n_full") weekly observations of a panel that carries stale prices forward.
The standard errors and the tests are therefore both less exact than they look. Against the conditions fixed before the estimates, the replication holds for dollar prices. Shanghai
adjusts within the published range, Brent and WTI adjust significantly in no dollar specification, and the trace test finds rank one in
#num("jo_levels_rank1") of the #num("jo_levels_specs"). In logarithms it finds rank one in only
#num("jo_logs_rank1") of the #num("jo_logs_specs") specifications.

== Reconciling the Adjustment Estimates <sec-reconciliation>

The studies reviewed in @sec-baselines disagree about whether Shanghai adjusts.
#cite(<fanelli2026hmm>, form: "prose"), whose adjustment pattern the previous
section finds, report that it does, on weekly data to 2023.
#cite(<di2021shanghai>, form: "prose") report that it does not, on daily data
from 2018 to 2019 that they carried forward across markets trading on different
days. Three differences could account for this: the frequency of the data, the
length of the sample, and the treatment of the calendar. The same model, dollar
prices with one cointegrating relation imposed, is therefore estimated for every
combination of daily and weekly data; the sample to
#longdate("reconcile_end_early") and the replication sample to
#longdate("reconcile_end_replication")\; and the calendar. One such combination
is a cell. In the first treatment of the calendar, the thesis's own panel keeps
the days on which a market was closed as gaps and carries a price forward for at
most #num("fill_cap") Shanghai trading days. The model is estimated on the
complete rows, and the rows that remain are treated as consecutive. In the
second, the padded weekdays of the replication carry a price forward without
limit.

In brief, in this system of three series in dollar prices, Shanghai adjusts at every order in
#num("reconcile_cells_sc_all") of the #num("reconcile_cells") cells, and the exception turns on a single week. The
sample and lag order of #cite(<di2021shanghai>, form: "prose"), with three series in place of theirs, reverse their
pattern. The rest of the section shows each of these in turn, and then how far a bootstrap supports them.

The calendar is compared at three levels, the third of which was added after the first estimates. With two
levels, the one cell in which Shanghai stopped adjusting was put down to the
carry-forward. That cell also holds #longdate("wti_negative_settlement"), the day
the WTI futures price settled below zero, which the padded panel omits and the
thesis's panel keeps. The three levels are the
padded weekdays, the thesis's panel, and the thesis's panel without that day.
Before 2020 the last two are the same rows, so the short sample has two. Each
cell is run at zero, one and two lagged differences, and at any further order
that the Schwarz or the Akaike criterion selects. Two lagged differences is the
headline order of the previous section, which was chosen there with the
published result in view. @tab-reconciliation shows that order, and the counts
below cover all the orders.

// T10, one row per cell, order and series. Columns: 0 frequency, 1 sample,
// 2 calendar, 7 observations, 9 trace rank, 10 series, 11 alpha, 12 standard
// error, 16 likelihood-ratio p-value, 21 headline flag. Shown: the headline
// order, and for the short sample not the third calendar, which repeats the second.
#let rc = csv("tables/T10_alpha_reconciliation.csv").slice(1).filter(r => r.at(21) == "true")
#let rc-sc = rc.filter(r => (
  r.at(10) == "Shanghai SC, USD"
  and not (r.at(1) == "Early" and r.at(2) == "Nulls preserved, day dropped")
))
#let rc-row(cell, series) = rc.find(r => (
  r.at(0) == cell.at(0) and r.at(1) == cell.at(1) and r.at(2) == cell.at(2)
  and r.at(10) == series
))
#let rc-p(cell, series) = ur-pval(rc-row(cell, series).at(16))
#let rc-a(cell, series) = {
  let r = rc-row(cell, series)
  fixed(r.at(11), d: 2) + " (" + fixed(r.at(12), d: 2) + ")"
}
#block(breakable: false)[#figure(
  text(size: 7pt, table(
    columns: 11,
    align: (left, left, left) + (right,) * 8,
    table.header(
      repeat: true,
      [Frequency], [Sample], [Calendar], [Obs.], [Rank],
      [$alpha$, Shanghai], [$p$], [$alpha$, Brent], [$p$], [$alpha$, WTI], [$p$],
    ),
    ..rc-sc.map(r => (
      r.at(0), r.at(1), r.at(2), r.at(7), r.at(9),
      rc-a(r, "Shanghai SC, USD"), ur-pval(r.at(16)),
      rc-a(r, "Brent"), rc-p(r, "Brent"), rc-a(r, "WTI"), rc-p(r, "WTI"),
    )).flatten(),
    table.hline(),
  )),
  caption: [Adjustment coefficients across frequency, sample and calendar, in
    dollar prices with two lagged differences and one cointegrating relation
    imposed. Early is the short sample and Replication the replication sample.
    Forward-filled is the padded weekdays of the replication, and Nulls preserved
    is the thesis's panel on its complete rows, with or without the negative
    settlement. Each coefficient is shown with its standard error, followed by the
    $p$-value of the likelihood-ratio test that it is zero. Rank is what the trace
    test finds in the cell. The padded panel starts a day (daily) or a week (weekly)
    after the thesis's, and the thesis's panel has fewer observations because days
    on which a market was closed are removed.],
) <tab-reconciliation>]

// The same cells at each fixed order: the likelihood-ratio $p$-value for Shanghai and,
// in brackets, the rank the trace test finds. Column 6 is the number of lagged differences.
#let rc-all = csv("tables/T10_alpha_reconciliation.csv").slice(1).filter(r => (
  r.at(10) == "Shanghai SC, USD" and r.at(6) in ("0", "1", "2")
))
#let rc-k(cell, k) = {
  let r = rc-all.find(x => (
    x.at(0) == cell.at(0) and x.at(1) == cell.at(1) and x.at(2) == cell.at(2) and x.at(6) == k
  ))
  ur-pval(r.at(16)) + " (" + r.at(9) + ")"
}
#block(breakable: false)[#figure(
  text(size: 8pt, table(
    columns: 6,
    align: (left, left, left) + (right,) * 3,
    table.header(
      repeat: true,
      [Frequency], [Sample], [Calendar],
      [No lagged difference], [One], [Two],
    ),
    ..rc-sc.map(r => (
      r.at(0), r.at(1), r.at(2), rc-k(r, "0"), rc-k(r, "1"), rc-k(r, "2"),
    )).flatten(),
    table.hline(),
  )),
  caption: [The $p$-value of the likelihood-ratio test for Shanghai at each of the
    three fixed orders, with the rank that the trace test finds in brackets. The
    cells are those of @tab-reconciliation.],
) <tab-orders>]

Shanghai's adjustment is significant at 5 per cent in #num("reconcile_sc_fixed")
of the #num("reconcile_fixed_cells") runs at zero, one and two lagged
differences. These are #num("reconcile_cells") cells run at three orders on the
same data, so the runs are not independent tests. Shanghai adjusts at all three
orders in #num("reconcile_cells_sc_all") of the #num("reconcile_cells") cells,
and in all #num("reconcile_early_fixed") runs on the short sample, daily or
weekly. @tab-orders gives the verdict at each order.

One cointegrating relation is imposed in every cell, as before, and the trace
test supports it in few. Of the #num("reconcile_specs") distinct runs it finds
rank one in #num("reconcile_rank_1_pairs"), rank two in
#num("reconcile_rank_2_pairs") and rank three, which is full rank, in
#num("reconcile_rank_3_pairs"). At the three fixed orders it finds rank one in
#num("reconcile_rank1_fixed") runs, and Shanghai adjusts in
#num("reconcile_rank1_fixed_sc") of them. The other runs describe a model that
the trace test does not support; the rank is in brackets in @tab-orders. A test
of one adjustment coefficient in one relation is the test of #cite(<fanelli2026hmm>, form: "prose") only
where the rank is one\; the test of #cite(<di2021shanghai>, form: "prose"), at rank two, is run below.

The tests are asymptotic, and two checks bear on how far that can be trusted. The
residuals of the #num("reconcile_resid_series") equations in the #num("reconcile_cells", digits: 0) cells at the
headline order are serially correlated at 5 per cent in
#num("reconcile_resid_lb") of them by the Ljung and Box test, and show conditional
heteroskedasticity in #num("reconcile_resid_arch") by the ARCH test. A very small
$p$-value is therefore not read as strength.

A bootstrap of the likelihood-ratio test, which does not rely on the chi-squared approximation, draws
#num("reconcile_boot_draws") samples from the restricted model in which Shanghai does not adjust. It is read first
at the block length fixed in advance for the thesis's bootstraps (@sec-rules), and there the $p$-value for
Shanghai is below 5 per cent in #num("reconcile_boot_sig") of the #num("reconcile_boot_cells") cells, all of
them daily. With independent resampling of the residuals it is below 5 per cent in
#num("reconcile_boot_iid_sig"), at most #num("reconcile_boot_iid_max_sig", digits: 3) among them\; in the
weekly cells these $p$-values exceed their chi-squared counterparts. The two differ because a long block
inflates the distribution of the statistic. A long block has this effect on simulated series in which the null is true and the
innovations are independent, a check that is kept with the code and not tabulated here (@app-code). On these data the median of the
bootstrap statistic over the cells lies between
#num("reconcile_boot_med_block_min", digits: 2) and
#num("reconcile_boot_med_block_max", digits: 1), against between
#num("reconcile_boot_med_iid_min", digits: 2) and
#num("reconcile_boot_med_iid_max", digits: 2) with independent resampling, so the
$p$-values of the block bootstrap are conservative there. The residuals here are serially correlated in some equations, where independent
resampling is not valid either, so neither is taken as the truth. In samples this short the test has little power,
so a $p$-value above 5 per cent does not show that Shanghai does not adjust. In the weekly cell that holds the day
the bootstrap $p$-value with independent resampling is #num("reconcile_boot_iid_p_kept", digits: 2) with the
day and #num("reconcile_boot_iid_p_dropped", digits: 3) without it, and at the block length set in advance
#num("reconcile_boot_p_kept", digits: 2) and #num("reconcile_boot_p_dropped", digits: 3).

#figure(
  image("figures/F09_alpha_forest.svg", width: 90%),
  caption: [The adjustment coefficient of Shanghai SC with its 95 per cent
    interval, for each cell at two lagged differences. Daily and weekly
    coefficients are speeds per day and per week, so the two panels have
    separate scales and are not comparable with each other. The two cells that hold
    #longdate("wti_negative_settlement"), one in each panel, are marked in reddish purple.],
) <fig-alpha-forest>

In @fig-alpha-forest only one interval reaches zero: the weekly cell on the
replication sample that keeps the day. That cell is the exception at all three
orders. Its coefficient for Shanghai is
#num("reconcile_alpha_sc_wk_kept", digits: 2), with a $p$-value of
#num("reconcile_p_sc_wk_kept", digits: 2). WTI, which does not adjust in the
replication, appears to adjust: its coefficient is
#num("reconcile_alpha_wti_wk_kept", digits: 2), with a standard error of
#num("reconcile_se_wti_wk_kept", digits: 2). The weight of WTI in the
cointegrating vector moves from #num("reconcile_beta_wti_wk_dropped", digits: 2)
without the day to #num("reconcile_beta_wti_wk_kept", digits: 2) with it (standard errors
#fixed(rc-row(("Weekly", "Replication", "Nulls preserved, day dropped"), "WTI").at(18), d: 2) and
#fixed(rc-row(("Weekly", "Replication", "Nulls preserved"), "WTI").at(18), d: 2)). The
relation is re-centred on one observation. Without it the coefficient for
Shanghai is #num("reconcile_alpha_sc_wk_dropped", digits: 2), with a $p$-value of
#num("reconcile_p_sc_wk_dropped", digits: 3), and for WTI
#num("reconcile_alpha_wti_wk_dropped", digits: 2), with a $p$-value of
#num("reconcile_p_wti_wk_dropped", digits: 2).

The day is not one of many such weeks. Leaving out each of the
#num("reconcile_loo_n") weeks of the cell in turn, the adjustment of Shanghai is
significant after #num("reconcile_loo_sig") deletion only, that of this day, and
after no other does its coefficient exceed
#num("reconcile_loo_alpha_other_max", digits: 2). Dropping a week leaves a gap
that the model reads as one step, so an impulse dummy for the week and the weeks
that carry it takes the outlier out without changing the spacing. With the
dummies the coefficient for Shanghai is #num("reconcile_dummy_alpha_sc", digits: 2),
with a standard error of #num("reconcile_dummy_se_sc", digits: 2) and a $p$-value
of #num("reconcile_dummy_p_sc", digits: 3), which is the largest of the three
orders. The smallest $p$-value for Brent and WTI is
#num("reconcile_dummy_p_others_min", digits: 2). The pre-break window
of the headline test starts on #longdate("sample_start") and so contains this day. The
thesis's own panels keep it in the levels models, and the estimates that span it are
reported beside the same estimates without it, except the rolling windows of
@sec-rolling, which mark it.

Three further arms test what the dollar model left out. In logarithms, on the
cells without the day, Shanghai is significant in #num("reconcile_logs_sc") of the
#num("reconcile_logs_runs") runs. The exceptions are runs of the weekly cells
on the replication sample, as in the previous section: every run on the short
sample and every daily run is significant. With Shanghai in yuan and Brent and
WTI in dollars, a mixed system that the trace test mostly finds full rank, it is
significant in #num("reconcile_yuan_sc") of #num("reconcile_yuan_runs") runs. The
exceptions are runs of the weekly cell that holds the day, and runs of the weekly
short-sample cell with the thesis's calendar at fewer than two lagged differences.
At three lagged differences, as in the study of #cite(<di2021shanghai>, form: "prose"), the weekly cell that holds
the day gives a $p$-value for Shanghai of #num("reconcile_k3_p_sc_kept", digits: 2)
(for WTI #num("reconcile_k3_p_wti_kept", digits: 4)), and without the day
#num("reconcile_k3_p_sc_dropped", digits: 3) (for WTI
#num("reconcile_k3_p_wti_dropped", digits: 2)): the same split.

A last check puts the model closer to the study of #cite(<di2021shanghai>, form: "prose"). The padded daily rows
of the short sample number #num("reconcile_di_n"), as in that study, though not
necessarily on the same days. On them the model is estimated with
two cointegrating relations imposed and up to three lagged differences. The likelihood-ratio
test that a series does not adjust in either relation has a $p$-value for
Shanghai whose largest value over the four orders is
#num("reconcile_di_sc_p_max", digits: 4), and the smallest value for Brent and WTI is
#num("reconcile_di_others_p_min", digits: 3). Shanghai adjusts and neither of the
other two does, which is the reverse of the pattern they report. Neither the rank nor
the lag order explains the disagreement. In the cells at the headline order
neither Brent nor WTI adjusts significantly in #num("reconcile_others_cells") of
the #num("reconcile_cells"). WTI adjusts in the two daily cells on the short
sample, as #cite(<di2021shanghai>, form: "prose") found, and Brent in neither, although its $p$-value is at the line in one. Both adjust in the daily cell on the
replication sample that holds the day, and WTI in the weekly one.

// The bootstrap at the block length: the cells below 5 per cent are all daily (T23).
#{
  let boot = csv("tables/T23_alpha_robustness.csv", row-type: dictionary).filter(r => r.check == "bootstrap")
  let sig = boot.filter(r => float(r.boot_p) < 0.05)
  assert(sig.len() == nums.at("reconcile_boot_sig") and sig.all(r => r.frequency == "Daily"), message: "a weekly cell is now significant on the block bootstrap")
}

What the exercise shows is narrower than that the three named differences are
ruled out. On the asymptotic test, in this system of three series in dollar prices, none of the
frequency, the sample, the calendar, the rank or the lag order makes Shanghai stop
adjusting once the one day is dealt with. Logarithms and yuan add a few weekly
runs in which it does not, listed above. What remains is what the data held here
do not allow: the other series of the study of #cite(<di2021shanghai>, form: "prose"), such as the OPEC basket and
Dubai. They are not in the archive, and no free daily source for them was
available to this thesis. At the block length set in advance, which is read first, the bootstrap puts Shanghai's adjustment below
5 per cent in #num("reconcile_boot_sig") of the #num("reconcile_boot_cells") cells, all of them daily. On that reading it is significant in no weekly
cell, the replication's own included. With independent resampling it is below
5 per cent in #num("reconcile_boot_iid_sig"). How firmly Shanghai adjusts therefore depends on the frequency and
on which resampling is read.

== The Pre-War Window <sec-prewar>

The replication and its reconciliation end on #longdate("reconcile_end_replication"). The same model is
therefore estimated on the whole pre-war sample, from
#longdate("sample_start") to #longdate("prewar_end"), on the thesis's own panels,
daily and weekly, at the orders of the earlier sections. The sample has
#cnt("prewar_n_daily") daily and #num("prewar_n_weekly") weekly observations. The
weekly sample ends on #longdate("prewar_last_weekly"), because Shanghai was closed
on the Mondays of the #num("prewar_weeks_after") weeks after it. As in the reconciliation, each frequency is estimated
with the day on which WTI settled below zero, #longdate("wti_negative_settlement"),
kept and dropped, since the sample spans it. Logarithms are run only where it is
dropped, because the logarithm of a negative price does not exist. Two lagged
differences is the headline order of the replication, which was chosen there with
the published result in view (@sec-rank). Here the Schwarz criterion picks it in
#num("prewar_headline_sic_cells") of the #num("prewar_levels_cells") cells, and the
table gives the estimates at the order it picks in each.

// T22, one row per cell, order and series. Columns: 1 frequency,
// 2 calendar, 4 holds the negative day, 7 lagged differences, 8 observations, 10 trace
// rank, 11 series, 12 alpha, 13 its standard error, 17 likelihood-ratio p-value,
// 22 Schwarz pick, 26 headline flag. Shown: the headline order, and the order the
// Schwarz criterion picks where it differs.
#let pw-all = csv("tables/T22_vecm_prewar.csv").slice(1).filter(r => r.at(0) == "USD levels")
#let pw-cells = pw-all.filter(r => r.at(26) == "true" and r.at(11) == "Shanghai SC, USD")
// The row of a cell at `k` lagged differences, for one series.
#let pw-at(cell, k, series) = pw-all.find(r => (
  r.at(1) == cell.at(1) and r.at(2) == cell.at(2) and r.at(7) == k and r.at(11) == series
))
// The calendar as the table names it: the negative day kept or dropped.
#let pw-day(cell) = if cell.at(4) == "true" { "Day kept" } else { "Day dropped" }
// The order the Schwarz criterion picks in the cell.
#let pw-sic(cell) = pw-all.find(r => (
  r.at(1) == cell.at(1) and r.at(2) == cell.at(2)
  and r.at(11) == "Shanghai SC, USD" and r.at(22) == "true"
)).at(7)
// One line of the table: the cell at `k` lagged differences, labelled `order`.
#let pw-line(cell, k, order) = {
  let sc = pw-at(cell, k, "Shanghai SC, USD")
  (
    cell.at(1), pw-day(cell), order, sc.at(8), sc.at(10),
    fixed(sc.at(12), d: 3) + " (" + fixed(sc.at(13), d: 3) + ")",
    ur-pval(sc.at(17)), ur-pval(pw-at(cell, k, "Brent").at(17)),
    ur-pval(pw-at(cell, k, "WTI").at(17)),
  )
}
// The headline order, and the Schwarz order where it differs.
#let pw-lines(cell) = {
  let head = cell.at(7)
  let k = pw-sic(cell)
  if k == head {
    (pw-line(cell, head, head + " (headline, Schwarz)"),)
  } else {
    (pw-line(cell, head, head + " (headline)"), pw-line(cell, k, k + " (Schwarz)"))
  }
}
#block(breakable: false)[#figure(
  text(size: 7pt, table(
    columns: 9,
    align: (left, left, left) + (right,) * 6,
    table.header(
      repeat: true,
      [Frequency], [#longdate("wti_negative_settlement")], [Order], [Obs.], [Rank],
      [$alpha$, Shanghai], [$p$], [$p$, Brent], [$p$, WTI],
    ),
    ..pw-cells.map(pw-lines).flatten(),
    table.hline(),
  )),
  caption: [The pre-war window: dollar prices, an unrestricted constant and one
    cointegrating relation. The coefficient for Shanghai is given with its standard
    error, and the $p$-values are those of the likelihood-ratio test that a series
    does not adjust. The rank is what the trace test finds. The day is the one on
    which WTI settled below zero, kept or dropped. The order is the number of lagged
    differences: the headline order of the replication and, where the Schwarz
    criterion picks another, that order.],
) <tab-prewar>]

With the day dropped, Shanghai adjusts at both frequencies and neither Brent nor
WTI does (@tab-prewar). With it kept, the weekly cell has Shanghai not adjusting
and WTI adjusting, the split the reconciliation found on the replication sample,
and the daily cell has all three series adjusting at 5 per cent. The pattern is not
confined to the headline order. Of the #num("prewar_dropped_specs") dollar
specifications without the day, Shanghai adjusts in #num("prewar_dropped_sc_sig")
and Brent or WTI in #num("prewar_dropped_others_sig"). Of the
#num("prewar_kept_specs") with it, Shanghai adjusts in #num("prewar_kept_sc_sig") and
Brent or WTI in #num("prewar_kept_others_sig"). In logarithms, which exist only
without the day, Shanghai adjusts in #num("prewar_logs_sc_sig") of
#num("prewar_logs_specs") specifications. At the weekly frequency, as in the
replication window, a single observation decides whether the adjustment falls on
Shanghai or on WTI. At the daily frequency Shanghai adjusts either way, and the day
adds Brent and WTI.

The trace test does not support one relation in this window. Over the
#num("prewar_kept_specs") dollar specifications with the day and the
#num("prewar_dropped_specs") without it, the test finds rank three, which is full
rank, in #num("prewar_rank3_specs") and rank one in #num("prewar_rank1_specs").
With the small-sample factor of Reinsel and Ahn, rank three is found in
#num("prewar_rank3_specs_ra") under the levels-autoregression reading of its lag
count and in #num("prewar_rank3_specs_hr") under the other, and rank one in
#num("prewar_rank1_specs_ra") and #num("prewar_rank1_specs_hr") respectively. Full rank would make
the three prices stationary in levels, and the unit-root tests of @sec-integration do not support that. The
Zivot--Andrews rejections there favour a trend with a break, not a stationary level. The unit-root tests found
#num("ur_rep_lev_i1") of the #num("ur_rep_lev_series") price series, one of them
Shanghai SC in yuan, I(1) over the replication window. On the thesis's own panels, in logarithms and over the full sample, the rule finds
the series I(1) in #num("ur_own_i1", digits: 0) of #num("ur_own_series", digits: 0) combinations and ambiguous in the rest, and
I(1) in all of them with a trend. No unit-root test was run on the pre-war window alone. The trace test on this
window therefore supports neither the single relation imposed here nor, read against the unit-root tests, the
full rank it reports. The coefficients above
are therefore those of a model with one relation imposed where the test finds
three, and describe that relation. They rest on the same asymptotic tests as the
replication, and no bootstrap of these likelihood-ratio tests has been run. In the daily headline
cell the residuals of the Shanghai equation before the war are serially correlated, and its adjustment
rests on a vector that the roll days help to determine. Both are examined with the headline test
(@sec-postbreak). The comparison across the closure keeps the day, as fixed in advance. Two facts of the cells
it uses matter for reading it: in the weekly cell Shanghai shows no adjustment before the closure for the closure to
remove, and in the daily cell Brent and WTI adjust beside it.

== Break Dates <sec-break-dates>

// A date kept as an ISO string, as a date.
#let iso(v) = {
  let p = v.split("-").map(int)
  datetime(year: p.at(0), month: p.at(1), day: p.at(2))
}
#let isolong(v) = iso(v).display("[day padding:none] [month repr:long] [year]")
// A share in a table as a whole per cent.
#let whole(s) = str(calc.round(float(s) * 100))
// T26, one row per reading. Columns: 0 frequency, 1 calendar, 2 currency, 3 window, 4 baseline,
// 6 lags, 7 shift, 9 z, 10 normal p, 13 5 per cent value of |z|, 14 simulated p,
// 15 rejection rate of the normal rule, 18 placebo share.
#let t26 = csv("tables/T26_closure_shift.csv").slice(1)
#let t26-head(freq, base, lags) = t26.find(r => (
  r.at(0) == freq and r.at(1) == "Nulls preserved" and r.at(2) == "USD"
  and r.at(3) == "from closure" and r.at(4) == base and r.at(6) == str(lags)
))

The Gregory--Hansen test rejects the null of no cointegration on the ADF statistic
in all #cnt("gh_specs_reject_adf") of #cnt("gh_specs") specifications and on the
$Z_t$ statistic in #cnt("gh_specs_reject_zt"). That says the spread is
stationary over #nums.at("sample_start").slice(0, 4) to #nums.at("sample_end").slice(0, 4) as a whole, as it would be if the prices were cointegrated or, as the full rank of the pre-war section
allows, stationary themselves. The test result says nothing about the closure. The trimming leaves out the last rows of the
sample, so the range of dates tried ends before the closure, on
#longdate("gh_range_last_daily") for daily data and #longdate("gh_range_last_weekly")
for weekly. None of the #num("bc_gh_rows") dates the search picks in its headline
cells can therefore lie within #num("bc_near_days") days of an event of 2026, and none does. The
two statistics put the break of the daily headline cell on
#longdate("gh_head_daily_c_adf_date") and #longdate("gh_head_daily_c_zt_date").

The Bai--Perron search finds several breaks in the mean of the spread in every cell.
The Schwarz criterion selects five, the largest number allowed, in
#num("bp_bic_at_cap") of the #num("bp_cells") cells, so its count is censored there. In
the daily headline cell at 5 per cent trimming the sup-F test rejects a constant mean
against #num("bp_head_daily_t05_supf_rejects") of the five alternatives, and so it does
against critical values simulated for the persistence of that cell
(#num("bp_ar_supf_rejects_daily_t05") of the five). The weekly headline cell is weaker: at 15 per cent trimming it rejects against
#num("bp_head_weekly_t15_supf_rejects") of the five with white-noise values but
#num("bp_ar_supf_rejects_weekly_t15") with those for its persistence. The mean of the
spread was therefore not constant over #nums.at("sample_start").slice(0, 4) to #nums.at("sample_end").slice(0, 4). How many times it moved is less
clear, since the criterion is expected to choose too many breaks in so persistent a
series, and the intervals of the earlier breaks overlap (@fig-break-dates). The first break of the daily headline cell,
on #isolong(nums.bp_head_daily_t05_dates.split(",").first()), is a roll date of both the
Brent and the Shanghai contracts, and the weekly breaks on
#isolong(nums.bp_head_weekly_t05_dates.split(",").at(1)) are the day on which WTI settled
below zero.

#let bd-last = nums.bp_head_daily_t05_dates.split(",").last()
#let bd-cell = csv("tables/T12_bai_perron.csv").slice(1).find(r => (
  r.at(0) == "Daily" and r.at(1) == "Nulls preserved" and r.at(2) == "USD"
  and r.at(3) == "0.05" and r.at(7) == bd-last
))
Only the 5 per cent search places a break near the closure: at 15 and 10 per cent a regime short enough
to hold it is below the minimum length. In the headline cell the interval of the last break reaches the closure, only at its edge, in three of those four coarser searches. At 5 per cent each of the #num("bp_cells_t05")
cells places one break within #num("bc_near_days") days of an event of 2026, but not all of the breaks
follow the closure. Of them, #num("bc_bp_after_n") fall #num("bc_bp_after_min") to
#num("bc_bp_after_max") days on or after #longdate("break_date"), and #num("bc_bp_before_n")
fall before it, by #num("bc_bp_before_min") to #num("bc_bp_before_max") days, which no
response to the closure can explain. In the daily headline cell the break is on
#isolong(bd-last), #((iso(bd-last) - iso(nums.break_date)).days()) days after the closure,
with an interval from #isolong(bd-cell.at(9)) to #isolong(bd-cell.at(10)), and the mean
of the spread rises by \$#fixed(bd-cell.at(11), d: 2) a barrel, a descriptive figure. @sec-validation reports how the same search dates a documented event.

#block(breakable: false)[#figure(
  image("figures/F04_spread_breaks.svg", width: 80%),
  caption: [The daily spread in the headline cell (dollar prices, the day on which WTI
    settled below zero kept), with the breaks of the 5 per cent search as lines with
    90 per cent bands and the mean of each regime. The breaks of the 15 and 10 per cent
    searches are markers along the top, and roll dates form the
    rug along the bottom. The dashed lines are the candidate dates of @tab-chronology: the start of the military operations
    on 28 February 2026, the closure on 2 March, the ceasefire on 8 April and the memorandum on 18 June. The lower panel is the last 270 days.],
) <fig-break-dates>]

At the known date the test needs no search. The mean of the daily spread from the
closure is \$#num("cl_shift_daily", digits: 2) a barrel above that of the last 250 rows
(@tab-shift). Read against the normal, that has $z = #num("cl_z_daily", digits: 1)$, which would
be strong evidence. A $z$ with 60 lags on so few rows, however, rejects #whole(t26-head("Daily", "last 250 rows", 60).at(15)) per cent of the time when
nothing moved, and #whole(t26-head("Weekly", "last 50 rows", 12).at(15)) per cent of the
weekly ones at 12 lags. Against a reference simulated for each reading, the rise against the recent past is borderline: below 5 per
cent at the shorter bandwidth against the last 250 and 500 daily rows and the last 50 weeks, and above it at
the longer bandwidth and against the last 100 weeks (@tab-shift gives every reading). The rise is not distinguishable from nothing against all pre-war
rows, where it is \$#num("cl_shift_all_daily", digits: 2). Of the two sub-windows, the stretch from the closure to the ceasefire, #num("cl_sub_n_early_daily", digits: 0) days
and #num("cl_sub_n_early_weekly", digits: 0) weeks, is too short to show a shift at either frequency or to rule one out. The
stretch after the ceasefire, the longer of the two, shows one on weekly data and is at the line on daily data
(@tab-shift).

// Every reading of the headline cell (dollars, nulls preserved): three baselines at two bandwidths, and the
// two sub-windows. Columns of T26: 3 window, 4 baseline, 6 lags, 7 shift, 9 z, 10 normal p, 13 the 5 per cent
// value of |z|, 14 simulated p, 18 placebo share (empty where no placebo is run).
#let shift-rows = t26.filter(r => r.at(1) == "Nulls preserved" and r.at(2) == "USD")
#let shift-window = (
  "from closure": "From the closure",
  "closure to ceasefire": "Closure to ceasefire",
  "after ceasefire": "After the ceasefire",
)
#let shift-base(b) = upper(b.at(0)) + b.slice(1)
#block(breakable: false)[#figure(
  text(size: 8pt, table(
    columns: 10,
    align: (left, left, left) + (right,) * 7,
    table.header(
      repeat: true,
      [Frequency], [Window], [Baseline], [Lags], [Shift (\$ a barrel)], [$z$], [5% value of $|z|$],
      [$p$, simulated], [$p$, normal], [Placebo (%)],
    ),
    ..shift-rows.map(r => (
      r.at(0), shift-window.at(r.at(3)), shift-base(r.at(4)), r.at(6), fixed(r.at(7), d: 2), fixed(r.at(9), d: 1), fixed(r.at(13), d: 1),
      fixed(r.at(14), d: 3), ur-pval(r.at(10)),
      if r.at(18) != "" { fixed(float(r.at(18)) * 100, d: 1) } else { "-" },
    )).flatten(),
    table.hline(),
  )),
  caption: [The shift in the mean of the spread from the closure, in the headline cell, at every baseline and
    bandwidth computed and on the two sub-windows. Lags are the Newey--West bandwidth, in days or weeks; rows are days or weeks with the frequency. The 5 per cent value of $|z|$ and the simulated
    $p$ come from the reference simulated for the reading; the placebo is the per cent of
    pre-war dates whose $z$ is at least as large, where one was run.],
) <tab-shift>]

The placebo agrees. Of the #cnt("cl_placebo_n_daily") comparable pre-war dates,
#whole(t26-head("Daily", "last 250 rows", 60).at(18)) per cent have a $z$ as large as the
closure's, all in one episode between #longdate("cl_placebo_first_daily") and
#longdate("cl_placebo_last_daily"). In dollars the closure is unmatched: the largest
shift at any pre-war date is \$#num("cl_placebo_max_shift_daily", digits: 2) daily and
\$#num("cl_placebo_max_shift_weekly", digits: 2) weekly, against
\$#num("cl_shift_daily", digits: 2) and \$#num("cl_shift_weekly", digits: 2). The rise
exceeds the shift at every pre-war date tested. Its $z$ is no better than borderline because the spread became
#num("cl_ratio_daily", digits: 1) times as noisy after the closure as the pre-war
residuals were. The 90 per cent interval of that ratio, from #num("cl_ratio_lo_daily", digits: 1)
to #num("cl_ratio_hi_daily", digits: 1), does not put the rise in noise down to chance.

#let cal = csv("tables/T27_closure_calibration.csv").slice(1)
// T27, one row per scenario. Columns: 0 frequency, 3 scenario, 9 share with a break near the
// closure in the chosen partition.
#let cal-share(freq, scenario) = fixed(
  float(cal.find(r => r.at(0) == freq and r.at(3) == scenario).at(9)) * 100, d: 1,
)
A break near the closure is weak evidence beside the shift. With the noise as loud as the
data show, the search places one near the closure in
#cal-share("Daily", "no shift, noisier") per cent of simulated daily series and
#cal-share("Weekly", "no shift, noisier") per cent of weekly ones when nothing moved.
A break there is therefore only #num("cl_lr_noisy_daily", digits: 1) and
#num("cl_lr_noisy_weekly", digits: 1) times as likely if the mean moved
(@sec-break-calibration). The shift survives the removal
of the Shanghai roll gaps, and the stationarity both searches rest on is supported and not
proved (@sec-break-premises).

The mean of the constructed spread was higher after the closure by an amount that
depends on the baseline, but the noise rose with it. Against the reference for that
noise, the rise is borderline against the recent baselines and absent against all pre-war rows.
The reading that the mean rose at the closure would be refuted if the rise against the
recent past were no larger than the shifts at dates with no event. It is larger than
every one of them in dollars and matched in $z$ by one episode in #nums.at("cl_placebo_first_daily").slice(0, 4), so it is not
refuted, and not established either. WTI carries a weight of
#num("bp_spread_daily_wti", digits: 2) daily and #num("bp_spread_weekly_wti", digits: 2)
weekly in the spread, against #num("bp_spread_daily_sc", digits: 2) and
#num("bp_spread_weekly_sc", digits: 2) for Shanghai. A rise therefore says that Brent rose against
the other two prices together, not that Shanghai changed relative to them. These weights come from the static regression that
constructs the spread and carry no standard error that supports inference.
These results do not measure the speed of adjustment or show that the market
fragmented.

== The 2022 Validation <sec-validation>

// T13, one row per cell and, for the Gregory--Hansen search, per frequency and statistic. Columns: 0 method,
// 1 frequency, 2 calendar, 3 currency, 4 trimming, 6 nearest break, 7 its distance in days, 12 simulated series,
// 13 share with a break near the date when nothing moved, 15 share when the partition is as found.
#let t13 = csv("tables/T13_validation_dates.csv").slice(1)
#let v22-head(freq, trim) = t13.find(r => (
  r.at(0) == "Bai-Perron" and r.at(1) == freq and r.at(2) == "Nulls preserved"
  and r.at(3) == "USD" and r.at(4) == trim
))

The method is checked on the invasion of Ukraine on #longdate("v22_event_date"), a date known in advance, in two ways. The first asks
whether the full-sample searches of this chapter date the invasion, and whether that is more than they would do by chance. The
second asks whether the baseline of #cite(<liao2026smooth>, form: "prose") is reproduced from the same free data. Because they take
the date as given and do not estimate it, their results cannot say whether a search finds the event, so the first question is put to
the thesis's own system.

In the daily headline cell the Bai--Perron search places a break on #longdate("v22_bp_daily_t15_date"),
#num("v22_bp_daily_t15_days") days after the invasion, at 15 and at 10 per cent trimming, and the 90 per
cent interval of both holds the date (@tab-validation). A break that close is not rare when nothing
moved. With the mean of the spread left unchanged at the date and noise fitted to the data, the same
search puts one within #num("bc_near_days") days of it in #num("v22_null_daily_t15_pct", digits: 1) and
#num("v22_null_daily_t10_pct", digits: 1) per cent of simulated series. When the simulated series carry the breaks the search found, including the one
near the date, the rates are #num("v22_found_daily_t15_pct", digits: 1) and
#num("v22_found_daily_t10_pct", digits: 1) per cent (the simulation's standard error is at most
#num("v22_null_se_max_pct", digits: 1) and #num("v22_found_se_max_pct", digits: 1) points on the two rates).
The hit is therefore about #num("v22_lr_daily_t15", digits: 0) times as likely if a break is there. That is
moderate evidence and no more. At 5 per cent trimming, the search that sees the
closure of 2026, the nearest break is #num("v22_bp_daily_t05_days") days from the date, and the weekly
headline cell has none within #num("bc_near_days") days at any trimming. Of the #num("v22_bp_cells") cells of
frequency, calendar, currency and trimming, #num("v22_bp_near_cells") have a break within #num("bc_near_days")
days, among them every daily cell in yuan, #num("v22_bp_daily_cny_days_min") to
#num("v22_bp_daily_cny_days_max") days before the invasion. The cells share one sample, however, and are not that
many confirmations.

#let v22-rows = (
  ("Daily", "0.15", "15"), ("Daily", "0.1", "10"), ("Daily", "0.05", "5"),
  ("Weekly", "0.15", "15"), ("Weekly", "0.1", "10"), ("Weekly", "0.05", "5"),
)
#block(breakable: false)[#figure(
  text(size: 8pt, table(
    columns: 5,
    align: (left, right, right, right, right),
    table.header(
      repeat: true,
      [Search], [Nearest break], [Days from the date], [Nothing moved (%)], [Breaks as found (%)],
    ),
    ..v22-rows.map(((f, t, label)) => {
      let r = v22-head(f, t)
      (
        [#f, #label% trimming], isolong(r.at(6)), r.at(7).replace("-", "−"),
        fixed(float(r.at(13)) * 100, d: 1), fixed(float(r.at(15)) * 100, d: 1),
      )
    }).flatten(),
    table.hline(),
  )),
  caption: [The break of the Bai--Perron search nearest #longdate("v22_event_date") in the headline cell (dollar
    prices, the day on which WTI settled below zero kept), and the per cent of
    #v22-head("Daily", "0.15").at(12) simulated series in which the search places a break within #num("bc_near_days") days of
    the date, when nothing moved there and when the simulated series carry the breaks the search found, including
    the one near the date.],
) <tab-validation>]

No Gregory--Hansen specification dates a break within #num("bc_near_days") days of the invasion. Of the
#num("v22_gh_specs") specifications of each frequency, the nearest dates fall #num("v22_gh_daily_adf_days") to #num("v22_gh_daily_zt_days") days after it on daily data
and #num("v22_gh_weekly_zt_days") to #num("v22_gh_weekly_adf_days") on weekly data. The dates of the whole search cover only
#num("v22_gh_daily_zt_covered_pct", digits: 0) to #num("v22_gh_daily_adf_covered_pct", digits: 0) and
#num("v22_gh_weekly_zt_covered_pct", digits: 0) to #num("v22_gh_weekly_adf_covered_pct", digits: 0) per cent
of their ranges, because they pile up on a few dates, so failing to find the event is weak evidence
against the search as well. The method can date the invasion, then, but not reliably: within
#num("v22_bp_daily_t15_days") days in the daily dollar cell at the two coarser trimmings, within days in several others, and neither at the finest
trimming in that cell nor in the weekly one. The finest is the only trimming that places a break near the
closure of 2026, so the dates found there are not to be read as a response to it. On a documented event the
same search misses the date in the headline cell at that trimming.

// T30, one row per published figure and specification. Columns: 0 table, 1 quantity, 2 series, 4 ours,
// 5 published, 6 decimals printed, 7 reproduced, 8 whether the row belongs to the search over lags.
#let t30 = csv("tables/T30_validation_replication.csv").slice(1)
#let v22-rep = t30.filter(r => (
  r.at(8) == "false" and (
    (r.at(0) == "Table 3" and r.at(1) == "trace")
    or (r.at(0) == "Table 4" and not (r.at(1) == "beta" and r.at(2) == "Brent"))
  )
))
The replication takes Brent spot, the dollar price of the euro and a gold index from FRED over the sample of
Liao and Wang, on the days all three are quoted. It gives their sample exactly, 1,514 rows through the day of
the invasion and 939 after it #cite(<liao2026smooth>). At a lag of #num("v22_lags") in all three tests,
#num("v22_rep_t2_ok") of the #num("v22_rep_t2_total") statistics of their unit-root table are reproduced to the
decimals they print, though that lag was found by searching for the one that reproduces their level statistics.
This therefore checks the data and the tests, not the choice of lag. With a constant and
#num("v22_johansen_lags") lagged differences their three trace statistics are reproduced as well, so
that the sequential rule gives one cointegrating relation, as theirs does; their critical values are not the
asymptotic ones used here. Their estimated coefficients are not reproduced (@tab-validation-replication):
none of the #num("v22_rep_t4_total") free coefficients matches at the lag that reproduces the trace
statistics, and no lag from 0 to #num("v22_baseline_lag_max") reproduces them together. Only
#num("v22_rep_t4_pairs_ok") of the #num("v22_rep_t4_pairs_total") pairs of coefficient and lag round to the
published figure. The data and the tests of the order of integration and of the rank are reproduced, and the
estimates are not, for a reason these results cannot identify. The replication therefore neither supports nor
contradicts the adjustment estimates of this thesis.

#block(breakable: false)[#figure(
  text(size: 8pt, table(
    columns: 5,
    align: (left, left, right, right, left),
    table.header(
      repeat: true,
      [Quantity], [Series], [Reproduced here], [Published], [Reproduced],
    ),
    ..v22-rep.map(r => (
      [#upper(r.at(1).slice(0, 1))#r.at(1).slice(1)],
      r.at(2).replace("<=", "≤"),
      fixed(r.at(4), d: int(r.at(6))),
      fixed(r.at(5), d: int(r.at(6))),
      if r.at(7) == "true" [Yes] else [No],
    )).flatten(),
    table.hline(),
  )),
  caption: [The trace statistics and the rank-one estimates of the pre-invasion sample of Liao and Wang,
    as published and as reproduced here from the FRED series with a constant and #num("v22_johansen_lags") lagged differences.
    A figure is reproduced when it rounds to the published one. The cointegrating vector is normalised on
    Brent, so its first element is 1 by construction and is left out.],
) <tab-validation-replication>]

== The Error-Correction Model After the Closure <sec-postbreak>

// T15, one row per cell, specification and series, here the daily dollar headline cell. Columns: 0 frequency, 1 currency,
// 2 calendar, 3 window, 12 trace rank, 13 series, 14 alpha, 15 its standard error, 19 likelihood-ratio p, 21 rho, 22 its
// standard error, 23 half-life, 24 and 25 its interval, 29 headline flag.
#let vm = csv("tables/T15_vecm_pre_post.csv").slice(1).filter(r => (
  r.at(0) == "Daily" and r.at(1) == "USD" and r.at(2) == "Nulls preserved" and r.at(29) == "true"
))
#let vm-row(window, series) = vm.find(r => r.at(3) == window and r.at(13) == series)
// The orders the Schwarz (column 26) and Akaike (27) criteria select in the daily dollar cell, from every order T15 runs.
#let vm-all = csv("tables/T15_vecm_pre_post.csv").slice(1).filter(r => (
  r.at(0) == "Daily" and r.at(1) == "USD" and r.at(2) == "Nulls preserved" and r.at(8) == "USD levels"
    and r.at(13) == "Shanghai SC, USD"
))
#let picked(window, column) = vm-all.find(r => r.at(3) == window and r.at(column) == "true").at(9)
// The order the Schwarz criterion selects before the closure with the negative day dropped, and its row of T31.
#let sic-dropped = csv("tables/T15_vecm_pre_post.csv").slice(1).find(r => (
  r.at(0) == "Daily" and r.at(1) == "USD" and r.at(2) == "Nulls preserved, day dropped" and r.at(8) == "USD levels"
    and r.at(13) == "Shanghai SC, USD" and r.at(3) == "Pre-war" and r.at(26) == "true"
)).at(9)
#let sic-dropped-row = csv("tables/T31_headline_test.csv").slice(1).find(r => (
  r.at(0) == "Daily" and r.at(1) == "USD" and r.at(2) == "Nulls preserved, day dropped" and r.at(3) == "USD levels"
    and r.at(4) == sic-dropped
))
#assert(sic-dropped-row.at(14) == "false", message: "the Schwarz order with the day dropped now rejects")
// A share in numbers.json as a whole per cent.
#let share-pct(key) = {
  let v = nums.at(key)
  str(calc.round(v * 100))
}
#let with-se(value, se) = fixed(value, d: 3) + " (" + fixed(se, d: 3) + ")"
// T31, one row per specification of the test. Columns: 0 frequency, 1 currency, 2 calendar before, 3 transform, 4 lagged
// differences, 7 and 8 alpha before and its standard error, 9 and 10 after, 12 z, 13 p, 14 rejects, 17 and 18 Shanghai's
// coefficient in the vector, 23 rejects with the vector held, 26 headline flag.
#let spec = csv("tables/T31_headline_test.csv").slice(1).filter(r => r.at(1) == "USD").sorted(
  key: r => (r.at(0), r.at(3), int(r.at(4)), r.at(2)),
)
#let spec-head = spec.find(r => r.at(0) == "Daily" and r.at(26) == "true")
#let yn(s) = if s == "true" [Yes] else [No]

In the headline specification the adjustment of Shanghai crude is not detectably lower after the closure. The result
depends on the specification: #cnt("head_rejected_daily") of the #cnt("head_specs_daily") daily specifications tried reject
at 5 per cent, and the headline order of two lagged differences is not the one that the pre-registered Schwarz rule
selects in either window.

The rank is lower after the closure: the trace test finds rank #num("split_rank_pre_daily", digits: 0) on the daily panel
before the closure and rank #num("split_rank_post_daily", digits: 0) after it at the headline order
(@tab-postbreak-model), and the weekly panel gives #num("split_rank_pre_weekly", digits: 0) and
#num("split_rank_post_weekly", digits: 0). That is the direction the first hypothesis states, but it is a description and
not a test, for three reasons:

- the sample after the closure holds #num("split_n_post_daily", digits: 0) daily and #num("split_n_post_weekly", digits: 0)
  weekly rows, too few for the asymptotic critical values;
- the correction for sample size, the only allowance made, leaves the daily rank at
  #num("split_rank_ra_post_daily", digits: 0) and takes the weekly one to #num("split_rank_ra_post_weekly", digits: 0)\;
- #num("split_thin_post_weekly", digits: 0) of the #num("split_specs_post_weekly", digits: 0) weekly specifications are too
  thin to estimate on.

A full rank in three series is also what stationary series give (@sec-cointegration, @sec-prewar), so neither rank is
read as the presence or the loss of a long-run relation.

The headline comparison is of the adjustment of Shanghai crude, estimated with one relation imposed in each window
whatever the trace test finds (@sec-vecm-method). With two lagged differences and the negative day kept,
$hat(alpha)_"SC"$ is #fixed(nums.at("head_alpha_pre_daily"), d: 3) (standard error
#fixed(nums.at("head_se_pre_daily"), d: 3)) before the closure and #fixed(nums.at("head_alpha_post_daily"), d: 3)
(#fixed(nums.at("head_se_post_daily"), d: 3)) after it. The difference, #fixed(nums.at("head_diff_daily"), d: 3), gives
$z = #num("head_z_daily", digits: 2)$ and a one-sided $p$-value of #num("head_p_daily", digits: 3), so the test does not
reject at 5 per cent. The bootstrap checks agree: $p = #fixed(nums.at("head_boot_p_daily"))$ from blocks and
#fixed(nums.at("head_boot_p_iid_daily")) from independent draws, with a 90 per cent interval for the difference from
#fixed(nums.at("head_boot_diff_lo_daily")) to #fixed(nums.at("head_boot_diff_hi_daily")) from blocks. The
likelihood-ratio test that $alpha_"SC"^"post"$ is zero does not reject either, with
$p = #num("head_alpha_post_lr_p_daily", digits: 2)$ (#num("head_alpha_post_boot_p_daily", digits: 2) by bootstrap). By the
rule fixed in advance the fall is not detectable in this sample, which is not the same as no change. The standard error
after the closure is #fixed(nums.at("head_se_post_daily"), d: 3), against #fixed(nums.at("head_se_pre_daily"), d: 3) before
it, so that a window this short cannot reliably tell a fall to zero from no fall at all. The estimate after the closure is
#fixed(nums.at("head_alpha_post_daily"), d: 3), so the fall estimated is the whole of the adjustment before the closure, and it
gives only $z = #fixed(nums.at("head_z_daily"), d: 2)$. The coefficient before the closure is itself fragile: with a dummy on every
roll day it falls to #fixed(nums.at("review_roll_a_alpha_pre"), d: 3). The test is therefore read within the convention of unadjusted
front-line levels, and the checks at the end of this section examine that.

#block(breakable: false)[#figure(
  text(size: 8pt, table(
    columns: 5,
    align: (left, right, right, right, right),
    table.header(
      repeat: true,
      [Series], [Before: $hat(alpha)$ (se)], [Before: LR $p$], [After: $hat(alpha)$ (se)], [After: LR $p$],
    ),
    ..(("Brent", "Brent"), ("Shanghai SC", "Shanghai SC, USD"), ("WTI", "WTI")).map(s => {
      let a = vm-row("Pre-war", s.at(1))
      let b = vm-row("Post-break", s.at(1))
      (s.at(0), with-se(a.at(14), a.at(15)), ur-pval(a.at(19)), with-se(b.at(14), b.at(15)), ur-pval(b.at(19)))
    }).flatten(),
    ..{
      let a = vm-row("Pre-war", "Shanghai SC, USD")
      let b = vm-row("Post-break", "Shanghai SC, USD")
      (
        [Speed of the spread, $rho$ (se)], with-se(a.at(21), a.at(22)), [], with-se(b.at(21), b.at(22)), [],
        [Half-life in days (90 per cent interval)],
        fixed(a.at(23), d: 1) + " (" + fixed(a.at(24), d: 1) + " to " + fixed(a.at(25), d: 1) + ")", [],
        fixed(b.at(23), d: 1) + " (" + fixed(b.at(24), d: 1) + " to " + fixed(b.at(25), d: 1) + ")", [],
        [Trace rank (after the closure descriptive)], a.at(12), [], b.at(12), [],
      )
    },
    table.hline(),
  )),
  caption: [The error-correction model of the daily dollar system with two lagged differences, before the closure and after
    it: the adjustment coefficient of each series with its standard error and the $p$-value of the likelihood-ratio test
    that it is zero, the speed of the spread and its half-life, and the trace rank. The vector is estimated in each window.
    The window after the closure holds #num("split_n_post_daily", digits: 0) days and its rank is descriptive.],
) <tab-postbreak-model>]

In the window before the closure every series adjusts to the relation (the likelihood-ratio $p$-values of
@tab-postbreak-model). In the window after it the coefficients of Shanghai and of Brent are not distinguishable from zero
and that of WTI is. The two readings in the table need not agree, because the standard error takes the estimated vector as given and the
likelihood-ratio test does not: Brent's coefficient after the closure is about twice its standard error, yet the test does not
reject. The relation is not the same in the two windows. Shanghai's coefficient in the cointegrating vector,
normalised on Brent, is #fixed(spec-head.at(17), d: 2) before the closure and #fixed(spec-head.at(18), d: 2) after it.
The two coefficients of adjustment are therefore the speeds of different relations, and a coefficient near zero after the closure may
mean that Shanghai hardly enters the relation and not that it does not respond. These coefficients of the vector carry no standard error here. With the vector held at its pre-war value
the coefficient after the closure is #fixed(nums.at("head_common_alpha_post_daily"), d: 3) (standard error
#fixed(nums.at("head_common_se_post_daily"), d: 3)), with $z = #num("head_common_z_daily", digits: 2)$ and a one-sided
$p$-value of #num("head_common_p_daily", digits: 2): still not distinguishable from zero or from the earlier value. No
statement is made about the direction of adjustment across the two windows, because the vector differs.

@tab-postbreak-specs gives the test in every specification searched. Of the #num("head_specs_daily", digits: 0) daily
specifications, #num("head_rejected_daily", digits: 0) reject at 5 per cent. All of them use fewer than two lagged differences, and none of the specifications with two or more does; none is the
headline, and two of the others lie at the margin of rejection. The headline order of two lagged differences is that of
the replication, which was itself chosen after a preliminary run (@sec-posthoc), and neither criterion selects it here. The
Schwarz criterion picks #picked("Pre-war", 26) before the closure and #picked("Post-break", 26) after it, and the Akaike
criterion picks #picked("Pre-war", 27) before and #picked("Post-break", 27) after. Only an order that both windows estimate has a row: zero to two lagged differences, and in the headline cell the
orders the criteria select after the closure. The Schwarz order before the closure is not among them, so the
pre-registered rule applied to the pre-war window has no row. With the negative day dropped the Schwarz criterion selects #sic-dropped before the closure, and that row does not
reject ($p = #fixed(sic-dropped-row.at(13), d: 3)$). The two specifications at the margin are the Schwarz order after the
closure and the Akaike order. With the vector held at its pre-war value
#spec.filter(r => r.at(0) == "Daily" and r.at(23) == "true").len() of the daily specifications reject, both with the day
dropped and with fewer lagged differences. None of the #num("head_specs_weekly", digits: 0) weekly comparisons that are not thin rejects (they count both pre-war calendars, where the count of ranks earlier in this section takes
the weekly specifications after the closure). These weekly comparisons carry no information: the weekly sample after the closure has
#num("split_n_post_weekly", digits: 0) rows, and the standard error of the headline weekly coefficient after it is #fixed(nums.at("head_se_post_weekly"), d: 2). The rows are
not corrected for the number of specifications tried, and none is picked.

#block(breakable: true)[#figure(
  text(size: 8pt, table(
    columns: 10,
    align: (left, left, right, left, right, right, right, right, left, left),
    table.header(
      repeat: true,
      [Frequency], [Prices], [Lags], [#longdate("wti_negative_settlement")],
      [Before: $hat(alpha)$ (se)], [After: $hat(alpha)$ (se)], [$z$], [$p$], [Rejects], [Rejects, vector held],
    ),
    ..spec.map(r => {
      let cells = (
        r.at(0),
        if r.at(3) == "USD levels" [Levels] else [Logarithms],
        if r.at(24) == "true" { r.at(4) + " (thin)" } else { r.at(4) },
        if r.at(2) == "Nulls preserved" [Kept] else [Dropped],
        with-se(r.at(7), r.at(8)),
        with-se(r.at(9), r.at(10)),
        fixed(r.at(12), d: 2),
        ur-pval(r.at(13)),
        yn(r.at(14)),
        yn(r.at(23)),
      )
      if r.at(26) == "true" { cells.map(c => strong(c)) } else { cells }
    }).flatten(),
    table.hline(),
  )),
  caption: [The headline test of Shanghai's adjustment in every specification searched, dollar prices: the coefficient
    before and after the closure with its standard error, the statistic $z$, its one-sided asymptotic $p$-value, whether it
    rejects at 5 per cent and whether it does with the cointegrating vector held at its pre-war value. The headline
    specification is in bold. A lag count marked thin leaves too few rows after the closure to estimate on, and the weekly
    rows after it rest on #num("split_n_post_weekly", digits: 0) weeks. Rows marked thin are left out of the counts in the text.],
) <tab-postbreak-specs>]

The data do not show the spread correcting more slowly after the closure. Its slope $rho$ is
#with-se(vm-row("Pre-war", "Shanghai SC, USD").at(21), vm-row("Pre-war", "Shanghai SC, USD").at(22)) before and
#with-se(vm-row("Post-break", "Shanghai SC, USD").at(21), vm-row("Post-break", "Shanghai SC, USD").at(22)) after, a
half-life of #fixed(nums.at("head_half_life_pre_daily"), d: 1) days against #fixed(nums.at("head_half_life_post_daily"), d: 1).
The 90 per cent intervals overlap (#fixed(nums.at("head_half_life_lo_pre_daily"), d: 1) to
#fixed(nums.at("head_half_life_hi_pre_daily"), d: 1) and #fixed(nums.at("head_half_life_lo_post_daily"), d: 1) to
#fixed(nums.at("head_half_life_hi_post_daily"), d: 1) days). The interval is that of the adjustment rate at the estimated vector, with its ends
converted into half-lives, so
it understates the uncertainty. A half-life, moreover, describes the response of the spread when nothing else moves.
Overlapping intervals do not show that the two half-lives are equal (@sec-inference). What the interval after the
closure does exclude, at this level, is a half-life longer than #fixed(nums.at("head_half_life_hi_post_daily"), d: 1) days.

With Shanghai priced in yuan the window before the war looks different and the window after it does not. Before the
closure $hat(alpha)_"SC"$ is #fixed(nums.at("head_alpha_pre_cny_daily"), d: 3) with a standard error of
#fixed(nums.at("head_se_pre_cny_daily"), d: 3), not distinguishable from zero, where in dollars it is positive at the usual standard error, a reading that the checks at the end of this section qualify. After
the closure it is #fixed(nums.at("head_alpha_post_cny_daily"), d: 3) (#fixed(nums.at("head_se_post_cny_daily"), d: 3)). Since the adjustment before the closure is already indistinguishable from zero in yuan, there is no adjustment for the test to find lost. The
test does not reject, with $z = #num("head_z_cny_daily", digits: 2)$ and
$p = #num("head_p_cny_daily", digits: 2)$, and none of the #num("head_specs_cny_daily", digits: 0) daily or
#num("head_specs_cny_weekly", digits: 0) weekly specifications rejects. The half-lives are close in the two currencies,
#fixed(nums.at("head_half_life_pre_cny_daily"), d: 1) days before the closure and
#fixed(nums.at("head_half_life_post_cny_daily"), d: 1) after it. The two systems are not the same system in other
units, because the exchange rate moves over the window, and neither currency is taken to measure the adjustment better
(@sec-split).

The strong form of the law of one price, tested in dollars on each pair, bears little on the closure. In the headline
specification the pairs with Shanghai are rejected in both windows, daily after the closure at
$p = #num("lop_p_brent_shanghai_post_daily", digits: 3)$ with Brent and #num("lop_p_shanghai_wti_post_daily", digits: 3) with
WTI. Brent and WTI are rejected before the closure ($p = #num("lop_p_brent_wti_pre_daily", digits: 4)$) and not after it
($p = #num("lop_p_brent_wti_post_daily", digits: 2)$). Across the specifications of both frequencies Brent and WTI are
rejected in #num("lop_rejected_brent_wti_pre", digits: 0) of #num("lop_specs_pre", digits: 0) before the closure and
#num("lop_rejected_brent_wti_post", digits: 0) of #num("lop_specs_post", digits: 0) after it. Fewer rejections after the closure are expected from the shorter sample alone and are not read as a return to the law of one price. A rejection is a statement
about the vector and not about whether the pair is cointegrated (@sec-split).

Five checks, added after the headline was estimated (@sec-posthoc), each first reproduce it and then vary one thing.

*Residuals.* The headline specification is not the best specified of those searched. Its residuals for Shanghai before the war are
serially correlated (Ljung and Box, ten lags, $p = #num("review_lb_pre_headline", digits: 4)$). The pre-war standard
error is therefore the usual one at a specification that does not describe its own residuals, and all #num("review_resid_rejects", digits: 0)
daily specifications that reject have residuals of that kind. Of the #num("review_resid_clean", digits: 0) whose residuals
are white in both windows, #num("review_resid_clean_rejects", digits: 0) rejects. The highest order, with
#num("review_highest_order", digits: 0) lagged differences, gives $z = #fixed(nums.at("review_highest_z"), d: 3)$
($p = #fixed(nums.at("review_highest_p"), d: 3)$), at the margin.

*Standard errors.* White's standard errors, which allow the variance of the
shock to move with the regressors, are larger after the closure (#fixed(nums.at("review_se_post_white"), d: 3) against
#fixed(nums.at("head_se_post_daily"), d: 3)) and lower the headline statistic to #fixed(nums.at("review_z_white_headline"), d: 2).
They do not allow for serial correlation.

*Main contract.* Taking Shanghai from its most active contract instead of the nearest gives
$z = #fixed(nums.at("review_main_z"), d: 2)$ at the headline order.

*Split date.* Moving the split date by each of the shifts tried,
from #num("review_split_shift_min", digits: 0) to #num("review_split_shift_max", digits: 0) trading days (a negative number is earlier),
never rejects at the headline order ($z$ from #fixed(nums.at("review_split_z_min"), d: 2) to #fixed(nums.at("review_split_z_max"), d: 2)). Of the
#num("review_split_cells", digits: 0) cells over three orders, however, #num("review_split_rejects", digits: 0) reject, none of
them at the headline order.

*Roll days.* The roll days matter more. The series are unadjusted front-line levels, so each steps on the day a contract rolls. A dummy on every roll day, in the
estimation of the cointegrating vector and in the regression, does not make the test reject ($z = #fixed(nums.at("review_roll_a_z"), d: 2)$),
and nor does any other choice of roll days. The dummy does change what is compared, however. Shanghai's weight in the pre-war vector shrinks towards zero, from
#fixed(nums.at("review_roll_none_beta_pre"), d: 2) to #fixed(nums.at("review_roll_a_beta_pre"), d: 2), and its pre-war adjustment
from #fixed(nums.at("review_roll_none_alpha_pre"), d: 3) to #fixed(nums.at("review_roll_a_alpha_pre"), d: 3). The same number of
dummies on days that are not roll days leave it at #fixed(nums.at("review_placebo_alpha_pre"), d: 3), with a 90 per cent range of
#fixed(nums.at("review_placebo_alpha_pre_p05"), d: 3) to #fixed(nums.at("review_placebo_alpha_pre_p95"), d: 3), and none of
#num("review_placebo_draws", digits: 0) draws is as low. With each window's vector held at its headline value the dummies leave the pre-war
adjustment at #fixed(nums.at("review_roll_held_alpha_pre"), d: 3). The adjustment coefficient is a sum over rows divided
by another sum. The roll days make up #share-pct("review_share_rows_any") per cent of the rows and contribute
#share-pct("review_share_num_any") per cent of the first sum, about their share. Before the war, then, they do not drive the
regression: it is the vector that they shape. After the closure the dummies do move the regression itself: with each
window's vector held, the estimate
rises from #fixed(nums.at("review_roll_none_alpha_post"), d: 3) to #fixed(nums.at("review_roll_held_alpha_post"), d: 3) and the statistic falls
to #fixed(nums.at("review_roll_held_z"), d: 2), further from rejection. The adjustment before the war, from which the test looks for a fall, therefore rests on a vector that the roll days
help to determine, and it is not read as a property of the market that survives their removal.

None of this is read as fragmentation. A failure to detect a fall in a short sample is not evidence of one, and
fragmentation is not concluded unless the threshold test also finds no mean-reverting outer regime (@sec-band). The next
section shows how variable the estimate is before the war.

== The Adjustment Through Time <sec-rolling>

Estimated on a window that slides along the daily panel, the adjustment of Shanghai crude varies widely before the war,
and the estimate for the sample after the closure lies within that variation (@fig-alpha-rolling). Each window holds as
many days as that sample, #num("rolling_width", digits: 0), and the windows are laid back from the end of the sample
#num("rolling_step", digits: 0) days apart, so that consecutive windows share half their days. With the cointegrating vector
re-estimated in each window the coefficient runs from #fixed(nums.at("rolling_prewar_alpha_min")) to
#fixed(nums.at("rolling_prewar_alpha_max")) over the #num("rolling_prewar_windows", digits: 0) windows that end before the
closure, against #fixed(nums.at("head_alpha_pre_daily"), d: 3) on the whole of that period. The
#num("rolling_level_pct", digits: 0) per cent band from blocks lies wholly above zero in #num("rolling_prewar_positive", digits: 0)
of those windows. The window that is the sample after the closure gives #fixed(nums.at("rolling_last_alpha"), d: 3), with a band from
#fixed(nums.at("rolling_last_lo"), d: 3) to #fixed(nums.at("rolling_last_hi"), d: 3), and #num("rolling_prewar_below_last", digits: 0)
of the earlier windows have an estimate as low or lower. With the vector held at its value before the war, the coefficient
runs from #fixed(nums.at("rolling_prewar_alpha_min_fixed")) to #fixed(nums.at("rolling_prewar_alpha_max_fixed")) before the
closure. With the vector held, the last window gives #fixed(nums.at("rolling_last_alpha_fixed"), d: 3), with a band from
#fixed(nums.at("rolling_last_lo_fixed"), d: 3) to #fixed(nums.at("rolling_last_hi_fixed"), d: 3), and
#num("rolling_prewar_below_last_fixed", digits: 0) of the earlier windows are as low or lower.

#block(breakable: false)[#figure(
  image("figures/F05_alpha_rolling.svg", width: 95%),
  caption: [The adjustment of Shanghai crude, $hat(alpha)_"SC"$, estimated on a window of #num("rolling_width", digits: 0) days
    that slides along the daily panel in steps of #num("rolling_step", digits: 0) days, against the end of each window. In the
    upper panel the cointegrating vector is re-estimated in each window, in the lower it is held at its value before the war,
    and the two panels have their own vertical scales.
    The shaded band is the #num("rolling_level_pct", digits: 0) per cent studentised bootstrap interval from blocks of mean length
    #num("rolling_block", digits: 0), and the dotted lines are the interval from independent draws. A hollow marker is a window
    that straddles the closure, the square is the window after it, and a purple marker is a window that holds the day on
    which WTI settled below zero.],
) <fig-alpha-rolling>]

These are descriptions and not tests. The windows overlap, so the points are not independent, and each band is that of its
window alone, so the figure is not read for a trend. Of the #num("rolling_windows", digits: 0) windows,
#num("rolling_straddling", digits: 0) straddle the closure and mix the two periods, and the last is the only one wholly after
it, so the estimate after the closure is descriptive and rests on #num("rolling_width", digits: 0) days. The
#num("rolling_negative_day", digits: 0) windows that hold #longdate("wti_negative_settlement"), the day on which WTI settled
below zero, are marked. One relation is imposed in
every window, although the trace test before the war does not support it (@sec-prewar). The bands are the bootstrap's
because the standard error of each estimate is conditional on the vector. A window of this length cannot tell a fall in
adjustment from the variation that is there without one. The figure is therefore read beside the headline comparison of adjustment
before and after the closure (@sec-postbreak) and not in place of it.

== The Band of Inaction <sec-band>

The window before the war supports the pre-registered reading of the threshold model, but only weakly, and the band
it estimates cannot be read as a measured cost of arbitrage. Linearity is rejected at the 5 per cent level at every one of the #num("tar_daily_delays", digits: 0) delays of the daily headline cell and at every one of the #num("tar_weekly_delays", digits: 0) delays of the weekly one. Two bootstraps are run, one simulating the spread as
stationary and one as a random walk, and the larger of their $p$-values is at most
#num("tar_daily_p_sup_wald_max") and #num("tar_weekly_p_sup_wald_max"). At the headline delay both cells show the
signature of a partial unit root. The statistic on the slope inside the band, $t_1 = #num("tar_daily_t_in", digits: 2)$
daily and $#num("tar_weekly_t_in", digits: 2)$ weekly, does not reject a unit root (bootstrap
$p = #num("tar_daily_p_t_in", digits: 2)$ and $#num("tar_weekly_p_t_in", digits: 2)$). The statistic outside it,
$t_2 = #num("tar_daily_t_out", digits: 2)$ and $#num("tar_weekly_t_out", digits: 2)$, rejects it
($p = #num("tar_daily_p_t_out", digits: 3)$ and $#num("tar_weekly_p_t_out", digits: 3)$). How far that reading holds
depends on the delay: the outside slope rejects at #num("tar_daily_t_out_sig", digits: 0) of the
#num("tar_daily_delays", digits: 0) daily delays and #num("tar_weekly_t_out_sig", digits: 0) of the
#num("tar_weekly_delays", digits: 0) weekly ones.

At the headline delay, a delay of #num("tar_headline_m", digits: 0) observation, the estimated threshold is \$#num("tar_daily_lam", digits: 2) a barrel on daily data, which is
#num("tar_daily_lam_pct", digits: 2) per cent of the mean Brent price of \$#num("tar_mean_brent", digits: 1) in the
window, and \$#num("tar_weekly_lam", digits: 2) on weekly data. The band of inaction runs from minus to plus that
amount (@fig-band). The 90 per cent interval of the daily threshold is \$#num("tar_daily_lo", digits: 2) to
\$#num("tar_daily_hi", digits: 2) with independent draws and \$#num("tar_daily_lo_block", digits: 2) to
\$#num("tar_daily_hi_block", digits: 2) with blocks, and that of the weekly threshold \$#num("tar_weekly_lo", digits: 2)
to \$#num("tar_weekly_hi", digits: 2) and \$#num("tar_weekly_lo_block", digits: 2) to
\$#num("tar_weekly_hi_block", digits: 2). The daily interval from independent draws is narrow, but the estimate lies at the edge of the range the trimming allows and the interval from blocks is much wider, so its width is not a measure of precision.

#block(breakable: false)[#figure(
  image("figures/F06_threshold_prewar.svg", width: 95%),
  caption: [The pre-war spread of the daily and weekly headline cells (dollar prices, the day on which WTI settled
    below zero kept), with the band of inaction at every delay in the left panels, the headline delay in colour, and
    the estimated threshold against the delay in the right panels. A hollow marker is an estimate pinned at the
    trimming bound, an arrow marks a value beyond the axis, the dark bar is the 90 per cent interval from independent draws and the grey bar the interval from
    blocks, and a dotted bar is an interval that rests on too many dropped draws to be reliable.],
) <fig-band>]

Three features limit what the band can be taken to show. First, the estimate is often at the edge of the range that the
trimming allows. It is pinned at the bound at #num("tar_daily_bound_headline", digits: 0) of the
#num("tar_daily_delays", digits: 0) daily delays and #num("tar_weekly_bound_headline", digits: 0) of the
#num("tar_weekly_delays", digits: 0) weekly ones in the headline cells, and in #num("tar_bound_specs", digits: 0) of the
#num("tar_rows", digits: 0) specifications of all #num("tar_cells", digits: 0) cells. In those specifications the least-squares threshold is chosen by the
trimming rule and not by the data. Secondly, the threshold moves with the delay, from \$#num("tar_daily_lam_min", digits: 2)
to \$#num("tar_daily_lam_max", digits: 2) a barrel on daily data and from \$#num("tar_weekly_lam_min", digits: 2) to
\$#num("tar_weekly_lam_max", digits: 2) on weekly data. Thirdly, the model fitted to the weekly data at one delay is
unstable: #num("tar_weekly_dropped_max_pct", digits: 0) per cent of the independent draws and
#num("tar_weekly_dropped_block_max_pct", digits: 0) per cent of the blocked draws run away and are dropped, and the
interval at that delay is marked as not reliable. The unit-root step that precedes the threshold model does not settle the matter
either: the spread is ambiguous under the pre-registered unit-root rule in all #num("tar_ambiguous_cells", digits: 0)
cells, so in none is it clearly stationary.

The headline cell is one of four daily cells, and the bootstrap is also run on the other three. These are the cell that drops the
day on which WTI settled below zero, and the two that price Shanghai crude in yuan, with and without that day
(@tab-band-cells). At the headline delay the threshold runs from \$#num("tar_daily_usd_trimmed_lam", digits: 2) a barrel
with the day dropped to \$#num("tar_daily_cny_trimmed_lam", digits: 2) in yuan with the day dropped, against the headline
\$#num("tar_daily_lam", digits: 2). At none of the #num("tar_daily_delays", digits: 0) delays of any of the four cells is the interval marked as not
reliable. The intervals from independent draws of the dollar cell that drops the day and of the yuan cell that keeps it
lie wholly outside the headline interval. The yuan cell that drops the day has an interval, \$#num("tar_daily_cny_trimmed_lo", digits: 2)
to \$#fixed(nums.at("tar_daily_cny_trimmed_hi")), that contains the headline estimate. The interval therefore says how
well a threshold is determined within one specification. It does not say how far the threshold moves with the treatment
of that day and with the currency. The threshold before the war is better read as a range of dollars than as the
single value of the headline cell. The reading of a random walk inside the band does not survive dropping that
day in dollars: in the dollar cell without it the slope inside the band rejects a unit root
($p = #num("tar_daily_usd_trimmed_p_t_in", digits: 3)$), while both yuan cells keep the reading
($p = #num("tar_daily_cny_p_t_in", digits: 2)$ and $#num("tar_daily_cny_trimmed_p_t_in", digits: 2)$).

// T17, one row per cell and delay. Columns: 0 frequency, 1 calendar, 2 currency, 13 headline delay, 15 threshold,
// 47 and 48 the interval from independent draws, 50 and 51 the interval from blocks.
#let band = csv("tables/T17_tar_prewar.csv").slice(1)
#let band-cell(currency, kept) = band.find(r => (
  r.at(0) == "Daily" and r.at(2) == currency and r.at(13) == "true"
    and (r.at(1) == "Nulls preserved") == kept
))
#let span(r, lo, hi) = fixed(r.at(lo)) + " to " + fixed(r.at(hi))

#block(breakable: false)[#figure(
  text(size: 8pt, table(
    columns: 5,
    align: (left, left, right, right, right),
    table.header(
      repeat: true,
      [Shanghai priced in], [#longdate("wti_negative_settlement")], [Threshold (\$ a barrel)],
      [Interval, independent draws], [Interval, blocks],
    ),
    ..(("USD", true), ("USD", false), ("CNY", true), ("CNY", false)).map(c => {
      let r = band-cell(c.at(0), c.at(1))
      (
        if c.at(0) == "USD" [Dollars] else [Yuan],
        if c.at(1) [Kept] else [Dropped],
        fixed(r.at(15)),
        span(r, 47, 48),
        span(r, 50, 51),
      )
    }).flatten(),
    table.hline(),
  )),
  caption: [The band threshold of the daily pre-war spread at the headline delay in the four daily cells, in dollars per
    barrel of Brent whatever the currency of Shanghai crude, with its 90 per cent interval from
    independent draws and from blocks. The first row is the headline cell. Dropped means that the day on which WTI settled below zero is left out.],
) <tab-band-cells>]

The same model is estimated on the daily spread after the closure. The spread is the deviation of Brent from the relation
with Shanghai crude and WTI that is fitted on the days up to the end of the pre-war window and applied from
#longdate("break_date") onwards. The threshold after the closure is then in the same dollars per barrel as the one
before it, and the two can be compared. No weekly threshold is estimated after the closure: the window has
#num("tarpost_weekly_nobs", digits: 0) weeks, and the smaller outer regime holds between
#num("tarpost_weekly_outer_min", digits: 0) and #num("tarpost_weekly_outer_max", digits: 0) observations across the
delays, too few for a three-regime model.

In dollars the threshold at the headline delay is \$#num("tarpost_lam", digits: 2) a barrel after the closure,
#num("tarpost_lam_pct", digits: 2) per cent of the mean Brent price of \$#num("tarpost_mean_brent", digits: 1) in that
window, against \$#num("tarpost_lam_pre", digits: 2) before it, a ratio of #num("tarpost_ratio", digits: 2). It is higher
than the threshold before the war at all #num("tarpost_higher", digits: 0) delays. That reading is weakest at the headline
delay. The lower outer regime holds #num("tarpost_n_low", digits: 0) of the #num("tarpost_nobs", digits: 0) observations
and the upper one #num("tarpost_n_high", digits: 0), and #num("tarpost_dropped_pct", digits: 1) per cent of the
independent draws of the threshold run away and are dropped, so that the interval is marked as not reliable. The test of linearity rejects at the headline delay
(bootstrap $p = #num("tarpost_p_sup_wald", digits: 3)$), but across the delays it rejects at only
#band-post.at("USD-linear") of the #num("tarpost_delays", digits: 0), and its $p$-value reaches
#num("tarpost_p_sup_wald_max", digits: 2). Where it does not reject, a model with a band fits the window no
better than a linear one, and no threshold is identified there (@sec-threshold). The statistic on the slope
outside the band, $t_2 = #num("tarpost_t_out", digits: 2)$ (bootstrap $p = #fixed(nums.at("tarpost_p_t_out"))$), does not
reject a unit root there, and it rejects at only #num("tarpost_t_out_sig", digits: 0) of the
#num("tarpost_delays", digits: 0) delays. Nor does the slope inside the band
($p = #num("tarpost_p_t_in", digits: 2)$), so at the headline delay neither regime is shown to revert. This spread is the deviation from the pre-war relation. The spread
of the relation re-estimated after the closure (@tab-postbreak-model) is a different series, and its estimated half-life is
#fixed(nums.at("head_half_life_post_daily"), d: 1) days, so the two findings do not contradict each other. Before
the war the same delay showed a unit root inside the band and reversion outside it. The spread from the pre-war relation is also more dispersed after the closure, with a standard deviation of
\$#num("tarpost_spread_sd", digits: 2) against \$#num("tarpost_prewar_spread_sd", digits: 2) before it and a mean of
\$#fixed(nums.at("tarpost_spread_mean")). Centring it on that mean leaves the threshold at
\$#num("tarpost_rc_lam", digits: 2) at the headline delay, so the shift in the mean is not what raises it. A higher
threshold on a more dispersed spread, however, is not by itself a higher cost of arbitrage.

// The dollar delays read on the standard applied to yuan (T32 headline arm, T33): a delay whose lower outer regime
// after the closure is no larger than the weekly regimes that were set aside, or whose slope outside the band is
// below minus one, is not counted. T32 columns: 0 arm, 3 currency, 13 delay, 25 slope outside, 43 its p, 44
// linearity p. T33 columns: 0 currency, 1 delay, 10 and 11 at the bound before and after, 12 lower regime after,
// 21 and 28 the claims.
#let strict = {
  let l32 = csv("tables/T32_tar_postbreak.csv").slice(1).filter(r => r.at(0) == "Pre-war relation, centred at zero" and r.at(3) == "USD")
  let c33 = csv("tables/T33_tar_comparison.csv").slice(1).filter(r => r.at(0) == "USD")
  let row(r) = l32.find(q => q.at(13) == r.at(1))
  let lin(r) = float(row(r).at(44)) < 0.05
  let thin(r) = int(r.at(12)) <= nums.at("tarpost_weekly_outer_max")
  let steep(r) = float(row(r).at(25)) < -1
  let weak(r) = thin(r) or steep(r)
  let bound(r) = r.at(10) == "true" or r.at(11) == "true"
  let weak-lin = c33.filter(r => r.at(21) == "true" and lin(r) and weak(r))
  assert(weak-lin.len() == 1 and weak-lin.all(r => thin(r) and steep(r) and bound(r)), message: "the weak dollar delay is no longer one, thin, steep and pinned")
  let cny = csv("tables/T33_tar_comparison.csv").slice(1).filter(r => r.at(0) == "CNY" and r.at(21) == "true")
  assert(cny.all(r => r.at(12) == str(nums.at("tarpost_cny_n_low"))), message: "a yuan claim no longer rests on the thin regime of the headline delay")
  let revert = l32.filter(r => float(r.at(43)) < 0.05)
  assert(revert.filter(r => float(r.at(25)) < -1).len() == 1, message: "the dollar delays that revert no longer include exactly one slope below minus one")
  (
    claim: str(c33.filter(r => r.at(21) == "true" and lin(r) and not weak(r)).len()),
    claim-block: str(c33.filter(r => r.at(28) == "true" and lin(r) and not weak(r)).len()),
    bound-pre: str(c33.filter(r => r.at(10) == "true").len()),
    bound-claim: str(c33.filter(r => r.at(21) == "true" and bound(r)).len()),
    revert: str(revert.filter(r => float(r.at(25)) >= -1).len()),
  )
}

The pre-registered rule says that the band has widened at a delay where the threshold after the closure is higher and the two
90 per cent intervals do not overlap. The thesis adds, when the band after the closure was estimated, that the claim is made
only where neither interval is marked as not reliable, the marker being the one set for the pre-war band (@tab-band-compare). In dollars the threshold is higher and the intervals from independent draws do not overlap at
#num("tarpost_widened", digits: 0) of the #num("tarpost_delays", digits: 0) delays, and the intervals from blocks at
#num("tarpost_widened_block", digits: 0). With both intervals reliable the claim stands at
#num("tarpost_claim", digits: 0) delays on independent draws and #num("tarpost_claim_block", digits: 0) on blocks.
At only #band-post.at("USD-claim") and #band-post.at("USD-claim-block") of those delays is linearity also rejected after
the closure. At the others the claim compares the threshold before the war with one that the window after the
closure does not identify. One of the delays where linearity is rejected is weaker still: after the closure its lower outer regime holds no more
observations than the weekly regimes that were set aside, its threshold is pinned at the trimming bound, and its
slope outside the band is below minus one. Leaving it out, as the yuan claims are left out below, the claim stands at
#strict.claim delays on independent draws and #strict.claim-block on blocks. Over all delays the estimate after the closure is
pinned at the trimming bound at #num("tarpost_bound_delays", digits: 0) delays and the one before it at
#strict.bound-pre, and #strict.bound-claim of the claims on independent draws involve such an estimate. Under the pre-registered rule alone the claim would stand at the headline
delay on independent draws, and the added condition is what removes it. It does
not stand at the headline delay on either: the interval after the closure is not reliable, and the intervals from blocks
overlap. The intervals before the war are narrow, and the threshold there moves with the specification by more than its
interval does, so the test favours finding a widening more than the precision of either band supports.

// T33, one row per currency and delay. Columns: 0 currency, 1 delay, 3 reliable, 4 and 5 the threshold before and
// after the closure, 15 and 16 the interval before and 17 and 18 after (independent draws), 22 to 25 the same from
// blocks, 21 the claim on independent draws, 28 the claim on blocks.
#let cmp = csv("tables/T33_tar_comparison.csv").slice(1)
#let yes(s) = if s == "true" [Yes] else [No]

#figure(
  placement: auto,
  text(size: 8pt, table(
    columns: 9,
    align: (left, right, right, right, right, right, left, left, left),
    table.header(
      repeat: true,
      [Shanghai priced in], [Delay], [Before], [Interval before], [After], [Interval after],
      [Reliable], [Claim, independent], [Claim, blocks],
    ),
    ..cmp.map(r => (
      if r.at(0) == "USD" [Dollars] else [Yuan],
      r.at(1),
      fixed(r.at(4)),
      [#span(r, 15, 16) \ (#span(r, 22, 23))],
      fixed(r.at(5)),
      [#span(r, 17, 18) \ (#span(r, 24, 25))],
      yes(r.at(3)),
      yes(r.at(21)),
      yes(r.at(28)),
    )).flatten(),
    table.hline(),
  )),
  caption: [The band threshold before and after #longdate("break_date") at every delay of the daily spread, in dollars per barrel of
    Brent, with the 90 per cent interval from independent draws and, beneath it in parentheses, from blocks. Reliable means that none of the four intervals of a row rests on more than
    #num("tar_unreliable_pct", digits: 0) per cent of dropped draws. A claim of widening needs a higher threshold after the
    closure, intervals that do not overlap and a reliable row, read on independent draws and on blocks.],
) <tab-band-compare>

In yuan the threshold at the headline delay is \$#num("tarpost_cny_lam_pre", digits: 2) before the closure and
\$#num("tarpost_cny_lam", digits: 2) after it, a ratio of #num("tarpost_cny_ratio", digits: 2) against
#num("tarpost_ratio", digits: 2) in dollars, and it is again higher at all #num("tarpost_cny_higher", digits: 0) delays.
The evidence of a widening is weaker. The intervals from independent draws do not overlap at
#num("tarpost_cny_widened", digits: 0) delays and those from blocks at #num("tarpost_cny_widened_block", digits: 0).
The claim stands at #num("tarpost_cny_claim", digits: 0) and #num("tarpost_cny_claim_block", digits: 0), of which
linearity is rejected at #band-post.at("CNY-claim") and #band-post.at("CNY-claim-block"). The interval
after the closure is marked as not reliable at #num("tarpost_cny_unreliable_delays", digits: 0) delays, and the estimate is
pinned at the trimming bound at #num("tarpost_cny_bound_delays", digits: 0) delays. At the headline delay the claim stands on
independent draws and not on blocks, but it rests on a lower outer regime that holds only
#num("tarpost_cny_n_low", digits: 0) of the #num("tarpost_cny_nobs", digits: 0) observations, as few as the outer regimes for which the weekly model
was set aside. The same holds at every other delay where the claim stands in yuan, so none of them is counted as
evidence of a widening. In yuan the standard deviation of the spread
rose from \$#num("tarpost_cny_prewar_spread_sd", digits: 2) to \$#num("tarpost_cny_spread_sd", digits: 2), less than in dollars, where it rose from
\$#num("tarpost_prewar_spread_sd", digits: 2) to \$#num("tarpost_spread_sd", digits: 2).

Whether the band widened therefore depends on the delay, on whether the intervals come from independent draws or from
blocks, and on the currency in which Shanghai crude is priced. The threshold is higher after the closure at every delay in
both currencies, and in dollars the intervals are apart at most delays on independent draws. Counted only where the
test of linearity shows a band at all, #band-post.at("USD-linear") of the #num("tarpost_delays", digits: 0), the claim
stands in dollars at #band-post.at("USD-claim") of them on independent draws and #band-post.at("USD-claim-block") on blocks,
and at #strict.claim and #strict.claim-block on the standard applied to yuan. In dollars it never stands at the headline
delay, and in yuan it rests on a thin regime. The thresholds describe how the spread behaved in
each window and do not give the cost of arbitrage in dollars. Because the spread is also more dispersed after the closure,
a higher threshold does not show that the cost of arbitrage rose. They are not read as a fragmentation of the market. In dollars the
slope outside the band rejects a unit root after the closure at #num("tarpost_t_out_sig", digits: 0) of the
#num("tarpost_delays", digits: 0) delays, though not at the headline delay. At one of them the slope is below minus one, as in yuan, so a gradually reverting
outer regime is found at #strict.revert delays and not at the headline delay. In yuan it rejects at #num("tarpost_cny_t_out_sig", digits: 0) delays, but the lower
outer regime is as thin at each of them as at the headline delay. Several of the slopes are also below minus one, so that
the fitted gap changes sign in each period, which is not a gradual reversion. The yuan estimates therefore cannot say
whether the outer regime reverts.

In short, the pre-war baseline is reproduced for dollar prices, with rank one in some specifications and not in
others. In the three-series dollar system, no difference between the earlier studies that the data here can test
makes Shanghai stop adjusting once the day of the negative WTI price is dealt with. On the bootstrap read
first, however, its adjustment is significant only in some daily cells, and the other series of the daily study are not
tested. The mean of the spread rose after the closure by an amount that is borderline against the noise. A fall in
Shanghai's adjustment after the closure is not detectable in this sample. The threshold of the band is higher after
the closure at every delay, but a band is identified after the closure at only some of them, and the claim that it
widened does not stand at the headline delay.
