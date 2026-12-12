# Does the 2 March 2026 SC daily price contain pre-strike trades?

Investigated 11 December 2026. Read-only check of the repository plus web sources.

## Question

The sample is split at Monday 2 March 2026, the first trading day after the
strikes on Iran on Saturday 28 February 2026. A reviewer says INE's Friday night
session belongs to Monday's trading day, so the 2 March SC daily price may include
trades made on the evening of Friday 27 February, before the strikes. Is that so,
and which SC price field does the pipeline use?

## 1. SC trading hours, and which trading day the night session belongs to

**Hours (INE's own trading-hours page, current).** For 原油 futures and options:

> 夜盘 集合竞价申报 20:55-20:59 / 集合竞价撮合 20:59-21:00 / 连续竞价交易 21:00-02:30
> 日盘 集合竞价申报 08:55-08:59 / 集合竞价撮合 08:59-09:00 / 连续竞价交易 09:00-10:15, 10:30-11:30, 13:30-15:00

Source: https://www.ine.cn/services/calenderandholidays/tradinghours/ (fetched 11 Dec 2026).
The same hours, 21:00 to 02:30 the next day, appear in INE's *原油期货合约交易操作手册 2024版*
(交易时间: "北京时间上午 9:00 - 11:30 下午 1:30 - 3:00 及能源中心规定的其他交易时间 ...
目前，连续交易时间为北京时间21:00- 次日 2:30"), https://www.ine.cn/upload/20240410/1712738949255.pdf,
and in Nanhua Futures' trading-hours table (Crude Oil SC: 9:00-10:15, 10:30-11:30, 13:30-15:00;
night 21:00-02:30), https://www.nanhua.net/cmsbigfile/2024/11/c7be3f53-3ee2-4e9d-a55f-c074f5165c5b/Trading%20Hours%202024.11.18.pdf.

In UTC the night session runs 13:00 to 18:30 UTC, and the day session 01:00 to 07:00 UTC.

**The night session opens the next trading day (INE Trading Rules).** The English text of the
Trading Rules of the Shanghai International Energy Exchange (10th revision, effective 6 July 2026),
Annex 2 of https://mondovisione.com/media-and-resources/news/circular-on-the-release-of-the-revised-trading-rules-of-the-shanghai-internation-2026618/
(document: https://www.shfe.com.cn/eng/CircularNews/Circular/202606/W020260618510494525560.doc):

> Article 19 ... The open central auction session is a five (5)-minute session prior to the market
> opening of continuous trading hours. ... For a trading day that does not cover continuous trading
> hours, the open central auction session is a five (5)-minute session prior to the market opening
> of day trading hours. ... The open price is the execution price established in an open central auction.

> Article 22 The unfilled orders during the central auction session shall remain active for automatic
> matching in the following trading session. The unfilled orders during the continuous trading hours
> shall remain active for automatic matching in the central auction session of day trading hours.
> The orders will stay valid for the whole trading day until they are filled or cancelled.

So a trading day is: the evening continuous (night) session, then the next day's day session. The
day's open price is set in the auction before the night session. INE's 2024 manual says the same
indirectly: TAS orders can be used "在集合竞价阶段、第一节交易时间和日盘10:30-11:30", with the night
session as the "first session" of the trading day.

## 2. Is there a Friday night session after a weekend, and which trading day is it?

**Yes, and it belongs to Monday's trading day.** INE's 2026 holiday notice, *上海国际能源交易中心关于2026年休市安排的公告*
(dated 17 Dec 2025), https://www.ine.cn/publicnotice/notice/202512/t20251217_829804.html:

> 二、春节：2月15日（星期日）至2月23日（星期一）休市，2月24日（星期二）起照常开市。2月14日（星期六）、2月28日（星期六）为周末休市。2月13日（星期五）晚上不进行夜盘交易。
> 三、清明节：4月4日（星期六）至4月6日（星期一）休市，4月7日（星期二）起照常开市。4月3日（星期五）晚上不进行夜盘交易。

Two points follow:

- A Friday-night session is cancelled exactly when the following Monday is a holiday (4 April: Friday
  3 April has no night session because Monday 6 April is closed). So the Friday night session belongs
  to Monday's trading day; otherwise a Monday holiday would not remove it.
- Friday 27 February 2026 is **not** on the list of cancelled night sessions, and 28 February is only a
  weekend closure. A normal Friday night session therefore ran on 27 February, 21:00 to 02:30 Beijing
  (13:00 to 18:30 UTC on Friday 27 February), as part of the 2 March trading day.

A summary of the SHFE continuous-trading Q&A (https://www.shfe.com.cn/upload/dir_20130708/2340_20130708.pdf,
via search result only) says continuous trading is counted in the next working day's trading; the file could
not be opened (see "Unverified").

## 3. How the SC daily settlement price is calculated

INE's *原油期货合约交易操作手册 2024版* (link above), comparison table row 每日结算价, INE crude oil column:
"按成交量的加权平均价格" (volume-weighted average price), set against ICE Brent's 2-minute window from
19:28 London and NYMEX WTI's 14:28-14:30 New York window. So SC settlement is the VWAP of all trades
of the trading day, not a closing window, and the trading day includes the night session.

The governing text is INE's *结算细则* (Clearing Implementation Rules). A search-engine extract of the
June 2026 version on SHFE's site (https://www.shfe.com.cn/regulation/ineregulation/businessmethods/settlement/202606/t20260622_832188.html)
gives Article 34: "当日有成交价格的期货合约的当日结算价，是指该合约当日成交价格按照成交量的加权平均价",
with fallbacks for contracts with no trades. the page could not be opened to quote it (see "Unverified").

## 4. What akshare reports

The pipeline calls `ak.get_futures_daily(start_date=d, end_date=d, market="INE")`
(`src/ingest/download.py:460`). In the installed akshare 1.18.97, that dispatches to `get_ine_daily`
(`.venv/.../akshare/futures/futures_daily_bar.py:275-335`). It reads INE's own daily file
`https://www.ine.cn/data/tradedata/future/dailydata/kx{YYYYMMDD}.dat` and maps:

- `close` <- `CLOSEPRICE` (收盘价)
- `settle` <- `SETTLEMENTPRICE` (结算价)
- `pre_settle` <- `PRESETTLEMENTPRICE`, plus open, high, low, volume, open_interest, turnover.

So both fields are reported, one row per contract per INE trading day, dated by the trading day. The
akshare docstring does not define `close`. Since the trading day ends with the day session at 15:00
Beijing, the close is the last price of the day session (07:00 UTC). The open, high, low, volume and
settlement cover the whole trading day, night session included.

The SC0 cross-check series (`ak.futures_main_sina`, Sina) carries `动态结算价`, mapped to `settle`; it
is cross-check only (D-009) and feeds no result.

## 5. When the strikes began (UTC)

- Reuters factbox (Doina Chiacu, 2 March 2026), republished by Al-Monitor:
  "FEBRUARY 28: 1:15 a.m. ET (0615 GMT/9:45 a.m. Iran time) more than 100 aircraft from land and sea launched".
  https://www.al-monitor.com/originals/2026/03/factbox-top-us-general-outlines-initial-timeline-us-military-operation-iran
- Times of Israel liveblog, 28 February 2026: entry at 8:23 am, "Israel has launched a preemptive attack on
  Iran, Defense Minister Katz says; sirens sound across Israel"; 8:31 am, smoke over Tehran. The page gives
  no time zone; read as Israel time (UTC+2), that is about 06:23 UTC.
  https://www.timesofisrael.com/liveblog-february-28-2026
- A search summary cites the New York Times (two Israeli officials) for an Israeli start at "8:10 a.m. local
  time" (06:10 UTC if Israel time). Not opened.

The Friday night session ended at 02:30 Beijing on Saturday 28 February, which is **18:30 UTC on Friday 27
February**. That is about 11.7 hours before the 06:15 UTC strike launch. All Friday-night trades came
before the strikes.

## Evidence from the archived data (inference, not a rule)

From `data/raw/2026-10-19/sc_all_contracts.csv` (INE file via akshare), the nearest contract SC2604:

| Trading day | open | high | low | close | settle | pre_settle | volume |
|---|---|---|---|---|---|---|---|
| 2026-02-27 | 474.2 | 494.5 | 470.8 | 488.4 | 484.3 | 486.2 | 144,312 |
| 2026-03-02 | 498.2 | 527.8 | 495.0 | 527.8 | 511.0 | 484.3 | 190,029 |
| 2026-03-03 | 545.0 | 572.3 | 544.1 | 572.3 | 562.4 | 511.0 | 208,805 |

Brent futures (BZ=F, same vintage): Friday 27 Feb close 72.48; Monday 2 March open 77.00, low 75.79.

- On 2 March the close equals the high, 527.8. This equals 484.3 x 1.09 = 527.89 rounded down to the tick,
  which is consistent with a limit-up close at +9%. That 9% limit is my arithmetic; I did not check it
  against an INE price-limit notice.
- The 2 March open (498.2) and low (495.0) are only 1.4% to 2.0% above Friday's day-session close
  (488.4). Brent's lowest post-strike print on Monday was 4.6% above its Friday close. The 495-498 prints
  fit the pre-strike Friday-night market (Brent rose about 2.4% on Friday during the US session, which
  overlaps SC's night session) rather than a post-strike Monday market.
- So the 2 March settlement, 511.0, sits about halfway between those prints and the limit. That is what
  a VWAP mixing Friday-night pre-strike trades with Monday limit-bound trades would produce.

This is suggestive only: daily data cannot show when each trade happened. INE's intraday or night-session
statistics, or tick data, would settle it.

## Which price field the pipeline uses

- `src/ingest/sc_series.py:67`: `PRICE_COLUMN = "settle"`. The comment above it says settle is INE's official
  daily settlement price; close is carried along but not used as the series.
- `select_nearest` (`sc_series.py:131-172`) keeps both `close` and `settle` for the nearest contract.
- `src/ingest/data.py:85-95` lists the Shanghai SC system variable as source `SC_ALL`, akshare, field `settle`.
- `src/ingest/download.py:460`: `ak.get_futures_daily(..., market="INE")`, so `settle` is INE's `SETTLEMENTPRICE`.

**So the analysed SC series is INE's daily settlement price, a VWAP over the whole trading day, Friday
night session included.**

## Unverified

- The verbatim *结算细则* Article 34 text (VWAP definition): seen only in a search-engine extract. SHFE pages
  failed here (`shfe.com.cn` blocked by the local DNS filter, and a TLS error through the fetch tool). The
  VWAP statement is confirmed from INE's own 2024 manual.
- Which revision of the Trading Rules was in force on 2 March 2026: the 9th revision (1 Jan 2026). I read
  the 10th (6 Jul 2026). Articles 19 and 22 may have been worded differently earlier. The session structure
  (night session first) is the same in the 2024 manual.
- The SHFE continuous-trading Q&A (2013) statement that night trading counts toward the next working day:
  seen in a search summary only.
- The exact clock time of the first Israeli strike, and the time zone of the Times of Israel timestamps.
- Whether 2 March's day session was locked at the limit, and how much of the 190,029 lots traded on Friday
  night: needs intraday or session-level data.
- INE's definition of 收盘价 (closing price). Trading Rules Art. 14 lists it but does not define it.

## Bottom line

Yes. By INE's own rules and calendar, the 2 March 2026 trading day for SC began with the Friday 27 February
night session (21:00 to 02:30 Beijing = 13:00 to 18:30 UTC Friday). That session was not cancelled, and it
ended about 11.7 hours before the strikes began (about 06:15 UTC, Saturday 28 February, per Reuters). The
pipeline's SC series is INE's daily settlement price (`PRICE_COLUMN = "settle"`), a volume-weighted average
of all of that trading day's trades. So the 2 March value necessarily mixes pre-strike Friday-night trades
with post-strike Monday trades. The archived prints support this: an open of 498.2 and a low of 495.0, close
to Friday's levels, against a limit-up close of 527.8 and a settlement of 511.0. SC's first fully post-strike
daily value is therefore 3 March 2026. Using `close` instead would not fully fix this: the close is a single
post-strike print at the day-session end, but on 2 March it sits at the price limit. The reviewer's point
stands, and the split date for SC (or the treatment of 2 March) needs a decision.
