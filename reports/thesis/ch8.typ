#import "template.typ": ph, phnote, phcite, phref, phfig, phtab, phcode, phs, num, cnt, longdate, nums, band-post

// Chapter 8 - target 4 pp - written S7, Fri 13 Nov (outline Sat 7 Nov, D-004)
//
// All three sections are written. Every number is a key of numbers.json or a cell of a table CSV; none is
// typed, and none is computed from another.

// A number to `d` decimals with the zeros kept, minus sign included (as in ch1.typ and ch7.typ).
#let fixed(v, d: 3) = {
  let x = if type(v) == str { float(v) } else { v }
  let r = calc.round(x, digits: d)
  let parts = str(calc.abs(r)).split(".")
  let frac = if parts.len() > 1 { parts.at(1) } else { "" }
  (if r < 0 { "−" } else { "" }) + parts.at(0) + "." + frac + "0" * (d - frac.len())
}
#let fx(key, d: 3) = fixed(nums.at(key), d: d)

// The returns beyond the 99 per cent quantile after the closure, refiner's tail, Brent, unhedged (as in ch7.typ).
#let tail99 = csv("tables/T19_var_es.csv", row-type: dictionary).find(r => (
  r.arm == "roll days dropped" and r.hedge == "Brent" and r.sample == "Post-break" and r.side == "price rise"
    and r.position == "unhedged" and r.level == "99"
)).tail

// The summary states these outcomes in words; fail the build if a rerun changes them.
#{
  assert(nums.at("head_p_daily") > 0.05, message: "the headline test now rejects at 5 per cent")
  assert(nums.at("tarpost_higher") == nums.at("tarpost_delays"), message: "the threshold is no longer higher at every delay")
    assert(nums.at("tarpost_claim_headline") == 0, message: "the widening claim now stands at the headline delay")
  assert(nums.at("tarpost_widened_headline") == 1 and nums.at("tarpost_widened_headline_block") == 0, message: "the non-overlap at the headline delay moved")
  assert(nums.at("tarpost_p_t_out") > 0.05, message: "a mean-reverting outer regime now appears at the headline delay")
  assert(nums.at("hedge_brent_he_diff_lo") < 0 and nums.at("hedge_brent_he_diff_hi") > 0, message: "the Brent change in effectiveness now excludes zero")
  assert(nums.at("hedge_wti_he_diff_hi") < 0, message: "WTI effectiveness no longer rose")
  assert(nums.at("bt_brent_unhedged_99_kupiec_p") > 0.05 and nums.at("bt_brent_unhedged_99_binom_p") < 0.05, message: "the holder's 99 per cent Brent cell is no longer borderline")
  assert(nums.at("bt_wti_unhedged_99_binom_p") > 0.05, message: "the holder's 99 per cent WTI cell now rejects")
  assert(nums.at("bt_brent_unhedged_95_rise_es_extra_usd_lo") > 0, message: "the refiner's extra ES no longer excludes zero")
  assert(nums.at("split_rank_post_daily") >= 1 and nums.at("split_rank_ra_post_daily") >= 1, message: "the daily rank after the closure is now zero")
  let t15 = csv("tables/T15_vecm_pre_post.csv").slice(1).filter(r => (
    r.at(0) == "Daily" and r.at(1) == "USD" and r.at(2) == "Nulls preserved" and r.at(29) == "true"
  ))
  let lr(w, s) = float(t15.find(r => r.at(3) == w and r.at(13) == s).at(19))
  assert(lr("Pre-war", "Brent") < 0.05 and lr("Pre-war", "WTI") < 0.05, message: "Brent or WTI is now weakly exogenous before the closure")
  assert(lr("Post-break", "WTI") < 0.05 and lr("Post-break", "Brent") > 0.05, message: "the pattern of adjustment after the closure changed")
  let t32 = csv("tables/T32_tar_postbreak.csv").slice(1).filter(r => r.at(0) == "Pre-war relation, centred at zero" and r.at(3) == "USD")
  let revert = t32.filter(r => float(r.at(43)) < 0.05)
  assert(revert.len() == nums.at("tarpost_t_out_sig") and revert.filter(r => float(r.at(25)) < -1).len() == 1, message: "the reverting dollar delays no longer include exactly one slope below minus one")
  let wti-n = nums.at("hedge_wti_post_nobs")
  assert(1 / (wti-n - 1) > -nums.at("hedge_wti_he_diff_hi"), message: "the small-sample bias no longer covers WTI's rise")
}

= Conclusion <ch-conclusion>

== Summary of Findings <sec-summary>

The closure of the Strait of Hormuz is not found to have fragmented the world crude oil market. The rules fixed in
advance (@sec-hypotheses) name two signs of fragmentation, either of which would suffice: a detectable fall in the
speed at which Shanghai crude corrects departures from its long-run relation with Brent and WTI, or a band of inaction that widened at the delay
fixed in advance. Neither is found. After the closure, in force from #longdate("break_date"), that speed is not
detectably lower than before. The threshold of the band within which arbitrage does not act is higher at every
delay. Yet the evidence that the band widened holds at some delays and not at the headline one, where the block
intervals and the condition of reliability remove it (@sec-band). In the terms of @sec-market-fragmentation, then,
weaker adjustment is not detected, and a wider band appears at some delays but not at the one fixed in advance, on
a spread that is itself more dispersed after the closure. At that delay the threshold model finds no reversion
outside the band either. The rule on a lost linear relation is not engaged, however: the trace test still finds one
relation on the daily panel after the closure, and that rank is descriptive in any case. The sample therefore does
not establish that the market fragmented. Nor does it establish that the market stayed integrated: the window
after the closure holds #num("desc_n_post") daily sessions of one event, covering the closure, the partial
reopening and the memorandum that followed it, and what it cannot detect is not shown to be absent.

The adjustment question, Q2, is the formal one (@sec-postbreak). In the daily dollar system with two lagged
differences, $hat(alpha)_"SC"$ is #fx("head_alpha_pre_daily") (standard error #fx("head_se_pre_daily"))
before the closure and #fx("head_alpha_post_daily") (#fx("head_se_post_daily")) after it. The one-sided test
of a fall gives $z = #fx("head_z_daily", d: 2)$ and $p = #fx("head_p_daily")$ and does not reject at 5 per
cent: the fall is not detectable in this sample. The bootstrap from blocks agrees, with
$p = #fx("head_boot_p_daily", d: 2)$. Nor do the data show the spread closing more slowly: its estimated half-life is
#fx("head_half_life_pre_daily", d: 1) days before the closure and #fx("head_half_life_post_daily", d: 1) after it, with
intervals that overlap. An estimate of Shanghai's adjustment near zero is compatible with this, because the speed of the spread depends on the coefficients of all three
series and on the cointegrating vector, which differs between the windows. The result of the headline test does depend on the specification, since
#cnt("head_rejected_daily") of the #cnt("head_specs_daily") daily specifications tried reject at 5 per cent, as
the limitations below set out. The standard error after the closure is several times the one before it, so the
test cannot tell a fall to zero from no fall at all. The estimate after the closure also lies inside the range of
the rolling estimates before the war: #cnt("rolling_prewar_below_last") of the #cnt("rolling_prewar_windows")
earlier windows of the same length are as low or lower (@sec-rolling). With Shanghai priced in yuan, the pre-war
adjustment is not distinguishable from zero. The yuan test therefore has no adjustment to lose, and it does not reject
($z = #fx("head_z_cny_daily", d: 2)$, $p = #fx("head_p_cny_daily", d: 2)$).

In @ch-results, the replication of the pre-war baseline holds for dollar prices. Shanghai adjusts within the
published range in every dollar specification, and the trace test finds one relation in #num("jo_levels_rank1")
of the #num("jo_levels_specs") (@sec-adjustment). Once the day on which WTI settled below zero is dealt with,
none of the frequency, the sample, the calendar, the rank or the lag order makes Shanghai stop adjusting on the
asymptotic test. They therefore do not explain the earlier disagreement over whether it adjusts, although on the
block bootstrap its adjustment is significant on daily data only (@sec-reconciliation). The second half of Q2 has
no premise in this sample: in the daily dollar system Brent and WTI both adjust before the closure, so they were
not weakly exogenous then. After it, WTI adjusts and Brent does not. Each window has its own cointegrating
vector, so no statement is made about the direction of adjustment (@sec-postbreak). The break searches, run at
the invasion of Ukraine in 2022, place a break #num("v22_bp_daily_t15_days") days after it in the daily headline
cell, which is moderate evidence and no more (@sec-validation). The rise in the mean of the spread at the closure
is borderline against the noise (@sec-break-dates).

The band of inaction, Q2b, is higher after the closure (@sec-band). At the headline delay the threshold is
\$#fx("tarpost_lam_pre", d: 2) a barrel before the closure and \$#fx("tarpost_lam", d: 2) after it, and it is
higher at #cnt("tarpost_higher") of the #cnt("tarpost_delays") delays tried. The pre-registered condition for
the claim that the band widened is that the intervals of the threshold before and after the closure do not
overlap. It holds at #cnt("tarpost_widened") delays on intervals from independent draws and at
#cnt("tarpost_widened_block") on intervals from blocks. At the headline delay it holds on independent draws and
not on blocks, and #num("tarpost_dropped_pct", digits: 1) per cent of the draws after the closure ran away
there, so that interval is not reliable. When the band after the closure was estimated, the thesis added a second
condition: both intervals must rest on enough draws, judged by the marker of unreliable intervals set for the
pre-war band. With it, the claim stands at #cnt("tarpost_claim") delays on independent draws and at
#cnt("tarpost_claim_block") on blocks, and not at the headline delay. A test of linearity shows a band after the
closure at only #band-post.at("USD-linear") of the delays, and at those the claim stands at
#band-post.at("USD-claim") delays on independent draws and #band-post.at("USD-claim-block") on blocks. The
hypothesis $H_(2"b")$ is therefore at most partly supported. The threshold is higher at every delay and the
widening holds at most of the delays where a band is identified, but a band is identified at only
#band-post.at("USD-linear") of the #cnt("tarpost_delays") delays, and the widening does not hold at the headline
delay.

Outside the band, the slope rejects a unit root at #cnt("tarpost_t_out_sig") of the delays. One of them has a
slope below minus one, which is not a gradual reversion. A mean-reverting outer regime is thus found at some
delays and not at the headline delay ($p = #fx("tarpost_p_t_out", d: 2)$). The spread is also more dispersed
after the closure, so a higher threshold is not by itself a higher cost of arbitrage. Nor is a partial unit root
found at the headline delay after the closure: neither the slope inside the band
($p = #fx("tarpost_p_t_in", d: 2)$) nor the one outside it rejects a unit root, so there the threshold model
leaves open whether the spread reverts at all. That spread is the deviation from the pre-war relation, and the half-life after the closure given
above is that of the relation re-estimated after the closure.

The rank, Q1, is lower after the closure, and the comparison is descriptive (@sec-postbreak). On the daily panel
the trace test finds rank #num("split_rank_pre_daily", digits: 0) before the closure and
#num("split_rank_post_daily", digits: 0) after it, and on the weekly panel #num("split_rank_pre_weekly", digits:
0) before and #num("split_rank_post_weekly", digits: 0) after. After the closure there are #num("split_n_post_daily", digits:
0) daily and #num("split_n_post_weekly", digits: 0) weekly rows. The lower rank is in the direction $H_1$ states.
But stationary series also produce a full rank in a system of three, so neither rank is read as the presence or
the loss of a long-run relation.

The risk question, Q3, has two parts, and they part company (@ch-risk). The first part of $H_3$ is not
supported. The minimum-variance hedge with Brent futures removed a share of #fx("hedge_brent_pre_he")
(#fx("hedge_brent_pre_he_lo") to #fx("hedge_brent_pre_he_hi")) of the variance of Shanghai's daily return
before the war and #fx("hedge_brent_post_he") (#fx("hedge_brent_post_he_lo") to
#fx("hedge_brent_post_he_hi")) after the closure. The fall, the pre-war value less the later one, has an
interval of #fx("hedge_brent_he_diff_lo") to #fx("hedge_brent_he_diff_hi"), so no fall is detected. For WTI
the interval of the fall, #fx("hedge_wti_he_diff_lo") to #fx("hedge_wti_he_diff_hi"), lies below zero with the
roll days dropped, but no further than the upward bias of an effectiveness estimated on so short a window. The
interval holds zero when the roll days are kept, so no rise is read either (@sec-effectiveness). Effectiveness is a
share, however: the variance of the hedged return rose about as much as that of the unhedged one, so the hedge left a
refiner exposed to a risk that grew.

The second part of $H_3$ is supported. Held fixed through the closure, the pre-war 95 per cent value at risk was
exceeded on the refiner's tail #cnt("bt_brent_unhedged_95_rise_hits") times on the sample of Brent and
#cnt("bt_wti_unhedged_95_rise_hits") on that of WTI, and on the holder's tail #cnt("bt_brent_unhedged_95_hits")
and #cnt("bt_wti_unhedged_95_hits") times. About #num("bt_brent_unhedged_95_expected") are expected, so Kupiec's
test rejects at 95 per cent on both tails and for both instruments. At 99 per cent it rejects on the refiner's
tail, with #cnt("bt_brent_unhedged_99_rise_hits") and #cnt("bt_wti_unhedged_99_rise_hits") hits against
#num("bt_brent_unhedged_99_expected") expected. For the holder at 99 per cent the result is borderline on Brent,
where the two-sided Kupiec probability is #fx("bt_brent_unhedged_99_kupiec_p") and the exact one-sided one
#fx("bt_brent_unhedged_99_binom_p"), and it is not shown on WTI (@sec-var). A refiner that held a buffer equal to
the pre-war 95 per cent expected shortfall, \$#fx("var_brent_pre_unhedged_95_rise_es_usd", d: 2) a barrel, faced
an expected shortfall of \$#fx("var_brent_post_unhedged_95_rise_es_usd", d: 2) after the closure. It was short
by \$#fx("bt_brent_unhedged_95_rise_es_extra_usd", d: 2) a barrel, with an interval of
\$#fx("bt_brent_unhedged_95_rise_es_extra_usd_lo", d: 2) to \$#fx("bt_brent_unhedged_95_rise_es_extra_usd_hi",
d: 2) that excludes zero (@sec-held).

The thesis therefore does not claim that the market fragmented. The findings of the risk chapter concern the risk
of the exposure, the price of Shanghai crude in dollars, and no cause is diagnosed for them: the chapter shows
that the failure of the pre-war model followed the closure, not that it is peculiar to it.

== Limitations <sec-limitations>

The first and largest limitation is the length of the sample after the closure. The window holds
#num("split_n_post_daily", digits: 0) daily and #num("split_n_post_weekly", digits: 0) weekly rows, one event with its own phases, and every test on it has little power. The standard error of Shanghai's adjustment rises from
#fx("head_se_pre_daily") before the closure to #fx("head_se_post_daily") after it, which is why the headline
result is written as not detectable and not as no change. The window also spans changing conditions of
passage, the closure, the partial reopening and the memorandum, so a single split estimates an average over them,
which pulls the comparison towards finding no change. Of the two sub-windows, the one before the ceasefire is too
short to show a shift in the mean of the spread, and the one after it shows one on weekly data (@sec-break-dates). The rank after the closure rests on asymptotic
critical values and a small-sample correction whose two readings can disagree, so it is descriptive; the
weekly band after the closure cannot be estimated at all; and at 99 per cent a correct value at risk expects
only #num("bt_brent_unhedged_99_expected") exceedances in the window, so a failure to reject coverage at that
level is not evidence that the model is right.

The second is that the results depend on the specification. Of the #cnt("head_specs_daily") daily
specifications of the headline test, #cnt("head_rejected_daily") reject at 5 per cent, all of them with fewer
than two lagged differences, and the two at the margin of rejection are the orders the information criteria
themselves select (@sec-postbreak). The residuals of Shanghai's equation in the headline cell are serially
correlated before the war (Ljung and Box, $p = #num("review_lb_pre_headline", digits: 4)$), and the
specifications that reject are the ones whose residuals are not white. Each window has its own cointegrating
vector, so the two adjustment coefficients are the speeds of different relations. The model also imposes a single cointegrating relation, although the trace test finds rank #num("split_rank_pre_daily", digits: 0) on the daily panel before the closure. Holding the pre-war vector
gives $z = #fx("head_common_z_daily", d: 2)$ and does not resolve the difference. The pre-war vector itself is
shaped by the roll days: with a dummy on each, Shanghai's weight in it moves from
#fx("review_roll_none_beta_pre", d: 2) to #fx("review_roll_a_beta_pre", d: 2) and its pre-war adjustment from
#fx("review_roll_none_alpha_pre") to #fx("review_roll_a_alpha_pre"), so the contrast the test draws is one
within the convention of unadjusted front-line levels. The pre-war band is weakly identified, often pinned at
the trimming bound, and moves with the delay, the currency and the treatment of the day on which WTI settled
below zero by more than its interval allows.

The third concerns the data. The Shanghai series carries #cnt("roll_switches_sc") unadjusted contract splices, and the roll gaps of Brent and WTI cannot be measured from the
front-line series the vendor publishes: of #cnt("roll_contract_months_brent_wti") Atlantic contract months
only #cnt("roll_jumps_detected_brent_wti") show a detectable jump, so most of their roll dates are assumed from
the expiry rule, and some of the detected jumps are probably market moves (@app-roll-dates). Every result that marks or drops the
roll days of Brent and WTI therefore rests on approximate dates. The threshold model was not estimated on a spread with the
roll gaps of Shanghai taken out, so the band may carry some of those steps. The three markets also settle at different times of
day, and a daily panel referenced to Shanghai is likely to show Shanghai responding for that reason (@sec-panel). On #cnt("sc_thin_days") of #cnt("sc_trading_days") trading days fewer than
#cnt("sc_thin_volume_lots") lots of the front-line Shanghai contract traded, so its settlement there is a mark
rather than a discovered price (@sec-contract-mechanics). The Shanghai series could not be checked against the
vendor series of the replication study, which has no free access. Shanghai stands in for the Gulf barrel and
for the cost of crude to an Asian refiner, and the dollar price pairs a Shanghai settlement with a New York
noon exchange rate. In yuan the pre-war adjustment is #fx("head_alpha_pre_cny_daily") with a standard error of
#fx("head_se_pre_cny_daily"), not distinguishable from zero, and the yuan estimate of the band at the
headline delay rests on a lower outer regime of #cnt("tarpost_cny_n_low") observation, so the two currencies
do not tell the same story and neither is taken as the truth.

The fourth concerns the risk chapter. The value at risk is a static pre-war forecast scored on one window, so
its failure says that the pre-war number was too small for the months after the closure and not that a model
re-estimated through the war would have failed. The exposure is the Shanghai futures price in dollars, a
proxy for a refiner's cost of crude and not a book of positions, and Shengli spot, the exposure of
#cite(<di2021shanghai>, form: "prose"), is not available, so the comparison with their effectiveness is of
order of magnitude only. The three markets close at different times of day, so a daily return pairs prices
struck under different information and the daily effectiveness probably understates what the hedge does over
a longer horizon. The 99 per cent tail after the closure holds #tail99 returns, so the 99 per cent expected
shortfall is the mean of those few days, and losses in dollars are return losses times one reference price,
the last pre-war Shanghai price of \$#fx("var_ref_price", d: 2) a barrel, which is a scale and not a forecast. The upper bound of an interval for that expected shortfall cannot lie above the worst day of the sample. The coverage tests do not look at the size of an exceedance, the independence test sees only clustering from one day to the next, and it is read on the kept rows, which skip the dropped roll days.

The fifth concerns the process. The research design was pre-registered, but not all of the analysis was
fixed before the data were seen. The headline order of two lagged differences is that of the replication,
chosen after a preliminary run had shown that it came closest to the published trace statistic
(@sec-posthoc). The refiner's tail of the risk chapter was added on 11 November 2026, after the planned date of the analysis
freeze, 8 November, from which no new analysis was to be run, and before the freeze was recorded, when the first tables had measured the holder's tail only.
Two checks of the risk chapter made after the planned date of the freeze are not part of the reproducible results, and no figure from
them is quoted. Over returns of about a week the hedge removes many times the share of variance it removes in a
day, which is why the daily effectiveness may understate what the hedge does. On windows before the war the
holder's tail failed about as often in two periods of stress as after the closure, and only the refiner's failure
exceeds every one, which is why the chapter does not claim that the failure of coverage is peculiar to the closure.

== Future Work <sec-future>

Several extensions follow from the scope of the thesis and from its limitations.

- *Insurance and freight.* The band of inaction could be validated against the costs that should set it,
  war-risk insurance premiums and freight rates, from carefully sourced series such as those of Lloyd's List
  and the Baltic Exchange.
- *Bypass capacity.* With monthly throughput data, the response of the band and of adjustment could be set
  against the share of Gulf flows that bypass pipelines carried, a dose-response design in place of a single
  break.
- *Urals and ESPO.* Whether Russian grades absorbed the displaced Gulf supply into Asia is a question of
  substitution that the three-series system does not ask.
- *Dubai and Murban.* Dubai, the benchmark closest to the event, could enter as a fourth series in a
  robustness check, with Murban futures as a methodologically stable Gulf marker that separates breaks in the
  construction of a benchmark from breaks in the market.
- *A direct test of a change in adjustment.* The test of #cite(<seo1998tests>, form: "prose") for structural
  change in an error-correction model is the closest existing test to the headline question and could be set
  beside the split-sample comparison.
- *A longer sample.* Every table is rebuilt from the raw data with the cutoff date as a parameter, so
  extending the cutoff lengthens the window after the closure and adds power, though it also adds more of the
  period after the memorandum, so it is best paired with a design that splits the window into its phases.
- *Risk measures.* Hedge effectiveness on weekly returns would absorb the offset between the closing times of
  the three markets that a daily return cannot; an exposure in yuan would measure the risk of a refiner that pays in that currency; and the
  two checks named in the limitations, of effectiveness over a week and of the static value at risk on windows
  before the war, could become reproducible stages.
