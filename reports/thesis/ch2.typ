#import "template.typ": num, longdate

#let Cov = math.op("Cov")
#let Var = math.op("Var")

// Chapter 2 - Background. The event, the benchmarks and futures contracts, and
// every concept the later chapters use. A concept section states the concept
// and its formula only: no benchmark, contract, data choice or result of this
// thesis, which belong in the Data, Methodology and Results chapters. Every
// market fact carries a citation from refs.bib or a reference to the Data
// chapter; the dated chronology is @tab-chronology and is not repeated here.
//
// The section labels below exist in every build, so other chapters may
// reference them with @sec-... as well as the chapter as a whole with
// @ch-background.

= Background <ch-background>

This chapter sets out the background on which the rest of the thesis builds. It first describes
the closure of the Strait of Hormuz in 2026. Next come the three benchmarks the thesis compares, Brent,
WTI and Shanghai crude, and the futures contracts through which they trade, including how the
prices of successive contracts are joined into one series. It then explains what it means for two
markets to be integrated, and the statistical ideas used to judge every estimate. The models of the
later chapters follow in turn: unit roots, cointegration and the speed at which prices adjust,
structural breaks, and threshold models of a band within which a gap between prices is not corrected. It
closes with returns, hedging and the measures of risk used in @ch-risk.

== The 2026 Closure of the Strait of Hormuz <sec-event>

=== The Strait of Hormuz and Its Oil Trade

Oil loaded inside the Persian Gulf has only one way out by sea, and that way is the
Strait of Hormuz. The Strait lies between Oman and Iran and connects the Persian Gulf with the
Gulf of Oman and the Arabian Sea. It is deep and wide enough for the largest crude oil tankers
in the world. A tanker loading at a terminal inside the Gulf must therefore pass through it to
reach a buyer elsewhere @eia2026chokepoints.

The volume of this traffic is what makes the Strait matter. The United States Energy
Information Administration (EIA) reports that total oil flows through the Strait averaged
20.9 million barrels per day (mb/d) in the first half of 2025. Of that total, 14.7 mb/d was
crude oil and condensate, a very light liquid produced with natural gas, and 6.1 mb/d was
petroleum products. Put in proportion, this is the equivalent of about 20 per cent of global
petroleum liquids consumption and one quarter of the oil traded by sea. Saudi Arabia moves more
crude oil and condensate through the Strait than any other country. Oil is not the only cargo:
the Strait also carries liquefied natural gas (LNG), mostly from Qatar, at over 20 per cent of
global LNG trade @eia2026chokepoints.

Most of the oil that passes through the Strait goes to Asia. In the first half of 2025,
89 per cent of the crude oil and condensate went to Asian markets, and China, India, Japan and
South Korea together took 74 per cent @eia2026chokepoints. Little of this trade can avoid the
Strait. Two pipelines offer a route around it: the East-West line of Saudi Arabia and the Abu
Dhabi line of the United Arab Emirates. Together they could carry about 4.7 mb/d
@eia2026chokepoints. That is less than a quarter of the flow through the Strait, so rerouting
alone cannot replace the passage.

=== The 2026 Closure, Its Effect on Supply and Its Course

In 2026 Iran effectively closed the Strait to shipping, during its war with the United States
and Israel. The closure had two starting points: a day on which it took effect and a day on which
it was declared. The war began on 28 February 2026, when the United States and Israel started
military operations against Iran
#cite(<tchilinguirian2026brentdubai>, supplement: [p. 40]). The EIA dates the effective closure
of the Strait from that day @eia2026steo. The closure was declared two days later. On 2 March
Ebrahim Jabari, an adviser to the commander-in-chief of the Islamic Revolutionary Guard Corps
(IRGC), said according to Iranian state media that the Strait was closed. He added that the
Guards and the navy would set ablaze any ship that tried to pass @aljazeera2026closed. On
4 March an official of the IRGC navy said that the Strait was under the complete control of
Iran's navy, and the IRGC claimed that more than ten oil tankers had been targeted
@aljazeera2026control. In its first days, then, the closure was a declaration by Iran backed by
the threat of force against shipping.

The closure had two direct effects: it left ships idle, and it cut the output of the Gulf. The
first showed at sea. By 4 March about 3,200 ships were idle inside the Gulf and about 500 were
waiting outside it @aljazeera2026control. The second showed in production. The crude production
of the member states of the Gulf Cooperation Council (GCC) fell from 19.1 to 11.1 mb/d between
February and March 2026, and their exports of crude and refined products fell by 48 per cent
#cite(<fattouh2026shock>, supplement: [p. 16]). The EIA offers a second gauge of the loss. It estimates that output shut in by the closure peaked at 11.2 mb/d in May
@eia2026steo. This is a different measure from the fall in GCC production above.

The closure did not end in a single step. A ceasefire on 8 April eased it only in part. Iran
declared the Strait open on conditions, and shipping stayed mostly halted
@mertzanis2026inflation @fattouh2026shock. The next step came on 18 June, when the United States
and Iran signed a memorandum of understanding to end the conflict and open the Strait
@eia2026steo. @tab-chronology in @sec-chronology sets out the dated chronology of the window,
with the events after the memorandum.

== Crude Oil Benchmarks and Futures Contracts <sec-benchmarks>

=== Crude Oil Benchmarks

Crude oil is not one product. Grades differ in density, from light to heavy, and in sulphur
content, from sweet to sour. Light sweet grades normally trade above heavy sour ones
@fattouh2010dynamics. This variety raises a practical question: how does each grade get a price?
The usual answer is a benchmark, a widely traded reference price against which other crudes are
priced. A seller quotes a grade at a premium or a discount to the benchmark, so the grade needs no
price of its own. One crude can even be priced off different benchmarks for different buyers. In
1990, for example, the same Saudi crude was sold to Europe priced off Brent and to East Asia
priced off the average of Dubai and Oman @weiner1993reply. This thesis compares three
benchmarks, Brent, WTI and SC, and @tab-benchmarks in @sec-futures sets them side by side.

Brent is the name of two related prices. The first, Platts Dated Brent, is an assessment of
physical crude by the price-reporting agency Platts (@sec-spot-prices), which calls it the world's
most widely used physical crude oil benchmark, and
its basket holds six streams: five from the North Sea and, since 2 May 2023, WTI Midland, the
first stream from outside it @spglobal2023midland. The second is the Brent futures contract,
which traders use to hold a position in the price of Brent, and @sec-futures describes it. WTI
is of similar quality to Brent, light and sweet, but it is delivered at an inland hub, Cushing in
Oklahoma @pasula2023benchmark.

SC is the crude oil contract of the Shanghai International Energy Exchange (INE), which began
trading on #longdate("sc_first_date") @di2021shanghai. It was launched to build an Asian
benchmark for medium sour crude, and it is priced in Chinese yuan @yang2020transmission. The
crude it prices is not a single grade but a basket of grades, any of which can be delivered
against it, among them the Chinese grade Shengli and the Gulf crude Dubai @di2021shanghai. Dubai
is itself a sour crude @fattouh2010dynamics. Its price, too, rests on a basket: Platts assesses
it from a set of crudes that a seller can nominate, that is, name for delivery, against it
#cite(<tchilinguirian2026brentdubai>, supplement: [p. 40]).

=== Futures Contracts and Settlement Prices <sec-futures>

A buyer and a seller of a commodity may wish to agree on a price long before the goods change
hands. A futures contract makes such an agreement on an exchange. It is an agreement to buy or
sell a standard quantity of a commodity in a named future month at a price fixed today, and the
exchange lists one contract for each delivery month. The party that agrees to buy holds a long
position, and the party that agrees to sell holds a short position @hull2017options. Producers
and consumers use futures to fix a price in advance, which is called hedging. Traders use them to
take a view on the price. Of the months listed, the contract nearest to delivery, the front
month, is usually the most traded. It was so in the first months of the crude contract of the
INE @yang2020transmission, although a later contract can become the most traded.

An open position has to be given a value every day, not only when it is closed. For this, at the
end of each trading day the exchange publishes a settlement price for every contract. It is the
official price of the day, at which open positions are valued. Each position gains or loses the
change in the settlement price from one day to the next, a practice called marking to market
@hull2017options. How the settlement price is set is left to each exchange, which applies its
own rule to the day's trading. The settlement price of the Brent contract on the Intercontinental Exchange (ICE) is the weighted
average price of trades during a two-minute period from 19:28 London time @ice2026brent. The INE
settlement of the SC contract, by contrast, is the volume-weighted average of all the trades of
the trading day @ine2024crudemanual. The rules differ in the period of trading they cover. A
settlement is therefore a price struck over a particular period, not the price at the close.
@sec-contract-mechanics gives the rule of INE, and @sec-panel notes that the settlements of the
three contracts are struck at different clock times.

A contract does not trade forever. Each one stops trading at its expiry, a day fixed by the
exchange's rules. For the ICE Brent contract this is the last business day of the second month
before the contract month @ice2026brent. Most positions are closed before expiry, so that no oil
changes hands @hull2017options. A position still open at expiry is settled in one of two ways.
A physically delivered contract obliges its holder to deliver or take delivery of the crude
itself. WTI, which trades on the New York Mercantile Exchange (NYMEX), is delivered in this way
at Cushing @pasula2023benchmark. The Shanghai contract is delivered too, in any grade of its
basket @di2021shanghai. A cash-settled contract instead pays, in money, the difference between
the agreed price and a reference price. Put as a formula, a long position opened at the price
$F_0$ and closed at expiry at $F_T$ gains $F_T - F_0$ per barrel: a gain if the price has risen
over the life of the position, a loss if it has fallen. In a cash-settled contract $F_T$ is the
reference price on the last day. The ICE Brent contract allows both routes. Its holder may
deliver by an exchange of futures for physical (EFP), which swaps the futures position for a
physical cargo, or may cash settle against the ICE Brent Index, a reference price that the exchange publishes, for the last
trading day @ice2026brent. The Brent series analysed in this thesis is a related contract on NYMEX,
which is settled in cash against the ICE contract (@sec-sources).

#figure(
  text(size: 9pt, table(
    columns: (auto, 1fr, auto, auto, auto),
    align: left,
    table.header([Benchmark], [Crude priced], [Exchange], [Currency], [At expiry]),
    [Brent], [Light sweet crude: North Sea grades and, since 2023, WTI Midland], [ICE], [US dollar],
      [Cash settlement or EFP delivery],
    [WTI], [Light sweet US crude at Cushing, Oklahoma], [NYMEX], [US dollar],
      [Physical delivery at Cushing],
    [SC], [Medium sour crude: a basket of deliverable grades including Dubai],
      [INE], [Chinese yuan], [Physical delivery],
    table.hline(),
  )),
  caption: [The three crude oil benchmarks and the futures contracts through which they trade.],
) <tab-benchmarks>

The table draws on #cite(<fattouh2010dynamics>, form: "prose"),
#cite(<pasula2023benchmark>, form: "prose"),
#cite(<di2021shanghai>, form: "prose"), #cite(<ice2026brent>, form: "prose") and @sec-sources.

=== Contract Rolls and Continuous Price Series

A study of prices over several years needs one unbroken history, yet no single contract trades
for long, because each expires. The remedy is a continuous series: one price history assembled
from the successive contracts of a benchmark. It follows one contract and then switches, or
rolls, to the next. The day of the switch, the roll day, is set by a rule of whoever builds the
series. Two series for the same benchmark can therefore roll on different days.

To see what a roll does to the series, it helps to set the contracts side by side. The prices of
the contracts for successive delivery months, set against the month, form the term structure, or
forward curve. When later months are dearer than nearer ones the market is in contango; when
nearer months are dearer, as they tend to be when supply is tight, it is in backwardation
@hull2017options. On the roll day the two contracts trade at different prices, because they are
claims on oil at different dates. The assembled series therefore jumps even if nothing happened
in the market. The size of the jump is the roll gap
$ g_tau = (F^"new"_tau - F^"old"_tau) / F^"old"_tau, $
the difference on the roll day $tau$ between the settlement prices of the next contract and of
the expiring one, as a share of the expiring one's price. The gap is positive in contango, where
the next contract is the dearer one, and negative in backwardation. A large gap means a large
step in the series. Such a jump can look like a shock or the start of a new regime, although it
comes from the change of contract alone.

The benchmarks add a second complication. The three of them roll on different schedules, so on
a given day their front contracts can be for different delivery months. The difference between
two of their prices then mixes two points of the curve. It can change when the shape of the
curve changes, although the price of oil for any given date has not.

The builder of a series must also decide which contract to follow. A continuous series can
follow the contract nearest to delivery, which is called a front-line series, or the most traded
contract, the main contract. The two differ when the most traded contract is not the nearest, as
was often the case for the Shanghai contract later in its life (@sec-contract-mechanics). A
series that follows the main contract switches to a later month whenever trading moves there.
Part of its movement is then a movement along the curve, not a change in the price of oil for a
given date.

Each roll thus leaves a step, and the step can be handled in three ways. The first is to leave
it in the series. The second is to back-adjust the history, scaling every earlier price by the
gaps of the rolls that came after it, so that the series has no step. With rolls on the days
$tau_1 < tau_2 < dots$ and the last day of the sample as the anchor,
$ tilde(p)_s = p_s product_(k: tau_k > s) (1 + g_(tau_k)), $
where $p_s$ is the price as traded on day $s$. In words, each price is multiplied by one plus the
gap of every roll that comes after it, so the earliest prices carry the most adjustments. The
anchor, the day whose price is left as traded, can be any date, and prices after it are then
divided by the gaps in the same way. The third way is to leave the days on which a contract rolls
out of the calculation.

Which way is chosen matters more for some methods than for others. Back-adjusting changes every
price before the last roll, so it alters a price level. It leaves every percentage change from one
day to the next as it was, except on the roll day, where it removes the gap. An additive version,
which shifts earlier prices by the gaps in dollars, keeps the changes in dollars instead. A
method that works with price levels is therefore affected by the choice, and one that works with
day-to-day changes is affected only on the roll days.

=== Futures Prices and Assessed Spot Prices <sec-spot-prices>

A futures price is the price agreed today for delivery on a named future date. A spot price, by
contrast, is the price of a physical cargo for prompt delivery. The two are linked. A futures
contract settles at expiry against a spot or reference price, so the futures price moves towards
the spot price as expiry approaches @hull2017options. The difference between the two is the
basis.

Spot prices are not all observed in the same way. A spot price is either a record of trades or
an assessment. Many are assessments by price-reporting agencies, which form a price from the
quotes they collect and do not record transactions as such. #cite(<weiner1993reply>, form: "prose")
describes spot prices built as averages of dealers' bid and ask quotes. An agency may then quote
one grade at a fixed difference from another, as in his example of Dubai at Brent less \$1.50 a
barrel. He warns that a relationship between two such series can then be an artefact of the
reporting process: the agency, not the market, may have tied them together. A futures settlement
price is different. The exchange sets it by a rule from trades in a standard contract, as the
rules of the ICE and the INE in @sec-futures show, and not from an agency's reading of quotes.

Two facts about Dubai in March 2026 show what an assessment can hide. The first is that an
assessed price can change with its method. As the disruption of shipping blocked nominations,
Platts cut the basket of crudes eligible for the Dubai assessment from five to two
#cite(<tchilinguirian2026brentdubai>, supplement: [p. 40]). The crude that the assessment
describes therefore changed, whatever happened to the price of oil. The second is that physical
and paper prices of one crude can diverge. The paper price here is the Dubai swap for the second
month ahead, a contract that settles in cash against the Dubai price, and the premium of physical
Dubai cargoes over it peaked in March #cite(<tchilinguirian2026brentdubai>, supplement: [p. 41]).
Whether prices set in such different ways and places still move as one market is the question of
the next section.

== Market Integration and the Law of One Price <sec-market-integration>

This section sets out what it means for two prices to belong to one market. It covers, in turn,
the law of one price and the arbitrage that enforces it, integration as a long-run relation
between prices, the band that transaction costs create around that relation, and what the
fragmentation of a market would mean.

=== Arbitrage and the Law of One Price

When a good sells for less in one place than in another, someone can buy it where it is cheap and
sell it where it is dear. Doing so to earn a riskless profit is called arbitrage
@hull2017options. Traders, shippers and refiners who can move a good between two places do this
whenever the gap between the prices exceeds the cost of moving it. In doing so they raise the
price where it is low and lower it where it is high.

The law of one price describes where this process ends. The same good, of the same quality and
for delivery at the same time, sells at the same price in two places, once the prices are in one
currency and one unit and the cost of moving the good between them is allowed for
@protopapadakis1983spot. In symbols, let $y_(1t)$ be the price at time $t$ in the place that
imports the good and $y_(2t)$ the price in the place that supplies it. Let $c_1$ be the cost of
moving one unit from the second place to the first. The law then says
$ y_(1t) = y_(2t) + c_1. $
In words, the price in the importing place equals the supplier's price plus the cost of bringing
the good over. This is the strong form of the law.

Two goods that differ in quality are not the same good, so for them the law can hold only in a
weak form. If such goods are close substitutes, a gap between their prices can still be closed,
in a different way: buyers switch from the dearer good to the cheaper one. The two prices, now
those of two different goods, are then tied by
$ y_(1t) = a + b thin y_(2t), $
in which the weight $b$ need not be one. The constant allows for a lasting difference between the
two prices, and the weight lets the first price move by more or by less than the second.

The law has two limits. First, it holds exactly only where arbitrage is active. Moving the good
costs something, so a small gap earns nothing and survives, as @sec-no-arbitrage-band sets out.
Second, arbitrage takes time, because moving a good between distant places does. A gap can
therefore persist for at least as long as the journey takes.

=== Integration as a Long-Run Price Relation

Arbitrage links prices in two places. The next question is how to tell whether two places form
one market. #cite(<weiner1991pool>, form: "prose", supplement: [p. 96]) defines a market as
unified if a change in supply or demand among any of its participants registers among all buyers
and sellers, and he uses unified and integrated for the same thing. Unified does not mean that
prices are equal: a rise in one region of a unified market is a rise of the same proportion in
every region #cite(<weiner1991pool>, supplement: [p. 98]). Nor, he argues, is trade the test.
Two regions can be one market with no trade between them, if trade would start when their prices
diverged #cite(<weiner1991pool>, supplement: [p. 97]).

If a change registers everywhere, the prices move together, so integration can be read from the
relation between prices. The difficulty is that the prices of traded goods wander over time. The
practical question is therefore whether the gap between two of them stays within bounds, however
far each price drifts. Two walkers joined by an elastic cord can wander anywhere, but never far
from each other, since the further apart they stray the harder the cord pulls. The relation that holds between the prices on average over the long run is the weak form,
$y_(1t) = a + b thin y_(2t)$. The amount by which the first price departs from it is the
spread
$ s_t = y_(1t) - a - b thin y_(2t). $
A positive spread means that the first price is above the relation, a negative one that it is
below. Prices are integrated in this sense if the spread keeps returning to a stable level and
does not wander without limit. The statistical form of the idea, cointegration, is set out in
@sec-cointegration.

Integration also has a horizon, because prices take time to adjust. A market integrated over a
short period is integrated over a longer one, but not the reverse. Where prices are set by
contracts that reprice infrequently, for example, a market can be integrated over a long period
and not over a short one #cite(<weiner1991pool>, supplement: [p. 99]).

=== Transaction Costs and the No-Arbitrage Band <sec-no-arbitrage-band>

The cost of moving a good also shapes how prices adjust. Moving a physical good from where it is
cheap to where it is dear has costs of carriage: shipping, insurance, losses in transit, duties
and tariffs @fattouh2010dynamics. Suppose that moving a unit costs $c_1$ from the second place to
the first and $c_2$ the other way. Arbitrage then earns nothing while the price gap stays within
$ -c_2 <= y_(1t) - y_(2t) <= c_1, $
which is the no-arbitrage band @obstfeld1997nonlinear. The upper edge is the cost of shipping
towards the first place and the lower edge the cost of shipping away from it. A gap between the
two edges cannot pay for a trip in either direction.

The band is easier to describe by its centre and its width. It has half-width
$theta = (c_1 + c_2) / 2$ around its centre $a = (c_1 - c_2) / 2$. With the weight set to one and the spread
$s_t = y_(1t) - y_(2t) - a$ measured from that centre, the band is $abs(s_t) <= theta$. Once the
spread leaves the band, arbitrage earns $abs(s_t) - theta$ per unit, which is the part of the gap
that the cost of moving the good does not absorb.

The band changes how a gap behaves. Inside it, arbitrageurs do not act, so the spread can drift
without any force on it. Outside it, arbitrage pulls the spread back. A thermostat behaves alike,
idle within a range of temperatures and active only outside it. A gap is therefore not corrected
at one rate whatever its size, which is why the models of adjustment in @sec-cointegration are
extended to thresholds in @sec-bands. Threshold models take a gap inside the band to be what costs
of carriage imply, with adjustment only beyond it @fattouh2010dynamics @obstfeld1997nonlinear.

This matters for measurement. If prices adjust only once a gap exceeds the cost of carriage, the
correlation of two prices says little about how closely their markets are tied, and the cost of
arbitrage between them is the better measure @kleit2001regional. Finally, the band is wider the
dearer it is to move the good in either direction, as $theta = (c_1 + c_2) / 2$ shows. Since the
costs change, so can the band.

=== Market Fragmentation <sec-market-fragmentation>

Integration can also be lost. A market is fragmented, or in Weiner's word regionalised, when a
change in one place no longer registers in the others #cite(<weiner1991pool>, supplement: [p. 96]).
The idea applies to any good or asset that is priced in more than one place. In terms of the
spread, fragmentation can happen in three ways. First, the link can break: no weights and no
constant keep the spread within bounds, and the prices drift apart. Second, the adjustment can
weaken: the spread still returns to its level but more slowly, because a smaller share of the gap
is closed in each period. Third, the band can widen, so that larger gaps persist before arbitrage
acts. In the picture of the two walkers, the cord can snap, pull more weakly, or hang slack over a
longer stretch before it pulls at all.

Fragmentation follows from a barrier to moving the good or asset, such as a restriction on trade
or shipping or a control on the movement of capital, or from sellers pricing differently in each
place. A cut in what one place can supply does not by itself fragment a market. While the places
stay linked, the cut registers in every price, which is integration in Weiner's sense
@weiner1991pool. It fragments the market only where it also removes the trade or the substitution
that linked the places. Each cause can be partial or temporary, so that a market fragments for a
period and then integrates again.

The patterns point to causes, but not one to one. A broken link is what a good that cannot be
moved at all would produce. A wider band is what costlier arbitrage would produce, and in a model
that ignores the band, costlier or slower arbitrage can show instead as weaker adjustment. Differences in pricing between places can persist only where buyers cannot resell
between them and the goods are not close substitutes. Otherwise a buyer charged more would turn
to the cheaper place or to the substitute.

One case remains ambiguous. A gap that is not corrected may be a gap inside the band of an
integrated market, where arbitrage would not pay, or a gap in a market where arbitrage has
stopped. The size of the gap alone does not tell the two apart.

Each pattern has its own test. Whether the link holds is tested by cointegration
(@sec-cointegration). Whether the adjustment has weakened is tested by comparing the adjustment
coefficients, or the half-lives, estimated on either side of a date (@sec-cointegration,
@sec-inference). Whether and where the relation changed is located by tests for structural breaks
(@sec-breaks). The band is estimated by threshold models (@sec-bands), which also separate a wider
band from weaker adjustment.

== Statistical Inference <sec-inference>

This section sets out the statistical ideas used to judge how far an estimate can be trusted.
It covers estimators and standard errors, tests and $p$-values, confidence intervals, the
likelihood-ratio and Wald tests with the information criteria, standard errors that allow for
changing variance and serial correlation, and simulation and the bootstrap. It ends with tests of
counts, the problems of many tests and of single observations, and the limits that a short sample
sets on all of them. These ideas are standard, and
#cite(<hamilton1994time>, form: "prose") treats them at length for time series. Whether a spread
keeps returning to its level is judged from one finite sample, which is why these tools come before
the models. The symbols of this section are its own: $alpha$ here is a significance level and
$theta$ any parameter under test, not the adjustment coefficients and the band of other sections.

=== Estimators and Standard Errors

A sample is only one of many that could have been observed, so any number computed from it
carries some uncertainty. Measuring that uncertainty starts from the idea of an estimator. An
estimator is a rule that turns a sample into a number, such as the sample mean
$ overline(x) = 1 / T sum_(t=1)^T x_t, $
and the estimate is the number that the rule gives on the sample at hand. Had the sample been
different, the estimate would have been different. Applied to every sample that could have
occurred, the rule would give a range of values. Those values, with how often each would occur,
form its sampling distribution.

Two summaries describe such a range of values. The variance is their average squared deviation from
their mean. The standard deviation is its square root, and so it is measured in the units of the
values. The standard error is the standard deviation of the sampling distribution, estimated from
the one sample available. It is the basic measure of how precise an estimate is: a small standard
error means that other samples would have given much the same number. For the mean of $T$
independent observations with standard deviation $sigma$,
$ "se"(overline(x)) = sigma / sqrt(T), $
with $sigma$ replaced by its estimate. Precision therefore grows only with the square root of the
sample length, so that a sample four times as long halves the standard error.

Two further properties say whether an estimator aims at the right target. An estimator is
unbiased if its sampling distribution is centred on the true value, so that its errors average out
across samples. It is consistent if that distribution concentrates on the true value as the
sample grows. The two properties are distinct: an estimator can be consistent and still biased in
a sample of moderate size.

Many questions concern not one variable but how two move together. The estimators of the later
sections relate one variable to another, and they rest on the covariance of the two. Two
variables move together to the extent that their covariance, $"Cov"(X, Y)$, the average product
of their deviations from their means, is positive. Divided by the product of the two standard
deviations, the covariance becomes the correlation, which lies between $-1$ and $1$. The variance
of a difference depends on the covariance,
$ "Var"(X - Y) = "Var"(X) + "Var"(Y) - 2 "Cov"(X, Y), $ <eq-var-diff>
so the more two variables move together, the less their difference varies.

One way to relate one variable to another is a straight line. Least squares fits a
line $y_t = a + b x_t + e_t$ by choosing $a$ and $b$ to make the sum of the squared residuals
$e_t$ as small as possible. The residuals are the parts of $y_t$ that the line leaves unexplained.
The slope that least squares finds is the sample covariance of $x_t$ and $y_t$ divided by the
sample variance of $x_t$. The share of the variance of $y_t$ that the line explains is the $R^2$.
If the shocks are independent with a constant variance $sigma^2$, estimated from the residuals,
the standard error of the slope is
$ "se"(hat(b)) = sigma / sqrt(sum_t (x_t - overline(x))^2). $
The slope is therefore estimated more precisely when the shocks are small and when $x_t$ spreads
widely around its mean. The shocks of the model are not observed. The residuals stand in for
them, so the checks of a model are checks on its residuals.

=== Hypothesis Tests and p-Values

An estimate on its own cannot say whether a coefficient really differs from some value or only
appears to by chance. A test is built to answer that question. It starts from a null hypothesis,
a precise statement such as "the coefficient is zero", and an alternative that holds if the null
does not. A test statistic is computed from the sample. Its distribution if the null were true is
known, exactly or approximately, and this is what allows the observed value to be judged. The most
common is the $t$ statistic,
$ t = (hat(theta) - theta_0) / "se"(hat(theta)), $
the estimate minus its value $theta_0$ under the null, divided by its standard error. It counts
how many standard errors separate the estimate from the value that the null claims. In a large
sample it is approximately standard normal, the bell-shaped normal distribution with mean zero and
standard deviation one, when the null is true.

The null is rejected when the statistic falls in a region that it would reach only rarely if the
null were true. How rarely is the significance level $alpha$, conventionally 5 per cent, and the
edge of the region is the critical value. The $p$-value is the
probability, computed as if the null were true, of a statistic at least as extreme as the one
observed. A small $p$-value thus marks a result that would be surprising under the null, and the
null is rejected at level $alpha$ when the $p$-value is below $alpha$. The $p$-value is not the
probability that the null is true.

Where the rejection region lies depends on the alternative. Against "the coefficient is not
zero", a value far out in either tail counts against the null. The 5 per cent is then split
between the two tails, and for a standard normal statistic the critical values are $-1.96$ and
$1.96$. Against "the coefficient fell", only one tail counts, and the critical value is $1.645$
@hamilton1994time. A one-sided test has more power against the direction it names, that is, a
better chance of detecting a departure in that direction, and none against the other. The
direction must therefore be fixed before the estimates are seen.

A test can go wrong in two ways. Rejecting a true null is a Type I error. Its probability is the
size of the test, which equals the significance level when the distribution of the statistic is
right. Failing to reject a false null is a Type II error. The power of a test is the probability
of avoiding it: the chance of detecting a departure from the null that is really there. Power
rises with the size of the departure and with the number of observations. Because power can be
low, a failure to reject does not show that the null is true. It shows only that the sample
cannot tell the null apart from the alternatives near it, a point that @sec-power takes up for
short samples.

Two estimates of the same quantity, $hat(theta)_1$ and $hat(theta)_2$, from samples that do not
overlap are compared through their difference. If the two estimates are treated as independent,
their covariance is zero. By @eq-var-diff the standard error of the difference is then the square
root of the sum of the two squared standard errors, so that
$ z = (hat(theta)_1 - hat(theta)_2) / sqrt("se"_1^2 + "se"_2^2) $
is approximately standard normal if the two quantities are equal. A large value says that the gap
between the estimates is large compared with the uncertainty in both. Estimates from
adjacent windows of one series, the second beginning where the first ends, are only approximately
independent. Estimates from overlapping windows share observations and are correlated, and the
formula then misstates the standard error of their difference.

=== Confidence Intervals

A test gives a verdict on a single value. An interval instead reports an estimate together with
its precision, as a range around it. In a large sample, a 95 per cent confidence interval is
$ hat(theta) plus.minus 1.96 thin "se"(hat(theta)), $
and a 90 per cent interval is the estimate plus or minus 1.645 standard errors. The level
describes the procedure and not one interval. Across repeated samples, intervals built in this
way contain the true value 95 times in 100. A given interval either contains it or does not.

An interval and a test are two views of the same calculation. A value outside the 95 per cent
interval is rejected by a two-sided test at 5 per cent, and a value inside it is not. Intervals
can also compare two estimates, but the comparison runs only one way. If two independent
estimates have intervals that do not overlap, their difference is significant at the level of the
intervals. Yet two intervals that overlap can still differ significantly. For intervals that have their
stated coverage, requiring them to be disjoint is therefore a stricter standard than testing the
difference.

Some quantities are computed from an estimate rather than estimated directly. When such a
quantity rises steadily, or falls steadily, as the estimate rises, its interval needs no new
calculation. It is the interval of the estimate with both ends converted. This works because a
value lies between the ends of one interval exactly when its converted value lies between the
converted ends, although a falling conversion swaps which end is the lower.

=== Likelihood-Ratio Tests, Wald Tests and Information Criteria

Some models are estimated by maximum likelihood and others by least squares. The likelihood is
the probability, or the density, of the observed sample, read as a function of the parameters.
For each possible set of parameter values, it says how probable the data actually observed would
have been. The maximum-likelihood estimates are the parameter values that make the observed
sample most probable. The two methods need not disagree: when the shocks of a linear regression
are normal, least squares and maximum likelihood give the same coefficients.

A restriction on the parameters, such as setting a coefficient to zero, can be tested in two
ways. The likelihood-ratio (LR) test estimates the model with and without the restriction and
compares the two fits,
$ "LR" = 2 (ell_"u" - ell_"r"), $
where $ell_"u"$ and $ell_"r"$ are the maximised log-likelihoods without and with the
restriction. The statistic measures how much fit the restriction costs. A restriction that costs
little fit gives a small statistic. When the null is true, in a large sample, the statistic
follows a chi-squared distribution with one degree of freedom for each restriction. That is the
distribution of the sum of that many squared independent standard normal variables.

The Wald test takes the other route. It estimates only the unrestricted model and asks how far
the estimate lies from the restricted value, measured against its standard error. For a single
restriction it is the square of the $t$ statistic,
$ W = ((hat(theta) - theta_0) / "se"(hat(theta)))^2. $
In a regression it can also be computed from the sums of squared residuals with and without the
restrictions, $W = T ("SSR"_"r" - "SSR"_"u") slash "SSR"_"u"$, which covers several restrictions
at once. Like the LR statistic, it is then approximately chi-squared with one degree of freedom for
each restriction.

A difficulty arises where a parameter exists only under the alternative, as the date of a break
(@sec-breaks) or the edge of a band of inaction (@sec-bands) does @davies1977hypothesis. If there
is no break, there is no break date to estimate. The remedy is to compute the Wald statistic
$W(lambda)$ at every candidate value $lambda$ of that parameter and to take the largest,
$ "sup-"W = max_(lambda in Lambda) W(lambda), $
the supremum Wald (sup-Wald) statistic @andrews1993tests. Because it is the largest of many
statistics, it is larger than a single one would typically be, and its distribution is no longer
chi-squared. Its
critical values are tabulated for a break @andrews1993tests and are found by simulation for a
threshold @hansen1996inference.

The likelihood also helps to choose between models of different size, such as models that use
different numbers of the past values, or lags, of a series. A larger model fits the same data at
least as well, so fit alone would always favour it. An information criterion therefore rewards
the maximised log-likelihood $ell$ and charges a penalty for each of the $d$ parameters. The
model with the smallest value is chosen. The Akaike information criterion (AIC) of
#cite(<akaike1974new>, form: "prose") and the Schwarz information criterion (SIC) of
#cite(<schwarz1978estimating>, form: "prose") are
$ "AIC" = -2 ell + 2 d, quad "SIC" = -2 ell + d ln T, $
where $T$ is the number of observations. The SIC penalises each parameter more heavily than the
AIC once $T$ exceeds seven, so it tends to choose the smaller model.

=== Heteroskedasticity- and Autocorrelation-Robust Standard Errors <sec-robust-errors>

The distributions above are large-sample, or asymptotic, approximations, derived as if the number
of observations grew without limit. They also rest on assumptions about the shocks: that they are independent
over time and have a constant variance. The shocks of models fitted to daily prices often break
both assumptions.

The first assumption fails when the shocks are serially correlated, so that today's shock helps
to predict tomorrow's. The test of #cite(<ljung1978measure>, form: "prose") detects this. It asks
whether the first $m$ autocorrelations $hat(rho)_k$ of the residuals, their correlations with
their own earlier values, are jointly zero,
$ Q = T (T + 2) sum_(k=1)^m hat(rho)_k^2 / (T - k), $
which follows a chi-squared distribution with $m$ degrees of freedom under the null for a raw
series. On the residuals of a fitted model the degrees of freedom are fewer, so the test with $m$
is conservative. Each
autocorrelation enters squared, so large correlations of either sign raise the statistic.

The second assumption fails when the variance of the shocks changes over time, calm periods
alternating with turbulent ones. This is called heteroskedasticity. When large shocks cluster in
time in this way, the squared residuals can be predicted from their own recent values. That is
what the test of #cite(<engle1982autoregressive>, form: "prose") for autoregressive conditional
heteroskedasticity (ARCH) asks: $T R^2$ from a regression of the squared residuals on $q$ of their
own lags is chi-squared with $q$ degrees of freedom under the null. A high $R^2$ means that recent
squared residuals predict the next ones well, which is the clustering the test looks for. Daily
changes of prices also have fat tails: very large changes are far more frequent than the normal
distribution allows.

The first two features can make the usual standard errors wrong, often too small, so that tests
built on them reject too often.
Serial correlation in a model that uses lags of the series can bias the coefficients as well. Fat
tails mainly slow the approach to the large-sample approximation. A test whose rejection rate
when the null is true differs from its nominal level has a size distortion. In a short sample,
even a test that is valid in large samples can reject far more often than 5 per cent.

The remedy is a standard error that allows for these features. When the variance of the shocks
may change with the regressors, the explanatory variables of the regression, the standard errors of
#cite(<white1980heteroskedasticity>, form: "prose") allow for it. With $x_t$ the vector of
regressors at time $t$ and $e_t$ the residual, the covariance matrix of the coefficients is
$ hat(V) = (sum_t x_t x_t^top)^(-1) (sum_t e_t^2 x_t x_t^top) (sum_t x_t x_t^top)^(-1), $
which allows for changing variance but not for serial correlation. The middle term weights each
observation by its own squared residual, so that periods of large shocks count for more.

Serial correlation needs a correction of its own. When observations are correlated, the variance
of their mean is the long-run variance divided by the number of observations, not the ordinary
variance divided by it. The long-run variance is the variance plus twice the sum of the
autocovariances at every lag. The autocovariances are the covariances
$gamma_j = "Cov"(x_t, x_(t-j))$ of the series with its own earlier values. In practice the
long-run variance is estimated with the autocovariances weighted down linearly to zero at a
chosen bandwidth $L$, the Bartlett weights of #cite(<newey1987simple>, form: "prose"),
$ hat(sigma)_"LR"^2 = hat(gamma)_0 + 2 sum_(j=1)^L (1 - j / (L + 1)) hat(gamma)_j, $
and the standard error of the mean is $hat(sigma)_"LR" / sqrt(T)$. The nearest lags receive
almost full weight and the more distant ones less, and the bandwidth sets how far back the
correction reaches. Standard errors built in this way are robust to both heteroskedasticity and
autocorrelation. The long-run variance can also be estimated from a regression of the series on its own past
values, an autoregression, as the variance of its shocks divided by the square of one minus the sum of its
coefficients @berk1974consistent @andrews1992improved.

=== Monte Carlo Simulation, Placebo Tests and the Bootstrap <sec-bootstrap>

The tests so far rely on a known distribution for their statistic. When no formula gives the
distribution of a statistic, or the formula is doubtful in a sample of the length at hand, the
distribution can be simulated. A Monte Carlo experiment generates many artificial series from a
model in which the truth is known, for instance a series whose mean never moves, and applies the
procedure to each. The share of series in which the procedure reports a change is its false-alarm
rate. The 95th percentile of the statistic across the series is a simulated 5 per cent critical
value.

Run again with a change planted in every series, the same experiment gives the rate at which the
procedure detects the change. The ratio of the two rates says how much more likely a finding is
if the change is real than if it is not. A smoke alarm is informative in the same way, to the
extent that it sounds far more often when there is a fire than when there is none. The ratio is
computed for a change of one chosen size and under the noise the model assumes, so it can
overstate the evidence the finding carries. A large ratio supports the change only on that
reading, and one barely above one is weak evidence however striking the finding looks.

A placebo test asks the same question where the answer is known to be no
@abadie2015comparative. A test of a change at one date, for instance, is repeated at every other
date that has as many observations on either side. If many of those dates also reject, a
rejection at the date of interest says little about that date.

Where a Monte Carlo experiment draws its series from a model chosen in advance, the bootstrap
builds artificial samples from the data themselves. For a test, the residuals of a fitted model
are resampled, that is, drawn at random with replacement, like tickets drawn from a hat and put
back each time. The resampled residuals generate new samples, and the statistic is recomputed on
each. There are two ways to turn this into a test. In the first, the model is fitted with the
hypothesis under test imposed, and the $p$-value is
$ p = (1 + M) / (B + 1), $
where $M$ is the number of the $B$ artificial statistics at least as large as the one observed.
A small $p$-value means that few samples built under the hypothesis produce a statistic as large
as the real one. In the second, the model is fitted freely and each artificial statistic is
centred on the original estimate, so that it shows how far the statistic strays by chance. The
residuals can be resampled one at a time, which breaks any link between neighbouring residuals.
They can also be resampled in blocks of random length, the stationary bootstrap of
#cite(<politis1994stationary>, form: "prose"), which keeps their serial dependence and produces
series that are stationary in the sense of @sec-stationarity. The lengths are drawn at random
around a mean set in advance. A longer mean keeps more of the dependence but leaves fewer distinct
blocks in a short sample, which can widen the distribution of the statistic, so results are often
reported both in blocks and with single residuals.

The bootstrap also gives intervals. For an interval, the estimate is recomputed on artificial
samples drawn without imposing a hypothesis, and the interval is read from the distribution of
those re-estimates $hat(theta)^*_b$, $b = 1, dots, B$. Their scatter stands in for the sampling
distribution that the one real sample cannot show. The percentile interval takes the middle of
the re-estimates, so that the 5th and 95th percentiles are the ends of a 90 per cent interval.
The studentised interval instead records, on each artificial sample, the distance of the
re-estimate from the original estimate divided by its own standard error,
$ t^*_b = (hat(theta)^*_b - hat(theta)) / "se"^*_b, $
and builds the interval from the percentiles $q^*$ of that ratio, as a confidence interval is
built from a $t$ statistic,
$ [hat(theta) - q^*_(1 - alpha / 2) "se"(hat(theta)), thin hat(theta) - q^*_(alpha / 2) "se"(hat(theta))]. $
Dividing each distance by its own standard error puts the draws on a common scale. The
studentised interval is therefore more accurate when the precision of an estimate changes with its
value, at the cost of a standard error on every draw @davison1997bootstrap.

=== Binomial Tests, Multiple Testing and Influential Observations

Some questions are counts rather than measurements. Each of $n$ events either happens or does
not, as a quantity is either positive or negative, or a coin lands heads or tails. If each event
happens independently with the same probability $p_0$, the number of events $X$ follows the
binomial distribution. The probability of a count at least as large as the observed $k$ can then
be computed exactly, with no large-sample approximation,
$ P(X >= k) = sum_(j=k)^n binom(n, j) p_0^j (1 - p_0)^(n - j). $
The sum adds the probabilities of every count from $k$ up to $n$. A small total means that so
many events would be unusual if their probability were really $p_0$. With $p_0 = 1 / 2$ this is
the sign test @dixon1946statistical, which asks whether positive and negative values are equally
likely. The same count applies to the days on which a loss exceeds a limit set in advance
(@sec-risk-background).

A count can be read one-sided, so that only an excess counts against the null, or two-sided, so
that a shortfall counts too. The two readings give different $p$-values. Both rest on
independence. If one event makes the next more likely, the events arrive in bunches, the count
varies more than the binomial allows, and the $p$-value overstates the evidence.

Every model rests on choices, and each choice is a further chance to find a result by luck. A
specification is the set of choices made before a model is estimated: the number of lags, the
frequency of the data, the treatment of a doubtful observation. At 5 per cent, one test in twenty
rejects a true null by chance. If many specifications are tried and only one that rejects is
reported, the reported test therefore rejects far more often than it claims. The more independent
tests of true nulls are run, the more likely it is that at least one of them rejects: with twenty
tests at 5 per cent, a rejection somewhere is more likely than not. A correction such as that of
Bonferroni @dunn1961multiple, which divides the level by the number of tests, controls this at a
cost in power. The alternative is to report every specification that was searched and to read the
pattern across them, without a formal correction @leamer1983lets.

A single observation can drive an estimate. One way to limit its pull is a dummy variable, equal
to one on a chosen date and zero elsewhere. It gives that date its own intercept, so that its shock
no longer pulls on the other coefficients. Unlike deleting the date, the dummy leaves the spacing of the
series intact. In a model with lags the observation also enters the following periods as a lagged
value, so those periods take a dummy as well. Whether a result rests on one observation is checked
by leaving each observation out in turn and estimating again. A result that changes when a single
observation is deleted depends on that observation @cook1977detection. Dummies placed on days of a
particular kind are checked in the manner of a placebo, by placing as many on days on which
nothing of that kind happened.

=== Statistical Power in Short Samples <sec-power>

How much a test can find depends on how much data it has. The power of a test, the chance of
detecting a departure from the null that is really there, depends on the size of the departure,
on the noise in the data and on the number of observations. A test detects a departure reliably
only when the departure is several times the standard error of the estimate. The smallest
departure it can detect therefore grows with the standard error, as a quiet sound is lost in a
noisy room. A short sample has a large standard error, since the standard error of a mean falls
only with $sqrt(T)$, and so it can detect only a large departure.

Correlation over time makes matters worse. Observations that are positively correlated carry less
information than independent ones, because the variance of their mean is the long-run variance
divided by $T$ (@sec-robust-errors). A persistent series, one whose deviations fade only slowly, thus behaves as if its sample were
shorter still.

A test that fails to reject in a short sample is therefore weak evidence for the null. The same
result would be expected from an unchanged situation and from one that had changed by less than
the test can detect. It is read as "not detected in this sample" and never as "no change". An
estimate reported with its interval is read from that interval, which shows the range of values
that the sample cannot rule out. Where a test relies on a large-sample approximation that is poor
in a short sample, the simulation and the bootstrap of @sec-bootstrap give its distribution
without the approximation.

== Stationarity and Unit-Root Tests <sec-stationarity>

This section explains what it means for a series to be stationary or to have a unit root, and what
the order of integration of a series is. It then describes the tests of each property, and closes
with how the choice of deterministic terms and a shift in the mean affect those tests.

=== Stationary Processes

Many statistical tools rely on data that behave in the same way throughout the sample. A series is
stationary if three things do not change over time: its mean, its variance, and the covariance
between its values at any two dates a fixed number of periods apart. Such a series fluctuates around
a fixed level, and a shock to it does not last, much as a door on a closer, pushed open, swings back
to shut.

The simplest model of a stationary series is the first-order autoregression,
$ y_t = c + phi y_(t-1) + epsilon_t, $ <eq-ar1>
where $epsilon_t$ is a shock with mean zero and constant variance $sigma^2$. The shock is drawn
afresh each period and is uncorrelated over time. If $abs(phi) < 1$, each shock fades: a fraction
$phi$ of today's deviation from the mean survives into tomorrow, and $phi^h$ into the period $h$
steps ahead. The series then has a constant mean and a constant variance. Its correlation with its
own value $h$ periods earlier is $phi^h$, which fades as the distance grows. Put differently, a
stationary series keeps returning to its mean, and for such a series the standard errors and tests
of @sec-inference have their usual large-sample distributions.

=== Random Walks and the Order of Integration

The boundary case behaves very differently. If $phi = 1$ in @eq-ar1, nothing fades. Every shock is
carried forward in full, and the series is its starting value plus the sum of all the shocks,
$ y_t = y_0 + sum_(j=1)^t epsilon_j, $
and its variance, $t sigma^2$, grows without limit as time passes. There is no level to which the
series returns. This is a random walk, like a walker who steps in a random direction each time and
has no home to return to. The case $phi = 1$ is called a unit root. With $c != 0$ the series is a
random walk with drift, which adds $c$ to the series in every period.

A random walk wanders, but its steps do not. Replacing the level by its change,
$Delta y_t = y_t - y_(t-1)$, leaves only the shock $epsilon_t$ for a random walk, and the shock is
stationary. Written in changes, the autoregression is
$ Delta y_t = c + rho y_(t-1) + epsilon_t, quad rho = phi - 1, $ <eq-ar1-change>
so that $rho = 0$ is a unit root, and $-1 < rho < 0$ is a series that returns to its mean step by
step. Between $-2$ and $-1$ the deviation still shrinks, but it changes sign each period, which is
not a gradual return. The coefficient on the lagged level in a regression of the change is therefore
a measure of the speed of return, a reading that @sec-cointegration uses.

The order of integration counts how many rounds of differencing a series needs to settle down. A
series that must be differenced $d$ times to become stationary is integrated of order $d$, written
I($d$). A stationary series is I(0), and a random walk is I(1). A series whose changes wander as
well, so that it must be differenced twice, is I(2). A level that has a unit root and whose change
is stationary is I(1), so both the level and the change are tested: a change that tests as I(0)
rules out I(2).

The distinction matters for two reasons. The first is that regression statistics mislead between
wandering series. Two independent random walks drift for long periods, and a regression of one on
the other will often report a strong and apparently significant relationship with no basis at all
@granger1974spurious. A claim that two series are linked must therefore rest on a method built for
wandering series, the subject of @sec-cointegration. The second reason is that a series with $phi$
just below one is hard to tell from a random walk in a sample of moderate length. Over a limited
stretch of data, a shock that fades very slowly looks much like one that never fades, so the choice
between the two cannot rest on the estimate of $phi$ alone.

=== Unit-Root and Stationarity Tests

The choice is therefore put as a formal test. A unit-root test takes the unit root, $rho = 0$ in
@eq-ar1-change, as its null hypothesis, and stationarity, $rho < 0$, as its alternative. The
difficulty is that under the null the usual $t$ statistic on $hat(rho)$ does not have a standard
normal distribution, so the familiar critical values do not apply. Its distribution was derived by
#cite(<dickey1979distribution>, form: "prose"), and its critical values are computed from
response surfaces, formulas fitted to critical values simulated at many sample sizes, in the manner
of #cite(<mackinnon1996numerical>, form: "prose"). Four tests are in common use.
They differ in how they deal with what the simple autoregression leaves out.

The first omission is serial correlation. The shocks of real series are serially correlated, and a
test that ignores this has the wrong size. The augmented Dickey--Fuller (ADF) test adds lagged
changes to the regression, enough of them to absorb the correlation,
$ Delta y_t = c + rho y_(t-1) + sum_(i=1)^p gamma_i Delta y_(t-i) + epsilon_t, $
and it reads the $t$ statistic on $hat(rho)$ against the Dickey--Fuller critical values. The number
$p$ of lagged changes is chosen by an information criterion (@sec-inference). The Phillips--Perron
(PP) test @phillips1988testing deals with the same problem by another route. It leaves the lagged
changes out and corrects the statistic afterwards with the long-run variance of @sec-robust-errors.
The Dickey--Fuller generalised least squares (DF-GLS) test @elliott1996efficient is built for power.
It first removes the constant, or the constant and the trend, deterministic terms described later in
this section, by a generalised least squares
regression designed for a series whose root is close to one. It then runs the ADF regression on what
is left. This gives it more power against a root just below one, the case that is hardest to tell
from a random walk.

These three tests start from a unit root and ask whether the data are strong enough to reject it.
The Kwiatkowski--Phillips--Schmidt--Shin (KPSS) test @kwiatkowski1992testing reverses the question:
its null is that the series is stationary. Let $e_t$ be the deviations of the series from its mean,
or from a fitted trend, and $S_t = sum_(j=1)^t e_j$ their running sum. The statistic is
$ eta = (T^(-2) sum_(t=1)^T S_t^2) / hat(sigma)_"LR"^2, $
where $hat(sigma)_"LR"^2$ is the long-run variance of @sec-robust-errors. The running sum of
deviations from a fixed mean stays small for a stationary series, whose deviations tend to cancel,
and grows for a series with a unit root, which can stay on one side for long stretches. Large values
of $eta$ therefore reject stationarity.

Using tests with opposite nulls side by side guards against some failures of power. A test can fail
to reject because its null is true, or because the sample is too uninformative to say. Where the
unit-root tests fail to reject only for the second reason, the KPSS test may fail to reject
stationarity too, and the conflict shows that the sample cannot decide. A failure of the unit-root
tests together with a rejection by the KPSS test is evidence for a unit root, and the reverse is
evidence for stationarity. The pair has a blind spot, however. It does not guard against a
stationary root very close to one, because the KPSS test then also tends to reject, so a series like
that is read as having a unit root. Nor does counting which way most of the tests lean settle an
ambiguous verdict, since the tests are computed from the same data and are not independent.

=== Deterministic Terms and Unit-Root Tests with a Break

Each test needs a choice of deterministic terms, which say what a stationary series is stationary
around. With a constant only, a stationary series returns to a fixed level. With a constant and a
linear trend, it returns to a rising or falling line. The choice changes what counts as stationary
and changes the critical values, so it can change a verdict.

A further trap arises when the level itself moves. A stationary series whose mean shifts once can
look to these tests like a series with a unit root. The reason is that a test that allows no shift
reads the permanent move as a shock that never fades @perron1989great. The test of
#cite(<zivot1992further>, form: "prose") addresses this by allowing one shift at an unknown date
under the alternative. With $D_t (lambda) = 1$ for $t > lambda T$ and $0$ otherwise, it runs the
regression
$ Delta y_t = c + rho y_(t-1) + delta_1 t + delta_2 D_t (lambda) + sum_(i=1)^p gamma_i Delta y_(t-i) + epsilon_t $
at every candidate break fraction $lambda$ in a range that leaves out the ends of the sample. It
keeps the smallest $t$ statistic on $hat(rho)$, the one most favourable to the alternative. As for
the sup-Wald statistic of @sec-inference, taking the best of many candidate dates calls for critical
values of its own. A rejection is evidence against a unit root without a break, consistent with a
series that is stationary around a single break.

== Cointegration and the Vector Error-Correction Model <sec-cointegration>

This section sets out cointegration as the statistical form of a long-run price relation. It defines a
cointegrating relation and the cointegrating rank, and explains how a gap between series is corrected and how
fast. It then covers the vector error-correction model that estimates this, the Johansen trace test for the rank,
restrictions on the model, the residual-based tests, and how the fitted model is checked.

=== Cointegrating Relations and Common Stochastic Trends

An I(1) series wanders, and two such series need not stay anywhere near each other. Sometimes,
however, they are tied: each wanders, but they wander together, like the two walkers of @sec-market-integration.
Cointegration makes this idea precise. Two or more I(1) series are cointegrated if some weighted
combination of them is stationary @engle1987cointegration. Each series still wanders, but the
combination does not. The spread of @sec-market-integration is such a combination for two series,
$s_t = y_(1t) - a - b y_(2t)$.

The same idea carries over to $N$ series collected in a vector $bold(y)_t$. A combination
$beta^top bold(y)_t$, the weighted sum $beta_1 y_(1t) + dots + beta_N y_(N t)$, is a cointegrating
relation if it is stationary, and the vector of weights
$beta$ is a cointegrating vector. One weight is normalised to one. This costs nothing, since
multiplying a stationary combination by a constant leaves it stationary.

A set of series can be tied by more than one such relation, so the next question is how many. The
number of linearly independent cointegrating vectors, none of them a weighted combination of the
others, is the cointegrating rank $r$. $N$ series that
are each I(1) can have at most $N - 1$, since a rank of $N$ would make every series stationary. The
same count can be read from what the series share. Each series is driven by the common stochastic
trends, the wandering components that the series share, and each cointegrating relation cancels one
of them. The series therefore have $N - r$ common trends. The two ends of the range show what the
rank means. At $r = 0$ no combination is stationary, and the series have no stable long-run link. At
$r = N - 1$ a single trend drives all of them. This is the strongest form of integration of a set of
prices, and every pair is cointegrated.

=== Error Correction, Adjustment Speed and Half-Life

Cointegration says that the gap between the series closes. It does not say how the gap closes, or
which series moves to close it. The error-correction representation answers both questions: each
series changes in response to the previous period's gap, plus short-run terms and a shock. For two
series with the spread $s_t$ of the previous subsection,
$ Delta y_(1t) &= alpha_1 s_(t-1) + "short-run terms" + epsilon_(1t), \
  Delta y_(2t) &= alpha_2 s_(t-1) + "short-run terms" + epsilon_(2t). $
The adjustment coefficient $alpha$ of a series measures how strongly, and in which direction, it
responds to the previous period's gap. A coefficient far from zero belongs to a series that reacts strongly to the
gap, and one near zero to a series that barely reacts.

With a positive weight $b$, a positive gap means that the first series is dear relative to the
second. The gap then closes if the first series falls, $alpha_1 < 0$, or the second rises,
$alpha_2 > 0$. A series whose coefficient is zero ignores the gap altogether. Such a series is
weakly exogenous, and the others do the adjusting.

Written as a vector, the weights of this relation are $(1, -b)$, so a positive $b$ is a negative
weight on the second series. Were that weight positive, a positive $alpha_2$ would widen the gap
instead, so an adjustment coefficient is read together with the weights. A coefficient is also a
response to one particular spread. Two samples with different weights give coefficients that
answer to different gaps, and they compare like with like only when the weights are the same in
both or are held fixed.

The speed at which the spread itself closes follows from these coefficients. Leaving the short-run
terms aside, the spread changes by $Delta s_t = rho thin s_(t-1)$ with $rho = beta^top alpha$, which for two
series is $rho = alpha_1 - b alpha_2$. Both series therefore contribute to the speed of the spread,
and one coefficient can fall while the spread closes faster. This is the $rho$ of @sec-stationarity for a single series, now applied to the spread. Each period the
gap is multiplied by $1 + rho$, so it closes when $rho$ lies between $-2$ and $0$. Below $-1$ the gap also
changes sign each period, which is why the formula below uses its size $abs(1 + rho)$. The speed is
easier to read as a half-life, the number of periods until half of a gap is gone,
$ h = (ln 2) / abs(ln abs(1 + rho)). $
A short half-life describes a gap that closes quickly, a long one a gap that lingers. The half-life
is measured in the interval of the data, so a daily and a weekly half-life are compared only after
conversion. Its confidence interval comes from the interval for $rho$ (@sec-inference) through
$abs(1 + rho)$, on which the half-life rises steadily. The ends of the half-life interval are therefore the half-lives at the smallest
and the largest $abs(1 + rho)$ in the interval for $rho$, and an interval that contains $rho = -1$ has a
lower end of zero. Where that interval reaches $rho = 0$ or $rho = -2$, the gap does not shrink at
all, and the half-life has no upper end.

=== The Vector Error-Correction Model

The two equations extend to any number of series. The error-correction model is a rearrangement of a
vector autoregression (VAR), in which each series is explained by the past values of all of them
@lutkepohl2005new. The rearrangement changes how the model is written, not what it says: a VAR with
$k + 1$ lags of the levels is the same model as the vector error-correction model (VECM) with $k$
lagged changes,
$ Delta bold(y)_t = Pi bold(y)_(t-1) + sum_(i=1)^k Gamma_i Delta bold(y)_(t-i) + mu + bold(epsilon)_t, quad
  Pi = alpha beta^top, $
where the matrix $beta$ holds the cointegrating vectors as its columns and $alpha$ holds the
adjustment coefficients of each series to each relation. What the rearrangement gains is that the
whole long-run part of the system sits in the single matrix $Pi$. The rank of $Pi$ is the
cointegrating rank $r$. It is zero when there is no cointegration, and $Pi$ has full rank when the
series are stationary. The number of lagged changes is the lag order, chosen by an information
criterion (@sec-inference). The model is estimated with a chosen rank imposed, and its $alpha$ and
$beta$ are conditional on that choice.

The constant $mu$ can sit in two places. Inside the long-run relation it gives the spread a fixed
mean and nothing more. Outside it, it also lets the series drift over time.

The long-run weights are estimated unusually precisely. In a cointegrated system the error of the
estimated vector shrinks in proportion to the number of observations, rather than to its square root
as for an ordinary coefficient @stock1987asymptotic. This precision has a convenient consequence:
the standard errors of the adjustment coefficients are computed as if the vector were
known. That approximation is weakest where the sample is short.

=== The Johansen Trace Test

The rank, the number of long-run relations, has to be found from the data. The method of
#cite(<johansen1988statistical>, form: "prose") estimates the system by maximum likelihood and finds
its rank at the same time @johansen1991estimation. It looks for the combinations of the lagged
levels that best predict the changes, once the lagged changes are allowed for. It measures how
strongly each combination does so by a squared canonical correlation $hat(lambda)_i$: the squared
correlation between the best such combination of levels and the best combination of changes, a
number between zero and one.

The reasoning behind the search is this. A combination that is a genuine long-run relation predicts
the changes, because the series move to close it. One that is not predicts nothing, and its squared
correlation lies close to zero. The trace statistic for the null that the rank is at most $r$ adds
up the evidence from the weakest combinations,
$ Q(r) = -T sum_(i=r+1)^N ln(1 - hat(lambda)_i), $
and each term is near zero when its $hat(lambda)_i$ is, so a large statistic says that some of the
combinations the null treats as non-relations do predict the changes. The test runs in order. It
first tests the null of no relation, $r = 0$. If that is rejected, it tests the null of at most one,
and it stops at the first null it cannot reject. Like the Dickey--Fuller statistic, the trace
statistic has a non-standard distribution with its own critical values @mackinnon1999numerical. The
test can also return $r = N$, full rank. That is what $N$ stationary series would produce, and it is
not cointegration.

The critical values hold in large samples. In a short sample the test rejects too often, finding
relations that are not there. The correction of #cite(<reinsel1992vector>, form: "prose") scales the
statistic down to offset this, and the more parameters the system spends relative to the number of
observations, the more it scales it down.

=== Weak Exogeneity and Law-of-One-Price Restrictions

Hypotheses about the system are posed as restrictions on $alpha$ and $beta$ and tested with the
likelihood-ratio test of @sec-inference. The model is estimated with and without the restriction,
and the statistic is chi-squared with one degree of freedom for each restriction. A large statistic
means that the restricted model fits markedly worse.

The first such hypothesis concerns $alpha$. A zero row of $alpha$ is the restriction that the
corresponding series is weakly exogenous. It does not respond to the gap. The cointegrating relation
can then be estimated without modelling that series' own equation.

The second concerns $beta$. The law of one price (@sec-market-integration) can be stated as
restrictions on $beta$, and its two forms lead to different restrictions. Its weak form says that
prices are tied in the long run with weights that need not be equal. That is cointegration itself,
and it leaves $beta$ free. Its strong form says that two prices move one for one, so that their
plain difference is stationary. Here $beta$ is restricted to the weights $1$ and $-1$ on the pair
and $0$ on every other series, $(1, -1, 0)$ for three series. The restriction fixes all $N - 1$
weights left free by the normalisation, so the test has $N - 1$ degrees of freedom. For goods of
different quality, the restriction is a benchmark against which the weights are measured, not a law
expected to hold (@sec-market-integration).

The restriction means something only for series in the same units. A price in another unit or
currency is the first price multiplied by a rate, much as the same good carries a different number
on its label in each currency. Unless that rate is close to one, weights of one and minus one
cannot fit, and the restriction fails by construction. A
rejection of the restriction is a statement about the estimated relation and not about whether a
pair's plain difference is stationary.

=== Residual-Based Cointegration Tests

The trace test works on the whole system at once. A relation can also be tested one equation at a
time. The test of #cite(<engle1987cointegration>, form: "prose") regresses one series on the others
by least squares and asks whether the residual, the estimated spread, has a unit root. The null is
no cointegration. The difficulty is that the weights were chosen to make the residual as small as
possible. The residual therefore looks more stationary than a series drawn at random would, so the
test has critical values of its own @mackinnon1996numerical. The test of
#cite(<phillips1990asymptotic>, form: "prose") asks the same question with a correction of the PP
kind (@sec-stationarity).

The two approaches differ in what they can find. A residual-based test finds at most one relation,
and its answer depends on which series is regressed on the others. The trace test, by contrast,
treats the series symmetrically and finds the rank. A relation that shifts once is the subject of
@sec-breaks.

=== Stability, Price Units and Rolling Estimation

Before its estimates are read, the fitted system is checked through the roots of its characteristic
polynomial, a polynomial formed from the coefficients on the lagged series. For the autoregression
@eq-ar1 it is $1 - phi z$, with the single root $1 slash phi$, which lies outside the unit circle,
the set of numbers of size one, exactly when $abs(phi) < 1$. That is the condition under which a
shock fades, and the same reading carries over to a system. The roots say whether a
disturbance dies away, persists or grows. With the polynomial written in the usual way, a root
outside the unit circle belongs to a disturbance that dies away. A root on the circle belongs to one
that persists, and a root inside it to one that grows. With integrated series some roots sit on or
very near the unit circle, as many as there are series less relations. Those roots are the common
trends, which never die away. They sit exactly on the circle only in a model that imposes the rank.
The check, then, is that no root lies inside the circle.

The model can be fitted to prices or to their logarithms, and the choice changes how the weights
read. In levels a weight converts a unit of one series into units of another, and the spread is a
gap in those units. In logarithms the relation is in proportions, and the spread is a gap in
percentage terms. A logarithm exists only where every price is positive. Weights estimated on series
in different units or currencies cannot be compared with one another.

A rolling estimate shows how the estimates change over time. It fits the same model on a window
of fixed length that slides along the sample, and each estimate carries a bootstrap band
(@sec-bootstrap). Neighbouring windows share many of their observations, so their estimates are not
independent. A run of similar values is therefore not a run of separate confirmations, since largely
the same data are counted again. The band around each estimate holds for that window alone, not for
the whole path at once.

== Structural Breaks <sec-breaks>

A structural break is a lasting change, at some date, in the relationship a model describes: the
weights, the constant, the adjustment coefficients or the mean of the gap take one value before the
date and another after it. A single dramatic day is not a break. A jump that fades within days
leaves the relationship as it was, whereas a break changes the rule the series follow from then on.
In the same way, a change of address alters a daily route for good, and a road closed for one day does not. A model estimated across a break blends two regimes and describes neither. This
section sets out, in turn, the tests for a break at a known date and at an unknown date, the test of
cointegration that allows one shift, the search for several breaks in a mean, and the critical
values that a persistent series needs.

=== Break Tests at a Known Date

Sometimes an event fixes the date of a possible break in advance. The model can then be estimated on
each side of the date and the two estimates compared. Because the date was not chosen from the data,
the test need not allow for a search. For a shift in the mean of a series $x_t$, the mean
$hat(mu)_1$ before the date and the mean $hat(mu)_2$ after it are compared in the statistic of
@sec-inference,
$ z = (hat(mu)_2 - hat(mu)_1) / sqrt(hat(sigma)_("LR",1)^2 slash T_1 + hat(sigma)_("LR",2)^2 slash T_2), $
where $T_1$ and $T_2$ are the lengths of the two windows and $hat(sigma)_("LR")^2$ is the long-run
variance of @sec-robust-errors, used because the observations are correlated. The statistic measures
the change in the mean in units of its standard error, so a value far from zero says that the
windows differ by more than noise would usually produce. When the mean did not change, the statistic
is approximately standard normal. In a short sample, and especially when the bandwidth of the long-run variance is a large share of
the window, that approximation can be poor @kiefer2005new, and its distribution is then found by simulation (@sec-bootstrap).

A rejection says that the mean differs between the two windows. It does not say that the date caused
the difference. Anything else that changed near the date would produce the same result.

=== Break Tests at an Unknown Date

Often no event fixes the date, and the test must search for it. An F statistic $F(lambda)$ compares
the fit with and without a break, much as the LR test of @sec-inference does. It is computed for every
candidate break fraction $lambda$, the share of the sample that lies before the
candidate date, and the largest value is taken, with its date,
$ F_"sup" = max_(lambda in [lambda_0, 1 - lambda_0]) F(lambda), $
a supremum statistic @andrews1993tests like the sup-Wald statistic of @sec-inference. The search
cannot try dates too close to either end of the sample, because a regime needs enough observations
to be estimated. The fraction $lambda_0$ that is left out at each end is called trimming.

Searching has a price. Among many candidate dates one will produce a large statistic by chance, as
enough tosses of a coin will in the end give a long run of heads. The largest statistic must
therefore be judged against larger critical values than a test at one date needs. A search also asks
a different question. It asks where the data themselves place a change, so it can find breaks that
the analyst did not name in advance. With trimming, however, it cannot reach a date near the end of
the sample.

An estimated break date is itself uncertain. Each date comes with an interval @bai1997estimation.
The interval is narrow when the shift is large relative to the noise around it and wide when it is
not, so a break is located within a range of dates and not on a day. A mechanical step in a series,
such as the splice of two pieces of a series or the switch between two sources, adds a jump that a
search can mistake for a change in the relationship. A break that is found is therefore set against
the dates of such joins.

=== Cointegration with a Regime Shift

The residual-based test of @sec-cointegration assumes that the relation is the same throughout the
sample. A relation that moved part of the way through would violate that assumption. The test of
#cite(<gregory1996residual>, form: "prose") extends the residual-based test to a relation that may
shift once. It allows three kinds of shift: in the level of the relation alone, in the level with a
trend, and in the level and the weights together. For the last, with $D_t (lambda) = 1$ for
$t > lambda T$ and $0$ otherwise, a switch that turns on after the candidate date, the relation is
$ y_(1t) = mu_1 + mu_2 D_t (lambda) + b_1 y_(2t) + b_2 y_(2t) D_t (lambda) + e_t. $
Before the date the relation has its first constant and weight. After it, the second constant and
weight are added, so both the level and the slope can move.

At each candidate date the shifted relation is fitted by least squares and a unit-root statistic is
computed on the residual. That statistic is either the ADF statistic or the $Z_t$ statistic of
#cite(<phillips1987time>, form: "prose"), which corrects for serial correlation in the manner of the
PP test of @sec-stationarity. The smallest, most negative, value over the dates is the test
statistic, since it is the strongest evidence against a unit root, and its date is the estimated
break.

The null is that the series are not cointegrated, so a rejection says that they are cointegrated
once one shift is allowed for. It does not show that a shift happened, still less that the market
fragmented (@sec-market-fragmentation).

=== Multiple Breaks in a Mean

A series may change its mean more than once. The search of #cite(<bai1998estimating>, form: "prose")
looks for several breaks in the mean of a series. It divides the sample into regimes, each with its
own mean, and chooses the break dates that make the squared deviations from those means as small as
possible,
$ min_(T_1, dots, T_q) sum_(j=1)^(q+1) sum_(t in I_j) (x_t - overline(x)_j)^2, $
where $I_j$ is the $j$-th regime and $overline(x)_j$ its mean. Put differently, each choice of dates
cuts the series into pieces, each piece is summarised by its own average, and the best dates are
those that leave the series closest to those averages. The best division is found exactly for each
number of breaks $q$ up to a maximum fixed in advance, and every regime must be at least as long as
the trimming allows @bai2003computation. The search assumes that the series is stationary around
the mean of each regime. A series with a unit root drifts, and the search would place a break
wherever it drifts far.

That leaves the question of how many breaks to keep. The number of breaks can be chosen by the
Schwarz criterion of @sec-inference, which balances the fit gained from another break against the
parameter it costs. The difficulty is that the criterion assumes that the deviations are
uncorrelated. A persistent series wanders slowly, and a run of its deviations on one side of its
mean looks like a new regime. On such a series the criterion tends to choose too many breaks. A
second way to choose is the supremum F (sup-F) test of no break against each number of breaks, with
the F statistic taken at its largest over the candidate dates.

=== Simulated Critical Values under Persistence

A supremum statistic needs its own critical values, and they are not fixed numbers. They depend on
the trimming, on the number of breaks searched for, and on how persistent the series is. Tabulated
large-sample values are derived for deviations that are uncorrelated or that the statistic corrects
for. In a short sample from a persistent series they can reject too often, which is a size
distortion (@sec-robust-errors).

The critical values can instead be simulated, by the Monte Carlo experiment of @sec-bootstrap. A
series is generated without a break but with the persistence of the data, from an autoregression of
the order the data need, in the simplest case
$ x_t = mu + phi (x_(t-1) - mu) + epsilon_t $
with $phi$ and the variance of $epsilon_t$ set to their estimates. In this equation each period
keeps the fraction $phi$ of the previous deviation from the mean and adds a new shock, so the closer
$phi$ is to one, the longer a deviation lasts. The search is run on each artificial series with the
same trimming and the same maximum number of breaks. None of these series has a break, so their
statistics show how large the search makes the statistic by chance, and the 95th percentile of its
statistics is the 5 per cent critical value.

The same experiment answers a second question: how often the search places a break near a given date
by chance. Series are generated with no change at that date, keeping the persistence of the data and
any breaks the data had before that date. The chosen partition is the division of the sample into regimes that the
search selects. The share of the generated series in which the chosen partition has a break within a set
window of the date is the false-alarm rate, the counterpart of an alarm that sounds with no fire.
Set beside the share found when the mean does move at the date, it says how much a break found there
is worth (@sec-bootstrap).

== Threshold Cointegration and the Band of Inaction <sec-bands>

The error-correction model of @sec-cointegration treats every gap alike: however small a gap is, it
is closed at the same proportional rate. The no-arbitrage band of @sec-no-arbitrage-band tells a
different story. A gap inside the band is not closed, and only a gap outside it is. This section
sets out the threshold model that allows for these two regimes. It then explains how the regimes and
the delay are read, how the threshold is estimated and tested, and how its uncertainty is measured.

=== The Band Threshold Autoregressive Model

To describe a band, a model must let the gap behave in one way within it and in another way outside
it. A threshold model does this, and the edge of the band is itself estimated from the data
@balke1997threshold @obstfeld1997nonlinear. Let the spread $s_t$ of @sec-no-arbitrage-band be
measured from the centre of the band. The band is then $abs(s_t) <= theta$, and the band threshold
autoregressive (band TAR) model is
$ Delta s_t = cases(
    c_- + rho_"out" s_(t-1) + epsilon_t & "if" s_(t-m) < -theta,
    c_0 + rho_"in" s_(t-1) + epsilon_t & "if" abs(s_(t-m)) <= theta,
    c_+ + rho_"out" s_(t-1) + epsilon_t & "if" s_(t-m) > theta,
  ) $
where lagged changes of the spread are left out for clarity. In the full model they are present, and
they absorb serial correlation as in the ADF regression of @sec-stationarity. When the spread is
itself estimated, as the residual of a fitted relation, and is then modelled as if it had been
observed, the tests that follow ignore that estimation, and their $p$-values are conditional on the
estimated weights.

Inside the band the constant is $c_0$ and the slope $rho_"in"$. Below and above the band each side has its own constant, $c_-$ and $c_+$, while the two
sides share the slope $rho_"out"$. The separate constants matter because a band of inaction implies
that a spread reverts to the edge of the band, and not to its centre. They allow such a spread to be
fitted. The thermostat of @sec-no-arbitrage-band behaves in the same way: a temperature that strays
outside its range is brought back to the nearer limit of the range, not to the middle.

Which regime applies in period $t$ is decided by the spread $m$ periods earlier, called the
transition variable. The model is a band TAR because a symmetric band around the centre separates
its regimes. The linear error-correction model is the special case in which the constants and the
slopes are the same in every regime. The band then plays no role.

=== Inner and Outer Regimes, the Delay and Regime Half-Lives

The two slopes carry the meaning of the model. Inside the band the spread may wander like a random
walk, $rho_"in" = 0$, or it may revert only slowly. Outside the band it is pulled back,
$-2 < rho_"out" < 0$. A spread that has a unit root inside the band but reverts outside it is said
to have a partial unit root @fattouh2010dynamics.

Each regime also has its own half-life. As in @sec-cointegration, the half-life is the number of
periods until half of a gap is gone, $ln 2 slash abs(ln abs(1 + rho))$, here computed with that regime's
slope. In the outer regime the half-life is finite. In the inner regime it is infinite when
$rho_"in" = 0$, since a gap that is never pulled back never shrinks by half.

The delay $m$ is the number of periods between the spread that decides the regime and the change
that spread governs. Its value is not known in advance. Arbitrage takes time
(@sec-market-integration), and how much time is not fixed. The model can therefore be estimated at
each delay in turn, with the results reported for all of them. One delay can be fixed in advance
as the reading of record, with the others reported beside it, so that no delay is chosen for its
fit.

The threshold $theta$ is measured in the units of the spread. It is a guide to what arbitrage costs,
because arbitrage pays only beyond it. It is not, however, a measure of those costs.

The distinction between the two regimes matters most when the band changes. A band that widens would
mean that a larger gap is needed before the series move back together, which is what costlier
arbitrage would produce. A broken link is different: in it, no gap of any size is corrected
(@sec-market-fragmentation). A linear test cannot tell the two apart. Applied to a spread with a
band, it blends a regime without reversion and a regime with it into one.

=== Grid-Search Estimation of the Threshold

The difficulty with the threshold is that no formula gives it. It is found instead by a search over
a grid of candidate values. For each candidate $theta$ the band TAR model is fitted by least
squares, and the candidate that leaves the smallest sum of squared residuals is the estimate,
$ hat(theta) = arg min_(theta in Theta) "SSR"(theta). $
In words, the estimate is the edge of the band at which the model fits the data best. The grid
$Theta$ is trimmed so that each regime has enough observations to be estimated. It may run
between two percentiles of the size of the lagged spread, such as the 10th and 90th, since a
candidate near either extreme would leave almost no observations on one side of it. Because the
grid follows the spread, a spread that ranges more widely moves the grid further out and can move the
estimate with it, with no change in what arbitrage costs. That is one reason the threshold is not a measure of
those costs. The search is repeated at every
delay.

How well the data locate the threshold depends on how sharply the fit changes from one candidate to
the next. If the sum of squared residuals drops clearly at one value, that value stands out. Where
the sum is almost flat across the grid, the data hardly locate the edge of the band, and the
threshold is said to be weakly identified. Two risks follow. The estimate may then sit at the edge
of the grid, where it is chosen by the trimming and not by the data. It may also jump when the
delay, the units of the series or the treatment of a single observation changes.

=== Testing for a Threshold

Before a threshold is interpreted, the prior question is whether a band exists at all. The
difficulty is that the threshold exists only under the alternative that a band is present. Under
the null there is no band, and so no threshold to estimate. The test is therefore of the kind
described for parameters that appear only under the alternative. Its null is a linear model, in
which every coefficient, the constants, the slopes and the lagged changes, is the same in every
regime. This null is tested by a sup-Wald statistic computed over the grid of candidate thresholds
(@sec-inference): the Wald statistic is calculated at each candidate, and the largest value is
taken.

The distribution of this statistic is not chi-squared. Its
critical values are found instead by the bootstrap of @sec-bootstrap, which regenerates the series
from the model fitted under the null and recomputes the statistic @hansen1996inference. Tests of a
threshold and of a unit root in a threshold autoregression are set out by
#cite(<caner2001threshold>, form: "prose"). The distribution of the statistic depends on whether the
spread is stationary or has a unit root, which is not known in advance. The bootstrap can therefore
be run both ways, and the larger of the two $p$-values is the cautious reading.

A rejection of the null calls for a second look. It can come from the constants alone, which is a
shift in the level of the spread and not a change in how the spread adjusts. Wald tests of each
group of coefficients, the constants, the slopes and the lagged changes, then say which of them
differ between the regimes.

Whether the outer regime reverts is a separate question, about $rho_"out"$. It is read from the $t$
statistic on that coefficient. The critical values of that statistic are not the standard normal
ones, and they too are found by bootstrap, here the one under a unit root, which is its null. The two tests are kept apart for a reason: a finding that
the series are not cointegrated in a linear test leaves open whether the spread reverts outside a
band.

=== Bootstrap Intervals for the Threshold

An estimated threshold is uncertain, and an interval says how uncertain. The interval is a bootstrap
percentile interval of the kind described in @sec-bootstrap. New series
are simulated from the fitted model, the threshold is re-estimated on each, and the range that holds
the central 90 per cent of the estimates is the interval. A wide interval means that the estimate
moves a good deal from one simulated sample to the next, and a narrow one that it hardly moves.

A fitted model can be unstable, with a root inside the unit
circle (@sec-cointegration), so that some of the series simulated from it run away from any
plausible range. These draws are dropped and counted. An interval that rests on too many dropped
draws is marked as not reliable.

The interval also has a limit. No theory guarantees that it covers the true threshold at its stated
rate, so it shows how sensitive the estimate is and not an exact level of confidence. This matters
when two thresholds, one before and one after a date, are compared by whether their intervals
overlap. For intervals that do have their stated coverage, requiring them to be disjoint is a
stricter standard than testing the difference (@sec-inference). Where the intervals have no such
guarantee, they may be too narrow, and two of them can then fail to overlap more readily than the
precision of either threshold supports.

== Returns, Hedging and Risk Measures <sec-risk-background>

The earlier sections ask whether prices are tied together. This one asks what such a tie is worth
to a firm that carries the risk of a price. It defines the return, the unit in which that risk is
measured, and the hedge that offsets one price with another. It then sets out two measures of the
risk that a hedge leaves, and the tests of whether those measures were right.

=== Log Returns and Their Moments

A price level says where a market stands. Risk concerns how far it moves from one day to the next,
and that move is measured as a return. The log return is the change in the logarithm of the price,
$ r_t = ln p_t - ln p_(t-1), $
which is close to the percentage change when the move is small. Log returns have two useful
properties @campbell1997econometrics. They add up over time, so the daily log returns of a week sum
to the log return over the week. And a rise and the fall that undoes it have the same size: in
percentages a rise of 25 per cent is undone by a fall of 20 per cent, while in logarithms the two
moves are equal and opposite. A price at or below zero has no logarithm, so a log return into or
out of such a price does not exist, and the day drops out of any calculation in logarithms.

A series of returns is summarised by its moments. The mean is the average return. The standard
deviation of the returns, defined in @sec-inference, is called their volatility. Daily volatility
is put on a yearly scale by multiplying it by $sqrt(252)$, the conventional number of trading days
in a year. The reason is that the variances of independent daily returns add up over the year, so
the standard deviation grows with the square root of the number of days. Computed over a window
that moves through the sample, the standard deviation shows how volatility changes over time.

Two further moments describe the shape of the distribution. Skewness is the average cubed deviation
from the mean, divided by the cube of the standard deviation. It is zero for a symmetric
distribution, and negative when large falls are more common than large rises of the same size.
Kurtosis is the average fourth power of the deviation, divided by the fourth power of the standard
deviation, and it measures how often extreme values occur. It is three for the normal distribution,
so excess kurtosis, kurtosis less three, is zero there and positive when the tails are fat. The
Jarque--Bera test @jarque1980efficient combines the two. With skewness $S$ and excess kurtosis $K$
in a sample of $n$ observations,
$ "JB" = n / 6 (S^2 + K^2 / 4). $
The statistic is close to zero for normal data and grows with any departure in either moment. When
the data are normal it follows approximately a chi-squared distribution with two degrees of
freedom, so it is read as a test in the usual way.

Daily returns of financial assets, commodity futures among them, reject normality as a rule. They
also show volatility clustering: calm days tend to follow calm days, and turbulent days turbulent
ones @cont2001empirical. Volatility clustering also makes neighbouring days dependent, which the
chi-squared reference of the Jarque--Bera test does not allow for, so a rejection on daily returns
overstates the evidence against normality. Both facts carry through the rest of this section. A measure of risk built
on the normal distribution understates how often extreme losses occur, and the days of a return
series are not independent even when the returns themselves are hard to predict. The Jarque--Bera
test assumes that the observations come from one stable distribution. Applied to price levels, which drift
without returning to a fixed level (@sec-stationarity), its verdict therefore carries no
information.

=== Cross-Hedging and Basis Risk

A firm that will buy or sell a commodity later faces a price it does not yet know. A holder of a
stock of crude loses if the price falls, and a refiner that must buy crude later loses if it rises.
A hedge is a position in futures (@sec-futures) chosen to gain when the exposure loses. The holder
sells futures, a short hedge, and the refiner buys them, a long hedge @hull2017options. Like
insurance, a hedge gives up the gain from a favourable move in return for protection against an
unfavourable one.

The size of the hedge is the hedge ratio $h$, the units of futures per unit of exposure. This $h$
is not the half-life of @sec-cointegration. With $r^s_t$ the return of the exposure and $r^f_t$
that of the futures, the holder's hedged return is
$ r^h_t = r^s_t - h thin r^f_t. $
The refiner is short the commodity and long the futures, so its hedged return is the same series
with the sign reversed. The two have the same variance, and the ratio that makes that variance
smallest therefore serves both. What differs is the tail in which the loss lies: the lower tail of
$r^h_t$ for the holder, and the upper tail for the refiner.

A hedge removes risk only to the extent that the futures price moves with the price of the
exposure. The gap between the two prices is the basis. When the exposure is the very asset that
the contract delivers, the basis narrows as the contract nears expiry, and little risk remains.
When the futures are on a different asset, the hedge is a cross-hedge. The basis of a cross-hedge can move for
reasons of its own: a change in the relative supply of the two goods, in the cost of moving one to
the market of the other, or in the premium for quality. The part of the exposure's movement that
the futures do not follow is called basis risk. Cross-hedging therefore depends directly on how
closely two markets are integrated (@sec-market-integration). Two prices held together by
arbitrage leave little basis risk, and two that drift apart leave much.

=== Minimum-Variance Hedge Ratio and Hedging Effectiveness

How much futures should a hedger hold? Too few leaves part of the exposure unprotected, and too
many creates a new exposure in the opposite direction. By @eq-var-diff, the variance of the hedged
return is
$ "Var"(r^s - h r^f) = "Var"(r^s) + h^2 "Var"(r^f) - 2 h "Cov"(r^s, r^f). $
The last term is the gain from hedging and the middle one its cost. The variance is smallest at
$ h^* = "Cov"(r^s, r^f) / "Var"(r^f), $
the minimum-variance hedge ratio @ederington1979hedging. It is the slope of a least-squares
regression of the exposure's returns on the futures returns (@sec-inference), so it is the number of
units by which the exposure moves, on average, for each unit that the futures move.

The hedging effectiveness of a ratio is the share of the exposure's variance that it removes,
$ "HE"(h) = 1 - "Var"(r^s - h r^f) / "Var"(r^s). $
An effectiveness of one means that the futures follow the exposure exactly, and one of zero that
the hedge removes nothing. At the minimum-variance ratio it equals the $R^2$ of the regression,
which is the squared correlation of the two returns. In the window in which the ratio was estimated
it therefore lies between zero and one. A ratio carried into another window is no longer the slope
there, so it removes less variance than the ratio estimated on that window would. If it adds
variance instead of removing it, its effectiveness is negative.

A static ratio is one slope, estimated over a window and then held. Re-estimated over a window that
moves through the sample, it becomes a rolling ratio, which shows how the slope changes over time.
A dynamic ratio changes every day with the variances and the covariance of the two returns. These
are commonly modelled as generalised autoregressive conditional heteroskedasticity (GARCH), in
which today's variance depends on the squared surprise in yesterday's return and on yesterday's
variance @bollerslev1986generalized. A dynamic ratio follows the volatility clustering of the daily
returns, at the cost of a model for the variances. The effectiveness of a static ratio and that of
a dynamic one, or of hedges of two different exposures, are therefore not like for like.

The ratio and its effectiveness are estimates and carry uncertainty. The standard error of a slope
given in @sec-inference assumes independent shocks with a constant variance, which volatility
clustering breaks. A stationary bootstrap (@sec-bootstrap) that resamples the pairs of returns
together keeps both the link between the two returns on the same day and the dependence across
neighbouring days. It gives percentile intervals for the ratio and for its effectiveness alike.

=== Value at Risk and Expected Shortfall

A hedge reduces risk, but it does not say how bad a bad day can be. Two measures answer that
question by looking at the tail of the distribution of returns. The value at risk (VaR) at a
confidence level $c$ is the loss exceeded on only a share $1 - c$ of days. At 95 per cent it is the
loss exceeded on one day in twenty. The expected shortfall (ES) is the average loss on those days.
Let $Q_(1 - c)$ be the $(1 - c)$-quantile of the return, the value below which that share of returns
falls. For the holder, whose loss lies in the lower tail,
$ "VaR"_c = -Q_(1 - c)(r), quad "ES"_c = -E[r | r <= -"VaR"_c]. $
For the refiner the same measures are read on the upper tail, with the sign of every return
reversed. Both are in units of return. Multiplied by the value of the position, they become a loss
in money.

Historical simulation estimates the VaR by the empirical quantile of the returns in a past window,
and the ES by the mean of the returns beyond it. It assumes no distribution, so the fat tails of
daily returns enter as they occurred. Its weakness is that it knows only its window: a kind of loss
the window never saw is absent from the estimate. At 99 per cent the estimate also rests on the few
worst days of the window, so it is imprecise, and a stationary bootstrap of the returns
(@sec-bootstrap) gives it a percentile interval.

Both measures are needed because the VaR has two faults. It says nothing about how far a loss goes
once the VaR is exceeded, so two positions with the same VaR can have very different worst days.
And the VaR of two positions combined can exceed the sum of their separate VaRs, which penalises
diversification. In its standard form the ES has neither fault, which makes it a coherent measure
of risk in the sense of #cite(<artzner1999coherent>, form: "prose"). Computed as the mean of a few
returns beyond the VaR in a short window, it keeps that property only approximately.

=== Backtesting Value at Risk

A VaR is a forecast, and a forecast can be checked against what happened. A weather forecaster who
gives a 5 per cent chance of rain should see rain on about one day in twenty. Rain on half the days
is a bad forecast, but so is no rain at all, and so is rain that always comes in week-long spells.
The check of a VaR against later returns is called a backtest.

A hit is a day on which the loss exceeds the VaR. If the model is right, a hit occurs on each day
with probability $1 - c$, independently of the days before. The test of unconditional coverage of
#cite(<kupiec1995techniques>, form: "prose") checks the first part. With $x$ hits in $n$ days, it
compares the likelihood of the hits at the stated rate $1 - c$ with their likelihood at the
observed rate $x slash n$,
$ "LR"_"uc" = -2 ln (c^(n - x) (1 - c)^x) / ((1 - x slash n)^(n - x) (x slash n)^x), $
and reads the statistic against a chi-squared distribution with one degree of freedom, as for any
likelihood-ratio test (@sec-inference). The test is two-sided. It rejects too few hits as well as
too many, since a model that is too cautious ties up more capital than the risk requires.

The chi-squared distribution is an approximation, and it is poor when few hits are expected. At 99
per cent, a window of a hundred days expects a single hit. The exact binomial probability of at
least $x$ hits (@sec-inference) needs no approximation and can be set beside the test. It is
one-sided. Where the hits exceed those expected, the one-sided reading of Kupiec's test has half its
two-sided $p$-value, and that half is the figure to compare with the exact probability.

The second part, independence, is tested by #cite(<christoffersen1998evaluating>, form: "prose").
The test compares the probability of a hit on the day after a hit with the probability of a hit on
the day after none. A model that is right on average but fails in runs gives no warning when it
matters most. The likelihood ratio again follows a chi-squared distribution with one degree of
freedom. The sum of the two statistics is the test of conditional coverage, read against two
degrees of freedom. Both tests have blind spots. Neither looks at how far a loss goes beyond the
VaR, which is what the ES measures, and the test of independence sees only clustering from one day
to the next.

A VaR estimated on one window and held fixed through a later one is a static forecast. If it fails
these tests in the later window, that is evidence that the risk there differed from what the
earlier window implied, allowing for the error in the earlier estimate and for the chance of a
false rejection. The
test therefore asks whether limits set in advance gave the protection they promised, and not
whether a model re-estimated as events unfolded would have done better. A failure also says that
the risk changed, not what changed it.
