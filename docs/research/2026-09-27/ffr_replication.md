# FFR replication forensics, and what Zanatta (2025) adds

Investigation of 27 Sep 2026, before Gate 2 is attempted.
Companion file: `data_sources.md`.

Papers read: `docs/papers/precedented_papers/01_...pdf` (arXiv v3, 16 Feb 2026) and
`01b_..._v1.pdf` (arXiv v1, 2 Sep 2023, with Supplementary Material on pp. 27-31);
`docs/papers/precedented_papers/06_...pdf` (Zanatta 2025, Padova MSc, supervised by Fontana,
who co-authored FFR).

Confidence marks: **[V]** verified here by running code or reading the source;
**[S]** read from the PDF with a page cite, not re-verified here;
**[I]** inference.

---

## 1. The headline: our free data reproduces FFR's Datastream series exactly

FFR's Figure 1 (p. 14) is a vector plot. Its three polylines were decoded from the PDF
drawing commands, giving 273 points per series at 7-day spacing. **[S]**
Those decoded values were then checked against live yfinance data. **[V]**

| Monday | Decoded from FFR Figure 1 | `BZ=F` / `CL=F` actual |
|---|---|---|
| 2020-04-06 | Brent 33.05 / WTI 26.08 | **33.05 / 26.08** |
| 2020-04-13 | Brent 31.74 / WTI 22.41 | **31.74 / 22.41** |
| 2020-04-27 | WTI 12.78 | **12.78** |

Cent-exact on all six values. Two conclusions follow.

**FFR's weekly series is the MONDAY observation** — not a Friday close, not a weekly
average. Independently confirmed by arithmetic **[V]**: the 2022-07-01 to 2023-06-30 test
window contains exactly 261 weekdays and exactly **52 Mondays** (the paper says 52) but
**53 Fridays**. Friday is arithmetically impossible.

**Our free data matches theirs.** This is the single biggest de-risking of Gate 2 to date.

## 2. Every observation count reconciles

All verified by date arithmetic. **[V]**

| Paper reports | Page | Reconstruction | Check |
|---|---|---|---|
| v3: 1373 daily | p. 13 | weekdays 2018-03-**27** to 2023-06-30 (1374) minus 2020-04-20 | 1373 |
| v1: 1374 daily | p. 11 | weekdays 2018-03-**26** to 2023-06-30 (1375) minus 2020-04-20 | 1374 |
| 261 daily test | p. 13 | weekdays 2022-07-01 to 2023-06-30 | 261 |
| 52 weekly test | p. 13 | Mondays in the same window | 52 |
| v3: 273 weekly | p. 13 | Mondays 2018-04-02 to 2023-06-26 (274) minus 2020-04-20 | 273 |

Note the v1 -> v3 change of one observation is the dropping of 2018-03-26 itself, so v3's
effective start is 2018-03-27 daily and 2018-04-02 weekly, although p. 13 still states
t0 = 03/26/2018.

## 3. Why FFR deleted 20 April 2020

**They never say they did.** The paper has no mention of cleaning, outliers, winsorising
or the negative WTI print, in either version. **[S]**

The evidence that they did:

- Figure 1's polylines have **exactly one 14-day gap**, at the week of Monday 20 April
  2020. **[S]**
- Dropping that single row is precisely what reconciles 1374 -> 1373 daily and
  274 -> 273 weekly, in both versions. **[V]**

**Why they had to.** On 20 April 2020 the expiring WTI May contract settled at
**-$37.63**. I confirmed `CL=F` carries that print: close -37.63, next day opening at
-14.00. **[V]** FFR estimate a VECM on **raw USD levels, not logs** (Figure 1's axis runs
0-140; the spread takes values in dollars; "log" never appears in a data context) **[S]**.
A single -$37.63 observation in a levels VECM is a catastrophic outlier that would wreck
the Johansen result. It is also unusable in any log specification.

So the deletion is almost certainly damage control for the negative print, applied
row-wise across all three series and left undisclosed. **[I, but the arithmetic is exact]**

**Consequence for us: we must drop 2020-04-20 too**, and we should say so in Chapter 3
rather than repeat their silence.

A secondary confirmation: their WTI series still *carried* the negative print, which means
Datastream `NCLC.01` rolls **at or after expiry, not early** — the same behaviour as
Yahoo's `CL=F`. That materially reduces the roll-convention risk between the two sources.

## 4. What FFR did with the calendar: padding, not alignment

**The paper says nothing at all** about holidays, calendar alignment or interpolation, in
either version. **[S]**

What the reconstruction proves: **261 daily observations in the test window is exactly the
count of Monday-Friday calendar days.** **[V]** ICE traded roughly 253 days in that window
and INE far fewer. So non-trading days are present in FFR's panel — there is no calendar
intersection and no alignment step anywhere in their pipeline.

The mechanism is almost certainly Datastream's default of **carrying the previous value
forward** on non-trading days, inherited without comment. **[I]** The alternative
hypotheses — interpolation, or a vendor-side fill — produce the same observation count, so
the counts alone cannot separate them. Distinguishing forward-fill from interpolation would
require decoding the Shanghai polyline and checking whether values on Chinese New Year
Mondays are exactly equal to the preceding week's value. That check was started and
abandoned as not worth the cost, because it does not change what we do: either way FFR's
panel contains non-trading days that ours would not.

**The practical consequence.** On Chinese New Year Mondays (2019-02-04, 2019-02-11,
2021-02-15, 2022-01-31, 2023-01-23) FFR's Shanghai observation is a stale carried-forward
price sitting beside live Brent and WTI. That is a real property of their data.

This collides with the project's data rule 3 — Shanghai calendar, preserve nulls,
`FILL_CAP = 3`. Chinese New Year closes INE for 7+ days, well beyond the cap.

**Recommendation: build two panels.** An FFR-faithful padded-weekday panel for the G2
replication only, and our own Shanghai-calendar panel for the thesis's actual analysis.
That is a deliberate decision to log, not a rule violation.

## 5. The estimation window: genuinely unresolved

It is ambiguous whether Table 3, eq (4.2) and the reported alphas come from the **full**
sample (273 weekly observations) or the **training** sample (221, ending at the
tB = 2022-07-01 split). **[S]**

For full-sample: "in our test sample the spread process results to be given by (4.2)"
(p. 16); "On our test sample, we obtain that the optimal number of lags p is equal to two"
(p. 15); Figure 2 spans Jan 2018 to mid-2023.

For training-sample: footnote 9 (p. 25); section 4.4.2 (p. 27); Figure 9 (p. 27) varies t0
with tB fixed, which only makes sense if the cointegration window ends at tB; and section
2.1 (p. 3) says beta is estimated in-sample and the spread evaluated out-of-sample, which
would otherwise be look-ahead bias in their own backtest.

FFR appear to use "test sample" loosely to mean "the data under examination", which is why
the prose cannot settle it.

**Decision taken: estimate both, report both, and prefer whichever window our data
supports.** If one lands inside the Gate 2 pass band [0.177, 0.661] and the other does not,
that identifies the window empirically and should be logged as a decision.

**This argues for widening the Gate 2 pass condition** from "matched" to "matched on one of
the two windows, with both reported". Otherwise a correct replication could be recorded as
a gate failure for a reason that is the published paper's ambiguity, not ours.

## 6. Three specification corrections to the pre-registered econometric rules

These are pre-registered, so they need an explicit decision before being changed.

1. **`k_ar_diff = 2`, not 1.** Section 7 says VAR(2), which literally implies one lagged
   difference. FFR's VECM eq (4.1) has **two** lagged differences — most likely a MATLAB
   convention slip on their side, where `Lags` counts lagged differences. Reproducing eq
   (4.1) requires `k_ar_diff = 2`. **[S]**
2. **`det_order = 0`.** Verified **[V]**: statsmodels `coint_johansen`
   with `det_order=0` returns 5% trace critical values **29.7961 / 15.4943 / 3.8415**,
   against FFR v3's 29.7976 / 15.4948 / 3.8415 — a match to rounding. `det_order=1` gives
   35.0116 and is wrong. Note v3's prose still describes a *restricted* constant while its
   table uses an unrestricted one: an inconsistency in the published target.
   Corroborating: Zanatta's appendix code also calls
   `coint_johansen(data, det_order=0, k_ar_diff=2)` **[S, p. 81]** — the same settings.
3. **Raw USD levels, not logs.** **[S]** See section 3 above.

Also: v1 reported alphas with no standard errors and a different deterministic
specification (critical values 35.193 / 20.262 / 9.164, i.e. a restricted constant), yet
the spread coefficients are **bit-identical** across versions —
`Brent - 0.6982 SC - 0.3402 WTI + 0.4322`. Either beta is very stable in T, or v3 reused
v1's beta. Encouraging either way: alpha_SC is not knife-edge in sample size.

## 7. The one fatal data problem: `SC0` is the wrong object

FFR p. 13 is explicit: continuous series from contracts of the **nearest monthly
maturity**, Datastream `SICC.01` (`.01` = first nearby). **[S]**

`akshare SC0` is the **main / most-active** contract. On INE, liquidity habitually
concentrates in deferred months, so `SC0` sits at a different point on the curve on most
days. The wedge moves with contango and backwardation — a **time-varying** error in the
level, which is exactly what distorts beta and alpha.

**We cannot replicate FFR with `SC0`.** The fix is to build a genuine first-nearby series
from per-contract INE data (`ak.get_futures_daily(market="INE", ...)` returns every listed
SC contract per day), selecting the nearest unexpired monthly contract and splicing
unadjusted at expiry, recording every splice in `roll_dates.csv` per section 6 rule 4.

This is materially more work than THS-15 (3h) and THS-19 (3h 30m) currently budget, and it
is a required build rather than a refinement.

## 8. What Zanatta (2025) does and does not contribute

Expected to document FFR's pipeline in more practical detail, being a student thesis
supervised by an FFR co-author. It documents **less**.

**No help on provenance.** It names **no data vendor, no ticker and no roll convention
anywhere** — verified by a full-text scan for every plausible vendor name and mnemonic,
which returns zero hits, and by extracting every hyperlink annotation in the PDF, of which
there are none. **[S]** Its entire sourcing statement is: "daily settlement prices ... from
March 26, 2018 ... to March 26, 2025" (p. 41). Do not cite it as a witness for the SC
contract convention; there is nothing to cite.

**One real contribution: its weekly rule, which is a trap.** Its appendix code aggregates
with Polars `group_by_dynamic(every="1w")` and `.last()`, with no `offset` or `start_by`
(p. 77). I ran that against this repo's Polars 1.44.2 **[V]**: the bucket is **labelled
with Monday** but `.last()` returns **Friday's** close. So Zanatta's weekly panel is a
Friday value wearing a Monday date stamp — a *different* series from FFR's actual Monday
close, despite looking identical in a date index. Anyone comparing the two by date is
silently four days out.

His reported 358 observations against **366 Mondays** in his window **[V]** implies 8 whole
weeks absent, consistent with Chinese New Year and Golden Week weeks in which SC never
traded.

**It confirms the pedigree of our calendar rule.** Its "Calendar Synchronization" section
(p. 42) is the literal origin of the project's data rule 3: a reference calendar from the
Chinese exchange as "the shortest series available, reducing the risk of forward filling
dates with inconsistent data", with all other series aligned to it and "preserving nulls
for non-trading days". Note though that its Table 3.1 reports **0 nulls** at length 358, so
the effective operation is a strict intersection, and the function that does it is called
but never printed. **[S]**

**It does not resolve the negative WTI question** — the word "April" does not occur in the
document. But note a structural point: weekly `.last()` aggregation makes 2020-04-20
invisible in a weekly panel by construction, since the Monday-Sunday bucket takes Friday's
positive close. That may be why he never noticed. **[I]** Worth a line in
`docs/logs/limitations.md`, because the same mechanism would hide it from us.

**Two internal inconsistencies if we cite him:** prose says a 70/30 split but the code
defaults to `test_size=0.2`, and the reported `Nobs: 284` sides with 80/20; and the
log-likelihood is 2228.02 in the PDF against 2208.02 in our existing summary file. **[S]**

## 9. Proposed actions

1. **Decision log entries** for: the SC first-nearby build replacing `SC0`; the two-panel
   calendar split; the Monday sampling convention; dropping 2020-04-20; the SC limit-day
   exclusion; and the Brent relabelling.
2. **Amend the pre-registered econometric rules** with `k_ar_diff = 2`, `det_order = 0`, levels not logs,
   Monday weekly sampling, and the two-window pass condition.
3. **Re-estimate THS-15 and THS-19.** The first-nearby build exceeds their current budget.
4. **New DATA issue** for digitising FFR's Figure 1 as an observation-by-observation
   benchmark for our reconstructed panels before any econometrics runs. It is free, and it
   is a far stronger check than the planned 10-date INE spot-check — in particular it
   tests directly whether our first-nearby SC series tracks `SICC.01`.
5. **THS-14 is unaffected** by all of this and can proceed once the Brent relabelling is
   agreed.
