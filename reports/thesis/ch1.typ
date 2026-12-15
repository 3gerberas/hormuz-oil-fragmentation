#import "template.typ": ph, phnote, phcite, phref, phfig, phtab, phcode, phs, num, cnt, longdate, nums, band-post

// Chapter 1 - target 4 pp - written S7, Mon 9 Nov (outline Sat 7 Nov, D-004)
//
// All four sections are written. Every number is a key of numbers.json; none is typed.

// A number to `d` decimals with the zeros kept, minus sign included (as in ch7.typ).
#let fixed(v, d: 3) = {
  let r = calc.round(v, digits: d)
  let parts = str(calc.abs(r)).split(".")
  let frac = if parts.len() > 1 { parts.at(1) } else { "" }
  (if r < 0 { "−" } else { "" }) + parts.at(0) + "." + frac + "0" * (d - frac.len())
}
#let fx(key, d: 3) = fixed(nums.at(key), d: d)

// The Motivation states these outcomes in words; fail the build if a rerun changes them.
#{
  assert(nums.at("head_p_daily") > 0.05, message: "the headline test now rejects at 5 per cent")
    assert(nums.at("tarpost_claim_headline") == 0 and nums.at("tarpost_claim_headline_block") == 0, message: "the widening claim now stands at the headline delay")
  assert(nums.at("hedge_brent_post_he") > nums.at("hedge_brent_pre_he"), message: "Brent hedge effectiveness now falls")
}

= Introduction <ch-intro>

== Motivation <sec-motivation>

On 28 February 2026 the United States and Israel began military operations against Iran
#cite(<tchilinguirian2026brentdubai>, form: "normal"), and the U.S. Energy Information Administration dates
the effective closure of the Strait of Hormuz from the same day @eia2026steo. What passes through the Strait
is shown by what the closure removed, and @ch-background gives the figures. The 28th was a Saturday, and
the last session before the war was #longdate("prewar_end"). The first session in which the futures markets
traded with the Strait closed was therefore #longdate("break_date"). That date splits every sample in this
thesis. It was fixed by the research design before any estimate after it was computed, not found by searching
the data.

Whether the benchmarks still trade as one market is a practical question as well as an old one. The benchmarks
in question are Brent, West Texas Intermediate (WTI) and Shanghai crude (SC), the crude oil futures contract
of the Shanghai
International Energy Exchange (INE). If they form one pool, a shock to supply in one region moves all three
prices, and arbitrage closes the gaps that open between them. A refiner whose crude is priced off one benchmark
can then hedge it with futures on another. If they do not, the gap between the price of the crude being hedged
and the price of the futures that hedge it is free to widen. Basis risk, the part of the price risk that such a
hedge cannot remove, then rises. In that case SC, whose deliverable grades include Dubai
#cite(<di2021shanghai>, form: "normal"), can part from the two Atlantic-basin benchmarks just when the Gulf
barrels behind it are cut off.

The question restates a debate older than the Shanghai contract.
#cite(<weiner1991pool>, form: "prose") found that, to a surprising extent, crude prices in different regions
do not move together, and concluded that the market is far from completely unified.
#cite(<rodriguez1993test>, form: "prose") found three cointegrating relationships among four marker crudes,
that is, three long-run ties that stop their prices drifting apart for good. The authors took this to support
one great pool. #cite(<weiner1993reply>, form: "prose") replied that unity in the long run says nothing about
the
short run of a supply disruption, when the capacity left undisrupted is strained to its limit.

The pre-war baseline against which the closure is compared is itself contested twice (@sec-baselines). The
studies that include Shanghai disagree on how many cointegrating relationships link it to Brent and WTI. They
also disagree on whether it adjusts to the long-run relationship at all, that is, whether its price moves to
close a gap that opens from that relationship. #cite(<fanelli2026hmm>, form: "prose") estimate a significant
adjustment coefficient, the measure of that response, for Shanghai and none for Brent or WTI, and
#cite(<yang2020transmission>, form: "prose") reach the same ordering on five-minute data.
#cite(<di2021shanghai>, form: "prose"), by contrast, find on daily data that Shanghai is weakly exogenous,
that is, that it does not adjust. The headline test of this thesis is built on that coefficient, so @ch-results separates the
sources of the disagreement before it compares the coefficient across the closure.

The closure is a window and not a finished event. The data end on #longdate("sample_end"). That leaves
#num("desc_n_post") daily sessions after the break, and #num("desc_n_post_weekly") weekly observations, on
which to estimate everything that happened after it. A test on so few observations has little power against a
change of moderate size. Every estimate is therefore reported with its standard error, confidence interval or
critical value, and a failure to reject is written as "not detectable in this sample", never as "no change",
following the rules set out in @sec-hypotheses.

Within that window the thesis does not find that the market fragmented. The headline measure is the adjustment
coefficient of SC, $hat(alpha)_"SC"$. On daily data it is #fx("head_alpha_pre_daily") (standard error
#fx("head_se_pre_daily")) before the closure and #fx("head_alpha_post_daily") (#fx("head_se_post_daily")) after
it. A one-sided test of whether it fell gives $z = #fx("head_z_daily", d: 2)$ and $p = #fx("head_p_daily")$.
This does not reject at 5 per cent, so the fall is not detectable in this sample. The result depends on the
specification, that is, the choices made in setting up the model, such as how many past changes of the prices
it includes. Of the #cnt("head_specs_daily") daily specifications tried, #cnt("head_rejected_daily") reject.
On weekly data the test is further from rejecting ($z = #fx("head_z_weekly", d: 2)$), and
#cnt("head_rejected_weekly") of the #cnt("head_specs_weekly") weekly specifications reject.

The second measure is the band of inaction, the range of gaps between the prices too small for arbitrage to
close. Its edge, the threshold, is estimated at several delays. The delays differ in how many sessions back
the gap that decides whether arbitrage acts is measured. The threshold is higher after the closure at
#cnt("tarpost_higher") of the #cnt("tarpost_delays") delays tried. Under the rule fixed in advance, the band may
be said to have widened only where the 90 per cent confidence intervals for the threshold before and after the
closure do not overlap (@sec-hypotheses). When the band after the closure was estimated, the thesis added a
second condition: neither interval may rest on too few usable bootstrap draws (@sec-band). With both
conditions, the claim that the band widened holds at #cnt("tarpost_claim") delays when the model's residuals
are resampled one at a
time, and at #cnt("tarpost_claim_block") when they are resampled in blocks of consecutive days
(@sec-bootstrap). It does not hold at the headline delay, the delay of #num("tar_headline_m", digits: 0)
session fixed as the main reading before any threshold was estimated. At that delay the rule fixed in advance
would have allowed the claim under one of the two ways of resampling, and the added condition is what removes
it.

At several delays, moreover, a test of linearity does not show a band after the closure at all. Of the
#band-post.at("USD-linear") delays at which it does, the claim holds at #band-post.at("USD-claim") one way and
#band-post.at("USD-claim-block") the other. A wider band would be one form of fragmentation
(@sec-market-integration), but the evidence for it falls short at the delay fixed in advance, and a band is
identified at only #band-post.at("USD-linear") of the #cnt("tarpost_delays") delays. Nor does the adjustment
of Shanghai crude show a detectable fall, and the data do not show the spread closing more slowly (@sec-postbreak). The sample therefore supports no claim that the market fragmented.
After the closure, the cointegrating rank, the number of long-run relationships among the three prices, is
reported as a description only, because the sample is too short for the asymptotic test of the rank to be
relied on. The critical values of that test are approximations that hold only in large samples
(@sec-cointegration).

In the risk application of @ch-risk, the risk hypothesis $H_3$ (@sec-hypotheses) has two parts. The first is
that hedge effectiveness, the share of the risk of a position that a hedge removes, fell after the closure. It
is not supported: no fall was detected (@sec-effectiveness). The second part is supported: estimated on the
pre-war sample, the 95 per cent value at risk, the loss that should be exceeded on only 5 per cent of days,
fails a test of whether it is exceeded on that share of days after the closure. It fails on the tail of a
refiner, which loses when the price rises and which was added later (@sec-posthoc), and on that of a holder of crude, which loses when it falls.

== Research Questions and Hypotheses <sec-hypotheses>

This thesis asks whether the effective closure of the Strait of Hormuz, in force by the first trading session
of #longdate("break_date"), changed the link between the Atlantic-basin benchmarks, Brent and WTI, and the
Gulf-linked Asian benchmark, SC. The link has two parts: the long-run equilibrium, and the error-correction
structure, the way each price moves to close a gap from the long-run relation. The three futures series are
modelled as one system, estimated separately before and after that date.

The hypotheses, the headline test statistic and the decision rules below are pre-registered. They were fixed
in the research proposal of 25 September 2026, before any post-break estimate was computed. No external
registry was used. Some choices were fixed later. The lag order of the headline specification was chosen after
a preliminary run, and the delay of the threshold model that is read as the headline one was fixed before any
threshold was estimated. @sec-posthoc lists what was added after earlier estimates had been seen.

=== Sub-questions and hypotheses

The primary question divides into four sub-questions, listed from the most
formal claim to the least.

#set terms(separator: [. ])

/ Q2, adjustment: Has the adjustment coefficient of SC in the vector
  error-correction model (VECM), $alpha_"SC"$, fallen towards zero, and have Brent and WTI stopped being
  weakly exogenous (that is, stopped being free of any adjustment to the long-run relation)? Or has the
  direction of adjustment reversed? This is the formal claim, because $alpha$ can be
  estimated with a standard error from a short window. Hypothesis $H_2$:
  $alpha_"SC"^"post" < alpha_"SC"^"pre"$.
/ Q2b, band of inaction: Did the band within which arbitrage does not act
  widen? Did the spread, the weighted gap between the three prices that the
  long-run relation keeps from drifting, develop a partial unit root inside the
  band, wandering as a random walk within it and reverting outside it? The band
  is estimated by threshold autoregressive (TAR) models. Hypothesis $H_(2"b")$:
  $hat(theta)_"post" > hat(theta)_"pre"$, where $theta$ is the threshold in
  dollars per barrel.
/ Q1, rank: Did the cointegrating rank $r$ fall, so that the number of common
  stochastic trends, $N - r$, the wandering components that the prices share, rose in a system of $N$ series?
  Hypothesis $H_1$: $r_"post" < r_"pre"$. The post-break sample is too short
  to support the asymptotic Johansen trace test (@sec-cointegration). The rank
  after the break is therefore reported descriptively and carries no
  inferential claim.
/ Q3, risk: How much did cross-hedge basis risk rise for an Asian refiner
  hedging Gulf-linked exposure with Brent futures? Hypothesis $H_3$ has two
  parts. First, hedge effectiveness (HE), the proportional reduction in the
  variance of the exposure's returns achieved by the minimum-variance hedge
  (@sec-risk-background), fell, so that $"HE"_"post" < "HE"_"pre"$. Second, a
  value-at-risk (VaR) model estimated on the pre-war sample fails the Kupiec
  test of unconditional coverage after the break (@sec-risk-background).

The headline test of $H_2$ is

$ z = (hat(alpha)_"SC"^"pre" - hat(alpha)_"SC"^"post") / sqrt("se"_"pre"^2 + "se"_"post"^2) $

evaluated one-sided at 5 per cent, with a bootstrap check and a separate
likelihood-ratio (LR) test of $alpha_"SC"^"post" = 0$.

=== When fragmentation is not concluded

The pre-registered rules fix three conditions under which fragmentation is not
concluded. One convention of wording, the first point of the list below, was adopted for
reporting and is not part of the proposal. The design can show fragmentation or fail to detect
it, and it cannot establish that nothing changed. @sec-market-fragmentation
describes the forms fragmentation can take. The design would have read as fragmentation either a fall in the
adjustment of SC detected by the headline test or a band that widened at the delay fixed in advance under the
rule in the third point. The
rank after the closure is descriptive, so it can support neither reading.

- If the one-sided test does not reject, the finding is reported as "not
  detectable in this sample" and not as "no change". The post-break sample is
  short, so a failure to reject is not evidence that the adjustment coefficient
  is unchanged.
- "No cointegration after the break" is not written as fragmentation unless the
  threshold test also finds no mean-reverting outer regime, a regime outside the
  band in which the spread reverts (@sec-bands). A failure of the linear
  cointegration test may reflect low power against a band of inaction, inside
  which the spread does not revert.
- "The band widened" requires that the bootstrap 90 per cent confidence
  intervals of $hat(theta)$ before and after the break do not overlap. A point
  estimate alone does not count.
- The post-break rank is always labelled descriptive.

Every estimate is reported with a standard error, a confidence interval or a
critical value, and results are shown across every specification searched, not
only the one that favours a conclusion.

== Contribution <sec-contribution>

The thesis contributes in four ways. First, it tests whether the structure linking three futures series,
Brent, WTI and SC, changed at a date set by the event. The hypotheses, the headline test and the decision rules
were fixed in advance, and the result is reported across every specification searched. Second, it estimates the
band of inaction with threshold models before and after the closure, and reports the comparison at every delay
tried, not only at the one that favours a conclusion. Estimating the band in this way meets in part the
objection that long-run
tests say nothing about how quickly, and above what gap, prices correct (@sec-origins). Third, it carries the
same split into a risk application of hedge ratios, hedge effectiveness and value-at-risk backtests. The
backtests check the forecast losses against those that followed, and are read on both tails of the hedged
return, including the price rise that is the loss of a refiner that has yet to buy its crude. Fourth, every
table, figure and number in the text is rebuilt by code from the raw downloads, so that each result can be
regenerated (@app-code).

The thesis does not claim that the market remained integrated after the closure, nor that it fragmented. It
reports what one event, observed over #num("desc_n_post") trading sessions, can and cannot detect.

== Structure of the Thesis <sec-structure>

This chapter has stated the question and the hypotheses. @ch-background
introduces the oil market and the econometric concepts the later chapters use,
and @ch-literature reviews the market-integration literature and the two
contested pre-war baselines. @ch-data describes the three futures series, their
contract mechanics, the panels that align the three prices on one calendar and
the chronology of the closure. @ch-methods sets out the unit-root rules, the
Johansen and error-correction framework, the break tests, the split-sample
estimation and the threshold model. @ch-results reports the order of
integration of the three series, the replication of the pre-war baseline and the
break dates. It also checks the break searches on the invasion of Ukraine in
2022 and gives the post-break estimates and the band of inaction. @ch-risk
applies the same split to hedge ratios, hedge effectiveness and value-at-risk
backtests, and @ch-conclusion summarises the findings, states the limitations
and sets out further work. @app-roll-dates lists every contract switch behind
the three series. @app-robustness gives the checks on the break searches and
what was and was not varied, and @app-code states how every table and figure is
rebuilt from the raw data.
