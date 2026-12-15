#import "template.typ": ph, phnote, phcite, phref, phfig, phtab, phcode, phs, num, cnt, longdate, commas, nums

// Chapter 7 - target 8 pp (W7)
//
// All four sections are written. Every number is a key of numbers.json or a
// cell of a table CSV; none is typed.

// A number to `d` decimals with the zeros kept, from a number or from a CSV cell, minus sign included.
#let fixed(v, d: 3) = {
  let x = if type(v) == str { float(v) } else { v }
  let r = calc.round(x, digits: d)
  let parts = str(calc.abs(r)).split(".")
  let frac = if parts.len() > 1 { parts.at(1) } else { "" }
  (if r < 0 { "−" } else { "" }) + parts.at(0) + "." + frac + "0" * (d - frac.len())
}
// A key of numbers.json to `d` decimals, and a share in it as a percentage.
#let fx(key, d: 3) = fixed(nums.at(key), d: d)
#let pct(key, d: 0) = str(calc.round(100 * nums.at(key), digits: d))

// Operators of the equations of 7.2.
#let Cov = math.op("Cov")
#let Var = math.op("Var")

= Risk Application <ch-risk>

== The Hedging Problem and Data <sec-hedging>

@ch-intro asked how much cross-hedge basis risk rose for an Asian refiner hedging Gulf-linked
exposure with Brent futures (@sec-hypotheses). Its hypothesis, $H_3$, has two parts. The first is that HE, the proportional reduction in the variance of the exposure's returns that the
minimum-variance hedge achieves, fell after the closure. The second is that a VaR model
estimated on the pre-war sample fails Kupiec's test of unconditional coverage after it. The two parts
are tested separately, each against its own evidence, and neither is assumed in the choice of data and
measures below. The windows are those of the rest of the thesis: the pre-war window runs to
#longdate("prewar_end") and the post-break window starts on #longdate("break_date").

The exposure is Shanghai crude in dollars, the Gulf-linked Asian benchmark, which the research design
fixes as the proxy for the cost of crude to a Gulf-linked Asian refiner. The hedge instrument is Brent
futures, the headline of the question, with WTI futures beside it as a second instrument. Shanghai futures are not used as
the hedge, because their price is the exposure itself: the hedge would be perfect by construction and would say nothing
about the Atlantic contracts. Shengli crude,
whose spot price #cite(<di2021shanghai>, form: "prose") hedge, is not available from a free source. The
exposure here is therefore the Shanghai futures price, and the comparison with their effectiveness figures in
@sec-effectiveness is one of order of magnitude only.

A holder of barrels hedges by selling $h$ units of futures for each unit it holds. With $r^s$ the log
return of the exposure and $r^f$ that of the futures, the return on the hedged position is, as in
#cite(<ederington1979hedging>, form: "prose"),

$ r^h_t = r^s_t - h thin r^f_t. $ <eq-hedged>

A refiner has yet to buy the barrels it will use and is short the price: it hedges by buying $h$ units, and
its hedged return is the same series with its sign reversed. The ratio that minimises the variance of the
hedged return, and the effectiveness it achieves, are the same for the two, so one estimate serves both.
What differs is which tail is a loss. For a holder a loss is a price fall, the lower tail of $r^h$, and
for a refiner a price rise, its upper tail. Every measure of risk in this chapter is therefore read on
both tails, the refiner's first and the holder's beside it. The refiner's tail was added on 11 November 2026, when the first tables had measured the holder's tail only.
That was after the planned date of the analysis freeze, 8 November, from which no new analysis was to be run, and before the freeze was recorded. The refiner's tail reads the same
returns and the same pre-war estimates from the other side.

All returns are daily log returns between consecutive complete rows of the daily panel (@sec-panel), so
that both legs of a hedge span the same dates. Where Brent or WTI did not trade on a Shanghai trading day, its
price is carried forward for at most #num("fill_cap") days (@sec-panel) and kept. The hedge leg then has a return of
zero on that day and a return over two sessions on the next. Few returns are affected, and the effect on the
measured effectiveness is small. After
a Shanghai holiday the return spans the holiday for both legs. Each window is differenced within itself.
The return from the last pre-war day to the first post-break one, across the closure, therefore belongs
to neither window. It is a log return of #num("bt_closure_return", digits: 4) for Shanghai, a gain for a
holder and a loss for a refiner, and @sec-var takes it up again, with the roll of the Shanghai contract that the return contains.

A front-line return on a roll day is a step from one contract to the next and not a price move
(@sec-contract-mechanics). The step can be measured for Shanghai, for which the vendor's feed carries
every listed contract, but not for Brent or WTI, whose vendor publishes no per-contract history. The one
adjustment the three legs can share is to drop every row on which either leg rolled, and that is the
headline arm. A roll of the other Atlantic contract is not a roll of the hedge and is kept. The arm that
keeps every row is reported beside it as a sensitivity and never instead of it. The sensitivity is given in full for effectiveness
(@tab-change), and in words for the measures of risk, where @sec-var names the readings that change with it. Most Brent and WTI roll
dates are assumed from the expiry rule, and some of the detected ones are probably market moves (@app-roll-dates). A step on a day the
table does not record therefore stays in the data, and a market move taken for a roll is dropped. A log return into or out of a price at or below zero is undefined: the
#num("hedge_wti_pre_dropped_undefined") returns on either side of the day on which WTI settled below zero
are dropped in both arms. @tab-returns gives the returns each window keeps and the roll rows each arm
drops.

// T18, one row per hedge, arm and sample. Columns: 0 hedge, 1 arm, 2 sample, 6 returns kept, 7 roll rows
// dropped. The pre-war and post-break rows of each hedge and arm sit side by side.
#let t18 = csv("tables/T18_hedge_ratios.csv").slice(1)
#let t18-cell(hedge, arm, sample) = t18.find(r => r.at(0) == hedge and r.at(1) == arm and r.at(2) == sample)
// Column 16 of T18 is the variance of the unhedged return and column 17 that of the hedged one. `var-factor` is
// the variance after the closure over the one before the war; it guards the sentence below.
#let var-factor(hedge, col) = float(t18-cell(hedge, "roll days dropped", "Post-break").at(col)) / float(t18-cell(hedge, "roll days dropped", "Pre-war").at(col))

#block(breakable: false)[#figure(
  text(size: 9pt, table(
    columns: 6,
    align: (left, left) + (right,) * 4,
    table.header(
      [Hedge], [Arm], [Pre-war returns], [Rolls dropped], [Post-break returns], [Rolls dropped],
    ),
    ..("Brent", "WTI").map(hedge => (
      ("roll days dropped", [Roll days dropped]), ("unadjusted", [Unadjusted]),
    ).map(arm => {
      let pre = t18-cell(hedge, arm.at(0), "Pre-war")
      let post = t18-cell(hedge, arm.at(0), "Post-break")
      (hedge, arm.at(1), commas(pre.at(6)), pre.at(7), commas(post.at(6)), post.at(7))
    })).flatten(),
    table.hline(),
  )),
  caption: [Daily returns used for the hedge ratios and the risk measures, by hedge instrument and arm:
    the returns each window keeps and the roll rows dropped from it. The arm that drops roll days is the
    headline. The #num("hedge_wti_pre_dropped_undefined") undefined WTI returns around the negative settlement are
    dropped from both arms and are not counted as roll rows.],
) <tab-returns>]

The hedge ratio and its effectiveness, defined in @sec-risk-background, are estimated in
@sec-effectiveness, and the value at risk, the expected shortfall and the tests of coverage in
@sec-var. @sec-held turns the result into dollars per barrel.

== Hedge Ratios and Effectiveness <sec-effectiveness>

The ratio that minimises the variance of the hedged return $r^h$ of @eq-hedged is the slope of the
exposure's return on the hedge's,

$ h^* = Cov(r^s, r^f) / Var(r^f), $ <eq-ratio>

the least-squares coefficient of a regression of $r^s$ on $r^f$ with a constant
(#cite(<ederington1979hedging>, form: "prose")). The effectiveness of a ratio $h$ is the share of the
variance of the exposure's return that hedging removes,

$ "HE"(h) = 1 - Var(r^s - h thin r^f) / Var(r^s), $ <eq-he>

which at $h^*$ is the $R^2$ of that regression and is negative for a ratio that adds variance. The
standard error of the ratio is the least-squares one and assumes serially uncorrelated residuals, so
the inference of this chapter rests on the stationary bootstrap. It resamples the pairs of returns
together in blocks of mean length #num("hedge_block") and draws them #cnt("hedge_reps") times, and
every interval below is a #num("hedge_level_pct") per cent percentile interval of those draws. The interval of a
change between the two windows pairs each draw of one window with a draw of the other. The windows do not overlap
and are drawn independently, and the interval is the percentile interval of the differences.

Before the war the hedge removed very little. On #cnt("hedge_brent_pre_nobs") daily returns the ratio of
Shanghai on Brent is #fx("hedge_brent_pre_ratio") (standard error #fx("hedge_brent_pre_se"), interval
#fx("hedge_brent_pre_ratio_lo") to #fx("hedge_brent_pre_ratio_hi")) and its effectiveness is
#fx("hedge_brent_pre_he") (#fx("hedge_brent_pre_he_lo") to #fx("hedge_brent_pre_he_hi")): Brent futures
removed #pct("hedge_brent_pre_he", d: 1) per cent of the variance of Shanghai's daily return. WTI is
weaker still, with a ratio of #fx("hedge_wti_pre_ratio") and an effectiveness of
#fx("hedge_wti_pre_he") (#fx("hedge_wti_pre_he_lo") to #fx("hedge_wti_pre_he_hi")) on
#cnt("hedge_wti_pre_nobs") returns (@tab-ratios).

After the closure the ratio of Brent is #fx("hedge_brent_post_ratio") (standard error
#fx("hedge_brent_post_se"), interval #fx("hedge_brent_post_ratio_lo") to
#fx("hedge_brent_post_ratio_hi")) on #cnt("hedge_brent_post_nobs") returns, and its effectiveness is
#fx("hedge_brent_post_he") (#fx("hedge_brent_post_he_lo") to #fx("hedge_brent_post_he_hi")). For WTI
they are #fx("hedge_wti_post_ratio") and #fx("hedge_wti_post_he") (#fx("hedge_wti_post_he_lo") to
#fx("hedge_wti_post_he_hi")) on #cnt("hedge_wti_post_nobs") returns. The ratios are higher than before
the war, but the intervals overlap, so the rise of the ratio is an estimate and not a test.

#block(breakable: false)[#figure(
  text(size: 9pt, table(
    columns: 7,
    align: (left, left) + (right,) * 5,
    table.header(
      [Hedge], [Window], [Returns], [Ratio (s.e.)], [Interval], [HE], [Interval],
    ),
    ..t18.filter(r => r.at(1) == "roll days dropped" and (r.at(2) == "Pre-war" or r.at(2) == "Post-break"))
      .map(r => (
        r.at(0), r.at(2), commas(r.at(6)), fixed(r.at(9)) + " (" + fixed(r.at(10)) + ")",
        fixed(r.at(11)) + " to " + fixed(r.at(12)), fixed(r.at(13)),
        fixed(r.at(14)) + " to " + fixed(r.at(15)),
      )).flatten(),
    table.hline(),
  )),
  caption: [The minimum-variance hedge ratio of Shanghai on each hedge instrument and its effectiveness, before the war and after the closure, with every row on which either leg rolled dropped.
    The standard error is the least-squares one; the intervals are #num("hedge_level_pct") per cent
    percentile intervals from the stationary bootstrap.],
) <tab-ratios>]

The first part of $H_3$ asks whether effectiveness fell. The fall is the pre-war value less the
post-break one, so a fall is positive. For Brent it is #fx("hedge_brent_he_diff") (interval
#fx("hedge_brent_he_diff_lo") to #fx("hedge_brent_he_diff_hi")), and #pct("hedge_brent_he_diff_share_le0")
per cent of the bootstrap draws show no fall. For WTI it is #fx("hedge_wti_he_diff") (interval
#fx("hedge_wti_he_diff_lo") to #fx("hedge_wti_he_diff_hi")), with #pct("hedge_wti_he_diff_share_le0") per
cent of the draws showing no fall. The interval of Brent holds zero, and that of WTI lies wholly below
it, on the side of a rise. With every row kept, the intervals of both hedges hold zero (@tab-change).
No fall in effectiveness after the closure is therefore detected, and the first part of $H_3$ is not supported.
Neither interval is read for more. An effectiveness estimated on a window as short as the one after the closure,
#cnt("hedge_brent_post_nobs") returns, is biased upward by about one over its number of returns. That bias is as large as
the distance of WTI's interval from zero, so the rise for WTI is not read as a result, and it does not survive
keeping the roll rows either. For the same reason the upper end of Brent's interval is not read as a bound on a fall. The data show no hedge made less effective by the closure, only one that was weak before it and not weaker after it.

#{
  for hedge in ("Brent", "WTI") {
    let n-post = nums.at("hedge_wti_post_nobs")
    assert(1 / (n-post - 1) > -nums.at("hedge_wti_he_diff_hi"), message: "the small-sample bias no longer covers WTI's rise")
    assert(calc.abs(var-factor(hedge, 16) - var-factor(hedge, 17)) < 0.5 and var-factor(hedge, 17) > 2.5 and var-factor(hedge, 17) < 3.5, message: "the hedged variance no longer rose with the unhedged one")
  }
}

Effectiveness is a share, and a share can hold while the risk it is a share of changes. The variance of the hedged
return, the basis risk that @ch-intro asks about, rose for Shanghai on Brent from #fixed(t18-cell("Brent", "roll days dropped", "Pre-war").at(17), d: 6) before the war to #fixed(t18-cell("Brent", "roll days dropped", "Post-break").at(17), d: 6) after the closure, about threefold. That of the unhedged return rose by almost the same factor, from #fixed(t18-cell("Brent", "roll days dropped", "Pre-war").at(16), d: 6) to #fixed(t18-cell("Brent", "roll days dropped", "Post-break").at(16), d: 6). For WTI the hedged variance rose from #fixed(t18-cell("WTI", "roll days dropped", "Pre-war").at(17), d: 6) to #fixed(t18-cell("WTI", "roll days dropped", "Post-break").at(17), d: 6), and the unhedged from #fixed(t18-cell("WTI", "roll days dropped", "Pre-war").at(16), d: 6) to #fixed(t18-cell("WTI", "roll days dropped", "Post-break").at(16), d: 6). The hedge removed a similar small share of a risk that had grown, so what it left a refiner exposed to rose about as much as the exposure did. These are point values: the intervals of this section are for ratios and effectiveness and not for variances.

#block(breakable: false)[#figure(
  text(size: 9pt, table(
    columns: 8,
    align: (left, left) + (right,) * 6,
    table.header(
      [Hedge], [Arm], [HE before], [HE after], [HE, pre-war ratio], [Fall], [Interval], [No fall (%)],
    ),
    ..t18.filter(r => r.at(2) == "Post-break").map(r => {
      let pre = t18-cell(r.at(0), r.at(1), "Pre-war")
      (
        r.at(0), if r.at(1) == "unadjusted" { [Unadjusted] } else { [Roll days dropped] },
        fixed(pre.at(13)), fixed(r.at(13)), fixed(r.at(21)), fixed(r.at(22)),
        fixed(r.at(23)) + " to " + fixed(r.at(24)),
        str(calc.round(100 * float(r.at(25)), digits: 0)),
      )
    }).flatten(),
    table.hline(),
  )),
  caption: [The change in HE from the pre-war window to the window after the closure.
    HE, pre-war ratio is the effectiveness after the closure of the hedge ratio estimated before it. A fall is
    positive, and the interval is that of the fall. No fall is the share of the bootstrap draws of the
    pre-war value less the post-break value that are zero or below.],
) <tab-change>]

A refiner fixes its ratio before the war and carries it into the closure. Applied to the returns after
the closure, the pre-war ratio of Brent removes #fx("hedge_brent_post_he_prewar_ratio") of the variance
and that of WTI #fx("hedge_wti_post_he_prewar_ratio"), against #fx("hedge_brent_pre_he") and
#fx("hedge_wti_pre_he") in the window in which they were estimated. Out of sample the ratio did not go
stale. Keeping the roll rows moves each of these numbers a little and does not change that reading. It does change the reading of the fall in effectiveness for WTI, as noted above (@tab-change).

@fig-ratio shows how far the ratio moves. In windows as long as the sample after the closure
(#cnt("hedge_window") trading days, #cnt("hedge_rolling_windows") windows) the ratio of Brent runs from
#fx("hedge_brent_rolling_ratio_min") to #fx("hedge_brent_rolling_ratio_max"). The estimate after the
closure lies inside that range, so it is not read as a break. The range is taken over every window, the one after the closure included, and its upper end comes from a window wholly before the war. In windows of 52 weeks the last gives
#fx("hedge_brent_year_last_ratio") for Brent and #fx("hedge_wti_year_last_ratio") for WTI. A window of
52 weeks is longer than the sample after the closure, so none lies wholly after it and the last two
straddle it. The windows overlap by half and each band is that of its own window, so the figure is a
description and not a test.

#cite(<di2021shanghai>, form: "prose") report pre-war effectiveness of #fx("hedge_di_he_brent") for Brent
futures, #fx("hedge_di_he_wti") for WTI futures and #fx("hedge_di_he_sc") for the Shanghai contract as
hedges of Shengli spot. The effectiveness here is lower, #fx("hedge_brent_pre_he") for Brent. The two are
not comparable beyond their size: their exposure is Shengli spot and not the Shanghai futures price, and
their ratio is a dynamic one from a multivariate GARCH model and not a least-squares one for a window.
The comparison is of order of magnitude only.

Two things follow for the rest of the chapter. The hedge never removed much of the variance of Shanghai's
returns, before the war or after it, and no fall was detected after it. The risk a refiner carried through the closure was therefore the risk of the exposure itself, which is the subject of @sec-var. The daily measure may understate what the hedge does, because Shanghai and the Atlantic futures close at different times of day and news can reach one a day after the other. That is a caveat on the measure. No cause is diagnosed here for the low effectiveness in either window, or for any change in it.

#block(breakable: false)[#figure(
  image("figures/F07_hedge_ratio_rolling.svg", width: 90%),
  caption: [The rolling hedge ratio of Shanghai on Brent futures (upper row) and WTI futures (lower
    row) against the end of the window, in windows as long as the sample after the closure (left) and
    of 52 weeks (right). The solid line drops the roll days and the dashed line keeps them; the band is
    the #num("hedge_level_pct") per cent bootstrap interval of the first, in blocks of mean length
    #num("hedge_block"). A hollow marker is a window that straddles the closure, the square is the
    window after it, and the dotted line is the closure.],
) <fig-ratio>]

== VaR/ES and Coverage Tests <sec-var>

// T19 and T20 of the headline arm, read by column name. `bt` and `vk` build the key of a number of T20 and
// of T19 from its parts; `side` is "rise" for the refiner's tail and anything else for the holder's.
#let t19 = csv("tables/T19_var_es.csv", row-type: dictionary).filter(r => r.arm == "roll days dropped")
#let t20 = csv("tables/T20_backtest.csv", row-type: dictionary).filter(r => r.arm == "roll days dropped")
#let c19(hedge, sample, side, position, level) = t19.find(r => (
  r.hedge == hedge and r.sample == sample and r.side == side and r.position == position
    and r.level == str(level)
))
#let rise(side) = if side == "rise" { "_rise" } else { "" }
// The cells of a tail in T20 (the headline arm, as in the table) and those in which the return across the
// closure would be a hit.
#let cells(side) = t20.filter(r => r.side == side).len()
#let beyond(side) = t20.filter(r => r.side == side and lower(r.closure_beyond) == "true").len()
#let bt(h, p, lv, side, what) = "bt_" + h + "_" + p + "_" + str(lv) + rise(side) + "_" + what
#let vk(h, w, p, lv, side, what) = "var_" + h + "_" + w + "_" + p + "_" + str(lv) + rise(side) + "_" + what
// A p-value to three decimals, or "below 0.001".
#let pv(key) = {
  let v = nums.at(key)
  if v < 0.001 { [$p < 0.001$] } else { [$p = #fixed(v)$] }
}
// A value and its interval from a key, in dollars per barrel.
#let usd(key) = fx(key, d: 2)
#let usd-ci(key) = [#fx(key, d: 2) (#fx(key + "_lo", d: 2) to #fx(key + "_hi", d: 2))]
// The fewest and the most hits among the four cells of a tail at a level.
#let span(side, lv) = {
  let hs = ("brent", "wti").map(h => ("unhedged", "hedged").map(p => nums.at(bt(h, p, lv, side, "hits")))).flatten()
  (calc.min(..hs), calc.max(..hs))
}

// The roll step of the Shanghai contract on the first day after the closure (T02), and the return across the
// closure of the exposure without it. The step is a price gap of the contract; the removal is approximate.
#let roll-gap = float(csv("tables/T02_roll_dates.csv", row-type: dictionary).find(r => r.series == "SC" and r.roll_date == nums.at("break_date")).roll_gap_pct)
#let closure-net = float(t20.find(r => r.hedge == "Brent" and r.side == "price rise" and r.position == "unhedged" and r.level == "95").closure_return) - calc.ln(1 + roll-gap / 100)

// The sentences below state what the tables show. Each claim that a table could overturn is asserted here,
// so a rebuild on changed results stops and the sentence is rewritten, not left standing.
#{
  let rows(side, lv) = t20.filter(r => r.side == side and r.level == str(lv))
  let below(rs, col, x) = rs.all(r => float(r.at(col)) < x)
  assert(below(rows("price fall", 95), "kupiec_p", 0.001), message: "holder 95: Kupiec no longer rejects everywhere")
  assert(below(rows("price rise", 95) + rows("price rise", 99), "kupiec_p", 0.00001), message: "refiner: a Kupiec p is not below 0.00001")
  assert(below(rows("price rise", 95) + rows("price rise", 99), "binom_p", 0.00001), message: "refiner: an exact p is not below 0.00001")
  assert(rows("price fall", 95).all(r => float(r.ind_p) > 0.05) and rows("price fall", 99).all(r => float(r.ind_p) > 0.05), message: "holder: independence rejects")
  let indep = t20.filter(r => float(r.ind_p) < 0.01)
  assert(indep.len() == 2 and indep.all(r => r.hedge == "WTI" and r.level == "95" and r.side == "price rise"), message: "independence rejection moved")
  for hedge in ("Brent", "WTI") {
    for side in ("price fall", "price rise") {
      for lv in (95, 99) {
        let hs = ("hedged", "unhedged").map(p => int(t20.find(r => r.hedge == hedge and r.side == side and r.position == p and r.level == str(lv)).hits))
        assert(calc.abs(hs.at(0) - hs.at(1)) <= 1, message: "hedging moves a hit count by more than one")
      }
    }
  }
  let brent99 = rows("price fall", 99).find(r => r.hedge == "Brent" and r.position == "unhedged")
  assert(float(brent99.kupiec_p) > 0.05 and float(brent99.binom_p) < 0.05, message: "Kupiec and the exact test no longer disagree on Brent at 99")
  assert(cells("price rise") == cells("price fall") and beyond("price rise") == cells("price rise") and beyond("price fall") == 0, message: "the closure return is no longer a hit in every refiner cell and no holder cell")
  assert(float(brent99.hits) > float(brent99.expected) and float(brent99.kupiec_p) / 2 < 0.05, message: "the one-sided Kupiec no longer rejects for Brent at 99")
  let wti99 = rows("price fall", 99).find(r => r.hedge == "WTI" and r.position == "unhedged")
  assert(float(wti99.kupiec_p) > 0.05 and float(wti99.binom_p) > 0.05, message: "WTI at 99 now rejects for the holder")
  assert(span("rise", 99).at(0) > 2 * span("fall", 99).at(1), message: "the two tails are no longer clearly apart at 99")
  assert(span("rise", 95).at(0) > span("fall", 95).at(1), message: "the refiner's 95 per cent counts are no longer above the holder's")
  // The arm that keeps every row: the three readings that the text says change with it.
  let ind-kept = bt("brent", "unhedged", 95, "rise", "ind_p") + "_unadj"
  let binom-kept = bt("brent", "unhedged", 99, "fall", "binom_p") + "_unadj"
  assert(nums.at(ind-kept) < 0.01, message: "Brent independence with every row kept no longer rejects at 1 per cent")
  assert(nums.at(binom-kept) > 0.05, message: "the holder's exact test at 99 on Brent rejects with every row kept")
  let kup-kept = bt("brent", "unhedged", 99, "fall", "kupiec_p") + "_unadj"
  let kup = nums.at(kup-kept)
  assert(kup > 2 * 0.05, message: "the one-sided Kupiec at 99 on Brent rejects with every row kept")
  let wti-ind-kept = bt("wti", "hedged", 95, "rise", "ind_p") + "_unadj"
  assert(nums.at(wti-ind-kept) > 0.01, message: "WTI hedged independence rejects at 1 per cent with every row kept")
  assert(span("rise", 95).at(1) < 2 * span("fall", 95).at(0), message: "at 95 the refiner's counts are no longer less than twice the holder's")
  let es-key(w) = vk("brent", w, "unhedged", 95, "rise", "es_usd") + "_unadj"
  let es-kept(w) = nums.at(es-key(w))
  assert(es-kept("pre") / es-kept("post") > 0.55, message: "with every row kept the pre-war buffer no longer covers more than half")
  let hold-lo-kept = bt("brent", "unhedged", 95, "fall", "es_extra_usd_lo") + "_unadj"
  assert(nums.at(hold-lo-kept) > 0.1, message: "with every row kept the holder's extra no longer clearly excludes zero")
  let all19 = csv("tables/T19_var_es.csv", row-type: dictionary)
  let es(h, s) = all19.find(r => r.hedge == h and r.arm == "unadjusted" and r.sample == s and r.side == "price rise" and r.position == "unhedged" and r.level == "95")
  assert(("Brent", "WTI").all(h => float(es(h, "Pre-war").es_usd_hi) >= float(es(h, "Post-break").es_usd_lo)), message: "the refiner's ES intervals no longer overlap with every row kept")
  for h in ("Brent", "WTI") {
    let r95 = t20.find(r => r.hedge == h and r.side == "price rise" and r.position == "unhedged" and r.level == "95")
    let r99 = t20.find(r => r.hedge == h and r.side == "price rise" and r.position == "unhedged" and r.level == "99")
    assert(closure-net > float(r95.var_pre) and closure-net < float(r99.var_pre), message: "the closure return without the roll step no longer sits between the 95 and 99 VaR")
  }
  for r in t19.filter(r => r.sample == "Post-break" and r.level == "95") {
    let pre = c19(r.hedge, "Pre-war", r.side, r.position, 95)
    assert((float(pre.es_usd_hi) < float(r.es_usd_lo)) == (r.side == "price rise"), message: "the ES intervals no longer separate only for the refiner")
  }
  for r in t19.filter(r => r.position == "unhedged") {
    let h = t19.find(x => x.hedge == r.hedge and x.sample == r.sample and x.side == r.side and x.level == r.level and x.position == "hedged")
    for m in ("var_usd", "es_usd") {
      assert(float(r.at(m + "_lo")) <= float(h.at(m + "_hi")) and float(h.at(m + "_lo")) <= float(r.at(m + "_hi")), message: "a hedged interval no longer overlaps the unhedged one")
    }
  }
  for hedge in ("Brent", "WTI") {
    for side in ("price fall", "price rise") {
      let pre = c19(hedge, "Pre-war", side, "unhedged", 95)
      let post = c19(hedge, "Post-break", side, "unhedged", 95)
      assert(float(pre.var_usd_hi) < float(post.var_usd_lo), message: "the 95 VaR intervals before and after overlap")
    }
  }
}

The VaR of a position at the confidence level $c$ is the loss that it exceeds on a share #box[$1 - c$] of days. Its ES is the mean loss on the days on which that loss is exceeded, the
coherent alternative of #cite(<artzner1999coherent>, form: "prose"). Both are estimated from the daily
returns of @sec-hedging as the empirical quantile and the mean of the returns beyond it, at 95 and 99 per
cent. The positions are the unhedged exposure and the hedged one, which carries the pre-war ratio of
@sec-effectiveness, fixed before the war and held through the closure, so that it is the hedge a refiner
would have kept. A loss is read on both tails, as in @sec-hedging: the price rise, a refiner's loss,
first, and the price fall, a holder's, beside it. A loss in returns becomes dollars per barrel through
one price, the last one before the war, #num("var_ref_price", digits: 2) dollars per barrel, so that a
loss before the war and one after it share a unit. That price is a scale and not a forecast, and a loss
in returns is not an exact dollar loss for a move as large as the closure. The price was higher after the closure than this reference on most days, and much higher on average, so the dollar figures after it mostly understate the loss in dollars of a given return. Every VaR and ES carries a
#num("var_level_pct") per cent percentile interval from the stationary bootstrap of
#cite(<politis1994stationary>, form: "prose"), which resamples the returns in blocks of mean length #num("var_block") and is drawn #cnt("var_reps") times. Two estimates are called different when their intervals do not overlap, and the difference between two is called established when its own interval excludes zero, which is the sharper reading.

The risk of the exposure rose. For a refiner the unhedged 95 per cent VaR on the sample of Brent is
#usd-ci(vk("brent", "pre", "unhedged", 95, "rise", "var_usd")) dollars per barrel before the war, on
#cnt("hedge_brent_pre_nobs") returns, and #usd-ci(vk("brent", "post", "unhedged", 95, "rise", "var_usd"))
after the closure, on #cnt("hedge_brent_post_nobs"). For a holder it is
#usd-ci(vk("brent", "pre", "unhedged", 95, "fall", "var_usd")) before and
#usd-ci(vk("brent", "post", "unhedged", 95, "fall", "var_usd")) after. For both instruments and on both
tails the interval after the closure lies wholly above the one before it (@tab-var). The expected
shortfall rises as well, but its two intervals separate only for the refiner, and only with the roll rows dropped. At 99 per cent the window
after the closure holds #c19("Brent", "Post-break", "price rise", "unhedged", 99).tail returns beyond its quantile, so the 99 per cent figures are not read here. Hedging changes none of
this: in every cell of @tab-var, for both measures and both tails, the hedged interval overlaps the
unhedged one, and the same holds at 99 per cent, which the table does not show, as the low effectiveness of @sec-effectiveness leads one to expect.

#block(breakable: false)[#figure(
  text(size: 8.5pt, table(
    columns: 7,
    align: (left, left, left) + (right,) * 4,
    table.header(
      [Hedge], [Tail], [Position], [VaR before], [VaR after], [ES before], [ES after],
    ),
    ..("Brent", "WTI").map(hedge => (
      ("price rise", [Price rise]), ("price fall", [Price fall]),
    ).map(side => ("unhedged", "hedged").map(position => {
      let pre = c19(hedge, "Pre-war", side.at(0), position, 95)
      let post = c19(hedge, "Post-break", side.at(0), position, 95)
      let cell(r, m) = [#fixed(r.at(m + "_usd"), d: 2) \ (#fixed(r.at(m + "_usd_lo"), d: 2) to #fixed(r.at(m + "_usd_hi"), d: 2))]
      (
        hedge, side.at(1), if position == "hedged" [Hedged] else [Unhedged],
        cell(pre, "var"), cell(post, "var"), cell(pre, "es"), cell(post, "es"),
      )
    }))).flatten(),
    table.hline(),
  )),
  caption: [The 95 per cent VaR and ES of Shanghai crude, in dollars
    per barrel, before the war and after the closure, with the #num("var_level_pct") per cent bootstrap
    interval beneath each. The tail is the one in which a loss occurs: a price rise for a refiner, a
    price fall for a holder. The hedged position carries the pre-war ratio. Every row on which either leg
    rolled is dropped.],
) <tab-var>]

Whether the pre-war model was right after the closure is a question of coverage. The VaR estimated on
the pre-war window is held fixed and set against each return after it. A hit is a loss strictly
beyond the VaR of its tail: a return below minus the VaR for a holder, and above it for a refiner. The return across the closure, from #longdate("prewar_end") to
#longdate("break_date"), belongs to neither window and is not scored. If the model were right, hits would
arrive with probability #box[$1 - c$] and independently of one another. The likelihood-ratio test of
#cite(<kupiec1995techniques>, form: "prose") checks the first of these and that of
#cite(<christoffersen1998evaluating>, form: "prose") the second, and the two combine into a test of
conditional coverage. The first is the test that the second part of $H_3$ names. The windows are short:
after the closure they hold #cnt("hedge_brent_post_nobs") returns for Brent and
#cnt("hedge_wti_post_nobs") for WTI. At 99 per cent only #num(bt("brent", "unhedged", 99, "fall", "expected"))
hits are then expected, too few for the chi-squared approximation behind Kupiec's statistic to be trusted. The exact binomial probability of at least as many hits is therefore reported beside it. Kupiec's test is two-sided, since it rejects too few hits as well as too many, while the exact probability is one-sided. Where hits exceed those expected, the two are not like for like: the one-sided Kupiec probability is then half the two-sided one. A cell counts as a rejection when its probability is below 5 per cent. No level was fixed in advance as the primary
one. This chapter reads the 95 per cent level first, because a correct model expects about #num(bt("brent", "unhedged", 95, "fall", "expected")) hits there and the tests have power, and the 99 per cent level, with about #num(bt("brent", "unhedged", 99, "fall", "expected")), is reported beside it. The cells are not independent replications: the two positions share their days, and the hits at 99 per cent are among those at 95 per cent.

On the holder's tail the pre-war VaR failed at 95 per cent. It was exceeded
#cnt(bt("brent", "unhedged", 95, "fall", "hits")) times on the sample of Brent and
#cnt(bt("wti", "unhedged", 95, "fall", "hits")) times on that of WTI, where
#num(bt("brent", "unhedged", 95, "fall", "expected")) and
#num(bt("wti", "unhedged", 95, "fall", "expected")) are expected. Kupiec's test rejects in every cell
($p < 0.001$, @tab-backtest). Independence is not rejected in any cell of the holder's tail at either
level, so the test finds no clustering from one day to the next, though with so few hits it has little power to
find it. At 99 per cent the evidence is thin. The #cnt(bt("brent", "unhedged", 99, "fall", "hits")) hits on Brent, against #num(bt("brent", "unhedged", 99, "fall", "expected")) expected, give #pv(bt("brent", "unhedged", 99, "fall", "kupiec_p")) on Kupiec's test, which does not reject at 5 per cent, and #pv(bt("brent", "unhedged", 99, "fall", "binom_p")) on the exact test, which does. The two are not like for like: the one-sided Kupiec probability, the one for an excess of hits, is half of the two-sided value and so is below 5 per cent, and it rejects. The #cnt(bt("wti", "unhedged", 99, "fall", "hits")) hits on WTI give #pv(bt("wti", "unhedged", 99, "fall", "kupiec_p")) and #pv(bt("wti", "unhedged", 99, "fall", "binom_p")), and neither rejects. At 99 per cent the holder's tail is therefore rejected for Brent on the one-sided reading and on the exact test but not on the two-sided Kupiec test, and not for WTI. The cell is borderline and is not read as a result.

On the refiner's tail the pre-war VaR failed more. At 95 per cent it was exceeded between
#span("rise", 95).at(0) and #span("rise", 95).at(1) times, where #num(bt("brent", "unhedged", 95, "rise", "expected"))
and #num(bt("wti", "unhedged", 95, "rise", "expected")) are expected, and at 99 per cent between
#span("rise", 99).at(0) and #span("rise", 99).at(1) times, where #num(bt("brent", "unhedged", 99, "rise", "expected"))
and #num(bt("wti", "unhedged", 99, "rise", "expected")) are. Every Kupiec probability of this tail is
below 0.00001 and the exact probabilities agree, so coverage is rejected at both levels, the 99 per cent
level included, at which Kupiec's test did not reject the holder's. Neither gap between the tails is tested, since both tails are scored on the same days. At 99 per cent the refiner's
counts are more than twice the holder's, and at 95 per cent they are higher, but by less. Independence is rejected at
1 per cent only for WTI at 95 per cent, hedged and unhedged alike (#pv(bt("wti", "unhedged", 95, "rise", "ind_p"))).
With the roll rows dropped, the test therefore does not show Brent's hits clustering from one day to the next, although
@fig-backtest shows them gathered in March and from July to September. Both tests have blind spots. Neither looks at how far a loss goes beyond the VaR, and the independence test sees only clustering from one day to the next, read on neighbouring rows of the kept sample, which skips the dropped roll days. The return across the closure, a log return of
#num("bt_closure_return", digits: 4) for the exposure, is not scored. Set against the pre-war VaR, however, it is a hit in #beyond("price rise") of the #cells("price rise") cells of @tab-backtest for the refiner and in #beyond("price fall") of the #cells("price fall") for the holder: the closure was a loss for the buyer of crude and a gain for the holder of it. The return includes the roll of the Shanghai contract on #longdate("break_date"), a step of #fixed(roll-gap, d: 2) per cent that the splice introduces. Without the step the return of the exposure is smaller by that amount. It is then still beyond the 95 per cent VaR of the refiner's tail for both instruments and short of the 99 per cent VaR for both, so at 99 per cent the return across the closure is a hit only with the step.

With every row kept, the failures at 95 per cent on both tails and at 99 per cent on the refiner's tail are
the same. The readings near the line change, however, and each of the following is the reading with every row
kept. The refiner's expected shortfall intervals before and after the closure overlap. On the refiner's
95 per cent tail independence is rejected at 1 per cent for Brent unhedged
(#pv(bt("brent", "unhedged", 95, "rise", "ind_p") + "_unadj")) and no longer for WTI hedged
(#pv(bt("wti", "hedged", 95, "rise", "ind_p") + "_unadj")). On the holder's 99 per cent tail neither the exact test
(#pv(bt("brent", "unhedged", 99, "fall", "binom_p") + "_unadj")) nor the one-sided Kupiec test rejects for Brent, so
the borderline reading above does not survive. The hedged cells at that level, which are not read, move
across the line in both directions. In @sec-held the pre-war buffer covers more than half of the shortfall after
the closure, and the holder's extra excludes zero more clearly.

#block(breakable: false)[#figure(
  text(size: 8.5pt, table(
    columns: 10,
    align: (left, left, left, right) + (right,) * 6,
    table.header(
      [Hedge], [Tail], [Position], [Level], [Hits], [Expected], [Kupiec p], [Exact p], [Independence p],
      [Coverage p],
    ),
    ..("Brent", "WTI").map(hedge => (
      ("price rise", [Price rise]), ("price fall", [Price fall]),
    ).map(side => ("unhedged", "hedged").map(position => ("95", "99").map(level => {
      let r = t20.find(x => x.hedge == hedge and x.side == side.at(0) and x.position == position and x.level == level)
      let p(col) = if float(r.at(col)) < 0.001 { "< 0.001" } else { fixed(r.at(col)) }
      (
        hedge, side.at(1), if position == "hedged" [Hedged] else [Unhedged], level + "%", r.hits,
        fixed(r.expected, d: 2), p("kupiec_p"), p("binom_p"), p("ind_p"), p("cc_p"),
      )
    })))).flatten(),
    table.hline(),
  )),
  caption: [The coverage of the pre-war VaR on the returns after the closure, by hedge instrument, tail,
    position and level: the hits, the hits expected, and the probabilities of Kupiec's test of the hit
    rate, of the exact binomial test, of Christoffersen's test of independence and of conditional
    coverage. A probability below 0.001 is shown as such. The pre-war ratio is fixed before the war, and
    every row on which either leg rolled is dropped.],
) <tab-backtest>]

@fig-backtest shows the hits. The returns after the closure sit against the pre-war VaR of each tail, and
the refiner's hits are the returns above its lines, those of the holder the returns below theirs.

#figure(
  placement: auto,
  image("figures/F08_var_backtest.svg", width: 90%),
  caption: [The daily log returns of Shanghai crude after the closure, for Brent (upper row) and WTI
    (lower row) as the hedge instrument, unhedged (left) and hedged (right). The dashed lines are the
    pre-war 95 per cent VaR, the dotted lines the 99 per cent one: above zero for the refiner's tail and
    below it for the holder's. A coloured dot is a return beyond the 95 per cent line of its tail, blue
    for the refiner and red for the holder.],
) <fig-backtest>

These counts describe one window of #cnt("hedge_brent_post_nobs") returns in a single event, and they are
not independent draws, which is why the test of independence is read beside that of the hit rate. No cause is diagnosed here. A static forecast can fail in any period of stress, and this chapter does not show that the failure after the closure is peculiar to the closure, only that it followed it. The pre-war model is a static forecast that was never updated. The test therefore asks
whether a refiner who set limits before the war was protected during it, and not whether a model
re-estimated through the closure would have done better. The loss is that of the price of Shanghai crude
in dollars, a proxy for the cost of an Asian refiner's crude and not a book of positions. Read with
@sec-effectiveness, the two parts of $H_3$ part company. No fall in effectiveness was detected, so the first part is not supported. The pre-war VaR fails its test of coverage after the closure at 95 per cent on both tails
and for both instruments, and at 99 per cent on the refiner's tail, so the second part is supported there. For the holder at 99 per cent it is borderline on Brent and not shown on WTI, and the cells at 99 per cent are read as a check beside those at 95 per cent. A refiner carried a risk that the hedge did not
remove and the pre-war model did not cover.

== The Buffer Before and After the Closure <sec-held>

// As in 7.3, each claim a table could overturn is asserted, so a rebuild on changed results stops.
#{
  let rows(side, lv) = t20.filter(r => r.side == side and r.level == str(lv))
  assert((rows("price fall", 95) + rows("price rise", 95)).all(r => float(r.es_extra_usd_lo) > 0), message: "extra ES at 95 includes zero")
  assert((rows("price fall", 99) + rows("price rise", 99)).all(r => float(r.es_extra_usd_lo) < 0 and float(r.es_extra_usd_hi) > 0), message: "extra ES at 99 excludes zero")
  let cover = nums.at(vk("brent", "pre", "unhedged", 95, "rise", "es_usd")) / nums.at(vk("brent", "post", "unhedged", 95, "rise", "es_usd"))
  assert(cover > 0.45 and cover < 0.55, message: "the pre-war buffer is no longer about half of the post-closure shortfall")
  let un = nums.at(bt("brent", "unhedged", 95, "rise", "es_extra_usd"))
  let hd = nums.at(bt("brent", "hedged", 95, "rise", "es_extra_usd"))
  assert(nums.at(bt("brent", "unhedged", 95, "rise", "es_extra_usd_lo")) <= hd and hd <= nums.at(bt("brent", "unhedged", 95, "rise", "es_extra_usd_hi")), message: "the hedged extra ES leaves the unhedged interval")
  assert(un > hd and nums.at("hedge_brent_post_he") < 0.1, message: "hedging no longer helps only a little")
  assert(nums.at(bt("brent", "unhedged", 95, "fall", "es_extra_usd")) < un and nums.at(bt("brent", "unhedged", 95, "fall", "es_extra_usd_lo")) < 0.1, message: "the holder's extra is no longer smaller and barely above zero")
}

@sec-var gave the risk in dollars per barrel at one price. This section reads the same figures as a
refiner budgets them, as a buffer set aside for each barrel, and compares the buffer the pre-war model set with
the one the months after the closure called for. It takes the refiner's tail, the price rise, for the unhedged position on the
sample of Brent. Before the war the model puts the 95 per cent VaR at
#usd-ci(vk("brent", "pre", "unhedged", 95, "rise", "var_usd")) dollars per barrel and the expected
shortfall at #usd-ci(vk("brent", "pre", "unhedged", 95, "rise", "es_usd")). A refiner that set its limit
at the VaR and held a buffer equal to the expected shortfall would have held
#usd(vk("brent", "pre", "unhedged", 95, "rise", "es_usd")) dollars per barrel against a bad day.

After the closure the expected shortfall of the same tail, the mean of its #c19("Brent", "Post-break", "price rise", "unhedged", 95).tail worst returns, is #usd-ci(vk("brent", "post", "unhedged", 95, "rise", "es_usd")) dollars per barrel. The VaR of the same window is #usd(vk("brent", "post", "unhedged", 95, "rise", "var_usd")) dollars per barrel, and all of those worst returns lie beyond it. The expected shortfall is therefore the window's own, the mean of
its worst days, and not the mean loss on the #cnt(bt("brent", "unhedged", 95, "rise", "hits")) days that broke
the pre-war limit. At the point values the buffer of the pre-war model covers about half of it. The
extra that the closure required is #usd-ci(bt("brent", "unhedged", 95, "rise", "es_extra_usd")) dollars per
barrel, the expected shortfall after the closure less the one before the war, and its interval excludes
zero. For a holder the extra is #usd-ci(bt("brent", "unhedged", 95, "fall", "es_extra_usd")), smaller, and
it only just excludes zero.

@tab-extra gives the extra for each instrument, tail and position. At 95 per cent the interval excludes zero
in every cell. At 99 per cent every interval includes zero, on the #c19("Brent", "Post-break", "price rise", "unhedged", 99).tail returns beyond its quantile after the closure, so the extra at that level is not established: its point values are shown and are not read.

#block(breakable: false)[#figure(
  text(size: 8.5pt, table(
    columns: 5,
    align: (left, left, left) + (right,) * 2,
    table.header(
      [Hedge], [Tail], [Position], [Extra ES at 95%], [Extra ES at 99%],
    ),
    ..("Brent", "WTI").map(hedge => (
      ("price rise", [Price rise]), ("price fall", [Price fall]),
    ).map(side => ("unhedged", "hedged").map(position => {
      let cell(level) = {
        let r = t20.find(x => x.hedge == hedge and x.side == side.at(0) and x.position == position and x.level == level)
        [#fixed(r.es_extra_usd, d: 2) \ (#fixed(r.es_extra_usd_lo, d: 2) to #fixed(r.es_extra_usd_hi, d: 2))]
      }
      (hedge, side.at(1), if position == "hedged" [Hedged] else [Unhedged], cell("95"), cell("99"))
    }))).flatten(),
    table.hline(),
  )),
  caption: [The extra ES in dollars per barrel: the ES of the returns after the
    closure less the ES before the war, at the 95 and 99 per cent levels, with the
    #num("bt_level_pct") per cent bootstrap interval beneath each. The tail is the one in which a loss
    occurs, and the hedged position carries the pre-war ratio. Every row on which either leg rolled is
    dropped.],
) <tab-extra>]

Hedging does not close the gap. With the pre-war ratio of Brent, #fx("hedge_brent_pre_ratio") (interval #fx("hedge_brent_pre_ratio_lo") to
#fx("hedge_brent_pre_ratio_hi")), the
expected shortfall of the refiner after the closure is
#usd-ci(vk("brent", "post", "hedged", 95, "rise", "es_usd")) dollars per barrel. The extra is
#usd-ci(bt("brent", "hedged", 95, "rise", "es_extra_usd")), inside the interval of the unhedged one. That is
what @sec-effectiveness leads one to expect. Even the ratio estimated on the returns after the closure
removes only #pct("hedge_brent_post_he", d: 1) per cent of their variance (#pct("hedge_brent_post_he_lo", d: 1) to
#pct("hedge_brent_post_he_hi", d: 1) per cent), so a hedge of this kind is not a
substitute for a buffer.

The figures are per barrel, for the price of Shanghai crude in dollars, which stands in for an Asian
refiner's cost of crude. They are not a book of positions, and a refiner that bought forward or passes its
costs through is not this one. They are also after the event: the extra is what the pre-war model missed,
not what could have been known on #longdate("prewar_end"). The returns beyond the quantile after the closure are few, so the expected shortfall is the mean of that few. Each interval allows for dependence in blocks but not for a
change of regime within the window. No cause is diagnosed, and no hedging policy is recommended.

The chapter therefore finds two things. The hedge removed little of the variance of the exposure's return, and no fall in its effectiveness after the closure was detected, so the first part of $H_3$ is not supported, and the basis risk it left, the variance of the hedged return, rose about threefold with the variance of the exposure. The risk of the exposure itself rose, and a model fitted before the war did not cover it. For a refiner at 95 per cent, the expected shortfall after the closure was higher than the buffer of the pre-war model by #usd(bt("brent", "unhedged", 95, "rise", "es_extra_usd")) dollars per barrel.
