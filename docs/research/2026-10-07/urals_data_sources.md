# Urals monthly: is the 2022 validation case's data obtainable?

Investigation of 7 Oct 2026, for THS-24 (DATA-08) requirement 1.

Two questions, because the first was recorded wrongly and the second was never
asked: **is Urals in scope at all**, and **where does the series come from**.

Confidence marks: **[V]** verified here against a primary source or
by running code; **[S]** sourced from a credible secondary source, not
re-verified; **[I]** inference, reasoned but unconfirmed.

---

## 1. Urals is in scope, and the record saying otherwise was wrong

`docs/logs/errata.md` §2 carried the claim that THS-24's Urals half conflicts
with scope, "and the standing suggestion is to retitle the issue and close it".
D-017 says the same. **Both are wrong, and the plan settles it in one place.**
The project schedule's priority list is explicit **[V]**:

| Tier | Item |
|---|---|
| **MUST (never cut)**, item 3 | **2022 Russia–Ukraine validation case** |
| **WON'T** (future work, Chapter 7) | **Urals/ESPO chapter** |

Two different things carrying the same word. The project's out-of-scope list
names the *chapter*; `PROPOSAL.md` §9 says in the same row that "Urals is used
**only** in the 2022 validation case", and §7 Stage B step 5 makes that case
compulsory: *"it shows the machinery works when the answer is known, before it
is applied to a short 2026 window where it is not."*

So the Urals **series** is required by a MUST item, and the Urals **chapter**
stays out. Nothing needs retitling. What was never resolved is the source.

## 2. The primary source is unreachable from here

`PROPOSAL.md` §6.1 names "Russian MoF / SPIMEX" and no URL. Neither has a
documented machine-readable monthly series.

- **Russian MoF (`minfin.gov.ru`).** Publishes the monthly Urals average as a
  *press release per month* — one page per observation, Russian-language, no
  series view **[S]**. Fetching one returned **HTTP 503** from this environment
  **[V]**, so even the fragile route of parsing ~100 press pages is not
  available here. The ministry runs an open-data portal, but no Urals price
  dataset was identified in it **[S]**.
- **SPIMEX.** Exchange-traded Russian grades, not the MoF tax-assessment
  average. Not checked for an export endpoint **[I]**.

## 3. What a usable series would cost

| Route | Official? | Machine-readable | Problem |
|---|---|---|---|
| MoF press releases | yes, primary | no | ~100 pages, Russian, 503 from here |
| **EU Commission price-cap notices** | yes, primary | no (PDF per period) | published only from 2022; the pre-2022 half of the window is missing |
| CEIC | no, redistributor | yes | subscription; CEIC states the series is the MoF's, from 2000, monthly **[S]** |
| Cbonds | no, redistributor | yes | registration or subscription |
| Statista | no | partial | not citable as a primary source in a thesis |
| Commercial price APIs | no | yes | unverifiable methodology, and the licence question of §1 of the 27 Sep report |

The EU notices deserve a note: they are official and citable, but the price cap
began in December 2022, **after** the 24 Feb 2022 event the validation case is
built around. A series that starts after the break cannot date the break.

## 4. What this means for the validation case

The case needs Brent–Urals monthly over roughly 2018 → cutoff, about 100
observations (`PROPOSAL.md` §6.5) **[V]**. The post-event window is more than
three years, which is why the case is worth running at all.

**It is not blocked yet.** The validation case is scheduled for the fourth phase
(Mon 19 – Sun 25 Oct), so there are about twelve days before the data is
actually needed. THS-24 scheduled the download early precisely "so it is not a
risk in S4" (the schedule, Sat 3 Oct) **[V]**, and that early warning is what this
report delivers: the risk is real, and it is a *source* risk rather than a
coding one.

Options, in the order they seem worth trying — the choice is the author's, since
it is a data-provenance decision:

1. **Ask the library for CEIC or Datastream access.** The Datastream request of
   the first phase was already made for the futures series; `PROPOSAL.md` §6.1 shows
   "—" in the Datastream column for Urals, so CEIC is the likelier grant.
2. **Try SPIMEX directly** for an export endpoint, accepting that exchange
   prices are a different series from the MoF average and would need saying so
   in Chapter 3.
3. **Retry the MoF from a different network.** A 503 is not a permanent refusal,
   and the author's own machine may reach it when this environment does not.
4. **Drop the Urals leg and validate on the same event without it.** The
   schedule's priority list makes the 2022 *case* a MUST but never fixes the *pair*. The summary of
   P2 (Liao & Wang 2026) in `docs/papers/paper_summaries/` records that the
   paper "runs a structural-change analysis on the same event, same date
   (24 Feb 2022), with Brent in the system, **using free FRED data**, and
   reports every number" **[V, from the summary]**. `PROPOSAL.md` §7 Stage B
   already lists comparing against their Table 4 as an option.

**Option 4 is the recommendation.** Not merely because it removes the
dependency rather than negotiating with it, but because it serves the purpose
of a validation case better. The case exists to show the machinery works *when
the answer is known* (`PROPOSAL.md` §7 Stage B). Brent–Urals gives a documented
decoupling to rediscover; a free-FRED replication of Liao & Wang's own 2022
analysis gives **published numbers to land on**, which is a sharper test of the
machinery and the same standard Gate 2 already applies to FFR. The cost is
losing the Russian-grade angle, which the project's scope has already declared out
of scope as a chapter anyway.

This is a change to a pre-registered method, so it is the author's to make
(`PROPOSAL.md` §10).

## 5. The paper set names no Urals source

Checked all 15 summaries plus the `others/` set **[V]**. No paper in the set
uses a Urals series with a named source. The only occurrences are Weiner (1991)
listing "Soviet Urals" in a 1980s table, and the proposal's own argument for
*excluding* Urals quoted back in the P4 summary. So there is no precedent in the
literature set to copy a source from, which is itself part of the answer: if the
papers this thesis is built on did not need Urals, the validation case probably
does not either.

## 6. What was not investigated

- Whether SPIMEX publishes a downloadable history, and under what licence.
- Whether the university library holds CEIC.
- Whether `DCOILBRENTEU` on FRED is sufficient for a Liao & Wang-style 2022
  replication at monthly frequency, which is the first thing to check if
  option 4 is chosen.
