# Event chronology: sources, and what the proposal got wrong

THS-28 (LIT-03), 9 October 2026. Deliverables **T5** and **R2**; this is R2.

The job was to put a primary citation on every row of the 2026 chronology.
Reading the sources against `docs/plan/PROPOSAL.md` §5 found **six of its
thirteen rows wrong**, so `src/chronology.py` is built from the sources and from
this project's own panel rather than from §5. This report records what was
read, what each source actually says, and what is still uncited.

## 1. What was read

| Source | Where | Status |
|---|---|---|
| *Oxford Energy Forum* 149, "Unpacking the Hormuz Crisis", May 2026, 95 pp, 24 articles | `docs/papers/precedented_papers/to_read/16_…pdf` | **read** |
| EIA *Short-Term Energy Outlook*, July 2026 | `…/to_read/17_…pdf` | **read** |
| Aluigi et al. (2026), arXiv 2607.19030 | already in `refs.bib` | cited from §5 |
| IEA *Oil Market Report*, March and May 2026 | — | **not held** |
| Platts subscriber notes | — | **not held**, subscriber-only |

Three OEF 149 articles carry the facts and are cited separately, since they have
different authors:

- Fattouh & Economou, "The Strait of Hormuz oil shock: features and
  implications", pp. 14–17 → `fattouh2026shock`
- Fattouh, "Strait of Hormuz disruption and the Gulf benchmarks", pp. 36–39 →
  `fattouh2026benchmarks`
- Tchilinguirian, "Understanding physical and financial prices of oil during the
  US–Iran conflict and the Brent–Dubai tug-of-war", pp. 40–44 →
  `tchilinguirian2026brentdubai`

**OEF 149 closes with data "as of 4 May" 2026.** It cannot source anything
later, which is why the June memorandum comes from the EIA and why the September
row has no source at all. (An earlier version of this sentence also named
August; T5 has no August row.)

Neither PDF could be read with the tooling in the repository: there is no
text was extracted with `pypdf`.

## 2. Six errors in PROPOSAL §5

§5 was written before its sources had been read against it. Each row below is
wrong; none is reproduced in T5.

| §5 says | The evidence | Why it is wrong |
|---|---|---|
| 8 Mar 2026, Brent passes $100 | 8 March 2026 was a **Sunday**; the panel's first close above $100 is **12 March** ($100.46) | Not a trading day |
| 29 Apr 2026, Brent **intraday** high $118 | 29 April settles at $118.03, but the post-break peak settlement is **$118.35 on 31 March** | Mislabelled as intraday, and not the peak |
| 26 Jun 2026, Brent low $72 | 26 June settles at $71.99, but the post-break low is **$71.57 on 1 July** | Right value, wrong claim |
| 17 Jun 2026, US–Iran MoU | EIA STEO: "On **June 18**, the United States and Iran signed a memorandum of understanding" | Off by one day |
| Sep 2026, Brent about $97, WTI about $92 | September's mean Brent settlement is **$101.87**; the cutoff settles at **$103.53** / **$90.42** | Brent wrong by about $5 |
| 2 Mar, "Platts **suspends** Dubai MOC nominations for cargoes requiring Hormuz transit" | OEF 149 p. 40: Platts "reduced the number of crudes eligible for nomination **from five to two** — Murban (loading from Fujairah) and Oman" | A narrower basket is not a suspension |

The last one matters beyond wording. The five eligible grades were Dubai, Oman,
Upper Zakum, Al Shaheen and Murban; with Upper Zakum gone — "typically the
cheapest option" — "the assessment became skewed higher". The mechanism is a
composition effect in the benchmark, not a halt in trade, and a reader told
"suspended" would look for the wrong thing in the data.

Two of the six, the 8 March crossing and the 17 June memorandum, are **candidate
break dates**. A break test pointed at the wrong day is not a small error.

## 3. A distinction the table keeps

`config.BREAK` is **2 March 2026**, the IRGC's announcement. The EIA writes that
the strait "had been effectively closed since **February 28** when the conflict
began". Both dates are in T5 and both are flagged as candidates. The split is
pre-registered and nothing here revisits it, but the two
accounts of when the closure started should be visible rather than resolved
silently.

## 4. Facts found in the sources that §5 does not have

- Platts cut the Dubai basket from five eligible grades to two (OEF 149 p. 40).
- In April only Oman appeared in Dubai convergences, setting the benchmark
  alone; March convergences were split roughly evenly between Oman and Murban
  (p. 41).
- **The UAE left OPEC during the conflict** (p. 41).
- GCC crude production fell from 19.1 to 11.1 mb/d between February and March,
  exports of crude and products from 19.2 to 10 mb/d (−48%), and refining runs
  from 6.2 to 3.5 mb/d (p. 16).
- The Dubai physical premium to the second-month swap peaked in **mid-March**
  and eased through end-April, remaining above pre-war levels (p. 41).
- EIA-estimated closure-related shut-ins peaked at **11.2 mb/d in May** and
  averaged 8.3 mb/d in June (STEO Table 1).
- Brent spot averaged $85/b in June, $22/b below May, and fell below $70/b on
  1 July (STEO p. 4).

Not every one of these earns a row; the ones that do are in T5.

## 5. What is still uncited

Four rows carry `VERIFY`, the same marker `refs.bib` already uses:

| Row | Only known source |
|---|---|
| 2 Mar, IRGC announces closure | Platts / news wire |
| Mar, Platts consults on Dubai deliverability; negative Murban quality adjustment suspended | Platts |
| Apr, Iran restricts most passage again | IEA OMR |
| Sep, renewed strikes on Gulf energy infrastructure | after both sources end |

They are kept rather than dropped, because a chronology silent on those dates
would read as though nothing happened on them. The registered owner is THS-32's
citation pass; `docs/logs/errata.md` §3 carries them.

**The $35 Dated Brent premium is not in T5 at all.** §5 dates a record $35/bbl
premium of Dated Brent to ICE futures to mid-April. The project's data rule 1 cites
the EIA for "more than $25/bbl in April 2026", and OEF 149 documents a different
series — the *Dubai* physical premium — peaking in mid-March. No source found
here states $35, the two available figures disagree, and this project holds no
Dated Brent data to check it against. It is left out rather than marked VERIFY,
because the row would assert a number nothing supports.

## 6. What T5 is for

Twenty rows: twelve cited, four computed from `panel_daily`, four VERIFY. Four
carry an exact date and a plausible mechanism and are flagged `candidate_break`,
for `src.breaks` to check a structural-break estimate against — the same
cross-check the project's data rule 4 requires between detected breaks and the roll
table. A month-precision row is never a candidate, and `candidate_dates()`
raises rather than returning one.
