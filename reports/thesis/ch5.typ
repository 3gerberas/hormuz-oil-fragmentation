#import "template.typ": ph, phnote, phcite, phref, phfig, phtab, phcode, phs, num, longdate, cnt

// Chapter 5 - target 10 pp - written S3-S5
//
// Every section is written: Integration Order and Pre-Registered Decision Rules, Johansen, VECM and
// Restriction Tests, Break Detection, Split-Sample Estimation (with the Weiner subsection) and
// Threshold Cointegration.

= Methodology <ch-methods>

This chapter sets out the methods and the rules fixed before they were applied. It covers the order of
integration and the decision rules (@sec-rules), the Johansen system and its restriction tests (@sec-vecm-method), the break
tests (@sec-break-method), the estimation before and after the closure (@sec-split) and the threshold model
(@sec-threshold). Two words recur throughout. A cell is one combination of the choices on which a model is
estimated or a measure computed. In this chapter and the next those choices are the frequency, the sample, the
calendar (@sec-panel), whether the day on which WTI settled below zero is kept, and the currency of Shanghai
crude. Each section names the combinations it uses. An arm is one of several versions of the same comparison
that differ in one element, such as the long-run relation held fixed. One arm is the headline, and the others are
reported beside it without replacing it. The
parts of the design added after earlier estimates had been seen are listed together at the end of the chapter
(@sec-posthoc).

== Integration Order and Pre-Registered Decision Rules <sec-rules>

Cointegration is a property of series that are integrated of order one, so the
order of integration of each price is established before any model is fitted. A
series is integrated of order one, written I(1), if it must be differenced once
to become stationary. No single test settles this. The ADF test @dickey1979distribution, the PP test
@phillips1988testing and the DF-GLS test @elliott1996efficient take a unit root
as the null hypothesis, and the KPSS test @kwiatkowski1992testing takes
stationarity. Tests that share a null can all fail to reject it for want of
power, and a test with the opposite null is the check on that.

The classification rule is fixed in advance. A series is I(1) only if the ADF, PP
and DF-GLS tests all fail to reject a unit root at 5 per cent and the KPSS test
rejects stationarity at 5 per cent. Every other combination is reported as
ambiguous, and an ambiguous verdict is never resolved by counting which way most
of the tests lean, or by choosing the test whose answer is preferred. An ambiguous verdict does not stop the analysis:
the cointegration and threshold stages run on all three series whatever the verdict, and the ambiguity is stated as a limitation.
The mirror
image, in which the three unit-root tests all reject and KPSS does not, is
labelled I(0). That label is an extension, needed to read a first difference as
stationary, and was not part of the rule as it was fixed. The tests are applied to log prices,
in levels and in first differences, and the replication window is tested on
dollar prices as well, because the replication is estimated on them. The baseline
specification has a constant and no trend, with the number of lagged differences of the ADF, DF-GLS and Zivot--Andrews tests
chosen by the Schwarz criterion @schwarz1978estimating. The PP and KPSS tests take no lag and use an automatic bandwidth. The Akaike criterion
@akaike1974new and a constant with a linear trend are reported beside it, and
the verdict is read from the baseline alone. The Zivot--Andrews test
@zivot1992further, which allows one break at an unknown date under the
alternative, is reported with each verdict in levels and never changes it.

The rules for the rest of the analysis were fixed in the same way, and @ch-results is held to them:

- *Lag order.* The Schwarz criterion chooses the lag order of the vector autoregression, with the Akaike
  criterion reported beside it. The headline comparison of the closure departs from this rule (@sec-posthoc).
- *Rank.* The number of cointegrating relations is read from the Johansen trace test at 5 per cent, with the
  statistic corrected for sample size reported beside it and never in its place. The number found after the
  closure is labelled descriptive, because the sample is short.
- *Adjustment.* The headline comparison of adjustment before and after the closure is the $z$ test of
  @sec-hypotheses, set out in @sec-vecm-method, one-sided at 5 per cent, with a bootstrap check and a
  likelihood-ratio test that the coefficient after the closure is zero.
- *Band.* The threshold model is a band threshold autoregression (@sec-bands). Its threshold is searched over
  the range that trims 10 per cent from each end of the distribution of the transition variable, the lagged
  gap that decides which regime applies. Every delay $m$ is reported, not only the one that fits best, with
  90 per cent bootstrap intervals for the thresholds.
- *Widening.* A widening of the band is claimed only where those intervals do not overlap. That condition is
  demanding only for intervals that have their stated coverage (@sec-bands). A failure of that condition is not
  evidence that the band did not widen.
- *Fragmentation.* The absence of cointegration after the closure is not described as fragmentation unless
  the threshold model also finds no mean-reverting outer regime. That regime is read from the slope outside
  the band: its unit-root statistic is compared with its bootstrap distribution under a unit root at
  5 per cent, at the headline delay and at the others.

Two reporting rules apply throughout. Every reported estimate carries a standard
error, an interval or a critical value. And results are given for every
specification searched, in lag order, delay and trimming, and not for the
specification that reads best. Bootstraps use #cnt("reconcile_boot_draws") draws
and a mean block length of #num("reconcile_boot_block") observations, with seeds
fixed in advance.

Not everything in @ch-results was fixed in advance, and @sec-posthoc lists what was added after earlier
estimates had been seen.

== Johansen, VECM and Restriction Tests <sec-vecm-method>

Let $bold(y)_t$ be the vector of the Brent, Shanghai SC and WTI prices in
dollars. A vector autoregression in levels of order $p$ can be written as a
vector error-correction model,

$ Delta bold(y)_t = bold(alpha) bold(beta)' bold(y)_(t-1)
  + sum_(i=1)^(k) bold(Gamma)_i Delta bold(y)_(t-i) + bold(mu) + bold(epsilon)_t $ <eq-vecm>

with $k = p - 1$ lagged differences. The columns of $bold(beta)$ are the
cointegrating relations and the columns of $bold(alpha)$ are the speeds at which
each series responds to a departure from them, so the number of relations $r$ is
the rank of $bold(alpha) bold(beta)'$. The constant $bold(mu)$ is unrestricted,
which places it outside the cointegrating relation. That is the case whose
critical values the study replicated here tabulates
@fanelli2026hmm, and the restricted case is not searched. The proposal, and the text of that study, place
the constant inside the relation; the unrestricted case was kept because its critical values are the ones the
study publishes.

The number of lagged differences is chosen from zero to eight by the Schwarz
criterion, with the Akaike criterion reported beside it. No minimum is imposed, so
a criterion that selects none is allowed to. Each specification is also estimated at zero,
one and two lagged differences and at the orders the two criteria select, so that
no result rests on a single order. The levels autoregression is checked through
the roots of its characteristic polynomial. With integrated series some roots lie on or very near the unit circle, as many as there are series less cointegrating relations, so the check is that none lies inside it.

The rank is found with the trace test @johansen1988statistical
@johansen1991estimation. A reduced-rank regression gives the squared canonical
correlations $hat(lambda)_1 > hat(lambda)_2 > hat(lambda)_3$ between the
differences and the lagged levels, each corrected for the lagged differences and
the constant, and the statistic for the null that there are at most $r$ relations is

$ Q(r) = -T sum_(j=r+1)^(3) ln(1 - hat(lambda)_j) $ <eq-trace>

where $T$ is the number of observations the regression uses. The correction factor below is computed with all
rows of the window, the lagged ones included. Counting the lagged rows moves the factor little in the long windows, and by several
hundredths in the short weekly window after the closure. The nulls are tested
in order from $r = 0$, and the rank is the first for which the null is not
rejected against the 5 per cent asymptotic critical values
@mackinnon1999numerical. In a short sample the statistic over-rejects, and the
factor $(T - N ell) / T$ of #cite(<reinsel1992vector>, form: "prose"), in the form
set out by #cite(<johansen2002small>, form: "prose"), scales it down, with $N = 3$
series and $ell$ the lag count. Sources differ by one on whether $ell$ is the
order of the levels autoregression or the number of lagged differences, so the
correction is reported under both readings.

The replication estimates the model with one relation imposed, as
#cite(<fanelli2026hmm>, form: "prose") do, and reports the rank that the trace
test finds beside each estimate. Imposing one relation makes the estimates
conditional on a rank that the trace test does not always support (@sec-rank), so
the restriction test below is also run with two relations imposed, the setting in
which #cite(<di2021shanghai>, form: "prose") apply it. The vector $bold(beta)$ is normalised so that Brent has coefficient one, and the
spread is $bold(beta)' bold(y)_t$ less its mean over the sample. The coefficients
are also summed: a sum near zero means the relation is, to a close approximation,
a weighted price differential, and the spread is then unchanged by a common
movement in all three prices. The panels are those described in @ch-data. The
thesis's own panels keep days on which a market was closed as gaps and carry a
price forward for at most #num("fill_cap") Shanghai trading days, while the
replication panel is built as the study replicated here built its own. The negative settlement of WTI on
#longdate("wti_negative_settlement") is a valid price. The thesis's own panels keep it in the levels
estimates and the replication panel omits it, and the estimates that span it are also reported without it,
except the rolling windows, which mark it (@sec-reconciliation, @sec-split).

Whether a series responds to the long-run relation is tested by restricting its
row of $bold(alpha)$ to zero. A series for which this holds is weakly exogenous
for $bold(beta)$: it does not respond to departures from the relation, and its own
change carries no information about $bold(beta)$. The restriction-test apparatus
follows #cite(<di2021shanghai>, form: "prose"). The test compares the squared
canonical correlations of the unrestricted system with those $hat(lambda)^*_j$ of
the system that conditions on the current change of the series tested. This is the test of a restriction on
$bold(alpha)$ in Johansen's procedure, and its statistic is

$ "LR" = T sum_(j=1)^(r) ln((1 - hat(lambda)^*_j) / (1 - hat(lambda)_j)) $ <eq-lr>

The statistic is compared with a chi-squared distribution with $r$ degrees of freedom: one
for a single relation, and two when two are imposed, where the restriction is that
the row of $bold(alpha)$ is zero across both. It is preferred to the $t$-test
on the coefficient, whose standard error is taken conditional on the estimated
$bold(beta)$. Both are asymptotic, and the samples of this thesis are short. The shortest are the period after the closure
and a sample that ends on #longdate("reconcile_end_early"), used to compare the estimates with an
earlier study (@sec-reconciliation). The approximation cannot be taken on trust in samples this short, so the
test is checked by a bootstrap. The model with the restriction imposed is
estimated, its residuals are resampled in rows by the stationary bootstrap, data
are generated from it recursively, and the statistic is recomputed on each. The
$p$-value is the share of statistics at least as large as the observed one, with
one added to the numerator and the denominator. The resampling is run at the mean
block length fixed in advance and with single rows resampled independently.
Both are reported, because a long block can inflate the null distribution of a residual bootstrap in samples of this size, while single rows discard any serial dependence left in the residuals (@sec-reconciliation). In samples this short the test has little power, so a failure
to reject is weaker evidence than a rejection: a series that does not respond may
simply be one that the sample cannot tell from a series that does.

The headline comparison applies the same estimate separately before and after the
closure. With $hat(alpha)_"SC"^"pre"$ and $hat(alpha)_"SC"^"post"$ the
adjustment coefficients of Shanghai SC in the two samples and "se" their standard
errors,

$ z = (hat(alpha)_"SC"^"pre" - hat(alpha)_"SC"^"post") / sqrt("se"_"pre"^2 + "se"_"post"^2) $ <eq-z>

and @eq-z is evaluated one-sided at 5 per cent: a fall in the speed of adjustment
after the closure is the alternative. The two samples share no observation. Their estimates are treated as independent, which holds only approximately,
because the second window begins where the first ends. Each standard error is the least-squares one, conditional on
the window's own estimated vector. The sign of the coefficient needs care. Only Brent's weight is fixed, at one, so
whether a positive coefficient of Shanghai closes the gap depends on the sign of Shanghai's weight in the vector
(@sec-cointegration). That weight is negative before the closure and not after it (@sec-postbreak). The headline
therefore compares the size of two coefficients and not the direction of adjustment. The arm that holds the earlier
window's vector (@sec-split) compares like with like.

A coefficient is easier to interpret as a half-life. With one relation, the
deviation of the spread from its mean, $s_t = bold(beta)' bold(y)_t - c$, obeys
$Delta s_t = rho thin s_(t-1)$ once the constant and the lagged
differences are set aside. Here $rho = bold(beta)' bold(alpha)$ is the speed of the spread, so the deviation is
multiplied by $1 + rho$ in each period. The half-life is the number of periods in which half of a deviation is
gone,

$ h = ln(2) / abs(ln abs(1 + bold(beta)' bold(alpha))) $ <eq-halflife>

where $bold(beta)' bold(alpha) = alpha_"Brent" + beta_"SC" alpha_"SC" + beta_"WTI" alpha_"WTI"$ is a single number. A deviation decays only when $bold(beta)' bold(alpha)$ lies
between $-2$ and $0$, and the half-life is measured in the sampling interval of the data,
weeks on the weekly panel and trading days on the daily one. It ignores the
short-run terms, so it describes the response of the spread to a deviation in the
absence of other movements and not the response of the system to a shock. It is a
nonlinear function of estimated coefficients, so it is reported with an interval
and not on its own.

== Break Detection <sec-break-method>

The split at #longdate("break_date") is fixed in advance, so nothing in the
design depends on a break being found there. The searches of this section ask
whether the data, left to choose, place a break near that date, and where else. One search
looks for a break in the cointegrating relation, the other for breaks in the mean of
the spread that the relation leaves.

The first is the residual-based test of
#cite(<gregory1996residual>, form: "prose"). Brent is regressed on Shanghai SC
and WTI, and the relation is allowed to shift at an unknown date. The ADF and
Phillips $Z_t$ statistics of the residuals are computed at every candidate date
from 15 to 85 per cent of the sample. The smallest is the test statistic and its
date the estimated break. The null is no cointegration and the alternative is
cointegration with one break, so a rejection is not evidence that a break exists,
still less that the market fragmented. It is run on the full sample in every combination of the following, #cnt("gh_specs") specifications in all:

- three models: a shift in the level, a shift in the level with a trend, and a shift in the coefficients;
- the two frequencies and the two calendars;
- four lag rules: the Schwarz choice, or one, two or four lags fixed (the authors of the test step down from six
  lags by a $t$-test, and the critical values do not depend on the rule);
- three price forms: dollar levels, yuan levels and dollar logarithms, the last omitted on the calendar that keeps
  the negative price.

Its headline cells are the dollar levels with the negative price kept and the lag chosen by the Schwarz criterion, one for each frequency and model, and each dates a break by both statistics. The search cannot reach the
closure: the #cnt("gh_post_rows_daily") daily and #cnt("gh_post_rows_weekly") weekly
rows from #longdate("break_date") lie beyond the last date that can be tried, so it
dates earlier breaks and says nothing about whether one occurred then.

The second is the search of Bai and Perron
(#cite(<bai1998estimating>, form: "year"), #cite(<bai2003computation>, form: "year"))
for several breaks in a mean. Its series is the spread: Brent less the
least-squares relation on Shanghai SC and WTI fitted to the rows up to
#longdate("prewar_end") and evaluated on every row. The rows after that date are therefore
out of sample, and a shift in the mean of the spread is what the pre-war relation failing to hold
would look like. The theory requires the spread to be stationary about its means, which the thesis
tests and does not assume (@sec-break-premises). With $q$ breaks at dates $T_1 < dots < T_q$, where
$T_0 = 0$ and $T_(q+1)$ is the sample size, the spread $s_t$ has a constant mean
$overline(s)_j$ within each of the $q + 1$ regimes. The breaks are chosen to
minimise the sum of squared deviations from these means,

$ (hat(T)_1, dots, hat(T)_q) = arg min sum_(j=0)^q sum_(t=T_j + 1)^(T_(j+1)) (s_t - overline(s)_j)^2 $ <eq-breaks>

subject to a minimum length for each regime. The minimum is found exactly by dynamic
programming, for every $q$ up to five. At a trimming of 15 per cent a regime is at
least #num("bp_min_len_daily_t15") daily or #num("bp_min_len_weekly_t15") weekly rows,
more than the #cnt("gh_post_rows_daily") and #cnt("gh_post_rows_weekly") that follow
the closure. Trimmings of 10 and 5 per cent are therefore run as well, down to
#num("bp_min_len_daily_t05") and #num("bp_min_len_weekly_t05") rows, and all three are
reported in each of the #num("bp_cells") combinations of frequency, calendar, currency
and trimming.

The number of breaks is chosen by the Schwarz criterion
@schwarz1978estimating, which assumes uncorrelated errors; the spread is persistent,
so the criterion is expected to choose too many. The sup-F test of no
break against $q$ breaks is therefore reported for every $q$ from one to five. Its
critical values are simulated for each trimming and, in the headline cells, for the cell's
own persistence. The headline cells here are the dollar levels with the
negative price kept, at each frequency and trimming. Each break comes with a 90 per cent interval from the
limiting distribution of the break date @bai1997estimation. Every break found, in both searches, is set against the
dates of the event chronology (@sec-chronology) and the roll dates of the three
contracts, and is near an event if it lies within #num("bc_near_days") days of it.

The shift in the mean of the spread at the closure date needs no search over dates, although it is reported across bandwidths and baselines, which are not corrected for their number. It is the
difference between the mean from #longdate("break_date") and the mean over a
baseline before it, with a standard error that allows for serial correlation
@newey1987simple. The null is equal means, against a change in either direction, and

$ z = (overline(s)_"post" - overline(s)_"base") / sqrt(hat(omega)_"post" / n_"post" + hat(omega)_"base" / n_"base") $ <eq-shift>

where $hat(omega)$ is the long-run variance of each window, the variance plus its
autocovariances with Bartlett weights. Three baselines are reported, the spread having sat lower
before the war than in 2018 and 2019: the last 250 daily rows (50 weeks), the last 500
and all pre-war rows.

The long-run variance is estimated at two bandwidths at each frequency: 20 and 60 days on daily data, and 4 and 12 weeks on weekly data. The statistic is also
computed on two sub-windows after the closure, from the closure to the ceasefire and from the ceasefire on, at a shorter bandwidth. With the longer bandwidth, 60 days (12 weeks), on so short a window the $z$ rejects far too often when
nothing moved. Each reading is therefore compared with a reference simulated for its own window, baseline and
bandwidth, built in three steps:

+ The regimes of the pre-war spread are taken from the Bai--Perron search at 5 per cent trimming, with the number
  of breaks chosen by the Schwarz criterion, keeping only the breaks dated more than 180 days before the closure.
+ Autoregressive noise is fitted to the residuals about those regimes, and #cnt("cl_null_reps") series are drawn
  from it with no change at the closure.
+ The noise after the closure is scaled by the observed ratio of its standard deviation to the pre-war one.

The critical value is the 95th percentile of
the absolute $z$ and the p-value the share at least as large as the observed one. A
second reference needs no model of the noise: the same statistic at every pre-war date
with as many rows on either side, a placebo in time. The windows overlap, and a real shift in the pre-war spread is among
them, so the comparison is conservative.

What a break near the closure is worth depends on how often the search puts one there
when nothing moved, its false-alarm rate (@sec-breaks), so that rate is simulated. Each simulated series is built from the regimes of the pre-war spread, plus autoregressive
noise fitted to the residuals about them. Only the pre-war breaks dated more than 180 days before the closure are kept,
so that none is planted near it. The search and the selection are run on each of #cnt("cl_reps") such series.
In one version the mean after the closure is left at that of the last regime. This measures how often a break is placed near
the closure when nothing changed there. In the other it is set to the mean the data show, which measures how often a real shift of that
size is found. The noise after the closure is left as before the war or scaled to one of two observed ratios, that of its standard deviation to the standard deviation of the pre-war residuals or to that of the whole pre-war spread. A break counts as near the closure
if it lies within #num("cl_window_days") days of it. The same searches and the same count are run around the invasion of Ukraine in 2022, a date at which a break is documented, to see what the method returns where the answer is known. That validation and its design are set out with its results (@sec-validation).

Two checks test what the searches take for granted. The stationarity of the spread is
tested by the residual-based tests of Engle and Granger @engle1987cointegration and of
Phillips and Ouliaris @phillips1990asymptotic on the pre-war regression of Brent on
Shanghai SC and WTI of each cell. Their critical values allow for estimated
coefficients, and the first takes a lag chosen by the Schwarz criterion and by the Akaike
criterion @akaike1974new. The second check concerns the roll of the Shanghai contract,
which adds the gap between the two contracts to the unadjusted level, on
#longdate("break_date") among other days. The gap is removed by scaling the level at each
roll, anchored at the closure, and the shift test and the search at 5 per cent trimming are repeated.
A level adjusted in this way is not a price, and it carries the drift of the accumulated gaps, most of them positive (@sec-contract-mechanics), so the check removes the step at each roll but not that drift.
Brent and WTI are spliced front-month series and are not adjusted, because without a second contract's price on the roll day the gap cannot be told from the market's move on the day.

== Split-Sample Estimation <sec-split>

A test of cointegration on the whole sample assumes the stability that the closure puts in question: one
cointegrating vector and one set of adjustment speeds for the entire period. The headline question is whether the
adjustment changed, so the system is estimated separately on the two sides of #longdate("break_date"). The window
before the closure runs from the start of the sample to #longdate("prewar_end"), and the window after it from
#longdate("break_date"), or the first complete row after it, to #longdate("sample_end"). The date is fixed in advance
(@sec-break-method), so nothing in the comparison depends on a break having been found there.

In each window the trace test of @sec-vecm-method is applied to the dollar system in levels, and in logarithms where
every price is positive. That rules out logarithms in the earlier window on the calendar that keeps the day on which WTI
settled below zero. The trace test is applied at zero, one and two lagged differences and at the orders that the Schwarz and Akaike
criteria select, on the daily and on the weekly panel, and in the earlier window on both treatments of that day. The
window after the closure holds #num("split_n_post_daily", digits: 0) daily and #num("split_n_post_weekly", digits: 0)
weekly rows, so the rank found there is labelled descriptive wherever it is quoted: the asymptotic critical values do not
suit samples of that size. The correction of #cite(<reinsel1992vector>, form: "prose"), reported beside the
statistic, is only a partial remedy. A specification whose regressors in each equation take up most of the rows its
statistic is computed on is flagged as thin and reported, not dropped, because the pre-registered search over orders is
not capped to avoid it. After the closure #num("split_thin_post_weekly", digits: 0) of the
#num("split_specs_post_weekly", digits: 0) weekly specifications are flagged. The flag is a guide to the reader and not
a test.

Whatever the trace test finds, the error-correction model of the headline comparison imposes one relation in each
window, as the replication does. The estimates of adjustment in both windows are therefore conditional on a rank that the test
does not always support, and before the war it finds full rank (@sec-prewar). Full rank is also what stationary series produce, and the trace test can
reject too often when the series are persistent, so it is read with caution. In practice the headline keeps one relation for comparability with the
replication, and the test of weak exogeneity at rank two is run only in the setting of the reconciliation (@sec-reconciliation). Each window has its own cointegrating vector, because the two are
estimated apart, and the adjustment coefficients of the two windows are then the speeds of two spreads that need not be
the same. The comparison of @eq-z, which is the headline, uses each window's own relation. A second arm holds the vector
of the earlier window and estimates the adjustment after the closure at it, so that the two coefficients belong to the
same spread. It is reported beside the headline and does not replace it.

The same model is also estimated on rolling windows of #num("rolling_width", digits: 0) daily rows, as long as the sample
after the closure. The windows are laid back from the end of the sample #num("rolling_step", digits: 0) rows at a time, with the vector
estimated again in each window and, as a second arm, held at the pre-war one. Each estimate carries a studentised
bootstrap band, and windows that straddle the closure or hold the day on which WTI settled below zero are marked and
not dropped. Consecutive windows share rows, so the sequence is read as a description and not as a test of a trend
(@sec-rolling).

In the bootstrap of the comparison each window is simulated from its own fitted rank-one model. Its residual rows are resampled by the stationary
bootstrap, independently for the two windows, at the block length fixed in advance and with single rows,
#cnt("reconcile_boot_draws") draws each. The cointegrating vector is estimated again on every draw. The
statistic is the difference of the draws centred on the observed difference and scaled by its own standard
error. The interval for the difference is the 5th to 95th percentile of the draws, with no correction for the distance of the draws from the estimate, which is large in the weekly cell.
The bootstrap checks of the headline comparison are run only on the cells of
the headline specification: dollar prices in levels, two lagged differences, the negative day kept, at each frequency.
The three checks are the studentised statistic, the interval for the difference of the two
coefficients and the likelihood-ratio test that the coefficient after the closure is zero.
The other specifications carry asymptotic $p$-values, which are not corrected for the number of specifications tried.
Every specification is reported and none is picked.

Every cell and specification is estimated a second time with Shanghai crude priced in yuan, on the same rows, so that a
difference between the two currencies is the currency and not the sample. Brent and WTI stay in dollars. The statistic
$z$ is a ratio of an estimated difference to its standard error and does not depend on the units of Shanghai's price.
The cointegrating vector and the adjustment coefficients, by contrast, are in the units of their currency and are not compared
across currencies. The headline cell in yuan has its own bootstrap checks of the same kind. The dollar system is the
headline and the yuan system a check that never replaces it. Neither is
taken to measure the adjustment of the contract better: the dollar price combines a Shanghai settlement with a New York
noon rate (@ch-data), and the yuan price leaves out the currency in which the other two prices are quoted.

The strong form of the law of one price is tested inside the same system. The likelihood-ratio test of
#cite(<johansen1991estimation>, form: "prose") asks whether the single cointegrating vector equals the equal-weight
differential of a pair, Brent and Shanghai, Brent and WTI, or Shanghai and WTI, and is compared with a chi-squared
distribution with two degrees of freedom. A rejection is a statement about the vector and not about whether the pair is
cointegrated: a pair that the estimated relation leaves out is rejected as a matter of course. The three tests are
not corrected for their number. The test is run in dollars only. A price in yuan is the dollar price multiplied by
the exchange rate, which is well above one. An equal-weight restriction on a vector that includes it therefore rejects by
construction and says nothing about the market. Brent and WTI, both in dollars, need no second run.

// "Weiner" is the author of the 1991 and 1993 papers (the objection that cointegration is
// silent on the short run), not the Wiener measure; the heading names the objection so it cannot be misread.
=== What Cointegration Can and Cannot Establish about a Crisis <sec-weiner>

The strongest published objection to a cointegration design for this question is that of
#cite(<weiner1993reply>, form: "prose"). A market that is unified in the long run, he argued, says nothing about the
short run, which is the horizon of decisions in a supply disruption and is at most a few months
#cite(<weiner1993reply>, form: "normal", supplement: [pp. 225--229]). The exchange is set out in @sec-origins. Three
parts of the design answer it, and three limits remain.

First, the quantity estimated is the right one for the objection. The question is not whether prices converged during the
disruption, which a long-run relation cannot show. It is whether the error-correction structure changed:
whether Shanghai crude responds to a departure from its relation with Brent and WTI as quickly as it did
before. The adjustment
coefficient after the closure is estimated from the window after the closure itself, from #longdate("break_date") to
#longdate("sample_end"). It is therefore a statement about that window and not an inference from a long run. The window is
longer than the few months that Weiner takes as the relevant horizon, which also means that the estimate averages
the disruption with what followed it. That coefficient is conditional on a cointegrating
vector. The vector is itself estimated on the short window, so the comparison is repeated at the vector of the earlier
window (@sec-split), which makes no use of a long-run relation estimated after the closure. That earlier vector is itself shaped in part by the roll days of the earlier window (@sec-postbreak), so the arm fixes the spread without removing that dependence.

Secondly, the mechanism that Weiner gives (@sec-origins) is the basis of the hypothesis and not a refutation of it. When
the capacity that has not been disrupted is strained, a price difference no longer calls forth the supply response that
would remove it. The closure of the Strait of Hormuz is a disruption
to which that mechanism may apply. The design treats it as the reason to expect weaker adjustment after the closure,
which is the alternative that the headline comparison of @eq-z is built to detect.

Thirdly, the threshold model is the formal answer to the claim that arbitrage switches off. The band threshold
autoregression of @sec-threshold estimates the switch as a band of deviations inside which the spread does not revert.
The size of the band, in dollars per barrel, is the size of deviation beyond which the model allows the spread to revert, where reversion is detected at all.
Comparing the band before and after the closure bears on the short run. The band is weakly identified, however, and after the closure reversion outside it is found at only
#num("tarpost_t_out_sig", digits: 0) of the delays and not at the headline delay (@sec-band). The band is a description of how the
spread behaved and not a measured cost of arbitrage.

Three limits remain, and the results are read within them. The window after the closure is one regime containing one
event, so a difference between the two windows cannot be separated from anything else that changed on the same date. The
rank found there is descriptive, and the test of adjustment has little power in so short a sample, so a failure to reject
is not read as no change. And the absence of cointegration after the closure is not described as a fragmentation of the
market unless the threshold test also finds no mean-reverting outer regime, because a linear test has little power against a band of inaction (@sec-bands).

== Threshold Cointegration <sec-threshold>

The cointegration tests above treat adjustment as linear: a deviation from the long-run relation is corrected at
the same rate whatever its size. Where arbitrage is costly, adjustment can instead be absent inside a band of
deviations too small to pay for the trade and present outside it. A linear test applied to such a series
blends the two regimes. A failure to find cointegration in a short sample after the closure then has two
readings, a market that has fragmented and a test with little power against a non-linear alternative. The
threshold model is meant to separate them, where its own test of linearity rejects. It is the band TAR of
#cite(<balke1997threshold>, form: "prose"), estimated in the four steps of #cite(<fattouh2010dynamics>, form: "prose")
on the spread before the war. The spread is the deviation of Brent from its fitted relation with Shanghai crude
and WTI, so that the threshold is a number of dollars per barrel. Fattouh's own model has two regimes on the
signed spread and a delay chosen by the largest statistic, where the model here has a symmetric band and a delay
fixed in advance.

Let $s_t$ be the spread and $m$ the delay with which the market responds to it. The change in the spread is
regressed on its lagged level and on $k$ lagged changes, and the regression is allowed to differ with the position
of $s_(t-m)$ relative to two thresholds, $-theta$ and $theta$ (@eq-band). Inside the band the constant $c_0$, the slope
$rho_"in"$ and the lagged changes have their own values. Below and above it the two sides have each their own
constant, $c_-$ and $c_+$, and share the slope $rho_"out"$ and the lagged changes. The separate constants let a spread
that reverts to the edge of the band, and not to zero, be fitted, which is what a no-trade band implies. With one constant for both sides, the estimated threshold was biased upward in simulation. A test kept with the code checks that the separate constants recover a band planted in simulated data (@app-code).

$ Delta s_t = cases(
  c_- + rho_"out" s_(t-1) + sum_(j=1)^(k) gamma_j^"out" Delta s_(t-j) + u_t & "if" s_(t-m) < -theta,
  c_0 + rho_"in" s_(t-1) + sum_(j=1)^(k) gamma_j^"in" Delta s_(t-j) + u_t & "if" |s_(t-m)| <= theta,
  c_+ + rho_"out" s_(t-1) + sum_(j=1)^(k) gamma_j^"out" Delta s_(t-j) + u_t & "if" s_(t-m) > theta,
) $ <eq-band>

A random walk inside the band, $rho_"in" = 0$, with reversion outside it, $rho_"out" < 0$, is a partial unit root.
The $t$ statistics of the two slopes, $t_1$ inside and $t_2$ outside, are its test: the first does not reject a
unit root and the second does.

The procedure has four steps for each specification. The unit-root tests of the pre-registered rule are applied to
the spread. The linearity of the model is tested by the largest Wald statistic over the thresholds. The unit-root
statistics of the two slopes are computed at the estimated threshold. Wald tests then say which coefficients differ
between the regimes: the slope on the level, the lagged changes or only the constants. This matters because a
threshold effect confined to the constants is a shift in the level of the spread and not a change in how it adjusts.
The threshold is not identified when the model is linear, so none of these statistics has a standard distribution.
They are read against the bootstraps of #cite(<caner2001threshold>, form: "prose"), one simulating the series as
stationary and one as a random walk. The test of linearity and its decomposition take the larger of the two $p$-values, because the order of integration is unknown. The unit-root statistics of the slopes are read against the random-walk bootstrap alone, under which their null holds. The switching variable here is a level and not a lagged change as in their application, so the second is an
analogue of theirs and not their own. The $p$-values of these bootstraps are from independent draws; only the interval of the threshold is drawn both ways.
The spread is a least-squares residual whose coefficients carry no standard error, and the unit-root tests and the bootstraps of this section treat it as observed,
so their $p$-values are conditional on the estimated relation. The residual-based tests of the stationarity of the spread (Engle--Granger, Phillips--Ouliaris and Gregory--Hansen) use critical values that allow for the estimation. The search for breaks and the test of the closure shift,
by contrast, treat the spread as observed, as this section does.

The threshold is the value that minimises the residual sum of squares over #num("tar_grid", digits: 0) candidates
between the 10th and 90th percentile of $|s_(t-m)|$. This is the pre-registered trimming, and it keeps at
least a tenth of the observations inside the band and outside it. The number of lags is chosen once for each cell by the Akaike
criterion, as fixed in advance for this model, from at most #num("tar_kmax_daily", digits: 0) lags on daily data and
#num("tar_kmax_weekly", digits: 0) on weekly data. The choice is made on the linear model, because the rows of
the band model move with the threshold, and the Schwarz choice is reported beside it. Every delay is reported
and not only the one that fits best: 1 to #num("tar_daily_delays", digits: 0) on daily data, two trading weeks, and 1 to
#num("tar_weekly_delays", digits: 0) on weekly data. This holds in each of the eight cells formed by the frequency, the treatment
of the day on which WTI settled below zero and the currency of Shanghai crude. A delay of 1 makes the transition variable the lagged
level and assumes no delay in the response; it was fixed as the headline reading before any estimate was seen, and the
other delays stand beside it and are never substituted for it. A delay longer than the number of lags loses an
observation. An unrestricted version, with a threshold of its own on each side, is estimated as a descriptive point
estimate beside the symmetric one.

The interval for the threshold is the percentile interval of #num("tar_reps", digits: 0) draws of the threshold from the
fitted model. The model's residuals are resampled one at a time and, beside that, in blocks of mean length
#num("tar_block", digits: 0), because a long block can inflate the null distribution of a residual bootstrap. The
bootstraps are run for the two headline cells, daily and weekly with the negative day kept, and, as a check on the
daily one, for the three other daily cells. The three other weekly cells carry the estimates without them. A fitted model can be unstable, and its simulated series then leaves any plausible range.
A draw whose series passes #num("tar_runaway", digits: 0) times the range of the data is dropped and counted, and where
more than #num("tar_unreliable_pct", digits: 0) per cent of the draws are dropped the interval is marked as not
reliable. A widening of the band after the closure is claimed only where the intervals before and after do not
overlap and neither is marked as not reliable. No consistency result is known for the percentile bootstrap of an estimated threshold, so the intervals
describe the sensitivity of the estimate and are not exact statements of coverage.

The same model is applied to the spread after the closure. The relation of Brent to Shanghai crude and WTI is fitted on
the days up to #longdate("prewar_end") and applied, out of sample, to the days from #longdate("break_date"). The
threshold after the closure is then in the same dollars per barrel as the one before it, and the two can be compared. A
relation fitted on the later days would be a different object, with a threshold that could not be compared with the earlier one. Two arms are estimated. In
the first the spread is taken as it stands, so that the band is centred on zero, which is the model fixed in advance. In
the second the mean of the spread after the closure is subtracted first. A reader can then see how much of any
difference in the band is a shift in the mean and not a change in its width. The bootstrap is run on the first arm only.
Both currencies of Shanghai crude are estimated, the threshold being in dollars per barrel of Brent in either because
Brent is the dependent variable of the relation, and each currency is compared only with itself. No threshold is
estimated on weekly data after the closure, because the window holds too few weeks for a model with three regimes. The
number of observations in the smaller outer regime is reported with the results (@sec-band).

The band is read at every delay, on the intervals from independent draws and on those from blocks, and beside the
dispersion of the spread in each window. A more dispersed spread can produce a higher estimated threshold with no change
in the cost of arbitrage, so a higher threshold after the closure is not by itself a higher cost.

== Parts of the Design Added After the Fact <sec-posthoc>

Not everything in @ch-results was fixed in advance, and the difference matters for how it is read. The headline
specification of the replication, two lagged differences in dollar prices, follows the equation the study
replicated here prints, but it was chosen after a preliminary run had shown that it came closest to the published
statistics. The comparison before and after the closure carries that order into both windows, although the
Schwarz criterion selects a different order in each, and the pre-war residuals of the headline cell are serially
correlated (@sec-postbreak). The orders the two criteria select are reported beside it.

The reconciliation of the adjustment estimates (@sec-reconciliation) was designed before it was run, but several
of its parts were each added after earlier estimates had been seen:

- a third calendar, the thesis's own panel without the day on which WTI settled below zero;
- the estimates at a larger lag order, in logarithms and in yuan;
- the test with two long-run relations imposed, in the setting of #cite(<di2021shanghai>, form: "prose")\;
- the checks that leave out one observation or add dummies for the negative price;
- the residual diagnostics;
- the bootstrap.

They are checks on the estimates and not further tests with a known error rate.

The treatment of the threshold model after the closure was also added after earlier estimates had been seen. It covers the
reliability condition on a claim that the band widened, the flag on specifications that are thin, the three
further cells that carry the bootstrap and the arm that re-centres the spread after the closure. The reliability
condition makes a claim harder to reach, and the others add information beside the pre-registered reading and
replace none of it. The $p$-values of the threshold model's tests come from residuals resampled one at a time, and only
the interval of the threshold is also drawn in blocks, although the rules of @sec-rules set blocks for the bootstraps.
The widening of the band is reported on both kinds of interval, and the number of delays at which it stands is
reported beside the number at which the test of linearity also rejects. The checks of the headline comparison in @sec-postbreak were also added after the headline had been
estimated, and each first reproduces it. They test its residuals for serial correlation, use standard errors
robust to heteroskedasticity, take Shanghai from its main contract, move the split date and add dummies on
roll days beside a placebo. Part of the break analysis (@sec-break-method) was likewise added after the two
break searches had been run and read:

- the test of the shift at the known date of the closure, with its simulated reference, its placebo and its
  sub-windows;
- the simulation of how often the search places a break by chance near the closure, and near the invasion of
  2022;
- the tests of the stationarity of the spread;
- the spread with the roll gaps of Shanghai taken out;
- the critical values that allow for persistence.

In the risk chapter the refiner's tail was added on 11 November 2026, after the first tables had measured the holder's
tail only (@sec-hedging).

One element of the design was dropped and not added: the momentum variant of the threshold model, in which the
regime is decided by the latest change in the spread rather than by its level. It was not built, so the band model
alone is estimated.
