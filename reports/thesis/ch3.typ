#import "template.typ": ph, phcite, phref, phfig, phs, num, longdate

= Literature Review <ch-literature>

This chapter follows the question of whether the world crude oil market is one
market, from the 1991 to 1993 exchange over regionalisation (@sec-origins)
through cointegration studies (@sec-wave), threshold models (@sec-thresholds)
and structural-break tests (@sec-breaks-lit). It then turns to the two disputes over the
Shanghai contract before the closure and its use as a hedge (@sec-baselines), and
ends with what the
literature on the 2026 event leaves open (@sec-gap). Several of the sources were known to this thesis only from their abstracts, a working paper or a citing paper, and each such case is stated where it arises.

== Origins and the 1991 to 1993 Exchange <sec-origins>

The question this thesis puts to the 2026 closure can be seen in the data of the
paper that first tested it. The paper does not open from those data:
#cite(<weiner1991pool>, form: "prose") begins from Adelman's "one great pool" and
the policy cases that depend on it. Saudi Light, a Gulf grade, is one panel
of his tables. For that grade he reports the correlation of month-to-month
changes in landed prices between January 1980 and March 1987: 0.20 between the
United States and Japan, 0.52 between the United States and northern Europe, and
0.79 between northern and southern Europe
#cite(<weiner1991pool>, form: "normal", supplement: [p. 100]). He read the correlations as showing that, to a surprising extent, prices in
different regions do not move together
#cite(<weiner1991pool>, form: "normal", supplement: [p. 103]).

The question was not new, but it had not been tested. Adelman had described the
world oil market as one great pool, and Weiner observed that policy was often
made on the opposite assumption. The value of a release from a strategic
reserve, of diversifying suppliers and of the International Energy Agency's
emergency sharing scheme each depends on how regionalised the market is
#cite(<weiner1991pool>, form: "normal", supplement: [pp. 95--96]). He argued that
trade flows cannot settle the matter, since two regions can share a market
without trading so long as trade would become profitable when prices move
#cite(<weiner1991pool>, form: "normal", supplement: [pp. 96--97]). The evidence
had to come from prices.

He used two tools. The first was the correlation of month-to-month percentage
changes in landed prices. It was computed grade by grade, so that differences in quality
could not pass for regionalisation, and on changes rather than levels, because
the serial correlation of levels made cross-region correlations uninformative
#cite(<weiner1991pool>, form: "normal", supplement: [pp. 98--101]).
He chose a monthly horizon, since transport takes two to four weeks and long-term contract
prices adjust monthly, and conceded that the market might be integrated over three months but
not over one
#cite(<weiner1991pool>, form: "normal", supplement: [p. 99]).
The second was a switching regression borrowed from a study of wholesale
gasoline markets. It treats the price gap between two regions as equal to the
cost of shipping oil between them when the regions share a market, and as
smaller than that cost when they do not, and estimates both that cost and the
probability that the pair is regionalised
#cite(<weiner1991pool>, form: "normal", supplement: [pp. 103--105]). He reports
that on this measure 11 of 23 region pairs were in different markets more than
half the time, and 19 of 23 at least a quarter of the time. He was also open
about the limits of the estimates: the likelihood was often very flat, and at
most 96 monthly observations could not separate nonlinear models sharply
#cite(<weiner1991pool>, form: "normal", supplement: [p. 105]). His Table 2 as printed holds 20 pairs,
of which 10 and 16 meet those two conditions, so the counts in his text do not match his table. Two of the
probabilities in his Table 2, 1.07 and 1.14, exceed one, although he reports
that nearly all lie between zero and one
#cite(<weiner1991pool>, form: "normal", supplement: [pp. 105--106]).

Weiner suggested price discrimination as a possible reading of what he found,
pointing to the different pricing formulae Mexico used for buyers in the Far
East, Europe and North America
#cite(<weiner1991pool>, form: "normal", supplement: [pp. 101, 107]). Such pricing, he added, is possible only where the
regions are far enough apart for a price to move in one without resale in the other, and where
the crudes are imperfect substitutes in refining
#cite(<weiner1991pool>, form: "normal", supplement: [p. 101]). The strongest conclusion he drew from the correlations alone was that the market
is not perfectly unified, and he asked for the deeper analysis before calling it
fragmented #cite(<weiner1991pool>, form: "normal", supplement: [p. 103]).

#cite(<rodriguez1993test>, form: "prose") answered in a different framework.
Following Adelman's comment on Weiner's paper, they argued that regionalisation
matters for policy only if it gives sellers market power. Regionalisation should therefore, in their view, be
judged by the antitrust definition of a market: the smallest group of products
and the smallest area over which sellers could impose a significant and lasting
price rise. They read Weiner as defining regionalisation by a lack of trade in
specific crudes, a definition that they, following Adelman, called tautological. They also
held that treating each grade as its own product market made geographic markets
look small by construction
#cite(<rodriguez1993test>, form: "normal", supplement: [p. 122]).
Weiner's own paper says that changes in trade flows cannot tell
whether markets are unified and rests its evidence on prices, so the two accounts
of his method differ. His reply does not take up the charge. Rodriguez and
Williams tested instead whether four marker crudes, WTI, Brent, Alaska North Slope and Dubai, are cointegrated in the sense of
Engle and Granger (#cite(<engle1987cointegration>, form: "year")). Their test used the
method of Johansen (#cite(<johansen1988statistical>, form: "year"),
#cite(<johansen1991estimation>, form: "year")) on monthly spot prices from
January 1982 to December 1992
#cite(<rodriguez1993test>, form: "normal", supplement: [pp. 122, 126--127]). They could
not reject a unit root in any of the four, and found three cointegrating
relationships among them, which they took to support Adelman
#cite(<rodriguez1993test>, form: "normal", supplement: [p. 128]).

They added two arguments about arbitrage. Crudes are substitutes, so a gap
between two regions can be closed by a different crude from the one priced
there, which grade-by-grade comparisons cannot show
#cite(<rodriguez1993test>, form: "normal", supplement: [p. 124]). And transport
costs were small against prices: moving Mexican Isthmus from northern Europe to
the United States averaged 1.15 dollars a barrel against an average landed cost
of 28.90, so that a 5 per cent rise in the United States price would make
arbitrage likely. Together with substitution between crudes, which could close the gap even where the one priced
there could not, this meant, they argued, that no regional supplier could profitably raise its price to
a consuming region on its own
#cite(<rodriguez1993test>, form: "normal", supplement: [pp. 124--125]). They did
not claim to show that producers lack global market power, noting that a cartel
could exploit even a single great pool
#cite(<rodriguez1993test>, form: "normal", supplement: [p. 122]).

#cite(<weiner1993reply>, form: "prose") accepted that cointegration suits the
long-run market-power question the antitrust framing poses, and took their result
to imply long-run unity, but denied that this answered his own question. His
original paper, he restated, was motivated by short-term policy issues in supply
disruptions and energy security. For those, he argued, the relevant market is the economic
market, an area in which prices move together through arbitrage, and not the
antitrust market. A market that is unified in the long run says nothing about the
short run, which is the horizon of energy-security decisions and is at most a few
months. In a crisis the capacity that has not been disrupted is strained to its
limit, so marginal cost curves are vertical in the short run even where they are
flat in the long run. He added an objection to the evidence: the spot prices used were trade-press
assessments and not transaction prices (@sec-spot-prices), so that a relationship
between two of them can be an artefact of how prices are reported
#cite(<weiner1993reply>, form: "normal", supplement: [pp. 225--229]).
@tab-exchange sets the three papers side by side.

#figure(
  table(
    columns: (auto, 1fr, 1fr),
    align: (left, left, left),
    table.header(repeat: true, [Paper], [Evidence], [Reading]),
    [#cite(<weiner1991pool>, form: "prose")],
    [Correlations of monthly landed-price changes, six crudes, and a switching regression, five crudes, across four importing regions],
    [To a surprising extent, prices in different regions do not move together],
    [#cite(<rodriguez1993test>, form: "prose")],
    [Johansen test on four marker crudes, monthly spot prices, 1982 to 1992],
    [Three cointegrating relationships; supports one great pool],
    [#cite(<weiner1993reply>, form: "prose")],
    [A critique of the data and of the horizon, not a new test],
    [Unified in the long run, but silent on the short run; assessments can manufacture a relationship],
    table.hline(),
  ),
  caption: [The 1991 to 1993 exchange in three rows.],
) <tab-exchange>

The exchange left three things that this thesis inherits. The two sides answered
different questions, whether prices share a long-run relationship and whether a
shock in one region reaches another within months. The measurement problem
Weiner raised did not go away, since what is called a price depends on how it is
assessed. And a closure of the Strait is exactly the crisis case on which he
placed the weight. The thesis therefore asks the long-run question of futures settlement prices rather than trade-press assessments, which meets the
measurement objection in part. It goes some way towards the objection about the horizon by estimating how quickly, and above what
gap, prices correct towards the relationship, although benchmark futures are not the regional landed prices that Weiner studied.

== The Cointegration Wave <sec-wave>

Within three years the question had moved to the framework Rodriguez and Williams
used, and much of the work that followed asked whether the prices of similar
crudes share a stable long-run relationship.
#cite(<plante2019closer>, form: "prose") summarise that literature as having
found that oil prices tend to move together over time, that is, to be
cointegrated. #cite(<sauer1994measuring>, form: "prose") added cointegration
relationships to multivariate time-series models to ask how regionalised the
market for imported crude is, and reports results that support Adelman's
description. #cite(<gulen1997regionalization>, form: "prose") tested for
cointegration among the prices of fifteen crudes between 1980 and 1995, grouped
into three sets of similar quality, and concluded that the world crude market is
unified. A follow-up on weekly data reached similar conclusions
#cite(<gulen1999further>, form: "normal"). Sauer, Gülen, Kleit and Liu, Chen and
Wan are described from their published abstracts, which for Gülen and Kleit agree
with how Plante and Strickler and Fattouh report them. The full texts were not
available to this thesis.

Two later papers qualify that picture without overturning it.
#cite(<kleit2001regional>, form: "prose") replaced correlation-based tests with an
arbitrage-cost approach applied to light crude markets in the 1990s and found
substantial but mixed support for convergence. As
#cite(<fattouh2010dynamics>, form: "prose") reads him, markets had become more
unified as transaction costs fell, but important arbitrage costs remained
between them. #cite(<liu2013pool>, form: "prose") turned to China, testing
how its prices relate to four major crude markets with a nonlinear correlation
measure, a threshold error-correction model and a volatility model. They report
that the long-run relationship exists in one regime only, that international
prices pull China's back towards equilibrium and not the reverse, that volatility
spills over in one direction, from the benchmarks to China, and that the results
do not support the one-great-pool hypothesis. It is an early antecedent of this
thesis's concern with China, and it already points beyond a single linear
relationship.

The most recent contribution in this line changes the method as well as the data.
#cite(<gronwald2024efficiency>, form: "prose") do not test for cointegration at
all. They measure, over rolling windows, how far each of seven crude price series departs from a random
walk, and read similar behaviour across markets as integration.
The measure is the order of fractional integration, which describes how long a shock to a price persists and equals
one for a random walk. The degree of inefficiency rises in
extreme episodes and differs markedly across regions before 2006 and converges
afterwards. It is a departure from the
cointegration framework that complements it, and it places the Persian Gulf
among the regions examined.

Read together, these papers share a limit that the 1993 exchange had already
named: the cointegration tests of
Sauer and Gülen ask whether prices share a long-run relationship, not how fast
they correct towards it, which is the substance of Weiner's objection. Kleit's
arbitrage costs and the threshold model of Liu, Chen and Wan are the exceptions,
and the sections that follow start from them. The samples of these papers end before the 2026
closure, and a relationship estimated over one
long sample is also silent on whether it changed. The next two sections
address that with models in which adjustment depends on the size of the price gap, and
with tests that allow the relationship to break.

== Non-Linearity and Thresholds <sec-thresholds>

A linear error-correction model pulls a price gap back at the same rate whatever
its size. #cite(<balke1997threshold>, form: "prose") considered discontinuous
adjustment: when adjustment has fixed costs, movement towards equilibrium need not be
instantaneous or linear. They let the equilibrium error follow a threshold
autoregression that is mean-reverting outside a band and has a unit root inside
it. It is close in logic to Weiner's switching regression: inside the band the
gap is smaller than the cost of closing it, so nothing forces it to close.
#cite(<caner2001threshold>, form: "prose") supplied the inference. In a
two-regime threshold autoregression with a unit root, the Wald test for a
threshold has a nonstandard distribution and the unit-root test depends on
whether a threshold is present, so inference is based on a bootstrap
approximation, although asymptotic tests are also given
#cite(<caner2001threshold>, form: "normal"). Balke and Fomby are described from
their abstract and a 1992 working paper, Hammoudeh, Ewing and Thompson below
from their abstract only.

Two papers applied the idea to crude oil.
#cite(<hammoudeh2008threshold>, form: "prose") studied four benchmarks, WTI,
Brent, Dubai and Maya, with threshold models, and report a long-run equilibrium
relationship between them, with asymmetry in how prices return to it.
#cite(<fattouh2010dynamics>, form: "prose") is the closest to this thesis. He
used weekly differentials of ten crude pairs from January 1997 to October 2007,
563 observations, and the threshold unit-root tests of Caner and Hansen
#cite(<fattouh2010dynamics>, form: "normal"). The figures quoted are those of the working paper
that preceded the article. Pairs of similar quality were
stationary outright, and two of them showed small thresholds: \$0.25 for Sahara
and Bonny Light and \$0.32 for Maya and Lloyd Blend
#cite(<fattouh2010dynamics>, form: "normal"). Pairs of a light and a heavy crude
showed what he calls a partial unit root. The differential follows a random walk
below a large threshold and reverts above it: \$11.90 for Sahara and Maya,
\$13.30 for Bonny Light and Maya, \$11.70 for WTI and Maya and \$14.70 for WTI and
Lloyd Blend. For Sahara and Maya, most of the observations in the reverting regime
lie in the last years of the sample, when differentials varied most
#cite(<fattouh2010dynamics>, form: "normal").

He suggests that the threshold may reflect transaction costs, including those
of refining, and does not derive its size. Crudes of different quality, he notes, do
not compete directly, so their prices may evolve independently for a period.
He argued, however, that they cannot diverge without bound: refiners would take heavy
crude only if the discount to light crude compensates them for running less
suitable feedstock #cite(<fattouh2010dynamics>, form: "normal").

His result on futures contracts is the one most relevant to a contract like
Shanghai's, and it depends on quality as much as on the contract. Among pairs of
similar quality, a futures contract on one side goes with the disappearance of
the threshold from the adjustment: Sahara and Bonny Light, neither with a liquid contract, show the
\$0.25 threshold, WTI and Sahara are linear, and WTI and Bonny Light differ
across regimes only in the constant, not in the error-correction dynamics. For
pairs of different quality the picture is mixed. WTI and Maya, with a contract
on one side, keep their threshold of \$11.70 and their partial unit root, and he
writes that tradability does not change the dynamics when crudes of different
quality are involved. He then calls that conclusion one that cannot be
generalised, because Sahara and Dubai are linear, where Dubai has only an over-the-counter paper contract,
one traded privately between two parties rather than on an exchange. With contracts on both sides, WTI and Brent are
linear, and WTI and Dubai show threshold effects that come from the lagged
differences and not from the adjustment coefficient
#cite(<fattouh2010dynamics>, form: "normal"). He suggests that the absence of
threshold effects may reflect a highly tradable contract reducing transaction
costs and making arbitrage easier, so that adjustment is instantaneous.

Two things follow for this thesis. The first is that his results give no clear expectation. Brent against Shanghai crude is a pair of different quality
with an exchange-settled contract on each side. For light and heavy pairs
Fattouh finds thresholds of about twelve to fifteen dollars. For WTI and Brent
and for WTI and Dubai, with contracts on both sides, he finds no threshold in the
adjustment. And he says that his conclusion for pairs of different quality cannot
be generalised. The thesis therefore holds no prior on the size of the band. His thresholds are also on bilateral differentials, whereas the band here is on a weighted combination of three prices, so their size is at most a guide to an order of magnitude. A
threshold of that order before the closure would give a band against which a
post-closure estimate can be compared. No pre-war threshold at all would leave no band to widen,
and the threshold stage could ask only whether one appears afterwards. The second
is that a failure to find cointegration is ambiguous in a way the linear
literature did not allow for. If adjustment is nonlinear, a linear test over a
short sample may fail for want of power and say nothing about whether the market
fragmented (@sec-power). That is why the threshold stage asks whether the band has widened,
and not only whether prices cointegrate. Fattouh's sample ends in 2007, before the
Shanghai contract existed and before the shale boom, and none of his pairs
involves an Asian futures contract.

== The Structural-Break Branch <sec-breaks-lit>

A threshold and a structural break compete to explain the same thing, a
relationship that appears to weaken, and the break literature has to be read
against the threshold literature for that reason.
#cite(<gregory1996residual>, form: "prose") extended residual-based tests of the
null of no cointegration to allow one break of unknown date in the cointegrating
relationship, because an ordinary test loses power when the relationship has shifted.
The break can be a shift in the level of the relationship, a shift in its level with a non-breaking
trend, or a shift in both level and slope. The multiple-break counterpart is due to Bai
and Perron (#cite(<bai1998estimating>, form: "year"),
#cite(<bai2003computation>, form: "year")), who estimate several breaks at
unknown dates in a linear model, with a minimum segment length and a limit on
their number. Bai and Perron are cited for the method without a full reading.
The post-break window is under a tenth of the sample, and a search with the usual
trimming of 10 or 15 per cent cannot place a break in so short a tail. Gregory and
Hansen search break dates from 15 to 85 per cent of the sample
#cite(<gregory1996residual>, form: "normal"). The split at the closure is therefore
fixed in advance and the searches are a check on whether other breaks exist
(@sec-breaks).

The oil applications are few.
#cite(<caporin2019persistence>, form: "prose") tested WTI and Brent monthly
from 2000 to 2017 with breaks allowed, and report two, in February 2011 and
October 2014, around the rise of United States shale oil. They find that the two benchmarks were
cointegrated before the first, were not while the spread was wide, and had a
new long-run relationship, which includes shale oil output, once it closed.
They date breaks with unit-root tests that allow one and the test of Gregory
and Hansen. The account follows the authors' pre-print, not the published article.
#cite(<plante2019closer>, form: "prose") look at
differentials between crudes of different quality and find that many experienced
a break in or around 2008, after which their means and often their volatilities
fell. The same breaks distort the tests. They flag
a differential whenever some variant of the unit-root test fails to reject at 1
per cent, which happens for 4 of 38 differentials built from daily data, three of
them involving Urals with its short sample, and for 34 of 59 with monthly data.
Allowing a single break, and choosing the lag length by SIC, the test rejects in all of them
#cite(<plante2019closer>, form: "normal"). These are the figures of the working paper of
2019, which was published as an article in 2021. Their break search uses a sequential
test @bai1997estimating, with critical values from
#cite(<bai2003computation>, form: "prose") and a trimming parameter of 0.15. A break
can therefore pass for the absence of mean reversion, which is the failure this
thesis most needs to avoid.

#cite(<galay2019cointegrated>, form: "prose") is a further study of whether crude
prices are cointegrated, and its title, which ends in the co-movement of weekly
crude oil spot prices, places it with the cash-price literature. Yang and Zhou
cite it with Plante and Strickler as work on cash and not futures prices
#cite(<yang2020transmission>, form: "normal"). Fanelli et al., by contrast, cite it for
Brent, Dubai and WTI being cointegrated, which they describe as futures prices
#cite(<fanelli2026hmm>, form: "normal"). The paper was not available to this
thesis and is known only through those citations.

The closest design to this thesis is
#cite(<liao2026smooth>, form: "prose"). They take a known intervention date,
identify the cointegration rank and structure from a stable pre-intervention
sample, and then let the adjustment coefficients and the cointegrating vectors
evolve smoothly after it. Two tests accompany this: one of whether the post-intervention
parameters stay at their pre-intervention values, and one of whether they change
smoothly. They set it against the test of
#cite(<seo1998tests>, form: "prose") for structural change in an error-correction
model, which allows at most one change and may lose power when the change is
gradual. They also set it against the kernel framework of Phillips and co-authors, which lets
the cointegrating matrix be an unknown function of time but tests a parametric
null #cite(<liao2026smooth>, form: "normal"). They illustrate it with the
invasion of Ukraine on 24 February 2022, and their results suggest that the relationship changed
smoothly after the invasion #cite(<liao2026smooth>, form: "normal"). Their
simulations are a caution for a short post-intervention sample. In a simulated
system of two series with one cointegrating relationship and 200
post-intervention observations, the first test has an actual size of 0.101
against a nominal 0.05 and power of 0.252 against the smooth change simulated.
The second has a size of 0.084 and power of 0.127 against an abrupt break
#cite(<liao2026smooth>, form: "normal"). These are rejection rates for tests of
whether parameters are stable and whether a change is smooth, which cover the
adjustment coefficients and the cointegrating vector together. They are not the power of a test of the rank or of
a single adjustment coefficient, and give no figure for either. The post-break
sample here, #num("desc_n_post") daily and #num("desc_n_post_weekly") weekly observations, is smaller than the smallest
they report, and a failure to reject stability would not be evidence that the
market remained integrated.

== Shanghai Crude and the Two Contested Baselines <sec-baselines>

The SC contract was listed on the INE on #longdate("sc_first_date") as a
benchmark for medium sour crude, settled in yuan, and according to #cite(<di2021shanghai>, form: "prose") is deliverable
against seven grades that include Dubai and Shengli. The studies that have tested
whether it belongs to the same market as Brent and WTI disagree about two things.

The first is how many common stochastic trends link the series, which
@tab-rank sets out through the cointegration rank $r$ and the number of common
stochastic trends $N - r$ (@sec-cointegration). Each study applies a Johansen test
to a VAR of its series. A rank of $N - 1$, the most that
$N$ series integrated of order one can have, means every pair of the series is
cointegrated, with a single common stochastic trend.
#cite(<rodriguez1993test>, form: "prose") find it for four marker crudes,
#cite(<zanatta2025statarb>, form: "prose") finds it for four futures contracts
including Shanghai, and #cite(<fanelli2026hmm>, form: "prose") find only one
relationship among Brent, Shanghai and WTI, which leaves two stochastic trends.
#cite(<di2021shanghai>, form: "prose") find two among nine series. The studies
differ in frequency, sample and the set of series, so a disagreement between
them cannot be attributed to any one of those. The Zanatta result also rests on a
classification that is not clear-cut. His text reports p-values of the
DF-GLS test of 0.0097 for Dubai and
0.0191 for WTI and concludes that the series are non-stationary. The table of results in
that study, however, lists DF-GLS p-values of 0.0496, 0.0237, 0.0478 and 0.0162 for Brent, WTI,
Shanghai and Dubai, all below 0.05
#cite(<zanatta2025statarb>, form: "normal", supplement: [p. 44]). In his
table the ADF and PP tests fail to reject and the KPSS test rejects for all four
series, so the DF-GLS rejections conflict with them. Under the decision rule
of @sec-rules the result would be reported as ambiguous.

#cite(<fanelli2026hmm>, form: "prose") are explicit about what a cointegrating
vector estimated over one sample assumes. In standard cointegration analysis, they
write, the cointegrating vector is constant over time, whereas earlier work on
Brent and WTI documents breaks in it and a dependence on the time window. They therefore
model the spread as a regime-switching process whose hidden states stand for
different market regimes. That is where their baseline meets
this thesis: they allow for change through the dynamics of the spread, and this
thesis asks whether the relationship changed at a date fixed in advance. The
account of Fanelli et al. follows the arXiv preprint, version 3, and was not compared
with the published article.

#figure(
  table(
    columns: (auto, 1fr, auto, auto, auto, auto, auto),
    align: (left, left, left, left, right, right, right),
    table.header(repeat: true, [Study], [Series], [Sample], [Frequency], [VAR order], [$r$], [$N - r$]),
    [#cite(<rodriguez1993test>, form: "prose")], [WTI, Brent, Alaska North Slope, Dubai], [1982 to 1992], [Monthly], [4], [3], [1],
    [#cite(<yang2020transmission>, form: "prose")], [WTI, Brent, INE], [Mar to Jun 2018], [5-minute], [By AIC], [1], [2],
    [#cite(<di2021shanghai>, form: "prose")], [Nine, including SC], [Mar 2018 to Dec 2019], [Daily, 461], [4], [2], [7],
    [#cite(<fanelli2026hmm>, form: "prose")], [Brent, SC, WTI], [Mar 2018 to Jun 2023], [Weekly], [2], [1], [2],
    [#cite(<zanatta2025statarb>, form: "prose")], [Brent, SC, Dubai, WTI], [Mar 2018 to Mar 2025], [Weekly], [2], [3], [1],
    table.hline(),
  ),
  caption: [Reported cointegration rank $r$ and number of common stochastic trends
    $N - r$, by study, from Johansen tests as the authors report them. The VAR
    order is as each paper gives it: chosen by AIC and SIC for Rodriguez and Williams, by a Lagrange multiplier diagnostic
    for Zhang et al., and by SIC for Fanelli et al. and Zanatta; Yang and Zhou choose it by
    AIC and label their error-correction models VECM(1). Fanelli et al. (273 weekly observations) and Zanatta (358) split their data
    into a training portion, on which a model is fitted, and a final test portion held back to test it, and do not state unambiguously which enters
    the rank test, so only their dataset sizes are given.],
) <tab-rank>

The second dispute is whether Shanghai adjusts at all, which @tab-alpha sets
out, and it is the one the headline test is built on.
#cite(<fanelli2026hmm>, form: "prose") estimate an adjustment coefficient for
Shanghai of 0.419, significant at 1 per cent, against insignificant coefficients
for Brent and WTI. #cite(<yang2020transmission>, form: "prose") on five-minute
data reach the same ordering, with the error-correction term significant for INE
and not for WTI or Brent. But in INE daytime trading it is not significant at the
5 per cent level, and INE returns predict WTI and Brent returns instead, which
they read as China's market carrying more information in its own trading hours. Their paper was read here as the working paper that carries the text of the published article.
#cite(<di2021shanghai>, form: "prose") reach the opposite conclusion on daily
data: the restriction that Shanghai's adjustment coefficient is zero is not
rejected, so it is weakly exogenous, while it is rejected for Brent and WTI at the
5 per cent level.

#block(breakable: false)[#figure(
  table(
    columns: (auto, auto, 1fr, 1fr, 1fr),
    align: (left, left, left, left, left),
    table.header(repeat: true, [Study], [Data], [Brent], [WTI], [Shanghai]),
    [#cite(<fanelli2026hmm>, form: "prose")], [Weekly], [0.059 (0.151)], [0.063 (0.149)], [0.419\*\*\* (0.121)],
    [#cite(<yang2020transmission>, form: "prose")], [5-minute, 2018], [Not significant], [Not significant], [Significant, but not in INE daytime trading],
    [#cite(<di2021shanghai>, form: "prose")], [Daily, 461], [Rejects $alpha = 0$ (5.45, 5.46)], [Rejects $alpha = 0$ (4.40, 5.88)], [Does not reject (1.09, 1.22)],
    table.hline(),
  ),
  caption: [Reported findings on the adjustment coefficient $alpha$, which
    measures how strongly a series responds to the departure from the long-run
    relationship. Fanelli et al. report coefficients with standard errors in
    parentheses and three asterisks for significance at 1 per cent. Zhang et al.
    report the statistic of a test of $alpha = 0$ for each of two cointegrating
    vectors, and the words state whether it rejects at the 5 per cent level.
    Yang and Zhou report significance of the error-correction term only.],
) <tab-alpha>]

The studies differ in frequency, sample and calendar treatment, and each of the
three differences can be separated from the others. Zhang et al. carry the previous
trading day's observation forward where their nine series, from markets whose
trading times differ, are missing a day, which is the unbounded and unflagged carrying that
@ch-data does not allow #cite(<di2021shanghai>, form: "normal"). This thesis
separates the three in the reconciliation of @ch-results. That reconciliation also separates a
fourth: the one day, #longdate("wti_negative_settlement"), on which the front-month WTI contract settled at a negative price. The
panel built to replicate the study of #cite(<fanelli2026hmm>, form: "prose") omits that day (@sec-panel), and this thesis keeps it.

The use of Shanghai crude as a hedge has been studied less.
#cite(<ederington1979hedging>, form: "prose") set out the minimum-variance
approach to hedging that later work follows, for futures markets that were new at
the time. #cite(<di2021shanghai>, form: "prose") apply it to Shanghai crude with
a time-varying ratio from a multivariate GARCH model, hedging the spot price of the
Chinese grade Shengli. They report an effectiveness of #num("hedge_di_he_sc", digits: 2)
for the Shanghai contract, #num("hedge_di_he_brent", digits: 2) for Brent futures
and #num("hedge_di_he_wti", digits: 2) for WTI futures, so that Shanghai is the
better hedge of a Chinese grade. Their data end in December 2019, before the
closure. Their figures are therefore a point of reference for the pre-war hedge, although their exposure is Shengli spot and not the contract itself,
and say nothing about whether the hedge's effectiveness changed. The tests of the value-at-risk model that @ch-risk
applies, those of #cite(<kupiec1995techniques>, form: "prose") and
#cite(<christoffersen1998evaluating>, form: "prose"), come from the literature on
the validation of risk models and are set out in @sec-risk-background.

== The 2026 Event Literature and the Gap <sec-gap>

The closure has already produced a literature, and it asks what the price of oil
does to the rest of the economy. #cite(<kilian2026iran>, form: "prose") project
the price of oil under scenarios for the length of the closure and feed the
path into a monthly VAR of United States inflation and inflation expectations.
The price is that of WTI, and Brent stood above it before the war.
#cite(<dauphas2026bgvar>, form: "prose") follow the shock through a Bayesian
global vector autoregression of fourteen economies, with the Brent price taken as
given. #cite(<mertzanis2026inflation>, form: "prose") follows United States
inflation compensation through the war with a chronology of news and daily market
data. All three study the macroeconomic side of the shock, and none takes up
whether the benchmarks still move together.

The issue of the Oxford Energy Forum on the crisis discusses the Gulf benchmarks and the divergence between
physical and financial prices
#cite(<fattouh2026benchmarks>, form: "normal")
#cite(<tchilinguirian2026brentdubai>, form: "normal"). It is commentary and reports no
cointegration or error-correction analysis. The Energy
Information Administration reports that the Brent--WTI spread peaked at \$25 a
barrel on 31 March and attributes it to a larger rise in Brent
#cite(<eia2026q1prices>, form: "normal"), a description and not a test.

The integration literature asks whether crude prices form one market, and the
samples of the studies in @sec-baselines end before the closure: the latest,
#cite(<zanatta2025statarb>, form: "prose"), runs to March 2025. The tests that
allow a cointegrating relationship to change after a known date exist, and
#cite(<liao2026smooth>, form: "prose") apply them to the invasion of Ukraine
(@sec-breaks-lit). No study found in the searches made for this thesis, to October
2026, applies such a test to crude benchmarks around the closure, and a negative
cannot be proved. The thesis does not apply those tests either. The window after the closure,
#num("desc_n_post") sessions, is shorter than the 200 observations after the intervention in
the simulations of #cite(<liao2026smooth>, form: "prose"), where their tests already had little
power. It therefore compares estimates made on either side of the closure under rules
fixed in advance, and leaves a direct test to further work (@sec-future).

The event studies found therefore leave the relationship between benchmarks
unexamined, the integration studies stop before the event, and the known-date
tests have been applied to one earlier event. This thesis tests whether the structure
that linked Brent, WTI and SC changed at the closure: the adjustment
coefficients, the band of inaction in which deviations from the long-run
relationship are not corrected and, descriptively, the cointegration rank. The
split date is set by the event and not by a search of the data. The
thesis also separates, in @ch-results, the sources of the disagreement about
Shanghai's adjustment coefficient set out in @sec-baselines, and estimates the
band of inaction separately before and after the closure. Last, it asks whether a hedge of
Shanghai crude with Brent or WTI futures kept its effectiveness through the closure, and whether
a value-at-risk model fitted before the closure kept its coverage after it.
