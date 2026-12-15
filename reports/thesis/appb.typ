#import "template.typ": ph, phnote, phcite, phref, phfig, phtab, phcode, phs, num, longdate, cnt, nums

// Appendix B - robustness checks - S7, Fri 13 Nov
//
// No sweep stage was built and there is no T21 (decision log D-080): the appendix audits what exists.
// The checks on the break searches moved here from the Break Dates section of Chapter 6, to keep
// that section to its page budget.

= Robustness Checks <app-robustness>

== Checks on the Break Searches <sec-break-checks>

// A date kept as an ISO string, as a date.
#let iso(v) = {
  let p = v.split("-").map(int)
  datetime(year: p.at(0), month: p.at(1), day: p.at(2))
}
#let isolong(v) = iso(v).display("[day padding:none] [month repr:long] [year]")
// A distance in days from the closure, in words.
#let from-closure(d) = if d < 0 { str(-d) + " days before" } else if d == 0 { "on" } else { str(d) + " days after" }
// A share as a whole per cent, and a decimal to d places.
#let whole(s) = str(calc.round(float(s) * 100))
// A number rounded to `d` places and padded with zeros to show all of them.
#let fixed(s, d: 2) = {
  let parts = str(calc.round(float(s), digits: d)).split(".")
  let frac = if parts.len() > 1 { parts.at(1) } else { "" }
  parts.at(0) + "." + frac + "0" * (d - frac.len())
}
// T29, one row per cell and arm. Columns: 0 frequency, 1 calendar, 2 currency, 3 arm,
// 8 placebo share, 12 date of the nearest break, 13 its distance from the closure in days.
#let t29 = csv("tables/T29_closure_roll_adjusted.csv").slice(1)
#let t29-head(freq, arm) = t29.find(r => (
  r.at(0) == freq and r.at(1) == "Nulls preserved" and r.at(2) == "USD" and r.at(3) == arm
))

=== Calibration of the break search <sec-break-calibration>

#let cal = csv("tables/T27_closure_calibration.csv").slice(1)
// T27, one row per scenario. Columns: 0 frequency, 3 scenario, 9 share with a break near the
// closure in the chosen partition, 12 share of intervals holding the date, 14 breaks the
// criterion chose on average, 15 share with one in the best two-break partition.
#let cal-at(freq, scenario, col) = float(
  cal.find(r => r.at(0) == freq and r.at(3) == scenario).at(col),
)
#let cal-share(freq, scenario, col: 9) = fixed(cal-at(freq, scenario, col) * 100, d: 1)
#let cal-whole(freq, scenario, col: 9) = str(calc.round(cal-at(freq, scenario, col) * 100))
A break near the closure is evidence only to the extent that the search rarely puts
one there by chance, and that rate can be simulated (@tab-break-calibration). With
noise as it was before the war, the chosen partition has a break within
#num("cl_window_days") days of the closure in #cal-share("Daily", "no shift") per cent of
simulated daily series and #cal-share("Weekly", "no shift") per cent of weekly when
nothing moved, against #cal-whole("Daily", "shift") and #cal-whole("Weekly", "shift") per
cent when the mean moved as observed. With the noise as loud as the data show, those
false-alarm rates rise to #cal-share("Daily", "no shift, noisier") and
#cal-share("Weekly", "no shift, noisier") per cent (#cal-share("Daily", "no shift, noisier (total)")
and #cal-share("Weekly", "no shift, noisier (total)") with the noise scaled to the whole
spread). A break in the chosen partition is therefore #num("cl_lr_daily", digits: 0) and
#num("cl_lr_weekly", digits: 0) times as likely if the mean moved as if nothing moved and
the noise were unchanged, but only #num("cl_lr_noisy_daily", digits: 1) and
#num("cl_lr_noisy_weekly", digits: 1) times as likely against the noise as observed. With
that noise it does not by itself reject an unchanged mean, and the shift test, which needs
no search, carries the evidence. The criterion uses nearly all five breaks
(#fixed(cal-at("Daily", "no shift", 14), d: 1) on average daily), which makes its
partition the weaker statistic.

The best partition with two breaks separates the cases better. That partition, the order in which the
data bring the closure in, has a break near the closure in
#cal-share("Daily", "shift, noisier", col: 15) per cent of daily and
#cal-share("Weekly", "shift, noisier", col: 15) per cent of weekly series when the mean
moved, against #cal-share("Daily", "no shift, noisier", col: 15) and
#cal-share("Weekly", "no shift, noisier", col: 15) when it did not. The eight cells share
one sample, so they are not eight confirmations.

The interval of the break date is about right when the noise is as it was, and somewhat too narrow when it is
louder. Where the mean moved and the chosen partition has a break within #num("cl_window_days") days of the closure,
the 90 per cent interval of that break holds the true date in #cal-whole("Daily", "shift", col: 12) and
#cal-whole("Weekly", "shift", col: 12) per cent of those series, at a median distance of
#num("cl_error_daily", digits: 0) and #num("cl_error_weekly", digits: 0) days. With the noise louder, however, the shares are
#cal-whole("Daily", "shift, noisier", col: 12) and
#cal-whole("Weekly", "shift, noisier", col: 12) per cent. Counted over all series, including those with no break near the closure,
the shares are lower. The noise is gaussian, so
volatility clustering is not reproduced and the false-alarm rates are, if anything, too low.

#block(breakable: false)[#figure(
  text(size: 8pt, table(
    columns: 5,
    align: (left,) + (right,) * 4,
    table.header(
      repeat: true,
      [Scenario], [Chosen, daily], [Chosen, weekly], [Two breaks, daily], [Two breaks, weekly],
    ),
    ..(
      ("No shift", "no shift"),
      ("No shift, noise scaled to the pre-war residuals", "no shift, noisier"),
      ("No shift, noise scaled to the whole spread", "no shift, noisier (total)"),
      ("Shift as observed", "shift"),
      ("Shift, noise scaled to the pre-war residuals", "shift, noisier"),
      ("Shift, noise scaled to the whole spread", "shift, noisier (total)"),
    ).map(((label, s)) => (
      label, cal-share("Daily", s), cal-share("Weekly", s),
      cal-share("Daily", s, col: 15), cal-share("Weekly", s, col: 15),
    )).flatten(),
    table.hline(),
  )),
  caption: [The share of #cnt("cl_reps") simulated series in which the 5 per cent search
    places a break within #num("cl_window_days") days of the closure, in per cent, for the
    partition the criterion chose and for the best partition with two breaks. The series
    have the regimes of the pre-war spread and autoregressive noise fitted to it, with
    the mean after the closure left at the last regime's or set to the level the data show.],
) <tab-break-calibration>]

The shift test of the headline cell has counterparts in the other cells of currency and
calendar. Across the #num("cl_cells_daily") daily cells the simulated p-value is below 5 per
cent against the last 250 rows in #num("cl_sig_recent_daily") of them, and against all
pre-war rows in #num("cl_sig_all_daily"). Across the weekly cells the counts are #num("cl_sig_recent_weekly")
and #num("cl_sig_all_weekly").

=== Premises of the shift and of the search <sec-break-premises>

Two checks test what the searches take for granted (@sec-break-method). The pre-war
spread is stationary by the test of Phillips and Ouliaris in all
#num("cc_eg_cells") cells, which takes no lag. By the test of Engle and Granger it is in
#num("cc_eg_reject") of them when the lag is chosen by the Schwarz criterion but in only
#num("cc_eg_reject_aic") when the Akaike criterion chooses it, which picks much longer
lags. Neither test allows a break, and in this window the mean of the spread moves
several times. A rejection is therefore the stronger result, and the premise is supported and
not proved.

The Shanghai contract rolled on the closure date with a gap of
#num("cc_gap_closure_pct", digits: 1) per cent between the two contracts, and the
#num("cc_rolls_after") rolls after it compound to #num("cc_gap_after_pct", digits: 1) per
cent, all in the same direction. The unadjusted Shanghai level is therefore inflated after the
closure, and the spread lowered. With those gaps taken out the shift against all pre-war
rows is \$#num("cc_adj_shift_all_daily", digits: 2) daily and
\$#num("cc_adj_shift_all_weekly", digits: 2) weekly, where it was
\$#num("cc_unadj_shift_all_daily", digits: 2) and \$#num("cc_unadj_shift_all_weekly", digits: 2).
With the gaps taken out, against the last 250 rows (50 weeks) it is \$#num("cc_adj_shift_daily", digits: 2) and
\$#num("cc_adj_shift_weekly", digits: 2), where it was \$#num("cc_unadj_shift_daily", digits: 2)
and \$#num("cc_unadj_shift_weekly", digits: 2). The shift is therefore not a roll artefact of
the Shanghai leg, and the baseline still decides its size. The nearest break of the 5 per
cent search is still within #num("bc_near_days") days of the closure in
#num("cc_adj_bp_near_daily") of the #num("cl_cells_daily") daily cells and
#num("cc_adj_bp_near_weekly") of the #num("cl_cells_weekly") weekly cells, but its date
moves. In the daily headline cell it is on
#isolong(t29-head("Daily", "SC roll-adjusted").at(12)),
#from-closure(int(t29-head("Daily", "SC roll-adjusted").at(13))) the closure, where it was
#isolong(t29-head("Daily", "unadjusted").at(12)). In the weekly one it is on
#isolong(t29-head("Weekly", "SC roll-adjusted").at(12)), where it was
#isolong(t29-head("Weekly", "unadjusted").at(12)). The date of a break near the closure is
therefore not to be read closely. The series for Brent and WTI are spliced front-month series, and the gap
at one of their rolls cannot be told from the market's move on the day. They are therefore not
adjusted, and an artefact in either is not excluded.

== Sweeps of the Specification <sec-sweeps>

A reader can ask six things of the headline test: whether it depends on where the sample starts, on the date
of the break, on the cutoff, on the currency, on the frequency, and on how the gaps in the calendar are
filled. Three were varied in the course of the analysis: the date of the break, the currency and the
frequency. The calendar was treated in two ways in the estimates the headline rests on. The start of the sample and the cutoff were not varied,
and neither was the cap on forward-filling. @tab-sweeps gives what was done for each and where it is
reported, each result beside the headline and none in its place.

#figure(
  text(size: 9pt, table(
    columns: (auto, 1fr, auto),
    align: left,
    table.header([Dimension], [What the thesis varies], [Reported in]),
    [Sample start], [Not varied. The estimate is shown instead across windows as long as the sample after the
      closure, and across the windows of the replication], [@sec-rolling, @sec-reconciliation],
    [Break date], [Searched for with two tests, which were also run at the invasion of Ukraine in 2022; the
      split of the headline comparison moved earlier and later by trading days], [@sec-break-dates, @sec-postbreak, @sec-validation],
    [Cutoff], [Not varied], [@ch-conclusion],
    [Currency], [Prices of Shanghai in dollars and in yuan], [@sec-integration, @sec-postbreak],
    [Frequency], [Daily and weekly panels], [@sec-postbreak],
    [Calendar fill], [The adjustment coefficient of the early and replication samples on the calendar with
      Shanghai's gaps kept as nulls and on the padded weekdays of the replication; the headline comparison is run
      on the first only, with and without the day WTI settled below zero; the cap on forward-filling is not
      varied], [@sec-reconciliation, @sec-postbreak],
    table.hline(),
  )),
  caption: [The six dimensions along which the headline test, or the estimates it rests on, could be varied, what was done, and where it is
    reported.],
) <tab-sweeps>

The start of the sample, the cutoff and the cap on forward-filling were not varied. Each is a constant of the
configuration that every stage reads. A sweep would therefore rebuild every table for each value and keep the results apart from the published
ones, and the thesis has no module that does so. The cutoff is the most important of the three. The window after
the closure ends on #longdate("sample_end"), so a later cutoff would lengthen it, and what a longer window
would show is left to further work.
