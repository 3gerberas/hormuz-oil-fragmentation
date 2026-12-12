# Literature check of the section "Prices, Returns and the Calendar"

**Issue:** THS-119 (WRT-25) · **Date:** 2026-12-10 · **PR:** #136 (branch `THS-119-ch2-prices`, head acb2cb1)
**Question:** does each citation in the new section support its sentence, and which uncited claims
need a source?

## Scope and method

The code review of PR #136 checked correctness and house style. This check looks only at sources.
The two cited papers were checked against their committed summaries in `docs/papers/paper_summaries/`.
For the uncited claims, Crossref and OpenAlex were searched by method terms
(not author names), search only: nothing was downloaded and no PDF was opened. Each candidate's
metadata was matched to a Crossref record unless marked otherwise. Descriptions of what a paper shows
come from titles, abstracts and the standard literature, not from reading the full texts, so a page or
section should be checked before it is quoted.

The first pass used this repository's `refs.bib` and paper summaries. The question covers six
claims in one section of about two pages.

## The cited sources

| Sentence in the section | Source | Supported? | Evidence |
|---|---|---|---|
| Shanghai's calendar is taken as the reference, "as Zanatta (2025) does for a system that contains the same three markets" | `zanatta2025statarb` | Yes | Summary 06, line 54: the Shanghai calendar is the reference because it is the shortest series, and nulls are preserved. Line 38: four benchmarks (Brent, WTI, Dubai, Shanghai), which the wording "contains" allows for. |
| SC "adjusts to Brent and WTI in its overnight session, when the Atlantic markets are open" | `yang2020transmission` | Yes | Summary 08, lines 42-43 and 188-189: SC adjusts in the whole sample and overnight; in the daytime session its adjustment is not significant and it leads. |
| Jarque-Bera statistic and its chi-squared(2) null | `jarque1980efficient` | Yes | The formula and the null distribution were checked in the code review. |

## Uncited claims and the sources found

Grade A is the source an examiner would expect; B supports it; C is context.

| # | Claim in the section | Grade | Source | DOI | Verified |
|---|---|---|---|---|---|
| 1 | Log returns are close to percentage changes, add over time, and are symmetric for a rise and its reversal | A | Campbell, Lo and MacKinlay (1997), *The Econometrics of Financial Markets*, Princeton University Press | 10.1515/9781400830213 | Crossref; the section (ch. 1) is not checked |
| 1 | (alternative) | A | Tsay (2010), *Analysis of Financial Time Series*, 3rd ed., Wiley | 10.1002/9780470644560 | Crossref; the chapter (ch. 1) is not checked |
| 2 | Annualising by the square root of 252 assumes independent returns | A | Diebold, Hickman, Inoue and Schuermann (1998), "Converting 1-day volatility to h-day volatility: scaling by sqrt(h) is worse than you think", *Risk* 11 | none | Authors, year and title in OpenAlex; journal, volume and pages **unverified** |
| 2 | (verified alternative) | B | Danielsson and Zigrand (2006), "On time-scaling of risk and the square-root-of-time rule", *Journal of Banking & Finance* 30(10), 2701-2713 | 10.1016/j.jbankfin.2005.10.002 | Crossref |
| 3 | Daily returns of commodity futures reject normality as a rule (fat tails) | A | Cont (2001), "Empirical properties of asset returns: stylized facts and statistical issues", *Quantitative Finance* 1(2), 223-236 | 10.1080/713665670 | Crossref |
| 3 | (commodity prices specifically) | B | Mandelbrot (1963), "The Variation of Certain Speculative Prices", *Journal of Business* 36(4), 394-419 | 10.1086/294632 | Crossref; end page not returned |
| 4 | A carried price gives zero returns, lowers measured volatility and makes successive returns look related | A | Lo and MacKinlay (1990), "An econometric analysis of nonsynchronous trading", *Journal of Econometrics* 45(1-2), 181-211 | 10.1016/0304-4076(90)90098-E | Crossref |
| 4 | (the original result) | A | Scholes and Williams (1977), "Estimating betas from nonsynchronous data", *Journal of Financial Economics* 5(3), 309-327 | 10.1016/0304-405X(77)90041-1 | Crossref |
| 5 | Settlements struck at different times of day lower the measured daily correlation and can make one market appear to follow another | A | Burns, Engle and Mezrich (1998), "Correlations and Volatilities of Asynchronous Data", *Journal of Derivatives* 5(4), 7-18 | 10.3905/jod.1998.408000 | Crossref (the often-quoted DOI ending 408005 is a different paper) |
| 5 | (across time zones, daily data) | B | Martens and Poon (2001), "Returns synchronization and daily correlation dynamics between international stock markets", *Journal of Banking & Finance* 25(10), 1805-1827 | 10.1016/S0378-4266(00)00159-X | Crossref |
| 5 | (sampling interval and correlation, the "Epps effect") | B | Epps (1979), "Comovements in Stock Prices in the Very Short Run", *JASA* 74(366), 291-298 | 10.1080/01621459.1979.10482508 | Crossref |
| 6 | Power and the sampling frequency (see the finding below) | A | Shiller and Perron (1985), "Testing the random walk hypothesis: power versus frequency of observation", *Economics Letters* 18(4), 381-386 | 10.1016/0165-1765(85)90058-8 | Crossref |
| 6 | (the same for cointegration) | A | Hakkio and Rush (1991), "Cointegration: how short is the long run?", *Journal of International Money and Finance* 10(4), 571-581 | 10.1016/0261-5606(91)90008-8 | Crossref |
| 6 | (speed of adjustment depends on the sampling interval) | B | Phillips (1991), "Error Correction and Long-Run Equilibrium in Continuous Time", *Econometrica* 59(4), 967-980 | 10.2307/2938169 | Crossref; end page not returned |

Further verified works the search found, useful only if the text goes deeper: Otero and Smith (2000),
*Economics Letters* 67(1), 5-9, 10.1016/S0165-1765(99)00245-1; Lahiri and Mamingi (1995), *Economics
Letters* 49(2), 121-124, 10.1016/0165-1765(95)00668-6; Zhou (2001), *Southern Economic Journal* 67(4),
906-921, 10.1002/j.2325-8012.2001.tb00380.x; Haug (2002), *Oxford Bulletin of Economics and Statistics*
64(4), 399-412, 10.1111/1468-0084.00025; Granger and Siklos (1995), *Journal of Econometrics* 66(1-2),
357-369, 10.1016/0304-4076(94)01622-7; Marcellino (1999), *JBES* 17(1), 129-136,
10.1080/07350015.1999.10524802; Pierse and Snell (1995), *Journal of Econometrics* 65(2), 333-345,
10.1016/0304-4076(93)01589-E; Atchison, Butler and Simonds (1987), *Journal of Finance* 42(1), 111-118,
10.2307/2328422 (end page unverified).

## Finding: the sentence on weekly sampling overstates the loss of power

The section says that weekly sampling works "at the price of about a fifth as many observations and
therefore less power". For the long-run questions of this thesis the literature qualifies this.
Shiller and Perron (1985) for unit-root tests and Hakkio and Rush (1991) for cointegration tests find
that, over a fixed calendar span, sampling more often adds little power: power depends mainly on the
length of the period covered, not on the number of observations within it. Daily and weekly samples of
this thesis cover the same span, so their long-run tests should differ in power by much less than a
factor of five. What daily data add is short-run detail. In the window after the closure the span is
short whatever the frequency, which is the point that @sec-power makes.

Suggested wording, replacing the clause:

> Sampling once a week, here on Monday, absorbs much of this offset without removing it, because a
> one-day lag is a smaller part of a weekly return. It gives about a fifth as many observations, but
> over the same span, and the power of tests of a long-run relation depends mainly on the length of the
> period covered rather than on the number of observations within it (Shiller and Perron, 1985; Hakkio
> and Rush, 1991). What daily data add is short-run detail.

The sentence that follows, that a speed of adjustment per day and one per week "are not compared
directly", agrees with Phillips (1991): the discrete error-correction coefficient depends on the
sampling interval.

## Recommendation

Add six references, each to the sentence it supports, and reword the power clause:

| Claim | Add |
|---|---|
| 1 Log returns | Campbell, Lo and MacKinlay (1997) |
| 3 Fat tails | Cont (2001) |
| 4 Carried prices | Lo and MacKinlay (1990) |
| 5 Different closing times | Burns, Engle and Mezrich (1998) |
| 6 Frequency and power | Shiller and Perron (1985) and Hakkio and Rush (1991), with the new wording |

Claim 2 already states its assumption ("if daily returns are independent"), so it needs no source.
If one is wanted, use Danielsson and Zigrand (2006), which is verified, rather than Diebold et al.
(1998), whose journal details are not.

## Search record

Crossref `query.bibliographic` and OpenAlex search, run from
a scratch script (not kept): nine DOI
checks, and queries on asynchronous correlations, square-root-of-time scaling, power versus frequency
of observation (unit root and cointegration), temporal aggregation of unit-root and cointegration
tests and of error-correction models, nonsynchronous trading and stale prices, the Epps effect, returns
synchronisation, stylised facts and speculative prices. Two Crossref queries hit rate limits (Chambers,
2011, on cointegration and sampling frequency, which was left out as unverified). Fama (1965) was left
out because its DOI could not be confirmed.
