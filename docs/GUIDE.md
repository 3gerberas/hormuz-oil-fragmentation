# Project Guide: Oil Markets and the Strait of Hormuz

*A guide to the project for readers who do not work with statistics. It assumes
no background in economics or econometrics, and explains every term it uses.
The full read is about an hour; the summary below takes five minutes.*

## The project in five minutes

In March 2026, shipping through the Strait of Hormuz was seriously disrupted
during a war involving Iran. Roughly a fifth of the world's oil normally passes
through that one narrow channel, and most of it goes to Asia.

This project asks a specific question about that event: **did it change the way
three major oil markets move in relation to one another?** The three are Brent,
the Atlantic reference price; WTI, the American one; and Shanghai INE SC, the
Asian one, whose deliverable grades include Middle Eastern crude.

The question is not whether oil got more expensive. It did, and that alone would
prove nothing. Prices can all rise together and stay tightly linked. What the
project examines is the **relationship**: whether the three prices still move as
a connected system, or whether the Asian price has started to drift on its own.

The method is a before-and-after comparison, split at **2 March 2026**, the day
the closure was announced. The data runs from March 2018, when the Shanghai
contract began trading, to the end of September 2026. Four kinds of evidence are
gathered: whether a stable long-run relationship survives, whether Shanghai's
price still corrects when it drifts from that relationship, whether the price gap
traders will tolerate before acting has widened, and whether hedging an Asian oil
position with Brent futures became riskier.

Either answer is useful. If the links weakened, that is evidence of a market
pulling apart under pressure. If they held, that is evidence of a system more
robust than the headlines suggested.

**Where it stands (15 November 2026):** every test has been run and the thesis is
written. The short answer is that the project **does not find that the market
broke apart, and cannot show that it stayed whole either**: seven months of data
after the closure is too little to settle it. A risk model built on the calm
years did fail after the closure.
[Part 9](#9-what-did-the-project-find) gives the findings in plain terms.

### How to read this guide

| If you want | Read |
|---|---|
| The question and why it matters | Parts 1 and 3 |
| Background on the three markets and the Strait | Part 2 |
| What the project uses and produces | Parts 4 to 6 |
| How the work is actually done | Part 7 |
| The concepts, in plain terms | Part 8, and the dictionary in Part 13 |
| What the project found, and how to judge it | Parts 9 to 11 |

Parts 1, 3 and 8 are the shortest path to understanding the project. Part 7 is
the longest section and the most technical; it can be skipped on a first read.

## Table of Contents
1. [The Big Question](#1-the-big-question)
2. [Histories of the Benchmarks and the Strait](#2-histories-of-the-benchmarks-and-the-strait)
   1. [What is an oil benchmark?](#21-what-is-an-oil-benchmark)
   2. [Brent: a North Sea price that became international](#22-brent-a-north-sea-price-that-became-international)
   3. [WTI: a U.S. oil price connected to Cushing](#23-wti-a-us-oil-price-connected-to-cushing)
   4. [Shanghai INE SC: an Asia-focused futures contract](#24-shanghai-ine-sc-an-asia-focused-futures-contract)
   5. [The Strait of Hormuz: geography and oil trade](#25-the-strait-of-hormuz-geography-and-oil-trade)
   6. [How conflicts can affect oil prices](#26-how-conflicts-can-affect-oil-prices)
   7. [What past conflicts did to oil prices](#27-what-past-conflicts-did-to-oil-prices)
   8. [The 2026 event in the price data](#28-the-2026-event-in-the-price-data)
   9. [What this history means for the thesis](#29-what-this-history-means-for-the-thesis)
3. [The Story in Plain Language](#3-the-story-in-plain-language)
4. [The Three Price Series in This Project](#4-the-three-price-series-in-this-project)
5. [What Goes Into the Project?](#5-what-goes-into-the-project)
6. [What Should Come Out?](#6-what-should-come-out)
7. [How the Project Works, Step by Step](#7-how-the-project-works-step-by-step)
   1. [Collect the price data](#71-collect-the-price-data)
   2. [Check and line up the dates](#72-check-and-line-up-the-dates)
   3. [Build comparable oil-price series](#73-build-comparable-oil-price-series)
   4. [Check that the tools work on earlier research](#74-check-that-the-tools-work-on-earlier-research)
   5. [Look for changes around the Hormuz closure](#75-look-for-changes-around-the-hormuz-closure)
   6. [Check how prices move back together](#76-check-how-prices-move-back-together)
   7. [Measure the risk of using one market to protect against another](#77-measure-the-risk-of-using-one-market-to-protect-against-another)
   8. [Turn the calculations into tables, pictures, and writing](#78-turn-the-calculations-into-tables-pictures-and-writing)
8. [Big Ideas, Explained Simply](#8-big-ideas-explained-simply)
   1. [What does “cointegration” mean?](#81-what-does-cointegration-mean)
   2. [What is a market break?](#82-what-is-a-market-break)
   3. [What does price adjustment mean?](#83-what-does-price-adjustment-mean)
   4. [What is a no-arbitrage band?](#84-what-is-a-no-arbitrage-band)
   5. [What is hedging, and what is risk?](#85-what-is-hedging-and-what-is-risk)
   6. [How sure is "sure"? Estimates, ranges, and significance](#86-how-sure-is-sure-estimates-ranges-and-significance)
9. [What Did the Project Find?](#9-what-did-the-project-find)
10. [How to Tell What the Results Mean](#10-how-to-tell-what-the-results-mean)
11. [What the Project Can and Cannot Prove](#11-what-the-project-can-and-cannot-prove)
12. [Where the Inputs, Code, and Outputs Live](#12-where-the-inputs-code-and-outputs-live)
13. [Small Dictionary of Important Words](#13-small-dictionary-of-important-words)

## Quick Abbreviation Key

When one of these shortened names or codes appears later, use this key to decode it:

| Short form or code | Meaning in this guide |
|---|---|
| **BFOET** | [Brent, Forties, Oseberg, Ekofisk, and Troll], the five North Sea crude grades in the Brent benchmark. |
| **b/d** | [Barrels per day], a measure of how much oil flows or is produced in one day. |
| **BZ=F** | [Yahoo Finance ticker for NYMEX Brent Last Day Financial futures]. |
| **CL=F** | [Yahoo Finance ticker for NYMEX WTI front-month futures]. |
| **CME** | [Chicago Mercantile Exchange]; CME Group is the parent company of the exchange associated with WTI futures. |
| **CNY** | [Currency code for the Chinese yuan]. |
| **CSV** | [Comma-separated values], a plain-text format for rows and columns. |
| **DCOILBRENTEU** | [FRED series code for Europe Brent spot oil prices]. |
| **DCOILWTICO** | [FRED series code for WTI at Cushing spot oil prices]. |
| **DEXCHUS** | [FRED series code for Chinese yuan per U.S. dollar]. |
| **EIA** | [U.S. Energy Information Administration], a U.S. government agency that publishes energy data and analysis. |
| **ES** | [Expected Shortfall], the average loss on the especially bad days beyond a VaR warning level. |
| **F1–F8** | [Figure numbers] used to organize the thesis pictures. |
| **FFR** | [Fanelli, Fontana, and Rotondi], the authors of the published study the project first tries to reproduce. |
| **FRED** | [Federal Reserve Economic Data], the Federal Reserve Bank of St. Louis data service. |
| **ICE** | [Intercontinental Exchange], the exchange group that owns the exchange where ICE Brent futures trade. |
| **INE** | [Shanghai International Energy Exchange], the Chinese exchange where SC crude-oil futures trade. |
| **NYMEX** | [New York Mercantile Exchange], the exchange associated with the WTI and `BZ=F` futures used in the project. |
| **PDF** | [Portable Document Format], a file type used for the finished thesis. |
| **RMB** | [Renminbi], the name of China's currency; yuan is its main unit, and CNY is its currency code. |
| **SC** | [Shanghai crude-oil futures contract], the INE contract used as the Asia-facing oil price in this project. |
| **SC0** | [AkShare label for the Shanghai main-contract series], which follows the most actively traded contract, not always the nearest delivery contract. |
| **SC_ALL** | [Archive of every listed Shanghai SC futures contract by trading day], used to select the nearest delivery contract. |
| **SCYYMM** | [Shanghai SC contract code with a two-digit year and delivery month], for example, SC2610 means October 2026 delivery. |
| **SHA-256** | [A 256-bit hash algorithm] used to make a file fingerprint that can reveal whether the file changed. |
| **SVG** | [Scalable Vector Graphics], an image format that stays sharp when enlarged. |
| **T1–T35** | [Table numbers] used to organize the thesis tables. |
| **U.K.** | [United Kingdom]. |
| **U.S.** | [United States]. |
| **USD** | [United States dollar], the currency code used for dollar prices. |
| **VaR** | [Value at Risk], an estimate of a loss level that should only be exceeded a stated fraction of the time under the model. |
| **WTI** | [West Texas Intermediate], the U.S. crude-oil benchmark priced around Cushing, Oklahoma. |

## 1. The Big Question

The project asks:

> **Did the 2026 disruption to shipping through the Strait of Hormuz change how three important oil markets move in relation to one another?**

The Strait of Hormuz is a narrow sea passage used by ships carrying oil. In March 2026, the passage was seriously disrupted. The project treats **2 March 2026** as the point to compare what happened before with what happened after.

### What does “connected markets” mean?

Consider three merchants selling a similar product in different cities. Their prices need not match on any given day, and usually will not. But if the three can trade with one another, a price that drifts too far out of line creates an opportunity, and acting on it tends to pull the prices back toward a common pattern. The connection shows up over time, in the way the prices move together, rather than in any single day's figures.

Oil markets work in much this way. Traders buy in one place and sell in another when the difference is wide enough to cover the cost of moving the cargo. That activity is what keeps the prices tied. Disrupted shipping makes it harder, slower and more expensive, and so weakens the tie.

The project asks whether the usual links between the three oil markets became weaker or changed after the disruption. “Fragmented” here means that the markets may no longer move together in the same dependable way. It does **not** mean that all oil trade stopped or that the three prices must become completely unrelated.

### The question is about relationships, not just prices

Seeing oil prices rise during a crisis would not answer the project question. Prices could all rise together and still remain closely connected. Or two prices could move in different directions for a while, then return to their usual relationship.

So the project looks at the pattern connecting the prices over time. It compares data before and after the disruption, then checks several clues:

1. **Did the long-term price relationship change?** The prices do not need to match exactly; the question is whether they still follow a stable shared pattern.
2. **Did Shanghai's oil price stop correcting when it drifted away from that pattern?** If it corrects less, the link may have weakened. The project also checks whether the direction of correction changed.
3. **Did the no-arbitrage band get wider?** This is the range of price gaps too small to be worth acting on, given what it costs to move oil. It is the "wait and see" zone, and this guide calls it the **no-arbitrage band** throughout. A wider band means a larger gap is needed before traders step in.
4. **Did the change make it riskier to use one market's contracts to protect against price changes in another market?** This connects the market question to practical risk management.

The project also counts how many long-term links appear to remain, but that count is treated as a clue rather than the main proof. The period after the disruption is short, so that particular calculation is less certain.

### What would count as an answer?

The answer will come from several checks, not from one chart or one number. If the evidence shows that the links weakened, the project can report that as evidence of greater separation. If the links stayed similar, that is also an important answer: the markets may have remained connected despite the shipping shock. The project must also explain uncertainty and avoid claiming more than the data can show.

At this point, this section explains the question, **not the final finding**. We will describe what the project actually found in [Part 9](#9-what-did-the-project-find) after checking its generated results.

## 2. Histories of the Benchmarks and the Strait

### 2.1 What is an oil benchmark?

Oil is not all exactly the same. It comes from different places and can differ in how thick it is and how much sulfur it contains. A **benchmark** is a well-known reference price that people use to describe or calculate the price of many kinds of oil. Think of it like a ruler: it gives people a shared scale, but it does not mean every barrel is identical.

Brent, WTI, and Shanghai INE SC became important in different places and at different times. Knowing their histories helps explain why this project compares them instead of treating them as three copies of the same price.

### 2.2 Brent: a North Sea price that became international

Brent began as a name for oil from a North Sea field. Physical Brent cargoes began trading in the early 1980s. The first Brent futures contract started trading on the International Petroleum Exchange in **June 1988**; that exchange is now part of ICE. Futures made it easier for oil companies and traders to agree on a standard price and protect themselves from future price changes.

The original Brent field did not produce enough oil forever. As production declined, other nearby North Sea oil streams were added over the years. The benchmark therefore grew from oil from one field into a group of deliverable grades, commonly called **BFOET**: Brent, Forties, Oseberg, Ekofisk, and Troll. Today, many oil prices around the world are set as “Brent plus or minus an amount.” The [history from ICE](https://www.ice.com/evolution-of-brent-its-markets-and-why-its-ecosystem-is-relied-upon-by-commercial-participants) describes that growth and the links between physical oil trading and futures.

**For this project:** the data plan uses `BZ=F`, a NYMEX Brent futures contract that settles against the ICE Brent price. It is a useful Brent futures price series, but it is not itself the ICE-listed Brent contract. We will explain that data choice again in the inputs section.

### 2.3 WTI: a U.S. oil price connected to Cushing

**WTI** means West Texas Intermediate. It is a light, low-sulfur U.S. crude oil. NYMEX began trading WTI futures on **30 March 1983**, when the oil market was changing from prices largely set by producers toward prices discovered through open trading. The exchange chose **Cushing, Oklahoma**, as the delivery point because it already had many pipelines, storage tanks, and oil connections. [CME Group's history of the contract](https://www.cmegroup.com/openmarkets/energy/2023/the-40-year-story-of-a-crude-oil-benchmark.html) explains why the location mattered.

WTI became a major U.S. price reference. But a price at Cushing can be affected by U.S. pipelines, storage, and local supply and demand. That means WTI and Brent can move differently even though both are important crude-oil prices. The history is a reminder that a benchmark reflects both the oil and the place where its market works.

### 2.4 Shanghai INE SC: an Asia-focused futures contract

China tried setting up a petroleum exchange in the early 1990s, but that market soon closed. Decades later, the Shanghai International Energy Exchange (INE) launched its crude-oil futures contract, called **SC**, on **26 March 2018**. The contract was designed for the large Asian oil market and to give buyers and sellers a price reference closer to that region.

Unlike Brent and WTI, SC is priced in **Chinese yuan (RMB)** and allows physical delivery of oil. Its approved oil grades include Middle Eastern crude, making it especially relevant to the project's question about Gulf shipping and Asian prices. The [official INE description](https://www.ine.cn/eng/market/futures/energy/sc/) gives the contract details; the [Chinese government's launch announcement](https://english.www.gov.cn/state_council/ministries/2018/02/10/content_281476042464868.htm) explains the 2018 launch and the aim of building an Asia-Pacific price reference.

### 2.5 The Strait of Hormuz: geography and oil trade

The Strait lies between Iran to the north and Oman's Musandam Peninsula to the south. It connects the Persian Gulf to the Gulf of Oman and then the Arabian Sea. Long before modern oil tankers existed, this waterway connected trade around the Gulf with routes across the Indian Ocean. In the modern oil era, growing exports from Gulf countries made it one of the world's most important narrow shipping passages.

The scale helps explain why people pay attention to it: the U.S. Energy Information Administration estimated that about **20.9 million barrels of oil per day** passed through Hormuz in the first half of 2025. That was about one-fifth of global petroleum use. Most of the crude oil and similar liquids going through it were headed to Asian markets. There are pipelines that can bypass the Strait, but they cannot replace all the shipping capacity: Saudi Arabia's East-West line and the UAE's Abu Dhabi line together offer roughly 4.7 million barrels per day against a flow of nearly 21 million. See the [EIA's Strait of Hormuz overview](https://www.eia.gov/international/content/analysis/special_topics/World_Oil_Transit_Chokepoints/) for flow estimates and alternatives.

![Map of the Persian Gulf showing the Strait of Hormuz between Iran and Oman's Musandam Peninsula, with the shipping route out through the Gulf of Oman toward Asia](images/hormuz_map.png)

*The Strait at its narrowest is about 33 kilometres wide, with shipping lanes narrower still. The jagged southern shore is the Musandam Peninsula, an exclave of Oman separated from the rest of the country by the UAE. Coastlines are drawn from Natural Earth data, not sketched.*

### 2.6 How conflicts can affect oil prices

A war does not push the oil price in one automatic direction. Prices depend on what traders think may happen to the supply of oil, how long a disruption might last, and whether other producers or stored oil can replace the missing barrels.

There are three useful pieces to keep separate:

1. **Oil actually stops reaching buyers.** A damaged oil field, refinery, pipeline, or export terminal can reduce the amount available. If other suppliers cannot replace it quickly, prices can rise.
2. **Oil might be disrupted, even if it is still flowing.** Traders may pay more because they fear a future shortage. Economists call this extra amount a **risk premium**. Ships may also cost more to insure or take longer routes.
3. **The fear can later fade.** If shipping continues, other producers supply more, or the worst-case outcome does not happen, the risk premium can shrink and prices may fall again.

Oil supply and demand cannot change instantly. It can take years to develop a new oil field, and drivers and factories cannot quickly stop needing fuel. The U.S. Energy Information Administration explains that wars and other supply worries can therefore cause large but sometimes short-lived price moves; the size and duration depend partly on spare supply and stocks. See the [EIA's explanation of crude spot prices and geopolitical risk](https://www.eia.gov/finance/markets/crudeoil/spot_prices.php).

### 2.7 What past conflicts did to oil prices

Seven episodes, and the point of putting them together is that they reached the
oil market by **different routes**. Some removed barrels. Some only made moving
them riskier. In one case prices rose on fear alone and fell when the fear
resolved. A reader who expects "war, therefore higher oil" will mis-read most of
this table.

| Period | What happened | How it reached the oil market | What prices did |
|---|---|---|---|
| **1978-80** Iranian Revolution | Strikes and unrest during the revolution disrupted Iran's oil industry | **Barrels actually lost.** Iranian output fell by 4.8 million b/d by January 1979, about 7% of world production | More than doubled between April 1979 and April 1980. The Federal Reserve's account credits surging demand and precautionary hoarding for much of it, not the lost barrels alone |
| **1980-88** Iran-Iraq War | Iraq invaded Iran on 22 September 1980; a ceasefire took effect 20 August 1988 | **Production and export capacity**, hit unevenly by both sides over eight years | No single war-price line. Which facilities were down, and how much spare supply existed elsewhere, changed throughout |
| **1984-88** Tanker War | Attacks on neutral merchant shipping escalated sharply in 1984 | **Risk and cost of transit**, not lost production. Freight and insurance rose; routes lengthened | Raised the cost of moving oil rather than removing it. The Strait was dangerous but never continuously closed |
| **1987-88** Operation Earnest Will | The U.S. Navy escorted Kuwaiti tankers re-registered under the U.S. flag | **Reduced the shipping risk premium** by making passage defensible | Showed that the premium responds to perceived protection, not only to the threat itself |
| **1990-91** Gulf War | Iraq invaded Kuwait on 2 August 1990; a U.S.-led coalition expelled Iraqi forces in about six weeks from January 1991 | **Two large exporters removed at once**, plus the fear it would spread to Saudi Arabia | A sharp spike, then a fall as the outlook clarified. The EIA lists it among the major political oil-price shocks |
| **2003** Iraq War | U.S.-led invasion of Iraq in March | **Anticipated** supply loss, against inventories that were already low | Rose *before* the war: February WTI averaged close to \$36, a level unseen since October 1990, with OECD stocks at their lowest since March 2000. Then fell once fighting began and the feared disruption did not occur |
| **June 2025** Gulf tension | Regional tension and tanker incidents, with no blockade | **Pure risk premium.** Nothing physical was interrupted | Brent went from \$69 on 12 June to \$74 on 13 June while, in the EIA's words, "we have not seen maritime traffic through the Strait of Hormuz blocked" |
| **2026** Iran war | Strikes from 28 February; closure to U.S. and allied shipping announced 2 March | **Actual disruption to Hormuz transits**, changing repeatedly over months | The event this thesis measures. [Part 2.8](#28-the-2026-event-in-the-price-data) shows it |

Three things the table cannot carry.

**The 1980s episodes are nested, not consecutive.** The Tanker War happened
inside the Iran-Iraq War, and the American escort operation inside the Tanker
War. There was no separate, declared U.S.-Iran war, though there were lethal
direct clashes: in April 1988 the USS *Samuel B. Roberts* struck a mine and U.S.
forces destroyed Iranian platforms and ships in reply, and on 3 July 1988 the
USS *Vincennes* shot down Iran Air Flight 655, killing all 290 people aboard. On
scale, a U.S. Naval Institute tally counted 451 attacks on shipping through 1987
and 543 once 1988 is included; counts vary by source and window, and not every
vessel hit was a tanker.

**2003 is the episode most worth remembering**, because it runs opposite to
intuition. The price rose while war was feared and fell when war arrived. Dating
an effect from the day fighting starts would miss the entire build-up and then
record the relief as though it were the shock.

**2025 is the cleanest case of a risk premium**, because nothing physical
happened at all. The price moved several dollars on the expectation of
disruption, with traffic through the Strait never interrupted. That is the
mechanism this thesis has to separate from a genuine break in market structure.

For a long-run picture, the [EIA spot-price page](https://www.eia.gov/finance/markets/crudeoil/spot_prices.php)
carries a chart going back to the 1970s and explains why geopolitical shocks are
sometimes temporary and sometimes amplified by fear. Note that it is a
**spot-price** history, not the futures data this thesis uses.

### 2.8 The 2026 event in the price data

Everything above is background. This is the event itself, in the prices the
thesis actually studies.

![Line chart of Shanghai INE SC, Brent and WTI prices in dollars per barrel through 2026, flat near 65 dollars until the closure on 2 March, then rising above 100, peaking near 118 at the end of March, falling to about 72 by late June, and climbing again through September](images/events_2026.png)

The red line is the announced closure on 2 March. Everything shaded to the right
of it is the period this thesis treats as "after". The numbered markers:

| | Date | What it marks |
|---|---|---|
| **1** | 2 Mar 2026 | Iran's Revolutionary Guard announces the closure to U.S. and allied shipping |
| **2** | 12 Mar 2026 | Brent closes above \$100 for the first time in the episode |
| **3** | 31 Mar 2026 | Brent's highest close of the episode, about \$118 |
| **4** | 8 Apr 2026 | Pakistan-brokered ceasefire and a partial reopening |
| **5** | 19 Apr 2026 | Iran restricts most passage again |
| **6** | 26 Jun 2026 | Brent's low for the episode, about \$72 |
| **7** | 10 Sep 2026 | Renewed strikes |

What the chart shows without needing to be told: the three prices sat close
together and nearly flat for two months, jumped together at the closure, stayed
violently unsettled through the spring, fell back below pre-war levels by midsummer,
and rose again in September. The disruption was **not** a single switch thrown
once. That is why the project looks for several possible change dates rather
than assuming 2 March is the only one.

What the chart does **not** show is the thing the thesis is actually about.
These three lines mostly move together here, and that is the difficulty: the
question is not whether they all rose, but whether the *relationship* between
them changed underneath the common movement. A chart of levels cannot answer
that, which is why [Part 9](#9-what-did-the-project-find) looks at the gaps
between the prices instead.

Two honest caveats about this particular image. It is an overview figure
rather than an output of the thesis pipeline, so its Shanghai line is the
**main** SC contract rather than the nearest-delivery series the analysis uses,
and it applies its own currency conversion. It is here because it reads well,
not because it is the analytical series; the thesis's own figures are in Part 9.
Markers 2 and 3 are daily closing prices, so they fall on different days from the
intraday highs quoted in the project's written chronology.

### 2.9 What this history means for the thesis

These episodes do not all tell the same story. A revolution can reduce actual production; a tanker attack can make a shipping route feel risky; an invasion can remove oil from the market; and a war that does not interrupt supply can still move prices because traders fear it might. Sometimes prices rise sharply and stay high; sometimes they reverse when the feared shortage does not happen or other suppliers make up the difference.

That is why the thesis studies the **relationship among Brent, WTI, and Shanghai SC**, not just whether the world oil price rose during a war. The historical examples explain why the question is important. The later analysis tests whether the 2026 disruption changed those relationships and reports uncertainty rather than assuming that every military event has the same effect.

## 3. The Story in Plain Language

### Why this narrow sea passage matters

The Strait of Hormuz is a narrow route between the Persian Gulf and the open ocean. Oil from countries around the Gulf is carried through it on ships. When ships cannot safely or easily use an important route, moving oil can become slower, harder, or more costly.

The link between markets depends on the route between them being usable. When a route becomes slow, risky or expensive, a price difference that would once have been closed by moving cargo can persist instead. The comparison is imperfect in an obvious way: the Strait is not the only route oil can take, and the three markets in this project are connected by more than one path. But it explains why a shipping problem is a plausible cause of prices drifting apart.

### What happened in 2026?

The project focuses on the disruption associated with the 2026 war involving Iran. Air strikes began on **28 February 2026**. On **2 March**, Iran's Revolutionary Guard announced a closure of the Strait to U.S. and allied shipping. The situation then changed over time: there was a partial reopening in April, restrictions returned later that month, and ship traffic was still far below its earlier level on some days in August.

So “the closure” is a convenient short name for a long and changing disruption. It does **not** mean that every ship stopped passing through the Strait for the entire period. The project compares prices before and after 2 March, while also looking for evidence of changes at more than one date.

### How could shipping trouble affect prices?

Before the disruption, traders could respond when oil in one market became much cheaper than similar oil elsewhere. They might buy where it was cheaper and sell where it was more expensive. That activity can help bring the prices back toward their usual relationship.

If shipping becomes risky or costly, that response may be weaker or slower. A price gap that traders would normally act on might need to become larger before moving oil is worthwhile. Or the prices may stop correcting toward their earlier pattern as quickly. These are possibilities the project tests, not facts it assumes in advance.

### What is the project trying to learn from the story?

The project's three futures prices represent different places: Brent in the Atlantic market, WTI in the United States, and Shanghai INE SC in Asia. SC is especially useful here because its contract can be settled using oil grades from the Middle East. The project asks whether the disruption changed the links between these markets, including whether it became harder to use one market to manage price risk in another.

The project does not simply compare “before” and “after” and declare that the war caused every difference. Oil prices can change for many reasons, and the event itself unfolded in stages. The analysis looks for patterns that fit the research question, checks several explanations, and reports how uncertain the evidence is.

## 4. The Three Price Series in This Project

This part is about **what the data represents today and what role it plays in the analysis**. Part 2 tells how the benchmarks developed over time. Here, the important point is that these are three different reference prices, tied to different locations, oil qualities, and trading systems. They are not prices for three identical barrels.

The project compares **futures prices**. A futures contract is an agreement whose price is set for a future month. This matters because the main question is about links between these financial market prices. A physical spot price, which describes oil available for prompt delivery, is not automatically a fair substitute for a futures price.

Here is the short version of the price-code distinction: **`BZ=F`, `CL=F`, and SC are futures data; `DCOILBRENTEU` and `DCOILWTICO` are spot-price data.** Only the futures prices go into the main three-market system. The spot prices are downloaded separately as comparisons.

| Price series | In everyday terms | How this project uses it |
|---|---|---|
| **Brent** | A seaborne North Sea reference price used widely for oil traded around the Atlantic and beyond. Brent-linked oil can be a different grade from the oil represented by the benchmark. | The project downloads `BZ=F`, a NYMEX Brent futures series that cash-settles against the ICE Brent price. It is a futures measure, not the physical Dated Brent spot price and not the ICE-listed Brent contract itself. |
| **WTI** | A U.S. reference price for light, low-sulfur crude delivered around Cushing, Oklahoma. Its price is influenced by U.S. production, pipelines, and storage. | The project uses `CL=F`, the NYMEX front-month WTI futures series. WTI is the U.S. comparison price; its oil does not need to pass through Hormuz. |
| **Shanghai INE SC** | A Chinese futures price for a basket of deliverable crude oils, including Middle Eastern grades. It is designed for trading in the Asian market. | SC is the project's key Asia-facing series. It is priced in Chinese yuan and has physical delivery. The analysis records which SC contract is represented on each date and uses a nearest-contract series for the core comparison. |

![World map showing the three benchmark pricing points used in this project, Brent in the North Sea, WTI in the United States and Shanghai INE SC in China, with the tanker route from the Strait of Hormuz to Asia marked](images/benchmarks_map.png)

*The three prices this project compares, with the Hormuz route to Asia in red. The hollow markers are other regional benchmarks that exist but are not part of this study.*

### Why compare these three?

Brent gives the project a major seaborne Atlantic-basin reference. WTI adds the important U.S. market. Shanghai SC adds an Asian market whose deliverable oil grades include crude from the Middle East. Together, they let the project compare two widely used Atlantic/U.S. prices with an Asia-facing price that is more directly connected to Gulf crude.

Their prices will not normally be exactly equal. Oil quality, location, currency, delivery month, and shipping costs all matter. The project asks whether their **usual pattern of moving in relation to one another** changed; it does not assume that the three prices should match dollar for dollar.

### A comparison must use like-with-like data

The main analysis uses futures for all three markets. Using a spot Brent price beside futures prices for WTI and SC could make a difference between *types of price* look like a difference between *markets*. The proposal notes that Dated Brent, a physical spot measure, separated sharply from Brent futures during 2026. The project therefore keeps spot prices for a clearly labelled robustness check, not as a replacement for the main futures data.

SC also needs special care because it is priced in yuan while Brent and WTI are in U.S. dollars. The project analyzes SC in both yuan and converted U.S. dollars to see whether the currency choice changes the comparison. The detailed data sources and conversion steps are covered in [Part 5](#5-what-goes-into-the-project). The proposal's [data plan](plan/PROPOSAL.md#6-data-plan) gives the technical details.

## 5. What Goes Into the Project?

The project takes in more than three columns of prices. It needs the oil prices, the dates those prices belong to, and a few extra pieces of information so that the comparisons are fair.

### 1. The three main price histories

The central input is a dated record of each market's futures price:

- **Brent futures:** the `BZ=F` series, downloaded from Yahoo Finance. The project plan also named Datastream as a possible source, but it is not used: there is no access to it here, and licensed data of that kind could not be shared alongside the thesis in any case.
- **WTI futures:** the `CL=F` front-month futures series, also from Yahoo Finance.
- **Shanghai INE SC futures:** the plan uses data from AkShare and checks contract details against INE/Shanghai Futures Exchange reports. The project must know which specific SC delivery contract each price came from.

The planned history begins on **26 March 2018**, when Shanghai's SC futures began trading, and ends at the project's fixed data cutoff, **30 September 2026**. Each downloaded file keeps its original contents; the project does not quietly rewrite the source prices.

| Code or series | Provider | Price/data type | Role in the project |
|---|---|---|---|
| `BZ=F` | Yahoo Finance | **Futures**: NYMEX Brent Last Day Financial | Main Brent price series. It cash-settles against the ICE Brent price. |
| `CL=F` | Yahoo Finance | **Futures**: NYMEX WTI front month | Main WTI price series. |
| `SC0` | AkShare | **Futures-derived continuous series**: Shanghai SC main (most actively traded) contract | Downloaded as evidence and for its trading dates. It is not necessarily the nearest contract used in the main analysis. |
| `SC_ALL` | AkShare / INE daily listings | **Individual futures contracts**, one record per listed SC contract and trading day | Extra download used to construct the nearest-contract SC futures series for the main analysis. |
| `DCOILBRENTEU` | FRED | **Spot price**: Europe Brent Spot FOB (Dated-type physical oil price) | Spot comparison only; not a main system input. |
| `DCOILWTICO` | FRED | **Spot price**: WTI at Cushing | Spot comparison only; not a main system input. |
| `DEXCHUS` | FRED | **Exchange rate**, not an oil price: yuan per U.S. dollar | Used to make a U.S.-dollar version of the SC futures price. |

In this table, “spot” means a price for physical oil available for prompt delivery. “Futures” means an exchange-traded contract for a delivery month. The project keeps these two kinds of prices separate because a difference between spot and futures can look like a difference between markets when it is really a difference between price types.

### 2. The currency series

SC is priced in Chinese yuan, while the Brent and WTI series are in U.S. dollars. The project therefore also uses the yuan-to-U.S.-dollar exchange-rate series **DEXCHUS** from the U.S. Federal Reserve's FRED database. This allows SC prices to be studied in yuan and in converted U.S. dollars. That check helps show whether a result depends on the choice of currency.

### 3. Dates, calendars, and contract details

Every price needs a date, but the three exchanges do not always open on the same days or settle at the same time. The project uses the Shanghai trading calendar as its main calendar, lines the other prices up to it, and keeps track of missing observations instead of pretending a price was recorded when it was not.

The data also needs contract labels and roll dates. Futures contracts expire, so traders move from one delivery month to another. Recording which contract was used prevents a switch between contracts from being mistaken for a real change in the market relationship.

Three project dates set the boundaries:

| Date | Why it matters |
|---|---|
| **26 March 2018** | Start of the main history; SC first began trading. |
| **2 March 2026** | The event date used to divide the before-and-after comparison. |
| **30 September 2026** | Last date included in the planned main data window. |

The pre-event comparison ends on **27 February 2026**. The post-event comparison starts on **2 March 2026** and runs to the cutoff. The dates and paths are kept together in the project's configuration so the analysis can be rebuilt consistently.

### 4. Reference results for checking the work

The project also uses previously published results as **reference points**. One task checks whether the code reproduces a published study's findings on that study's own earlier weekly sample; another checks a published analysis of the 2022 market changes. These are not extra prices and they are not the answer to the 2026 question. They establish whether the tools behave as expected before anything new is asked of them.

### Where the original files go

Downloaded source files are grouped into dated folders under `data/raw/`. A manifest records where each file came from, when it was downloaded, how many rows it contains, and a digital fingerprint called a **hash**. The hash helps detect whether a file has changed. Intermediate and aligned datasets go in `data/interim/` or `data/processed/`; they can be regenerated from the original files.

The key rule is: **keep the original data unchanged**. If the source prices are edited by hand, it becomes much harder to prove where a result came from or to reproduce it later.

## 6. What Should Come Out?

The project is meant to produce a clear, evidence-based answer to its main question, along with the tables and pictures that let another person check how that answer was reached. This part describes what the project set out to produce; [Part 9](#9-what-did-the-project-find) says what it found.

### The main answer

At the end, the thesis should explain whether the link between Shanghai SC and the Brent/WTI markets appears to have changed after the Hormuz disruption. In everyday language, it should say whether Shanghai's price continued to correct toward its usual relationship with the other prices, whether that correction slowed or changed, and how certain the evidence is.

This is not a contest where the project has to prove that markets broke apart. Either outcome is useful:

- **If the link weakened:** the evidence may support the idea that the markets became more separated during the disruption.
- **If the link mostly held:** the result suggests the markets remained connected despite serious trouble with shipping.

The project does not promise either answer in advance. It also does not call a lower “number of links” proof of fragmentation by itself: the post-event sample is short, so that result is reported as a cautious clue.

### Four groups of evidence

| What the project produces | What it helps us understand |
|---|---|
| **Data checks and price pictures** | Where the data came from, which futures contracts were used, where prices are missing, and what the three price histories look like. These checks help catch mistakes before interpreting the statistics. |
| **Method checks and change dates** | Tests of whether the tools reproduce earlier published results, plus estimates of when relationships may have changed. The order matters: the instrument is calibrated against a known answer before it is used on an unknown one. |
| **Market-link results** | Estimates of how strongly the prices are linked, whether Shanghai adjusts when the relationship drifts, and whether the no-arbitrage band widened. The headline adjustment comparison includes uncertainty estimates; the band comparison includes confidence intervals. |
| **Hedging and risk results** | Estimates of how well Brent futures might protect an Asian oil buyer from changes in SC prices, and whether a risk model trained before the disruption still describes the later period. |

### Tables and figures

The thesis plan listed 21 tables (`T1`–`T21`) and 8 figures (`F1`–`F8`). As built, the project has tables `T1` to `T20` and `T22` to `T35`, and figures `F1` to `F9`: checks added along the way took the next free numbers, and `T21`, a planned table of sensitivity sweeps, was never built, because the sweeps were replaced by a review of what had already been varied. The labels are a numbering scheme, nothing more. For example:

- Early tables check sources, contract changes, missing data, and basic price patterns.
- Middle tables show the published-result checks, possible break dates, before/after market relationships, and no-arbitrage bands.
- Later tables show hedge performance, possible losses, risk-model checks, and sensitivity to alternative reasonable choices.
- Figures show price levels, price gaps, volatility, estimated break dates, the adjustment estimate through time, no-arbitrage bands, hedge ratios, and risk events.

The statistics are not meant to stand alone. Each important result should come with a plain explanation: what was measured, what the estimate says, how uncertain it is, and what it does **not** prove.

### The final deliverable

The tables and figures are generated by the project code and placed with the Typst thesis files. They are then assembled into the completed thesis PDF. The finished writing should connect the evidence back to the real-world question: what the results suggest about oil-market links and the risk of using Brent to hedge an Asia-facing oil price.

## 7. How the Project Works, Step by Step

This is the longest part of the guide and the most technical. The diagram below
is the whole process in one picture; the sections after it walk through each box
in turn. Nothing later in the guide depends on reading all of it.

```mermaid
flowchart TD
    subgraph online ["Needs the internet, run deliberately"]
        A["7.1 Download prices, exchange rate and contract listings"]
    end
    subgraph offline ["Rebuilds offline from the saved files, one command"]
        B["7.2 Check dates, line up calendars, record every gap"]
        C["7.3 Build comparable series: nearest contract, both currencies, roll-aware"]
        D["7.4 Check the tools reproduce a published study"]
        E["7.5 Look for changes around the closure"]
        F["7.6 Test how prices move back together"]
        G["7.7 Measure cross-market hedging risk"]
        H["7.8 Write out tables, figures and prose"]
    end
    A --> B --> C --> D --> E --> F --> G --> H
```

The split in that diagram is the project's most important design rule. Only the
first box touches the internet. Everything after it rebuilds from the saved files
with a single command, which is what allows any number in the thesis to be traced
back to a dated, fingerprinted source file. It also means the analysis cannot
quietly change because a data provider revised its history last night.

### 7.1 Collect the price data

The first job is to collect the past prices. The program asks the data providers for daily records from the beginning of the available history up to the project's cutoff date. It needs an internet connection for this step.

### What the normal download collects

The normal command downloads six series. Two are futures tickers, one is an SC futures-derived series, two are spot-price comparisons, and one is an exchange rate. The spot series are **not** part of the main system. The SC main-contract series is evidence and a date source; the extra `SC_ALL` download is used to build the nearest-contract SC futures series for the core analysis.

| Code | Price/data type | What it is for |
|---|---|---|
| `BZ=F` | **Futures** | Brent futures; a core system price. |
| `CL=F` | **Futures** | WTI futures; a core system price. |
| `SC0` | **Futures-derived continuous series** | SC main-contract prices; not necessarily the nearest contract. |
| `DCOILBRENTEU` | **Spot** | Brent physical spot comparison only. |
| `DCOILWTICO` | **Spot** | WTI physical spot comparison only. |
| `DEXCHUS` | **Exchange rate, not oil** | Currency data for converting the SC futures price into U.S. dollars. |

The downloader gets `BZ=F` and `CL=F` through Yahoo Finance, `SC0` through AkShare, and the three FRED series directly from FRED. It checks that the downloaded history is not empty or obviously too short and that it reaches the project's cutoff. If a request fails, it tries again a few times and records what happened.

### The extra SC download

There is an important catch: `SC0` means the **main** contract, usually the one with the most trading activity. The analysis needs to know the **nearest** delivery contract for each date. Those are not always the same contract.

To build the nearest-contract history, the project can download the full list of SC contracts traded on every Shanghai trading day. Run the normal command first, then use the extra option:

```sh
uv run -m src.ingest.download
uv run -m src.ingest.download --sc-contracts
```

The second command also runs the normal downloads, but it skips files that are already safely recorded and adds the full SC contract listings. That extra download can take about 35 minutes. It can resume from saved daily pieces if interrupted. The later data-preparation step uses those listings to choose the nearest contract correctly.

### Where the downloads go

Each run saves files in a dated folder such as `data/raw/2026-10-07/`. The original source files are kept there so the analysis can be repeated later. A separate manifest records each file's source, series name, download date, number of rows, and SHA-256 hash. A hash is like a file's fingerprint: if the file changes, its fingerprint changes too.

The download command is separate from the analysis command. Downloading needs the internet and asks providers for data; analysis should be able to rebuild from the saved files without calling the internet. This separation makes the thesis reproducible even if an online provider later changes its old data.

At the end of 7.1, the data has been **collected and recorded**, but not yet lined up or analyzed. The next step, [7.2](#72-check-and-line-up-the-dates), checks the dates and handles days when one market was closed or a price is missing.

### 7.2 Check and line up the dates

The three exchanges do not open on exactly the same days. Shanghai has its own holidays, and the U.S. and U.K. markets have theirs. Before comparing prices, the project has to make sure it is comparing the same dates rather than accidentally pairing Monday's price in one market with Tuesday's price in another.

### Use Shanghai's trading days as the calendar

For the project's main analysis, each row represents a day when Shanghai's SC market traded. The program starts with those SC dates, then looks up the Brent and WTI prices for each date. A Brent or WTI price from a day when Shanghai was closed does not create an extra row in the main panel.

For example, imagine Shanghai is open on Tuesday but the Brent market is closed. The Tuesday row still belongs in the panel because SC traded, but the Brent price for Tuesday is missing. The program does not pretend that Brent traded that day.

### Handle small gaps carefully

Sometimes a market misses one observation even though the other markets have a price. For a short gap in Brent or WTI, the project can carry that market's last recorded price forward for up to **three Shanghai trading days**. Each carried value is marked so it is visible and can be checked. If the gap lasts longer, the price stays blank.

A blank price is not the same as a price of zero. Filling a gap with zero would invent a huge price crash that never happened. Carrying a price too far would also make it look as though a market stayed unchanged for longer than we know. The three-day limit keeps any fill short, and the flag makes it auditable.

### Count gaps and ask why they happened

The project also makes a missing-data audit. It checks weekdays when a market did not trade and compares those dates with public holidays in China, the U.S., and the U.K. Some exchange closures are explained by holidays; a few may be extra closure days next to a holiday. If the available calendar cannot explain a gap, the audit labels it **unexplained** instead of guessing.

This audit is useful because a blank can have different causes: the exchange may have been closed, or a provider may not have supplied a record. Knowing which kind of gap it is helps decide whether it is safe to compare the prices on that date.

### A separate panel for an earlier-study check

There is one special exception. To check whether the project can reproduce an earlier published study, the code builds a separate panel that copies that study's weekday-padding choices. It is used only for that reproduction check. The project's own analysis uses the Shanghai-calendar panel and the short, flagged fills described above.

After the dates are checked, the project saves daily and weekly panels as Parquet files, a format for tables of data. The next step builds the specific price series and comparisons needed by each test.

### 7.3 Build comparable oil-price series

After the dates are lined up, the project turns the saved files into price series that can be compared fairly. This step makes three important choices: which SC contract to use, which currency to express its price in, and how to handle a switch from one futures delivery month to another.

### Choose the nearest Shanghai contract

The downloaded `SC0` price is the most actively traded SC contract. That sounds like a sensible choice, but it is not always the contract closest to delivery. The project downloads each real SC contract's daily record, then, for every trading day, selects the listed contract with the earliest delivery month that is still ahead of that day.

For example, on **30 September 2026**, the nearest listed contract was **SC2610** (October delivery), even though **SC2611** (November delivery) was much more actively traded. The project keeps the nearest one because that is the pre-chosen rule for the main analysis. It does not quietly switch to the busier contract when the nearest one has low trading volume. The daily file keeps the contract name and volume so that choice can be checked.

For the SC price, the series uses INE's official **settlement price**, not simply the last trade of the day. A settlement is the exchange's official end-of-day price used to value open futures positions. This helps avoid relying on a stale last trade when the nearest contract is thinly traded.

### Put Shanghai's price in both currencies

SC is priced in yuan, so the project builds one SC series in yuan and another in U.S. dollars. FRED's `DEXCHUS` tells how many yuan equal one U.S. dollar. To convert a yuan price into dollars, divide the yuan price by that exchange rate:

> If oil costs 700 yuan per barrel and one dollar costs 7 yuan, then 700 divided by 7 is 100 dollars per barrel.

The exchange-rate observation must be from the same day or a recent earlier business day. The program keeps the rate's date and checks how old it is. If it is more than three business days old, the converted price stays missing instead of pretending the old rate is current. Keeping both CNY and USD versions lets the analysis check whether currency conversion changes the answer.

### Keep futures roll changes from fooling the analysis

Futures contracts have different delivery months. As one contract approaches its end, a price series switches to another contract. This switch is called a **roll**. The two contracts can have different prices on the same day, so joining them can create a jump that is partly caused by changing contracts, not by a sudden change in the market itself.

The project handles this differently for two kinds of questions:

- **Long-term price relationships:** use unadjusted futures price levels and record the roll dates. This preserves the prices that actually traded; detected market breaks can then be checked against the roll dates.
- **Hedging and return risk:** leave out the days on which either contract switched, so a contract-switch jump is not mistaken for an ordinary gain or loss. The plan was to subtract the jump instead, but its size cannot be measured for Brent and WTI, so the days are dropped and the results with every day kept are shown beside them.

For SC, the exact contract switch is visible in the exchange's daily listings. For Brent and WTI, the downloaded continuous futures series does not include the full history of every separate delivery contract, so the project estimates likely roll dates from contract expiry rules and unusual price jumps nearby. These differences are recorded in the roll table rather than hidden.

At the end of this step, the project has dated Brent and WTI futures prices plus Shanghai SC prices in CNY and USD, with contract identities and roll information available for checking. The next step checks whether the analysis tools can reproduce results already published by other researchers.

### 7.4 Check that the tools work on earlier research

Before using the analysis on the 2026 event, the project tests it on earlier data where researchers have already published the expected results. This is like checking a thermometer in a place where you already know the temperature: if the tool gives a very different answer, you should find out why before trusting it on a new question.

### First check: reproduce the FFR study

The main check uses the same three markets and a pre-war weekly sample from **2018 to 30 June 2023**. It follows the earlier study by using the same general model and comparing several reported quantities. The published version reports about **273 weekly observations**; matching that count is one clue that the dates and data setup are aligned.

The project checks whether its calculations find:

- **One long-run link** among the three prices. The paper calls this a cointegrating rank of **1**.
- **A meaningful Shanghai adjustment.** When the prices drift away from their usual long-run pattern, Shanghai's price should show evidence of moving to correct some of that mismatch. The published estimate is about **0.419**, with a standard error of **0.121**. Because data and small choices can make estimates vary, the project accepts a result between **0.177 and 0.661** if it is statistically significant.
- **No clear adjustment from Brent or WTI** in this particular published setup. Their estimated adjustment effects were not statistically significant.
- **A spread that is consistent with the published relationship.** A further check adds the price weights together; in the published study their sum is close to zero.

This is called a **replication**: the aim is to run the method again and see whether the broad published answer can be reached. It is not enough to copy the paper's numbers into the thesis. The project calculates its own results from the saved data and reports where they agree or differ.

### If the answers do not match

A mismatch is a signal to investigate, not something to hide. The project plan checks likely causes in a set order: whether the right futures contracts and roll convention were used; whether dates and missing values were handled the same way; whether weekly data was sampled on the correct day; whether the model used prices or logarithms; and whether the data accidentally mixed spot prices with futures prices.

There is a small date detail: Shanghai SC first traded on **26 March 2018**, but the version of the published study being replicated effectively begins one day later. Following its effective start is necessary to match its observation count. This does not change the project's own main sample start.

### Second check: validate break detection on 2022

The project also tests its break-detection tools on the market changes around **24 February 2022**, when Russia invaded Ukraine. Researchers have already studied price changes around that event. The check has two halves. The break searches are run on the project's own three prices to see whether they place a change near that date, and how often they would do so by chance. Separately, a published study of that event is reproduced on the free FRED data it used. The original plan was to use a Russian oil price, which was dropped because no free, citable source for it exists.

This checks whether the tools can find a documented earlier change before they are asked to search for changes during 2026. It does not prove that the tools will find every real break, and the 2022 result is not a substitute for analyzing Hormuz. It is another useful check that the measuring process is behaving plausibly.

Only after these checks are understood does the workflow move on to searching for changes around the Hormuz disruption.
### 7.5 Look for changes around the Hormuz closure

Now the project asks whether the way the three prices moved together changed during the 2026 disruption. It does this in two ways: it searches the full history for possible change dates, then it compares the relationship before and after the project's chosen event date.

### Search for possible change dates

A **break** is a lasting change in a pattern. Imagine a ruler whose markings suddenly shift: the measurements before the shift follow one rule, while the measurements after it follow another. In this project, the pattern being measured is the relationship among oil prices, not simply whether prices went up or down.

The project uses two tests:

- **Gregory–Hansen** searches for one unknown date where the long-run price relationship may have changed.
- **Bai–Perron** can search for several changes, because this crisis unfolded over time rather than in one instant. The plan allows up to five possible breaks and reports a range of likely dates around each estimate.

The tests are not told that a break must happen on **2 March 2026**. After they search, the project compares the estimated dates with the event timeline, such as the announcement on 2 March and later changes in shipping conditions. Each estimated date is also compared with the futures roll table. If a statistical change happens exactly when a futures contract switches, the jump might come from the contract change rather than a new relationship between markets.

### Compare the two time periods

The project also sets one planned dividing date and estimates the market relationship separately on each side:

| Period | Dates used |
|---|---|
| **Before the disruption** | 26 March 2018 to 27 February 2026 |
| **After the disruption began** | 2 March 2026 to 30 September 2026 |

The two periods are analyzed separately because combining them into one average would assume the relationship stayed the same. That is exactly what the project is trying to check.

For each period, the analysis estimates how many long-run links the three prices appear to share, what the link looks like, and which market adjusts when prices drift apart. In this project, the **adjustment** question is the main formal test: did Shanghai's adjustment toward its usual relationship become weaker, stay similar, or change direction? The change is compared using estimates, uncertainty ranges, and a bootstrap check rather than by looking only at two numbers.

The project also calculates how long it would take a price gap to shrink by about half if the estimated adjustment continued. This is called a **half-life**. It turns an abstract adjustment estimate into a more everyday timescale, such as “about this many weeks.”

### Treat the rank result carefully

The project counts how many long-run links the three prices appear to share. That count can help describe whether the pattern looks different before and after. But the after-period has only about seven months of data, so the count is less dependable than the adjustment estimate. The project therefore labels the post-event rank result **descriptive**: it is a clue to discuss, not the main proof that markets fragmented.

The same before/after checks are repeated using SC in yuan as well as dollars, so the conclusion is not based only on one currency choice. The project also checks whether a simple “prices move one-for-one” rule fits the data. All these comparisons help build the evidence, but a detected change is not by itself proof that Hormuz was the only cause; oil markets respond to many events at once.

The next part looks more closely at the possibility that prices move back together only when their gap gets large enough.

### 7.6 Check how prices move back together

The next question is whether the prices always move back toward their usual relationship, or whether they only do so when the price gap gets large. Moving oil between places costs money and can be difficult, so traders may ignore a small gap but react when it becomes big enough to be worth the effort.

The project studies the **spread**: a calculated gap between the prices and the relationship the data estimates for them. It uses a model with three zones:

1. **Inside the middle zone:** the gap is small. Prices may wander without quickly moving back together.
2. **Above the upper edge:** the gap is large in one direction, so prices may start correcting.
3. **Below the lower edge:** the gap is large in the other direction, so correction may happen the other way.

The edge of the middle zone is called the **threshold**. In everyday terms, it is the size of the gap that might make trading worthwhile. The model estimates this edge in dollars per barrel, separately for before and after the disruption.

The plan also named a related model that pays attention to whether the gap is widening or shrinking, not only how large it is. That variant was not built, and the thesis says so. The model that was built is run at several timing choices, all of them reported, instead of only the one that gives the neatest answer.

### What evidence would show the zone got wider?

The model is run on the pre-event and post-event periods. Because a threshold estimate is uncertain, the project uses a computer resampling method to create a **90% confidence interval**: a range of plausible values for the true threshold. The project will only say the zone clearly widened if the before and after ranges do not overlap. If they overlap, the honest answer is that the data does not clearly show a widening. One condition was added once the results were in, and is flagged as added: a range is only used if the resampling behind it was stable, because some resampled series ran away to absurd values.

This check matters because a long-run price relationship alone may miss short-term limits on shipping and trade. Even if prices are linked over time, the gap traders tolerate before acting may have changed. The threshold analysis tests that possibility; it does not assume the band widened.

### 7.7 Measure the risk of using one market to protect against another

This part asks a practical question: if an Asian oil buyer's costs move with Shanghai SC, how well might Brent futures protect that buyer from price changes? Using one market's contract to reduce risk in another market is called **cross-hedging**.

The project treats the U.S.-dollar SC price as a stand-in for the oil cost of a Gulf-linked Asian refiner, and Brent futures as the hedge. It estimates how much Brent exposure might offset changes in SC, before and after the disruption. It also checks a moving estimate, over a window as long as the period since the closure, to see whether the useful hedge amount changes over time, and does the same with WTI futures as the hedge.

Then it compares the ups and downs of the SC exposure on its own with the ups and downs after using the Brent hedge:

- **Hedge effectiveness** describes how much the hedge reduces the size of price swings. Higher effectiveness means more of the movement was offset; lower effectiveness means more risk remained.
- **Value at Risk (VaR)** estimates a loss level that should not be exceeded on most days, such as 95 days out of 100 under the model.
- **Expected Shortfall (ES)** estimates the average loss on the especially bad days beyond that VaR level. It asks, “When things are worse than the warning line, how bad are they on average?”

The project estimates VaR and ES at the 95% and 99% levels, using both past observed changes and a resampling method that keeps short runs of nearby days together. It then checks whether a risk model fitted before the disruption still predicts the later period reasonably well. The checks count how often losses break through the warning line and whether those exceptions bunch together.

The aim is to explain how the risk picture may have changed for a buyer, not to create a trading strategy or promise a profit. The chapter reports estimates and their uncertainty, then asks what extra protection or capital might have been needed if the pre-event risk estimate no longer fit.

### 7.8 Turn the calculations into tables, pictures, and writing

The last step is to make every result easy to check and explain. The analysis code creates numbered tables and figures from the saved data; a person should not have to copy statistics by hand into the thesis.

- Tables are saved under `reports/thesis/tables/` as numbered CSV files such as `T15_...csv`.
- Figures are saved under `reports/thesis/figures/` as numbered SVG files such as `F04_...svg`.
- Individual numbers quoted inside the thesis are stored in `reports/thesis/tables/numbers.json`, so the manuscript can load the calculated value rather than retyping it.
- The Typst manuscript in `reports/thesis/` brings those tables, figures, and numbers together with the explanation.

The pipeline command, `uv run -m src.run_all`, rebuilds every analysis step from the saved `data/raw/` files without downloading anything. A completed analysis should therefore be reproducible: start with the same recorded inputs, run the same code, and get the same outputs. The tables and figures are evidence; the writing explains what each one means, how uncertain it is, and what conclusion it can support.

## 8. Big Ideas, Explained Simply

These words describe the patterns the project measures. They are names for questions about the data, not magic words that decide the answer by themselves.

### 8.1 What does “cointegration” mean?

Oil prices can wander up and down for years. Two prices can be far apart on a particular day and still have a long-term relationship. **Cointegration** means that, even though the separate prices wander, a certain combination of them tends to stay within a more stable range over time.

Imagine two children walking around a playground while holding the ends of a stretchy band. They can move in different directions, but the band limits how far apart they get. Cointegration is a little like that band: it does not mean the prices are always equal, only that their long-run gap tends not to grow without limit.

That is different from **correlation**, which mostly asks whether two prices tend to move up or down together on the same days. Prices can move together for a while because of a shared event, yet have no stable long-term relationship. This project asks whether the longer-lasting link among Brent, WTI, and SC stayed similar after the shipping disruption.

### 8.2 What is a market break?

A **market break** is a lasting change in a pattern or rule in the data. If the relationship between two prices usually follows one pattern and then begins following a different pattern, that may be a break.

A single dramatic day is not automatically a break. For example, one large price jump might fade quickly, or it might happen just as a futures contract changes. The project looks for changes that persist and checks possible dates against the event timeline and the futures roll dates.

### 8.3 What does price adjustment mean?

Suppose the prices have drifted away from their usual long-run relationship. **Adjustment** describes which price moves in response, and how strongly, to help close that gap. In the thesis, the symbol **alpha** ($\alpha$) represents this response in the model.

For example, if SC tends to move back toward the shared pattern after a mismatch, SC is adjusting. If its adjustment becomes much weaker, the mismatch may take longer to shrink. If alpha is close to zero, the model sees little response from that market; this does not mean its price is zero or that the market has stopped trading.

The sign and size of alpha have to be read with the model's chosen direction for the gap. The important question here is whether Shanghai's response became weaker, stayed similar, or changed direction after the event—not whether any single estimate looks big on its own.

### 8.4 What is a no-arbitrage band?

**Arbitrage** means trying to benefit from a price difference by buying where something is cheaper and selling where it is more expensive. In oil markets, doing that can require ships, time, storage, insurance, and money. Those costs mean a small price gap might not be worth acting on.

A **no-arbitrage band** is the range of gaps small enough that traders may wait rather than move oil. Two other names mean the same thing: this guide introduced it as the "wait and see" zone, and the thesis and its tables call it a **threshold band**, after the statistical test used to estimate it. If the gap gets outside the band, trading may become worthwhile and help pull prices back toward their usual relationship. The band is not a sign that trading is impossible inside it; it is an estimate of where the costs and risks may make action unattractive.

The project estimates the band before and after the Hormuz disruption. A wider band could mean a larger gap was needed before the model saw prices correcting. The project only treats non-overlapping 90% confidence intervals as clear evidence that the band widened.

### 8.5 What is hedging, and what is risk?

A **hedge** is a position taken to soften the effect of an unwanted price change. A company expecting to buy oil in three months might use futures now to limit the damage if prices rise before then. A hedge does not prevent the price move; it offsets part of the loss when one happens, at the cost of giving up part of the gain when the move goes the other way.

This project studies a **cross-hedge**: using Brent futures to help protect against changes in the Shanghai SC price. Because Brent and SC are different markets, the hedge may not move exactly opposite to the cost being protected. The leftover uncertainty is called **basis risk**.

The project measures whether the hedge reduced price swings, and it estimates possible losses using VaR and Expected Shortfall. These are risk summaries, not promises: a loss can still be worse than either estimate, especially if the market changes in a way the past data did not contain.

### 8.6 How sure is "sure"? Estimates, ranges, and significance

Every number this project reports is an estimate drawn from a limited stretch of
history, not a measurement of something fixed. Five ideas keep that honest rather
than vague, and they are the vocabulary the results will be written in.

**An estimate** is the best single guess the data supports. It is not the truth,
and a different eight years of history would have produced a slightly different
one.

**A standard error** says how much that guess would move if you could rerun
history and collect a different sample of the same length. A small standard error
means the data pins the answer down; a large one means it barely does. It is
printed beside the estimate rather than tucked away, because an estimate without
it cannot be judged at all.

**A confidence interval**, or range, is built from those two numbers: the band of
values the data is consistent with. It is usually more informative than the
single estimate. Two results whose ranges overlap are not clearly different from
each other, however far apart their centres look.

**Statistically significant** has a narrow technical meaning that is easy to
over-read. It means the data is strong enough that a result this large would be
unlikely to appear by chance if the true effect were zero. It does **not** mean
the effect is large, important, or useful. A significant result can be tiny, and
a result that fails the test can be real but measured too imprecisely to confirm.
Reading "significant" as "big" is the most common way to misread a results table.

**A bootstrap** is a way of getting a range when no clean formula exists for one.
Rather than relying on a textbook result, it takes the data in hand, draws many
new samples from it, redoes the calculation on each, and watches how much the
answer moves. The spread of those answers is the uncertainty. The project uses it
where the standard formula does not apply, including where a result depends on a
date the project estimated rather than one it was given.

Behind all of this sits one rule the project set for itself in advance: every
reported number arrives with a standard error, a range, or a critical value to
judge it against. The rule exists so that a reader can disagree with a conclusion
using the project's own figures.

## 9. What Did the Project Find?

**Read this part with its date in mind.** As of 15 November 2026, every test has been run, the thesis is written, and a full review on that day rebuilt every table and figure from the original downloads and got the same results. This part says what was found, in words; the numbers are in the thesis and in `reports/thesis/tables/`, and this guide deliberately quotes none of them.

### The answer in one paragraph

The project **does not find that the oil market broke apart** after the closure, and it **cannot show that the market stayed whole** either. Shanghai's price did not correct detectably more slowly after the closure than before. The gap that traders tolerate before acting looks wider, but the evidence for that is not solid at the setting chosen in advance. The period after the closure is about seven months long, which is too short to detect anything but a large change. On the practical side the picture is clearer: a risk model built on the years before the closure underestimated the losses that followed.

### What the description shows

Before any test, the data itself shows three things:

1. **All three prices became much more unsettled after the closure.** Day-to-day movement grew substantially for Brent, WTI, and Shanghai alike. On its own this says nothing about whether the markets stayed connected.
2. **The gap between Brent and Shanghai widened sharply, while the gap between Brent and WTI barely moved.** This is the pattern that makes the question worth asking. A gap can widen for ordinary reasons too, including shipping costs and currency movement.
3. **Shanghai remained the least unsettled of the three**, both before and after. A market can be calm and still be poorly connected.

The three pictures below are the project's own output, regenerated every time the analysis runs. They are reproduced here rather than redrawn, so they cannot drift out of step with the thesis. The numbers behind them are in `reports/thesis/tables/T04_descriptives.csv`.

![Line chart of Brent, WTI and Shanghai SC settlement prices in dollars per barrel from 2018 to late 2026, with dashed vertical lines marking the 2020 negative WTI settlement and the March 2026 closure](../reports/thesis/figures/F01_levels.svg)

*Prices of the three markets across the whole sample. The three lines track each other closely for most of the period and separate visibly after the closure. The single plunge below zero in 2020 is the WTI settlement discussed in Chapter 2 of the thesis.*

![Line chart of the Brent minus Shanghai SC and Brent minus WTI price differences in dollars per barrel, showing the Brent minus SC gap widening after the March 2026 closure](../reports/thesis/figures/F02_spreads.svg)

*The same information as differences. A positive value means Brent is the more expensive leg. The Brent-to-Shanghai gap moves to a visibly different level after the closure, while Brent-to-WTI does not.*

![Line chart of rolling 30-session annualised volatility for Brent, WTI and Shanghai SC, showing all three rising sharply after the March 2026 closure](../reports/thesis/figures/F03_volatility.svg)

*How much each price moved around, measured over a rolling 30-session window and put on an annual scale. All three rise sharply after the closure. Shanghai stays the calmest of the three throughout.*

### What the tests found

**The tools reproduce the earlier study.** On the earlier study's own period and its own way of preparing the data, the project finds what that study found for prices in dollars: one long-run link, Shanghai doing the adjusting, and Brent and WTI not. With prices in logarithms the match is weaker. This check was passed before any test was run on 2026.

**Whether Shanghai adjusted before the war depends on how the data is prepared.** Two earlier studies disagreed on this. The project traced the disagreement to choices of frequency, period and the handling of days when one market was closed, and reports the result under each choice rather than picking one.

**The break searches cannot settle the date of a change.** One search cannot reach a date as late as the closure at all. The other, at its finest setting, places a change near the closure, but it would often do so by chance when prices are as unsettled as they were, so this is weak evidence. The average gap between Brent and the other two prices did rise after the closure; whether that rise counts as statistically clear depends on a technical setting, and the thesis shows the result under every setting.

**The headline test does not show a slowdown.** Shanghai's correction after the closure is not detectably slower than before. The result is fragile in a way the thesis states openly: under about half of the reasonable alternative settings on daily data the test does detect a slowdown, and under the others it does not. On weekly data it is nowhere near detecting one.

**The count of long-run links fell, and that is not read as a break-up.** Before the closure the test returns more links than three wandering prices should have, which is itself a warning that the test is being strained. After the closure it returns fewer. The comparison is labelled descriptive, as planned.

**The tolerated gap looks wider, but the claim is not made at the main setting.** The estimated edge of the no-arbitrage band is higher after the closure at every timing choice tried. At the timing choice fixed in advance, the resampling behind the after-closure range was unstable, so the project does not claim a widening there. At most of the other choices the claim stands under one of the two resampling methods, and at about half of them under the other.

**Hedging with Brent was weak before the closure and no weaker after it.** Brent futures removed only a small share of the swings in Shanghai's price in both periods. Because the swings themselves grew, the risk left over after hedging grew about as much as the risk before hedging.

**The pre-war risk model failed.** A warning line for bad days, set from the years before the closure, was crossed far more often than it should have been afterwards. The failure is clearest for a buyer of oil, who loses when prices rise. A buyer who had set money aside according to the pre-war estimate of bad-day losses would have been short.

### What is still not known

- **Whether a real change would show up with more data.** A slowdown too small to detect in seven months may still be there. A longer period after the closure is the most direct way to find out.
- **Cause.** Many things changed around March 2026. The project compares before and after a date; it cannot isolate the closure as the reason for any difference.
- **A few supporting facts.** Four entries in the timeline of events still lack a confirmed source and are marked as such in the thesis, and several of the method papers were checked only against standard descriptions because the papers themselves were not to hand.

### Why the order mattered

It would have been quicker to run the headline test first and describe the data afterwards. The project did the opposite on purpose. Describing the data first caught problems that would otherwise have been invisible: a price missing for a month, a contract switch mistaken for a market move, a currency conversion applied the wrong way round. Checking the tools against a published study first meant that the results on 2026 came from methods with a track record. The corrections made along the way are recorded in the project's own log.

## 10. How to Tell What the Results Mean

This part is about reading results honestly, which matters more than any single number.

### An estimate is not a fact

Every measurement in this project comes with a margin. The project's own rule is that no number is reported without something to judge it against, whether that is a margin of error, a range, or a comparison value. A result of "the correction weakened" means little without knowing how precisely it was measured.

When you see a range given alongside an estimate, that range is the honest part. Two ranges that overlap are not clearly different from each other, even if the two central estimates look different. The project applies this strictly to the no-arbitrage band: it only treats the band as having widened if the two ranges do **not** overlap.

### A worked example

The example below is a real one from the published study the project checks
itself against. It is used here, rather than the project's own result, because
its numbers are published and fixed. Reading it is precisely the skill the
project's results ask for.

That study estimated how strongly each market corrects when the three prices
drift out of their usual alignment:

| Market | Estimate | Standard error |
|---|---|---|
| **Shanghai** | 0.419 | 0.121 |
| Brent | 0.059 | 0.151 |
| WTI | 0.063 | 0.149 |

Read line by line:

- **Shanghai's 0.419.** When the prices drift apart, Shanghai moves to close a
  substantial share of the gap in the following period. It is the market doing
  the adjusting.
- **Its standard error of 0.121** is small next to the estimate, so the data
  pins it down reasonably well. The estimate is about three and a half times its
  own standard error; conventionally, a ratio above roughly two is where a
  result starts being called significant.
- **Brent's 0.059 and WTI's 0.063** are small, and their standard errors, 0.151
  and 0.149, are *larger than the estimates themselves*. That combination is the
  signature of a result indistinguishable from zero: the data cannot tell whether
  these markets adjust at all. They are reported as not significant, which is a
  statement about what can be known, not a claim that the true value is zero.

The substance: before the war, Shanghai was the market that moved back toward the
others, while the Atlantic prices carried on regardless. That is what it means to
say Shanghai "bears the adjustment".

The question this thesis asks is what happens to that 0.419 after the closure.
Three outcomes are possible, and only the first two are tidy:

1. It **falls sharply toward zero**, by more than the uncertainty in the two
   estimates can account for. Shanghai has stopped correcting, and the link has
   weakened.
2. It **stays near its old level**. The link held through the disruption.
3. It **falls, but the ranges around the before and after estimates overlap
   heavily**. The honest answer is then that the data cannot tell, and the
   project will say so.

The third case is the one to watch, because it is the least satisfying and the
easiest to quietly report as though it were the first. It is also the closest to
what the project found ([Part 9](#9-what-did-the-project-find)).

### "We cannot tell" is a real answer

Several of the project's checks come in sets, where different tests can disagree. The rule set in advance is that when they disagree, the result is reported as **ambiguous** rather than picking whichever test gives a cleaner story. This is written down before the results are seen, which is the point: it removes the temptation to choose afterwards.

### A short "after" period limits what can be claimed

The period after the closure is short compared with the years before it. Short samples make tests less able to detect things, and they make some results unstable. This is why the project treats its count of surviving long-run links as a **clue rather than proof**, and labels it as descriptive. A weaker-looking result from a short window can reflect the shortness of the window rather than a real change in the market.

### "No relationship found" is not the same as "markets broke apart"

This is the single most important distinction in the project, and it has a rule of its own. Failing to find a long-run relationship after the closure does **not** by itself license the word "fragmentation". The project additionally requires that the no-arbitrage band check also find no sign of prices being pulled back together. One test failing to find something is weaker evidence than two independent tests agreeing.

### Describing is not testing

Parts of the output describe the data; other parts test a hypothesis. A picture showing a widening gap describes. A test comparing before and after, with margins, tests. The project labels which is which, and a descriptive pattern should never be reported as though it had been tested.

### Every search is reported, not only the best result

When a method requires a choice, such as how many past days to include, the project reports results across the choices it searched rather than only the one that worked best. A single result selected from many attempts looks far stronger than it is.

## 11. What the Project Can and Cannot Prove

### What it can support

- Whether the **statistical relationship** among these three futures prices changed around the closure date, over this particular window.
- Whether Shanghai's price adjusted differently toward that relationship after the event than before.
- Whether a cross-market hedge using Brent futures became less effective or riskier for a Shanghai-facing position.
- Whether these findings survive reasonable alternative choices, which is what the robustness work is for.

### What it cannot support

- **Cause.** The project compares before and after a date. Many things changed around that date, including currency movement, production decisions, and other conflict news. The project can describe a change in relationship; it cannot isolate the closure as the cause of it.
- **Prediction.** Nothing here forecasts future prices, and the project deliberately excludes trading strategies and performance measures from its scope.
- **Physical trade.** The project uses prices, not shipping volumes or cargo tracking. It cannot say how much oil actually moved.
- **All oil markets.** Three benchmark futures prices are not the world oil market. A fourth Middle East–facing price was considered and left as optional, and a Russian-grade comparison was dropped because no suitable free, citable data source exists.
- **A guarantee about losses.** The risk estimates describe what the past data implies under a model. A real loss can exceed them, particularly if the market behaves in a way the historical window never contained.

### Known imperfections are written down, not hidden

The project keeps a standing list of things it accepts as imperfect and carries to submission, rather than discovering them at the end. These include small gaps where one market traded and another did not, a weekly series that is missing some weeks because Shanghai was closed, and the fact that the descriptive statistics are built on the traded front-line contracts rather than one artificially continuous series. The list lives in `logs/limitations.md`, and the separate record of things that were written down and later found wrong lives in `logs/errata.md`.

Being able to point at that second file is a feature, not an embarrassment. A project with no record of its own corrections has usually stopped looking for them.

## 12. Where the Inputs, Code, and Outputs Live

You do not need to read any code to follow the project, but it helps to know what sits where.

| Place | In everyday terms |
|---|---|
| `config.py` | The single list of important dates, settings, and folder locations. Changing a date here and rebuilding updates everything downstream. |
| `data/raw/` | The original downloaded files, grouped by the day they were downloaded. **Never edited by hand.** Not stored in version control. |
| `data/processed/` | The cleaned, lined-up datasets the analysis actually reads. Regenerated from the originals, so not stored either. |
| `data/log/` | A record of every download: where it came from, how many rows, and a fingerprint to detect change. |
| `core_lib/` | General-purpose statistical methods, written so they would work on any time series, each checked against a problem with a known answer. |
| `src/` | The project-specific pipeline: the code that knows about oil, these three markets, and these dates. |
| `tests/` | Automated checks. Some verify the methods; others verify that the documentation still matches the repository. |
| `notebooks/` | Exploration only, for cases where you have to *look* at data. Never the source of a number in the thesis. |
| `reports/thesis/` | The manuscript, plus the generated tables and figures it loads. |
| `docs/plan/` | The design. |
| `docs/logs/` | The project's own record: decisions, corrections, and accepted limitations. |
| `docs/papers/` | Summaries of the published studies the project builds on. |

Two habits hold this together. First, **one command rebuilds everything** from the original downloads, with no internet access needed, so a result can always be traced back to its source data. Second, **no number is ever typed into the thesis by hand**: every figure quoted in the writing is pulled from a file the code produced. If a number is wrong, it is wrong in one place and fixing it updates the manuscript.

For a fuller technical picture, `ARCHITECTURE.md` at the top of the repository describes the design and the machinery,.

## 13. Small Dictionary of Important Words

**Adjustment** — How strongly, and in which direction, a price moves to close a gap from its usual long-run relationship with other prices. Represented by the symbol alpha.

**Arbitrage** — Trying to profit from a price difference by buying where something is cheap and selling where it is dear. In oil it costs ships, time, storage, insurance, and money, which is why small gaps may go unexploited.

**Basis risk** — The leftover uncertainty when the thing you hedge with is not the same as the thing you are protecting. Hedging a Shanghai price with Brent futures carries basis risk.

**Benchmark** — A well-known reference price used to describe or price many other kinds of oil. A shared scale, not a claim that every barrel is identical.

**Bootstrap** — A way of measuring uncertainty without a formula: redo the calculation on many samples drawn from the data in hand, and see how much the answer moves. Used where the textbook formula does not apply.

**Break** — A lasting change in a relationship, as opposed to a single dramatic day that fades. The project checks candidate break dates against both the event timeline and the contract switch dates.

**Coefficient** — One of the estimated numbers in a model, such as the 0.419 above. A coefficient is always read together with its standard error, never alone.

**Cointegrating rank** — How many separate long-run relationships tie a group of prices together. With three prices the answer can be none, one or two. The project reports the post-closure count as descriptive rather than as proof, because the period after the closure is short.

**Cointegration** — The idea that two or more prices, each of which wanders on its own, nevertheless stay tied together over the long run, so the gap between them does not drift away indefinitely.

**Confidence interval** — A range that expresses how precisely something was measured. Overlapping ranges are not clearly different from one another.

**Expected Shortfall (ES)** — The average loss on the especially bad days, beyond the Value at Risk warning level.

**Front month** — The nearest delivery contract being traded, which is usually the most actively traded one.

**Futures contract** — An exchange-traded agreement to buy or sell for a specified delivery month, at a price agreed now.

**Hedge** — A position taken to soften the effect of an unwanted price move. It offsets part of a loss when the price moves against you, at the cost of part of the gain when it moves your way.

**Hedge ratio** — How much of the hedging instrument to hold per unit of the thing being protected. A ratio of 0.8 means holding Brent futures covering eight barrels for every ten barrels of Shanghai-priced exposure.

**Log return** — The day-to-day change in a price expressed in a form that makes rises and falls comparable and adds up neatly over time. Used instead of raw dollar changes so that the three markets can be compared on equal terms.

**No-arbitrage band** — The range of price gaps small enough that moving oil is not worth the cost, so traders may wait. Also called the "wait and see" zone in plain terms, and the **threshold band** in the thesis.

**Panel** — The project's assembled dataset: one row per trading day, with each market's price in its own column, all lined up on a shared calendar.

**Roll** — The switch from an expiring contract to the next delivery month. Recorded carefully, because an unrecorded roll can look like a genuine jump in the market.

**Robustness check** — Rerunning an analysis under different reasonable choices to see whether the conclusion survives them.

**Spot price** — A price for physical oil available for prompt delivery, as opposed to a futures price for a delivery month. The project keeps the two strictly apart.

**Standard error** — How much an estimate would move if the same analysis were run on a different sample of the same size. Small relative to the estimate means the data pins the answer down; large means it does not.

**Statistically significant** — Strong enough that a result this large would be unlikely to arise by chance if the true effect were zero. It does **not** mean large, important or useful.

**Threshold band** — The thesis's name for the no-arbitrage band, after the statistical test used to estimate it. Same thing.

**Value at Risk (VaR)** — A loss level that, under the model, should only be exceeded a stated fraction of the time.

**Vintage** — One dated set of downloads. Freezing a vintage, and recording a fingerprint of each file, is what makes a result reproducible later.

**Volatility** — How much a price moves around. Reported here on an annual scale so that figures from different periods can be compared.
