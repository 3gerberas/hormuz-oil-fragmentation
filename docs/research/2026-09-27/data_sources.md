# Data sources, INE price limits and series relevance

Investigation of 27 Sep 2026, before THS-14 (DATA-01) is written.
Companion file: `ffr_replication.md`.

Confidence marks used throughout: **[V]** verified here against a primary
source or by running code; **[S]** sourced from a credible
secondary source, not re-verified here; **[I]** inference, reasoned but unconfirmed.

---

## 1. Is the data really yfinance?

`yfinance` is an unofficial Python client that scrapes Yahoo Finance's endpoints. It is
not a data vendor. The chain is: exchange -> Yahoo's redistribution vendor -> Yahoo ->
`yfinance`. Two consequences:

- **Citation.** Chapter 3 should cite "Yahoo Finance, retrieved via the `yfinance`
  package (v1.7.0)" with a retrieval date, never "yfinance" as if it were the source.
- **Licence.** Yahoo's terms are personal-use and do not permit redistribution. This is
  already handled: `data/raw/` is gitignored and the project's data rule 7 keeps the raw
  snapshot out of git. Do not attach the raw files to a public release.

Installed: yfinance 1.7.0, which uses `curl-cffi` rather than `requests`. **[V]**

## 2. Brent: the data is right, the label is wrong

Two facts that look contradictory but are not.

**The ticker is NYMEX BZ, not ICE Brent. [V]**
`yf.Ticker("BZ=F").get_history_metadata()` returns
`longName: "Brent Crude Oil Last Day Financial Futures"`, `fullExchangeName: "NY Mercantile"`.
Mean daily volume in Sep 2026 is **52,066 lots**, consistent with NYMEX BZ (30-60k) and far
below ICE Brent B/BRN (250-400k).

**Its prices are identical to ICE Brent. [V]**
FFR used Datastream `LLCC.01` (ICE Brent). Decoded values from their Figure 1 match
`BZ=F` Monday closes to the cent: 2020-04-06 = 33.05, 2020-04-13 = 31.74. NYMEX BZ is
cash-settled against the ICE Brent settlement, so the two settle identically and
arbitrage locks the daily marks.

**Therefore:** nothing in the econometrics is affected, and Gate 2 is not at risk. What
is wrong is one sentence. The project's data rule 1, decision log D-001 and proposal
section 6.1 all say "Brent = ICE front month (`BZ=F`)". The accurate wording is
"NYMEX Brent Last Day Financial futures (`BZ=F`), cash-settled against ICE Brent".

**Action:** amend D-001 and the three documents. One sentence, no code impact.

## 3. INE price limits: what 10 March 2026 actually meant

### It was not a one-day measure, and it never reverted

| Effective from close of | Contracts | Limit | Hedge / general margin |
|---|---|---|---|
| 9 Dec 2025 | all SC | **7%** | 8% / 9% |
| 5 Feb 2026 | all SC | **9%** | 10% / 11% |
| 4 Mar 2026 | SC2607-SC2903 | 12% | 13% / 14% |
| 4 Mar 2026 | SC2604-SC2606 | 14% | 15% / 16% |
| 5 Mar 2026 | SC2604-SC2608 | 17% | 18% / 19% |
| 6 Mar 2026 | SC2609-SC2903 | 17% | 18% / 19% |
| **10 Mar 2026** | **SC2604-SC2612 + all new** | **20%** | **21% / 22%** |
| 2 Jun 2026 | SC + LU | 17% | 18% / 19% |
| 25 Jun 2026 | SC2608-SC2906 + new | 14% | 15% / 16% |
| 14 Sep 2026 | SC2610, SC2611 | 16% | 17% / 18% |
| 23 Sep 2026 | all SC | **16%** | 17% / 18% |
| 29 Sep 2026 | SC2610, SC2611 | **20%** | 21% / 22% |

**[V]** for the 9 Mar circular (INE English, t20260309_830627) and the Dec 2025 and Feb 2026
baselines; **[S]** for the rest. The April-May gap is **[I]**: no circular was found, the
Labour Day notice of 29 Apr adjusted copper and TSR20 but *not* crude, which implies SC's
20% was already above any holiday buffer.

**Answer to the question "does it apply to that day only or extend to today?"**
It extended. The 20% limit held continuously from 10 March to 1 June, covering the whole
first quarter of the post-break window including the 30 April Brent peak. It then stepped
down but **never returned to 7%**. As of 27 Sep the limit is 16%, and SC2610/SC2611 go to
20% from 29 Sep for the National Day holiday — so the **30 Sep data cutoff falls inside a
widened-limit window**.

The pre/post contrast is therefore **7-9% before the break, 14-20% after it**. SC's
measured volatility is mechanically less constrained after 2 March. Any post-break finding
of higher SC variance or weaker error correction is partly a change in the recording
mechanism, not only in the economics. This belongs in `docs/logs/limitations.md` and in the
Chapter 5 and Chapter 7 prose.

### How a limit works on INE, and why it censors the data

Trading does not halt. The contract keeps trading at or inside the limit with a one-sided
book. Settlement is the volume-weighted average of the day's trades — but INE's settlement
rules state that if only one-sided quotes at the limit persist for the last five minutes,
**the limit price itself becomes the settlement price**. On a locked day the recorded
settlement is literally `prev_settle x (1 + limit)`: an administratively generated number
containing no information about the market-clearing price. **[S, from INE 结算细则]**

INE also has a one-sided-market (单边市) escalation: a limit day is D1, D2 raises the limit
by 3pp and margin by 2pp, D3 by 5pp, and on a third consecutive same-direction day the
exchange may force position reduction (强制减仓) by matching unfilled orders at the limit
price. **[S, INE 风险控制管理细则 arts. 16-18, 22]** The observed March arithmetic fits the
rulebook exactly (9+3 = 12, 9+5 = 14), so the early-March widenings were probably the
automatic escalation rather than discretion. **[I]** No evidence was found that 强制减仓 was
actually invoked on SC in 2026.

### SC did lock limit-up, on four dates

| Date | What happened |
|---|---|
| **Mon 2 Mar 2026** | SC2604 opened limit-up, closed limit-up. **This is the break date.** |
| **Tue 3 Mar 2026** | Closed limit-up again; night session also locked |
| **Thu 5 Mar 2026** | Limit-up, +13.99% at 711.3 yuan (14% limit) |
| **Mon 9 Mar 2026** | Locked from the open, +16.99% at 771.8 yuan (17% limit); 21 Chinese commodity contracts limit-up that day |

**[S]** from Sina and 21jingji. No confirmed limit locks in April or September — the wider
limits absorbed those moves. Note the record of 929.4 yuan on 15 Sep, reported earlier in
this investigation, is **not confirmed**: the 21jingji daily report for that date gives
+5.76% and no record figure. Treat it as unverified.

## 4. How to deal with the censored Chinese observations

The canonical framing is Kodres (1993): a limit truncates the distribution of observed
price changes, so the recorded price is a censored realisation of a latent equilibrium
price. Four standard treatments exist — drop, dummy, censored likelihood (Wei 2002;
Morgan & Trevor 1999; Hsieh & Yang 2009), or substitute the next unconstrained price
(Hall & Kofman 2001).

A censored-likelihood approach is out of scope. The defensible, pre-registerable package:

1. **Detection rule, reproducible from our own data.** Flag any SC day where
   `abs(settle_t / settle_{t-1} - 1) >= limit_t - eps`, with `eps ~= 0.001` and `limit_t` read
   from the schedule in section 3. The schedule is a set of dates and constants, so it
   belongs in `config.py`; the flagged dates go in `data/checks/`.
2. **Baseline** — full sample, unadjusted. This stays the headline.
3. **Robustness A** — re-estimate the post-break VECM excluding the verified limit-lock
   days (2, 3, 5, 9 March), or the whole 2-10 March block. Report alpha_SC and z beside
   the baseline as a T21 row.
4. **Robustness B** — a limit-day impulse dummy in the short-run VECM, with the rank test
   reported both with and without it, since exogenous dummies shift Johansen critical
   values.
5. **Limitation** — the limit-regime change described above, stated explicitly.

Also record that INE ran parallel non-price interventions in the same window (intraday
opening limit cut from 1,200 to 400 lots, fees raised, two account groups restricted),
which distort volume and open interest even on non-limit days. **[S]**

## 5. Are Brent, WTI and SC the right series?

Defensible, but with one weakness the proposal has not identified.

**What is right.** Using exchange-settled futures throughout and refusing to mix spot and
futures is the most important correct call in the data plan: EIA reported Dated Brent more
than **$25/bbl over front-month ICE Brent futures in early April 2026** **[S]**. Excluding
Dubai is also sound — Platts changed its methodology on 2, 16 and 20 March 2026, so a break
in Dubai could not be attributed. **[S]**

**The weakness: the proposal's own Dubai argument applies to SC.** SC is a seller's-option
contract. Of its eight deliverable streams, four transit Hormuz (Dubai, Upper Zakum, Qatar
Marine, Basra Light), Murban is bypassable via Fujairah, and Oman, Tupi and Shengli never
transit it **[S, INE delivery page]**. From 2 March the Hormuz-transiting half became hard
to deliver, so **SC's cheapest-to-deliver migrated to non-Hormuz crude in week one** — by
exactly the logic used to disqualify Dubai. Reporting on SC's September record attributed
it to SC tracking Oman and Murban, the two ex-Hormuz grades. **[S]**

Three aggravating facts: China was partially exempt from the closure (CSIS counted 187
transits after 4 March, over half by companies from four countries, China first); China
held roughly four months of import cover and was scaling Russian imports; and the SC
basket appears to have changed in June 2022, mid-sample. **[S]**

**What Chapter 3 should argue instead.** Not "SC is a Gulf contract" and not the stale
Di et al. (2021) "seven Middle East grades" line. The strongest honest argument is that
the **Brent-SC spread contains the arbitrage cost of the Hormuz transit** — freight,
war-risk insurance, transit delay — which makes the band-TAR width in $/bbl an
economically interpretable quantity. Add: daily coverage 2018-2026 is needed for the FFR
replication; exchange-formed prices mean a break is not a methodology change (Weiner 1993);
and N=3 is a statistical ceiling on ~140 post-break observations.

**Murban** is the weakest exclusion and needs a written reason rather than an assertion:
it starts only in 2021, so it cannot span the window or the replication, and it loads at
Fujairah — it is designed to *bypass* Hormuz, which makes it a poor treatment variable.

## 6. Threats to identification

1. **Brent-WTI also broke** — widest since 2014 on 19 March — and neither leg touches
   Hormuz. **Recommendation: run Brent-WTI as an explicit placebo pair** through the S4
   break and TAR code and report it either way. This is the best available defence and is
   a parameter change, not new scope.
2. **The paper-physical wedge.** Brent and WTI futures were pricing diplomacy and the IEA's
   400 Mb release of 11 March; SC is physically settled. The Brent-SC basis therefore mixes
   geography with a financial-versus-physical term. A widened TAR band is consistent with
   both.
3. **Confounders inside the post-break window**: the IEA release (11 Mar), OPEC+ decisions
   (1 Mar, 9 Apr, 3 May), the **UAE leaving OPEC and OPEC+ on 1 May** after 59 years, and
   the **10-11 Sep attack on Saudi Arabia's East-West pipeline** — the ~5 mb/d Hormuz
   bypass, restarted 22 Sep with 6-8 weeks to normalise. The sample ends mid-shock.
4. **The post-break window is not one regime.** At least five: closure (2 Mar-8 Apr),
   abortive ceasefire, blockade and the $126 peak (30 Apr), partial reopening after the
   17 Jun MoU, then collapse and the September pipeline attack. The Brent-SC basis changed
   sign inside it. Keep the 2 March split as pre-registered, but promote rolling alpha with
   bootstrap bands (F5) from COULD to co-equal reporting.

**Opportunity:** the 2023-24 Red Sea / Houthi disruption is the closest analogue to this
thesis's own event and sits far from 2 March 2026. Promoting it to a second validation case
beside 2022 costs nothing once the code exists and strengthens the method.

## 7. Break date

**2 March 2026 is correct**, and for a better reason than the proposal gives: the strikes
were on Saturday 28 February, when nothing traded, so 2 March was the first trading session
and also the day Platts acted. **[S]**

One refinement for a footnote: INE's night session for the 2 March trade date opens around
21:00 Beijing on Sunday 1 March, roughly ten hours before ICE and NYMEX reopen. Both
settlements are stamped 2 March, but SC saw the news earlier within the same nominal date.

## 8. Corrections needed to the existing chronology

The repo chronology has errors to fix before T5: the late-April peak (sources point to
~$126 intraday on 30 Apr, not $118 on 29 Apr), the June low, and who restricted passage on
19 April (sources show Iran *declaring the Strait open* on 17 Apr; the restriction was the
US blockade of 13 Apr). Missing entirely: the 19 Mar US aerial campaign, 20 Mar Iraqi force
majeure, the 11 Mar IEA release, the UAE exit, the 8 Jul ceasefire collapse, the 10-11 Sep
pipeline attack and 22 Sep restart, and the 9-10 Mar INE limit changes.

## 9. Sourcing caveat

A large share of the day-by-day price levels in this investigation came from a Wikipedia
chronology. IEA and S&P Global returned HTTP 403, so the IEA flow figures come from page
summaries rather than the OMR PDFs. The plan already schedules reading the OMRs on Wed
7 Oct — treat those numbers as provisional until then. `brew install poppler` would also
let PDFs be rendered locally; its absence blocked several checks in this investigation.
