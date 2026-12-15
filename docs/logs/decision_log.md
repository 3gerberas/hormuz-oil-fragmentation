# Decision log

## D-001 Datastream unavailable; free futures route

2026-09-26

### Decision

- Brent = ICE front month via yfinance (`BZ=F`); WTI = NYMEX front month via yfinance (`CL=F`).
  **Amended 2026-09-28 (THS-14):** `BZ=F` is NYMEX Brent Last Day Financial futures, not ICE Brent.
  It is cash-settled against the ICE Brent settlement, and its prices matched FFR's Datastream
  `LLCC.01` (ICE Brent) to the cent on every date tested
  (`docs/research/2026-09-27/ffr_replication.md` section 1). So the numbers are unaffected; only
  the label was wrong. Read "Brent" throughout this repo as "NYMEX Brent Last Day Financial
  futures, cash-settled against ICE Brent", not literally ICE Brent.
- Shanghai INE SC via akshare (`SC0`, the main contract); CNY/USD from FRED `DEXCHUS`.
- FRED spot series (`DCOILBRENTEU`, `DCOILWTICO`) are robustness only, always labelled as spot.

### Rationale

- The library will not provide Datastream / Refinitiv access (THS-10, closed).
- The free route in proposal §6.1 gives futures for all three system variables, which the futures-not-spot rule requires.

### Cost

- No second futures source to cross-check Brent and WTI against; FRED is spot, which differed from ICE Brent futures by up to $35/bbl in April 2026.
- FFR used Datastream nearest-contract futures (`SICC.01`); akshare `SC0` is the main (most active) contract. This is the top replication risk, so contract identity and rolls are rebuilt by hand in `roll_dates.csv`.
- yfinance's roll convention for `BZ=F` and `CL=F` is undocumented.
- SC can only be cross-checked by the 10-date spot-check against INE daily reports.
- No citable Datastream mnemonics for Chapter 3.
- No daily Dubai series, so the optional Dubai work stays out.

## D-002 All deadlines are self-imposed

2026-09-26

### Decision

- The defense is in January 2027. There is no external submission deadline to confirm.
- v1.0 on 15 Nov is a self-imposed target. The earlier 13 Dec date was also self-imposed, not the faculty's.
- The roughly eight weeks after 15 Nov are reserved for revision and Typst polish, not for scope.
- The Gate 3 Tier B / Tier A decision still happens at Gate 3, on evidence.

### Rationale

- THS-9 assumed an institutional deadline that had to be confirmed. None exists, so THS-9 was closed without the confirmation.

### Cost

- No external date forces the pace; the gates and the 15 Nov target are the only schedule pressure, so they must be held deliberately.

## D-003 Adversarial review of the main result at Gate 3

2026-09-26

### Decision

- At Gate 3, before the main result is written up, it gets an adversarial review.
- The review argues against the result rather than helping to confirm it, attacking the lag order, roll dates, contract identity, break date and the standard errors behind the z-test.

### Rationale

- Without this, nobody stress-tests the headline before submission.
- The result rests on a single z-test on alpha_SC, where one wrong lag order or roll date changes the answer.

### Cost

- Roughly half a day at Gate 3, and the risk that it forces rework late. That is cheaper than defending a wrong number in January.

## D-004 Fund the adversarial review by writing Chapters 1 and 7 after it

2026-09-26

### Decision

- The D-003 adversarial review comes first, before any write-up. Its time is taken from the block planned for Chapters 1 and 7, which are outlined at Gate 4 and written in full after the review; the analysis chapters (2-6) are complete at Gate 4 and nothing comes off the cut list.

### Rationale

- Considered: cutting the Kupiec / Christoffersen backtests, the only cut-list item in that sprint. Rejected because H3 is pre-registered as "HE falls and the pre-war VaR model fails Kupiec coverage after the break"; without the backtests the second half of H3 cannot be tested, and T20 and F8 would disappear.
- Also considered: spending the buffer day and taking the time from the polish week (rejected: the review would come after the Gate 4 draft, contradicting D-003).
- The introduction and conclusion should be written after the result is known and has survived the review, so moving them later is a sequencing correction, not just a cut.

### Cost

- The read-throughs shrink, so Chapters 1 and 7 get only the final read-aloud proofread before submission, and the writing that moves lands in the polish week, which has no slack left.
- The main result is drafted before the review, so the review may force rework of text already written.

## D-005 Stack rules opened up; parquet on disk; a committed log directory

2026-09-27

### Decision

- The project's stack rules no longer carry a closed library list. A package is added with `uv add`,
  with `pyproject.toml` and `uv.lock` committed together and the reason in the commit
  message. Two constraints remain, both for correctness rather than tidiness: statsmodels
  stays pinned to `>=0.15,<0.16`, and nothing new is added after the 8 Nov analysis freeze.
- Polars and pandas are peers. Convert at the seam with `to_pandas()` / `from_pandas()` and
  use whichever reads better for the task. The former "no pandas-only pipelines" rule is
  withdrawn.
- **Parquet** is the on-disk format for panels and intermediates. HDF5 was considered and
  rejected: Polars has no HDF5 reader, it would force a pandas/PyTables round trip on every
  read and write, and the whole three-series panel is under a megabyte, so the format buys
  nothing.
- `log/` is committed through a `.gitkeep` with its contents gitignored. Logs are named
  `<date>/<command>_<time>.jsonl`, e.g. `log/2026-09-27/download_194549Z.jsonl`.
- `data/MANIFEST.csv` remains the committed record of **state** — one row per raw file, with
  sha256. The log records **events**: attempts, failures, retries, timings. It is
  disposable and never cited.

### Rationale

- The closed list was blocking flexibility for no safety gain; the statsmodels pin is the
  only version constraint that can silently change a published number.
- A download resumes by idempotency, not by replaying a log: five series is five HTTP
  requests, files are written atomically, and a MANIFEST row is appended only after a good
  write, so a rerun re-fetches exactly what is missing. The log exists to explain a failure,
  not to recover from one.

### Cost

- Dependency drift is now possible. The lockfile and the freeze date are the only guards.

## D-006 Flat `src/`, three notebooks, notebook output convention

2026-09-27

### Decision

- `src/` is flat modules one level deep, not subpackages. The six documented stage names
  (`data|unitroot|johansen|breaks|tar|risk`) are unchanged.
- **`download.py` is a separate command, not a `run_all` stage.** `run_all` must rebuild
  everything from `data/raw`, so a network call inside it would break reproducibility at the
  frozen cutoff.
- Modules are created by the issue that needs them, not scaffolded empty up front.
- Three notebooks for S0–S1, not one per task: `01-sc-contract-identity`,
  `02-roll-detection`, `03-calendar-and-gaps`. A notebook exists only where the data must be
  looked at; if it could be a pytest assertion, it is not a notebook.
- Notebooks write only to `data/interim/` with an `nb_` prefix. Parquet for anything
  tabular; pickle only as a disposable cache for a non-tabular object, never as a durable
  record. A finding is saved by moving the code into `src/`, regenerating the number through
  `run_all`, and writing the judgement here.

### Rationale

- 14 modules and one author do not justify a package per stage.
- `notebooks/**` is not gitignored, so a scratch directory there would eventually be
  committed; `data/interim/` is already ignored and already means disposable.
- nbstripout removes outputs on commit, so a result shown only in a cell is lost. Markdown
  survives, which is why each notebook opens with its question and closes with its
  conclusion.

### Cost

- `johansen` may outgrow one file; the answer is a second flat module, not a package.

## D-007 FFR replication: estimate both windows, and what the forensic read changed

2026-09-27

### Decision

- The FFR estimation window is ambiguous in the published paper — the prose around Table 3
  reads as full-sample (273 weekly observations) while footnote 9, §4.4.2, Figure 9 and the
  out-of-sample backtest logic all require the training window (221, ending 2022-06-30).
  **Both will be estimated and both reported**, and the window our data supports is the one
  carried forward.
- The Gate 2 pass condition is therefore read as "matched on one of the two windows, with
  both reported", so that the paper's own ambiguity cannot be recorded as our failure.
- FFR's weekly series is the **Monday** observation. Confirmed to the cent against yfinance.
- FFR silently drop **2020-04-20**, the negative WTI settlement. We drop it too, and say so.
  **Superseded by D-016 (2026-10-05):** it is dropped from the FFR-faithful
  panels only. Our own panels keep it, on the grounds that deleting a real
  settlement from our own analysis is not something a pre-registered rule asks
  for. This bullet is left in place, with this note, rather than rewritten.

### Rationale

- Full forensic detail, with page cites and confidence marks, is in
  `docs/research/2026-09-27/ffr_replication.md`. The headline is that our free data
  reproduces FFR's Datastream series to the cent on every date tested, which substantially
  de-risks Gate 2.

### Cost

- Two VECM fits instead of one at Gate 2, and a Gate 2 criterion that is weaker than
  originally written.
- **Open items, updated 2026-09-28** (all documented in `docs/research/`):
  - ~~Relabelling Brent as NYMEX BZ rather than ICE~~ -- **done**, D-001 amendment,
    the project's data rule 1, THS-14.
  - ~~SC0's contract identity~~ -- **done**, D-009: confirmed main, not nearest,
    from a reproducible 10-date spot-check, THS-15.
  - **Still open:** the actual first-nearby series build (THS-19) -- identity is
    known, the rebuild from individual contracts is not yet written. THS-19's
    3h30m estimate was set before live testing showed the fetch
    alone (`get_futures_daily`, day-by-day, no batching) costs roughly 35 minutes
    for the full 2018-2026 window; the estimate needs revisiting before THS-19
    starts, not after.
  - ~~**Still open:** the two-panel calendar split for the replication~~ --
    **done**, D-016 and THS-21: `panel_daily`/`panel_weekly` on the Shanghai
    calendar and `panel_ffr_daily`/`panel_ffr_weekly` on a padded weekday
    calendar, the latter reproducing FFR's published 1,373 and 273 counts.
  - **Still open, and pre-registered so it needs the author's decision:**
    amending the pre-registration to `k_ar_diff = 2`, `det_order = 0` and raw levels
    (not logs). The pre-registration is unchanged as of this note -- checked directly,
    not assumed.
  - **Still open:** the treatment of the SC price-limit days of 2, 3, 5 and 9
    March 2026 (`docs/research/2026-09-27/data_sources.md` section 4) -- no
    Jira issue or T21 row created yet.
  - **Proposed, not yet issues:** a Brent-WTI placebo pair through the S4 break
    and TAR code; the 2023-24 Red Sea/Houthi disruption as a second validation
    case beside 2022; digitising FFR's Figure 1 as a panel-benchmark check
    (all three in `docs/research/2026-09-27/data_sources.md` sections 5-6).

## D-008 Unit-root decision rule and the freeze-timing note (THS-17 items 3 and 4)

2026-09-28

### Decision

- **Item 4, the unit-root decision rule.** Adopt in full the confirmatory suite of the methods notes:
  ADF, Phillips-Perron and DF-GLS (three tests sharing the unit-root null) plus KPSS (the
  reverse null). I(1) is declared only if ADF, PP and DF-GLS all fail to reject at 5% **and**
  KPSS rejects at 5%. Any other combination is reported as **"ambiguous"**, never resolved by
  picking the majority test. This restates the pre-registration verbatim; the entry exists because
  THS-17 requires it recorded as a decision in its own right, not only as a repo rule.
  The methods notes name the cautionary case directly: paper P6 (Zanatta) claims ADF/PP/DF-GLS all fail
  to reject while its own table reports DF-GLS p-values of 0.0496, 0.0237, 0.0478 and 0.0162 --
  all rejecting at 5%. The rule exists so this repo does not repeat that error: **the decision
  rule is written before any test is run**, per the methods notes' own instruction.
- **Item 3, the cutoff.** `CUTOFF = "2026-09-30"` in `config.py` stays as is. No change.
  Noted only: the **final freeze pull** cannot happen before 30 Sep has passed, since today is
  28 Sep and the day has not occurred yet. FRED's `DEXCHUS` additionally lags to a weekly
  Monday release -- as of 28 Sep its last observation is 2026-09-18 -- so the FX leg of the
  cutoff will not be fetchable until on or after Mon 5 Oct
  (`docs/research/2026-09-27/data_sources.md` section 6). This sits inside Sprint 1 and
  before Gate 1 (Sun 4 Oct) closes; DATA-07/THS-23 ("Final pull to the 30 Sep cutoff; freeze
  raw files") is the natural place to re-pull once the date has passed, not THS-14's job.

### Rationale

- Writing the rule down separately from the code is the entire point of a pre-registered
  decision: it is checkable independently of whatever the analysis stage later computes.
- The cutoff itself is correct and untouched; only the mechanics of *when it can be reached*
  needed recording, so Gate 1 is not judged against data that could not yet exist.

### Cost

- None for item 4. For item 3: Gate 1 (Sun 4 Oct) may need to accept a panel with FX truncated
  a few days short of the 30 Sep cutoff, or slip slightly to let the Monday release land --
  a decision for THS-23/GATE-1, flagged here so it is not a surprise on the day.

## D-009 SC0 confirmed as the main contract, not the nearest (decision #2 of THS-17)

2026-09-28

### Decision

- `akshare futures_main_sina(symbol="SC0")` tracks the **main (most active) INE SC
  contract**, not the nearest-to-expiry contract, on every date it was checked. This
  restates D-001 and the project's data rule 2 as its own decision because THS-17 lists
  it as required decision #2, and THS-15 is the issue that generates the evidence.
- Evidence, from a reproducible 10-date sample (each date scored by a hash of
  `config.SEED` and the date's own ISO value, taking the 10 lowest scores -- stable
  as SC0's history grows daily, unlike an index-based random sample; see
  `_stable_sample` in `src/download.py`) over SC0's full 2018-03-26 to 2026-09-24
  history, written to `data/checks/sc_spotcheck.csv`: for each date, every listed
  SC contract's official close and settlement price was pulled from
  `akshare.get_futures_daily(market="INE")` (the exchange feed, not Sina's
  front-end cache SC0 itself comes from), and the contract with that day's highest
  volume was compared to SC0.
  - **10 of 10 sampled dates matched exactly** (close and settlement both, to the
    traded price): 2018-10-19, 2019-06-26, 2020-03-31, 2020-06-01, 2021-01-15,
    2021-07-20, 2022-05-13, 2023-05-22, 2023-08-24, 2024-12-12.
  - An earlier draft of this sample (index-based, not reproducible -- see Errata)
    found one miss on 2023-06-15, a roll-crossover day, explained by a one-session
    lag between Sina's main-contract switch and a same-day volume ranking. That
    date is not in the corrected sample, but the lag it revealed is real and still
    relevant to THS-19's roll-date detection, noted below.
  - Also confirmed live (2026-09-22): the nearest contract to expiry, SC2610, traded
    765 lots that day; the main contract, SC2611, traded 176,895. `SC0` returned the
    SC2611 values. Nearest and main are not the same contract, concretely.
- **Consequence for THS-19**, which already anticipates this exact branch
  ("if the akshare main contract is not the nearest: rebuild a nearest-contract
  series from individual SC contracts"): the branch is taken. `SC0` is not used for
  cointegration/VECM/TAR (the project's data rule 4 requires front-line levels);
  THS-19 builds the true nearest-contract series from `akshare.get_futures_daily`,
  which was confirmed live to reach back to 2018-03-29 (four days after SC's actual
  launch), at roughly 1 second per trading day (~2080 days -> ~35 minutes of fetch
  for the full window). The roll-crossover lag found here is also relevant to
  THS-19's roll-date detection: a same-day volume ranking alone would misdate a roll
  by about one session in at least one observed case.
- `SC0` is still downloaded and kept: it is the natural robustness comparison series
  against the rebuilt nearest-contract series, and it is what most other free
  sources default to, so it is worth having on hand for that reason alone.

### Rationale

- The project's data rule 2 already stated `SC0` is main, not necessarily nearest,
  as an open question ("not necessarily the nearest"). This entry closes that
  question with evidence instead of restating it as a caveat.

### Cost

- None beyond THS-19's already-budgeted work; no rule or plan changed by this entry.

### Errata (2026-09-28, code review of PR #13/#14)

- The first version of `spot_check_sc` sampled dates with
  `np.random.default_rng(config.SEED).choice(dates, size=10, replace=False)`.
  Verified directly: this samples by array *index*, so the result depends on how
  many dates exist when it runs -- the same seed against SC0's history that day
  versus ten trading days later picked an almost entirely different sample (0 of
  10 in common). "Reproducible" was claimed and was false beyond the day it was
  tested. Replaced with `_stable_sample`, which scores each date by a hash of
  `(seed, date)` and keeps the lowest 10 -- verified stable (10/10 overlap) after
  simulating 15 more trading days.
- The contract-picking step, `sc_rows.sort("volume", descending=True).row(0)`,
  sorted after coercing empty-string volumes to null via `pd.to_numeric`. Polars
  sorts null first in a descending sort, so a genuinely untraded contract could
  have outranked the real highest-volume contract and corrupted the finding above
  -- confirmed directly, though it happened not to trigger on either committed
  sample. Fixed by filling coerced-null volume with 0 (a real zero, not a missing
  value) before sorting.
- `data/raw/`'s yfinance and SC0 files were being written after this script's own
  renamed/retyped columns, contradicting the project's "downloads, untouched" rule
  for those two vendors (FRED's was always untouched). Fixed: the archived file is
  now the vendor's own column names and values in both cases; renaming happens
  only on the in-memory frame this script uses internally.
- `_append_manifest` only ever appended; nothing kept `data/MANIFEST.csv` to one
  row per (series, date) if the same day's pull ran more than once, which is
  exactly what repeated manual testing during development did. Rewritten as an
  explicit upsert keyed on (series_id, download_date), verified to replace a
  same-day rerun and to keep two different days' rows side by side.

## D-010 Pre-gate data availability: Y, with three caveats (THS-17 requirement 2)

2026-09-28

### Decision

**Can all three series be obtained and verified? Y.** None of the caveats below blocks Gate 1
on its own terms; they are recorded here so Gate 1 is not judged against something that
could not yet exist.

| Series | Obtained | Verified | Evidence |
|---|---|---|---|
| Brent (`BZ=F`) | Y, 2018-03-01 to 2026-09-25, 2158 rows | Y, narrowly (see caveat 3) | Cent-exact against the values decoded from FFR's Figure 1 (Datastream ICE Brent) on the dates tested; the label was corrected to NYMEX Brent Last Day Financial futures (D-001 amendment) |
| WTI (`CL=F`) | Y, 2018-03-01 to 2026-09-25, 2157 rows | Y, narrowly (see caveat 3) | Same comparison against FFR's Figure 1 (Datastream NYMEX WTI); `docs/research/2026-09-27/ffr_replication.md` section 1 |
| Shanghai SC | Y, `SC0` 2018-03-26 to 2026-09-24, 2065 rows | Y, as the main contract | 10 of 10 sampled dates matched INE's own daily feed on close and settlement (D-009, `data/checks/sc_spotcheck.csv`) |
| CNY/USD (`DEXCHUS`) | Y, 2018-03-01 to 2026-09-18, 2232 rows | Not independently | FRED is the only source; no second feed to check against |

Files and hashes: `data/MANIFEST.csv` (download date 2026-09-27).

**Caveat 1: the SC series that the cointegration tests need is not built yet.** `SC0` is
the main contract, not the nearest (D-009), and the project's data rule 4 requires
nearest-contract levels. What is verified is the raw material, not the final series.
THS-19 builds the nearest-contract series from `akshare.get_futures_daily`, which was
confirmed to reach back to 2018-03-29, at about 35 minutes of fetch time. Until THS-19
closes, "SC verified" means the main contract only.

**Caveat 2: FX cannot reach the cutoff before Gate 1.** As of 28 Sep the last `DEXCHUS`
observation is 2026-09-18, and FRED releases it weekly on Mondays, so the leg for the
30 Sep cutoff cannot be fetched before Mon 5 Oct, one day after Gate 1 (Sun 4 Oct).
Already recorded in D-008 item 3; repeated here because it bears on this answer.
Brent, WTI and SC all also stop short of 30 Sep for the same plain reason, that it has
not happened yet, and are re-pulled by DATA-07 (THS-23) once it has.

**Caveat 3: the Brent and WTI verification is narrow.** It rests on three Mondays in April
2020 (2020-04-06, 2020-04-13, 2020-04-27), read from a vector plot in FFR's paper, not on
a comparison with Datastream itself and not across the sample. It says the free series
and FFR's series agree where checked, not that they agree everywhere (roll days are the
obvious place they could differ). THS-23's audit is the place to widen it, for example
against the exchange settlement history where one is obtainable.

### Rationale

- The plan asks for Y/N with evidence, and requires the decision to be recorded before
  Gate 1 rather than reconstructed after it.
- Answering Y while stating what "verified" covers avoids treating the raw SC main
  contract as if it were the nearest-contract series the analysis will use.

### Cost

- If THS-19's rebuilt SC series fails its own checks, the Y becomes N for SC and the
  Gate 1 fallback applies (escalate Mon 5 Oct; Datastream request or Brent-Dubai-WTI
  monthly). This entry is not a guarantee that outcome cannot happen.
- Gate 1 may have to accept an FX leg a few days short of the cutoff, or slip slightly
  to let the Monday release land (D-008).

## D-011 Brent/WTI roll rule, expiry calendar and jump-detection scope (THS-18)

2026-09-29

### Decision

- **The roll rule** (the project's data rule 4, restated here as its own decision
  because THS-18 requires it logged, not only stated as a repo rule): unadjusted
  front-line **levels** for cointegration, VECM and TAR; roll-gap-**adjusted returns**
  for hedge ratios, VaR and ES.
- **Expiry rules**, verified against CME's own contract-specs and futures-calendar
  pages (fetched via a text-extraction proxy, since `cmegroup.com` timed out to every
  direct fetch tried) and cross-checked against three published 2026 expiry dates per
  series, all matched exactly (`src/rolls.py`'s test suite sweeps every month
  2018-2030 against a second, independent pandas-based implementation as well):
  - **WTI (`CL`):** 3rd business day before the 25th calendar day of the month
    before the contract month; 4th if the 25th is not a business day.
  - **Brent (`BZ`):** last business day of the second month before the contract
    month, with a carve-out for the case where that day is itself the business
    day immediately preceding New Year's Day (moved back one further business
    day). ICE Brent has carried this carve-out since March 2016
    (`ice.com/publicdocs/circulars/13165 Attach 1.pdf`); a 2026-09-14 CME rule
    change (`chadv26-300.pdf`) made it part of NYMEX BZ's own rulebook text
    directly rather than by reference to ICE's, but the underlying rule is not
    new, so it is applied across the whole 2018-2026 window, implemented and
    tested (see Errata for a bug this carve-out had, found and fixed by code
    review).
  - Both use a plain Monday-Friday calendar, no UK or US holiday table. This can
    misdate an expiry by a day or two around a holiday. Not fixed: the three
    published dates checked (none near a holiday) confirm the core arithmetic,
    and the jump-search window (`config.ROLL_SEARCH_DAYS = 5` each side) absorbs
    a small date error regardless.
- **Roll-gap adjustment is out of scope for THS-18 and deferred to whichever issue
  first estimates hedge ratios or VaR.** yfinance has no per-contract history for
  `BZ=F`/`CL=F` (every expired monthly contract ticker tried returned zero rows),
  so the *size* of a roll gap cannot be measured from this data source; only its
  approximate *date* can, via the jump search below. When that issue starts, the
  two options on the table are (A) drop the return on each detected roll day from
  hedge-ratio/VaR estimation, or (B) source per-contract history elsewhere (e.g.
  EIA's Cushing WTI Contract 1-4 daily series covers WTI only, confirmed to exist
  and be current as of 23 Sep 2026; no free equivalent found for Brent). Leaning A
  for symmetry across Brent, WTI and SC, but not decided here.
- **Jump detection** (`core_lib.jumps.detect_jump_near`): for each contract month's
  computed expiry, search `config.ROLL_SEARCH_DAYS` trading days either side and
  flag the day whose absolute return clears a modified z-score (Iglewicz & Hoaglin
  1993, MAD-based) of at least `config.ROLL_JUMP_Z = 4.0`, scored against a local
  60-day-either-side baseline rather than the whole history, so a already-volatile
  stretch does not need a bigger jump to register. Real result on the actual raw
  data (2018-03 to 2026-09-25, `data/checks/roll_dates.csv`): 205 contract months,
  18 (9%) flagged. The one extreme case is 2020-04-20, WTI's negative settlement,
  correctly flagged at z = 88.65 once the return was made sign-safe (see Errata).
  The remaining 17 flagged days cluster around real, independently dateable events
  (Dec 2018 sell-off, the COVID crash, the 2026 war) rather than being spread
  evenly, consistent with the risk flagged before this issue started: a real market
  move near an expiry can be indistinguishable from a roll gap using price data
  alone. A contract month with no flagged day uses the computed expiry itself as
  `roll_date`.
- **Returns for cointegration, VECM and TAR use levels, not this jump table
  directly.** `roll_dates.csv` exists so a detected structural break can be
  cross-checked against it (the project's data rule 4, proposal section 6.3), not
  to adjust the levels series itself.
- **File location: `data/checks/roll_dates.csv`, not `data/processed/`.** The plan's
  file tree and the original repository map both put `roll_dates.csv` in
  `data/processed/` (gitignored), but THS-18's own acceptance criterion says
  "`roll_dates.csv` for 2 series committed" -- a genuine contradiction between two
  planning documents. Resolved in favour of the acceptance criterion, since a table
  that must be committed cannot live in a gitignored directory; the repository map is
  amended accordingly. The plan's tree diagram is not amended and still
  shows the old location.

### Rationale

- Deferring the adjustment question keeps THS-18 to what it can actually prove from
  the available data (a date, not a gap size), rather than fabricating an adjusted
  return series the data cannot support.
- A local baseline for the jump test was chosen over a whole-history one because
  2018-2026 spans three genuinely different volatility regimes (pre-COVID, COVID,
  the 2026 war); a global MAD would either desensitise the calm years or blind the
  volatile ones.

### Cost

- If THS-19 or the risk chapter later needs actual roll-gap sizes rather than dates,
  this entry's options (A/B above) become that issue's first decision, not a
  reopening of THS-18.
- The holiday-calendar simplification is a standing, small, unquantified date error
  around UK/US holidays specifically, separate from the jump-detection method's own
  known blind spot (a real move swamping a small genuine roll gap in the same
  window, in either direction).

### Errata (2026-09-29)

- The first version of `build_roll_table` used log returns
  (`np.diff(np.log(close))`). WTI's close on 2020-04-20 is -$37.63 (the widely
  reported negative settlement); `log` of a negative number is NaN, which silently
  propagated through the median/MAD of every window touching that date (both the
  April and May 2020 WTI contract months), printing `abs_z = NaN` and defaulting
  to "no jump detected" for the one date in the whole sample that most obviously
  needed to be flagged. Fixed by switching to a sign-safe return,
  `diff(price) / abs(previous price)`, which stays finite through a sign change;
  rerun confirmed the corrected value (z = 88.65, correctly flagged) and left
  every other contract month's result unchanged (verified: NaN count in
  `roll_dates.csv` before the fix was on this specific pair of rows only).

### Errata (2026-09-29, code review of PR #18)

- **A real bug in the Brent New Year's Day carve-out.** The first version gated it
  on `d.month == 12 and d.day == 31` -- literally the computed day's calendar
  number -- instead of on the second-preceding month being December. This missed
  every case where 31 December itself falls on a weekend: reproduced directly on
  `BZ=F` contract month 2023-02 (second-preceding month December 2022; 2022-12-31
  is a Saturday, so the last business day of December 2022 is the 30th, which
  still IS the business day preceding New Year's Day and should have triggered
  the carve-out to the 29th). The committed `roll_dates.csv` had
  `computed_expiry = 2022-12-30` for that row; the correct value is `2022-12-29`.
  Fixed by gating on `pm == 12` instead, which is true exactly when, and only
  when, the computed day is that business day, regardless of its calendar number.
  Also corrected the module docstring's framing: the 2026-09-14 CME rule change
  (`chadv26-300.pdf`) made this carve-out part of NYMEX BZ's own rulebook text,
  but ICE Brent's own rule has carried it since March 2016
  (`ice.com/publicdocs/circulars/13165 Attach 1.pdf`), and NYMEX BZ mirrored ICE's
  termination day by reference before 2026, so the carve-out is correct to apply
  across the whole 2018-2026 window -- it is not new behaviour, only a newly
  independent restatement of old behaviour.
- **The test suite's own cross-check shared the identical bug**, so it could not
  have caught it: `_pandas_brent_expiry` gated on the same `day == 31` condition,
  and the sweep test only asserted the two implementations agreed with each
  other, which they did -- while both were wrong. Fixed by correcting
  `_pandas_brent_expiry` to the same `pm2 == 12` condition, and adding a
  hardcoded, independently-reasoned concrete example
  (`brent_expiry(2023, 2) == date(2022, 12, 29)`) that does not derive its
  expected value from either implementation, which is what actually would have
  caught this.
- **A latent bug in which raw file gets read for which ticker.** `main` computed
  one shared "latest download date" across both `BZ=F` and `CL=F` and used it to
  load both raw files. `src/download.py` is explicitly idempotent and re-fetches
  only what a partial failure left missing, so the two tickers can legitimately
  end up on different `download_date` values in `data/MANIFEST.csv`; the shared
  date would then look for one ticker's raw file under a date folder that was
  never written for it. Not yet observed in practice (both series were downloaded
  the same day so far), but a real design bug, not a hypothetical one. Fixed by
  computing the latest date per ticker.
- **A stale comment.** `config.py`'s `ROLL_JUMP_Z` docstring still said "log-return"
  after the sign-safe-return fix above. Corrected.
- **Not changed, considered:** the hand-rolled business-day loops in
  `_last_business_day` and `wti_expiry` duplicate what `pandas`' `BDay`/`MonthEnd`
  offsets already provide, and were flagged as a simplification opportunity. Left
  as-is: by this point they are checked against three published CME dates per
  series, a concrete hardcoded example, and a full sweep against a second,
  independent implementation across every month 2018-2030 -- more scrutiny than a
  style-motivated rewrite would earn back in risk reduction. The duplicate
  month-shift arithmetic in `_prior_month` and `_contract_months` was consolidated
  into one shared `_month_index`/`_month_from_index` pair, since that dedup carried
  no correctness risk. `core_lib.jumps`'s hand-rolled MAD scaling constant was
  replaced with `scipy.stats.median_abs_deviation(..., scale="normal")` (scipy
  already a dependency), which changed one non-flagged row's `abs_z` from 1.63 to
  1.62 (more precise scaling constant) and nothing else -- confirmed by diffing
  `roll_dates.csv` before and after.

## D-012 `log/` and `MANIFEST.csv` moved under `data/`; `data/checks/` retired

2026-09-29

### Decision

- **`log/` -> `data/log/`, `data/MANIFEST.csv` -> `data/log/MANIFEST.csv`.** Every
  downloaded-data artifact -- raw files, their provenance manifest, and the event
  logs of fetching them -- now lives under `data/`, for the same reason
  `data/raw/`, `data/interim/`, `data/processed/` and (until this entry)
  `data/checks/` already did: one parent directory to point at, gitignore, or zip.
  `data/log/` keeps the same internal shape (`<date>/<command>_<time>.jsonl`,
  gitignored) as `log/` did; only its parent changed. `MANIFEST.csv` sitting
  inside it is the one exception to `data/log/`'s gitignore (`!data/log/MANIFEST.csv`
  in `.gitignore`), since it must stay committed (the project's data rule 6) while
  everything else in that directory is disposable telemetry -- a directory can mix
  a committed file with ignored siblings; git only needed telling so.
  `config.LOG`, `config.MANIFEST` and `config.log_dir` are the only things any code
  touches, and both were updated there, so no other module named `log/` or
  `data/MANIFEST.csv` directly outside `config.py`'s own docstrings.
- **`data/checks/` retired.** Verification checks (SC contract-identity spot-check,
  the Brent/WTI quick-look plot, the roll-date table) move to notebooks instead of
  committed CSVs/PNGs, so they can be visually inspected for anything abnormal
  rather than only pass/failed against a fixed assertion. This is a genuine change
  to the project's own stated notebook philosophy ("if it could be a pytest
  assertion, it is not a notebook") for this specific case: the author wants to
  *see* the data, not only get a boolean, which a notebook does and a CSV does
  not. `notebooks/01-sc-contract-identity.ipynb` and `02-roll-detection.ipynb`
  already anticipated exactly this from earlier work ("Does not belong
  here: the `data/checks/sc_spotcheck.csv` write" / "the shipped `roll_dates.csv`"
  respectively) -- this decision executes the first half (removing the shipped
  artifact); filling in the notebooks themselves is the next step, not done here.
  What each removed file held, for that next step to work from:
  - **`sc_spotcheck.csv`** (THS-15, D-009): 10 reproducible dates, each with SC0's
    close/settle against the highest-volume INE contract that day (via
    `akshare.get_futures_daily`) and whether they match. Produced by
    `src.download.spot_check_sc`, which still exists and still works -- it just
    returns the `pl.DataFrame` now instead of also writing it, so a notebook can
    call it directly. Established SC0 = the main contract, not the nearest
    (D-009); that conclusion is unaffected, since it lives in the decision log,
    not in the deleted file.
  - **`quicklook_brent_wti.png`**: `BZ=F`/`CL=F` futures overlaid with FRED
    Brent/WTI spot, "a sanity-check plot, not a numbered thesis figure" per its
    own docstring. Produced by `src.download.quick_plot`, unchanged and still
    callable (it already took `out_path` as an argument, so a notebook can point
    it at a `data/interim/nb_*` path, or just call `plt.show()` on it instead of
    saving anything).
  - **`roll_dates.csv`** (THS-18, D-011): 205 Brent/WTI contract months, each
    with its computed exchange expiry and whether a jump was detected nearby
    (and if so, where and at what z). Produced by `src.rolls.build_roll_table`
    per ticker; `src.rolls.build_all_roll_tables()` is a new, small wrapper that
    concatenates both series for exactly this notebook-import use, since `main()`
    no longer assembles it into a file to hand back.
- **What replaces the removed files as ground truth in the meantime.** The
  conclusions already drawn from them (D-009's SC0-is-main-not-nearest result,
  D-011's roll-detection scope and its 205/18 counts) stay recorded in the
  decision log regardless of whether the CSV exists on disk -- the decision log,
  not the checks file, was always the citable record (Definition of
  Done point 4). Deleting the files does not reopen either decision; it only
  removes the machine-readable artifact behind them, which git history still has
  if ever needed (`git show <commit>:data/checks/roll_dates.csv`, etc.).

### Rationale

- One parent directory (`data/`) for everything the pipeline produces or fetches
  is simpler to reason about, gitignore, and eventually zip for off-git storage
  (the project's data rule 7) than two (`data/` and a sibling `log/`).
- Visual inspection catches classes of problem a fixed assertion does not --
  exactly the roll-detection notebook's own stated question ("what jump
  threshold separates a roll from a genuine price move?") is a tuning question,
  not a pass/fail one, and is better answered by looking at a plot than by
  reading a threshold constant.

### Cost

- Every path in `config.py` changed meaning (`LOG`, `MANIFEST`); anything outside
  this repo that hardcoded the old `log/` or `data/MANIFEST.csv` paths (there is
  nothing known to) would break silently rather than loudly.
- `uv run -m src.download` and `uv run -m src.rolls` no longer regenerate a
  committed check artifact on every run; if the notebooks are not filled in
  promptly, there is a real gap where nothing re-verifies SC's contract identity
  or the roll dates automatically. Acceptable short-term, since both underlying
  functions are still tested/working and importable, and the conclusions already
  reached are unaffected -- but the notebooks should not sit empty for long.
- The project's "if it could be a pytest assertion, it is not a notebook" line now
  has a stated exception (visual/anomaly-spotting checks); future issues should
  read that line as amended by this entry, not as an absolute.

---

## D-013 SC front-line series rebuilt from per-contract data; yfinance cutoff bug (THS-19)

2026-10-04

### Decision

- **The SC leg of the system is the nearest-contract series built here, not `SC0`.**
  D-009 established that `akshare`'s `SC0` tracks the *main* (most active) contract;
  the project's data rule 4 requires unadjusted front-line **levels** for
  cointegration, VECM and TAR; and FFR p. 13 states its own SC series is the
  **nearest monthly maturity** (Datastream `SICC.01`, first nearby). All three point
  the same way, so this is the required build rather than a preference
  (`docs/research/2026-09-27/ffr_replication.md` section 7).
- **Construction** (`src/sc_series.py`, built from the archive
  `src.download.download_sc_contracts` writes to
  `data/raw/<date>/sc_all_contracts.csv`): on each SC trading day, take the listed
  contract whose delivery month is the smallest one strictly after that date's own
  month, and splice unadjusted at each switch. Result over the full window:
  **41,135 contract-days across 117 distinct contracts, giving 2,068 trading days
  from 2018-03-26 to 2026-09-30, using 98 contracts, with no null and no
  non-positive settlement.**
- **Price used: `settle`**, INE's official daily settlement, with `close` carried
  alongside but not used. On a thinly traded near-expiry contract the last traded
  print can be stale by a wide margin -- observed 2026-09-22, SC2610 closed at
  772.8 against a 746.6 settlement -- so the exchange's own mark is the more
  defensible level. `close` is kept so the choice stays reversible.
- **The switch date is read off the exchange's listing, not derived from INE's
  stated cessation rule.** This is the one genuinely surprising finding of the
  issue. The stated rule (trading ceases on the last trading day of the month
  before the delivery month) describes the contemporary contracts: SC2610's last
  appearance is 2026-09-30, as predicted. It does **not** describe the early ones:
  **SC1810 is absent from the listing from 2018-09-21 onward, eight days before
  September 2018's last trading day.** A rule-derived switch date would have
  misdated that roll by a week and spliced the series at the wrong price. Pinned by
  `test_switch_follows_the_listing_not_a_stated_expiry_rule`.
- **Nothing is filtered for thin volume.** Section 6 rule 4 is pre-registered, and
  FFR's own object has the same property, so the thin-print threshold
  (`THIN_VOLUME_LOTS = 100`) is reporting-only; the diagnostics (`volume`,
  `n_tradable`, `months_ahead`) are carried into the table rather than acted on.
  Changing this is the author's call.
- **T2 is now written by code for all three series**, through the new
  `src/outputs.py` (the repository map's "only writer of T##"), created by this
  issue because it is the first with a table to ship:
  `reports/thesis/tables/T02_roll_dates.csv`, **303 rows** = 206 Brent/WTI contract
  months (18 with a detected jump) plus 97 observed SC switches. `roll_gap_pct` is
  populated for SC and null for Brent and WTI, which is D-011's unmeasurable-gap
  finding carried into the schema rather than restated in prose.

### The concrete numbers behind D-009

D-009 established *that* `SC0` and the nearest contract differ, from a 10-date
sample. Over all 2,068 days:

- **The nearest contract is the highest-volume contract on only 999 days (48.3%).**
  On the other 51.7% the two conventions name different contracts.
- Settlement difference, nearest versus `SC0`: median **0.000%**, mean absolute
  **1.001%**, 95th percentile absolute **4.73%**, maximum absolute **16.09%**;
  **615 days (29.8%) differ by more than 1%.** The median of zero with a fat tail is
  the signature D-009 predicted: the wedge is not a constant bias but a
  time-varying error that opens with the curve.

### Roll-gap sizes, which D-011 could not measure

Per-contract history exists for SC, so each splice is measurable, unlike Brent and
WTI. This settles D-011's deferred options (A) drop the roll-day return versus
(B) source per-contract history: for SC, (B) is done.

**Two quantities, and the first version of this entry conflated them.** Corrected
after a second code review of PR #28:

- **`roll_gap_pct` is the roll gap proper:** the two contracts priced on the
  SAME day, the last day both are quoted. Both legs come from one trading
  session, so no market move can contaminate it. Across the 97 switches: median
  absolute **1.75%**, mean **2.34%**, 90th percentile **4.61%**; **42 exceed 2%**
  and **10 exceed 5%**. This is the quantity the project's data rule 4's
  roll-gap-ADJUSTED returns would subtract.
- **`spliced_return_pct` is the one-day return the spliced series prints** on the
  roll date: the gap PLUS that day's genuine overnight move. Median absolute
  **2.38%**, against **1.04%** on an ordinary day.

The first version reported only the second and called it the gap, which
overstated the artefact by 0.63 percentage points at the median and, worse, got
the DIRECTION wrong for **20 of the 97 rolls** whose two measures have opposite
signs. The archive quotes both contracts on the last common day for all 97
switches, so the correct measure was computable from data already on disk -- this
was a definition error, not a data limitation. Both columns now ship in T2.

**The gaps are directional, not symmetric**, which was not anticipated when this
issue was planned and matters more than their size. On the corrected measure the
signed gap is positive at **79 of the 97** rolls with a median of **+1.38%**, so
the unadjusted series steps up at four rolls in five rather than jittering either
way. The cause is the term structure: SC was in contango for most of 2018-2025,
so the contract rolled into sits above the one expiring, and the gaps turn
negative mainly in the 2026 war period when the curve flipped to backwardation.
A recurring one-directional artefact in a levels series is a materially different
problem from symmetric noise, and it is recorded in `limitations.md` in those
terms. It also contradicts FFR's own reason for ignoring roll effects (its
coefficients sum to about -0.04, so roll yields "largely cancel"): a
one-directional artefact does not cancel.

### A second, separate bug found and fixed

`yfinance`'s `end` parameter is **exclusive**; `akshare`'s `end_date` and FRED's
`coed` are inclusive. Passing `config.CUTOFF` to all of them therefore dropped the
cutoff day itself from `BZ=F` and `CL=F` while keeping it for `SC0`, so the three
system series could not be aligned at the cutoff -- the panel was silently one
trading day short on two of its three legs. Proven live before fixing
(`end="2026-09-30"` returns through 09-29; `end="2026-10-01"` through 09-30), not
inferred from documentation. Fixed in `src/download._yfinance_end`, with a
validation guard that the shifted bound never admits a post-cutoff observation.
All three system series now end 2026-09-30. FRED needed no change; its spot and FX
series simply lag publication (`DEXCHUS` to 2026-09-25), which is THS-20's issue.

### `sc_all_contracts.csv` is a normalised archive, not a verbatim response

Flagged by code review of PR #28 and recorded here rather than silently accepted.
The repository map says a raw file keeps "the vendor's own column names and
values, untouched". **This one file is the documented exception**, because it
cannot be verbatim: it is 2,068 separate single-day responses, so something must
fix the row order, and a column that is blank on one day and integral on another
must resolve to one type. What is preserved: vendor column names and every value.
What this repo adds: a stable row order (`date`, `symbol`), akshare's empty
strings parsed to nulls, and explicitly pinned dtypes.

The dtypes are pinned (`SC_ARCHIVE_DTYPES`) rather than inferred for a
reproducibility reason, not a tidiness one. Left to polars' `vertical_relaxed`,
one day with a blank `volume` widened the column from `Int64` to `Float64` across
the whole archive, so a polars release that inferred differently would change the
manifest sha256 for an identical vendor payload -- and the manifest could no
longer distinguish a vendor revision from a library bump. With the dtypes pinned,
two rebuilds from the same cache produce byte-identical files (verified:
`34ae0004...95f7e0` twice).

### Sina reports a zero settlement for SC0 on five dates

Found by executing notebook 02 end to end, which is the only reason it surfaced:
the value is in range for a CSV and breaks nothing until something divides by it.

`SC0`'s `settle` is **0.0 on 2018-03-26, 2019-04-30, 2021-12-30, 2023-08-28 and
2024-09-25**. These are missing values wearing a zero, not prices: each of those
days carries a normal open, high, low and close and between 40,656 and 243,080
lots of volume, so a zero settlement is impossible.

**This is a vendor defect in `SC0` only, and `SC0` is not a system series.** The
per-contract exchange archive that the thesis actually uses for cointegration,
VECM and TAR has **zero non-positive values across all 41,135 contract-days**, so
the front-line series never had this defect and no result changes.

It is fixed rather than worked around, because two things could have been
silently wrong:

- The SC0-vs-nearest comparison divided by it, returning `mean = inf` and
  `std = NaN`. Patching that one notebook cell would have left the defect live
  everywhere else.
- `spot_check_sc` compares `SC0`'s settlement to the exchange's. Had any of its
  ten sampled dates been one of these five, `settle_matches` would have read
  `False` and **D-009's contract-identity result would have looked like a 9/10
  failure**. It did not happen only because the sample and the bad dates do not
  overlap -- and `_stable_sample` re-draws as the history grows, so that is luck,
  not a guarantee.

The zeros are therefore nulled in `_normalise_sc`, at the same seam that fixes
Sina's headers and dates, for the same reason the project's stack rules require FRED's
holidays parsed as nulls rather than zero-filled: a zero that reaches a consumer
is silently wrong, a null is either handled or raises. The archived raw file still
contains Sina's `0.0` untouched (section 6 rule 6). All five price columns are
guarded, not just `settle`, so a future vendor change surfaces as a null. And
`spot_check_sc` now reports `None` rather than `False` when either side is
missing, since the comparison is impossible, not failed.

### Two further defects fixed after code review

- **A 303-row T2 rendered as roughly 40 rows.** Typst's `figure` is a
  non-breakable block, so the appendix table was truncated at the page edge with
  no warning and **every SC row -- this issue's entire deliverable -- was absent
  from the PDF**. Verified by compiling with a 40-row and a 303-row T02: both gave
  exactly 45 pages. Fixed with `show figure: set block(breakable: true)` in
  `template.typ` and `table.header(repeat: true)`; the same two now give 47 and 53
  pages. This was invisible to every other check in the repo, since the build
  succeeded and the CSV was correct.
- **Staleness was measured against today, not against the cutoff.** Every series
  is requested only up to `config.CUTOFF`, so once the cutoff is past, a "days
  old" check grows without bound and would have hard-failed every futures and FRED
  download from **2026-10-11**, seven days after this entry, for data that is
  complete. Replaced by `_check_reaches_cutoff`, which asks the question that
  actually matters: did the vendor supply everything up TO the cutoff.

### Calendar divergence from the replication target (checked against paper 1)

FFR's Shanghai series is Datastream `SICC.01`, and Datastream pads non-trading
days onto a weekday calendar. Over FFR's own window, 2018-03-26 to 2023-06-30,
FFR reports **1,373 daily and 273 weekly** observations (paper summary 1, data
section). The series built here, on the exchange calendar that the project's data rule 3 requires, has **1,278 trading days** -- 95 fewer, 6.9% -- at roughly 243
trading days a year against Datastream's 261.

The weekly frequency is affected too, which matters because the pre-registered
Gate 2 replication is weekly. SC trades in **269 distinct ISO weeks** of a
possible **275** in that window. The **six** missing weeks are whole-week INE
closures, identified rather than assumed: Chinese New Year in 2019 (W06), 2020
(W05), 2022 (W05) and 2023 (W04), and the National Day holiday in 2018 (W40) and
2022 (W40). No forward-fill cap can recover them from SC's own data, so the
replication runs on a shorter weekly panel than the published one **by
construction**. Recorded now rather than discovered at the gate; see
`limitations.md`. Nothing is padded, since that would breach a pre-registered
rule.

### Rationale

- Reading the switch off the listing rather than from a rule removes the entire
  class of error `src.rolls` has to live with for Brent and WTI (no Chinese holiday
  table, no termination-rule reconstruction), and the SC1810 case shows the rule
  would have been wrong in practice, not just in principle.
- Caching per day under `data/interim/` makes the ~35-minute fetch resumable.
  `get_futures_daily` has no batching -- confirmed live at roughly one second per
  trading day regardless of the range requested -- so a failure at minute 20 must
  not restart it. Measured cost this run: 2,068 requests, zero retries.

### Cost

- The front-line series contains **97 unadjusted splices with a median absolute
  size of 2.38%**, and the front-line contract traded **under 100 lots on 241 days
  (11.7%), 39 of them zero**. Both are properties of the object FFR itself used,
  not defects of this construction, but they are real measurement error in the
  levels and are therefore the first suspect if the Gate 2 replication misses its
  alpha_SC target. Recorded in `docs/logs/limitations.md`.
- On **156 days (7.5%) the nearest listed delivery is more than one month out**,
  concentrated in SC's first year, so "front month" is not literally the next
  calendar month throughout the sample.
- `SICC.01` itself cannot be compared against this build: there is no Datastream
  access, so the check proposed in `ffr_replication.md` section 7 point 3 stays
  undone and the construction is verified against the exchange's own listing only.
- `build_all_roll_tables` now requires the SC archive, so T2 cannot be regenerated
  from a clone that has not run `uv run -m src.download --sc-contracts`.

---

## D-014 T2 is built from one coherent snapshot; the SC cache can be refreshed

2026-10-05

### Decision

Both items are the workflow hazards code review raised against PR #28 and that
`docs/logs/errata.md` §2 recorded as deferred. Neither
was a defect in the shipped T2 -- that table was single-vintage -- so both are
guards against a mistake that had not happened yet.

- **A stage resolves ONE download date for every series it needs, not one per
  series** (`src/snapshot.py`). `resolve()` returns the newest date carrying
  every requested series id, and names any series whose newest file is being
  deliberately skipped so the choice is visible. `src.rolls` now resolves
  `BZ=F`, `CL=F` and `SC_ALL` together and loads all three from that one date.
- **Mixed vintages were the DEFAULT, not an edge case.** `src.download`
  refreshes the six ordinary series in under a minute, while the SC contract
  archive is opt-in and costs about 35 minutes. So the normal rhythm leaves
  `BZ=F` newer than `SC_ALL`, and the previous per-series resolution would have
  built T2 from two different days with nothing printed.
- **It warns rather than failing.** A hard failure would break every ordinary
  six-series refresh until someone spent 35 minutes on the archive, which is
  hostile for a guard against a hypothetical. Ignoring the fresher files is the
  reproducible choice -- the configuration rule requires an output to be rebuildable from
  one raw folder -- and the ignored series are reported on stdout.
- **`uv run -m src.download --refresh-sc-cache`** re-fetches every SC trading
  day even when cached. The resume cache keys on the trading date alone, so a
  day already present was never re-requested: an INE revision to a historical
  settlement would have survived every rerun, and because the manifest sha256
  is taken over the concatenated cache it could not distinguish "vendor
  unchanged" from "cache stale". This closes the qualification D-013 recorded
  against its own claim that the hash is a function of vendor content alone.
- **Manifest reading is consolidated.** It had drifted into three
  implementations (`src.download._read_manifest`, and a `_latest_download_date`
  in each of `src.rolls` and `src.sc_series`); `src/snapshot.py` is now the one
  place, and it reads the manifest only, never the network, so offline stages
  can use it.

### Rationale

- The previous per-series resolution was not careless: D-011's Errata added it
  deliberately, because `src.download` is idempotent and a partial failure can
  legitimately leave `BZ=F` and `CL=F` on different dates. That reasoning is
  still sound for two series fetched by the same command on the same run; it
  stops being sound once a series is fetched by a *different*, much slower,
  opt-in command. The fix keeps the original concern (never look for a file
  under a date that series was not written for) while adding coherence.

### Cost

- T2 can now be built from data that is not the newest available, by design.
  Mitigated by printing the snapshot date on every run and naming what is
  skipped, but anyone reading a stage's output must read that line rather than
  assume "latest".
- `--refresh-sc-cache` costs the full ~35 minutes; there is no partial refresh
  for a single suspect day. Deliberate -- a date-range refresh is more surface
  than the problem warrants, and after G1 the raw snapshot is frozen anyway
  (§6 rule 7), so this should be needed rarely if ever.
- No output changed: T2 regenerates byte-identically at 303 rows, and
  `numbers.json` is unchanged.

---

## D-015 SC converted to USD with an as-of join, capped in business days (THS-20)

2026-10-05

### Decision

- **Both currencies are written, neither is privileged**:
  `data/processed/sc_cny.parquet` and `data/processed/sc_usd.parquet`, 2,068
  rows each, built by `src/currency.py` from the front-line series THS-19
  constructed. The project's data rule 5 and proposal §7 point 5 require every
  Stage A-D test in both, because converting embeds a second I(1) process
  (CNY/USD) in the SC leg.
- **Direction: `settle / fx`.** `DEXCHUS` is yuan per dollar. Verified against a
  known pair rather than inferred from the series name: the nearest contract
  (SC2610) settled **695.7** on 2026-09-30 with DEXCHUS 6.7110, giving
  **103.67 USD/bbl** against Brent's **103.53** the same day. Multiplying gives
  4,669, which is not a crude price. *(Corrected after code review of PR #32:
  this entry first quoted 696.1, which is `SC0`'s main-contract settlement that
  day, so it cited the one series D-009 established this thesis does not use.
  The direction was right; the evidence came from the wrong object. The shipped
  value in `sc_usd.parquet` is 103.6656.)*
- **An as-of join, not a left join plus forward fill.** This is the
  non-obvious part. FX prints on US business days, SC trades on the Shanghai
  calendar, and the two disagree on **88 of 2,068 days**. A left join keyed on
  SC's own dates silently DISCARDS every FX observation falling on a day SC did
  not trade, and a forward fill afterwards then carries a staler rate than the
  data supports. The concrete case: INE was shut Friday **2026-09-25** for the
  Mid-Autumn Festival, so a left join loses that day's 6.7110 and the cutoff
  inherits the 24th's 6.7128. `join_asof(strategy="backward")` reaches the 25th.
  Caught by inspecting the joined tail, not by reasoning about it.
- **The staleness cap counts BUSINESS days, not calendar days**, and this was
  the author's decision, because §6 rule 3's "at most `FILL_CAP`
  days" does not say which. Evidence: on a business-day count
  **no row of 2,068 exceeds the cap** (maximum lag 3, reached once); on a
  calendar count **three rows exceed it, two of them the cutoff and the day
  before**. A calendar count conflates an ordinary weekend with genuinely stale
  data, since FX does not print on a Saturday. Each row records its own
  `fx_date` and `fx_lag_business_days`, so the carry is auditable per
  observation rather than asserted in aggregate.
- **Beyond the cap the rate and the dollar price are null**, never bridged
  (§6 rule 3, "preserve nulls"). No row hits this today.

### Result

**1,980 of 2,068 days (95.7%) have a same-day rate**; 88 carry one. Maximum
carried staleness is 3 business days, at the cutoff, which takes the
25 September rate because FRED had not published 28-30 September when the
2026-10-04 snapshot was taken. Zero days lack a usable rate.

### Two defects found by code review of PR #32, fixed before merge

- **A nulled rate was counted as a carried one.** `fx_lag_business_days` stays
  populated on rows whose rate the cap nulled, so the reported "carried" count
  included them and the reported maximum staleness could come from a rate no
  shipped price uses. Both figures reach `numbers.json` and are quoted in
  Chapter 3, which states that the non-same-day days "take the most recent rate
  on or before them" -- false for a nulled row. Unreachable while the cap never
  binds, which is today, but the cutoff sits exactly at the cap, so one more day
  of FRED lag would have put a wrong number in the manuscript. Now computed over
  usable rows only (`fx_coverage`), with the all-null case guarded, and both
  cases pinned by tests.
- **The snapshot resolution was not reported.** `build()` took only the date
  from `snapshot.resolve` and discarded `ignored`, which D-014 defines as how a
  caller states it is deliberately not using the newest file available. This
  stage could therefore have built from a stale vintage silently -- the exact
  failure D-014 was written one day earlier to prevent. It now prints
  `snapshot.describe`, as `src.rolls` does.

### Cost

- The cutoff sits **exactly at the cap**, with no margin. If FRED's publication
  lag grows before the raw freeze, the cutoff row loses its dollar price rather
  than silently taking a staler rate. A re-pull once FRED catches up removes the
  exposure; worth checking before Gate 2.
- `DEXCHUS` is a New York noon rate and INE closes hours earlier, so every
  converted price pairs a Shanghai settlement with a later exchange rate. Not
  fixable from free data; recorded in `limitations.md` and the reason the CNY
  series is kept.
- The business-day count uses a plain weekday calendar with no holiday table,
  so around a US holiday it can understate staleness by a day. Same
  simplification, and same justification, as `src.rolls`' expiry arithmetic.

---

## D-016 Four panels, not two: ours and FFR's are different objects (THS-21)

2026-10-05

### Decision

`src/panels.py` writes four files to `data/processed/`, because the thesis has
two incompatible jobs and one panel cannot serve both. This implements the
two-panel split D-007 left open, and all three choices below were put to the
user with the evidence, since each touches a pre-registered data convention.

- **Ours.** `panel_daily` (2,068 rows) takes the Shanghai calendar as the
  reference, per the project's data rule 3; `panel_weekly` (404 rows) is its
  Monday-anchored weekly. **All 2,068 rows carry all four prices.**
- **Theirs.** `panel_ffr_daily` (**1,373** rows) and `panel_ffr_weekly`
  (**273** rows) reproduce the replication target's own construction, which the
  paper does not describe.

### The FFR pair reproduces the published counts exactly

This is the result worth recording, because it validates the window, the
padding and the drop **together** rather than one at a time: 1,373 daily and
273 weekly are FFR v3's own published figures, and the panel hits both.

Three facts reconstructed in `docs/research/2026-09-27/ffr_replication.md`,
none of them stated in the paper, are required to get there:

1. **No calendar alignment at all.** 261 daily observations in FFR's test
   window is exactly the Monday-to-Friday count, while ICE traded roughly 253
   days and INE far fewer, so non-trading weekdays are present with carried
   values. `build_ffr_daily` therefore pads every weekday with an unbounded
   carry-forward -- the vendor's behaviour, deliberately *not* `FILL_CAP`.
2. **Weekly means Monday.** Six values decoded from FFR's Figure 1 are
   cent-exact against `BZ=F`/`CL=F` Mondays, and its test window holds 52
   Mondays (the paper says 52) against 53 Fridays. **THS-21's own issue text
   says "Friday close" and is wrong**; the author confirmed following the
   evidence instead.
3. **2020-04-20 is silently dropped**, which is what takes 1,374 daily to 1,373
   and 274 weekly to 273. That day is itself a Monday, so one removal fixes
   both counts.

**A new constant was needed, and the counts are how it was found.** The first
run produced 1,374 and 274 -- FFR *v1*'s numbers -- because it started from
`config.START`. FFR v3's effective start is **2018-03-27**: its revision
silently dropped 2018-03-26, SC's launch day, while p. 13 still prints
t0 = 03/26/2018. Added as `config.FFR_START` rather than hard-coded (§5).

### 2020-04-20 is kept in ours and dropped only in theirs

The author's call. WTI settled at **-$37.63** that day. Removing it is necessary
to match FFR, but deleting a real settlement from our own analysis is not
something a pre-registered rule asks for, and it is the single most informative
day in the sample about WTI stress. `core_lib.jumps`' sign-safe returns already
survive a negative price. A levels VECM may not, which is a Gate 3 matter to
report rather than a reason to edit the data now.

### How §6 rule 3's two clauses were reconciled

Rule 3 says "forward-fill at most `FILL_CAP` days" and also "Never forward-fill
across calendars", and the two pull against each other here: any value placed
on an SC trading day that Brent did not trade is in some sense cross-calendar.
The reading taken, and it is a judgement worth flagging rather than burying:
the prohibition forbids inferring one series from **another series'** calendar
or values; carrying a series forward from its **own** earlier observation, for
at most `FILL_CAP` reference days, is the bounded fill the same rule permits.

Every carried value is marked in a `<series>_filled` column, so the choice is
auditable per observation and can be excluded wholesale. Measured: **Brent
carried on 69 days and WTI on 70**, of 2,068. Past the cap the value stays
null and is *not* marked filled; a `complete` column flags rows with all four
prices present.

### The FFR pair is a deliberate exception to §6 rule 3, in full

Stated plainly because the reconciliation above covers `panel_daily` only.
`build_ffr_daily` breaks **all four** of rule 3's clauses: it is not on the
Shanghai calendar, it does not preserve nulls, it exceeds `FILL_CAP`, and its
carry is cross-calendar by construction. That is the point -- it reproduces an
external paper's panel, not this thesis's data -- but it is an exception and is
named as one here rather than left for a reader to infer.

Two consequences follow. The FFR pair carries **no `*_filled` flags**, so its
stale values are unmarked and cannot be excluded the way ours can; and it must
**never feed Chapters 4-6**. Only Gate 2 reads it.
**Excepted by D-033 (2026-10-13):** the replication-window rows of T6 read the
weekly pair, to show that its series are I(1); every count keeps them apart
from the thesis's own panels. This paragraph is left in place, with this note,
rather than rewritten.
**Excepted by D-034 (2026-10-16):** the lag-order and rank tables T7 and T8 read
the weekly pair as well, because Gate 2 estimates on it; they are reported apart
from the thesis's own panels, which they do not touch.
**Excepted by D-035 (2026-10-17):** the error-correction table T9 reads the weekly
pair as well, for the same reason, and is reported apart from the thesis's own
panels in the same way.
**Excepted by D-036 (2026-10-18):** the alpha reconciliation T10 reads all four panels,
ours and the replication pair, as the arms of one comparison, each row naming its
arm. It shows that the day FFR drops and ours keeps decides one cell (D-036); it
changes neither panel.

### Cost

- **`panel_weekly` holds 404 of the 445 Mondays** in its span. The other 41
  were not SC trading days, and no observation is invented for them -- padding
  belongs in the FFR pair. Any weekly estimate on our panel therefore runs on
  404 points, not 445.

  The cause is **Chinese public holidays generally, not two of them.** An
  earlier version of this entry said "mostly Chinese New Year and National
  Day"; classified from the data that is **20 of 41, 49%** -- 12 in the Spring
  Festival window and 8 at National Day -- with the remaining 21 spread across
  April, May, June, September and December (Qingming, Labour Day, Dragon Boat,
  Mid-Autumn, New Year). The claim was inferred from the pattern rather than
  checked, and is corrected here.

  One of the 41 is **not** obviously a holiday: Monday **2019-04-22**, where the
  SC archive runs 2019-04-19 then 2019-04-23. That may be an archive gap rather
  than an exchange closure and is listed in
  `docs/logs/errata.md` for checking; it does not
  affect any count above.
- Four panels mean four chances to read the wrong one. The names carry the
  distinction and `main()` prints every row count, but a later stage must
  choose deliberately: ours for Chapters 4-6, theirs for Gate 2 only (excepted by
  D-033 to D-036, above).
- The weekly "OHLC" is the high and low of each ISO week's **daily closes**,
  not intraday range. No intraday data exists for the SC front-line series, so
  a true OHLC is not available; a weekly open would merely restate the Monday
  value.

### Errata (2026-10-05, code review of PR #33)

- **Weekly ranges were grouped by calendar year, not ISO year.** `dt.week()`
  returns the ISO week while `dt.year()` returns the calendar year, and the two
  disagree across New Year: 2025-12-29 has `dt.year()` 2025 and `dt.week()` 1,
  so that Monday's range was computed together with early January **2025**. The
  shipped `brent_high` for that week was **76.51**, a January 2025 price,
  against a true **61.94**. Fixed with `dt.iso_year()`; a test now pins the
  boundary. Only the `*_high`/`*_low` columns were affected -- the Monday level
  used for estimation and every row count were correct, which is why neither the
  counts nor the FFR reconciliation revealed it.
- **`config.FFR_TEST_START` and `config.WTI_NEGATIVE_SETTLEMENT` added.** The
  negative-settlement date was a hard-coded `dt.date(2020, 4, 20)` in
  `src/panels.py`, which §5 forbids outside `config.py` and which sat badly
  beside this entry's own claim to have added `FFR_START` rather than
  hard-coding. The test-window start lets `ffr_test_window_weekdays()` compute
  the 52-Mondays-against-53-Fridays arithmetic that Chapter 3 quotes, so the
  manuscript carries no typed scalar (§9). Both counts were verified against the
  forensic note after the change: 52 and 53.

## D-017 — One-command rebuild, and why `download` is not a stage (THS-24, 2026-10-05)

**Decision.** `src/run_all.py` dispatches the pipeline stages from an ordered
`STAGES` map (`sc_series`, `rolls`, `currency`, `panels`), with `--stage` for a
single stage and `--list` to show what is registered. Later stages join the map
as the issues that need them create their modules; nothing is stubbed out in
advance. `src.download` is deliberately excluded.

**Why.** The design (`ARCHITECTURE.md`) has required a one-command rebuild from the beginning and
the Definition of Done holds every issue to it, but the command did not exist:
the pipeline was four module invocations that had to be remembered in the right
order. The failure this allowed is specific rather than theoretical.
`src.outputs.update_numbers` **merges** keys rather than rewriting the file --
which it must, so that one stage can be rerun -- so a run that skips a stage
does not fail. It leaves that stage's keys at their previous values, or absent,
and `template.typ`'s `#num` renders an absent key as a red `?key` inside the
PDF rather than failing the Typst build. A half rebuild therefore produced a
document that looked finished, and with four separate commands that was the
default outcome, not an accident.

**The guard.** A full run ends by comparing every `#num("key")` the `.typ`
sources quote against the keys `numbers.json` actually carries
(`src.outputs.missing_numbers_keys`) and exits non-zero while any is
unresolved. The expectation is derived from the manuscript by regex rather than
kept as a hand-written list, so a new sentence quoting a new scalar is picked
up without anyone maintaining a second copy. Extra keys are not reported: a
stage may legitimately publish a number the prose has not come to quote yet.
The check runs only after a **full** rebuild -- after a single stage the other
stages' keys are expected to be whatever the last full run left, so checking
there would report the normal case as a failure.

**Why `download` stays out.** It is the one command that needs the network.
Excluding it is what makes a rebuild reproducible from an archived raw vintage:
vendor histories are revised, so folding the download in would make the output
a function of the day the command was run. This also follows the repository map,
which already stated the rule before there was a module to apply it to.

**Order.** The stages are independent in fact -- each resolves its own snapshot
and reads `data/raw/` directly, and none consumes another's output file -- so
the map's order is for a legible log, not for correctness. One visible
consequence: `src.panels` calls `src.currency.build` itself, so the SC currency
parquets are written twice in a full run. The `currency` stage is still
required, because it alone writes the FX coverage keys. The duplication is
noted rather than removed; de-duplicating it would mean either passing frames
between stages (which breaks the property that each stage can be run alone) or
caching, neither of which is worth it at this size.

**Not done: the Urals half of THS-24.** Only the rebuild half was implemented.

> **Corrected 2026-10-07 (THS-24).** This paragraph said the Urals half
> conflicted with the project's out-of-scope list and called it a scope
> conflict for the author to resolve. It is not a scope conflict: the plan's
> priority list puts the *2022 validation case* under MUST (never cut) and the *Urals/ESPO
> chapter* under WON'T, and `PROPOSAL.md` §9 says Urals is used "only in the
> 2022 validation case". The series is in scope. What blocks it is the source,
> which no document had ever named beyond "Russian MoF / SPIMEX" --
> investigated in `docs/research/2026-10-07/urals_data_sources.md`.

### Data refresh, same day

A full refresh on 2026-10-05 returned data **byte-identical to the 2026-10-04
vintage**, sha256 included, for all seven files. The futures series (`BZ=F`,
`CL=F`, `SC0`, `SC_ALL`) already reach the 2026-09-30 cutoff, so there is
nothing further to collect for them at this cutoff. The FRED series lag:
`DCOILBRENTEU`/`DCOILWTICO` end 2026-09-29 and `DEXCHUS` ends 2026-09-25.
Rebuilding every stage from the new snapshot reproduced `numbers.json` and
`T02_roll_dates.csv` bit-for-bit, which is the reproducibility claim above
tested against a second vintage rather than asserted.

`DEXCHUS` is published **weekly**, not daily-with-a-lag, which the vintages
themselves show: the 2026-09-27 pull reached 2026-09-18 and the 2026-10-04 pull
reached 2026-09-25 -- both Sundays, both nine days back, seven days apart. The
consequence for this cutoff is recorded in `limitations.md`.

## D-018 — T1 is generated, and what its coverage column counts (THS-22, 2026-10-05)

**Decision.** `src/data.py` builds T1, the data sources table, from the archived
raw files and the manifest, and registers as the `data` stage, first in
`src.run_all`'s order. The table's measured columns count **non-null
observations, not rows**, and carry a `unit` column.

**Why generated rather than typed.** The detailed plan §11 requires every table
to be produced by code, and three of T1's columns -- first observation, last
observation, count -- are facts about a vintage rather than editorial content.
A typed sources table is correct on the day it is written and wrong after the
next publication lag moves. Generating it also made the lag legible without
anyone deciding to write about it: the three futures series reach the cutoff and
the FRED series visibly do not, which is now a row in a table rather than a
claim in a sentence.

**Why observations and not rows.** FRED returns a row for every calendar weekday
with the value left blank on holidays (as the project's stack rules note). Counting rows would credit
`DEXCHUS` with 2,237 observations where 2,142 prices exist, and -- worse -- would
report a last observation on a date carrying no price, which is exactly the
quantity Chapter 3 uses to explain the exchange rate's lag. A test pins this,
because the two counts differ by only 95 and a regression here would look
plausible.

**Why a `unit` column.** `SC_ALL` is the full per-contract listing, so its
41,135 is contract-days while every other row is days. Without the column the
observation counts invite a comparison that is not meaningful. The one
front-line series built from that listing is this thesis's own construction, not
a vendor series, so it is described in §3.2 rather than given a row here.

**`SC0` is listed but labelled.** It is in the table because it was downloaded
and used -- it is the evidence for D-009, that akshare's main-contract series is
not the nearest -- and its role column says so. Omitting it would hide a series
the project actually read; listing it unlabelled would imply a result rests on
it. Neither is true.

**Stage order.** `data` sits first, which made the `run_all` docstring's claim
that the order is "the order the stages were built in" false -- `data` was
written last. The sentence now says the order is the data flow, which is what it
always meant.

### Incidental: a removed `numbers.json` key is never cleaned

`src.outputs.update_numbers` merges rather than rewrites (D-017), which is what
lets a single stage be rerun. The corollary, found here: a key a stage *stops*
writing survives in the file indefinitely. Four keys published in a first draft
of `src/data.py` and then removed were still present afterwards. Deleting
`numbers.json` and running `src.run_all` in full regenerates it from nothing and
is the cleanup; it is safe precisely because every key now has a stage that
writes it, and the completeness check fails if that stops being true. Worth
knowing before a key is renamed.

### Scope

§3.1 *Sources and Access* and the remainder of §3.2 *Contract Mechanics* are
written, which is THS-22's four pages. §3.2's SC half already existed from
THS-19. The April 2026 Dated Brent premium is carried from this project's own
source note and still owes a primary EIA citation before the final build; a
`#phnote` in the text says so. §3.4 and §3.5 remain placeholders for their own
issues.

### Errata (2026-10-05, code review of PR #36)

- **The roll-gap asymmetry was asserted, not tested.** The first draft of §3.2
  reported that #79 of 97 SC roll gaps are positive and called that "a
  one-directional artefact", concluding that FFR's cancellation premise
  "therefore does not hold". Eighteen gaps are not positive, so
  "one-directional" overstated an 81% majority, and the pre-registration requires a standard
  error, interval or critical value beside every reported number -- a bare
  proportion carrying a "therefore" has none. This is the same failure as D-016's
  errata, where "mostly Chinese New Year and National Day" described 20 of 41.
  `src.rolls._sign_test_label` now publishes a two-sided binomial sign test of
  the null that a gap falls either way with equal probability; it rejects at
  p = 2.7e-10, so the conclusion survives, but the manuscript now reports the
  test rather than an adjective. The wording also changed from "does not hold"
  to "unsupported for the SC leg", which is what the evidence licenses: the
  premise is untested in the source, not disproved in general.
  The p-value is published as the LABEL `"< 0.001"` rather than as a float,
  because `template.typ`'s `#num` rounds floats to three decimals and would
  render 2.7e-10 as `0` -- a decisive rejection displayed as a missing number.
- **`THIN_VOLUME_LOTS` was typed into the manuscript as "a hundred lots".** The
  cutoff is defined in `src/sc_series.py`, and the prose quoted the count it
  produces through `#num` while spelling the threshold itself in words. Moving
  the constant would have left the two silently disagreeing, which is what §9
  forbids. Published as `sc_thin_volume_lots` and quoted.
- **`src/data.py`'s module docstring described the FRED lag backwards.** It said
  "the FRED rows stop at the cutoff while their last real value does not". The
  opposite is true: the blanks are interior holidays and each file simply ends
  early, so the last row and the last real value coincide. Corrected.
- **§3.1 called `DEXCHUS` a weekly series.** It is a daily series released in
  weekly batches, which is also what T1's own `business days` unit says; the
  prose contradicted the table it was introducing. Reworded. The same paragraph
  said Brent and WTI extend earlier than the sample start, when every series
  except SC does.
- Removed the now-unused `phtab` import from `ch3.typ` and inlined a single-use
  helper in `src/data.py`.

## D-019 — The missing-data audit, and a holiday table at last (THS-23, 2026-10-06)

**Decision.** `src/missing.py` builds T3 by comparing each venue's traded days
against the calendar weekdays of the sample window, and attributes every gap
using the `holidays` package (Chinese, US and UK public holidays). It registers
as the `missing` stage. `src/freeze.py` archives one raw vintage
reproducibly and records its sha256 in the manifest; it is a command, not a
stage.

**The reference calendar.** A gap is a Monday-to-Friday day in the window on
which a venue did not trade. Some reference had to be named: each exchange
keeps its own calendar, so "missing" is undefined until one is chosen, and the
weekday universe is the only choice that treats the three series symmetrically.
Weekends are excluded because no venue here trades them; including them would
report 888 phantom gaps and bury the real ones. Against that reference:
2,223 weekdays, SC closed on 155, Brent on 79, WTI on 80.

**A dependency was added, deliberately.** `uv add holidays`. Four modules
already recorded the same limitation -- that this repo had no holiday calendar
-- and an audit whose `why` column read "unknown" on every row would not be an
audit. The alternative, hand-coding roughly 200 dates across three countries
and eight and a half years, would be unverifiable against any source and is
exactly the sort of typed table that goes stale. Attribution turns out to be
near-complete: 153 of 155 SC gaps and 78 of 79 for each Atlantic series.

**Public holidays are not exchange holidays**, which the residuals show, so
three classifications sit outside the national calendars rather than being
forced into them:

- *Substituted days off.* China moves working weekends around a holiday block,
  and `holidays` names each substituted day after the working day it replaced.
  Taken literally this produced about forty one-day rows -- "Day off
  (substituted from 02/04/2024)" -- and T3 came to 102 rows in which the
  festivals themselves were invisible. Each is now resolved to **the festival
  accounting for most of its closure run**, which brings T3 to 31 rows that can
  be read. A run is followed outward from the day, stepping over weekends
  because no venue trades then, rather than searching a fixed window: China
  places substituted days at the edges of a block, so they are often further
  from the block's own entries than a different festival sitting in its middle.
  Adjacency, for a day the calendar does not name at all, is measured in
  CALENDAR days rather than weekdays: INE's extra closure on Friday 2024-02-09
  precedes a block beginning Saturday the 10th, and a weekday step would have
  jumped the weekend and missed the connection.
- *Exchange extensions.* A closure on a weekday adjacent to a holiday block but
  not in any calendar. One occurred, before the 2024 Spring Festival.
- *Unexplained.* Three venue-closures on two days. Both Atlantic venues closed
  on 2018-12-05 while SC traded, which has the signature of a one-off closure
  of the US exchanges; SC alone closed on 2019-04-22 with no Chinese holiday
  within a week, which is as consistent with a hole in the vendor's history as
  with a real closure. Price data cannot separate those, so neither is
  reclassified on a guess and both are named in the prose with a note to confirm
  them before the final build.

**The audit checks the panel, not just describes it.** An Atlantic gap becomes a
carried value only when SC traded that day, because the panel is on the Shanghai
calendar. Each Atlantic series' gaps, less the 10 weekdays on which no venue
traded, therefore predicts its `*_filled` count exactly: 79 - 10 = 69 for Brent
and 80 - 10 = 70 for WTI, which is what `src.panels` independently reports. Two
code paths over the same raw files agreeing is a real consistency check, and it
is published as scalars so a future change that breaks it is visible.

**The freeze is reproducible, and guarded.** Entries are written sorted with a
fixed timestamp and compression level, so re-freezing an unchanged vintage gives
a byte-identical zip and therefore the same digest. `zipfile`'s defaults embed
each file's modification time, which would change the hash on every run and
destroy the one thing the digest exists for -- proving later that the data behind
a published number has not moved. Same reasoning as `SC_ARCHIVE_DTYPES` in
D-013. Two guards refuse a vintage that is not worth freezing: the three system
variables must reach `config.CUTOFF`, and the exchange rate must be fresh enough
that the cutoff's own dollar price is inside `config.FILL_CAP`. The second
fired on the 2026-10-05 vintage exactly as intended, so nothing was frozen.

**Not uploaded.** `src/freeze.py` writes to a gitignored `data/frozen/` and
prints what to do with the file. §6 rule 7 asks for the snapshot to be stored
outside git; moving it there is the author's act, not a script's.

### What THS-23 did not close

Requirement 2, the final pull to the cutoff, is satisfied for the three futures
series, which all reach 2026-09-30. It is NOT satisfied for `DEXCHUS`, which
still ends 2026-09-25. An attempt on 2026-10-06 local time fetched nothing for
two compounding reasons, both worth recording:

1. FRED's weekly H.10 release had not yet happened (it was still 17:02 UTC on
   2026-10-05, with the release due about 20:15 UTC).
2. `src.download` keys its vintage folder on the **UTC** date and skips a series
   already downloaded for that date. The author's clock is UTC+7, so between
   midnight and 07:00 local the "current" vintage is still yesterday's UTC date
   and a re-pull is skipped rather than attempted. A pull after 07:00 local
   crosses into a new UTC day and fetches normally, so no code change was made;
   the behaviour is noted in `limitations.md` so the timing is not rediscovered.

The freeze therefore waits for that pull, which is the sequencing the author
chose when this issue started.

### Errata (2026-10-06, code review of PR #37)

- **Golden Week was attributed to the wrong festival.** The first version
  resolved an ambiguous day by taking the NEAREST named festival within four
  calendar days, and resolved a day carrying two names -- `holidays` reports
  2020-10-01 as "Mid-Autumn Festival; National Day" -- by taking the first of
  them, justified by a docstring claim that "the first is the one that closed the
  exchange". Neither rule survives the 2020 and 2025 Golden Weeks, where
  Mid-Autumn falls inside the National Day block and the substituted days sit at
  the block's far end, nearer the lone Mid-Autumn entry than any National Day
  entry. Four SC closures were therefore filed under Mid-Autumn: T3 read
  National Day 35 and Mid-Autumn 16 where the correct split is **40 and 11**.
  This mattered beyond the table, because §3.3 leans on the National Day block
  as one of the two multi-day closures that make a calendar week unobservable,
  and the error understated exactly that. Both cases are now decided by which
  festival accounts for most of the surrounding closure run, which is the
  question the audit actually means; three tests pin the Golden Week cases.
- **The prose claimed the Atlantic gaps were "more numerous" than Shanghai's.**
  They are fewer: 79 and 80 against 155, which the same paragraph quotes two
  sentences earlier. The intended point was that they are shorter, not that
  there are more of them.
- **The prose cited a figure the manuscript never published.** It said the
  carried-value counts "are the counts @sec-panel reports from the panel
  itself", but `src.panels` only printed them to stdout and published no key, so
  a reader could not see the second half of the comparison and nothing enforced
  it. `panel_brent_filled` and `panel_wti_filled` are now published and both
  pairs are quoted, so a future divergence shows up as a sentence contradicting
  itself rather than as a claim nobody can check.
- **`weekdays()` claimed the window holds "2,200 phantom gaps" of weekend.** It
  holds 888 weekend days; 2,223 is the WEEKDAY count, which is what that figure
  had been confused with.
- **Two `src.freeze` docstring claims were imprecise.** It said the command
  "appends to" the manifest, where `_append_manifest` upserts on (series id,
  download date) and a re-run replaces the vintage's row. It said `zipfile`'s
  defaults "embed each file's modification time", where `writestr` in fact
  stamps the time of writing -- the conclusion holds, the mechanism was wrong.
  The reproducibility claim is also now scoped honestly: entry order and
  timestamps are pinned, but the DEFLATE stream comes from the system zlib, so
  the guarantee is per-toolchain. That is not a gap in verifiability, because
  `MANIFEST.csv` already carries a sha256 for every individual raw file and
  content can be checked without reproducing the container. A misleading
  `compresslevel=9` was removed, since `writestr` ignores it when handed a
  prebuilt `ZipInfo`.
- **The unexplained cases were described as "the first" and "the second"**, an
  ordering that depended on a generated list, so a changed vintage would have
  left each description attached to the wrong date. Each is now identified by
  what T3 shows about it instead of by position.

---

## D-020 — The plan files are named for what they are, and ARCHITECTURE.md stops at the code (2026-10-06)

**Decision.** `docs/plan/new_proposal.md` is now `PROPOSAL.md`, and
the detailed plan lost its "new_" prefix in the same way. `ARCHITECTURE.md` covers
the data and the code only; the manuscript that reads its outputs is described
separately. `README.md` describes the project and no longer
carries a status table.

**Why rename.** "new_" dated the files against a superseded set that is not even
committed, so the prefix told a reader nothing and would read as stale from the
first time anyone wondered what the old one was. These two files are the
authority for *what* and *when*, which is worth saying in the filename. The
rename touched 21 files, including the banned-substring check of the issue
tracker's checking script.

**Where it stops.** Two Jira issue descriptions still say `new_proposal.md`
(the Sprint 0 supervisor email and the Chapter 1 outline). Editing them is a
Jira write and needs the author, so the local copies of the Jira records
were left alone deliberately -- changing them alone would have made the
checking script report a mismatch against Jira that is not really there.

**Why the architecture stops at `reports/thesis/tables/`.** A document that
described the pipeline *and* the manuscript had no boundary to defend: chapter
numbers, page targets and gate dates had started to appear in it, all of which
belong to the plan and go stale there. The code's responsibility ends when
`src.outputs` writes a CSV or a `numbers.json` key. What reads those files is a
consumer, and the only rule the architecture imposes across that line is the
one that matters: nothing downstream may compute or retype a number.

**Cost.** The stage-to-chapter mapping -- which methodology stage writes prose
into which chapter -- is no longer anywhere in one place. It lives in
`PROPOSAL.md` §7, which is where it was always authoritative, but a reader who
starts at `ARCHITECTURE.md` will not meet it.

**Also fixed in passing.** D-019's body still said the weekday reference avoids
"some 2,200 phantom gaps" of weekend. The window holds **888** weekend days;
2,223 is the weekday count. The errata list at the foot of D-019 had recorded
the correction, but the body it corrects had been left standing, which is the
opposite of the house rule: correct in place, then say what was wrong. A stray
`#` in front of that figure went with it.

---

## D-021 — Documentation drift is tested, not checklisted (THS-73, 2026-10-06)

**Decision.** `tests/test_repo.py` asserts that the documentation still
describes the repository: markdown links resolve, the repository map names every
module that exists, the registered stages are exactly the ones the command list
and `ARCHITECTURE.md` §10 list, and no local-only folder can enter git. The
Definition of Done gains one line. The issue tracker's checking script reports
paths cited in issue descriptions that resolve to nothing.

**Why a test and not a checklist item.** The checklist already had nine boxes
and the drift happened anyway: `README.md` claimed `uv run -m src.run_all` did
not exist for a week after it was built, and named `core_lib/rolls.py` after
the rename. Adding a tenth box asks the same attention that already failed.
`uv run pytest -q` is in the Definition of Done, is run every time, and fails
loudly, so the checks go there instead of into a new command nobody has a habit
of running.

**What is deliberately not checked.** Not "every path named in prose exists".
That was the obvious design and it is wrong: a trial run flagged **28 paths and
none were real**. A relative path resolves from its own folder;
`core_lib/bai_perron.py` is named before it is written, as the module list
intends; `data/MANIFEST.csv` appears in D-012 precisely because D-012 recorded
the move away from it. A check wrong nine times in ten is muted within a week,
and then the one true positive is lost with it. Markdown links are checked
instead, because `[text](path)` is unambiguous and the current count of broken
ones is zero.

**The ignore check probes a file, not a folder.** `git check-ignore data/frozen`
answers "not ignored" when `data/frozen` does not exist yet, because a pattern
ending in a slash matches only something git can see is a directory. The test
probes `data/frozen/probe.txt`. Writing this down because the first version of
the check reported two false failures and the `.gitignore` was correct both
times.

**Proof the tests are not vacuous.** Each was mutated and watched to fail: an
undocumented module (`src/zzz_probe.py`), a dangling link, an unregistered
stage, a deleted `.gitignore` line, a stale count, one of the five 51s missed
in an edit, and -- after the review below -- a deleted `.gitignore` negation. A
test that passes for the wrong reason reads as coverage, which is worse than no
test, a rule the project had already stated.

The review's sharpest finding is about this paragraph rather than about any one
test: **a mutation pass proves only the assertions it actually perturbed.** One
assertion here was never perturbed, and it was the vacuous one.

**Cost.** The parsers read the repository map by shape: an inventory line is one whose
every token is a module name, and the stage list is the pipe-separated run after
`one stage:`. Reformat either and the test fails on the format rather than on
the facts. That is the price of checking prose written for humans, and it is
visible rather than silent: the assertion names what it could not find.

**Figures in `ARCHITECTURE.md` are checked too.** Writing the tests made the
problem obvious in the file written two commits earlier: "11 modules",
"51 keys", "7 files per vintage", "1 of 8" are all facts stored twice, and
nothing derived them. `test_architecture_figures_match_the_repository` parses
each claim out of the prose and compares it with the filesystem, so there is no
third copy. The figures are collected as a *set*, which means a figure written
in several places must agree with itself -- 51 appears five times, and an edit
that missed one arrives as two values rather than one.

Four counts are checkable only because the authority is a committed file. The
ones drawn from `data/raw/` and `data/processed/` are not, since both are
gitignored and the test rules forbid a test that depends on them; "7 files
per vintage" survives because `src.data.SOURCES` is the real authority for it
rather than the folder. Two sentences were reworded to make every occurrence of
a figure parseable, and "Sixteen of them" was deleted outright: it restated a
count the folder list already gives, and it would drift with the next folder.

**What the report found, and what was done about it.** Seven cited paths did
not resolve. Four were real and are fixed in Jira, with the local copies of the
Jira records updated in the same change so the checking script still matches:

- **ADM-01 and WRT-15** cited `new_proposal.md`. Renamed to `PROPOSAL.md`. The
  artifact is the same file under a new name, so this is a straight swap, and
  WRT-15 is still To Do -- it would have sent Sprint 6 to a path that does not
  exist.
- **DATA-02** cited `data/checks/sc_spotcheck.csv`, a folder D-012 retired
  *after* that issue was done. Its requirement no longer names a destination,
  and the acceptance criterion now says where the check lives
  (`notebooks/01-sc-contract-identity.ipynb`) and why it moved. The requirement
  was deliberately **not** rewritten to claim a notebook was asked for: it was
  not, and an issue description is a record of what was asked.

Three remain, and only one is what it was first called: **GATE-3's
`main_result.md`** is a genuine planned deliverable, due at Gate 3.
**DATA-03's `roll_dates.csv`** and **DATA-07's `missing_audit.csv`** name
artifacts that shipped under the `T##` convention as `T02_roll_dates.csv` and
`T03_missing_data.csv`.

Those last two were a disagreement between the issues and the rules, not an
issue-level mistake: the project's data rule 4 itself said "every roll date goes in
`roll_dates.csv`". **The author resolved it in favour of the `T##` names**, so
rule 4 now names `reports/thesis/tables/T02_roll_dates.csv` -- the file
`src.rolls` actually writes, through the one helper allowed to write it. Three
live references moved with the rule: the Bai-Perron warning in
the methods notes, which cites rule 4 by number and is guidance for a stage
not yet built; the MA-artefact note in the same file, which cites rule 4 the
same way and was missed on the first pass; and the roll-gap limitation in
`limitations.md`, which a reader has to be able to follow at submission. The
live comment in `notebooks/02-roll-detection.ipynb` moved too.

With the rule settled, DATA-03 and DATA-07 followed it, and the two
superseded names were swapped out of the checking script's approved
vocabulary so the checker enforces backticks on the names now in use. That
list turned out to have lost its ordering when `new_proposal.md` was renamed
in place on 2026-10-06; it is sorted again. **The report is now one line
long**, and that line is `main_result.md`, which Gate 3 will create. A report
whose remaining entry is a genuine planned output is one worth reading.

The plan and the older `decision_log.md` entries keep the old names on
purpose. The plan's Sprint 0 file tree is a sketch that is already superseded
in half a dozen ways -- it lists `requirements.txt`, `writing/` and
`data/checks/` -- and a log entry records what was true when it was written.
Correcting a rule is not the same as rewriting a record.

**Also.** The tests' own guide said "107 tests", which was true for as long as it
took to add one. The count is gone rather than updated -- the same move as the
README status table in D-020.

### Errata (2026-10-06, code review of PR #41)

- **`assert not ignored("data/log/MANIFEST.csv")` was vacuous.** `git
  check-ignore` reports any *tracked* file as not ignored whatever the rules
  say, unless `--no-index` is passed, so the assertion held for a reason that
  had nothing to do with `.gitignore`: deleting the `!data/log/MANIFEST.csv`
  negation left the test green. `ignored()` now passes `--no-index`, and that
  mutation fails. The `LOCAL_ONLY` probes were never affected -- they probe
  untracked paths, where the command behaves -- which is precisely why the
  mutation pass missed this one.
- **`unresolved_paths` was blind to the move it exists to catch.** Any citation
  whose *basename* matched a tracked file counted as resolved, so
  `core_lib/rolls.py` and `docs/plan/decision_log.md` -- both moves this
  repository has actually made -- resolved clean. A citation carrying a folder
  must now match that exact path; a bare filename still resolves by name,
  because the house style writes `decision_log.md` without its folder.
- **The `CITED` regex saw about half the repository.** Two to four characters
  of extension and no leading dot meant `.github/pull_request_template.md`,
  `.parquet`, `.jsonl` and `.ipynb` were invisible -- including
  `notebooks/01-sc-contract-identity.ipynb`, which this same change had just
  written into DATA-02. Now `\.?` and two to seven characters. A dotfile with
  no second dot, such as `.gitignore`, is still out of shape and unchecked.
- **The report nobody could read.** `main` truncated terminal output at the
  Problems heading, so the cited-path list existed only inside
  the written report. It now prints everything above the Items table.
- **"Two live references moved with the rule" was three.** The MA-artefact note
  in the methods notes cites §6 rule 4 the same way the Bai-Perron warning
  does and was missed; a live comment in `notebooks/02-roll-detection.ipynb`
  named the old file too. The first grep for this was truncated at 150
  characters per line, and the reference sat past the cut.
- **The figures docstring named the wrong exclusions.** It blamed gitignored
  data for everything unchecked, when "3 tables" is derivable from tracked
  files; that figure is now checked, and the per-stage key counts are named as
  what genuinely needs a run.
- Minor: three tracker JSON files lost their trailing newline to `json.dump`;
  restored.

---

## D-022 — The 2022 validation case drops Urals and lands on a published result (THS-24, 2026-10-07)

**Decision.** The 2022 Russia–Ukraine validation case is no longer run on
Brent–Urals. It runs against Liao & Wang's (2026) own 2022 estimates on free
FRED data instead. The case itself is untouched and remains compulsory. The
Brent–Urals leg is parked in the plan as optional, to be picked up only if
everything else finishes early *and* a usable series has actually been
obtained.

**Why.** Not a change of mind about the method — a data source that does not
exist in usable form. The Russian MoF publishes the monthly average as one
press release per month, Russian-language, with no series view, and returned
HTTP 503 from the build environment; its open-data portal lists no Urals price
dataset. Every machine-readable route found is a paid redistributor (CEIC,
Cbonds) or not citable as a primary source (Statista, commercial APIs). The EU
price-cap notices are official but begin in December 2022, **after** the
24 Feb 2022 event, and a series that starts after the break cannot date the
break. None of the 15 papers in the summary set uses a Urals series with a
named source. Full evidence:
`docs/research/2026-10-07/urals_data_sources.md`.

**Why the replacement is stronger, not weaker.** The case exists "to show the
machinery works when the answer is known, before it is applied to a short 2026
window where it is not" (`PROPOSAL.md` §7 Stage B). Brent–Urals offers a
documented decoupling to rediscover. Liao & Wang analyse the *same event, same
date*, with Brent in the system, on free FRED data, and report every number --
so the replacement offers **published figures to land on**, which is a sharper
test and the same standard Gate 2 already applies to FFR. The route was already
in the proposal as "optional if cheap"; it is now the primary one.

**What it costs.** The Russian grade is the most direct analogue of a
sanctioned-supply shock, and losing it means the validation no longer touches a
physically displaced barrel. Chapter 7 should say so. It also removes the one
place where the thesis would have handled a monthly series, so the monthly
frequency now appears nowhere in the pipeline.

**What it does not cost.** Nothing in Gate 1, and nothing in the headline test.
The out-of-scope Urals/ESPO *chapter* was never affected either way -- see the
correction above, which had confused the two.

**Scope note.** Cutting a pre-registered data source is the author's decision
(`PROPOSAL.md` §10). It was taken by the author
on 7 Oct after the investigation was presented with four options and a
recommendation; this entry records the decision, not a proposal.

---

## D-023 — Gate 1 passed; the cutoff is fixed at 30 September 2026 (THS-25, 2026-10-07)

**Decision.** The data cutoff is **fixed** at `CUTOFF = "2026-09-30"`. It is not
revisited unless the author reopens it: every table, panel and inline number is
regenerated from that one constant, and the sensitivity sweep of Sprint 7 moves
it deliberately rather than by accident. **Gate 1 passes**, three days late.

**Why 30 September.** `PROPOSAL.md` §6.1 proposed it as the last INE trading day
before China's National Day holiday, and asked for that to be confirmed rather
than assumed.

**Confirmed, and the first attempt at confirming it was circular.** The obvious
evidence -- that the raw SC file from the 2026-10-07 pull ends on 2026-09-30 --
proves nothing: `src.download` passes `end_date = config.CUTOFF` to
`futures_main_sina`, so that file ends on the cutoff whatever the exchange did,
and `sc_all_contracts.csv` takes its trading days from the same file. The test
has to ask *past* the cutoff. An uncapped probe,
`futures_main_sina("SC0", start_date="20260920", end_date="20261007")`, returns
2026-09-21, 22, 23, 24, 28, 29 and 30 and **nothing after 30 September** -- and,
incidentally, no 25 September, the Mid-Autumn Festival. INE did not trade 1-7
October. The cutoff sits at a natural break in the treated series rather than
mid-week.

This is the Sina feed rather than an INE calendar notice, so the confirmation is
one step removed from the exchange's own publication. Good enough to fix the
cutoff on; worth replacing with the holiday notice if Chapter 3 ever cites it.

**The post-break window holds 147 daily observations**, 2026-03-02 to
2026-09-30, measured from `panel_daily` rather than taken from
`PROPOSAL.md` §6.5's "~140" estimate.

**The five pass conditions, with evidence** (the plan's Sprint 1 gate block):

| # | Condition | Evidence |
|---|---|---|
| ① | three aligned series, 2018-03-26 → 2026-09-30, daily and weekly | `panel_daily` 2,068 rows, ending on the cutoff; `panel_weekly` 404, ending 2026-09-28 because it samples Mondays and the cutoff is a Wednesday; `sample_start`/`sample_end` published; `system_series_n` = 3 |
| ② | SC spot-check 10/10 | D-009: ten sampled dates matched on close and settlement, against `akshare`'s INE feed rather than the exchange's published reports |
| ③ | roll tables for all three contracts | `T02_roll_dates.csv`: `BZ=F` 103, `CL=F` 103, `SC` 97 contract months |
| ④ | cutoff fixed in `config.py` **and** in the decision log | `config.CUTOFF`; **this entry is the second half**, which was the one thing genuinely outstanding |
| ⑤ | one command rebuilds everything from raw | `uv run -m src.run_all`, six stages, every `#num` key resolving |

Condition ④ is worth naming plainly: four of the five had held since 4 October,
and the gate sat open for three days on a missing log entry. A gate whose
conditions pass but which nobody closed still blocks the work behind it.

**R1 is delivered: the data is frozen.** `uv run -m src.freeze` produced
`raw-2026-10-07.zip`, 0.8 MB, seven files, sha256
`3d4719d255e32880e49591d060efbdc1dc227170676212dbae3260db5d36a8d2`, recorded in
`data/log/MANIFEST.csv`. The archive is gitignored and is **not** uploaded; it is
identified by that hash and `src.freeze` rebuilds a byte-identical zip from an
unchanged vintage, so the hash can be re-verified later.

**The freeze was blocked until today, and the diagnosis is the lesson.**
`src.freeze` had refused every vintage because `DEXCHUS` reached only
2026-09-25, exactly `FILL_CAP` business days short of the cutoff with no margin.
Three pulls (27 Sep, 4 Oct, 5 Oct) failed to fix it and the 5 Oct one returned
byte-identical bytes. The cause was never a stale pull: `DEXCHUS` is daily data
**released in weekly batches** (D-017), so the fix was a pull *timed after a
release*, not merely a later pull. Today's pull reached 2026-09-30.

**Four published numbers moved as a result**, and two sentences of Chapter 3
became false with them:

| Key | Was | Now |
|---|---|---|
| `fx_last_obs` | 2026-09-25 | **2026-09-30** (= `sample_end`) |
| `sc_fx_max_lag_business_days` | 3 (at the cap) | **2** |
| `sc_fx_carried_days` | 88 | 85 |
| `sc_fx_same_day_days` | 1,980 | 1,983 |

§3.1 said the rate's last observation was "several business days short of the
cutoff" while "the two spot series lag by a shorter interval" -- now inverted,
since the rate reaches the cutoff and only the two FRED spot series stop short.
§3.2 said the longest carry "falls on the cutoff itself"; it falls on three
days where a United States market holiday lands inside a week Shanghai trades
through (2018-12-25, 2020-11-27, 2020-12-25), and the cutoff now carries a
same-day rate at lag 0. Both are rewritten. This is the fifth time generated
numbers were right and the prose around them was wrong; the `#num` guard cannot
see it, because the keys resolved perfectly in both versions.

**What it cost.** Nothing in the design. The larger half of the carried-FX
limitation is retired rather than carried to submission, which is a limitation
removed rather than accepted. The residual is unchanged in kind: 4.1% of dollar
SC prices still use a carried rate, bounded at two business days.

**What is still owed.** The `g1-data` tag is not created here: it should point at
the merge commit on `main`, not at a branch head.

---

## D-024 — The figure path, and three conventions T4 and F1-F3 fix (THS-26, 2026-10-07)

**Decision.** `src/descriptives.py` builds T4 and F1-F3 and registers as the
seventh stage. `src/style.py` owns how every figure looks;
`src.outputs.write_figure` owns where it goes. Three presentation conventions
are fixed here because the rest of the thesis will inherit them.

**Logs, and the one price that has none.** The statistics are of log levels and
log differences. WTI settled at -\$37.63 on
`config.WTI_NEGATIVE_SETTLEMENT`, the only non-positive price in the panel, and
it has no logarithm. That observation is absent from WTI's log statistics, and
so are the two log differences either side of it: three observations out of
1,921, published as `desc_wti_log_excluded` rather than passed over, because a
reader comparing WTI's $n$ against Brent's deserves to be told why they differ.
The price stays in the panel, which is the author's decision (D-016). All three
excluded days fall in the pre-war window, so the post-break statistics are
untouched.

**Spreads in dollars, not log ratios.** F2 plots Brent − SC and Brent − WTI in
\$/bbl. The band of inaction the thesis goes on to estimate is in \$/bbl
(proposal §7 Stage D; Fattouh's \$11.70-13.30 bands), so a reader who has seen
F2 can hold the threshold result against it directly. The log spread is the
right object for the cointegration arithmetic and appears there instead.

**A volatility window that tolerates exactly two gaps.** This one was found by
looking at the figure rather than by a test. `rolling_std` returns null for a
whole window if any value in it is null, so requiring all thirty observations
blanked WTI's volatility for **thirty-one sessions beginning on the most
volatile day in the sample** -- and the hole was invisible, because matplotlib
does not draw a missing segment and the line simply looked steep. The published
peak was about 180% when the truth is about 225%. The window now tolerates two
missing returns, which is exactly the number the negative settlement creates and
no more. `tests/test_descriptives.py` pins it by asserting that all three series
share one warm-up.

**What the outputs show.** Annualised volatility rises sharply across the break
on every leg: from roughly 41, 49 and 36 per cent pre-war for Brent, WTI and
Shanghai, to 67, 69 and 60 after. The
Brent-SC spread widens from about \$0.48 to \$2.69 while Brent-WTI barely moves,
from \$4.66 to \$5.49. Every return series rejects normality; the log levels do
so before the war but mostly not after it. None of this is a test of anything;
it is the shape of the data before the tests run.

**Two decisions deferred, not taken.** Event lines mark only dates `config.py`
already owns -- the closure and the negative settlement. The full chronology is
T5 and belongs to THS-28, and a figure that marked dates the pipeline does not
use would be worse than one marking none. And §3.5's full 1 pp discussion is
WRT-03's (THS-27); what is written here states what the outputs show, so the
figures are not left without a reading.

**Cost.** Two new modules and a seventh stage for three figures and one table,
which is most of the issue's estimate spent on infrastructure the next six
figures will reuse. `src/style.py` fixes a palette (Okabe-Ito) and a geometry
for the whole thesis on the evidence of three figures; a later figure that does
not suit it will have to argue with it rather than quietly diverge.

### Errata (2026-10-07, code review of PR #46)

Five things this entry or its code asserted turned out to be wrong, and one
convention it fixed was never written down.

**The windows were described as separated by three days.** `PREWAR_END` is a
Friday and `BREAK` the Monday after it, so two calendar days lie between them
and both are a weekend. No trading day falls outside both windows, and nothing
was "plotted but not described": the sentence presented a gap that does not
exist in the data as a deliberate exclusion.

**The exclusion that does exist was the opposite of the one claimed.**
`with_logs` differences the whole panel and `table` windows the result
afterwards, so the return dated `BREAK` -- measured from the last pre-war close,
and therefore the closure's own jump -- sat *inside* the post-break sample. T4
showed it plainly: 147 post-break levels and 147 post-break returns, where a
differenced series must hold one fewer. `window()` now drops each window's
opening return, which is what "they are the event, not a regime" was always
meant to mean. Each post-break return row of T4 now holds 146 observations
rather than 147, and the post-break annualised volatilities fall from 67.8, 68.8
and 60.8 per cent to 67.4, 68.6 and 60.4 for Brent, WTI and Shanghai: the
excluded return was a large one, which is the point. Levels, `desc_n_post` and
the spread means are untouched.

**"Normality is rejected almost everywhere" overstated the table beside it.**
Every return row rejects, and so do all four pre-war level rows, but three of
the four post-break level rows do not -- and the post-break sample is the one
this thesis is about. The prose now separates levels from returns instead of
averaging over both.

**The unadjusted-return convention was never stated.** T4 and F3 difference the
unadjusted front-line levels, so every roll contributes a jump. The project's data
rule 4 reserves roll-adjusted returns for the hedge ratios and VaR/ES, so this
is within the rule rather than a breach of it, but it bears on the finding that
Shanghai is the least volatile leg -- SC rolls more often than the Atlantic
legs. It is now in the module docstring, the chapter and `limitations.md`.

**`mark_break` labelled the closure with a typed date** while positioning the
line from `config.BREAK`, so changing the constant would have moved the line and
left the label behind -- the exact failure `mark_event`'s own docstring warns
about. The label is derived from the constant now.

Two documentation counts went stale inside the same change: `ARCHITECTURE.md`
kept a "six stages" heading above a seven-row table, and the module list of
`src/` still listed `descriptives` as planned while the repository map and
`ARCHITECTURE.md` were both updated. `tests/test_repo.py` now checks both. The first escaped
because the existing guard matches `(\d+) stages` and the heading spelled the
number out, which is the second time a check has passed for a reason unrelated
to what it was checking (D-021).


---

## D-025 — How §3.3 cites Di et al., and Chapter 3's page overrun (THS-27, 2026-10-08)

**Decision.** §3.3's forward-fill counter-example states the *mechanism* and
notes that @di2021shanghai is the outlying $alpha$ result, but explicitly defers
the question of cause to @sec-replication. §3.5 closes by saying what the
descriptives imply for the tests that follow. Neither section was trimmed to its
page budget.

**Why the causation is deferred.** PROPOSAL §6.4 instructs that Di et al. be
cited "respectfully, as the reason for this rule", and §4.2 lists the
forward-fill as **one of three** candidate explanations for why their $alpha$
disagrees with FFR's --- the others being frequency (daily against weekly) and
sample (ending 2019 against 2023). All three are separated directly in Sprint 3
through T10. Writing in Chapter 3 that the fill explains their result would
pre-empt a test this thesis has committed to running, and would do it in the
chapter least able to support the claim. The chapter therefore argues only that
the fill has mechanical consequences for returns, serial correlation, dispersion
and unit-root inference, which is enough to justify the panel rule without
needing the stronger claim. Di et al. also supply Chapter 6's hedging
benchmarks, so the respectful framing is not merely a courtesy.

**"States neither", not "unbounded".** The placeholder this issue replaced
called their fill "unbounded". Absence of a stated cap is not evidence of an
unbounded one, so the prose reports what the paper does and does not say rather
than inferring a mechanism. PR #49's review checked this against the paper
itself rather than the summary alone: its only missing-data passage reads "the
observations of the previous trading days are used to replace missing
observations to ensure consistent and continuous data", and neither a cap nor a
flag appears anywhere in the text. The sentence hedges both the same way, which
an earlier draft did not --- it qualified the cap and asserted the flag flatly,
on identical evidence.

**Chapter 3 is over its page budget, and this issue did not fix it.** The plan's
page budget gives Chapter 3 8 pp, with §3.3 at 1.5 pp and §3.5 at 1 pp. Measured as prose
words at roughly 450 a page, §3.3 was already near 2.7 pp before this issue and
Chapter 3 near 10.5 pp, excluding §3.4's chronology and the space tables and
figures take. THS-27 added 284 words, about 0.6 pp, closing the two placeholders
it reserved and nothing else.

Trimming was considered and rejected for this issue: the prose over budget is
§3.3's currency and FX material, delivered and reviewed under THS-20 and
THS-21, and condensing reviewed prose is an editorial pass with its own review
rather than part of a writing issue. Flagged here and in `errata.md` §4 so the
Gate 2 draft review sees it as a known overrun rather than discovering it.

**Cost.** Chapter 3 will need a deliberate trim before the full draft at Gate 4,
and the material most likely to go is the FX timing discussion, which is also
the part a reader is least likely to miss. Deferring that decision keeps two
reviewed sections intact now at the price of a harder edit later.

---

## D-026 — The chronology is generated, and six rows of proposal §5 are wrong (THS-28, 2026-10-09)

**Decision.** T5 is written by a registered pipeline stage, `src/chronology.py`,
not maintained by hand. Its rows come from the sources that were actually read,
from this project's own panel for the three price landmarks, and from a
`VERIFY` marker for the four events whose primary record this project does not
hold. `docs/plan/PROPOSAL.md` §5 is **not** the authority for any row.

**Why a stage, when the input is not the archive.** Every other entry in
`run_all.STAGES` rebuilds an output from `data/raw/`. This one's rows are
curated in `src/chronology.py` and checked against `refs.bib` by a test, and it
reads `panel_daily` for three dates. That read makes it, like `descriptives`, a
stage that must follow `panels`; the PR #52 review found the documentation still
said no stage reads another's output, and it was corrected rather than the
stage rewritten. It is registered anyway,
because the alternative is a hand-maintained CSV in
`reports/thesis/tables/` — a generated-only directory — and a table nothing
regenerates cannot be checked against its sources. `ARCHITECTURE.md`
carries the exception so it does not read as a licence for others.

**Why §5 is not the authority.** §5's chronology was written before its sources
had been read against it, and six of its thirteen rows are wrong: a price
crossing dated to a Sunday, an "intraday" high that is neither intraday nor the
peak, a low that is not the low, the US–Iran memorandum dated 17 June where the
EIA says 18 June, a September Brent level wrong by about $5, and the Platts
action described as a suspension of Hormuz-transit nominations when OEF 149 says
the eligible basket was cut from five grades to two. Two of the six are
candidate break dates. `docs/research/2026-10-09/event_chronology.md` sets out
each one against its evidence, and `errata.md` §1 carries them.

This is the ninth time this repository has produced correct numbers and written
something wrong around them, and the first time the wrong thing was in the
*proposal* rather than in a chapter. The generated-stage design is the response:
a date this pipeline can derive is now derived.

**Why three rows are computed rather than cited.** §5 types five prices into its
chronology and four are wrong. The writing rules forbid a number typed into the
manuscript, and a price landmark is exactly the kind of claim a reader cannot
check and no test would catch. The first close above $100, the highest
post-break settlement and the lowest are therefore derived from the panel and
published through `numbers.json`. The level never enters the `event` text: a
number inside a generated table's prose column is still a typed number.

**Why the VERIFY rows are kept rather than dropped.** The IEA *Oil Market
Report* and Platts subscriber notes are not available to this project, which
leaves four events — the IRGC announcement itself among them — without a primary
citation. Dropping them would make the chronology read as though nothing
happened on those dates, which is a worse error than an acknowledged gap. The
marker is the word `refs.bib` already uses for an unresolved bibliographic
question, and THS-32's citation pass owns them.

**What was deliberately left out.** §5 dates a record $35/bbl Dated Brent
premium over ICE futures to mid-April. The project's data rule 1 cites the EIA for
"more than $25/bbl in April 2026"; OEF 149 documents the *Dubai* physical
premium peaking in mid-March, a different series. Nothing read here states $35,
and this project holds no Dated Brent data. The row is omitted rather than
marked VERIFY, because VERIFY means "true but uncited" and this is not known to
be true.

**Cost.** Chapter 3 now runs 16 pages against the 8 in the plan's page budget; it was 14
before this issue. §3.4's table and lead-in are about 2 pages, and THS-29's
discussion is still to come. The overrun was already recorded in D-025 and
`errata.md` §4 and is now roughly double the budget. Trimming is owed before
Gate 4 and is not this issue's to do, but the chronology table is the obvious
candidate: it could lose the three OEF rows that describe benchmark mechanics
rather than events, which belong in §3.3 if they belong anywhere.

**Also.** `pypdf` was added with `uv add --dev`, because neither source PDF
could be read otherwise — there is no poppler on this machine. `refs.bib`'s
header still named the two folders of PDFs by their old names, renamed
on 2026-10-06; both were corrected.

### Errata (2026-10-09, code review of PR #53)

**The page counts above include a blank page.** Chapter 3 spans 16 pages, but
the last of them is a filler page before Chapter 4, which opens on an odd page.
Measured by building `9df689a` and this branch, the chapter is **15 pages of
content now and 13 before this issue**, not 16 and 14. The difference THS-28 made
is 2 pages in either count, so the sentence about the table and lead-in stands.
The overrun against 8 pages, and the trim owed before Gate 4, are unchanged.

**A sentence in `docs/research/2026-10-09/event_chronology.md` was wrong.** It
said the August and September rows have no source at all; T5 has no August row.
The report now says so in place, with the earlier wording noted.

---

## D-027 — What §3.4 argues, and what it declines to (THS-29, 2026-10-09)

**Decision.** §3.4's discussion makes three claims and no more: the closure is
not a single break, the sources disagree by two days on when it began without
affecting the split, and the sample is a window whose last months are weakly
sourced. It quotes no price: the two landmarks it names are dates read from
`numbers.json`.

**The pre-registered split is not touched.** The text says a single split at
`config.BREAK` treats a period of closure, partial reopening, renewed
restriction and reopening as one regime, and that a break test should be
expected to find more than one date. It does not assert how the episode ended
after the EIA's July cut-off, because no held source records that; the EIA does
record flows resuming after the signing, so the text says so on its account. It
then says plainly that the split is
pre-registered and nothing in the section moves it. The chronology's candidate
dates are used to *read* the detected breaks, never to choose them, which is
the cross-check the project's data rule 4 already requires against the roll
table. Choosing break dates from an event list would be choosing them after
seeing the events, which pre-registering the split exists
to prevent.

**The 28 February / 2 March disagreement is shown to be immaterial, not
resolved.** The EIA dates the closure to 28 February; the IRGC announcement
that `config.BREAK` follows is 2 March. 28 February 2026 was a Saturday and the
last pre-war session is 27 February, so on the daily panel the first post-break
session is 2 March under either account. The weekly panel samples
Mondays, so the same holds there, but the text claims it only for the daily
panel, which is what was checked.

**Draft sentences that were wrong, and the order they were caught in.** The
first said the VERIFY rows are the ones describing the months after the sources
end. Only one of the four is: the September row, which neither held source can
close because both end earlier. The other three lack the IEA and Platts records
this project does not hold. All four are unsourced here, and the prose says that
rather than singling September out. The second, caught by the first review of
PR #53, stated flatly that the Strait's status was unresolved at the cutoff,
which no held source records. The fix for that over-corrected, saying no source
records the status after the memorandum; the second review found that false,
because the EIA outlook records flows resuming after the 18 June signing (pages
3 and 5). The text now says the EIA records the resumption and that no held
source records the status after July, and the memorandum is no longer described
as only an agreement to reopen. The post-break evidence is described as the daily
observations and the weekly ones drawn from them, not as 147 days alone.

**Cost.** THS-29's acceptance criterion, Chapter 3 at 8 pages, is not met: the
chapter is 15 pages of content in the draft build (pages 21 to 35, plus a blank
filler page before Chapter 4), and no amount of §3.4 prose changes that. Recorded in `errata.md` section 4 as owed to the trim pass before Gate 4.

---

## D-028 — How Chapter 2 sections 2.1 and 2.2 treat sources not held (THS-30, 2026-10-09)

**Decision.** §2.1 is written from the three papers of the 1991 to 1993 exchange,
read in full. §2.2 describes Sauer (1994), Gülen (1997, 1999), Kleit (2001) and
Liu, Chen and Wan (2013) **from their published abstracts**, claiming nothing the
abstract does not say, with each marked `VERIFY` in `refs.bib` and a `#phnote` in
the text. Gronwald et al. (2024) closes §2.2 as a departure from the
cointegration framework, not a member of it. Both choices were taken.

**Why abstracts rather than silence or waiting.** The issue names the four, none
is in `docs/papers/precedented_papers/`, and PROPOSAL §14 warns that at least one
survey misstates Gülen. Dropping them narrows the scope the author set; waiting
leaves an overdue issue blocked. Each was therefore checked against its IDEAS
abstract and, where a held paper describes it, against that: Fattouh (2010)
reports Gülen and Kleit, and Plante and Strickler (2019) list Weiner, Sauer and
Gülen as work on Adelman's claim, often using cointegration models. The abstracts agree with both, so no
misstatement was found, but an abstract is not the paper and the check against
the original stays with THS-32.

**Four things the plan had wrong, found by reading.**

- *Weiner (1991) does not open with Saudi Light.* It opens from Adelman and the
  policy cases, and Saudi Light is one panel of Tables 1 and 2. §2.1 still leads
  with it, because it is the Gulf grade and the correlations (0.20 between the
  United States and Japan, 0.79 between northern and southern Europe) put the
  thesis's question in the paper's own data, but a `#phnote` says the paper does
  not frame itself that way. The same table reports a probability above one for
  Saudi Light (1.14); §2.1 notes that two Table 2 probabilities exceed one, which
  Weiner does not remark on (he says nearly all lie between zero and one), and
  builds nothing on Table 2.
- *Rodriguez and Williams charge Weiner with defining regionalisation by absent
  trade; his paper says the opposite.* Summary 07 records the charge as though it
  were a finding. The text attributes it to them, and notes that Weiner's p. 97
  says trade flows cannot tell whether markets are unified. His reply does not
  answer it.
- *Liu, Chen and Wan (2013) find against one great pool* for China, with a
  threshold error-correction model and one-directional volatility spillover,
  on the strength of the abstract alone. The plan files it with the integration
  findings.
- *Gronwald et al. do not use cointegration.* They measure departure from a
  random walk by fractional integration, and read converging behaviour after 2006
  as integration. The stub's "cointegration wave runs to Gronwald" was wrong.

**Numbers typed into the prose are published values of cited papers**, each
carrying its citation: Weiner's correlations and counts, Rodriguez and
Williams's sample and transport-cost figures. The writing rules exempt
those. None is a value this pipeline computes. Pages are given where the printed
page could be established; Weiner's reply is cited by its span, pp. 225 to 229,
because its page boundaries were ambiguous in the extracted text. A ratio the
paper does not state (1.15 against 28.90, about 4 per cent) was removed rather
than shown beside the paper's own 6 per cent.

**Revised after the review of PR #54.** Four sentences had made the sources say
more than they do, and the first review of this section had missed them because
each was a number or a page right and a verb wrong: the opening attributed a
question to Weiner that his paper does not pose, with the correction only in a
draft-mode note that vanishes from the final build; price discrimination was
called his "likeliest" reading, where he writes "could be due to"; he was said to
be candid about two probabilities above one that he does not flag; and the
closing paragraph of §2.2 said the papers did not ask how fast prices correct,
which Kleit's and Liu, Chen and Wan's findings contradict. All four were
rewritten. A clause saying Gülen "kept Weiner's definition" was dropped, since no
held source supports it, and the Gülen 1999 title, which Fattouh and IDEAS give
differently, is noted in `refs.bib`.

**Length.** The two sections run about four pages in the draft build against the
five the issue asks for. They were not padded: the shortfall is §2.2, where four
of the five papers are known only from abstracts and a longer account would be
invention. Chapter 2's twelve-page budget is untouched, and §2.6's contribution
statement and the sections that follow can absorb a fuller §2.2 once the four
papers are read.

---

## D-029 — How sections 2.3 to 2.5 treat sources not held, and what the rank and alpha tables contain (THS-31, 2026-10-10)

**Decision.** The same approach D-028 took for THS-30, extended: sources not held
are described at the level of their abstract, claim nothing the abstract does not
say, and carry `VERIFY` in `refs.bib` and a `#phnote` in the text. The author chose
that approach for THS-30 and it is applied here without asking again, because the
situation is identical; it is stated in the PR so it can be reversed.

**The rank and alpha tables are inline, with a citation on every row.** The plan
assigns no T-number to literature tables (T1 to T21 are all analysis outputs),
and the writing rules exempt published values that carry their
citation. A generator stage, as D-026 built for the chronology, would only
re-type numbers from PDFs that are not in the repository. Every rank, sample
and coefficient in them was checked against the paper's own text on 10 October,
not copied from PROPOSAL §4, and the review of PR #55 then found where that
check had stopped short: a lag order that belongs to a different model, and two
observation counts that are dataset sizes. Where a paper is ambiguous the table
now says so.

**What checking changed.**

- *Di et al. have two cointegrating relationships, not one.* The full-sample
  trace test finds two among nine series on a VAR with 4 lags chosen by the
  Lagrange multiplier diagnostic; the "VECM with 4 lags and 1 cointegration
  equation" is a sub-period model. The first draft of the table had r = 1.
- *Fattouh's futures result depends on quality as much as on the contract.*
  Among similar-quality pairs a contract on one side removes the threshold from
  the adjustment: Sahara-Bonny, with none, has \$0.25; WTI-Sahara is linear; WTI-
  Bonny differs only in the constant. For light and heavy crudes one contract is
  not enough, but Fattouh calls that conclusion one that "cannot be generalized":
  WTI-Maya keeps \$11.70, while Sahara-Dubai, with an over-the-counter paper
  contract on one side only (Sahara has none), is linear. With contracts on both
  sides WTI-Brent is linear and WTI-Dubai's threshold effects come from lagged
  differences. Most observations in the reverting regime fall in the last years of
  the sample. A second draft filed Sahara-Dubai under "contracts on both sides",
  and Chapter 3 (merged) said that "when both sides of a pair have liquid futures
  ... no threshold effect appears" and that light-heavy bands are "several dollars
  wide"; both were found by the re-review of PR #55 and corrected. Fattouh
  suggests, with "may", that tradability makes adjustment instantaneous; the text
  keeps the hedge. **An earlier draft said summary 03 had overstated all
  of this and recorded a correction; the summary was right, and the correction was
  wrong.** The draft's search had missed the paper's spelling "concentred", and
  its reading had taken the one-sided WTI-Maya case as the whole of the result.
  Found by the review of PR #55 and checked against the text before the row was
  removed from `errata.md`.
- *Yang and Zhou's finding has a nuance.* INE's error-correction term is
  significant in the full sample and in overnight trading but not at 5 per cent in
  INE daytime trading, when INE returns predict WTI and Brent instead. The table
  carries it.
- *Zanatta's text and table disagree.* The text quotes DF-GLS p-values of 0.0097
  and 0.0191 for Dubai and WTI and concludes that no series rejects a unit root;
  Table 3.2 gives 0.0162 and 0.0237, and all four are below 0.05. §2.5 states
  the numbers and does not characterise them.
- *Galay's record was already in the repository.* `paper_gap_check.md` (THS-16)
  and the reference lists of two held papers give the full title, which ends in
  "weekly crude oil spot prices", the volume, the article number and the DOI. The
  paper is paywalled and not held, so its findings are known only from how Yang
  and Zhou (a cash-price study) and Fanelli et al. (cointegration of Brent, Dubai
  and WTI, which they call futures prices) cite it. The text says so and gives it
  no finding of its own. A first draft said it could not be found.
- *"Five trading calendars" is not in Di et al.* They divide the world market into
  five regions and say trading times vary between markets, so a missing day is
  filled from the previous one. The phrase came from paper summary 05 and had
  spread to Chapter 3 (merged in PR #49), ARCHITECTURE.md and PROPOSAL.md; all now
  say "markets that trade on different days".
- *Table 2.2's observation counts are dataset sizes for two studies.* Fanelli et
  al. and Zanatta split their data into training and test portions and do not
  state unambiguously which enters the rank test, so the table gives the
  frequency only and the caption gives the dataset sizes. Yang and Zhou do not
  report the order of their Johansen test; the VECM(1) of their mean equation is a
  different thing.
- *FFR do not say the relationship cannot change.* They state that the vector is
  constant in standard analysis, cite breaks in it, and model the spread as a
  regime-switching process. An early draft sentence said their design "sets aside
  by construction" the question the closure poses; that contradicted their own
  text and was removed before commit.

**Length.** The three sections run about 1,900 words with two tables, roughly four
and a half pages in the draft build, against the six the issue asks for. They
were not padded. What remains short is §2.4 and §2.5 on the papers known only
from abstracts and on Gregory and Hansen, which could not be read, and a fuller
account waits on THS-32's reading.

---

## D-030 — A Background chapter, and what the 2026-10-10 thesis review set in motion (chore, no issue key)

**Decision.** The thesis gets a separate plain-language **Background chapter as
Chapter 2**, placed between the Introduction and the literature review. The
literature review, data, methodology, results, risk and conclusion chapters
become Chapters 3 to 8. The chapter is **a placeholder for now**: the author
chose to write it later, so it exists as wrapped scaffolding that shows only its
heading in the final build.

**Why a chapter and not a section.** The review found that the thesis uses
cointegration, unit roots, VECM, the adjustment coefficient, thresholds,
structural breaks and futures rolls before it explains any of them, and that the
abbreviation list was empty. The likely examiners are comfortable with equations
but have not met the crude market or econometrics. A section in the Introduction
would take Chapter 1 from 4 to about 7 pages and mix motivation with teaching;
leaving the terms to be defined at first use keeps the literature review read
cold. `docs/GUIDE.md` already holds about 15,000 words of plain-language
material, verified on 2026-10-08, to adapt when the chapter is written.

**What the renumbering touched.** Files `ch2.typ` to `ch7.typ` became `ch3.typ`
to `ch8.typ`; every chapter heading carries a label (`@ch-data`, `@ch-results`
and so on) and the typed "Chapter N" references in the prose were replaced by
those labels, so a later renumbering cannot leave a wrong one behind. The
supplement for a chapter reference is none (the numbering already reads
"Chapter 5"); sections keep "Section". Two template helpers were added, `phs` for
draft-only scaffold text and `longdate` for ISO date keys. The plan's page
budget is not renumbered: it keeps its old chapter labels and will
be read through this entry.

**A rule the placeholder forces.** A section label inside `#phs` vanishes from
the final build, so no other chapter may reference a `@sec-...` label from the
Background chapter until the section is written; the chapter as a whole is
`@ch-background`. The house style says so, and also
that abbreviations are expanded in the chapter that first uses them until this
chapter exists.

**Review findings acted on.** A two-pass review (constructive and adversarial)
of the draft was run on 10 October. In short: broken final-mode sentences and tracker language
were removed from finished chapters, a wrong label on a correct number (the
30-session volatility) was corrected, claims were brought down to what their
sources say, and the Data chapter was trimmed toward its 8-page budget.

**Decisions taken.**

- *Background as its own chapter*, then *deferred*: written
  later, placeholder now.
- *Pre-war alpha*: keep the pre-registered headline (Fanelli et al.'s sample) and
  add a same-pipeline alpha-pre, estimated over 2018 to 27 February 2026, as one
  more reported specification, which the pre-registration's "report every specification" rule
  already allows. Nothing is computed in this pass; the work is owed (errata
  section 3).

**Left open, because they are the author's.**

- *Power.* Liao and Wang's size and power are for parameter-stability tests at
  N = 200; the text no longer claims more than that, but a power figure for the
  headline z-test at the realised sample is not computed and no criterion for
  "inconclusive" has been set.
- *Break admissibility.* With 0.15 trimming, a break in the last 7 per cent of
  the sample cannot be located by a break search, so the closure date cannot be
  "found" by one. How the design uses the search against the pre-specified date
  is not stated in the proposal and was not invented here.
- *"Pre-registered".* Defined in the Introduction as fixed in the research
  proposal before any post-break estimate; the evidence for that wording is recorded
  in `errata.md`.

**Cost.** Chapter 2 adds about six pages to the plan's 58 once written, offset by
the Data chapter's trim from 16 pages toward 10. Jira's issue titles still carry
the old chapter numbers; they are not edited here.

**What the fixes changed, and the second review.** The review's fixes were made
in three parts (Chapter 3, Chapter 4, and the Introduction
with Chapters 5 to 8 and the appendices) and merged. A second review then
went through the merged final-mode text and audited every changed
claim. It found no broken sentence and no wrong computed number, and found the
problems now fixed in the same branch: the Introduction's wording convention was
described as pre-registered, a spot-check was quoted without its size, F3's axis
label disagreed with its caption, Appendix A's roll-date definition did not fit
the assumed-expiry rows, and the split date was stated as the day of closure when
the EIA dates the closure to the preceding Saturday (2 March is the first trading
session after it). Two keys were added to `numbers.json`
(`desc_n_pre_weekly` 375, `desc_n_post_weekly` 29) so that the weekly sample size
is quoted from the pipeline.

**Still the author's.** Chapter 4 is 12 pages against an 8-page plan budget and
about 10 pages aimed for; cutting T05 rows or three figures would reach it. The
$25 Dated Brent premium and four chronology rows still lack a primary source.
Table 3.3's Yang and Zhou row lists three series, but the paper's Johansen test
also names Oman futures; the row should be checked against the paper before the
final build. Break admissibility (above) is now stated as a fact about trimming in
section 3.4 and is still not a design decision.

---

## D-031 — Section 3.6 and the citation pass: what was verified, and what the gap statement claims (THS-32, 2026-10-12)

**Decision.** The last section of the literature review (formerly Chapter 2
section 2.6, now Chapter 3 section 3.6) is written as one page. It states what
the 2026 event literature does, why the integration literature and the available
tests of change leave a gap, and what the thesis tests. Its novelty claim is
limited to what the searches covered; the proposal's wording of "the first formal
test" is not used, because a negative cannot be proved and the proposal itself
says so.

**The proposal's list of 2026 war literature was checked, not copied.**
PROPOSAL section 3 names five works. None was in `refs.bib` or in
`docs/papers/`. Searched on 12 October:

- *Kilian, Plante, Richter and Zhou* is Federal Reserve Bank of Dallas Working
  Paper 2609 (April 2026). The text was retrieved and read for the benchmark it
  models: WTI, with a footnote that Brent stood above WTI before the war.
- *Dauphas, Gautier and Prat* (SSRN 6657583, April 2026) and *Mertzanis*
  (SSRN 6728704, May 2026) were found, but their SSRN pages returned 403, so at
  first both were described from the search listing's abstract summary with
  `VERIFY`. The author then supplied both papers; see below.
- *Rafi, Ali and Hasan* and *Mishra* were not found under the names and topics
  the proposal gives. They are not cited. The proposal's list needs the author's
  titles or links.

**The proposal says Oxford Energy Forum 149 "describes the dislocation but does
not test it".** That was checked by extracting the text of the whole 95-page issue
and searching it: no occurrence of cointegration, error correction, Granger or
regression. The text says the issue is commentary and reports no such analysis.
The phrase "none of them addresses benchmark integration" was weakened to what
the three abstracts and the one full text show.

**Gülen (1997).** The proposal warns that a survey misstates this paper. Its
abstract (IDEAS and Crossref agree) says fifteen crudes, spot and contract prices,
grouped by gravity and sulphur, the 1986 crash handled with Perron's methods, and
a market found unified over 1980 to 1995. Section 3.2 says the same, so no
misattribution was found. This is a check against the abstract: the full text is
paywalled and unread, so the entry keeps `VERIFY`. The 1999 follow-up's title is
"Regionalization in the World Crude Oil Market: Further Evidence" in both
Crossref and IDEAS; Fattouh (2010) lists "Further Results", which disagrees with
both records. The 1999 abstract, as summarised from IDEAS, also says prices are
closer together in tight than in weak market conditions. The text does not use it.
It may matter for a closure that tightened the market, and the abstract should be
read directly before anyone builds on it.

**The citation pass.** Of the 35 `article` entries, 31 have a Crossref record and
were matched by DOI or title; the three Oxford Energy Forum pieces and the IAENG
paper have none. Six `VERIFY` notes were closed because title, volume, issue, start page
and year match (Bai and Perron 1998 and 2003, Engle and Granger 1987, Johansen
1988 and 1991, Bai 1997). Pages were corrected for Sauer (107 to 123) and
Hammoudeh, Ewing and Thompson (79 to 96). DOIs were added for Weiner (1991),
Fattouh (2010), Balke and Fomby (1997) and Bai and Perron. The published version
of Plante and Strickler (Energy Journal 42(2), 1 to 30) is identified, and the held
working paper is still what the text quotes. The Liao, Huang and Lin working
paper has a published article under a different title (Applied Economics Letters
21(4), 2014); it is no longer cited, and the entry says so. `VERIFY` entries fell
from 26 to 22 in this pass, counting the two SSRN papers as added, and to 20 once
those two were read.

**What the pass could not do.** At the time of the pass nine papers described
from abstracts were paywalled and not obtained. Two have since been read in an
earlier version (Balke and Fomby, Caporin et al.), leaving six described from
abstracts (Sauer, Gülen 1997 and 1999, Kleit, Liu, Chen and Wan, Hammoudeh et
al.) and Galay, known only from how others cite it. Their `VERIFY` notes stay,
and so do the caveat sentences in the text. Four rows of the chronology still wait on IEA and
Platts records: iea.org returns 403 to automated requests and Platts is
subscriber-only. The $25 Dated Brent premium has no primary source yet.

**First review of the section, and what it changed.** A fresh pass over the
merged text found three wordings the sources did not carry, and one source
left unread.

- The final sentence said the band answers the objection about how quickly
  prices correct. The band is the gap below which nothing is corrected; speed
  is the adjustment coefficient. It now says the two together address
  "how quickly, and above what gap", which is Section 3.1's own wording.
- The section promised that Chapter 6 separates the sources of "the two
  disagreements", but the plan's task covers the alpha dispute only. It now
  names the adjustment coefficient, and the question for the author is in
  `errata.md` section 2.
- "The event literature takes the relationship as given" generalised from
  five papers found and two not found; it now says "the event studies found".
- The EIA's note on the Brent to WTI spread (peak of $25 a barrel on 31 March,
  $11 average for the month, the highest in over five years, attributed to a
  larger rise in Brent) was seen only as a search snippet. It was read in full:
  descriptive, no test. It is now cited, so the section no longer implies the
  benchmarks went unremarked.
- The VoxEU column "Energy markets under chokepoint stress" returned 403 at
  CEPR and was read through a republished copy. It is about how inventories,
  rerouting and demand cushioned the shock, with IEA and EU gas-storage data;
  WTI and Dubai do not appear, and it analyses no benchmark relationship. It
  cites an underlying "D'Orazio et al. 2026" that could not be located, so
  that one remains unread. The column is not cited.

**Papers looked for afterwards (12 Oct).** (The two SSRN papers and Caporin et
al. below were then supplied by the author; see the next paragraph.) The author
asked whether the missing papers could be found. Two were saved to `docs/papers/precedented_papers/to_read/`
(gitignored): Kilian et al. as 24, from the Dallas Fed, and the 1992 Dallas Fed
working paper of Balke and Fomby as 23, an OCR scan whose abstract agrees with
the description in Section 3.3 (a threshold autoregression, mean-reverting
outside a range, with a unit root inside). The working paper is not the
published article, so `VERIFY` stays. Not found as free copies: Gülen (1997,
1999), Sauer, Kleit, Hammoudeh et al., Liu et al. and Galay are all behind
publisher or IAEE access; Gautier et al. and Mertzanis are on SSRN, which
returns 403 to automated requests; D'Orazio et al. and the two proposal names
were not located. Caporin et al. has an accepted manuscript on two university
repositories, but both sit behind a bot challenge, which was not bypassed; it
needs a browser. One conflict surfaced: IDEAS lists Sauer (1994) at pages 107
to 124 and Crossref at 107 to 123; the bibliography follows Crossref and the
note says both.

**Papers the author then supplied (12 Oct).** Three were added to `to_read/` and
renamed to the folder's format: Caporin et al. as 25 (the authors' pre-print,
revision R1), Dauphas et al. as 26 and Mertzanis as 27. What reading them
changed:

- *Author order.* The paper prints Dauphas, Gautier, Prat, as TAC Economics
  Working Paper 2026-01 (April 2026); the SSRN listing and the proposal give
  Gautier first. The bibliography key and the text now say Dauphas et al.
- *Both are described from the text, not the abstract.* Dauphas et al. treat
  Brent as an exogenous block in a BGVAR of 14 economies and mention neither WTI
  nor Dubai nor cointegration. Mertzanis uses the FRED/EIA spot series for Brent
  and WTI descriptively beside a hand-coded news chronology and breakeven
  inflation, and tests no relationship between them. The "described from their
  abstracts" sentence is gone and both `VERIFY` notes are closed.
- *Caporin et al.* The account in Section 3.4 matched the abstract. The text
  adds how the breaks are dated: unit-root tests that allow one, then Gregory
  and Hansen. (The paper goes on to a VECM with break-adjusted critical values;
  its full sample indicates cointegration with a break around the turn of 2010
  to 2011 and the sub-sample from February 2011 does not. Section 3.4 does not
  carry that.) The new long-run relationship after the spread closed includes
  shale oil output, which the text now says. It was read in the pre-print, so
  `VERIFY` stays for the published article.
- *Missed on the first pass.* The proposal's own reference list gives SSRN IDs
  for Rafi, Ali and Hasan (7180599), Mishra (6419138) and Ghaghda (6379218). The
  first search used names and topics, not the proposal's list, and reported
  them as not found. They are still unread: SSRN does not answer automated
  requests and a search by ID returns nothing.
- *Not Gülen.* The author could not get Gülen (1997, 1999); no link was found.
  Both stay abstract-only and are the first to read when a copy turns up.
- Two arXiv papers seen in search treat a 2026 Hormuz oil path as a scenario
  input (2607.23313 and 2607.29215). Neither is D'Orazio et al. and neither
  relates benchmarks; they are not cited.

**Second review of the section (12 Oct).** A review of the pull
request found no wrong number or broken build. It found stale status text left
by these edits: three comments in `refs.bib`, one errata bullet and the counts
above in this entry, all corrected; three wordings in Section 3.6 that the
sources only partly carried ("take the relationship as given", "the tests of
change ... one earlier event", "the date of the closure"), now "leave ...
unexamined", "the known-date tests" and "the split date"; and the missing
errata row for the corrections in Section 3.6 and 3.4, added to `errata.md`
section 1.

**Left as it was.** The literature timeline placeholder stays in a draft-only
block under the section, so it does not vanish silently. PROPOSAL section 4.3's
band expectation for the light and heavy pair is not reconciled with Chapter 3's
"no prior"; the section avoids any statement about the direction of the band.

---

## D-032 — Who owns reading the six abstract-only sources (THS-31, 2026-10-12)

**Decision.** THS-31 takes on obtaining and reading the six sources the
literature review describes from abstracts only: Gülen (1997, 1999), Sauer
(1994), Kleit (2001), Liu, Chen and Wan (2013), Hammoudeh, Ewing and Thompson
(2008) and Galay (2019). Its requirements gain two items (obtain them; check the
review against them and close or reword each `VERIFY` note and caveat) and its
acceptance criteria gain two lines. It was meant to stay In Progress until each
source was read or its reason for being unobtainable was recorded in
`errata.md`. **Superseded the same day:** the author moved THS-31 and THS-32 to
Done with the six sources still unread, so the reading is an open item in
`errata.md` owned by the author, with no open Jira issue behind it.

**Why.** A search of the tracker found no issue that owned this. THS-16 (Done)
asked for papers to be requested, not read; THS-32's citation pass could match
metadata but not obtain paywalled texts, and was about to close while the errata
register still named it as owner; THS-69 (bibliography, 12 November) falls after
the analysis freeze and lists four flagged references, not these. The register in
`errata.md` is meant to point at an open issue.

**Cost.** The estimate stays at 6 hours, because the plan's per-sprint hour
totals are checked by the tracker's checking script, so the reading time is not budgeted. S2
ended on 11 October, so the issue now sits in S3, the Gate 2 sprint. The plan's
Gate 2 pass criteria are the replication results and the alpha reconciliation,
which reading these papers does not touch. The Jira fix version also lists the
literature review as drafted (Chapters 2 and 3 in the plan's numbering, Chapter 3
in the manuscript's since the Background chapter was inserted); it is drafted,
with the caveats the errata register keeps.

**First reading done under this issue (2026-10-12).** The held Gregory and
Hansen (1996) PDF has no text layer, which is why Section 3.4 described it from
the methods notes. It was rendered and run through Tesseract (local,
nothing committed) and read. The Section 3.4 account holds: three alternatives
(a level shift, a level shift with a trend that does not break, and a shift in
level and slope), the null of no cointegration, a single break of unknown date,
and a conventional ADF test whose power falls sharply when the relationship has
shifted. The paper also states its search range, break dates from 15 to 85 per
cent of the sample, which supports Section 3.4's point that a search cannot place
a break in the last tenth, so Section 3.4 now states it, with the citation. The caveat sentence
about the scan is replaced, the `VERIFY` note is closed and the count falls from
20 to 19. The six sources named in this entry are still unread.

**Not covered.** The three SSRN papers in the proposal's reference list (Rafi,
Ali and Hasan; Mishra; Ghaghda) and D'Orazio et al. (2026) are not in this
issue's scope and still have no owner; the four chronology rows that need IEA
and Platts records are likewise unowned now that THS-32 is closing.

---

## D-033 — The unit-root suite: specification, and what it found (THS-33, 2026-10-13)

**Decision.** The unit-root suite (T6) is run on log prices of Brent, WTI and
Shanghai SC in both currencies, in levels and in first differences, on three
samples: the thesis's own full daily and weekly panels, and the weekly window the
FFR replication uses (D-016). That is 12 series-and-sample combinations, 8 on the
own panels and 4 in the replication window, and 96 rows. The five tests are ADF,
Phillips-Perron, DF-GLS, KPSS and Zivot-Andrews (`core_lib/integration.py`,
`src/unitroot.py`). The choices below were made before any test was run, from the
plan the author approved on 13 October:

- **Baseline specification:** a constant, and the SIC lag for ADF, DF-GLS and
  Zivot-Andrews. The verdict quoted in the thesis comes from this row only.
- **Reported alongside, never used for the verdict:** a constant and trend, and
  the AIC lag, so all four specifications appear in T6 (the pre-registration:
  report every specification searched).
- **Zivot-Andrews is beside the rule, not in it.** It is the plan's Perron-type
  test and is reported with its estimated break date, but a rejection never
  changes a verdict. Its break date is a by-product, not a break test.
- **WTI's one non-positive price (2020-04-20) is removed and the series spliced**
  (D-016 keeps the price in the panel), so the difference across the gap spans
  two periods. One observation in each of the daily and weekly panels; D-024's
  descriptives instead null it and drop the two returns either side.
- **ADF and KPSS also come from `arch`**, so one API and one lag-selection
  convention serve all five tests. The project's stack rules list those two under
  statsmodels, and the plan names statsmodels for Zivot-Andrews; both are
  superseded for this suite, as the methods notes already had it.
- **The rule is D-008's, read for the whole suite.** I(1) only if ADF, PP and
  DF-GLS all fail to reject at 5 per cent and KPSS rejects; a combination that
  is neither that nor the mirror image below is "ambiguous". First differences are read
  by the same rule as the I(2) check. **The I(0) outcome** (all three reject and
  KPSS does not) **is an extension**: D-008 and the pre-registration state only
  I(1) and "any other combination is ambiguous", and I(0) comes from the
  methods notes' table of outcomes, which D-008 adopts in full. It needs the author's
  sign-off. Until it is given it changes only a label: no series on the own
  panels is I(0), and the I(2) check reads the differences as I(0) meaning
  stationary.

**An exception to D-016.** D-016 says the FFR padded panels "must never feed
Chapters 4-6. Only Gate 2 reads it". The replication-window rows of T6 do, because
Gate 2 assumes I(1) on exactly that panel and the thesis should show whether it
is. They are kept apart from the thesis's own panels (`ur_own_*` against
`ur_rep_*` in `numbers.json`), never pooled in a verdict count (the first
difference and Zivot-Andrews counts span every sample, because each is a
claim that holds on all of them or none), and the panel's unmarked
unbounded forward-fill is stated beside them in the chapter and in
`limitations.md`. A pooled count would have credited the own panels with the
replication panel's cleaner verdicts: 7 of 12 I(1) pooled, 3 of 8 on the own
panels alone, and 2 of those 3 marginal.

**What it found (baseline).** On the thesis's own panels, 3 of 8 combinations are
I(1), 5 are ambiguous and none is I(0). The ambiguous ones are Brent and WTI at
both frequencies and Shanghai SC in USD on the daily panel; in each, ADF and PP
fail to reject, KPSS rejects, and DF-GLS rejects at 5 per cent (p between 0.012
and 0.035). Under a constant and trend all 8 read I(1); the AIC lag changes none
of them. Two of the 3 I(1) verdicts on the own panels have a DF-GLS p-value within 0.01
of the line. In the replication window all four series are I(1) under all
four specifications. All 12 first differences are stationary, so nothing is I(2),
and Zivot-Andrews rejects in none of the 12.

**Why the baseline was not changed after seeing this.** The choice of a constant
was made first and the verdict flips for exactly the series it matters for, so
moving to a trend after the result would be the specification search the
pre-registration exists to prevent. The trend rows are in T6 and the prose says
so. The first committed record of the specification is the commit that also
carries the results; that the choice preceded the first run rests on the plan the
author approved on 13 October, which is not itself in the repository, so the
thesis prose does not assert it.

**What the tests take as they come.** The 97 unadjusted SC contract splices; the
forward-filled Brent and WTI days that the daily and weekly panels carry (69 and
70 of 2,068 daily observations, 38 and 38 of 404 weekly), flagged in the panel
and left in, as in the descriptives; and the one WTI observation above. No test is
run on the post-break sample, which is too short for these tests to carry weight,
so nothing here says whether the order of integration changed at the closure.

**Cost and open items.** Five of the eight own-panel verdicts are "ambiguous" and
the rule says to report them so. What the thesis does with an ambiguous series
downstream (proceed with the ambiguity stated as a limitation, as the replication
does, or treat it as outside the I(1) system) is the author's call and, with the
I(0) sign-off, is registered in `errata.md` section 2. The Integration Order
section of the Results chapter states the ambiguity without choosing.

**Extended by D-034 (2026-10-16):** T6 now has 192 rows. The replication window is
also tested on the price levels, because the lag-order and rank stage estimates in
dollars, and the 221 weeks before the test sample are tested in logs and in levels,
because that is the window whose statistics match the published ones. A new
`transform` column (last, so no column moved) says which; the 96 rows above are
unchanged in value and order, and every count quoted before keeps its meaning by
being counted over log prices alone, except the first-difference and
Zivot-Andrews totals, which now span the training sample too (12 became 16, and
the claims they carry still hold).

## D-034 — Lag order and the Johansen test on the replication window: specification, and what it found (THS-34, 2026-10-16)

**Decision.** T7 (lag order) and T8 (Johansen trace) are run on the weekly
replication panel (`panel_ffr_weekly`, D-016) and nothing else, in a grid and not
as a single specification (`core_lib/cointegration.py`, `src/johansen.py`):
Brent, Shanghai SC in USD and WTI, in raw USD levels and in logs; on the full 273
weeks and on the 221 weeks before `config.FFR_TEST_START`, which is FFR's
training sample and the second reading of their window that D-007 asks to be
estimated; with zero, one and two lagged differences and any order SIC or AIC
picks in the cell beyond those. T7 compares every order from zero to eight, T8
runs the orders just described. The deterministic term is an
unrestricted constant (`det_order=0`) throughout, because that is the case
whose critical values reproduce FFR's (29.7961 and 15.4943 against their
29.7976 and 15.4948).

The author chose, on 16 October, the headline cell of T8:

- **USD levels and two lagged differences**, which is FFR's equation 4.1 and the
  setting in Zanatta's appendix code. The pre-registration says "VAR(2)", which
  read as a levels order is one lagged difference. Both are in the grid; the
  headline is the two-lag reading. The pre-registered text itself is left as it was written.
- **USD levels as the primary transform**, as FFR used (their Figure 1 and the
  dollar spread). Logs are in the grid as a sensitivity row.

Neither window is primary. The headline rows carry the published values beside
them: trace 35.5106, 10.0981 and 0.8131 against 5 per cent critical values of
29.7976, 15.4948 and 3.8415.

**Unit-root support for the replication cells.** Peer review noted that T6
tested the replication window in logarithms only while the headline is in
dollars, and not the training window at all. The stage now tests the replication
window on price levels and the training window in logs and levels
(`src/unitroot.py`, see the note under D-033). All four series are I(1) in
dollars on both windows; in logs on the training window three of four are I(1)
and Shanghai SC in yuan is ambiguous (none of the four tests rejects, KPSS
included).

**Choices made without a decision from the author, because a convention or an
earlier decision fixed them.** SIC is the criterion that selects and AIC is
reported beside it, with HQ and FPE, for every order. **No floor is applied**:
a reference snippet in the methods notes forces at least one lagged difference, which
would have overridden SIC where it picks none. The criteria are statsmodels'
per-observation forms. The rank is read by the sequential trace rule, stopping at
the first non-rejection, from the raw statistic; the Reinsel and Ahn
correction is reported beside it and never replaces it. The correction is shown
under both readings of its lag count, `(T - N(k+1))/T` (the methods notes) and
`(T - Nk)/T` (Hansen and Rahbek), with `k` the number of lagged differences and
`T` the number of observations; the original Reinsel and Ahn paper has not been
read, and the factor is verified only through Johansen (2002). The statistic
itself is computed on `T - 1 - k` observations. No p-values are reported:
statsmodels gives critical values only, and the published 0.3074 does not
reproduce. Only SC in USD is run, because the replication is in dollars.

**The Johansen regression is written out in `core_lib`, not taken from
statsmodels.** With no lagged difference `coint_johansen` pairs the change with
the level at `t` and not at `t - 1`, so its zero-lag statistics are not Johansen's
(found in peer review, 16 October, below). For one or more lagged differences the
two agree to six figures, which a test checks; with no lagged difference a test
checks the closed form for one series. The critical values are statsmodels'
tables.

**The root check is not a stability test.** On I(1) data about `N - r` roots of
the levels VAR sit at modulus 1 by construction, so T7 reports the smallest
modulus and how many roots lie strictly inside the unit circle. The plan was to
count roots within 0.02 of the circle; a trial showed the band finding none in a
rank-one system, because a short sample estimates the near-unit roots at 1.01 to
1.05, and it was dropped in favour of the plain count.

**What it found.**

- *Lag order, USD levels.* On the full window SIC picks no lagged difference (a
  VAR(1)) and AIC two (a VAR(3)); on the 221-week training window both pick one
  (a VAR(2)). "VAR(2) by SIC", as FFR state it, is therefore reproduced on the
  training window only. On logs SIC picks one lagged difference in both windows
  and AIC six and seven. No root lies inside the unit circle in any of the 36
  VARs, and the smallest modulus runs from 1.01 to 1.05 across them.
- *Rank, headline cell.* Training window: trace 35.78, 10.87 and 0.85, so the
  rank is one; the first two are 0.27 and 0.77 above FFR's. Full window: 43.80,
  15.16 and 3.33, rank one, with the second statistic 0.33 under its critical
  value. The corrected statistics (34.32 and 10.43 on the training window, 42.35
  and 14.66 on the full) give rank one under both readings in both windows.
- *Rank, the grid.* Rank one in four of the six USD-levels cells: the training
  window at every order tried, and the full window only with two lagged
  differences; rank two in the other two full-window cells. Of the eight log
  cells, one gives rank one (the full window at the order AIC selects, six lagged
  differences, which is a long model for 273 observations), the training window at
  its AIC order (seven) gives none, and the other six give rank two. Rank one is
  not a property of the data but of the transform, the window and the lag order,
  which is the knife-edge the methods notes warn of.

**An exception to D-016.** D-016 says the FFR padded panels "must never feed
Chapters 4-6. Only Gate 2 reads it". T7 and T8 read the weekly one, because the
replication is estimated on it, and Chapter 6 reports them. They are kept apart
from the thesis's own panels, which they use nowhere, and the panel's unmarked
unbounded forward-fill is stated beside them in the chapter and in
`limitations.md`. D-033 made the same exception for the unit-root rows.

**What this does not say.** Whether Gate 2 passes. D-007 reads the gate as
matched on either window with both reported, and the pre-registration sets the
condition as rank one at 5 per cent; the table shows where that holds, and the
judgement is the author's. Nor does it say the thesis's own panels are
cointegrated: this is the padded-weekday replication panel, and the unit-root
evidence for it (D-033) is on log prices, while the headline here is on levels.

**How the headline was fixed.** The specification was first derived from the
printed equation of FFR and from Zanatta's appendix code, in the replication
notes of 27 September (`docs/research/2026-09-27/ffr_replication.md`, section 6),
not from estimates on this panel. A read-only probe on the panel, run to decide
which choices to make, had already shown that USD levels, the
training window and two lagged differences came nearest the published trace. The
author then chose the headline cell, and the reason it is the equation FFR print
and not the row that happened to match is that the whole grid is reported
beside it. A reader should still weigh that the choice was made with the numbers
in view.

**Cost and open items.** The headline is a reading of a pre-registered rule that
the author has approved but the pre-registered text does not yet say; the entry in
`errata.md` section 2 that carried it is closed. The window carried forward to
the VECM (T9, THS-35) is still open, since the full window gives rank one only at
two lagged differences and the training window at one or two.

### Errata (16 October 2026, before merge)

Peer review of the draft and of PR #62 found that the zero-lag rows of T8 were
wrong, for the reason given under "The Johansen regression is written out". As
first written, T8 and this entry said that USD levels on the training window with
no lagged difference gave rank three and that dollars gave rank one in three of
six cells; the correct values are rank one and four of six, and the log cell on
the training window with no lagged difference is rank two, not three. The same
review added the criteria-selected orders to T8 (AIC asks for six and seven
lagged differences on logs), which turned "no log cell gives rank one" into "one
of eight". Both are corrected above, in T8, in `numbers.json` and in Chapter 6.
The error had not reached a merged commit. Nothing then checked the zero-lag case
against a known answer; the tests now do (`tests/test_cointegration.py`).

## D-035 — The error-correction model on the replication window: specification, and what it found (THS-35, 2026-10-17)

**Decision.** T9 reports the vector error-correction model on the replication
panel (`panel_ffr_weekly`, D-016) in the same cells as the rank stage (D-034):
USD levels and logs, the full 273 weeks and the 221-week training window, zero,
one and two lagged differences and any order SIC or AIC picks in the cell: 14
cells, 42 rows. Rank one is imposed in every cell, as FFR do, and `johansen_rank`
carries what the trace test says there. The headline cell is D-034's (USD levels,
two lagged differences), and neither window is primary. The author first chose an
eight-cell grid (one and two lagged differences only) on 17 October and, after
peer review of it, the extension to T8's cells the same day (Errata, below).

For each series in each cell the table reports the adjustment coefficient with
its standard error (conditional on `beta`, as in the package), `t` and `p`; the
likelihood-ratio test that it is zero, the form the pre-registration fixes
and the one that does not rest on a standard error taken conditional on `beta`,
with the Wald test beside it; `beta` normalised on Brent with
its asymptotic standard error; the sum of the betas; and the spread constant. The
published values of FFR's equations 4.1 and 4.2 sit on the headline rows.

**The spread constant is a convention.** With the constant outside the
cointegrating relation the level of `beta'X` is undefined, so the constant that
centres the spread is minus its mean over the window. FFR's 0.4322 is shown, not
compared with: the published value is not reproducible from the published model,
and nothing in Gate 2 depends on it.

**How the estimates were checked.** statsmodels' `VECM` equals an independently
written reduced-rank regression, in the adjustment coefficients, `beta` and the
standard errors, at zero, one and two lagged differences (it is its
`coint_johansen` that is wrong with none, D-034). The likelihood-ratio test of
weak exogeneity is `T ln[(1 - lambda*)/(1 - lambda)]` from the partial system;
it equals a brute-force maximisation of the restricted likelihood to three
decimals at zero, one and two lagged differences for each of the three series
(`tests/test_cointegration.py`), and again at two lagged differences in both
windows (notebook 06), and it agrees with the squared t-value in a long sample.
Both are tested on planted systems, and every changed function was
mutation-checked.

**How the grid was fixed.** The plan and the first grid were approved before the
table existed, but a read-only probe at D-034's specification, run to see what the
package returns, had shown estimates close to the published ones. No choice was
made from it; the specification is D-034's. The extension to T8's cells was made
after the table existed, to remove a subset, and it changed a result (Errata).

**What it found (USD levels, two lagged differences).**

- *Full window.* alpha for Shanghai SC 0.425 (standard error 0.108), Brent 0.091
  (0.124), WTI 0.098 (0.125). The LR statistics are 10.69, 0.42 and 0.52 against
  3.84: weak exogeneity is rejected for Shanghai SC and not for Brent or WTI.
  `beta` is (1, -0.679, -0.348), the sum -0.027, the spread constant -0.758.
- *Training window.* 0.420 (0.117), 0.091 (0.146), 0.078 (0.145); LR 10.14, 0.33
  and 0.27; `beta` (1, -0.719, -0.317), sum -0.036, constant -0.202.
- *Published.* 0.419 (0.121), 0.059 (0.151), 0.063 (0.149); `beta` (1, -0.6982,
  -0.3402), whose sum is -0.038, and a constant of 0.4322.
- *Every USD-levels cell* (the two windows at zero, one and two lagged
  differences: six) has alpha for Shanghai significant at 5 per cent and inside
  [0.177, 0.661], and neither Brent's nor WTI's significant; the LR and t tests
  agree on each verdict. With no lagged difference alpha for Shanghai is 0.565
  (0.101) on the full window and 0.545 (0.105) on the training window. The trace
  test finds rank one in four of the six and rank two on the full window with
  fewer than two lagged differences, where one relation is imposed anyway.
- *Logarithms* (eight cells). Neither Brent nor WTI adjusts significantly in any.
  Shanghai does in three: with no lagged difference in both windows (alpha 0.494
  and 0.458, LR 19.6 and 15.9; rank two) and on the full window at the six lagged
  differences AIC selects (alpha 0.177, standard error 0.060, LR 7.56), the one
  logarithm cell where the trace test finds a single relation. It does not at one
  and two lagged differences (p between 0.058 and 0.149; rank two) nor on the
  training window at its AIC order of seven (rank zero). The band is in dollars
  and is not applied to logarithms. The published pattern is therefore found in
  dollars at every order and in logarithms at some.

**What this does not say.** Whether Gate 2 passes: that, and which window the
VECM carries forward, are the author's. It does not settle the alpha dispute
(T10, THS-36), and it says nothing about the thesis's own panels.

**An exception to D-016.** As for D-033 and D-034: T9 reads the weekly replication
panel because the replication is estimated on it, and is reported apart from the
thesis's own panels, which it uses nowhere.

**Cost and open items.** Standard errors of the adjustment coefficients are
conditional on `beta`, and the tests are asymptotic on 221 to 273 padded weekly
observations; neither is simulated or bootstrapped. The headline is D-034's, with
its caveat that it was chosen with the published trace in view.

### Errata (17 October 2026, before merge)

Review of the first version of T9, which ran one and two lagged differences only,
found two mistakes in this entry and in `src/vecm.py`. The stated reason for not
running zero lagged differences, "the rank test finds no single relation there",
was false: USD levels on the training window with no lagged difference is rank
one (D-034), and the sentence had been written from the T8 that preceded its
correction. And the conclusion drawn for logarithms, that Shanghai's adjustment
is significant in none of them and the published pattern is a result for dollar
prices, rested on the four logarithm cells run and left out the one where the
trace test finds a single relation. The grid was extended to T8's cells. Dollars
gain two cells that meet the criteria; logarithms change from "not significant in
any" to "significant in three of eight". Both are corrected above, in T9,
`numbers.json` and Chapter 6. The first version had been pushed to the branch,
not merged.

## D-036 — The alpha reconciliation: design, and the one row that decides it (THS-36, 2026-10-18)

**Decision.** T10 estimates T9's model (USD levels, an unrestricted constant, rank
one imposed, the orders T9 runs: zero, one and two lagged differences and any order
SIC or AIC picks in the cell) in every combination of three differences between
the studies that disagree about Shanghai (PROPOSAL section 4.2): **frequency**
(daily, weekly); **sample** (March 2018 to December 2019, `config.RECON_END`, which
is Di, Zhang and Farnoosh's, and the replication sample to June 2023); and
**calendar treatment**. The author chose, before the table existed, a calendar
with two levels (our panel on its complete rows, with a carry-forward of at most
three days, and FFR's padded weekdays), the USD-levels grid of T9, and notebook 07.
The calendar has three levels in the table that was built, because of what the
first run showed (How the design was fixed, below). T10 has 123 rows: 12 cells
(10 distinct) and 41 cell-and-order pairs (35 distinct), one row per series. The
replication sample is the full 273 weeks to `config.FFR_END`: the 221-week
training window of D-007 is not run here, because PROPOSAL section 4.2 and the
plan name the short sample and the replication window, and T9 already reports
both windows on the replication panel.

**Significance** is the likelihood-ratio test of `alpha_SC = 0` at 5 per cent,
the form the pre-registration fixes, with the t-test in the table beside it.
A contrast flips a pair of cells when changing that one thing, at the same number
of lagged differences, changes the verdict. Pairs use the three fixed orders, so
every cell has the same three.

**How the design was fixed.** The first build had a two-level calendar. In it,
weekly data on the replication sample with our calendar was the one cell where
Shanghai was not significant (alpha 0.17, p 0.33 at two lagged differences), and
WTI, which does not adjust in the replication, was (p 2e-6, a coefficient of 1.1).
Two levels would have blamed the carry-forward. The cell is also one of the two
cells of ours that hold 20 April 2020 (the other is daily), the day WTI settled at
-$37.63, which our panel keeps and FFR's drops (D-016). Estimated without that one
row (247 observations) the cell gives Shanghai 0.48 (0.126), p 0.004, and WTI
p 0.38, which is the replication's pattern. So the calendar was split into the
panel convention (padding, alignment and start date together) and the day alone:
`Forward-filled` (FFR's, day absent),
`Nulls preserved` (ours, day present) and `Nulls preserved, day dropped` (ours,
day absent). This was decided after the first table existed, because of a result
in it; the author reviews it. Before 2020 the third level is the second (the
sample holds no negative day), so those cells repeat and are counted once.

**What it found (facts; the verdict on the gate is the author's).**

- *Shanghai adjusts in 27 of the 30 cells that run zero, one or two lagged
  differences*, including all 12 on the short sample. It is significant at every
  other order the criteria added (three, four, seven and eight lagged differences
  in the cells that ask for them). The three exceptions are one cell at three
  orders: weekly, replication sample, our calendar with the day in it, at zero,
  one and two lagged differences (alpha 0.158, 0.239, 0.168; p 0.149, 0.087,
  0.333).
- *Frequency, sample and the panel convention flip no verdict*: in cells without the
  day, none of 12 pairs for each. The day flips three of six pairs: the six are the
  daily and weekly cells that hold it, each at three orders, against the same
  cells without it, and only the weekly ones flip.
- *The short sample.* Daily, alpha is 0.069 (standard error 0.013) padded and 0.073
  (0.015) on our calendar; weekly, 0.454 (0.113) and 0.561 (0.148). So Di et al.'s
  finding that Shanghai does not adjust is not reproduced by their frequency,
  sample or calendar in this three-series system. Their system has nine series;
  this one cannot examine that.
- *The others.* Neither Brent nor WTI adjusts significantly in 6 of the 10
  cells at two lagged differences. WTI does in the daily cells on the short sample
  (p 0.028 padded, 0.013 ours), and both Brent (0.048) and WTI (4e-5) do in the
  daily cell that holds the day.
- *The trace test* finds rank one in 7 of the 35 cell-and-order pairs, rank two in
  17 and rank three in 11 (the daily short-sample cells at zero and one lagged
  difference among them). Rank one is imposed throughout, as in T9, so in most
  cells the model is not what the test supports; `johansen_rank` is in the table.

**What this does not say.** Whether Gate 2 passes (the author's call). Why Di et al.
find no adjustment. And what the thesis should do about 20 April 2020: it shows
that one observation can reverse the finding in a levels VECM on our own panels,
which D-016 keeps and which any estimate in Chapters 5 to 7 on them inherits.
That is open (errata section 2); no panel, rule or table was changed here.

**An exception to D-016.** T10 reads all four panels: ours for the nulls-preserved
arms and the replication pair for the forward-filled arm, in one table with each
row naming its arm, so no row passes for the thesis's own result.

**Cost and open items.** The tests are asymptotic, on 85 to 1,373 observations,
with conditional standard errors and no bootstrap. The calendar factor is judged
on one system of three series. Rank one is imposed where the trace test finds two or three relations
in 28 of 35 cell-and-order pairs; they are shown, with the rank, and not relied on. The choice to split the calendar was made after seeing a result.

## D-037 — Peer review of the reconciliation: what was added, and what it found (THS-36, 2026-10-18)

**Decision.** A constructive and an adversarial review read the
rebuilt thesis and PR #64. Both found the numbers right and the conclusion too wide:
"not explained by any of the three differences" is a statement about a three-series,
dollar-level, rank-one model, not about the disagreement. The author accepted every
revision to the section's wording; chose to run two further analyses before the
8 November freeze (the Di et al. setting, and a leave-one-out and impulse-dummy check
on the one failing cell); chose not to run the logarithm and yuan arms or a bootstrap
now (they are listed as untested); chose a forest plot with cell-level counts in
place of the "flip" counts as the evidence for attribution; and chose that Chapter 6
state the stake of 20 April 2020 for the pre-break estimates while leaving the decision
about the panels to the author.

**What was added.** `core_lib.cointegration.lr_weak_exogeneity` takes a `rank`
(the statistic is `T sum_j ln[(1 - lambda*_j)/(1 - lambda_j)]` over the `rank` largest
squared canonical correlations, `rank` degrees of freedom; at rank one it is the old
test) and an `exog`; `vecm_rank_one` takes an `exog`; `impulse_dummies` builds the
dummies for an additive outlier at one row and the `k + 1` rows after it
(Nielsen 2004). Each is tested against a brute-force maximisation of the restricted
likelihood (rank two, and with dummies) and against an independent regression, and the
dummies against a planted outlier whose effect on the estimate they remove. The stage
`alpha_checks` writes `T10_alpha_robustness.csv` (281 rows) and the forest plot
`F09_alpha_forest.svg`, and publishes 11 keys; `reconcile` publishes 13 more
(trace-rank counts, cell-level counts, and WTI's coefficient and weight in the failing
cell).

**What it found (facts).**

- *Di et al.'s setting.* The 461 padded daily rows of the short sample, at rank two
  and zero to three lagged differences, tested with the likelihood-ratio statistic
  that a series' row of `alpha` is zero (two degrees of freedom): Shanghai has p of
  at most 0.0004 at every order, and the smallest p for Brent or WTI is 0.053. So in
  this three-series system Shanghai adjusts and the other two do not, which is the
  reverse of their pattern. Rank and lag order do not explain the disagreement here.
- *Leave one out.* Of the 248 weeks of the failing cell, leaving out 20 April 2020 is
  the only deletion after which Shanghai is significant (alpha 0.48, p 0.004); no
  other deletion takes its coefficient above 0.24.
- *Impulse dummies.* With dummies for that week and the weeks that carry it, Shanghai
  is 0.49 (standard error 0.15, p 0.027 at the headline order and smaller at the other
  two) and neither Brent nor WTI is significant (smallest p 0.34). The dummies agree
  with dropping the row, without leaving a two-week step.
- *The failing cell.* WTI's coefficient is 1.10 (0.21) with the day and 0.14 (0.14)
  without it, and WTI's weight in the cointegrating vector is -0.63 with it and -0.36
  without: the relation is re-centred on the one observation.
- *Rank.* The trace test finds rank one in 7 of the 35 distinct runs, rank two in 17
  and rank three in 11; at the three fixed orders rank one in 6 runs, in all of which
  Shanghai adjusts. Shanghai adjusts at all three orders in 9 of the 10 cells.

**What this does not say.** Whether Gate 2 passes (the author's). Why Di et al. find
no adjustment: the nine series, their price transformation and the yuan conversion
remain untested, and in logarithms T9 finds Shanghai significant in only 3 of 8 cells.
What the thesis does about 20 April 2020 in its own panels: Chapter 6 now says the
decision is owed, and none was taken.

**Proposed plan changes, not made.** The plan's figure list (PROPOSAL and the plan's
list of outputs) has F1 to F8 and its table list one T10. The forest plot is numbered F9
and the companion table is a second file under T10 (`T10_alpha_robustness.csv`).
The plan is the author's, so these are recorded here and the plan is unchanged.

**An exception to D-016.** As D-036: `alpha_checks` reads all four panels, ours and
the replication pair, and T10; each row names its arm.

**Cost and open items.** The tests remain asymptotic with conditional standard errors
and no bootstrap or Reinsel and Ahn correction for the likelihood-ratio statistic. The
rank-two rows give the joint statistic and no coefficients. The leave-one-out and the
dummies are on one cell at the headline order and were chosen after the first T10
showed that cell; the Di setting was chosen after the review. The logarithm and yuan
arms, a bootstrap, and `k = 3` for the day-bearing cell are not run.

## D-038 — The remaining review items, run: logarithms, yuan, order three, residuals, bootstrap (THS-36, 2026-10-18)

**Decision.** D-037 left the logarithm and yuan arms, the order-three row for the day-bearing
cell, residual diagnostics and a bootstrap unrun. The author then asked for every
remaining review issue to be fixed, so they were run before the 8 November freeze, in
`alpha_arms` and `alpha_inference` (rows of `T10_alpha_robustness.csv`, now 489), and
Table 6.5 now carries Brent's and WTI's coefficients and Table 6.6 the verdict at each
fixed order. `core_lib.cointegration` gained `bootstrap_lr_weak_exogeneity` (the stationary
bootstrap of the restricted model's residuals, `config.N_BOOT` draws and `config.SEED`;
Davison and Hinkley 1997; Cavaliere, Rahbek and Taylor 2012) and a `resid` entry in
`vecm_rank_one`. 24 keys are published (263 in all).

**The block length.** The pre-registration says bootstraps use `config.BLOCK` (20). On a
planted system in which the null is true and the innovations are independent, a mean block
length of 20 inflates the bootstrap distribution of the statistic (median about 1.1 to 1.5
against 0.455 for a chi-squared variable with one degree of freedom, over eight draws at
90 to 270 rows), so its p-values are conservative at these sample sizes, while independent
resampling reproduces the chi-squared median (`tests/test_cointegration.py`). The rule
was applied and not changed: `boot_p` is at `config.BLOCK`, and `boot_p_iid` (block length
one) is reported beside it with the medians. Which to rely on is the author's call.

**What it found (facts).**

- *Logarithms* (the 8 cells without the day, 24 runs): Shanghai is significant in 21.
  The three exceptions are weekly runs on the replication sample, padded at one and two
  lagged differences (p 0.119, 0.223) and ours without the day at one (p 0.053), the
  pattern T9 found. Every daily run and every run on the short sample is significant,
  so the price transformation does not explain Di et al.'s result.
- *Yuan* (Shanghai in yuan, Brent and WTI in dollars, 10 cells, 30 runs; the trace test
  mostly finds full rank): Shanghai is significant in 25. The exceptions are the three
  runs of the weekly cell that holds the day and two of the weekly short-sample cell with
  our calendar at zero and one lagged difference (p 0.080, 0.059).
- *Order three* in the day-bearing weekly cell: with the day Shanghai p 0.78 (WTI 0.0001),
  without it Shanghai 0.028 (WTI 0.81): the same split as at the other orders.
- *Residuals* (30 equations, 10 cells, headline order): serial correlation at 5 per cent
  in 11 (Ljung and Box, ten lags) and ARCH in 19 (five lags).
- *Bootstrap* (2,000 draws, Shanghai, 10 cells, headline order). With independent
  resampling the p-value is below 5 per cent in 9 of the 10 cells, the same verdict as the
  chi-squared test, the largest being 0.034 (weekly short sample 0.017 and 0.033; weekly
  replication padded 0.004; daily 0.0005 to 0.0015); the day-bearing weekly cell gives
  0.34 with the day and 0.011 without it. At `config.BLOCK` it is below 5 per cent in 3 of
  10 (daily short sample 0.026 and 0.028, daily replication padded 0.034; weekly
  replication padded 0.095; day dropped 0.071). The median bootstrap statistic over the
  cells is 0.71 to 10.7 at the block length and 0.44 to 0.80 with independent resampling.

**What this does not say.** Whether the bootstrap at `config.BLOCK` or independent
resampling is the one to rely on; whether Gate 2 passes; anything about the nine series.
A bootstrap from the restricted model has less power when the null is false, so a p-value
above 5 per cent does not show that Shanghai does not adjust.

**Cost and open items.** The Reinsel and Ahn factor is defined for the trace statistic and
has no counterpart for this likelihood ratio, so it is not applied. The bootstrap is for
rank one and the headline order only, on Shanghai. The rank-two rows of D-037 are still the
asymptotic joint test. The yuan arm mixes currencies. Chapter 6 reports the block-length
distortion as measured on simulated data and the p-values at both lengths.

## D-039 — The nine-series gap: what can be fixed, and the OPEC basket (THS-36, 2026-10-18)

**Decision.** T10 and its checks cannot say whether the composition of Di et al.'s
nine-series system explains their result, because six of the nine are not in the archive.
Asked to fix that, the author chose two things: to correct the wording and record the data
gap, and to add the OPEC basket as a fourth series (a change from N = 3, PROPOSAL section
9.1 treating Dubai as the optional extension). The wording is corrected: Chapter 6 says
what the data held here do not allow, not what the system cannot examine, and the
limitations name each missing series and what was found.

**What was found (18 October 2026).** Dubai: monthly and annual averages only (IMF, via
FRED). OPEC basket: OPEC's own history (`basketDay.json`, `basketDayArchives.xml`) is
unreachable, HTTP 402 and a Cloudflare challenge, which was not bypassed; a daily
history from 2003 to 29 September 2026 (6,124 rows) is offered by Dataful (dataset 327,
compiled by India's PPAC from OPEC) but its download needs an account and its terms are
not stated, so it was not fetched. Tapis and Minas: weekly averages only. Daqing and
Shengli: nothing free found. A Harvest Portal copy of the OPEC feed stops in April 2022.

**What follows.** The four-series stage cannot be built against real data until the
author saves the daily basket history from a browser (errata section 2). It will then
register the file in the manifest with its hash, align it as the other series are
(nulls preserved with a carry-forward of at most `config.FILL_CAP` days on our calendar,
padded on the replication one), and rerun T10's checks with four series. The OPEC basket
was weakly exogenous in Di et al. as well, so it may add little, and its members include
Gulf grades whose pricing changed after March 2026, outside the samples used here.

**What this does not say.** That the composition difference is unimportant: only that it
is untested.


## D-040 — The methodology sections: what they state, the half-life form, and what they disclose (THS-37, 2026-10-18)

**Decision.** Sections 5.1 (integration order and the pre-registered rules) and 5.2
(Johansen, the error-correction model, the restriction tests, the half-life) are
written in `ch5.typ`. The author chose three things on 18 October, each the option
recommended in the plan:

- **The half-life is the exact discrete form** `h = ln 2 / |ln(1 + beta'alpha)|`, with
  `beta'alpha` the scalar `alpha_Brent + beta_SC alpha_SC + beta_WTI alpha_WTI`, derived
  from the spread being multiplied by `1 + beta'alpha` each period once the constant and
  the lagged differences are set aside. It replaces the placeholder in Chapter 6, which
  wrote `alpha beta'`, a 3 by 3 matrix, and it is not PROPOSAL section 7's continuous
  `-ln 2 / rho`, which agrees with it only for small adjustment speeds. The unit is the
  sampling interval, and the value is to be reported with an interval. **No code computes
  a half-life yet**; that belongs to the post-break stage.
- **Section 5.1 discloses what was added after results were seen**: the replication's
  headline order (chosen after a preliminary run), the third calendar level, and the
  rank-two test, leave-one-out, impulse-dummy, logarithm, yuan, order-three, residual and
  bootstrap checks of D-036 to D-038. They are named as checks, not as tests with a
  known error rate.
- **Section 5.2 names both bootstrap block lengths**, the pre-registered mean of
  `config.BLOCK` and independent resampling, and says why both are shown. Which one the
  thesis relies on is still the author's to decide (D-038).

**Choices made without a decision from the author.** The headline test of the
pre-registration (`@eq-z`) is stated in section 5.2, where its symbols are defined, and section
5.1 refers to it. The I(0) label is stated as an extension of the pre-registered rule,
as Chapter 6 already says, so the section does not claim the rule was fixed with it.
WTI's negative settlement is described as a valid price kept in the levels estimates,
with the reconciliation reporting both ways; whether the thesis's own panels keep it in
the later estimates is still open (Errata, section 2). Rank one imposed is described as
conditional on a rank the trace test does not always support, with the rank-two test as
the companion.

**What was added to support it.** `reconcile_boot_block` in `numbers.json` (written by
`alpha_checks`), so the prose quotes the block length instead of typing it. Seven
entries in `refs.bib` for the tests and criteria the sections name (Dickey and Fuller,
Phillips and Perron, Elliott, Rothenberg and Stock, Kwiatkowski et al., Zivot and
Andrews, Schwarz, Akaike), checked against Crossref on 18 October; Crossref gives only
the first page for Elliott et al., so its page range was taken from IDEAS (813 to 836).

**What this does not say.** That the sections reproduce Chapter 6's numbers: they
state rules and specification, and quote only the constants of the design.


## D-041 — The pre-war window: a second T9 file, and what it found (THS-38, 2026-10-18)

**Decision.** The error-correction model of T9 is extended to the whole pre-war sample,
2018-03-26 to `config.PREWAR_END` (2026-02-27), on the thesis's own panels, by a new stage
`prewar` (`src/prewar.py`). It writes a second file of T9, `T09_vecm_prewar.csv` (81 rows),
and 13 keys. The author chose, on 18 October, a second T9 file written by a new stage over
folding it into T14 or extending `vecm`; to report 20 April 2020 both kept and dropped, as
T10 does; to include logarithms as a check; and to put the prose in a short new section of
Chapter 6 (6.5). **This is a proposed plan change**: the plan's list of outputs numbers no table for
the extended VECM, and T14 (the split-sample Johansen) estimates on the same window later.
The plan is not edited.

**Choices made without a decision from the author.** The estimates are `vecm.estimates` at
`johansen`'s orders (zero, one and two lagged differences and any order SIC or AIC picks),
one relation imposed, as T9 and T10; nothing is re-implemented. The rows are
`reconcile.cell_rows`, for which `reconcile.ENDS` gains a `Pre-war` end date: T10 is
unchanged, because `FACTORS` does not list it (a test pins that). A logarithm is taken only
where every price is positive, so the cell that keeps WTI's -$37.63 has no logarithm rows
and the cell that drops it has them. No published values exist for this window, so T9's
FFR columns are absent. No bootstrap is run: the block-length choice is the author's (D-038)
and the headline test that needs it is T15's. **No primary cell is chosen.** The weekly
sample ends on 9 February 2026, because Shanghai was closed on 16 and 23 February (Spring
Festival; the daily panel has no row between 13 and 24 February).

**What it found (USD levels, two lagged differences).** The day dropped: Shanghai adjusts at
5 per cent (likelihood-ratio test) in both frequencies (daily alpha 0.097, weekly 0.222) and
Brent and WTI in neither; over all 8 dollar specifications Shanghai adjusts in 8 and Brent
or WTI in 0. The day kept: weekly, Shanghai does not (p 0.82) and WTI does (alpha 0.58);
daily, all three adjust; over the 9 specifications Shanghai adjusts in 5 and Brent or WTI in
8. In logarithms (day dropped) Shanghai adjusts in 8 of 10. The uncorrected trace test finds
rank three in all 17 dollar specifications and rank one in none; with the Reinsel-Ahn
factor it finds rank three in 15 (levels-VAR reading) or 17 (lagged-differences reading)
and rank one in 1 or 0. One relation is therefore imposed where the test finds three.
The Schwarz criterion picks two lagged differences, the replication's headline order, in
1 of the 4 cells (daily with the day 4, daily without 2, weekly 1 and 1).

**What this does not say.** That the pre-war adjustment is Shanghai's: at the weekly
frequency the same single day decides that, as in T10, while daily Shanghai adjusts in all 9
specifications either way and the day adds Brent and WTI. Nothing here chooses the window or specification the comparison
across the closure carries forward, and nothing in it bears on the Gate 2 verdict.

**Fixed after review (18 October).** A review of PR #66 raised twelve
candidate issues, none of them serious, and the author asked for all of them to be fixed.
The table now carries the Schwarz and Akaike picks (`sic_selected`, `aic_selected`) and
the corrected trace ranks (`rank_ra`, `rank_ra_hr`), and section 6.5 discloses that the
headline order is the replication's, chosen with the published result in view; the stage
reads only the thesis's own two panels (`prewar.load_panels`); the weeks after the last
weekly sample are a key; `reconcile.cell_metadata` is shared with T10, which is unchanged
to 1e-14; the `#num` completeness check also covers `#cnt` and `#longdate`; the unit-root
evidence is stated for the window it was run on (the replication window, in dollars);
`tests/simulated.planted_panels` uses its `outlier` argument and ends the replication pair
at `config.FFR_END` (found here, introduced in THS-36; Errata, section 5); and the test
scaffolding moved to `tests/simulated.py`. Seven keys were added, 20 in all.

**A second review, of the PDF itself (18 October).** It found that the `thesis.pdf` the
THS-37 merge put on `main` was stale against its own sources, so `tests/test_thesis_pdf.py`
now compiles the manuscript with the pinned timestamp and compares the bytes (skipped where
Typst is absent); that sections 6.1 and 6.5 called a yuan series a dollar series, now worded
for what the four series are; that "rank one in 1 and 0" needed "respectively"; and that
Table 6.7 showed only the headline order, so it now also shows the estimates at the order
the Schwarz criterion picks. Chapter 6's page budget is recorded in Errata section 4, not
trimmed. The review-fix commit had also been left on a detached HEAD and not pushed; it was
re-attached and pushed afterwards.

**Cost and open items.** A new stage, a second T9 file and 13 keys extend the plan beyond
its list of outputs and have to be maintained. The tests are asymptotic, with standard errors
conditional on beta, and no bootstrap has been run on this window. Open, and the author's:
the treatment of 20 April 2020 in the thesis's own estimates, which bootstrap block length to
rely on, and which cell the comparison across the closure carries forward.


## D-042 — Gate 2: the conditions and the evidence; the verdict is the author's (THS-40, 2026-10-19)

**Decision.** The review of Gate 2 is recorded here with its evidence, re-derived on
19 October from the committed tables rather than carried from earlier notes. **The
verdict, pass or fail against the five written conditions, is the author's to state, and
its line is at the end of this entry, blank.** Nothing in this repository says whether
the gate passed until it is filled. The gate was due on Sunday 18 October; the plan
allows a slip of up to three days with a written reason if it fails, and the
supervisor meeting of 19 October is where the diagnostics go either way.

**The five conditions** (the plan's Gate 2 block and the pre-registration), at the headline
specification: dollar prices, an unrestricted constant, two lagged differences, one
relation imposed (D-034, D-035).

| # | Condition | Evidence |
|---|---|---|
| 1 | $r = 1$ at 5% on the FFR window, weekly | T8. Full window (273 weeks): trace 43.7960 against 29.7961 rejects $r = 0$; 15.1649 against 15.4943 does not reject $r \le 1$. Training window (221 weeks): 35.7762 and 10.8707 against the same values. The Reinsel-Ahn-corrected statistics, under either reading of the lag count, leave the rank at one in both (14.665 and 14.832 on the full window). Published 35.5106 and 10.0981 |
| 2 | $\alpha_{SC}$ significant at 5% and in [0.177, 0.661] | T9. Full 0.4253 (se 0.1079), LR 10.69 against 3.84 ($p$ 0.001); training 0.4202 (0.1166), LR 10.14 ($p$ 0.001). Published 0.419 (0.121). All six dollar-price cells (zero, one and two lagged differences, both windows) are significant and inside the band |
| 3 | $\alpha_{\text{Brent}}$ and $\alpha_{\text{WTI}}$ not significant at 5% | T9. LR 0.42 and 0.52 (full), 0.33 and 0.27 (training). None of the 12 Brent and WTI results in the six dollar cells is significant; the smallest $p$ is 0.41 |
| 4 | $\sum\beta$ reported | T9. $-0.0274$ (full) and $-0.0360$ (training), against $-0.0384$ published; $\beta$ = (1, $-$0.679, $-$0.348) and (1, $-$0.719, $-$0.317) against (1, $-$0.6982, $-$0.3402) |
| 5 | T10 reconciliation done | `T10_alpha_reconciliation.csv` (123 rows), its companion (489 rows) and F9. Shanghai adjusts in 27 of 30 runs at the fixed orders, all 12 on the short sample; the three exceptions are one weekly cell that holds 20 April 2020 (D-036 to D-038) |

**What the evidence does not settle, stated so the verdict is made with it:**

- The headline order was chosen after a preliminary run showed it came closest to the
  published statistics (D-034), so it is not an independent test; the six-cell grid is the
  evidence.
- The full-window $r \le 1$ statistic is 0.33 below its critical value. The trace test finds
  one relation in four of the six dollar cells and two in the others, where one is imposed
  regardless.
- Our standard errors for $\alpha_{SC}$ (0.108, 0.117) are a little smaller than the published
  0.121, and the full-window $r = 0$ statistic (43.80) is well above the published 35.51.
- In logarithms $\alpha_{SC}$ is significant in three of eight cells (the band is in dollars).
- The tests are asymptotic; residuals are autocorrelated in 11 of 30 reconciliation
  equations; a bootstrap that resamples single residuals keeps Shanghai significant in 9 of
  10 cells and at the pre-registered block length in 3 (D-038), and which to rely on is
  undecided.
- The pre-war window (D-041) finds full trace rank and repeats the one-day dependence at the
  weekly frequency.

**The tracker.** The tracker's checking script passes on the 12 October export. Jira, queried for issues
changed since that export, returned THS-3 and THS-33 to THS-40, all changed in status only;
no plan field (type, priority, labels, fix version, sprint, dates, estimate, summary)
differs from the plan. The export itself was not refreshed in full, because without a Jira
token that means transcribing about 200 KB by hand; it remains dated 12 October. Sprint S3
is still open in Jira, and the epics THS-4 and THS-8 were To Do when last read. Closing the
sprint and the epics are the author's.

**The meeting pack.** The supervisor pack of 19 October, two pages: every number comes from
`numbers.json`, and
`tests/test_thesis_pdf.py` fails if the committed PDF is stale. It lists the conditions
and our values without a verdict.

**Cost and open items.** The gate has been open one day past its date. Four items named
when this entry was written (the treatment of 20 April 2020, which bootstrap to rely on,
the window the model carries forward, and the OPEC basket file) were settled on the same
day in D-043. What is still open, the verdict below and the `g2-replication` tag among it,
is registered in `errata.md` sections 2 and 4.

**Verdict (the author's):** **Pass.** Recorded on 19 October 2026 at the author's instruction,
one day after the gate's date, following a comparison with the published values. All five
written conditions hold on both estimation windows, read as D-007 sets them (matched on one of
the two windows, both reported). The basis: rank one at 5% on both windows; $\alpha$ for Shanghai
0.4253 on the full window and 0.4202 on the training window against the published 0.419, in the
band [0.177, 0.661] and significant in all six dollar cells; $\alpha$ for Brent and WTI
insignificant in every one of the twelve results (smallest $p$ 0.41); $\sum\beta$ reported
($-0.0360$ on the training window against $-0.0384$); the reconciliation done (D-036 to D-038).
The training window tracks the published numbers more closely than the full window (the $r = 0$
statistic is 35.78 against 35.51 published, and 43.80 on the full window), so that is the
window the published table most likely reports. The caveats that stand are the lag order chosen
with the result in view, the narrow full-window rank margin (15.16 against 15.49), and Shanghai
standard errors a little below the published 0.121; they are registered in `errata.md` section 2.
The tag `g2-replication` is created on the merge commit of the pull request that carries this line.

### Errata (19 October 2026, S3 review)

The review of the Sprint 3 work re-read this entry against the committed tables. The Pass is
the author's and stands; nothing above changes its wording. Four statements need the facts
beside them, and one wording about the tag needs correcting.

- **Lag order.** SIC picks zero lagged differences on the full window (USD levels), where the
  trace test finds rank two: the $r \le 1$ statistic is 20.2593 against a critical value of
  15.4943. On the training window SIC picks one lagged difference. The headline of two lagged
  differences is the AIC choice on the full window and neither criterion's on the training
  window. Rank one on the full window exists only at that order, where the margin is 0.33
  (15.1649 against 15.4943); at zero and one lagged differences the full window gives rank two.
- **The anchor cell under a bootstrap.** For the weekly forward-filled cell, the Gate 2 anchor,
  the chi-squared $p$ is 0.0011, the bootstrap with independent resampling gives 0.0040 and the
  bootstrap at block length 20 gives 0.0950 (`T23_alpha_robustness.csv`, check `bootstrap`,
  Weekly, Replication, Forward-filled). Block 20 is the length that D-043 says leads, so at the
  leading bootstrap this cell does not reach 5 per cent. The two bootstrap values are to be quoted beside the chi-squared one.
- **The spread constant.** Ours is $-0.7575$ on the full window and $-0.2016$ on the training
  window, against the published $+0.4322$ (`T09_vecm_replication.csv`, `spread_constant` and
  `ffr_constant`). The constant is not among the five conditions, and this entry did not report
  it. One review claims that a projection reproduces 0.4322 (computed 0.4329); that is not
  verified here, and D-035 says the published constant cannot be reproduced.
- **"Smallest $p$ 0.41".** The figure for the Brent and WTI results, here and in the verdict, is
  the likelihood-ratio $p$ (0.412). The smallest $t$-test $p$ over the same twelve results is
  0.364. Both are insignificant, so the condition holds either way.
- **The tag.** The verdict's last sentence says the tag is created on the merge commit of the pull
  request that carries it, as if it existed. The merge commit is `e03bba1`; for the tag
  `g2-replication`, the author reports an annotated tag on `e03bba1` in a local clone; it is not in this repository (origin has only `g1-data`) until the author pushes it.

## D-043 — Four decisions owed at Gate 2: the one day, the bootstrap, the window, the extra data (THS-40, 2026-10-19)

**Decision.** On the morning of the 19 October meeting the author decided the following. None changes a pre-registered rule, and none changes a table or a number, so no output was regenerated.

1. **20 April 2020 is kept, and every estimate that spans it is reported beside the one
   without it.** This is D-016's treatment of the thesis's own panels, confirmed. The
   FFR-faithful panels, which drop the day, stay the Gate 2 anchor. Rejected: dropping
   the day (it would reverse D-016 and let the finding rest on removing one print), and
   an impulse dummy (a new parameter, new critical values and a departure from FFR, none
   of it pre-registered). The weekly result still depends on the day, so both columns are
   needed wherever a weekly estimate spans April 2020 (T10, T9 pre-war file and the
   headline comparison across the closure).
2. **The bootstrap at the pre-registered block length leads, and independent resampling
   is reported beside it.** `config.BLOCK = 20` is unchanged. Block 20 is conservative
   here: Shanghai is significant in 3 of 10 cells against 9 of 10 under independent
   resampling (D-038), and on simulated data the block inflates the null distribution.
   Rejected: leading with independent resampling (overrides a pre-registered setting and
   ignores the residual autocorrelation found in 11 of 30 equations), and reporting both
   with no lead. A different block length would be a change to the pre-registration and
   is not made.
3. **Two windows, by role.** The replication window (26 March 2018 to 30 June 2023, 273
   weeks, with the 221-week training window ending 30 June 2022) is the fidelity anchor
   and carries Gate 2. The pre-war window (26 March 2018 to 27 February 2026) is the
   baseline for the break comparison, as PROPOSAL section 6.5 names it for the pre-break
   VECM and TAR. Cost: two baselines to explain, and the pre-war trace test finds full
   rank in 15 to 17 of 17 dollar specifications while one relation is imposed (D-041), a
   standing caveat on every pre-war coefficient.
4. **The OPEC basket is not chased, and the nine-series system stays untested.** This
   supersedes the part of D-039 that added the basket as a fourth series; the four-series
   stage is not built and N stays 3. Wind or Datastream access is a question for the
   supervisor on 19 October, not a plan; no licensed data is to be committed in any case.
   Cost: the reconciliation stays a three-series result (limitations, nine-series entry),
   and the explanation by composition stays untested.

What is still open, and the writing now owed, is registered in `errata.md` section 2.

## D-044 — The 19 October vintage, and four tidy-ups the author asked for (THS-40, 2026-10-19)

**Decision.** The author asked for a last pull of the data before the freeze and adopted it.
`data/raw/2026-10-19/` holds Brent, WTI, Shanghai SC (main and every contract) and the yuan
rate, all identical byte for byte to the 7 October vintage, and the two FRED spot series,
which gained their 30 September row. The older vintages (27 September, 4 October, 5 October
and 7 October) were deleted with their manifest rows, and so were the older telemetry folders
under `data/log/`. The frozen archive `raw-2026-10-07.zip` and its manifest row stay as the
record; it is not a freeze of the new vintage, and `src.freeze` was not rerun. A full
`src.run_all` from the new vintage changed no analysis output: `numbers.json` and every table
the analysis reads came out as before, the only difference being T01, where the spot series
now end on 30 September with one more row each (the spot series are robustness-only).
`thesis.pdf` was rebuilt, and only the page holding T01 differs.

**Four tidy-ups, each at the author's choice from options.**
1. Five `.gitkeep` files were removed from folders that now hold content (`tests`,
   `notebooks`, `reports/thesis`, `figures`, `tables`). `data/log/.gitkeep` stays, because
   `.gitignore` un-ignores it on purpose (D-012).
2. The local copy of Weiner (1991) was renamed from `0_` to `00_`, so that it shares the number
   of its summary, as the folder's naming rule requires. Two documents that named it were updated.
3. The task list of the 10 October review was removed from the tree: it was a task
   assignment, completed, and a task list belongs in Jira.
4. The two tables that shared a number were renumbered, because the plan assigns every number
   from T1 to T21: `T09_vecm_prewar.csv` is now `T22_vecm_prewar.csv` and
   `T10_alpha_robustness.csv` is now `T23_alpha_robustness.csv`. Contents are unchanged. D-037
   and D-041 are append-only and still use the old names for the same files.

**Cost.** The plan's own table list (T1 to T21) was not edited; it now has two tables beyond
it, T22 and T23, and the figure F9 is beyond F8 likewise.

**Review of this change (19 October).** A seven-point review of the uncommitted work found: a
notebook still reading the old robustness file name (now caught by a test that every table file
named in code, notebooks and Typst exists), statements that table numbers stop at T21, open-item
lists that belong in the errata register, typed dates and counts and first-person wording in the
supervisor pack, and the pack missing from the file map and the commands. All were fixed before
commit; D-042 and D-043, still unmerged, were trimmed to point at `errata.md` section 2.

**The pack's place (19 October).** The supervisor pack was first built beside the overview slides,
with its source in `reports/thesis/`. Neither place fits (one holds the slides and their script;
`thesis/` holds what the manuscript loads), so the author chose a separate folder with one dated
folder per meeting.
The source is compiled with `--root reports` and reads the thesis by absolute path; the rebuilt PDF
is byte-identical to the earlier one.

## D-045 — The "I(0)" outcome of the unit-root rule is approved (THS-40, 2026-10-19)

**Decision.** The author approved reading a series as I(0) when all three of ADF, Phillips-Perron
and DF-GLS reject the unit root at 5% and KPSS does not reject stationarity. D-008 states the
I(1) outcome (the three fail to reject and KPSS rejects) and calls every other combination
"ambiguous"; its text does not say what the mirror-image combination is called. That outcome has
appeared in the thesis's own panels, and Chapters 5 and 6 disclose the reading as an extension.

**Basis.** The extension changes the label of a case D-008 already sent to "ambiguous", it
follows the same logic as the I(1) rule (all three tests that share the unit-root null agree, and
the test with the reverse null agrees with them), and it was disclosed before it was approved.
No pre-registered rule changes in meaning: the I(1) condition, the lag rule, the rank rule and
the headline test are as written in the pre-registration. No code changes, and no table, figure or
number moves.

**Cost.** The rule now has one more named outcome than the pre-registration spelt out, so a reader
comparing the thesis with D-008 alone finds an outcome it does not list; this entry is the record.
What the thesis does with the five series whose verdict is "ambiguous" is not settled here and
stays open in `errata.md` section 2.

## D-046 — The Sprint 3 review and its hygiene fixes (THS-40, 2026-10-19)

**Decision.** The Sprint 3 review produced twelve hygiene findings
and seven larger issues. The twelve hygiene findings were fixed in one pull request:
the stale records in `errata.md` and the sprint retrospective, the tag wording, the corrected pack caption and
the pack's Gate 1 sentence, the README map and the limitations bullet, the `#cnt` guard comments
and the stale architecture text, the F09 labels and its dedicated colour constants, a test pinning
the pre-war claims in the results prose, the D-042 Errata and D-045, the citations and test moves,
and the register of deferred writing. The Gate 2 Pass is unchanged. Issues A and B are stated as
facts under D-042; issue F is D-045; issues C and D (size and power, placebo split, roll-adjusted
reconciliation arm) are planned for Sprint 4 and not started here; issues E and G are writing
tasks, registered in `errata.md` section 2.

**Basis.** Each fix was written against a failing check and shown to pass, and the new tests were
shown to fail when the code they pin is broken. The fix list's own check script moves from 25
failures to none.

**Cost.** The F09 forest was re-rendered from the committed T10 and not by a full stage run (the
working copy used had no `data/raw`), so T23 and `numbers.json` still need one full `uv run -m src.run_all`
on the author's machine. Both captions that named the old colour (the pack and `ch6.typ`) now say reddish purple.
`pack.pdf` and `thesis.pdf` were not rebuilt, because the machine used had no Times New Roman and Typst
would have typeset them in a fallback font; `tests/test_thesis_pdf.py` fails until the author
rebuilds both. The
`g2-replication` tag is described as the author reports it: it is not in the repository.

**Closed out, 2026-10-21 (on the author's machine):** `uv run -m src.run_all` ran against the
19 October raw vintage. `T23_alpha_robustness.csv` and `T10_alpha_reconciliation.csv` moved only
by bootstrap jitter (largest absolute difference 2.7e-14) and were restored to their committed
values; `numbers.json` and F9 did not change. `thesis.pdf` and `pack.pdf` were rebuilt with Times
New Roman and the pinned timestamp; both PDF tests pass (312 tests, 0 skipped).

## D-047 — Gregory-Hansen in `core_lib`: what it does, what it does not, and how it was checked (THS-42, 2026-10-22)

**Decision.** `core_lib/gregory_hansen.py` implements the Gregory and Hansen (1996) test of no
cointegration against cointegration with one break, in the three models of the proposal: a level
shift (C), a level shift with a trend (CT) and a regime shift in the intercept and the slopes
(CS). For each break from 15 to 85 per cent of the sample it fits the regression by least
squares and takes `arch`'s ADF (no deterministic terms, lags fixed or chosen by BIC at each break)
and Phillips-Perron `Zt` statistics on the residual. The statistics are the infima over the
breaks, each taken at its own break, and are compared with the 5 per cent value of the model's
own column of Table 1. The whole search path is returned, so THS-43 can report every break
tried and not only the winner. Three choices inside that:

1. **Two regressors only.** The critical values are held for three series (one normalised on,
   two regressors), the case the thesis has. Any other number of series raises an error. Only
   that panel of Table 1 was checked against the held reprint (below), and an unchecked value
   would be worse than no value.
2. **Both statistics, every model.** The pre-registered rules do not name one statistic or one
   model, and the simulations below show why that matters: under a regime shift the C and CT
   models and the `Zt` statistic behave differently from CS and ADF (next paragraph). THS-43
   reports all three models and both statistics, and a verdict is read from the model that matches
   the question: a break in the slopes is a CS question.
3. **No change to a pre-registered rule.** Nothing in the pre-registration moves; Gregory-Hansen
   dates the relation and is not the headline test.

**Basis.** The tests plant a level shift and a regime shift at row 100 of 200 and unrelated
walks, and the method finds, rejects and fails to reject as it should; the statistic at one break
equals the ADF of an independently built least-squares residual for C, CT and CS; and six planted
bugs (supremum for infimum, a Dickey-Fuller critical value, no slope interaction, no trend,
no trimming, an off-by-one dummy) each fail a test. Two findings came out of the simulations and
changed what is asserted. First, under a regime shift the C and CT models still reject in about
half of the draws on the ADF statistic (7 and 9 of 20 in notebook 08's draws, and 10 of 20 for C
in the test's own), but not never, so the test asks that CS be more negative than C in every draw
and not that C never reject. Second, `Zt` rejects far more often than ADF when the model is wrong
(17 of 20 against 7 and 9 of 20 in notebook 08), so a `Zt` rejection under C or CT is weaker
evidence. Size was measured separately on unrelated walks at 200 rows: ADF* rejected between 3.3
and 5.3 per cent and `Zt*` between 4.0 and 7.3 per cent over 150 draws per model (notebook 08, all
inside the 95 per cent band for a true 5 per cent), and 4.0 to 5.3 and 5.0 to 7.3 per cent over 300
draws in an exploratory run. That supports the 5 per cent column of Table 1 for two regressors in
particular.

The nine critical values were also checked against the print. The Gregory and Hansen (1996)
reprint is held locally (D-032), and an earlier draft of this entry and of its errata item wrongly
said it was not. On 22 October, OCR of page 109 (rendered and read locally, nothing committed, the temporary files
deleted, and only the table's numbers and a row label printed, never the page) showed the "m=2
ADF*, Z*" panel carrying all nine values in the rows of the three models.

**Cost.** The 1 and 10 per cent values were not checked by simulation, and the OCR did not recover
Table 1's column headings, so the assignment of values to the 1, 5 and 10 per cent columns rests on
the order within each row (`errata.md` section 3); the author can confirm it by eye on page 109.
Size and power are shown at 200 rows
with white-noise shocks and a stationary AR(1) error; the post-break window is 147 daily and 29
weekly observations, where power will be lower, and the real series have heavy tails and
volatility clustering that none of this tests. The test file takes about a minute because every
case is a simulation, which is the slowest file in the suite. One model on the full daily panel
(1,921 rows) takes about 9 seconds and on the weekly (375 rows) about 1, so THS-43 is cheap.
The break row is a point estimate with no interval; Bai and Perron (THS-44) supply those.

### Errata (2026-10-23, code review of PR #73)

The Cost paragraph above forecasts that THS-43 "is cheap" from one model taking about 9 seconds on
the daily panel. That held for one model. The THS-43 grid is 60 runs for each frequency and the
stage takes about 8 minutes (D-048). No result changes.

## D-048 — Gregory-Hansen results: the grid, what T11 cannot say, and what it found (THS-43, 2026-10-23)

**Decision.** `src/breaks.py` runs the Gregory-Hansen test (D-047) on the thesis's own two panels
over the full sample, `config.START` to `config.CUTOFF` (2,068 daily and 404 weekly rows), and
writes every row to T11 with no winner picked. The grid is frequency (daily, weekly); calendar,
with 20 April 2020 kept and dropped (D-043); Shanghai in dollars and in yuan in levels, and in
dollars in logarithms, which exist only with the day dropped because WTI is negative on it; the
three models (C, CT, CS); and the ADF lag rule, BIC at each break or fixed at 1, 2 and 4. Each
row carries both statistics, the 1, 5 and 10 per cent critical values, the break each statistic
chose as a date, the lag used, the share of breaks tried whose statistic is below the 5 per cent
value, and the search range. Three choices inside that:

1. **Brent is the series the others are regressed on.** It is the replication's spread (Brent less
   Shanghai and WTI) and the first column of every other stage. The statistic is not invariant to
   this and the other two orderings are not run. The headline row is dollars, levels, the day
   kept, BIC.
2. **The closure is outside the search and the table says so.** The 15 per cent trimming of
   Gregory and Hansen's Table 1 puts the last break tried at 25 June 2025 daily and 30 June 2025
   weekly, and the rows from 2 March 2026 (147 daily, 29 weekly, about 7 per cent) lie after it.
   `range_first`, `range_last` and `post_rows` are in every row and the range edges are published
   as scalars, so the thesis states the limit and does not have to be reminded of it. A smaller
   trimming was not tried: the critical values are Table 1's, for this trimming only.
3. **No pre-registered rule changes.** Nothing in the pre-registration moves. A rejection is not
   evidence about fragmentation and a failure to reject would not have been (the alternative is
   cointegration with one break).

**Basis.** On the committed T11 (120 rows, 55 scalars, `uv run -m src.run_all --stage breaks`):
every row rejects at 5 per cent on both statistics, the weakest ADF statistic by 0.21 below its
critical value. The cause is not a fault: the plain regression residual with no break already
has a lag-1 autocorrelation of 0.74 to 0.89 daily and an ADF statistic of about -8 to -10, and an
AR coefficient of 0.89 over 2,000 observations gives a statistic near -11, so the statistic is
large because the sample is. The consequence is that the dated minima say little: in every
daily cell the ADF statistic is below the 5 per cent value at every break tried, and 86 of the
120 ADF minima (64 of 120 for `Zt`) fall within 60 days of an edge of the range, mid-July 2019
or the end of June 2025. The weekly cells with the day dropped are the nearest the line: in the weakest row only 3 per
cent of the breaks tried reject, in four rows fewer than 10 per cent and in 14 fewer than half. The day kept moves `Zt*` to about -28 daily,
against about -13 to -15 with it dropped (dollars, levels), because one day's residual is a spike that is gone the next.
The stage has 15 tests on synthetic panels, including a planted break dated within a month of
where it was put and an unrelated system not called cointegrated, and eight planted bugs (the
trimming, the series order, the calendar, the sample end, the headline flag, the count after the
closure, the yuan arm and the verdict direction) each fail a test. Notebook 09 redoes the plain
regression and four of the paths by hand and checks them against T11.

**Cost.** The stage takes about 8 minutes (8 minutes 9 seconds on the author's machine, almost all
of it the daily BIC searches), which a full `run_all` now carries; the grid was the author's choice
and could be narrowed in `breaks.py` if that is too slow. The critical values are asymptotic and
the simulation behind their 5 per cent column was at 200 rows, whereas these samples have 404 and
about 2,000. Brent is the only normalisation, and the dated minima are not break estimates with
intervals: Bai and Perron (THS-44) supply those, and the comparison with the chronology and the
roll table is THS-45. The open point on Table 1's column headings (errata section 3) still stands.

## D-049 — Bai-Perron on the pre-war spread: the design, what it found, and why BIC alone cannot be read (THS-44, 2026-10-23)

**Decision.** `core_lib/bai_perron.py` and the second half of `src/breaks.py` look for up to five
breaks in the *mean of the pre-war spread* and write T12 (the breaks of the BIC-selected partition
with 90 per cent intervals) and T24 (every number of breaks from 0 to 5 with its sum of squares, BIC,
sup-F statistic, simulated critical values and dates), with 52 `bp_*` scalars. T24 is not in the plan's
list and takes the next number after T23. Six choices inside that, the first three the author's:

1. **The series is the spread, not the cointegrating regression.** The spread is Brent less the
   least-squares relation on Shanghai and WTI fitted to the rows up to `config.PREWAR_END` in each cell
   and evaluated on every row (`src/spread.py`), so the rows after the pre-war window are out of sample.
   It is stationary, so Bai and Perron's theory and Bai's break-date intervals apply; the regression
   itself, with integrated regressors, needs Kejriwal and Perron's theory, which is not implemented. A
   shift in the spread's mean after the window is the pre-war relation failing to hold.
2. **Trimming of 15, 10 and 5 per cent.** 15 per cent and a maximum of five breaks are pre-registered.
   They cannot isolate the closure: a regime of 15 per cent is about 310 daily rows and 60 weekly, against
   147 and 29 after 2 March 2026. At 5 per cent (103 and 20 rows) it can. All three are reported, as the
   rule to report every specification searched asks.
3. **Critical values are simulated.** The Bai and Perron (2003) tables are not held. The sup-F values come
   from 2,000 (`config.N_BOOT`) draws of 300-row noise per trimming, seeded from `config.SEED`; the interval
   quantile (about 7.7 for a 90 per cent half-width) is integrated from the closed-form density of the argmax
   of a two-sided Brownian motion with drift and agrees with a direct simulation of it.
4. **sup-F is scaled by a long-run variance and BIC is not trusted alone.** The statistic of no break
   against `l` breaks is divided by `l` and by an AR(p) estimate of the long-run variance of the residuals.
   BIC assumes uncorrelated errors; T24 carries both and the dates for every number of breaks, so a reader
   can see where a few well-supported breaks sit. The sequential tests of `l` against `l + 1` are not run,
   because their critical values depend on where the regimes fall.
5. **A constrained break and a useless interval are flagged and not counted.** A break next to a regime of
   exactly the minimum length (`at_range_edge`) is forced against the trimming and the limit theory of its
   interval does not hold; an interval that runs into either end of the sample (`ci_clipped`) fills the
   sample and locates nothing. `bp_closure_ci_<t>` counts neither. On the committed data 14 intervals hold the date: 7 are pressed against the
   minimum regime and are removed, none is clipped (the one clipped interval, in 2018, does not hold it), and 7, in
   7 cells, are counted. So the edge rule decides the count and the clipping rule guards a rerun.
6. **No pre-registered rule changes.** The pre-registration is as written; Bai and Perron date breaks and
   are not the headline test.

**Basis.** The search equals brute force over every partition of short series; planted shifts are found
and BIC counts them; a 90 per cent interval covers a planted break 92 to 97 per cent of the time; and 25
tests plus 17 planted bugs in the search, the sup-F test, the intervals and the reported order, 4 tests and
4 planted bugs in the spread and 15 stage tests with 15 planted bugs in the T12 and T24 construction each fail
a test. On a
persistent series with no break at all, BIC finds one in 58 of 60 draws at an autoregressive coefficient of
0.8 and in 60 of 60 at 0.9, while sup-F scaled by the long-run variance rejects in 6 and 8 of 60 (3 is the
nominal 5 per cent, so it is somewhat oversized) and sup-F scaled by the plain variance in 58 and 60. On the
committed T12 and T24 (24 cells, 107 breaks): BIC selects four breaks in 13 cells and five in 11 (the maximum, so the count is censored there: `bic_at_cap`,
`bp_bic_at_cap`), and sup-F rejects no break against at least three in every cell and against all five in 21, so the mean of the
pre-war spread is not constant over 2018 to 2026. **Only the 5 per cent search sees the closure:** at 15
and 10 per cent no break lies within 60 days of 2 March 2026 (0 of 32 and 0 of 37); at 5 per cent a break
does in every one of the 8 cells (8 January to 30 March 2026); in 7 the interval (77 to 119 days) holds the
date and is neither constrained nor clipped (in the eighth, the daily day-kept yuan cell, a 54-day interval
ends a month before it), and the shift is upward in all 8, 2.4 to 4.3 dollars per barrel. Notebook 10 redoes the spread, the BIC simulation, the headline sequence and the closure counts and
checks them against the tables.

**Cost.** BIC at five breaks in a persistent series says little about the number of breaks, and a break near
2 March 2026 is one of up to five in a spread that wanders and whose standard deviation after that date is about twice its earlier value (1.7 to 3.5 daily with the day dropped,
notebook 10), so it is a statement about the spread's mean and not about adjustment (T15) or fragmentation (the
threshold test, the pre-registration). The spread is the static pre-war regression and not the VECM's, and its coefficients are descriptive with no
standard error (the ordinary one is not valid for a regression of integrated series); a break row is the first row
of the new regime, which is Bai's date plus one, and the interval is centred on it; T24 carries the long-run
variance and the autoregressive order chosen for each partition (1 to 6 on the selected rows); the
intervals assume one long-run variance for all regimes and are conditional on the number of breaks; the
simulated critical values use 300 rows; and the stage adds about 20 seconds to the 8 minutes of T11.

### Errata (2026-10-25, audit of THS-44 and THS-45)

An independent rebuild of D-049's results (D-054) agreed with them and changed no number in T12, T24 or the
Bai-Perron scalars that the prose quotes, but two statements above need the facts beside them.

- **"x2.0 earlier (1.74 to 3.48)"** is the day-dropped cell. In the headline cell, with the day kept, the
  standard deviation of the spread goes from 1.95 to 3.72, a ratio of 1.91; the day-dropped cell gives 1.74 to
  3.49, a ratio of 2.01. "About twice" holds for both.
- **A break within 60 days of 2 March in every 5 per cent cell** was stated without the rate at which the search puts one
  there when nothing moved. That rate is 8.6 per cent in the daily dollar cell and 1.6 per cent in the weekly one when the
  noise is as before the closure, and **43 and 15 per cent** when it is as loud after the closure as the data show (2.4 and 2.1
  times), against 95 per cent when the estimated shift is real (T27, D-054). A break near the date is therefore 11 (daily)
  and 59 (weekly) times as likely under the estimated shift as under no shift with unchanged noise, but only 2.0 and 5.4 times
  as likely as under no shift with the observed rise in volatility. The eight cells are one dataset. The shift is
  also not independent of the baseline: against the last 250 rows it is +$2.47 (z 3.1 to 3.3) and against all pre-war rows
  +$1.30 (z 1.7 to 1.8), because the spread sat at -1.6 in 2025 (T26).
- **"The simulated critical values use 300 rows"** stands, but the draws behind them were 2,000, and the 5 per cent
  value had a Monte Carlo standard error of about 0.15. They are now 10,000 draws (`breaks.BP_CV_DRAWS`): the 5 per cent value for
  one break moves from 8.38 to 8.45 (15 per cent trimming) and from 9.37 to 9.34 (5 per cent), no sup-F decision changes, and the length of
  the simulated series does not matter (the same values at 300 and 2,000 rows). The audit first read the old values as about 3 per cent
  low from two independent runs of 2,000 and 4,000 draws; that was sampling noise, and this note withdraws it.

## D-050 — The detected breaks against the chronology and the roll table: T25, F4 and what the comparison can say (THS-45, 2026-10-24)

**Decision.** A new stage, `src/breakcompare.py` (after `breaks` in the registry), compares every break
the thesis has found with the chronology and the roll table and writes T25 (119 rows) and F4, with 11
`bc_*` scalars. T25 is not in the plan's list and takes the next number after T24. The author chose four
things, and nothing pre-registered changes:

1. **Every break, not the winners.** The 107 breaks of the BIC-selected partitions in all 24 Bai-Perron
   cells (T12) and the dates the Gregory-Hansen search picks in its headline cell (T11, `ADF*` and `Zt*` for
   each of the three models, 12 rows). The report-every-specification rule of the pre-registration applies.
2. **The chronology is T5's candidate dates only.** There are four (28 Feb, 2 Mar, 8 Apr and 18 Jun 2026),
   taken from `chronology.candidate_dates`, so no uncited row enters the thesis. Each break is measured from
   the nearest, signed (positive when the break is after the event), and is *near* it within 60 days (the
   figure of D-049). T5 holds only 2026, so a break before it is not a match; its distance is still
   shown (from 89 days, for eight 10 per cent breaks in late 2025, to over two thousand), so the table does
   not claim more than it holds. The count of matches depends on the 60 days: at 90 two of those eight would count (the weekly ones, at 89), and at 96 all eight.
3. **The roll check reports its base rate.** Per break: the days to the nearest roll date in T2 (any of the
   three series), whether the break lies in a roll window, and the share of the cell's own rows that do.
   The windows are about two weeks around each expiry and the three series roll in different months, so they
   cover 84 per cent of the daily rows and 81 per cent of the weekly ones.
4. **F4 is the daily headline cell.** The spread (dollars, day kept), the 5 per cent breaks with 90 per cent
   bands and the mean of each regime, the 15 and 10 per cent breaks as markers, the candidate dates and a rug
   of roll dates; a lower panel on the last 270 days, because the closure is a few pixels of the whole sample.

**What it found.** Eight of the 107 Bai-Perron breaks lie within 60 days of a candidate date, and they are
the eight 5 per cent cells, one in each: none of the 15 or 10 per cent breaks is, though eight of the 10 per
cent breaks, in 1 December and 24 to 26 November 2025, lie 89 to 96 days before 28 February, just outside the 60,
and none of the 12 Gregory-Hansen dates is (2019 to 2022, 1,300 to 2,400 days from the nearest 2026 event). In the daily dollar cell the
break is 17 March 2026, 15 days after the closure, with an interval that holds 2 March; the weekly dollar cells
put it 23 or 30 March, 9 to 16 days before the ceasefire of 8 April; in the two daily yuan cells it is 8 and 16
January, 51 and 43 days before 28 February, and in the weekly yuan cells 23 March (16 days before 8 April) and 9
February (19 days before 28 February). Seven of the eight intervals hold their nearest candidate date
and are neither pressed against the minimum regime nor clipped by the sample (`bp_closure_ci_t05` counts the
same seven); the eighth, the daily yuan cell with the day kept, does not. Every break is within 9 days of some
roll date (median 3), 100 of the 107 Bai-Perron breaks and 10 of the 12 Gregory-Hansen dates are in a roll
window, against a base rate of about 82 per cent, and 6 of the 8 near an event are.

**What it does not say.** (a) A break near a candidate date is a break in the *mean of the spread*, and the
pre-registered BIC over-selects (D-049), so the match is one of up to five breaks and is not evidence that the
event moved it, still less that adjustment changed or that the market fragmented. (b) The four dates lie within
a few weeks of each other and a 60-day window around them covers about 230 calendar days of the sample, so a
match is not hard to get. The absence of one for the 15 and 10 per cent searches and for Gregory-Hansen says
little either way: they cannot place a regime as short as the 147 daily rows after 2 March (D-048, D-049), and the
nearest the 10 per cent search comes is late 2025, outside the 60 days only by 29 to 36 of them. (c) The roll check cannot rule a roll in or out by position: the windows cover most
of the sample, so a break is inside one nearly whatever caused it, and the one excess (93 per cent against 82)
is not independent evidence, because the same date recurs across cells. It does not show the 17 March break is
a roll artefact, and nothing in T25 shows that it is not. What would show it is repeating the search on a
series adjusted for roll gaps, or splitting by the size of the nearest roll's gap; neither is done.
(d) F4's bands for the earlier breaks (2019 to 2023) are wide, up to about three years, and overlap, because the
spread is persistent; they locate those breaks poorly and are drawn as they are.

**Basis.** 17 tests with 15 planted bugs in the nearest-date arithmetic and its sign, the inclusive window
ends, the base rate (over the cell's own complete rows), the near threshold, the interval test, the Gregory-Hansen
row selection, the scalar filters and the regime means each fail a test; F4 was rendered and read; the
documentation counts are pinned by `tests/test_repo.py`.

## D-051 — The notebooks renumbered into the order of the project (THS-45, 2026-10-24)

**Decision.** Notebooks 04 to 14 were renumbered so that the numbers follow the order of the project, which
is the order of the stages in `run_all` and of the sprints, instead of the order in which they were written.
Notebooks 01 to 03 keep their numbers. The notebooks are Jupyter files that nothing imports, so the change is
a rename (`git mv`, so each file's history follows it), the title and cross-references inside each notebook,
three test docstrings that cite one by number, and the two notebook lists in the project documentation.
The reason is that three notebooks (descriptives, chronology and the pre-war model) were added late for stages
that sit early in the order, and numbers 12, 13 and 14 for them put a Sprint 2 stage after a Sprint 4 one.

| Now | Was | Stage | Issue |
|---|---|---|---|
| 04-descriptives | 12 | `descriptives` | THS-26 |
| 05-chronology | 14 | `chronology` | THS-28 |
| 06-unit-root-suite | 04 | `unitroot` | THS-33 |
| 07-var-lag-johansen | 05 | `johansen` | THS-34 |
| 08-vecm-replication | 06 | `vecm` | THS-35 |
| 09-alpha-reconciliation | 07 | `reconcile`, `alpha_checks` | THS-36 |
| 10-prewar-vecm | 13 | `prewar` | THS-38 |
| 11-gregory-hansen-simulation | 08 | `core_lib.gregory_hansen` | THS-42 |
| 12-gregory-hansen-results | 09 | `breaks` (T11) | THS-43 |
| 13-bai-perron-results | 10 | `breaks` (T12, T24) | THS-44 |
| 14-break-comparison | 11 | `breakcompare` | THS-45 |

**What was not changed.** This log is append-only and entries are cited by number, so **D-0xx entries before
this one still cite the old numbers**: "notebook 06" in D-0xx meant the VECM replication (now 08), "notebook
08" the Gregory-Hansen simulation (now 11), "notebook 09" and "notebook 10" the results of T11 and of T12
and T24 (now 12 and 13). Read an older citation through the table above. Nothing computed changed: no stage,
table, figure or number.

**Cost.** A reader who finds an old number in a commit message or an older entry must come here. A new
notebook for an early stage will, again, either take the next number out of order or move the later ones.

## D-052 — Notebooks are committed with their outputs (THS-45, 2026-10-24)

**Decision.** The author asked for the executed notebooks to be merged with their cell outputs. Until now the
`nbstripout` git filter removed outputs at every commit, so only code and prose reached the repository
(D-012's reasoning: "a result shown only in a cell is lost; markdown survives"). `.gitattributes` no longer
applies that filter to `*.ipynb` (the `*.zpln` line is unchanged), and the project documentation
says so. All 14 notebooks were executed top to bottom on `main` at `a614420`, in project order (D-051), with no
error cell, and committed with their outputs and figures: about 2.8 MB, and no absolute path or email in any
output. The rule that a notebook is never the source of a number in the thesis is unchanged; the outputs are
for reading, and each notebook still asserts its numbers against `uv run -m src.run_all`.

**Why the filter and not a one-off bypass.** Committing once with the filter bypassed would leave a trap: the
next `git add` of any notebook would silently strip its outputs, and the diff would show them deleted.

**Cost.** (1) The saved outputs are a snapshot. If a stage's tables change and the notebook is not re-run, the
repository shows output that the code no longer gives, and nothing checks that; the rule for
notebooks is to re-execute and commit the notebook with the stage. (2) Every re-run changes the
file (outputs, execution counts, `kernelspec`, PNG data), so diffs are noisy and the repository grows by
roughly the size of the notebooks each time one is re-run and committed. (3) Entries before this one that say
outputs are stripped (D-012 and the entry that created the notebooks) describe the earlier rule.
**Fresh clones.** `nbstripout --install` also writes the filter into the clone's own `.git/info/attributes`, which
`.gitattributes` cannot override, so a clone that ran it would strip outputs at its next commit; the setup line in
the documented commands is now a warning against it, and in this clone the line was removed by hand.
**To reverse:** restore `*.ipynb filter=nbstripout` in `.gitattributes` and run
`uv run nbstripout notebooks/*.ipynb`.

## D-053 — An automatic check that a committed notebook is not stale (THS-73, 2026-10-25)

**Decision.** D-052 committed the notebooks with their outputs and recorded, as its first cost, that nothing
checked whether the outputs still matched the code. `src/provenance.py` and `tests/test_provenance.py` now do.
Every notebook ends with a cell that prints `provenance.stamp(files, prefixes)`: sixteen hex digits over the
content (and name) of the committed files it reads and the values of the `numbers.json` keys beginning with its
prefixes. The test reads that line from the saved outputs, recomputes it from the repository as it stands, and
fails, naming the notebook and the command to fix it, when they differ. It also fails for a code cell that was
not executed, a cell that saved an error, and a missing or repeated stamp. The 14 notebooks were re-executed so
that each carries its stamp. Nothing was rerun or changed in a stage, table or number.

**What each notebook lists.** A stage's notebook: the committed tables it rebuilds and compares against, and
its stage's key family (the tables are derived from the gitignored panels, which a test may not read, so a
change in the data shows up in them). Notebooks 01 to 03, which read raw data: `data/log/MANIFEST.csv`, which
holds the sha256 of every raw file, plus T2 and T3 and their keys. Notebook 11, which proves the
Gregory-Hansen method on simulated data, and the simulation in 13: the `core_lib` source file, so a change to
the method forces a rerun. Over-listing makes a notebook stale more often; under-listing hides a change.

**What it does not catch.** An edit to a notebook's own code cells that was not followed by a rerun (the old
outputs stay and the inputs have not moved); a change to an input it does not list; and it cannot tell a
change that matters from one that does not, so a table regenerated with noise in the last digit makes the
notebook stale. The last matters for T10 and T23, which regenerate with about 1e-14 of bootstrap jitter on every
full run: the committed copy is restored after a run (the standing practice), and the check is against the
committed copy, so it does not fire unless a changed copy is committed.

**Cost.** A change to `core_lib/gregory_hansen.py` or `core_lib/bai_perron.py`, even a docstring, makes notebook
11 or 13 stale, and notebook 11 takes about six minutes to rerun. A new notebook has to add the cell and choose its
inputs. The test is new work in `pytest -q` only in that it reads 14 notebook files (about 3 MB), not that it
runs one.

## D-054 — The audit of THS-44 and THS-45: what was re-derived, what it found, and the closure stage (THS-44, 2026-10-25)

**Decision.** Before THS-46 the author asked for the results of THS-44 and THS-45 to be checked again. They were
rebuilt with code that shares nothing with `core_lib` or `src` (NumPy and the csv module, brute force, and
`ruptures`' dynamic programme run with `uv run --with` and not added to the project), and what the audit found
was built into the pipeline at the author's choice: a new stage `closure` (T26, T27 and 26 `cl_*` keys), a new
`core_lib/mean_shift.py`, notebook 15, and a larger draw count for the critical values.

**What was re-derived and agreed.** The spread coefficients and sample sizes in all four cells; the search for 1 and 2 breaks
(daily) and 1 to 3 (weekly) against exhaustive enumeration, for every trimming and both calendars, with no difference;
the weekly search for 1 to 5 breaks against `ruptures`, with no difference; the BIC choice in all 24 cells; the sup-F
statistic and its long-run variance in 30 rows, to rounding; D-049's counts (4 breaks in 13 cells and 5 in 11, a break within
60 days of 2 March in all 8 of the 5 per cent cells, shifts of 2.37 to 4.29, intervals of 54 to 119 days); and T25 row for
row (0 of 119 differ) with its scalars. Not re-derived independently: the daily search for 3 or more breaks (the same code
is verified at 404 rows up to 5), the Gregory-Hansen dates, and the chronology's sources.

**What it found.** (1) A break near the closure is much weaker evidence than D-049 and D-050 suggested: T27, and the
errata under D-049. (2) The shift at the known date is about $2.5 (z about 3) against the last two years and about
$1.3 (z about 1.8) against the whole pre-war sample (T26). (3) The 90 per cent intervals are calibrated: when a shift is
real the interval holds the true date 93 per cent of the time (80 with the louder noise) at a median distance of 3 days. (4)
The critical values were not biased (the errata). (5) D-049's "x2.0" is the day-dropped cell.

**Choices.** The pre-war structure of the calibration is the 5 per cent partition's breaks that lie more than 180 days
before the closure, the noise an autoregression fitted to the residuals, the injected shift the one T26 estimates against
the last 250 rows (50 weeks), planted as a step from the mean of the last regime of that structure (which is not the
mean of the last 250 rows, so the simulated series is not one that T26 would measure at exactly that shift), and the louder noise the ratio of the post-closure standard deviation to the pre-war
residual one. 1,000 replications for each scenario, each with its own seed from `config.SEED`, so the table is the same
whatever the number of processes. The shift test uses Newey-West standard errors at 20 and 60 lags (4 and 12 for
weeks) and three baselines, and reports all six readings. The critical values are 10,000 draws at 300 rows, by the audit's
finding that the length does not matter and the draws do.

**A speed-up with no change.** `bai_perron.partitions` stores its cost matrix transposed so that the minimum runs along
contiguous memory: 283 ms to 114 ms per series of 2,068 rows, with bit-identical sums of squares and breaks on 30 random
series and all of its brute-force tests unchanged.

**Cost, and a forecast that was wrong.** The author was told 1 to 2 minutes for the calibration on 16 cores. It is about 4
minutes: a replication fills several arrays of 2,068 by 2,068 and is limited by memory, so more than 4 workers is no faster
(about 1.8 times one worker), and the default is 8. The stage adds about 4 minutes to a full run and the critical values
about 40 seconds. A new table of 8 rows depends on a simulation that is only as good as its noise model: it is gaussian
and has one change of level, so volatility clustering is not reproduced and the false-alarm rates are, if anything, low.

**Basis.** 40 tests (21 and 19 on the two modules, planted answers; 18 planted bugs, of which the first run caught 13 and
the other 5 led to the tests for the Bartlett weights, the order of the coefficients, the sign of the date error, the noise
ratio and the seeds, after which all 18 are caught); notebook 15 rebuilds both tables exactly, redoes the shift test by hand and
checks a fresh seed (within 1.2 standard errors).

### Errata (2026-10-26, review of the THS-46 prose)

A two-pass review of the chapters written from D-049, D-050 and this entry (D-056) found that the shift test of T26 was
being read against the wrong reference, and several things above need the corrected facts beside them.

- **"The shift ... is about $2.5 (z about 3) against the last two years and about $1.3 (z about 1.8) against the whole
  pre-war sample"** gives the right shifts and z, but a Newey-West z with 60 lags on the 147 rows after the closure is not
  normal: read against 1.96 it rejects 22 per cent of the time when nothing moved (18 per cent weekly at 12 lags), and 17 and 12 per
  cent at the shorter lags. T26's `p_normal`, under 0.01 for the recent baselines, was therefore too small. Against a reference
  simulated for each reading (`p_sim`) the shift against the last 250 rows (50 weeks) has p 0.044 and 0.062 daily and 0.045 and 0.066 weekly at the
  short and long lags, and against all pre-war rows 0.24 to 0.27: borderline against the recent past and not significant
  against the whole sample. A placebo at every pre-war date gives 3 per cent daily and 6 to 7 per cent weekly of dates with a z as large.
- **"The 90 per cent intervals are calibrated"** (93 per cent, 80 with the louder noise) stands for the quiet noise (93 and 96 per cent
  of the date held, daily and weekly), and with the louder noise is 81 and 88 per cent now that the post level is planted as observed.
- **The likelihood ratios of D-049's errata** (11 and 59 against unchanged noise, 2.0 and 5.4 against the observed noise) are 11 and
  57, and 2.0 and 5.2, with the post level planted as observed (T27). For the order in which the data bring the closure in (the best
  two-break partition has a break near it) they are 7.4 and 7.2 against the observed noise, which the first version of T27 did not report.
- **"Planted ... the injected shift the one T26 estimates against the last 250 rows"** was a step from the last regime's mean and not
  from the last 250 rows' mean, so the simulated series was not one T26 would have measured at that shift. T27 now plants the mean of
  the rows the data show after the closure.

## D-055 — The break-detection prose: where it sits, what it says and what it leaves out (THS-46, 2026-10-25, rewritten 2026-10-26)

**Decision.** THS-46 is written as two sections, and the Jira text ("Chapter 4 section 4.3", "Chapter 5 section 5.3") predates the insertion of
the Background chapter and no longer names them: **Break Detection** in the Methodology chapter (the two searches, the shift test at the known
date with its simulated reference, placebo and sub-windows, the simulation of the search, and the two checks on the premises; method only) and **Break
Dates** in the Results chapter (every result of T11, T12, T24, T25, T26, T27, T28 and T29 and F4). The author decided to report the
Gregory-Hansen results in Break Dates beside Bai and Perron's, so that one section holds every date the thesis finds, and to keep the budget at 2 pages
for each section with the tables in the text. A first draft written before the review of D-056 was rewritten against its tables: it had read the z of the
shift test against the normal and called the rise "not significant" without saying in which cell.

**What it says.** The closure is described through the shift test, not as "a break in all eight cells". The mean of the spread rose by $2.47 (daily) and
$3.22 (weekly) against the last 250 rows (50 weeks) and by $1.30 and $1.72 against all pre-war rows; against a reference simulated for each reading that
is borderline for the first (p 0.06 and 0.07) and nothing for the second (0.24 and 0.27); in dollars it is the largest rise at any pre-war date and the
only matches in z are one episode in 2020; the spread became 2.4 times as noisy after the closure (a 90 per cent interval of 1.6 to 3.4), which is why the z
is borderline; the shift is in the weeks after the ceasefire and not before; and a break near 2 March in the partition the criterion chooses is only 2.0
(daily) and 5.2 (weekly) times as likely if the mean moved as if nothing moved, against the noise as observed, where the best partition with two breaks does
better. Of the eight breaks near an event three precede 2 March, by 21 to 53 days. The spread is stationary by Phillips and Ouliaris in all cells and by Engle
and Granger in 7 of 8 at the Schwarz lag and 4 of 8 at the Akaike lag; the SC roll gaps do not produce the shift (the roll on 2 March has +1.96 per cent and
the later ones compound to +14.4), and only the SC leg could be adjusted. It says the results concern the mean of one constructed spread, and neither the speed
of adjustment nor fragmentation (the pre-registration), and what would refute the reading.

**Cost.** Break Detection is about 3 pages and Break Dates about 4.5 as laid out, against the 2 each the author set (the first draft was 1.8 and 2.7):
the new tables T26 to T29 are what the chapter now rests on, and what could be cut is listed in the pull request (the calibration table, the roll paragraph,
the sub-window sentences). The design constants of the method (the trimmings of 15, 10 and 5 per cent, five breaks, the baselines of 250 and 500 rows, the 180
days of the structure, the 60 days near) are written in the text and not published as keys, because they are choices and not computed values; every count
is a key, the shares and rates are read from T25 to T27 and T29 as the chapter's tables are (the repository rule that prose does no arithmetic on published
keys sends a derived value to the stage that owns it, and the likelihood ratios are now published by `closure`), and every claim typed about generated
data that no key carries is pinned by a test (`tests/test_repo.py`). Newey and West (1987) and Phillips and Ouliaris (1990) are added to `refs.bib` from the
references alone and have not been read, as the Bai and Perron papers have not (the literature review says so). Nothing in the analysis changed.

## D-056 — The review of the break-detection chapters: a calibrated reference for the shift test, five more checks, and what they found (THS-44 audit follow-up, 2026-10-26)

**Decision.** After the prose of THS-46 was drafted, a constructive and an adversarial review read it
against the tables and the code. They found no mis-quoted number and one error of inference in code merged under D-054, which was
reproduced before anything was built: the z of the shift test at the known date is oversized. The author asked for all ten items the
review produced on the code side to be built, in one pull request ahead of the prose, as follows.

1. **A simulated reference for the shift test** (`mean_shift.null_z`, `critical_value`, `calibrated_p`). Every row of T26 carries the 5
   per cent critical value of |z| (`crit_05`), the share of a reference beyond the observed z (`p_sim`) and the rejection rate of the
   normal rule (`size_normal`, 12 to 23 per cent at the headline readings); the normal p-value is kept as `p_normal` to show the
   difference. The reference is simulated for the row's own window, baseline mean path (regimes, for the all-rows baseline) and lags,
   with the noise scaled to the window's own spread, from 10,000 draws seeded from `config.SEED`. The test that was missing, the
   size of the test when nothing moved at the bandwidth the data use, is added with the others.
2. **The calibration of the search** (T27) is reworked. The level planted after the closure is the mean of the rows the data show,
   there are two noise scales (the ratio to the pre-war residual standard deviation, 2.4 and 2.1, and to that of the whole spread, 1.9
   and 1.8), the first with a 90 per cent stationary-bootstrap interval (1.6 to 3.4 daily, 1.3 to 3.1 weekly, so the rise in the noise
   is not a sampling accident), and a second statistic is counted: whether the best partition with two breaks has one near the date,
   the order in which the data bring the closure in (T24). **That statistic separates a real shift from none better than the one
   used before**: against the observed noise a break in the BIC partition is 2.0 (daily) and 5.2 (weekly) times as likely if the
   mean moved, and one in the two-break partition 7.4 and 7.2 times. The criterion uses the cap of five breaks in almost every series
   (4.98 on average daily), which is why its partition is the weaker statistic.
3. **A placebo** (`mean_shift.placebo_shifts`): the same statistic at every pre-war date with as many rows either side. Daily 3 per cent
   of 1,525 dates and weekly 6 to 7 per cent of 297 have a z as large as the closure's. The windows overlap and the sample holds about
   thirteen disjoint ones, and a real shift in the pre-war spread is in the reference, so the shares are rough and conservative: all 48 daily
   windows with a z as large as the closure's have their split between 10 September and 24 November 2020, one episode. In dollars the
   closure's shift is the largest on record: the largest pre-war pseudo-closure shift is $1.33 (September 2022), against $2.47 (T26,
   `placebo_share_shift` 0 in every row), so what is borderline is the z, in a spread that became 2.4 times as noisy, and not the size of the rise.
4. **Two sub-windows**: from the closure to the first candidate date after it in the chronology (the ceasefire) and after it, at a small
   bandwidth (5 days, 1 week). Before the ceasefire the shift is not distinguishable from zero (daily: z 1.3 on 26 rows, `p_sim` 0.56;
   weekly: z 0.3 on 5 rows, `p_sim` 0.84). After it the shift is larger (daily: $2.6, z 3.7, `p_sim` 0.054; weekly: $3.8, z 3.4,
   `p_sim` 0.010). The post-closure mean averages over the two.
5. **T28, a test of the stationarity of the pre-war spread** (Engle-Granger and Phillips-Ouliaris, `arch`), new stage `closurechecks`.
   The unit-root rule of the pre-registration is not used, because the critical values of a residual of an estimated regression are
   not Dickey-Fuller's, and no rule changes. With the lag chosen by the Schwarz criterion Engle-Granger rejects no cointegration in 7 of the 8
   cells at 5 per cent (the exception is the weekly yuan cell with the day dropped: -3.13 against -3.77, p 0.19), and Phillips-Ouliaris, which takes no
   lag, in all 8. **With the lag chosen by the Akaike criterion, as the pre-registration asks beside the Schwarz one, Engle-Granger rejects in only 4 of
   the 8**: the Akaike lags are much longer (8 to 23 daily, 3 to 11 weekly) and the statistics shrink (for example daily yuan day dropped -3.60, weekly dollar
   day dropped -3.74). So the stationarity of the spread is supported by one test whatever the lag and by the other only at the shorter lags. The tests
   allow no break, in a window in which T12 finds several, which lowers their power.
6. **T29, the shift and the nearest break with the SC roll gaps taken out.** SC's gaps are measurable (the two contracts' prices on the last
   day both are quoted); Brent's and WTI's are not (D-011: only continuous series are held), so **only the SC leg is adjusted** and an artefact in
   Brent or WTI is not excluded. The roll on 2 March carries a gap of +1.96 per cent and the six later rolls compound to +14.4 per cent, all upwards,
   so the unadjusted Shanghai level is inflated after the closure and the spread lowered. With the gaps out the shift against all pre-war
   rows is larger ($2.24 daily, $2.96 weekly against $1.30 and $1.72) and against the last 250 rows (50 weeks) $2.07 daily against $2.47 and $3.22 weekly
   against $3.22. The nearest break of the 5 per cent search is still within 60 days in every cell of both arms, but the date moves: in the
   adjusted weekly headline cell it is 2 March, and in the adjusted daily one 14 January, 47 days before the closure, against 17 March, 15 days
   after, so the date of a break near the closure is not to be read closely.
7. **Sup-F critical values for a persistent spread** (`bai_perron.sup_f_critical_values_ar`), for the six headline cells of T24 (1,000 draws,
   300 rows, the autoregression fitted to the residuals of the BIC partition): they are 1.8 to 3.5 times the white-noise values for the daily
   cells (persistence 0.75 to 0.77) and 1.0 to 1.3 times for the weekly ones (0.30 to 0.33). All five daily tests still reject; in the weekly
   cells sup-F(1) does not reject (7.1 against 8.7 to 9.8, as it did not against the white-noise value) and at 15 per cent trimming two of the five
   reject against the persistent values, three against the others. No other column of T24 and no other key changed.
8. **Smaller items**: the likelihood ratios, the Monte Carlo standard errors and the shares in the two-break partition are published
   as keys (`cl_*` 113 in all, 81 more than before this review; `cc_*` 49; `bc_*` 17, 6 new; `bp_ar_*` 19; 590 keys in all), the near-closure breaks are counted from 2 March by side (`bc_bp_before_n`, `bc_bp_after_n` and their distances: 3
   precede it by 21 to 53 days and 5 follow it by 15 to 28), the placebo gives its largest shift and the first and last of its dates, and every new
   helper of `core_lib` now cites the paper it rests on (Newey and West 1987; Hamilton 1994; Kiefer and Vogelsang 2005; North, Curtis and Sham 2002;
   Abadie, Diamond and Hainmueller 2010; Politis and Romano 1994 through `arch`; Bai and Perron 1998, 2003) and not an internal decision. The two
   bootstraps of the noise ratio have streams of their own (they shared an integer seed across frequencies), the draws are `config.N_BOOT`, and a
   zero no-shift rate would stop the stage and not publish an infinity.

**Choices.** The reference uses autoregressive noise fitted to the residuals about the 5 per cent BIC partition's breaks and takes them as
true, as T27 does. The two sub-windows use the first candidate date after the closure in the chronology (`chronology.candidate_dates`) and not a
typed date. The roll adjustment is a ratio adjustment anchored at the closure date, so the pre-war relation is refitted to the adjusted
series and the dollar scale is the closure's. The persistent critical values are limited to the headline cells and 1,000 draws because a replication
costs about 26 ms; the statistics they judge are far from their values except weekly sup-F(1), and the weekly one at 15 per cent trimming.

**Cost.** A full run takes about 15 minutes (it took 15 minutes 17 seconds before this review, with the stage times then also near 4 minutes for `closure`):
`closure` now takes 6 to 7 minutes alone, with 10,000 draws for each of 64 rows of T26 and six scenarios in T27, `breaks` about 2.6 minutes more for the
persistent critical values, and the new stage `closurechecks` about a minute; a first full run of 26 minutes was slowed by other jobs on the same machine. 548 tests
pass (480 before). 45 planted bugs in the new code were each caught by a test, five of which survived the first set of tests and led to the tests for the
two-break flag, the sign of the autoregression, the regimes of the all-rows reference, the near flag and the persistent verdict. T10 and T23 regenerated with differences of 4e-15 and
were restored.

**What it does not do.** The reference and the calibration are gaussian autoregressions, so volatility clustering is not reproduced and the
rates are, if anything, low. The placebo has few independent windows. T28 allows no break. T29 cannot adjust Brent or WTI. The prose of the chapters
(PR #80) is revised against these tables afterwards, under THS-46.

## D-057 — `src/` and `tests/` split into packages by phase (2026-10-26)

**Decision.** The 29 modules of `src/` are grouped into `common`, `ingest`, `description`, `cointegration` and `breaks`, in the order of the data flow, with
`run_all.py` left at the top. No module changed apart from its path and its imports; the stage names, the stage order, every table and every key are the same.
A package imports only from itself and from the ones the documentation lists for it (`breaks` may import `common`, `description` and `cointegration`; the rest
only `common`), and `tests/test_repo.py` pins that, as it pins that `src/` holds nothing flat but `run_all.py` and that every module is in the repository map.

**Tests.** `tests/` mirrors the split: `tests/<package>/test_<module>.py` for the five packages and `tests/core_lib/` for `core_lib`. `test_repo.py`, `test_run_all.py`,
`test_thesis_pdf.py` and `simulated.py` with its test stay at the top because they belong to no package or serve several. Test names are unique, so the folders need no
`__init__.py`, and `tests/test_repo.py` fails on a test file with no module beside it. It stays a chore: no test changed beyond its path.

**Names.** Two modules ran their words together against the convention of `sc_series` and `alpha_checks`, and were renamed in the same change: `breakcompare` to
`break_compare` and `closurechecks` to `closure_checks`, in the modules, their tests, the stage names of `run_all` (so `--stage break_compare`) and every document that
names them. The earlier entries above keep the old names. `descriptives` and `unitroot` stay, being single compound words.

**Why.** "Flat modules, one level deep" stopped working at twenty-nine modules: the folder had grown to 8,141 lines whose groups were visible only
in a table in `ARCHITECTURE.md`, and the next two issues (the 2022 validation and the pre-war band-TAR) would each have added more. The import graph already had
no cycle, so the grouping costs nothing in structure. A module is placed by what it imports, not by its topic: `prewar` is the pre-war *baseline* of the
cointegration system, so it sits there and `breaks` imports it, not the reverse.

**What changed besides the move.** Every `from src import x` became an import from the package of `x`; `uv run -m src.download` and `src.freeze` became
`src.ingest.download` and `src.ingest.freeze`; every document that names a path, a module or a command (`README.md`,
`ARCHITECTURE.md`, `docs/GUIDE.md`, `limitations.md`, `appc.typ`) was updated. Notebook 16 lists `src/breaks/closure_checks.py`
in its provenance stamp, so it was re-executed; its outputs are unchanged. The earlier entries of this log, the errata and the research notes cite the flat
paths (`src/breaks.py`, `src.rolls`), which were correct on the day they were written, and are left as they are.

**Cost and a trap.** The package `breaks` holds a module `breaks`, so the import is `from src.breaks import breaks`, and a global rewrite of `src.breaks` is not
idempotent; it was applied twice by mistake once and caught by the import failing. `ruff format .` in this version also reformats notebook cells and a file outside
`src/` that already failed `ruff check`, so ruff is run on `src tests core_lib` only.

## D-058 — The break-detection prose cut to its page budget, and two checks moved to Appendix B (THS-46, 2026-10-27)

**Decision.** Break Detection (Chapter 5) and Break Dates (Chapter 6) are cut to the 2 pages each that THS-46 asks for, from about 3.1 and 4.3. They measure about 1.97 and
2.03 pages in a `draft = false` build, 4.0 in all. The two cuts that changed what the thesis shows, and not only how much it says, are these. The **calibration of the break search**
(with its table of the share of simulated series with a break near the closure, the two-break columns, and the coverage of the intervals) and the **premises of the shift and of
the search** (the stationarity tests and the roll-gap adjustment) moved whole to a new section of Appendix B, "Checks on the Break Searches", with the labels `sec-break-calibration`
and `sec-break-premises` unchanged. Break Dates keeps a paragraph that states what they found and points to them. The across-cells counts of the shift test moved there too.

**Why.** The two sections had grown from 2 pages each to 7.5 together because D-054 to D-056 added a calibrated reference, a placebo, a calibration of the search, two checks and
the prose to carry them, and the issue's only acceptance criterion is "4 pages". Four rounds of trimming wording (3.1 to 2.3 and 4.3 to 3.1 pages) were not enough, and what was left
was content, so the author chose to move it and not delete it: the main text keeps the findings, the figure and the shift table, and the appendix keeps the evidence for them.

**Dropped from the prose, still in the tables and keys.** The sub-windows of the shift (closure to ceasefire, after the ceasefire; T26, `cl_sub_*`); the weekly Gregory--Hansen
statistic against the daily one; the criterion's use of nearly all five breaks; the weekly placebo episode; the share of breaks inside a roll window; the interval of the 5 per cent
break against the event; and the 20-day bandwidth check. `tests/test_repo.py::test_the_break_dates_claims_in_the_results_prose_hold` no longer pins them, and now reads Chapter 6 and
Appendix B. The figure is 55 per cent of the text width: at 56 per cent it no longer fits the page and moves to the next, which leaves nearly half a page blank.

**Cost.** The main text is thinner at the places where the review of PR #81 asked for caution: it says a break near the closure is weak evidence and the shift survives the roll
adjustment, with the numbers one page away in the appendix and not beside the claim. The appendix section is about 1.5 pages and has no page budget.

## D-059 — What the 2022 validation tests: a date test on our system and a replication of Liao and Wang's baseline (THS-47, 2026-10-27)

**Decision.** The 2022 validation case has two parts, and the issue is retitled `[BRK-05] 2022 Break Validation`. **The date test:** the Gregory--Hansen and Bai--Perron procedure of the thesis, run on the thesis
system (Brent, WTI, Shanghai SC) around 24 February 2022, with the break it dates set against the rate at which the same search places a break that close to a date chosen at random, as D-056 does for 2026. It
writes T13. **The replication:** the pre-invasion unit-root, Johansen and baseline VECM results of Liao and Wang (2026, Tables 2 to 4) reproduced on free FRED data, 4 January 2016 to 24 February 2022 inclusive (1,514 daily
rows in the paper, which the FRED data reproduces exactly, with 939 after it to 1 January 2026). The case stays compulsory. The Jira text of THS-47 was rewritten to match, with the author's approval; its estimate (3 h, now about 7 h), due date (24 October, passed) and sprint label were not changed.

**Why.** D-022 replaced the Brent--Urals leg with "Liao and Wang's own 2022 estimates (their Table 4)" and called it a stronger test because it gives published figures to land on. Reading their application
(`docs/papers/paper_summaries/02_...`) shows that this does not test what the acceptance criterion asks. Their system is three daily series (Brent spot, USD/EUR and a gold index), the intervention date
24 February 2022 is taken as known and never estimated, and Table 4 is the pre-invasion baseline: adjustment coefficients of -0.0119, -0.0004 and -0.0012 and cointegrating coefficients of 1, -2.4418 and 1.5337.
Matching it validates the baseline machinery, as the FFR replication did at Gate 2, and says nothing about whether a search dates the event. Their one result after the date, a rejection of an unchanged structure at
a p-value of 0.036, is not a date either. So the two questions each get their own test, and the published numbers keep the role D-022 gave them.

**What was already known.** The full-sample Bai--Perron search of T12 dates a break on 17 March 2022 in the daily headline cells at 15 and 10 per cent trimming (21 days after the invasion; 90 per cent intervals from
4 June 2021 to 26 December 2022 and from 28 September 2021 to 29 August 2022) and on 19 October 2022 at 5 per cent; the weekly cells have none in 2022. This is not yet an answer: a search that places about five
breaks in eight years puts one near an arbitrary date more often than the eye expects, which is why the test sets the hit against that rate.

**What it costs and what is open.** The replication needs two series the pipeline does not download (USD/EUR and the gold index; the Brent spot series is already a source), so it needs the author's permission to
download, a confirmed FRED identifier for the gold index, which the summary does not give, and a choice of how to hold them without changing the "files per vintage" count that `tests/test_repo.py` and the freeze
archive pin, which a separate validation list would avoid. The paper's lag is recorded as k = 2 for the trace test and k = 3 in the specification, to be read from the paper. The series are spot prices, so the
replication is labelled spot-based and validation only. The date test needs no new data. The prose (one subsection of the results chapter) is written only when the author releases it. The open points of this paragraph are settled in D-060.

## D-060 — The 2022 validation: what was built, what it found, and four choices made on the way (THS-47, 2026-10-27)

**What was built.** The stage `validation_2022` (`src/breaks/`) writes T13 and T30 and 75 keys (`v22_`). T13 holds, for each of the 24 cells of T12, the break nearest 24 February 2022
and whether its 90 per cent interval holds the date, for the headline cell of each frequency and trimming the share of 1,000 simulated series in which the search puts a break within 60 days of the date when nothing moved
there and when the partition is as found (`core_lib.mean_shift.replicate`, as T27 does for the closure), and for the Gregory--Hansen search the share of specifications near the date,
the nearest date and a placebo in time. T30 holds the sample sizes, Tables 2 to 4 of Liao and Wang (2026) beside ours, and the lags tried for Table 4. A new `core_lib.integration.fixed_lag_tests` takes the lag of ADF,
Phillips--Perron and KPSS from the caller; `src.ingest.download --validation` fetches the three FRED series on their own, because a plain run would start a new vintage for every series;
the notebook is 17, and the subsection of the results chapter is "The 2022 Validation", about 1.6 pages.

**What it found.** The replication reproduces the data exactly (1,514 rows through 24 February 2022 inclusive, 939 after it to 1 January 2026, 2,453 in all), 17 of the 18 statistics of
Table 2 (a fixed lag of 7 in all three tests; found by search, and the only one that gives the printed level statistics), and the three trace statistics of Table 3 (a constant and two lagged differences,
so a VAR(3) in levels; the paper's "k = 2" counts lagged differences), but not Table 4 at any of the lags 0 to 8, and not the three critical values. The date test finds the invasion in the daily
dollar cell at 15 and 10 per cent trimming (17 March 2022, 21 days after, intervals holding it) at a chance rate of 15.7 and 15.2 per cent against 65.5 and 67.1 per cent when the break is there,
about four times as likely; not at 5 per cent trimming (237 days), not in the weekly headline cell, and by no Gregory--Hansen specification (nearest 144 to 186 days after). Fifteen of the 24 cells have a
break within 60 days, among them every daily cell in yuan two to six days before. The validation is therefore partial, and its main consequence for the thesis is that the finest trimming, the only one
that sees the closure of 2026, misses a documented event in the headline cell.

**Choices.** (1) The pre-intervention sample runs through the event day inclusive, because that is what gives the paper's 1,514 rows; D-059 and the issue text said 23 February and were corrected.
(2) The unit-root lag was found by matching the published statistics, and is reported as such, since a lag chosen to reproduce a paper is not a lag chosen by a criterion. (3) Table 4 is reported with every lag
searched (0 to 8, an unrestricted constant) and with its failure, and is not forced: no specification, deterministic term or eigenvector was fitted to it. A restricted constant, no constant
and the second and third eigenvectors were tried at lags 1 to 3 while exploring and did not give it either; they are not in T30. (4) The calibration reuses the closure's (D-056) with the date moved and the
breaks within `STRUCTURE_GAP_DAYS` of it removed from the null, and its scenarios of noise level are not repeated, since the noise before and after 2022 was not examined.

**What it does not do.** It does not say why Table 4 differs; the published figures were typed from the summary of the paper (`docs/papers/paper_summaries/02_...`) and the author should check them against it.
It does not calibrate the cells in yuan, where the breaks are nearest the date, and it does not test Gregory--Hansen by simulation. Limitations are in `docs/logs/limitations.md`.

## D-061 — The review of PR #84: one defect confirmed, and what was changed because of the rest (THS-47, 2026-10-27)

**What the review found.** A review of the PR raised twelve findings; one was confirmed as a defect and reported on the PR, and the others were not confirmed. **The confirmed defect:** the new prose said none of the
free coefficients of Table 4 matches at any of the lags 0 to 8, but two pairs of coefficient and lag do round to the published figure (alpha USD/EUR at 3 lagged differences, alpha Brent at 8), and the key it was built from counted the
published lag only. It now says what is true, that no lag reproduces them together and that 2 of 45 pairs match, from keys that count both.

**What was changed on the rest, the author having chosen the second of the options for the first.** (1) *Rebuild offline.* The validation files were outside every archive, so a checkout restored from the frozen vintage failed at the last
stage. `freeze --validation` writes them a second archive (`raw-validation-<date>.zip`, `VALIDATION_SNAPSHOT` in the manifest), and the main archive now leaves `val_` files out, since one of them carries FRED's approval tag and the
folder of a vintage can contain them. (2) *Layering.* The stage imported the network command `download` only for a constant. `VALIDATION_SERIES` is in `snapshot` now, the stage imports `snapshot` only, and the rule that `breaks` may
import `ingest` stands in `ARCHITECTURE.md` and `tests/test_repo.py` for that module alone; D-059 omitted the widening of D-057, and this records it. (3) *Typed constants.* The window of 60 days, the lag of 7, the lagged differences, the
lags searched, the distances of the yuan cells and the event date are keys, not words. (4) *Uncertainty.* The simulation error of the two rates is in T13 (`found_se`) and in the prose. (5) *The lag of 7* is said in the prose to have been
found by matching the published level statistics, so 17 of 18 is a check of the data and the tests and not of the lag. (6) *The download* now requires each series to reach `VALIDATION_END`, which the sample counts depend on. (7) The
duplicate line of `config.py`, the stale download docstring, the wrong reason in a code comment (the manifest is keyed on series and date, so a same-day ordinary Brent row would have been replaced), the missing mention of the
commands, and the stage order narration in `run_all`.

**Declined, with the reason.** Null-valued keys when a simulated rate is exactly zero: it does not occur and handling it would be defensive code the repository avoids. The churn of notebooks 01 to 03 and `thesis.pdf` in the PR:
the notebooks must be re-executed because the manifest changed, or the provenance test fails, and the PDF is committed. The specifications tried while exploring Table 4 (a restricted constant, no constant, the second and third
eigenvectors) are still not in T30; the limitation says so.


## D-062 — The pre-war threshold baseline: what was built, the choices made, and what the first run showed (THS-48, 2026-10-28)

**What was built.** `core_lib/threshold.py`, a three-regime band threshold autoregression (Balke and Fomby 1997; Fattouh 2010; Caner and Hansen 2001): a symmetric threshold on the absolute value of the switching variable, the
inside with its own constant, slope and lagged changes and the two sides of the outside each with its own constant and a shared slope and lagged changes; the sup-Wald test of linearity, the unit-root statistics (`r2`,
`t_in`, `t_out`) and the Wald decomposition of what differs between the regimes, read against both of Caner and Hansen's bootstraps; a bootstrap interval for the threshold; the Akaike and Schwarz lag count; and an unrestricted
two-threshold fit. `src/tar/` applies it to the thesis's pre-war spread (`tar` the table and the keys, `inference` the parallel bootstrap, `figure` F6) and writes **T17** (56 rows, 54 columns) and 51 `tar_*` keys;
`src/common/parallel.py` is the worker pool, moved out of `breaks.closure` because the layering stops `tar` importing `breaks`; notebook 18 rebuilds T17 and reproduces the headline bootstrap exactly from the stage's seeds.

**The choices the author made.** (1) The spread is the static pre-war spread of `src.common.spread`, in dollars, so the threshold is in $/bbl. (2) The headline specification is the symmetric three-regime band; the unrestricted
two-threshold fit is reported beside it as a descriptive point estimate, and M-TAR is not built. (3) The Caner-Hansen bootstraps and the interval for the threshold are run on the two headline cells at `config.N_BOOT`; the other six
cells carry estimates. (4) All eight cells (frequency by calendar by currency) are reported, and the headline is the USD cell that keeps 20 April 2020. (5) The delays are 1 to 10 on daily data and 1 to 4 on weekly data, and the
**headline delay is 1, fixed before any result was seen**, because the gate is then the lagged level and no delay is assumed. (6) The full bootstrap runs inside `run_all`. The speed-up of the threshold search and the treatment of
runaway draws were the author's two answers to the cost and the instability described below.

**Further choices.** The lag is the Akaike choice of the linear model, once for each cell and the same at every delay (at most 10 on daily data and 4 on weekly), with the Schwarz choice
beside it. The point estimates and the bootstrap use the same grid of 100 quantiles of the switching variable between the 10th and 90th percentile, so the observed and the bootstrap statistics are one function. A specification is
`at_bound` when its inside share is within 2 points of 10 or 90 per cent. The decomposition of what differs between the regimes is read against the bootstrap and not a chi-squared (which rejected a linear series 16 to 24 per cent of
the time at a nominal 5). The interval for the threshold is a percentile interval of draws from the fitted model, independent beside blocks of `config.BLOCK`, as D-038 did. The unit-root scheme of the bootstrap is the analogue of
Caner and Hansen's for a switching variable that is a level, not their own, whose switch is a lagged change.

**What changed while it was built.** (1) The first review of the module (PR #85, ten findings) found a pooling test that passed when it should have failed, an intercept test that compared the inside
constant with a placeholder zero when an outer side was empty, and wording that overstated the code; all were fixed, and the bounds of two tests that had been tuned to one seed were reset from measurements over several seeds. (2)
The first timing of the bootstrap was 48 minutes in `run_all`. A regression at every threshold was replaced by running sums, equal to the regression to eight digits on 24 cases and tested against a copy of it; the recursions kept
a list of the latest changes; the cost is now 7 minutes of wall time. The machine stops scaling at about three times one worker's speed (one, four and eight workers measured 279, 102 and 110 seconds a delay), so no more is
gained from workers. (3) Mutation sweeps over the module and the stage planted 52 bugs in all; every one that changes behaviour is caught, and two were equivalent (a clamp that no test reaches, and the empty prefix of a running sum).

**What the first run showed.** The headline at delay 1 is a threshold of $2.87/bbl on daily data (3.97 per cent of the mean pre-war Brent price) and $2.57/bbl on weekly data. Linearity is rejected at 5 per cent at every delay of both
headline cells (the larger of the two bootstrap p-values is at most 0.016 daily and 0.038 weekly), and at the headline delay both cells show the partial-unit-root pattern, the inside slope not rejecting a unit root and the outside
slope rejecting it; the outside rejects at 3 of 10 daily delays and 3 of 4 weekly ones. **But the band is weakly identified**: 18 of the 56 specifications are pinned at the trimming bound, the daily threshold ranges from $0.18 to
$2.87 across the delays, the weekly profile of the residual sum of squares falls to the 90 per cent bound at every delay, and the spread's integration order is ambiguous in all eight cells, so the first of Fattouh's steps does not
stop the search. At weekly delay 2 the fitted model is unstable, 38 per cent of the independent and 59 per cent of the blocked draws run away, and the interval is marked unreliable. These are findings to report, and the thesis
should not read the width of the band as a measured arbitrage cost without saying so.

**Cost.** The stage adds 7 minutes to a full run; the unrestricted fit is a point estimate with no inference; the percentile interval of a threshold is not known to be consistent (Hansen 2000); the other six cells have no
bootstrap. The post-break rows, the other half of the comparison, are THS-52 (CORE-04, Post-Break Threshold Model) and not built.

## D-063 — The split-sample Johansen test: what was built, the choices made, and what it showed (THS-50, 2026-10-30)

**What was built.** `src/cointegration/split_sample.py`, a stage registered after `prewar`, writes **T14** (129 rows) and 24 `split_*` keys. It runs T8's Johansen trace test (`johansen.trace_rows`, with the Reinsel-Ahn
correction under both readings of its lag count beside the raw statistic) separately on the pre-war window (`config.START` to `config.PREWAR_END`, the rows of T22) and on the post-break window (`config.BREAK` to
`config.CUTOFF`, complete rows only: 147 daily and 29 weekly), at the orders 0, 1 and 2 and any order SIC or AIC picks when searched to `johansen.MAXLAGS`. Every post-break row carries `descriptive`, which is the label
the pre-registration requires of the post-break rank, and every row carries `thin`. `tests/cointegration/test_split_sample.py` has 18 test cases; 13 deliberate bugs planted in the module (the window boundary moved a day, a week and
removed, the descriptive flag flipped, the thin rule changed three ways, a second post-break calendar, logarithms of non-positive prices, only the fixed orders, the pre-war calendar ignored, the headline calendar and the key
for a rank swapped) were each caught.

**The choices the author made.** (1) **The lag rule is kept.** The pre-registered search to 8 lagged differences runs on the post-break samples too, and a row that the search picks but the sample cannot carry is shown
and flagged `thin`, not dropped and not capped. (2) **The cells match T22**: daily and weekly; the pre-war window on both calendars (2020-04-20 kept and dropped, D-043); USD levels and logarithms where every price is positive;
the post-break window on one calendar, since it does not contain the negative day. CNY is THS-53's. (3) **No prose in this pull request.** The paragraph is owed by THS-54 (Chapter 4, split-sample section).

**Further choices.** A row is `thin` when its regressors per equation (a constant and one lagged difference of each of the three series for every lag) exceed half of the rows its
statistic is computed on (`THIN_SHARE`, module-local; a tuning choice, not a published rule). The post-break window starts on the first complete row on or after `config.BREAK`, which is 2 March itself when that row is
complete. The stage is named `split_sample`, T14 is the number the plan gave it, and the keys read `split_<what>_<window>_<frequency>` with the window `pre` or `post`. The headline cell, for the keys, is USD levels at two
lagged differences with the negative day kept, as in T8 and T22.

**What it showed.** On the pre-war window the raw trace test finds full rank (3) at every order in every USD-levels cell, daily and weekly, and in every daily logarithm cell, the same as T22 (the headline ranks and the sample
sizes, 1,921 and 375, agree). Three weekly specifications are the exceptions: with the day kept, one lagged difference, where the corrected rank is 2 under the levels-VAR reading of the lag count; with the day dropped, three
lagged differences (the Akaike pick), where it is 1 under the same reading; and in logarithms with the day dropped, five lagged differences (the Akaike pick), where the raw rank is 1 as well. On the post-break window the raw rank at the headline order is 1, daily and weekly. Across orders it is 1 or 2 daily (2 only at no lagged
difference) and 1 weekly at orders 0 to 2. The correction matters most where the sample is shortest: at two lagged differences the weekly statistic falls from 34.8 to about 24.0, under its critical value of 29.8, and the
corrected rank is 0 under both readings. The order that SIC and AIC both pick on the 29 weekly rows is 5 lagged differences, which leaves 23 rows for 16 regressors per equation; its raw trace is 92.6 and its raw rank 3,
which is the estimation failing and not a finding, and why it is flagged. These are descriptive statements about the sample and are not to be written as a loss of cointegration: a full rank of 3 in three series also
describes series that are stationary in levels, and the unit-root verdict of the spread is ambiguous (D-062).

**Cost.** The stage runs in about 4 seconds and adds 24 keys, one table and one registered stage. The critical values are the asymptotic ones, which do not suit 29 rows (the correction is a partial remedy, and the two
readings of its lag count disagree there); the thin rule is a flag with no inferential meaning; and the post-break window is one regime with a single event in it. The post-break VECM, the headline test and half-lives are
THS-51 (T15); the post-break threshold is THS-52.

## D-064 — The headline test, the post-break error-correction model and the law of one price: what was built, the choices made, and what it showed (THS-51, 2026-10-31)

**What was built.** `core_lib/vecm_tests.py`: the rank-one error-correction model with the cointegrating vector given (`ecm_given_beta`, least squares, equal to the package's `alpha` and its standard errors to the digit, which a test
checks), Johansen's likelihood-ratio test of a given vector (`lr_beta_restriction`, `N - 1` degrees of freedom), the half-life `ln 2 / |ln(1 + beta'alpha)|` of D-040 with an interval (`half_life`, `half_life_interval`), the recursion that
generates data from a fitted model (`simulate_ecm`) and the studentised residual bootstrap of the difference in one adjustment coefficient between two windows (`bootstrap_alpha_z`). Two stages in `src/cointegration/`: `headline` writes **T15**
(the model on both windows of T14, 129 rows, with `rho = beta'alpha` and the half-life with its interval) and **T31** (the headline test, 21 rows) and 70 `head_*` keys; `lop` writes **T16** (129 rows) and 32 `lop_*` keys. T31 takes the next
number after T30. `split_sample.specifications` is the one walk over a cell's transforms and orders that T14, T15 and T16 share. The `headline` stage runs in about 30 seconds with every bootstrap at `config.N_BOOT`; `lop` in under a second.

**The choices the author made.** (1) **The daily frequency carries the headline**, the weekly one is reported beside it, because the post-break weekly sample is 29 rows. (2) **The bootstrap check of z** is the studentised bootstrap of `alpha_pre - alpha_post`, with
the bootstrap of the likelihood-ratio test of `alpha_post = 0` beside it, each at `config.BLOCK` and with independent resampling. (3) **T16 restricts the vector inside the three-series system**, `(1, -1, 0)`, `(1, 0, -1)` and `(0, 1, -1)`, pre and post.
(4) **A common-beta arm** holds the pre-war vector and estimates `alpha_post` on the post-break rows at it, beside the headline, which gives each window its own vector as the pre-registered formula does.

**Further choices.** The bootstraps run only on the headline cell of each frequency (USD levels, two lagged differences, 2020-04-20 kept); every other row carries the asymptotic statistics, as D-062 did for the
threshold. `z` is computed for every specification that both windows estimate (the same frequency, transform and order, the pre-war window on each calendar) and none is picked. The half-life interval is the delta-method interval of `rho`, conditional on
`beta` like the standard errors of `alpha`, mapped through the half-life; it is unbounded where it reaches a `rho` at which the spread does not decay. The seeds are `config.SEED` for the pre-war window and `config.SEED + 1` for the post-break one. Draws
whose statistic is not finite are dropped and counted (`boot_valid`; none were, at 2,000 draws). T15 imposes rank one in every cell, as T9 does, whatever the trace test says. The key `head_half_life_*` is left out where the half-life is not defined.

**What changed while it was built.** (1) A planted system in which Shanghai's adjustment changes on the first day of the closure crashed the stage with a singular matrix: the criteria picked six lagged differences on the 28-row weekly post-break window, which
leaves 21 rows for 20 regressors in the weak-exogeneity regression. The cause was shown (`is_estimable` fails there and holds at five lagged differences on 29 rows, the largest order on the real data), and the shared walk now leaves out an order the window
cannot estimate; nothing is left out on the thesis's data, and T14 is byte-identical. (2) Mutation sweeps over the new module and the three stages planted 55 bugs; every one that changes behaviour is caught, and one is not: the 5 per cent column of the
critical values in the rank of T15, which the planted data cannot tell from the 10 per cent one.

**What it showed.** *The headline does not reject.* Daily, USD levels, two lagged differences, 2020-04-20 kept: `alpha_SC` is 0.073 (standard error 0.018) before the closure and -0.001 (0.071) after it; `z` is 1.01 and the one-sided p-value 0.157, below the 1.645
that the pre-registered rule asks for. The studentised bootstrap gives 0.204 (block length 20) and 0.224 (independent draws), and the 90 per cent interval of the difference, 0.074, is -0.076 to 0.219 (-0.093 to 0.242 independent): it holds zero. The likelihood-ratio test
of `alpha_post = 0` cannot reject it either, p 0.988 (0.989 and 0.991 by bootstrap). The post-break standard error is four times the pre-war one, so the test could not tell a fall to zero from no change; this is a statement about its power, not evidence that Shanghai
still adjusts. With the pre-war vector held (common-beta arm) `alpha_post` is 0.032 (0.072) and `z` 0.54. Weekly, on 29 rows, `alpha_post` is -0.151 with a standard error of 1.34, `z` is 0.09 and the interval of the difference spans -3.5 to 1.5: nothing can be read from it.
*The headline cell is not representative.* Across the ten daily specifications `z` runs from 0.86 to 4.41 and five reject at 5 per cent (logarithms with the day dropped at orders 0 and 1, USD levels at order 0 on both calendars, and USD levels with the day dropped at order 1); with the day kept
in USD levels, orders 1, 2 and 7 do not (`z` 1.64, 1.01 and 1.64). With the pre-war vector held two of ten reject. None of the nine weekly specifications that are not thin rejects. *The relation moved.* `beta_SC` is -0.32 before and 0.06 after (daily, headline): the post-break spread is mostly Brent against WTI, which is why the
common-beta arm exists. Half-lives, daily, in trading days: 4.0 (90 per cent interval 3.4 to 4.9) before and 2.8 (1.9 to 4.9) after; weekly, in weeks: 0.93 (0.69 to 1.29) before and 0.17 (0 to 1.5) after, which rests on 29 rows. *The law of one price.* At
the headline cell the Brent-WTI vector `(1, 0, -1)` is not rejected on the pre-war weekly window (p 0.30) or the post-break daily one (p 0.17); both Shanghai pairs are rejected in all four headline cells (p at most 0.005). Over every specification that is not thin,
Brent-WTI is rejected in 23 of 27 pre-war and 6 of 14 post-break, Brent-Shanghai in 15 of 27 and 12 of 14, Shanghai-WTI in 20 of 27 and 14 of 14.

**Cost.** The standard errors of `alpha` and `rho` are conditional on `beta`; the likelihood-ratio and bootstrap p-values of the other cells are not computed (T31 carries them on the headline cells only); the studentised bootstrap rests on residuals of a rank-one model whose rank the
pre-war trace test puts at three (D-063), so the pre-war window is read at a rank it does not support; the weekly sample is 29 rows throughout, and the rows that carry the `thin` flag (five lagged differences on it) are reported and flagged; the daily cell is the headline. The post-break threshold is THS-52, CNY is THS-53, the thesis prose is THS-56, and the rolling alpha
(F5) is THS-55.

## D-065 — The post-break band threshold and its comparison with the pre-war band: what was built, the choices made, and what it showed (THS-52, 2026-10-31)

**What was built.** A stage `post_break` in `src/tar/`, after `tar`, that applies the band model of D-062 (`core_lib.threshold`, unchanged) to the post-break daily spread and writes **T32** (20 rows, T17's columns and an `arm` column) and **T33** (10 rows) and
54 `tarpost_*` keys. The spread is the pre-war relation of Brent on Shanghai (USD) and WTI, fitted on the rows up to `config.PREWAR_END` and evaluated on the 147 post-break rows, so the threshold is in the same dollars per barrel as T17's; the lag is the Akaike choice
(2 lagged differences; Schwarz picks 0); the delays are 1 to 10, the trimming 10/90 and the grid the stage of D-062's. T32 has two arms: the headline arm, the symmetric band around zero, with the Caner-Hansen bootstrap and the 90 per cent interval at `config.N_BOOT` on
independent draws and on blocks of `config.BLOCK`; and the same series re-centred on its post-break mean, with point estimates only. T33 sets, at each delay, the pre-war threshold with its intervals (read from T17) beside the post-break one, and says whether the intervals overlap,
whether the band `widened` (the post-break threshold higher and the intervals not overlapping, the pre-registration), whether both intervals are `reliable` (neither has more than 5 per cent of its draws run away, the rule of T17), and whether that is a `claim` (widened on reliable intervals). `inference.run` and
`inference.seed` take an optional `tag`, so these draws are seeded under 32 and share no stream with T17's (17); `tar.cell_rows` is split into `cell_rows` and `spread_rows`, which takes the series from the caller, and T17's point estimates are identical after the split (the whole frame,
compared before and after). The stage runs in about 50 seconds with every bootstrap. T17, the chapter that loads it and the pre-war keys are untouched.

**The choices the author made.** (1) **The pre-war relation, centred at zero, with a re-centred arm beside it**: the headline is the same object as the pre-war band, and the arm shows what the shift of the mean alone does. (2) **Daily only**: the weekly post-break window has 29 rows, and the
smaller outer regime holds 1 to 5 of them at the four delays, so no weekly post-break threshold is estimated or compared. (3) **The headline-arm bootstrap and the widening test belong to THS-52**, so Gate 3 can be read from this issue; the intervals of the other cells and the CNY robustness stay with THS-53. (4) **New tables, T17 untouched**:
the plan's "T17 pre/post" is T17 with T32 and T33. M-TAR is not built (D-062).

**Further choices.** A widening is called a `claim` only if both intervals are reliable; T33 carries the rule alone (`widened`) and the claim apart, so neither is hidden. An interval that is not defined cannot make a band widen. The comparison is
read on the independent-draw interval and on the block one, as T17 reports them, and the two are not merged. The headline delay is 1, as in D-062, fixed before any result was seen. The re-centred arm has no bootstrap, to keep the cost down.

**What it showed.** *The post-break threshold is higher than the pre-war one at every delay, and the evidence that the band widened is real at most delays but not at the headline one.* At delay 1 the post-break threshold is 5.64 dollars per barrel (5.97 per cent of the mean post-break Brent price, 94.50) against
2.87 before (3.97 per cent), 1.96 times as high. Across the ten delays it runs from 1.17 to 6.65 (pre-war 0.18 to 2.87) and is above the pre-war one at all ten. The independent-draw intervals do not overlap at 9 of the 10 delays (they overlap at delay 4), and the block intervals at 5 (delays
3, 6, 7, 9 and 10). One post-break interval is not reliable, delay 1: 71.5 per cent of its independent draws ran away, so it rests on 28.5 per cent of them. A claim, widened on reliable intervals, holds at 8 delays on the independent interval (2, 3, 5, 6, 7, 8, 9, 10) and at 5 on the block one (3, 6, 7, 9, 10), and **at
neither at the headline delay**: at delay 1 the independent intervals are 2.68 to 2.95 and 4.58 to 5.89, apart, but the block ones, 2.09 to 2.97 and 2.35 to 5.86, overlap, and the post-break one is unreliable. *The band is also weakly identified after the closure.* The outer regimes of the headline delay hold 5 rows below the band and 13
above it of 144; over the delays the lower regime holds 4 to 31 rows; two delays have the threshold at the trimming bound; the unit-root verdict on the post-break spread is I(0) at every delay. At delay 1 the test of linearity rejects (p 0.007), the unit root outside the band is not rejected (`t_out` -0.53, p 0.70) and neither is the one
inside (`t_in` -0.23, p 0.58); across delays the outside rejects it at 4 of 10 (p below 0.05) and the linearity p-value goes up to 0.37. *Part of the difference is the spread, not the width.* The post-break spread has a mean of +1.30 dollars and a standard deviation of 3.72, against 1.95 before: a band of the same shape is wider in dollars when the spread is
more dispersed. Re-centred on its mean, the post-break threshold is 5.39 at delay 1 (1.81 to 5.79 over the delays), so the shift of the mean is not what makes it higher.

**Cost.** The post-break window is 147 rows, so its intervals and the outer-regime statistics rest on little, and the pre-war intervals, narrow at most delays, owe their narrowness to a threshold that D-062 found weakly identified; the comparison does not carry that uncertainty into the post-break one. The spread is
built with the pre-war static relation, whose three coefficients are estimated and carry no standard error here (D-049). The re-centred arm has no interval. The weekly window is not estimated. Nothing here says that the market fragmented: that needs the threshold test to find no mean-reverting outer regime (the pre-registration),
and the outside is reverting at 4 of 10 delays. The thesis prose is THS-56's, the CNY robustness and the intervals of the other cells are THS-53's, and there is no post-break figure.

## D-066 — The estimates in yuan and the intervals on the other pre-war thresholds: what was built, the choices made, and what it showed (THS-53, 2026-10-31)

**What was built.** T14, T15 and T31 are estimated a second time with Shanghai in yuan (`johansen.series_of("CNY")`: Brent, `sc_cny`, WTI), by the same stages, cells, specifications and rows. Each of T14, T15, T16 and T31 gains a `currency` column; a CNY level is labelled
`CNY levels` where USD has `USD levels` (logarithms carry no currency, so `Log levels` is the same label in both and `currency` separates them). The USD rows are unchanged to the last digit and none of the 925 earlier `numbers.json` keys moved; 94 keys are new, 24 in `split_*` and 70 in `head_*`, under the USD names with `cny_` before the
frequency (`head_z_cny_daily`, `split_rank_pre_cny_weekly`). T14 has 261 rows (129 USD, 132 CNY), T15 261, T31 40 (21 and 19), T16 129 (USD only, with the new column). The CNY headline cell has its own studentised bootstrap and bootstrap of the likelihood-ratio test, at `config.N_BOOT` on `config.BLOCK` and on independent draws,
seeded as the USD one is. The `headline` stage takes about 42 seconds, `split_sample` and `lop` four each.

**Choices.** (1) *CNY is a robustness arm.* The USD system is the thesis's headline and the CNY one never replaces it; both are reported (the project's data rule 5). (2) *The same rows.* `complete` requires all four prices, so a USD cell and its CNY cell have the same dates, and a difference between them is the currency and not the sample.
(3) *T16 is not run in yuan.* The law-of-one-price test restricts the vector to equal weights, `(1, -1, 0)` and the like; Brent is in dollars and a price in yuan is about seven times larger, so the restriction rejects mechanically and says nothing about the market. Brent-WTI needs no rerun, since neither is in yuan. T16 keeps its USD rows and gains the
`currency` column so that the omission is visible. (4) *`z` does not depend on the units.* Brent is normalised to one, so Shanghai's `alpha` and its standard error are in the units of its own price, while `z`, its p-value, `rho` and the half-life are ratios. In a planted system whose yuan price is the dollar one times 7, the test reproduces
this exactly (the trace statistics, `z`, `rho` and the half-life equal, `alpha` and its standard error seven times larger in levels, `beta` a seventh), and a trend planted in `sc_cny` alone moves only the CNY rows.

**What it showed.** *Shanghai's pre-war adjustment is not there in yuan.* Daily, levels, two lagged differences, 2020-04-20 kept: `alpha_SC` before the closure is 0.056 with a standard error of 0.097 (t 0.58) in yuan, against 0.073 (0.018, t 4.15) in dollars. After the closure it is 0.020 (0.469) in yuan and -0.001 (0.071) in dollars.
The headline test therefore has nothing to lose in yuan and does not reject: `z` 0.08, one-sided p 0.47, bootstrap p 0.45 (block) and 0.49 (independent), the 90 per cent interval of the difference -1.01 to 0.93, the likelihood-ratio test of `alpha_post = 0` p 0.97, the common-vector arm `z` 0.44. Weekly, `z` is 0.18 (p 0.43). Over the specifications that are not thin,
none of the 9 daily and none of the 9 weekly reject in yuan (5 of 10 daily and 0 of 9 weekly in dollars). *The two systems are not one system in other units.* A planted rescaling would give 0.50 for yuan; the actual yuan value is nearly a tenth of that. On the real pre-war rows, the dollar price multiplied by a constant 7 gives `alpha_SC` 0.501 (t 4.15, the dollar `t` exactly),
so the difference is the exchange rate: CNY per USD ran from 6.27 to 7.35 over the window. In yuan the rank-one vector is `beta_SC` -0.011 (dollars -0.32), mostly Brent against WTI, and the pre-war trace rank is 3 in both currencies, so which relation the rank-one vector picks is the same ambiguity D-063 records. What does not change: the speed of the spread,
`rho` -0.136 against -0.159 before and -0.220 against -0.218 after, and the half-lives, 4.7 days (90 per cent interval 3.9 to 5.9) before and 2.8 (1.9 to 4.9) after, against 4.0 and 2.8; the post-break trace rank is 1 in both (33.7 and 33.1 against the 5 per cent value 29.8). So the loss that the headline test looks for, Shanghai's own adjustment, is
visible only in the dollar price before the closure and is not a feature of the yuan one.

**Cost.** The CNY system has 132 rows in T14 against 129, because SIC and AIC pick slightly different orders when the exchange rate moves (the specifications are compared where they match, by transform and order). The Stage C estimates in yuan add no new test; they inherit every cost of D-063 and D-064 (the pre-war rank, the conditional standard errors, the power
of the post-break window). The USD price mixes a Shanghai settlement with a New York noon rate (limitations), so the dollar `alpha_SC` carries an exchange-rate component the yuan one does not, and neither is the true adjustment of the contract: the thesis reports both and does not pick. The thesis prose is THS-56.

**Step 2: what was built.** The Caner-Hansen bootstrap of T17 is drawn on three more cells, all daily: the USD cell that drops 20 April 2020, and the CNY cell that keeps it and the one that drops it (`tar.BOOTSTRAPPED`, five cells with the two headline ones). Each has the four kinds of draw at all ten delays, at `config.N_BOOT` on `config.BLOCK`, so the interval for the threshold is
there on the independent draws and on the blocks, as at the headline. The weekly cells that are not the headline carry point estimates only. The place of a cell in `BOOTSTRAPPED` is its seed index: the daily and the weekly headline are 0 and 1, as they always were, so their T17 rows did not change (every column that was filled before is equal in all 56 rows, the only change being the bootstrap columns of the three new cells, and F6 is byte-identical); the
others are 2, 3 and 4. T32 and T33 have a real `currency` dimension: the post-break band model is run on the spread with Shanghai in yuan as well, the pre-war relation fitted in yuan out of sample as the dollar one is, with its own bootstrap stream (dollars stay stream 0 under the same tag), and T33 sets each currency against its own T17 row only. The 20 dollar rows of T32, the 10 of T33
and every earlier key are identical to before. New keys: 69 in `tar_` (`tar_daily_cny_*`, `tar_daily_usd_trimmed_*`, `tar_daily_cny_trimmed_*`, 23 each) and 50 in `tarpost_cny_*`, 1138 in all. The `tar` stage takes about 29 minutes now and `post_break` about 2; the full run grows by the difference.

**Step 2: choices.** (1) *The sensitivity intervals are pre-war only.* There is no day-dropped arm after the closure (the day is before it), so the USD day-dropped cell is a sensitivity of the pre-war band and does not enter the comparison. (2) *A sensitivity never enters a headline count.* `tar_unreliable_specs`, the maxima over delays and F6 are read from the headline cells, as before; the three cells have keys of
their own (`tar_daily_cny_lam`, `_lo`, `_hi`, the range over the delays, how many delays are unreliable), so that a sentence about the headline cannot quote a number from another cell. (3) *Each currency is compared only with itself.* A yuan post-break threshold against a dollar pre-war one would be a comparison of two different relations. (4) *The weekly counts that say why the post-break weekly
window is not run are the dollar ones.* The yuan weekly window has the same 29 rows; no weekly post-break threshold is estimated in either currency.

**Step 2: what it showed.** *The pre-war threshold depends on the cell by more than its interval.* At the headline delay the daily threshold is 2.87 dollars per barrel with the 90 per cent interval 2.68 to 2.95 on independent draws and 2.09 to 2.97 on blocks. Dropping the day gives 2.24 (2.14 to 2.32; blocks 1.98 to 2.61); keeping it with Shanghai in yuan 3.32 (3.24 to 3.37; blocks 3.10 to 4.20); dropping
it in yuan 3.34 (2.52 to 3.40; blocks 2.26 to 3.45). No draw ran away in any of the four cells and no interval is marked unreliable. The independent intervals of the day-dropped dollar cell and of the yuan cell that keeps the day do not touch the headline's interval or contain its value; the yuan cell that drops the day is wide enough to contain it (2.52 to 3.40). So the bootstrap says how well a threshold is determined within a specification and not how much it moves between them. The block
intervals overlap the headline's for both day-dropped cells and not for the yuan cell that keeps the day. *The widening is weaker in yuan.* The post-break threshold in yuan at delay 1 is 4.94 (4.37 to 5.21; blocks 3.52 to 5.46) against the pre-war 3.32, a ratio of 1.49 (dollars 5.64 against 2.87, 1.96). It is higher at all ten delays, as in dollars, but the intervals do not overlap at 7 delays on independent draws and 4 on blocks (dollars 9 and 5), and with both sides reliable
the claim stands at 4 delays and 1 (dollars 8 and 5); 4 of the 10 yuan delays have an interval marked unreliable (dollars 1) and 5 are at the trimming bound. *At the headline delay the two currencies part.* In yuan the post-break interval is reliable and the claim holds on independent draws and not on blocks; in dollars the post-break interval at delay 1 is unreliable (D-065) and the claim does not
stand on either. The post-break spread is 1.4 times as dispersed as the pre-war one in yuan (standard deviation 3.18 against 2.25) and 1.9 times in dollars, so the dispersion that a wider band must be read against is smaller in yuan.

**Step 2: cost.** The bootstrap intervals are conditional on the specification and do not carry the sensitivity above, so a reader who takes the headline interval as the precision of "the pre-war band" is overstating it; the three intervals are reported beside it so that the comparison is visible, and none is picked. The weekly non-headline cells and the day-dropped post-break arm have no interval and are not estimated. The currency
of Shanghai puts the pre-war threshold 16 per cent above the dollar one and the post-break one 12 per cent below it, and whether the band widened depends on it at the headline delay; the thesis must say which statement it makes about which cell. The thesis prose is THS-54 and THS-56.

## D-067 — The band section of the Results chapter: what it says about the thresholds and what it leaves for the later sections (THS-53, 2026-10-31)

**What was written.** The section on the band of inaction, which covered the window before the war only, now carries the rest of the threshold results: the threshold in the three other daily cells with its interval (a table of the four daily cells at the headline delay), the post-break threshold on the daily spread set against the pre-war one at every delay and in both currencies (a table of all twenty delay-by-currency rows, loaded from T33), and a closing paragraph on what the estimates do and do not show. Every figure is a `numbers.json` key or a cell of T17 or T33; a guard test (`test_the_band_comparison_claims_in_the_thesis_prose_hold`) pins the claims that the keys do not carry, as the existing one does for the pre-war paragraphs. Two sentences of the Methodology chapter that this work made untrue were corrected: the bootstrap runs on five cells, not two, and a claim of widening needs both intervals to be reliable as well as disjoint.

**Choices.** (1) *Scope.* Only the threshold results. The post-break VECM section, and with it the yuan estimates of the rank, the adjustment and the headline test, stays unwritten for its own issue; so does the Methodology's account of how the model is applied after the closure. (2) *A range, not a value.* The pre-war threshold is described as a range across the four cells, because the intervals are narrow within a specification and the cells differ by more than the intervals (D-066). (3) *No fragmentation, and what supports that.* The prose says the estimates are not read as a fragmentation of the market, on the pre-registered rule that "no cointegration" is not written that way unless the threshold test also finds no mean-reverting outer regime. In dollars the outside slope rejects a unit root after the closure at 4 of the 10 delays (not at the headline delay, where p is 0.70), three of them with sensible slopes, so a mean-reverting outer regime is found at some delays. In yuan it rejects at 5, but at every one of them the lower outer regime holds one observation and three of the slopes are below minus one (the fitted gap changes sign each period), so the yuan estimates cannot say whether the outer regime reverts. The first version of the prose said that a mean-reverting outer regime was found in both currencies; the review of 1 November found that this overreached and it was corrected before the pull request was merged. (4) *The caveat that the threshold is not a cost in dollars stays,* as the earlier closing paragraph had it, and the guard test pins it: a higher threshold on a more dispersed spread is not a higher cost of arbitrage.

**What the writing found.** At the headline delay in yuan the claim of widening stands on independent draws, and the lower outer regime there holds one of 141 observations; D-066 and the limitation derived from it said that the claim holds without saying how thin the regime is, and the limitation now does. The prose says it.

**Cost.** The section is long for the Results chapter and its second table runs to a page, because every delay is reported, as the pre-registered rules require. The sentences on the cells and on the currencies are descriptions of one window and one event. The remaining threshold prose for the Methodology and the post-break VECM section is not written.

## D-068 — The Methodology chapter's account of the split-sample estimation, the answer to Weiner and the post-break threshold (THS-54, 2026-11-01)

**What was written.** The placeholder section of the Methodology chapter is now the split-sample section: why the two windows are estimated apart and where they start and end (dates from keys), the specifications searched, the descriptive label on the rank after the closure and the thin flag, the error-correction model at rank one in each window, the headline comparison on each window's own vector with the common-vector arm beside it, the cells that carry the bootstrap checks, the yuan arm, and the law-of-one-price test with the reason it is run in dollars only. A subsection, "What Cointegration Can and Cannot Establish about a Crisis", gives the three-part answer to Weiner's objection and names three limits. The threshold section gains the post-break application: the relation fitted before the war and applied out of sample, the two arms, the bootstrap on the first only, both currencies, no weekly threshold after the closure, and the reading of the band beside the dispersion of the spread. The two sentences of that section that the new bootstrap cells made untrue are corrected exactly as in D-067, so the two branches agree. A guard test pins each statement to the table that shows it.

**Choices.** (1) *The bypass figure is left out.* The proposal's part (b) cites 3.5 to 5.5 million barrels a day of bypass capacity against about 20 million of normal flow; no source for it has been checked, so the subsection states Weiner's mechanism in words, cites him for it, and says the closure is a disruption to which it *may* apply. The figure can be added when its source is verified. (2) *Weiner's words are paraphrased, with the pages the literature chapter already cites* (pp. 225 to 229), and not quoted, because the quotation's page is not recorded in the summary. (3) *The limits are written as limits.* One regime and one event; a descriptive rank and little power; and the rule that no cointegration is not fragmentation unless the threshold test also finds no mean-reverting outer regime. (4) *The band is not a cost.* The subsection and the threshold section say the band describes how the spread behaved and is not a measured cost of arbitrage, as the results chapter does. (5) *The thin rule is described, not quantified.* Its share is a tuning choice of the stage and is written as "most of the rows", so no number is typed. (6) *The answer admits its dependence on the vector.* The adjustment after the closure is conditional on a cointegrating vector estimated on the same short window, so part (a) says that the comparison is repeated at the vector of the earlier window, which is the common-vector arm. (7) *The chapter says what was added after estimates were seen.* Its paragraph on what was not fixed in advance now lists the reliability condition on a claim of widening, the thin flag, the three further bootstrap cells and the re-centred arm, as the review of 1 November asked.

**Cost.** The chapter now describes things the results chapter reports in sections not yet written (the post-break VECM), so those sentences point forward to results that are not in the document yet. The law-of-one-price paragraph states the test in words and does not give its statistic as an equation. The bypass-capacity premise of the mechanism is left unquantified.

## D-069 — The rolling estimate of Shanghai's adjustment, and what it can and cannot show (THS-55, 2026-11-01)

**What was built.** `src/cointegration/rolling.py`, a stage registered after `headline`, writes **T34** (27 rows), **F5** and 29 `rolling_*` keys (1,169 in all; the prefix is `rolling_` and not `roll_`, which is the contract-roll stage's, and which notebook 02's provenance stamp hashes), and `core_lib.vecm_tests.alpha_band`, the public single-window bootstrap interval it uses. The headline model (dollar prices in levels, two lagged differences, rank one imposed, 20 April 2020 kept) is estimated on a window that slides along the full daily panel. The stage takes about 20 seconds on the pool, and 1.3 seconds is what one window's 2,000 draws cost, so the figure was never expensive; the schedule, not the compute, was the reason it was the first item to cut.

**Choices.** (1) *The window is as long as the sample after the closure*, 147 days, counted from the panel and not typed, and windows are laid back from the last day at half a window, so there are 27, the last being exactly the sample after the closure. That gives a check (the last window's estimate equals the headline post-break `alpha`, in a test and in the Results chapter), bands of comparable width in every window, and Aluigi et al.'s down-sampling against windows that overlap almost completely. Daily only: the weekly sample after the closure has 29 rows. (2) *Two arms*: the cointegrating vector re-estimated in each window, as the headline test does, and held at the pre-war vector, the common-vector arm of the test, since Shanghai's coefficient in the vector moves. (3) *Studentised 90 per cent bands, from blocks of the registered length and from independent draws* (D-038). A percentile band of the draws sits 0.006 to 0.011 above the estimate in the latest windows, because the vector is re-estimated in every draw, so it can miss its own estimate; the studentised band is centred on the estimate, as the headline test's p-value is formed. (4) *Flags, not drops*: windows that straddle 2 March (2) and windows that hold 20 April 2020 (2) are marked in the table and the figure. (5) *The prose is one paragraph in a short section of its own* and the Post-Break VECM section is left for THS-56.

**What it showed.** The estimate is very variable before the war. With the vector re-estimated, `alpha_SC` runs from -0.24 to 0.69 over the 24 windows that end before the closure (0.07 on the whole pre-war window), and the band from blocks lies wholly above zero in 12 of them; with the vector held it runs from 0.02 to 0.68 and 10 bands lie wholly above zero. The sample after the closure gives -0.001 with a band of -0.15 to 0.13 (blocks; -0.15 to 0.16 independent), and 0.03 with -0.14 to 0.12 with the vector held. Six of the 24 earlier windows have an estimate as low or lower in the first arm, and three in the second. So the post-break estimate lies inside the range that the earlier windows span in both arms, and a window of this length cannot by itself tell a fall from the variation that is there without one. That agrees with the headline test (D-064: `z` 1.01, p 0.157) and with the power the limitations record, and it is a description, not a second test.

**A defect the review of 1 November found and this entry now describes correctly.** The first version of `alpha_band` resolved the vector to the window's own estimate and handed that on, so the arm that was to re-estimate the vector in every draw held it: the reduced-rank regression ran once, not in every draw. The bands of that arm were conditional on the vector, narrower than the ones above (the last window's, -0.10 to 0.08; 16 pre-war bands above zero where 12 are). The point estimates and the arm that holds the vector were never affected, and the headline test (T15, T31) takes another path (`bootstrap_alpha_z`) and is unchanged. Tests now check that the vector is re-estimated in every draw unless one is given, that the two arms differ, and that the band is read from the right arm's draws; a planted mutant of the defect is caught.

**Cost.** The windows overlap by half, so the points are dependent and the bands, which are each window's own, do not carry that; the figure is not read for a trend and no null distribution is attached to any pattern in it. The two windows that straddle the closure mix the regimes, one of them having a single row after it, so the post-break end of the figure is one window. Rank one is imposed whatever the trace test says (D-063), and the standard error of each estimate is conditional on the vector, which is why the bands are the bootstrap's. A window that holds 20 April 2020 carries the spike of that day (the headline keeps it). The thesis prose is the paragraph in the new section of the Results chapter; the Post-Break VECM section is THS-56.

## D-070 — The Post-Break VECM section of the Results chapter: the headline result and its limits (THS-56, 2026-11-01)

**What was written.** The placeholder section of the Results chapter is now "The Error-Correction Model After the Closure", with two tables read from T15 and T31 in the Typst source (no number typed): the headline model before and after the closure (adjustment of Brent, Shanghai and WTI with standard errors and the likelihood-ratio p-values, the speed of the spread, its half-life and the trace rank) and the headline test in every dollar specification, 10 daily and 9 weekly, with the headline in bold and the thin rows marked. The prose gives, in order: the rank, labelled descriptive; the headline test of Shanghai's adjustment and its bootstrap and likelihood-ratio checks, in the pre-registered wording ("not detectable in this sample"); the cointegrating vector, with the pre-war vector held; the specifications, with the five that reject stated plainly; the half-life; the yuan; the law of one price; and a closing sentence that none of this is read as fragmentation. The section that describes the band (pre against post) was already written (D-067, D-068) and is untouched.

**Choices.** (1) *Two tables*, so that the five rejecting cells and the Brent and WTI results can be checked in the thesis body and not only summarised. (2) *Yuan as one paragraph in the section*, since SC is analysed in both currencies (the project's data rule 5); the paragraph says the two systems are not one system in other units because the exchange rate moves, and picks neither (D-066). (3) *The law of one price as one short paragraph*, so that the test the Methodology chapter describes has its result in the thesis. (4) *The rejecting specifications stated plainly beside the headline*: all five use fewer than two lagged differences, none with two or more rejects, none is the pre-registered headline, two others lie at the margin (p of 0.050), and the rows are not corrected for the number tried. (5) *No statement about the direction of adjustment across the windows*, because the vector differs (Shanghai's coefficient in it is -0.32 before and 0.06 after), and none of fragmentation, on the pre-registered rule.

**What the writing found.** Reading the two windows together, Shanghai's coefficient of adjustment after the closure is near zero for two reasons that the headline test cannot separate: it may not respond, or it may hardly enter the relation; the pre-war vector held fixed gives 0.03 (standard error 0.07), which is no more informative than the headline. Before the war every series adjusts; after the closure Shanghai and Brent are not distinguishable from zero and WTI is. The guard test caught one typed date in a table header (the day WTI settled below zero) that the first draft had written by hand; it now comes from the key.

**What the review of 1 November added.** The first version did not say where the headline order of two lagged differences comes from. It is the replication's, which was chosen after a preliminary run (the Methodology chapter says so), and neither criterion selects it in this cell: Schwarz picks 4 lagged differences before the closure and 1 after, Akaike 7 in both windows. Only an order that both windows estimate has a row in T31, so the Schwarz order before the closure has none, and the two specifications at p of 0.050 (no rejection by the third decimal) are the Schwarz order after the closure and the Akaike order. The failure to reject therefore holds at the criteria's own picks, but only at the margin, and the section now says so, names the picks (read from T15, not typed), limits its opening sentence to the headline specification, states that one relation is imposed in each window, and cites the rank table after the daily rank only. The guard test pins that the headline order is not a criterion's pick and that the margin cases are exactly the two picks.

**Cost.** The section is long for the Results chapter (about 4 pages with its two tables) because every specification is reported. Its claims are descriptions of one window and one event, and the weekly rows carry no information. No limitation is added: D-064 and the entries of THS-51 already record the power of the test, the dependence on the specification and the vector, and the conditional standard errors, and the section points to them in the way it is worded.

## D-071 — The scope of the thesis: Tier B, the full risk chapter (THS-57, 2026-11-01)

**Decision.** The author chose Tier B at Gate 3, on the evening of Sunday 1 November 2026: Chapters 1 to 8 with a full risk chapter. The risk work stays as the plan sets it out: hedge ratios and hedge effectiveness with a rolling estimate (T18, F7), value at risk and expected shortfall (T19), and the Kupiec and Christoffersen coverage tests (T20, F8), which are the issues THS-59 to THS-61, and the text of the chapter, THS-62. The pre-registered hypothesis H3, that hedge effectiveness falls and the pre-war model fails Kupiec coverage after the closure, is therefore tested in full.

**The rule it rests on.** The plan's scope decision reads "Tier B if Gate 3 passed on time and Gate 2 slipped at most 3 days, Tier A otherwise". Gate 2 passed one day late, inside the three days (the sprint retrospective). Whether Gate 3 passed on time is the author's reading: its first three conditions are met on 1 November (the post-break adjustment with its standard error and the headline test, the threshold before and after with its intervals, and the sentence of `main_result.md`), and the fourth, the adversarial review, had its first pass on the same day (D-072) and keeps its Monday block for the written chapters. Tier B is chosen on that reading, and this entry does not claim more than the author has said.

**Alternatives.** Tier A, the risk chapter cut to a four-page section of Chapter 5 with a hedge ratio, hedge effectiveness and one value-at-risk table and no backtests, which would have freed about 10 hours for the Introduction and Conclusion.

**Cost.** Those 10 hours are not freed. The risk code (`core_lib/hedging.py` and `coverage.py`, neither started) and its tests, and the chapter, now sit in the same week as the full draft of Chapters 1 and 8 and the polish; the body is already about 63 pages against the plan's 42 at this gate and 58 for the finished thesis, and D-004 has already left the polish week with no slack. How the trim is shared is not decided here. The analysis freeze on 8 November does not move. This entry sets no later trigger for dropping to Tier A; any such change is the author's decision and a new entry.

## D-072 — The adversarial review of the headline test: five checks as a stage, and what they showed (THS-57, 2026-11-01)

**What was built.** D-003 and D-004 schedule an attack on the main result before it is written up. Its first pass was run on 1 November as exploratory scripts, on the panels and the committed tables, each of which first reproduced the headline (alpha_SC 0.073 before the closure and -0.001 after, z 1.005) and the ten daily z of T31 to the digit. Because a number from an exploratory script cannot be quoted, the author chose to turn the checks into a stage and to leave the sentence of `main_result.md` as it is. `core_lib/vecm_tests.py` gained one-day dummies for chosen rows in the Johansen step and the regression (`impulse_columns`, an `exog` argument), White's standard error of the adjustment (`robust_alpha_se`) and what each row contributes to it (`alpha_contributions`), each with a planted test and a mutation sweep. The new package `src/robustness/` holds the stage `review` (modules `review`, `arms`, `roll_days`), which writes **T35** (59 rows) and 79 `review_*` keys; it needs no bootstrap and runs in about a minute. `robustness` imports `common`, `ingest`, `cointegration` and `breaks`. The parameter sweeps of THS-70 (T21) are not these checks and stay a later module of the same package.

**The choices the author made.** (1) The checks are a stage and the sentence stays. (2) The headline cell is the one of T31: daily, dollars, 20 April 2020 kept, two lagged differences.

**Further choices.** The placebo draws 300 sets of dummies (`roll_days.PLACEBO_DRAWS`) from a stream of `config.SEED` and the table's own tag, 35. The displaced splits are minus 60, 40, 20, 10, 5, zero and plus 5, 10, 20, 40 trading rows, at orders 2, 7 and 1; the main-contract arm is read at orders 0, 1, 2 and 7. The main contract is the settlement column of `SC0` with its zero settlements nulled (D-013), converted at the panel's rate, read from the vintage the panels were built from through the snapshot. Roll days come from T2 whatever their method, and a roll day on a day Shanghai did not trade (nine of the 276 before the war, which fall on its holidays) puts its dummy on the next row, whose change carries the step (the review of the pull request found that the first version left those days out); arm B takes the Brent and WTI rolls the jump detector found, the only ones not assumed from the expiry rule. The share of the numerator of alpha_SC that roll days carry is reported before the war only, because after the closure the estimate is nearly zero and a share of it is not a share of anything (the first version printed shares of 1,500 per cent and more).

**What changed while it was built.** (1) The first reading of the roll-day result was that roll days drive the adjustment regression. The shares say otherwise: roll rows are 0.142 of the pre-war rows and carry 0.119 of the numerator, and with the vector held at the headline's the dummies leave alpha_pre at 0.074. What collapses it is the vector: with the dummies in the Johansen step Shanghai's weight in the pre-war vector goes from -0.32 to -0.07. (2) The exploratory script took the highest order as 7; the stage takes the highest order estimated and publishes the order, so a different cutoff cannot break it.

**What it showed.** At the headline order no check rejects: the roll-day arms give z from -0.82 to 0.36, the main contract 0.93, the ten displaced splits -0.85 to 1.21 and White's errors 0.80. Four things qualify that. (1) *The headline cell is not well specified.* Its pre-war residuals are serially correlated (Ljung and Box, ten lags, p of 0.0001); all five rejecting specifications have such residuals before the war; the two whose residuals are white in both windows do not reject, and one of them is the highest order (7 lagged differences), whose z of 1.6415 (p 0.0503) misses the line by 0.003 and is 1.54 with White's errors. (2) *The pre-war benchmark depends on the vector.* Dummies on every roll day take alpha_pre from 0.073 to 0.005 and Shanghai's vector weight from -0.32 to -0.07; 300 draws of as many dummies on days that are not roll days leave alpha_pre at a median of 0.075 (5th to 95th percentile 0.041 to 0.102), none as low. The pre-war significance of alpha_SC thus rests on a vector that roll days help to shape. (3) At the highest order and at one lagged difference, 4 of the 20 cells (ten splits at each of the two orders) reject, one at z of 3.49. (4) White's standard error after the closure is 0.090 against 0.071, so the usual error is too small; White's error does not allow for serial correlation. The main contract gives the same pattern as the nearest (z 0.93, only the order with no lagged difference rejects).

**Cost.** Each number is one cell and one data vintage; the table is not corrected for the number of orders, splits and arms tried; Ljung and Box's test over-rejects when the residuals are also heteroskedastic, which the pre-war ones are (an ARCH test in the exploratory run rejects at p below 0.001, and is not in T35); no heteroskedasticity- and autocorrelation-consistent error was run; the arm that takes SC's measured gaps out of its level is crude, because a back-adjusted level is not a price and carries the trend of eight years of positive roll gaps. The review does not decide the scope or the verdict: D-071 records the author's scope decision, Tier B, and the verdict is the author's. The sentence of `main_result.md` is unchanged.

## D-073 — The hedge ratios of the risk chapter: returns with roll days dropped, two hedges, a rolling window as long as the post-break sample (THS-59, 2026-11-05)

**What was built.** Stage E, step 1 and 2 of the proposal, in the code only. `core_lib/hedging.py` holds the minimum-variance hedge ratio as the least-squares slope of the exposure's return on the hedge's with its standard error (Ederington 1979), hedge effectiveness as one minus the ratio of hedged to unhedged variance (the R squared at that ratio, and negative for a stale one), and the `arch` stationary bootstrap of both with the pairs resampled together, each with a planted test and a mutation sweep (19 planted defects across the three modules, every one caught). The new package `src/risk/` holds `returns`, shared, and the stage `hedge`, which writes T18, F7 and the `hedge_*` keys. `risk` imports `common` and `cointegration`.

**What the run found** (T18, the headline arm with roll days dropped; `uv run -m src.run_all --stage hedge`, run on 10 November; every figure is a row of the table). Brent: ratio 0.139 (standard error 0.020) and effectiveness 0.027 (90 per cent interval 0.013 to 0.042) before the war on 1739 returns; ratio 0.224 (0.081) and effectiveness 0.056 (0.022 to 0.104) after the closure on 134; the pre-war ratio applied after the closure gives 0.047, and the fall in effectiveness is −0.029 (−0.080 to 0.007), with 0.904 of the draws at or below zero; WTI: ratio 0.084 (standard error 0.017) and effectiveness 0.013 (90 per cent interval 0.004 to 0.032) before the war on 1734 returns; ratio 0.212 (0.078) and effectiveness 0.054 (0.022 to 0.107) after the closure on 133; the pre-war ratio applied after the closure gives 0.034, and the fall in effectiveness is −0.040 (−0.094 to −0.003), with 0.967 of the draws at or below zero. The unadjusted arm gives effectiveness 0.045 and 0.063 for Brent, 0.028 and 0.050 for WTI, before and after. Effectiveness lies between about 1 and 6 per cent in the pre-war and post-break windows of both arms (0.000 to 0.142 in the rolling windows), well below the benchmarks of Di et al. (limitations: of order of magnitude only); no cause is diagnosed here. The figures are the table's, not a verdict on H3.

**The specification, as the task description of THS-59 sets it.** (1) *The exposure* is Shanghai crude in dollars, as Stage E fixes it, and *the hedge instrument* is Brent futures and, beside it, WTI futures. (2) *Daily log returns* between consecutive complete rows of the thesis's daily panel, so both legs span the same days and no return is formed across a forward-filled price. (3) *Every row on which either leg rolled is dropped*: a roll day of Shanghai or of the hedge instrument in T2, placed on its own row or, when Shanghai did not trade that day, on the next row, whose return spans it, as the review's roll-day dummies place it (D-072). This is option A of D-011, applied to all three series alike: the Brent and WTI gaps cannot be measured from the front line, so dropping the day is the one adjustment the three legs can share. A roll of the other Atlantic contract is not a roll of this hedge and is kept. (4) *The unadjusted arm* keeps every row and is reported beside the headline as a sensitivity, never instead of it. (5) *Each window is differenced within itself*, as the split-sample models are, so the return that spans the closure belongs to neither window. (6) *The rolling window is as long as the sample after the closure*, read from `rolling.width_of`, the length the rolling adjustment uses (D-069), laid back from the last row at half a window, so its last window is the post-break sample and reproduces the post-break row; the windows overlap by half and the figure is a description, not a test. (7) *The seeds* carry the tag 36, so no other table draws from the same stream.

**Further choices.** (1) *The plan's 52-week window is not used.* The plan's row for 2 November names a 52-week rolling ratio; the task description names a window as long as the post-break sample. A 52-week window is longer than the sample after the closure, so no window of that length could lie after it, and the task description is followed. (2) *Intervals are percentile intervals* at the level of the rolling adjustment's bands, from `config.N_BOOT` draws in blocks of mean length `config.BLOCK`; the ratio also carries its least-squares standard error, which assumes serially uncorrelated residuals. (3) *A log return into or out of a price at or below zero is undefined* (the WTI settlement of 20 April 2020), so those two WTI rows are dropped in both arms and counted in the table, rather than replaced by a sign-safe return of another kind. (4) *The post-break row carries two things H3 needs and nothing decides*: the effectiveness after the closure of the pre-war ratio, the hedge a refiner would have carried into the closure, which can be negative; and the fall in effectiveness from the pre-war window with an interval read from the pre-war draws minus the post-break draws, which are drawn from separate streams on disjoint windows, with the share of those draws at or below zero. Neither is a pre-registered test, and the verdict on H3 is the author's. (5) *Di et al.'s three benchmarks* are published as `hedge_di_he_*` keys from a constant in the stage that cites their Table 10, as the replication targets are held in `johansen` and `vecm`, so the chapter quotes them through `numbers.json` and types none.

**The author's four answers of 1 November.** The task description builds "on the author's four answers of 1 November" on the risk design. They are not recorded in the decision log, the errata, the research reports of November or the plan, so this entry does not cite them; the specification above is the task description's, and if the four answers differ from it in any point, the author's answers govern and this entry is amended.

**Alternatives.** Option B of D-011, per-contract history for the Atlantic legs, which no free source supplies for Brent; returns with the SC roll gap measured and taken out and the Atlantic roll days dropped, which treats the legs differently; a dynamic ratio from a multivariate GARCH model as Di et al. estimate it, which the knowledge base (F5) sets aside for a rolling least-squares ratio and the scope excludes.

**Cost.** The comparison with Di et al. is of order of magnitude only (limitations). Dropping roll rows removes, with each roll step, whatever genuine price move that day carried (T18 counts the rows dropped in each window); where an assumed Brent or WTI expiry misdates the switch, the step can fall on a row that is kept. The post-break window holds one regime and one event, so its ratio and effectiveness describe this sample. Each number is in-sample except the effectiveness of the pre-war ratio after the closure. The bootstrap resamples pairs in blocks and so allows for serial dependence of each window's returns, but not for the dependence between overlapping rolling windows.

## D-074 — Historical-simulation risk measures and the coverage backtests in `core_lib` (THS-61, 2026-11-05)

**What was built.** `core_lib/coverage.py` holds historical-simulation value at risk and expected shortfall, the same with a stationary-bootstrap standard error and percentile interval (`arch`'s `StationaryBootstrap`, a seed or a generator passed in), the hit sequence, and Kupiec's (1995) unconditional-coverage test, Christoffersen's (1998) independence test and the conditional-coverage test as their sum, each returning its statistic, p-value and counts. It is pure and knows nothing about oil; the stages that use it (T19, T20, F8) are later issues and no real number is produced here.

**The method choices.** (1) *Level, sign and hit.* `level` is the confidence level everywhere (0.95, 0.99), so the nominal exceedance rate is one minus it; both risk measures are positive losses; a hit is a return strictly below minus the VaR, so a return equal to it is not one. (2) *The quantile.* VaR is minus the empirical quantile at one minus the level with `numpy`'s linear interpolation (Hyndman and Fan's type 7) by default, and expected shortfall is minus the mean of the returns at or below that quantile, so it is never below the VaR. The alternative definitions differ by up to one order statistic, which on a short window is not small: at 99 per cent on 147 rows the quantile sits between the second- and third-smallest returns, and a lower-order-statistic definition would give a different VaR and a tail of a different size. The interpolation is an argument, so a stage can change it; this entry fixes the default. (3) *The sum.* Kupiec's statistic is taken on all observations, as it is reported alone, and the conditional-coverage statistic is its sum with the independence statistic on the transitions, which equals the joint Markov likelihood ratio to first order only (the knowledge base, F10, records the size of the difference). (4) *Zero hits.* Every `n log q` term is `scipy.special.xlogy`, and a transition probability with no row behind it is reported as missing and contributes nothing, so no hit, every day a hit, or a single hit on the last day gives a finite statistic.

**What the tests plant.** Kupiec's statistic against a hand computation (20 days, 3 hits, nominal 5 per cent: 2.8100, p of 0.0937); a hand-built stream whose transition counts are asserted exactly, because `n01` and `n10` differ by at most one in any binary stream and a test that only asks whether a clustered stream is rejected let a swap of them survive (the mutation sweep showed it: only the exact-count tests catch it); a clustered Markov stream that independence rejects in every draw and Bernoulli streams it rejects at about its size; rates too high and too low that Kupiec rejects; the knowledge base's run of 100 consecutive hits that Kupiec passes and the joint test rejects; and the closed-form normal VaR and expected shortfall, with bootstrap intervals that cover them in about nine samples in ten. Nineteen mutations, flipped inequalities and swapped counts among them, are each caught.

**Cost.** The chi-squared references are asymptotic, and on the post-break window they are poor: by exact enumeration over the binomial, on 147 days at 99 per cent Kupiec's test rejects only for five or more exceedances, cannot reject zero (p of 0.086), has a true size of 1.7 per cent, and rejects a model whose true rate is twice the nominal in 17 per cent of samples and three times it in 45 per cent. Neither test looks at the size of an exceedance, and the independence test sees first-order clustering only. These are limitations of the risk chapter; the bootstrap of the critical values that the knowledge base suggests for small counts is not built.

## D-075 — Value at risk and expected shortfall of Shanghai crude, unhedged and hedged: returns, one reference price, no exceedance counting (THS-60, 2026-11-10)

**What was built.** Stage E, step 3 of the proposal. The stage `var` in `src/risk/var.py` writes T19 and the `var_*` keys, on `core_lib/coverage.py` (D-074) and the returns of `src/risk/returns.py` (D-073). It reads the daily panel and T2 and imports `common` and `cointegration`, as `hedge` does. Its seeds carry `SEED_TAG` 37, so no other table draws from the same stream. Twelve tests cover it, and a mutation sweep of sixteen planted defects (a ratio estimated on the scored window or on the other arm, a flipped sign, a missing reference price, a collapsed seed, a strict tail, a wrong interval level, swapped windows and others) is caught in full. The first sweep let three survive and the review found a fourth, each a test that was weaker than its name: the unadjusted arm and the ratio of the same arm were never exercised because the planted panel has no rolls, the tail never met a tie at the quantile, and no test pinned the interval level.

**The specification, as the author chose it on 10 November.** (1) *The measures are estimated on returns*, not on a P&L in dollars: the unhedged return is the daily log return of Shanghai in dollars, and the hedged return is that minus `h` times the return of Brent or of WTI futures. (2) *`h` is the minimum-variance ratio of the same arm estimated on the pre-war window*, and the post-break row is scored with that ratio, the hedge a refiner would have carried into the closure (the out-of-sample effectiveness of T18, D-073); the post-break row never uses a ratio estimated on its own rows. (3) *A loss in dollars is the loss in returns times one reference price*, the last pre-war Shanghai price in dollars (69.26 dollars per barrel, the key `var_ref_price`), for every row, so a pre-war and a post-break loss are in one unit. (4) *Both positions are built on the same rows*, the arm's sample for that hedge instrument, so a hedged and an unhedged row differ only by the hedge. (5) *Levels 95 and 99 per cent*, both hedge instruments, both arms of D-073 (roll days dropped, the headline; unadjusted, the sensitivity), the pre-war and the post-break window: 32 rows. (6) *Every row carries a stationary-bootstrap standard error and 90 per cent interval* from `coverage.bootstrap_risk` at `config.BLOCK` and `config.N_BOOT`, in returns and in dollars, and the number of returns in the tail. (7) *No exceedances are counted*: the backtests are T20 and F8 (THS-61).

**What the run found** (T19, the headline arm with roll days dropped, Brent, in dollars per barrel with the 90 per cent interval; `uv run -m src.run_all --stage var`, 14 seconds; every figure is a row of the table). Before the war, on 1739 returns, at 95 per cent the unhedged value at risk is 2.39 (2.10 to 2.85) and the hedged one 2.41 (2.13 to 2.69), and the expected shortfalls are 3.77 and 3.71; at 99 per cent the value at risk is 4.72 (3.89 to 5.44) unhedged and 4.59 (3.81 to 5.55) hedged. After the closure, on 134 returns, at 95 per cent the unhedged value at risk is 3.68 (3.05 to 4.72) and the hedged one 3.54 (2.95 to 5.10), and the expected shortfalls are 5.64 and 5.67; at 99 per cent the value at risk is 7.37 (3.76 to 8.24) unhedged and 7.30 (4.11 to 8.38) hedged, on a tail of two returns. In every Brent cell of this arm the hedged interval overlaps the unhedged one, for both measures and both levels, as T18's effectiveness of 2.7 per cent before the war and 5.6 after the closure for Brent would lead one to expect (the ratio is 0.139). The WTI hedged value at risk at 95 per cent is 2.42 before the war and 3.81 after the closure. The 95 per cent value at risk after the closure is about one and a half times its pre-war value for the unhedged position, and the two intervals do not overlap. These are the table's figures, not a verdict on H3.

**Further choices.** (1) *The quantile* is `coverage`'s linear interpolation (D-074). (2) *Roll rows are dropped in the post-break window too*, as in T18; a roll step is not a price move, but dropping it removes whatever genuine move that day carried, which on the post-break window removes 12 of 146 returns for Brent and 13 for WTI (T19 reports the unadjusted arm beside it; limitations). (3) *The two WTI rows with an undefined return* (the settlement at or below zero, 20 April 2020) are dropped in both arms and counted in T18, as in D-073. (4) *Dollars are published for every row and every bound*, so that no loss in the text is a bare point value; the table also carries the returns. (5) *The `var_*` keys are the dollar values with their bounds*, for both arms (`_unadj` for the sensitivity); the returns, standard errors and tail counts are in T19 only.

**Alternatives.** A P&L in dollars on prices, which mixes the level of a price with its change and was not chosen; a ratio re-estimated on the post-break window, which would score the hedge in sample and is T18's other column; a filtered historical simulation or a GARCH forecast, which the scope excludes.

**Cost.** A return-based measure scaled by one price is not exact for a one-day move as large as a post-break one. On the post-break window the 99 per cent tail holds two returns, so the expected shortfall is the mean of the two worst days and the value at risk interpolates between the second- and third-worst (0.1134 and 0.0923 in log returns for the unhedged Brent position), and the upper bound of a bootstrap interval cannot exceed the worst return in the sample, which is why the 99 per cent expected shortfall after the closure has an upper bound at the loss of its worst day. The ratio is fixed on the pre-war window, so the hedged post-break row measures the hedge a refiner would have held and not the best one available after the fact. Every interval allows for serial dependence in blocks but not for a change of regime inside a window.

## D-076 — The 52-week rolling hedge ratio, and what "roll-adjusted" means for the hedge ratios (THS-59, 2026-11-10)

**What changed.** T18 and F7 gain the plan's 52-week rolling ratio beside the windows as long as the post-break sample. This amends the first of D-073's choices, which left the 52-week window out because no window of that length could lie wholly after the closure. That is true but is no reason to omit it: the windows that straddle the closure are flagged, as in T34, not dropped, and the Jira requirement of THS-59 reads "plus 52-week rolling". D-073's other choices stand, and nothing it produced moved: the 116 rows of T18 and every earlier key are unchanged, because the seeds of the 52-week windows carry a kind and those of the others do not.

**The specification.** A window is 52 weeks of the Shanghai calendar: the complete rows of the last 364 days of the sample, 241 of them, so shorter than 260 where the calendar has holidays. The windows are laid back from the last row at half a window (`rolling.windows`), which gives 16, and each holds the returns whose two days lie in it. Both hedges, both arms, the same pair bootstrap at `config.BLOCK` and `config.N_BOOT`, the same flags. The rows are labelled `Rolling 52 weeks` in `sample`; the new keys are `hedge_*_year_*` (18 of them); F7 is now two columns, the windows as long as the post-break sample and the 52-week ones, a row for each hedge.

**What the run found** (T18, the headline arm with roll days dropped, 90 per cent intervals; `uv run -m src.run_all --stage hedge`; every figure is a row of the table). Brent: across the 16 windows the 52-week ratio ranges from −0.034 to 0.216; the last window, 9 October 2025 to 30 September 2026, holds 218 returns once 22 roll rows are dropped and gives a ratio of 0.216 (standard error 0.063, interval 0.128 to 0.306) and an effectiveness of 0.052 (0.023 to 0.089). WTI: the range is −0.039 to 0.193; the last window gives 0.193 (0.060, 0.108 to 0.316) and 0.045 (0.018 to 0.087). The unadjusted arm gives 0.220 and 0.061 for Brent and 0.194 and 0.049 for WTI in the last window. Two windows straddle the closure (those ending 8 April and 30 September 2026) and none lies wholly after it, so the last 52-week estimate blends both regimes and is not a post-break estimate; the post-break row of T18 is. These are the table's figures, not a verdict on H3.

**What "roll-adjusted" means here, the author's ruling of 10 November.** THS-59 requires Brent returns roll-adjusted. The author accepted option A of D-011, dropping every row on which either leg rolled and reporting the unadjusted arm beside it, as that adjustment for the hedge ratios, because the sizes of the Brent and WTI roll gaps cannot be measured from free data (D-011). Two alternatives were declined: subtracting the measured Shanghai gap while dropping the Atlantic roll rows, which treats the legs differently (D-073), and waiting for per-contract Brent history, which no free source supplies.

**Still open for THS-59.** The comparison with Di et al.'s 0.359, 0.109 and 0.090 is published as the `hedge_di_he_*` keys and is of order of magnitude only (limitations); the sentence that makes it, and the thesis paragraph, are THS-62.

**Cost.** The 52-week windows overlap by half, so the points of the figure are dependent and their bands, each a window's own, do not carry that. A window of 52 weeks is a year of the sample, so its estimate in the last two windows mixes the regime before the closure with the one after it. Each window drops its roll rows (22 of 240 returns in the last one for Brent), and where an assumed expiry misdates a roll the step stays in.

## D-077 — Coverage backtests of the pre-war value at risk against the closure, and the extra expected shortfall (THS-61, 2026-11-11)

**What was built.** The stage `backtest` (`src/risk/backtest.py`) writes T20 (16 rows: hedge instrument, arm, position and level, 95 and 99 per cent), F8 (the post-break returns against minus the pre-war value at risk) and 147 `bt_*` keys. Its seeds carry the tag 38. Two refactors came with it and moved nothing: `core_lib.coverage.risk_draws` is the bootstrap draws that `bootstrap_risk` already took its errors from, now callable on their own, and `returns.pre_war_ratio` and `returns.positions` are the ratio and the two positions that `var` built inline. T19 and every earlier key were regenerated and are identical.

**The test.** The forecast is the value at risk of the pre-war window (T19's own), fixed before the war and held through the closure, the way a refiner who sized the book in February would have held it. A hit is a post-break return strictly below minus that number, in the position's own units: the exposure alone, or the exposure hedged with the pre-war ratio of the same arm, so that no window is scored with a ratio it estimated. The hit sequence, in the order of the days, goes to Kupiec's test, Christoffersen's independence test and their sum (`core_lib.coverage`). Beside Kupiec's chi-squared test, which is two-sided and asymptotic, the table carries the exact one-sided binomial test of too many hits (the author's choice, 11 November, over replacing Kupiec's), because at 99 per cent the window expects 1.34 hits and the chi-squared reference is poor there (D-074). No level is declared the primary one: both are reported, the 16 rows are not adjusted for multiple testing, and the table writes no verdict.

**The extra shortfall.** Each row carries the expected shortfall of the post-break window less that of the pre-war window at the same level, in dollars per barrel (the reference price of T19), with a 90 per cent percentile interval from the post-break bootstrap draws less the pre-war draws. The two windows are disjoint and each has its own seed, so the draws are independent. The share of the differences at or below zero is carried beside it.

**What the run found** (T20, 134 post-break returns for Brent and 133 for WTI in the headline arm; `uv run -m src.run_all --stage backtest`; every figure is a row of the table). At 95 per cent the pre-war value at risk is exceeded 17 times for Brent and 20 for WTI where 6.7 and 6.65 are expected, hedged or not, and Kupiec's p-value is at most 0.0006 in all eight cells (headline and unadjusted); the exact binomial agrees. At 99 per cent the counts are 4 for Brent and 3 for WTI where 1.34 and 1.33 are expected: Kupiec's p-values run from 0.062 to 0.262, so no cell rejects at 5 per cent, while the exact binomial gives 0.046 for Brent in the headline arm (hedged or not) and 0.149 for WTI. The two tests of the rate therefore part company in two cells, Brent in the headline arm, hedged and unhedged (Kupiec 0.062, the exact binomial 0.046); the hedged cells of the unadjusted arm, with 4 hits on 146 returns for both instruments, give 0.082 and 0.060, above 5 per cent in both tests. The thesis states which test it reads and why. Christoffersen's independence test never rejects (p from 0.19 to 0.94, at most four pairs of consecutive hits), so the conditional-coverage test rejects at 95 per cent (p at most 0.0021) because of the rate and not at 99. Hedging with the pre-war ratio (0.139 for Brent, 0.084 for WTI) leaves the hit counts of the headline arm unchanged at both levels. The extra shortfall at 95 per cent is 1.87 dollars per barrel for Brent unhedged (interval 0.02 to 3.43) and 1.85 for WTI (0.17 to 3.26), and at 99 per cent 2.39 (−0.84 to 3.12) and 1.96 (−1.23 to 2.75); only the intervals at the 95 per cent level exclude zero, and the Brent ones barely (lower bounds 0.02 unhedged and 0.01 hedged). These are the table's figures, not a verdict on H3.

**Cost.** (1) The pre-war value at risk is a static forecast, never updated; a model re-estimated on a rolling window would adapt, and this is not that test. (2) At 99 per cent a single hit moves the exact test across 5 per cent (in the headline arm 4 hits on Brent's 134 returns give 0.046 and 3 on WTI's 133 give 0.149; in the unadjusted arm 4 hits on 146 give 0.060), so a cell on either side of the line differs by one day. (3) The hit sequence is the sequence of kept returns: the headline arm drops 12 post-break rows for Brent and 13 for WTI, so two kept returns can have a dropped row between them and Christoffersen's test reads neighbours in the kept sample; the unadjusted arm keeps them. (4) The 16 rows are not independent: the two positions share their days and the 99 per cent hits are a subset of the 95 per cent ones. (5) The return across the closure, from 27 February to 2 March, belongs to neither window (`returns`) and is not scored: it is a gain of 6.95 per cent for the exposure and a roll row of both legs, below minus the pre-war VaR at neither level in either position, so scoring it would add no hit and one quiet day to the sequence (checked on the data; a test pins that the scored returns start on or after the break). The 134 and 133 returns are those after it. (6) The window is one regime and one event, and a return-based loss is not exact for a one-day move as large as the closure (D-075).

## D-078 — The refiner's tail: a price-rise side in T19 and T20 (THS-62, 2026-11-11)

**What changed.** T19 and T20 gain a column `side`: `price fall` and `price rise`. The price-fall side is what D-075 and D-077 built, the lower tail of the returns, the loss of a holder of barrels. The price-rise side is the lower tail of the negated returns, the loss of a refiner who buys them, estimated with the same pre-war ratio (a hedge of one side is the hedge of the other, negated), at the same levels, windows and arms. The author chose it on 11 November, after the plan for the risk chapter showed that the tables had measured one tail only and that the proposal's "a refiner's cost" did not say which; no earlier decision had settled it. The chapter leads with the refiner's tail and reports the holder's beside it. This is analysis added after the 8 November freeze, accepted by the author.

**What did not move.** The 32 rows of T19 and the 16 of T20 of the price-fall side, their seeds and their 1725 keys are identical to those on `main` (checked by comparing the tables and `numbers.json` before and after). The new rows have their own streams: the side offsets the position index in the seed by the number of positions, so a row of the price-fall side keeps the seed it had and no two rows share one. T19 now has 64 rows, T20 has 32, and 336 keys are new (192 `var_*` and 144 `bt_*`, 2061 in all); the price-rise keys carry `rise` before the measure (`var_brent_post_hedged_95_rise_var_usd`). F8 draws both tails in each panel, the price-fall hits in red and the price-rise hits in blue.

**What the run found** (T19 and T20, headline arm; `uv run -m src.run_all --stage var`, `--stage backtest`; every figure is a row of the tables). The refiner's tail fails the pre-war model much harder than the holder's. At 95 per cent the pre-war value at risk of the price-rise side is exceeded 26 times for Brent unhedged (25 hedged) and 27 for WTI, where 6.7 and 6.65 are expected, and at 99 per cent 13 and 14 times for Brent and 15 and 14 for WTI, where 1.34 and 1.33 are expected. Every Kupiec p-value of the side, in both arms, is below 0.00001, so the 99 per cent level rejects here where Kupiec's test did not for the holder (the exact binomial rejected there only for Brent in the headline arm), and the exact binomial agrees. Hedging with the pre-war ratio changes a hit count by at most one in the headline arm; in the unadjusted arm Brent at 99 per cent goes from 10 hits unhedged to 12 hedged. Independence rejects at 1 per cent in four cells at 95 per cent (WTI unhedged and hedged in the headline arm, p of 0.0038, and the unadjusted unhedged cells of both instruments, 0.0035): the hits cluster in March and again from July to September (F8), with 7 to 11 pairs of consecutive hits at that level against 3 to 4 for the holder. The extra expected shortfall at 95 per cent is 2.94 dollars per barrel for Brent unhedged (interval 0.81 to 4.34) and 3.04 for WTI (0.95 to 4.45), and 2.61 and 2.85 hedged (0.77 to 4.03, 0.91 to 4.31), so every 95 per cent interval excludes zero; at 99 per cent it is 3.14 (−0.36 to 4.22) and 3.39 (−0.20 to 4.41) unhedged and the intervals include zero. For comparison the price-fall extra shortfall is 1.87 (0.02 to 3.43) for Brent unhedged at 95 per cent. These are the tables' figures, not a verdict on H3.

**Cost.** (1) The return across the closure (27 February to 2 March, a gain of 6.95 per cent) belongs to neither window and is not scored (D-077). It is no hit for the holder and a hit at both levels for the refiner in every cell. The headline arm drops roll rows, so it would drop this one in any case; in the unadjusted arm, which keeps them, each price-rise count is one short of what scoring it would give, so there the exclusion works against the finding, not for it. (2) The refiner's loss is read from the price of Shanghai crude in dollars, a proxy for the cost of an Asian refiner's crude (Stage E), not from a book of positions; a refiner that had bought forward or passes cost through is not this one. (3) The hedge ratio is the same for both sides, a hedge of one is the hedge of the other, so the tables say nothing about an asymmetric hedge. (4) The price-rise hits cluster in a few weeks, so the 26 and 27 are not independent draws: the p-values of the rate test are read with the independence test beside them, and its rejection at 1 per cent in four cells (two in the headline arm) says the counts are fewer events than they look. (5) At 99 per cent the extra-shortfall intervals still include zero, on a tail of two returns after the closure.

## D-079 — The return across the closure is recorded in T20 and published (THS-62, 2026-11-11)

**What changed.** The return from the last pre-war day (27 February 2026) to the first post-break one (2 March) belongs to neither window (D-073) and is not scored (D-077). The risk chapter has to state it, and until now it stood only in prose (D-077 and D-078, the limitations and the `backtest` docstring), with no table column and no key. T20 gains two columns: `closure_return`, the return across the closure for the row's position (the exposure alone, or the exposure less the arm's pre-war ratio times the hedge, in the position's own sign), and `closure_beyond`, whether it would be a hit against the row's forecast, by the hit rule of `core_lib.coverage` (strictly below minus the pre-war VaR of the row's side). Four keys publish it: `bt_closure_return` (the exposure's return), `bt_closure_cells` (the rows of a side, 16) and `bt_closure_fall_beyond` and `bt_closure_rise_beyond` (the rows in which it would be a hit on each side). Nothing that existed moved: the 32 rows and 33 earlier columns of T20 and all 2061 earlier keys are identical to those on `main`; 2065 keys now. The chapter quotes the figure from `numbers.json` as it does every other number; the author chose this on 11 November.

**What the run found** (T20; `uv run -m src.run_all --stage backtest`; every figure is a row or a key). The exposure's log return across the closure is 0.0695, a gain of 6.95 per cent. It is a hit for the refiner (price-rise side) in 16 of 16 rows and for the holder (price-fall side) in none; the hedged positions' returns are 5.7 to 6.4 per cent. The two sides therefore treat it as the closure itself: a loss for a buyer of crude and a gain for a holder of it.

**Cost.** The column is the return the test leaves out, not a result of it, and is true of the headline arm only as a counterfactual: that arm drops the row as a roll row of both legs in any case, so only the unadjusted arm's counts would change by one (D-078). It uses the arm's pre-war ratio, not one estimated through the closure.

## D-080 — The robustness sweep of Appendix B is an audit of what exists, not a new stage (THS-70, 2026-11-13)

**What was decided.** THS-70 asks for a sweep table, T21, over six dimensions: sample start, break date, cutoff, currency, frequency and fill cap. The author chose on 13 November to audit the six against the results that already exist and to run only the gaps, and not to build the sweep stage. The audit found three dimensions varied: the break date is searched for (T11, T12, T24, T25), the split is moved by trading days (T35) and the test is run at the closure of 2022 (T13, T30); the currency is dollars and yuan (T31 and the unit-root tables); the frequency is daily and weekly (T31). The calendar is treated in two ways, the nulls-preserved calendar and the padded weekdays of the replication (T10). The start of the sample is not moved, and the estimate is shown across windows instead (T34 and the replication windows of T10). The cutoff and the cap on forward-filling are not varied.

**Why the gaps are not run.** The start of the sample, the cutoff and the cap are constants of `config.py` that every stage reads. A sweep over them rebuilds every table for each value and must write its results apart from the published tables, and the thesis has no module that does so; the package notes for `robustness` list the sweeps as a later module. So none of the gaps was run. Appendix B states the six dimensions in one table, says what was done for each and says that these three were not varied, and the Conclusion (Chapter 8) lists a longer cutoff as further work.

**Cost.** There is no T21: the number stays unused. The headline test is not shown to be robust to the start of the sample, the cutoff or the fill cap, and a reader can ask for any of them. The full pipeline run of 13 November (all 29 stages, 90 minutes on a machine shared with other work) reproduced every published key and figure, with last-bit differences in T10, T23 and T35 that are not committed.

## D-081 — The Background chapter explains the risk half, and the stationary bootstrap is cited (THS-66, 2026-11-13)

**What was decided.** On 13 November the author asked for the missing background to be added to Chapters 2 and 3 and for the overlaps between them to be removed. Chapter 2 gained a section on hedging and risk measures (hedge, basis risk, the minimum-variance ratio and its effectiveness, VaR and expected shortfall, the coverage and independence tests), the cointegrating rank and common trends, the four unit-root tests by name, the lag order and the likelihood-ratio test, and the bootstrap in plain language. Chapter 3 gained a paragraph on hedging with Shanghai crude. What the two chapters said twice is now said once: Fattouh's thresholds in Chapter 3, the unit-root rule in Chapter 5 (named in Chapter 2), the known-date design and Weiner's spot-price objection in Chapter 2, and the abbreviations in the first chapter that uses them.

**Two earlier choices changed.** (1) The house rule that no chapter may reference a section of Chapter 2 was written when Chapter 2 was a placeholder whose labels vanished from the final build. Chapter 2 is written, so the rule and its header comment were updated, and Chapter 3 links to Chapter 2 sections. (2) The author had chosen to name Politis and Romano (1994) in words with no bibliography entry. After the review of the pull request the author asked for every finding to be fixed, so the work now has an entry in `refs.bib` and is cited in Chapters 2 and 7.

**Cost.** Chapter 2 is longer, about 8 pages against a target of 6, and trimming it is still open. Chapter 7 now cites a source in the bibliography that it named in words before.

**Also changed, on the author's instruction to fix every review finding.** (1) Chapter 5 promised a band threshold autoregression "with a momentum variant", which was never built (D-062). The promise is deleted and the list of what was not fixed in advance now says that the momentum variant was dropped, so the band model alone is estimated. (2) The reasoning on short samples, the band and Weiner's mechanism, which Chapters 2, 3 and 5 argued at length, now sits in one place each, with the others pointing to it. The statement of what the thesis will not conclude stays in Chapter 1 and in Chapter 5, where the rules are fixed. The symbol for the threshold (lambda in Chapter 1, theta in Chapters 2 and 5, while Chapter 5 also uses lambda for the Johansen canonical correlations) is left for the author to decide, because it touches the wording of the pre-registered hypothesis H2b.

## D-082 — The threshold is theta, and the 19 October vintage is frozen (THS-75, 2026-11-14)

**What was decided.** (1) The threshold of the band of inaction is written theta throughout the thesis, and lambda is kept for the squared canonical correlations of the Johansen procedure. Chapter 1 wrote the threshold as lambda while Chapter 5 wrote the canonical correlations the same way, and Chapters 2 and 5 already wrote the threshold as theta. The hypothesis H2b now reads that the estimated threshold after the closure exceeds the one before it, in the symbol theta. Only the symbol changed: the test, the data, the direction of the hypothesis and the rule that a widening requires non-overlapping bootstrap intervals are those of the pre-registration, which wrote the threshold with lambda. The list of abbreviations and symbols in the front matter was changed to match. (2) The raw vintage of 19 October 2026, from which every result was built, was frozen with `src.ingest.freeze` into `data/frozen/raw-2026-10-19.zip`, and its SHA-256 hash is recorded in `data/log/MANIFEST.csv`. Appendix C now says that the archive exists and that its hash is recorded there.

**Why.** A symbol that means two things in one thesis misleads a reader of the hypotheses and of the Johansen equations. The earlier statement in Appendix C that the data were archived was removed in D-080 because only the 7 October archive existed, which is not the vintage the results came from.

**Cost.** The pre-registered text of H2b in the proposal still uses lambda, so the thesis and the proposal differ in notation. The archive is stored outside the repository and is not uploaded: the author has to keep it and its hash, and the repository alone cannot rebuild from it.

**Also checked.** The EIA article cited in Chapter 3 states what Chapter 3 says of it (a Brent-WTI futures spread peak of 25 dollars a barrel on 31 March 2026, with Brent rising more than WTI) and does not mention Dated Brent; see `docs/logs/errata.md` section 5.

## D-083 — The review reports of 5 November are applied against the current text (THS-66, 2026-11-14)

**What was decided.** The two adversarial reviews of 5 November (Chapters 3 to 5, and Chapter 6) were checked finding by finding against the text as it stands after the chapters were reworked, and every finding that still held was fixed. Of the 25 findings of the first, 3 were already fixed and 22 are applied or recorded; of the 16 of the second, all still held and are applied or recorded. A finding that had become worse, the claim that Brent does not adjust significantly in the short daily cells (it does in one of them), was corrected to what the regenerated table shows. The claims that the Brent and WTI series are continuous, that the standard errors of the cointegrating vectors can be omitted, and that the 20 April treatment is still open were corrected, and the Methodology now discloses the checks of the headline comparison that were added after it was estimated and the lag order that departs from the Schwarz criterion.

**What was not done.** The typed design constants for which no key exists (the lag range, the number of orders and delays, the Bai-Perron cap, the bandwidths, the trimming and the baseline lengths) stay typed. Publishing them as keys needs a change to three pipeline modules and a full run after the analysis freeze, and every value in the text is correct today. The sum of the weights of the cointegrating vector carries no standard error, and the text says so. The two sentences saying that the chapter does not judge the replication were removed rather than replaced by a statement of the Gate 2 verdict.

**Cost.** The thesis states some design constants as typed numbers, against the house rule that a computed number is a key. A reader cannot trace those to the code from the text alone.

## D-084 — The bibliography entries flagged for verification are checked against Crossref and IDEAS (THS-66, 2026-11-14)

**What was decided.** The verification report of 5 November, written without network access, was repeated on 14 November against the Crossref and IDEAS records, and the entries whose metadata those records confirmed lost their `VERIFY` note: eighteen of the twenty-one. Four changes follow. (1) The study replicated here is cited as the journal article, Journal of Banking and Finance 188, article 107714, July 2026, and no longer as the arXiv preprint; the thesis text says that its account follows the preprint, version 3, which was not compared with the article. (2) The authors of the study of the Shanghai contract and its hedging effectiveness are listed by IDEAS in the order Zhang, Di, Farnoosh, so the thesis writes Zhang et al. where it wrote Di et al. The keys that carry its published figures keep their names. (3) Weiner's reply stays dated 1993, as the paper's own page footer prints it, although Crossref dates the issue March 1994. (4) DOIs were added for Ederington (1979), Caporin et al. (2019) and the Dallas Federal Reserve working paper of Plante and Strickler, and the text now says that the figures quoted from Plante and Strickler and from Fattouh (2010) are those of the working papers that preceded the articles.

**What was not done.** Three entries keep their note: the working paper of Liao, Huang and Lin and the entry for Kejriwal and Perron are not cited in the thesis, and the Lütkepohl entry is cited only by the code, its section numbers not having been checked against the book. Chapter 3 states for each source known only from its abstract, its working paper or a citing paper that this is so. Fanelli et al., the Plante and Strickler article, Fattouh's article and Balke and Fomby's article were not read in their published versions.

**Cost.** The bibliography is only as checked as the records: Crossref and IDEAS are metadata, not the publishers' pages. A reader who follows Zhang et al. to the older notes of this project, which say Di et al., meets two names for one paper.

## D-085 — The analysis-freeze tag is placed on 14 November, not 8 November (THS-66, 2026-11-14)

**What was decided.** The tag `analysis-freeze` is placed on the merge of pull request 102 (commit 75c1249), the head of `main` on 14 November 2026. The freeze was planned for 8 November, but the risk chapter's stages (the VaR and expected shortfall stage, the coverage backtests, the rolling hedge ratio and the refiner's tail in T19 and T20) and the figure and table fixes of the polish week landed on 10 and 11 November, and the full run of 12 and 13 November that regenerated every table and figure was clean. After this commit nothing under `src`, `core_lib` or `reports/thesis/tables` changes: what follows is prose, the bibliography and the archive of the raw data.

**Why not 8 November.** A tag on 8 November would not contain the risk results that Chapter 7 reports, so it would not name the build whose numbers the thesis quotes.

**Cost.** The thesis states a freeze date of 8 November in its plan; the tag is six days later, and the retrospective has to say so. The tag marks where the analysis stopped, not that it stopped on the planned day.

## D-086 — The read-through fixes notation, the draft scaffolds are deleted and the abstract is written (THS-66, THS-67, THS-69, 2026-11-14)

**What was decided.** (1) A mechanical read-through of the final build (no placeholder, tracker key, American spelling, first person or unresolved key; every abbreviation expanded at its first use in prose) found four notation clashes, which are fixed. The spread of the threshold section of Chapter 5 is written s, as in Chapter 2 and the rest of Chapter 5, and no longer z, which is the test statistic. The coefficients of the lagged changes in the threshold equation are gamma and no longer alpha, which is the adjustment coefficient. The number of breaks in the break search is q, and no longer m, which is the delay of the threshold model; the sup-F test of no break against q breaks follows. Chapter 2 now links its phi to the rho of the later chapters (rho = phi minus one). Separately, ESPO is expanded where it is first used. The list of symbols gains gamma, phi, rho, c, h, m, q and s, gives p, r and z their second uses (a price, a return, the statistic of the shift in the mean), and loses H_0, which no chapter uses, and the abbreviation ANS, which no chapter uses either. (2) The scaffold blocks that only the draft build showed are deleted from Chapters 1, 3, 5, 6 and 7 and Appendix A, together with the placeholder figures of Chapters 1 and 3 (the map of the benchmarks and the timeline of the literature): they were never produced, and the thesis does not need them. A hidden note in Chapter 4 that asked for the two unexplained closures to be confirmed is deleted too; the item stays in the errata register and in the limitations, and the text says that price data cannot tell the two cases apart. The draft build and the final build now have the same number of pages; the acknowledgements are still a placeholder that only the draft build shows. (3) The abstract is written from the published keys, with the outcomes it states in words guarded by assertions.

**Cost.** The thesis has no figure of the strait and no timeline. Six entries of the bibliography (Hilpisch, Yang and Zhou 2024, Badge, Grazian and co-authors, López de Prado, Jansen) are no longer cited anywhere; they do not print. The appendix of roll dates has no narrative tying the flagged dates to the chronology, which the deleted note had promised; Chapter 6 and Appendix B report the check of the breaks against the roll dates.

## D-087 — The examiner read of Chapters 2 to 6 is applied where it can be verified (THS-67, 2026-11-14)

**What was decided.** Five independent readers read Chapters 2 to 6 as an examiner would, and raised about fifty points. Each was checked against the chapter, the keys and the tables, and a further check read the code and this log to establish what the methods do before the text describes them. What held and could be verified is applied, as prose only. Chapter 6 now says at the headline result that it depends on the specification (five of ten daily specifications reject) and on a lag order that the pre-registered Schwarz rule does not select, that the estimate after the closure is indistinguishable from zero (minus 0.001), and that the coefficient before it falls with a dummy on every roll day; it says that full rank is not cointegration, that the reliability condition on the band was added when the band after the closure was estimated (the pre-registered rule alone would give the claim at the headline delay on independent draws), that the replication holds for dollar prices and for rank one in four of six cells, and that the bootstrap at the block length set in advance leads, as D-043 decided, with independent resampling beside it. Chapter 5 describes what the code does: each window is estimated at its own Johansen vector and nothing fixes the sign of Shanghai's coefficient beyond Brent being one, so it pulls the gap back only where its weight is negative, which holds before the closure and not after it; the bootstrap of the comparison simulates each window from its own fitted model and reports a percentile interval of the difference; the restricted test conditions on the current change of the series tested; the simulation of a break near the closure keeps only the regimes dated more than 180 days before the closure; the bandwidths and sub-windows of the shift test; the fragmentation rule is read from the unit-root statistic of the slope outside the band, at the headline delay; the lag order of the threshold model is Akaike by the pre-registered design; the threshold inference treats the estimated spread as observed; an ambiguous verdict does not stop the analysis. Chapters 2 to 4 correct the contradiction on what a break search can see, the reading of Weiner and of Fattouh, the window after the closure as a mix of phases, the delivery months of the three legs, the Monday evidence, the split date and the claim of a match to the cent.

**What was not done, and why.** (1) Statements that need a source this project does not hold were not written: how the INE defines its settlement price, the reason a refiner would hedge with Brent or WTI and not with the Shanghai contract, the status of the two unexplained closures and of Brent's one more gap than WTI, why the UK holiday calendar is consulted, and the rule that ended SC1810 earlier than the exchange's later rule. They stay open and are listed here; only the two unexplained closures are also recorded in the errata and the limitations. (2) The treatment of an ambiguous unit-root verdict is formally undecided (errata, section 2); the text says what the code does. (3) No entry of this log weighs a rank-two headline, and none gives a reason for Schwarz as the companion of the Akaike lag order in the threshold stage, so the text says the Akaike choice is the pre-registered one and gives no further reason. (4) The Brent and WTI series are not rolled on the same schedule as SC; the text says the spreads contain the difference and does not correct it.

**Review of the pull request.** A review checked the new sentences against the code, the tables and this log. Corrected: the rank-two test of weak exogeneity is run only in the reconciliation's setting and not beside the headline; only the residual-based tests of the spread (Engle-Granger, Phillips-Ouliaris, Gregory-Hansen) allow for its estimation, while the break search and the closure shift treat it as observed; the announcement of the closure is dated 2 March by the chronology and not 28 February; the main contract does enter one check of the headline test; the unit-root counts are for logarithms over the full sample. Not changed: the bandwidths of the shift test (20 and 60 days, 4 and 12 weeks) are typed in Chapter 5 because they are constants of the code with no key, and the key of the headline bootstrap's draw count belongs to the reconciliation stage (the value is the same constant); neither is worth a new key after the freeze.

**Cost.** The chapters say more about their own weak points, in the places where the results are stated, and are longer. A reader of Chapter 5 learns that the headline compares coefficients of two different relations, and that the pre-war baseline is shaped by roll days and rests on full rank.

## D-088 — Appendix B is renamed Robustness Checks and Appendix C states what is typed (THS-71, 2026-11-14)

**What was decided.** A check of the three appendices found four wording defects, all fixed as prose. Appendix B was called "Robustness Sweep" and Chapter 1 said it gave the sweep, but D-080 chose to audit what exists and not to build one, so there is no sweep and no T21; it is now "Robustness Checks" and Chapter 1 names what it holds. Appendix C said that no quantity is transcribed by hand; the text types values published in cited work and the constants of the design that it states in words (the bandwidths of the shift test, the length of its baselines, the largest number of breaks), so the claim now covers what the thesis computes and names the two exceptions. A typed chapter number in Appendix C became a section reference. The stale source comment in Appendix B was rewritten.

**Not done.** Whether the repository is made public, how a reader obtains the data archive, the holder named in the licence and the placing of the `v1.0-complete` tag are the author's.

**Cost.** None beyond the wording. The label `app-robustness` is unchanged, so no reference moves.

## D-089 — The final proofread: five stale notebooks re-executed, the figures that lean on colour left as they are (THS-71, 2026-11-15)

**What was decided.** The final build (`draft = false`, 128 pages) was scanned as text and looked at in greyscale. The text scan found nothing to fix. The full test suite failed on five notebooks (01, 02, 03, 17, 18) whose provenance stamp was stale, because the manifest they read gained the archive row of 14 November (D-082); they were re-executed and committed with their outputs, and no number in them moved. In greyscale five figures lean on colour: the three series of Figures 4.1 to 4.3 are separated by colour alone, and the captions of Figures 6.1, 6.3, 6.4 and 7.2 name a colour. They are left as they are.

**Why.** A figure is written by a stage, so changing its line styles is a code change after the freeze and would need the stage rerun and every figure looked at again on the last day. The thesis is submitted as a PDF and reads correctly on a screen.

**Cost.** A greyscale print loses the distinction between the three series in three figures and the marked cells in four. `ruff check` reports six style findings in two notebooks and in working scripts that are not part of this repository; none is in the pipeline or its tests, and they are not fixed.

## D-090 — A full review of the project is run before the send, and its findings of sections 1 to 3 are applied (THS-71, 2026-11-15)

**What was decided.** On 15 November the author asked for a review of the whole project before the thesis is sent: the thesis against the code, the code against the pre-registered design, the methods and citations against the papers, every Jira issue against the repository, and one full pipeline run. The review produced 42 findings. The pipeline reproduced every key and figure, with last-bit differences in T10 and T23 only; no formula, constant or reported number was found wrong against the code, and no implementation contradicts a source that is held. The author chose to apply sections 1 to 3 of the report and the limitations missing from the thesis, to show every reading of the shift test, and to describe the Reinsel-Ahn factor as the code computes it.

**What changed.** Prose, one table and the bibliography; no stage, no number. (1) *Wrong as written, corrected:* Brent adjusts in neither daily cell of the short sample (Chapter 6); the risk returns drop roll days and do not adjust them (Chapter 4); keeping the roll rows removes the rise in WTI effectiveness, now said in Chapters 7 and 8; Artzner et al. (1999) is in the bibliography, checked against Crossref; "of the closure" in Appendix B; the splice sentence of Appendix A; the reason for deliveries more than a month out; the ceasefire of 8 April is cited to Mertzanis in Chapter 2, which now says that the reopening was conditional and that shipping stayed mostly halted (the words "partial reopening" remain elsewhere); the given names of Mark D. Williams and of Haofeng Liao and Xing Wang; three page pinpoints. (2) *The shift test:* the table of Chapter 6 now shows all sixteen readings of the headline cell that T26 holds (three baselines, two bandwidths, two sub-windows), and the text says that the simulated p-value is below 5 per cent at the shorter bandwidth against the last 250 rows (and the last 500 daily rows) and above it at the longer. Before, only the longer bandwidth was shown and the result was called borderline. (3) *Later additions:* Chapter 5 now lists the shift test and its supporting checks among the analyses added after the break searches had been read (D-054, D-056). (4) *The abstract and Chapter 1* say the headline numbers are daily; Chapter 1 gives the weekly result beside them, and the abstract and Chapter 2 say that the rank falls from full rank, which stationary series also give. (5) *Method descriptions:* which threshold statistics use which bootstrap; Fattouh's own model and delay rule; the two windows treated as independent; the rows the Reinsel-Ahn factor uses; which unit-root tests take the Schwarz lag; the 180-day rule in the reference of the shift test; the two noise scalings; the lag rules of the Gregory-Hansen test; a pointer to the 2022 validation; the percentile interval of the difference. (6) *Chapter 8* no longer says the rules name a wider band as what would count, dates the reliability condition as Chapter 6 does, and gives the block count beside the independent one. Also changed: Weiner's own conclusion and the mismatch of his text with his Table 2, the scope of the agreement claimed for Sauer, the working-paper form of Yang and Zhou, three sentences of Appendix C (the date a stage chose is printed and not stored, what the rebuild check covers, the timestamp in the listing), the two counts of weekly specifications, the range of the rolling hedge ratio, the reference price, and the order of the list of abbreviations. (7) *Limitations now in the thesis:* what the coverage tests cannot see, the kept-row reading of independence, the bound on the 99 per cent expected shortfall, and the unread terms of the FRED gold index (Appendix C).

**Not applied, and why.** The citation for the interval of a break date and the sentence on the consistency of a bootstrapped threshold are suspected only, and the papers are not held. The source for delivery at Cushing, the page range 124 to 125 of Rodriguez and Williams, and the author order of Zhang, Di and Farnoosh could not be confirmed here. The ambiguous first-difference row of Shanghai under the Akaike lag, and the limitation on the weekly range (which no chapter uses), are left. Section 4 of the report (assertions on unguarded statements, typed constants, the symbol list, stale comments and errata) and every Jira change are left for the author. The comparison of the pre-war band with Fattouh's bands, which the proposal promised, is not made.

**Cost.** The shift at the closure now reads as stronger than "borderline" at one of two bandwidths, which the earlier text did not show; the conclusion of Chapter 6 that the rise is not refuted and not established is unchanged. The manuscript is three pages longer.

## D-091 — Gate 4 is recorded as passed, six days late (THS-65, 2026-11-15)

**What was decided.** Gate 4 (full draft and analysis freeze, 8 November) had no verdict in the retrospective or in Jira. The author gave it on 15 November: passed, six days late. On 8 November the Background and Risk chapters were placeholders, T18 to T20 and F7 and F8 did not exist and the repository was not tagged; all four conditions were met on 14 November, when the `analysis-freeze` tag was placed (D-085). The retrospective carries the table.

**Why the fail rule was not applied.** The plan says a failed Gate 4 cuts the risk chapter to a section. The author had chosen the full risk chapter on 1 November (D-071) and kept that choice; the chapter was written between 9 and 12 November.

**Cost.** The polish week that the freeze was meant to protect was shared with writing, and the freeze came one day before the date set for the send. The criterion of the issue that the Introduction and the Conclusion be outlines is superseded: both were written in full (D-004).

## D-092 — Code and data availability: the repository public, the archive on request, the licence in the candidate's name (THS-71, 2026-11-15)

**What was decided.** The check of Appendix C (D-088) left three things to the author, who decided them on 15 November. (1) The repository is made public by the author before the thesis is sent, so that the address in Appendix C opens for a reader. (2) The frozen raw archive stays off the internet and Appendix C says it is available from the author on request; its hash is in the manifest, so a copy can be verified. (3) `LICENSE` names Nguyen Dong Truong Duc, the candidate on the title page, where it named another form of the author's name.

**Why the archive is not uploaded.** The files are the vendors' data (the exchange listing through akshare, Yahoo Finance, FRED), and no redistribution terms were checked. The validation archive is not offered at all, because FRED marks the gold index as needing approval (D-090).

**Cost.** A reader cannot rebuild the results without asking for the archive or downloading the series again, which gives a later vintage. Making the repository public shows the working record: the decision log and the errata.


## D-093 — Chapter 2 is expanded to explain every concept the thesis uses (THS-119, 2026-12-10)

**What was decided.** On 10 December the author asked that the Background chapter explain all the knowledge the project rests on, down to stationarity and cointegration, and chose among options: it explains every concept that the thesis actually uses, including basic statistical inference, and leaves out the knowledge-base topics the thesis does not use (Sharpe ratios, hidden Markov models, the Kalman filter, GARCH, SADF, CUSUM, fractional differencing, Granger causality). Basic inference is cited to Hamilton (1994). The scope rests on two working reports. A concept inventory counted terms and found 55 concepts used in Chapters 1 and 3 to 8 that Chapter 2 did not explain or explained only in part (first written as about 45, a miscount corrected in the review of PR #135), the most used being confidence intervals and the daily and weekly frequencies. A knowledge scan then read every chapter in full and lists 120 concepts, of which Chapter 2 must add 36 and expand 19 once section 2.4 is in. The work goes one section at a time, each sketched and approved before it is written, one pull request per section, with existing section labels kept.

**First section.** A new section 2.4, Estimates, Tests and Intervals (`sec-inference`): standard errors, covariance and least squares, tests, one-sided and two-sided alternatives, errors and power, the comparison of two independent estimates, confidence intervals, likelihood with the likelihood-ratio and Wald tests, serial correlation, heteroskedasticity and fat tails, Newey-West standard errors and the bootstrap. The explanations of the LR test (section 2.6), power and the bootstrap (section 2.10) moved into it, and those sections now point to it.

**Second section.** A new section, Prices, Returns and the Calendar (`sec-prices`), between the benchmarks and the inference section, so that the moments it defines are in place before section 2.5 uses them: log prices and log returns, the negative WTI settlement, mean, variance and annualised volatility, skewness, excess kurtosis and the Jarque-Bera test (Jarque and Bera, 1980), the reference calendar and the cost of carrying prices forward, settlements struck at different times of day, and daily against weekly sampling. It points forward twice, to the tests of section 2.5 for the Jarque-Bera statistic and to section 2.6 for prices that wander. A literature check of its uncited claims (`docs/research/2026-12-10/prices_section_literature_check.md`) added six references, and replaced the statement that weekly sampling has less power because it has a fifth as many observations: over the same span, the power of long-run tests depends mainly on the span (Shiller and Perron, 1985; Hakkio and Rush, 1991). The remaining gaps follow the order of the knowledge scan, one pull request per section; the author approved on 10 December a single defining sentence on GARCH in the hedging section, because Chapters 3 and 7 name the GARCH hedge ratio of Di et al. (2021), which narrows the exclusion of GARCH above to the model's use as a method.

**Third change.** Additions to sections 2.2 and 2.3, with no new section. Section 2.2 now defines the term structure, contango and backwardation (Hull, 2017), the difference between the main and the nearest contract, and the two ways of handling a roll, back-adjusting or dropping roll days. It also corrects a sentence that said the risk chapter uses returns "from which the roll gap has been removed": Chapter 7's headline arm drops every row on which either leg rolled, because the Brent and WTI gaps cannot be measured. Section 2.3 now explains what converting SC into dollars adds to its leg, why the system is estimated in both currencies, and the law of one price in its weak form (cointegration) and its strong form (equal weights, tested in dollars only), citing Protopapadakis and Stoll (1983). Both new references were checked against Crossref and Open Library; Hull is cited to the tenth edition, the one whose record could be confirmed.

**Fourth change.** Additions to section 2.5, the inference section. Its confidence-interval subsection now explains an interval for a quantity computed from an estimate, the half-life, as the interval of the estimate with both ends converted; the knowledge scan had called this the delta method, and section 6.8 called the interval "the delta-method one"; the code (`core_lib.vecm_tests.half_life_interval`) linearises nothing, since the adjustment rate is a weighted sum with an exact standard error at the estimated vector and the half-life interval converts its ends, so both are reworded. The earlier wording of this log and of `limitations.md`, "the delta-method interval of `rho` mapped through the half-life", is accurate and stays. The subsection on failing distributions now names Engle's (1982) ARCH test, size distortion and White's (1980) standard errors. Two new subsections cover Monte Carlo simulation, false-alarm rates and the ratio of detection to false-alarm rates, placebo tests, and percentile against studentised bootstrap intervals (Davison and Hinkley, 1997); then the sign test and exact binomial probability with their one- and two-sided readings and the dependence that overstates them, the reporting of every specification searched, and dummy variables with leave-one-out checks. ARCH is now expanded in Chapter 2, so Chapter 6 no longer expands it. The three references were checked against Crossref, with the end pages from Semantic Scholar.

**Fifth change.** Additions to section 2.6, the unit-root section. It now names the orders of integration I(0), I(1) and I(2) and why the changes are tested as well as the levels; explains how the four tests differ (lagged changes in ADF, the long-run variance correction in PP, the detrending of DF-GLS, the reversed null of KPSS) and why tests with opposite nulls are combined; sets out the choice of deterministic terms, with the baseline of a constant only and the trend version reported beside it, without giving a reason for the baseline, because neither this log nor the code records one; and explains the Zivot-Andrews test, with Perron (1989) for a single shift being mistaken for a unit root. Perron (1989) was checked against Crossref, with the end page from Semantic Scholar.

**Sixth change.** Additions to section 2.7, the cointegration section, which is split into three subsections: the existing text, Estimating the System, and Reading and Checking the Relation. The new text explains the error-correction model as a rearranged vector autoregression and why lag orders count lagged changes; how Johansen's method finds the rank through squared canonical correlations and the sequential trace test; the constant outside the relation, as the replicated study places it; the over-rejection of the trace test in short samples and the Reinsel-Ahn correction; the precision of the estimated vector (Stock, 1987) and why the standard errors of the adjustment coefficients treat it as known; the check of the characteristic roots; the half-life in the interval of the data; the residual-based tests of Engle and Granger and of Phillips and Ouliaris; dollar levels against logarithms; and why overlapping rolling windows are not independent. Stock (1987) was checked against Crossref, with the end page from Semantic Scholar. The static regression that builds the spread for the break searches stays in Chapter 5.

**Seventh change.** Additions to section 2.8, the structural-break section: what the Gregory-Hansen test does (its three kinds of shift, the ADF and Phillips (1987) Z_t statistics minimised over dates, and that its rejection is of no cointegration and not evidence of a break); how the Bai-Perron search divides the spread into regimes, with a minimum regime length and a maximum number of breaks; why the Schwarz criterion over-counts breaks in a persistent spread and the sup-F test is reported beside it; the interval around a break date (Bai, 1997); and how a found break is read against the chronology, the roll dates and the simulated false-alarm rate. The maximum number of breaks is a constant in the code with no published key, so the text says it is fixed in advance rather than typing it. Phillips (1987) was checked against Crossref, with the end page from Semantic Scholar.

**Eighth change.** Additions to section 2.9, the threshold section: how the threshold is found (least squares at each candidate on a grid between the 10th and 90th percentiles of the size of the earlier gap, the smallest sum of squared residuals chosen, every delay reported), and what weak identification means for it (an estimate at the edge of the grid chosen by the trimming, estimates that move with the delay, the currency and the treatment of one day, runaway simulated draws dropped and an interval marked not reliable, and no coverage guarantee for the percentile interval). The section's closing rule on non-overlapping intervals now also requires that neither interval be marked not reliable, as Chapter 5 states it, and is said once. The reliability condition is credited as a condition added when the band after the closure was estimated, as Chapters 1 and 6 say, and not as part of the pre-registered rule. No reference was added: the non-standard theory of a threshold estimate is described without a source, as Chapter 5 does.

**Ninth change.** Additions to section 2.10, the hedging and risk section: hedging effectiveness as the $R^2$ of the regression at the minimum-variance ratio, and negative for a ratio carried into a period where it adds variance; static and dynamic ratios, with one sentence defining GARCH (approved by the author on 10 December, because Chapters 3 and 7 name the GARCH ratio of Di et al. without explaining it), cited to Bollerslev (1986), checked against Crossref; VaR and ES by historical simulation, and why ES is reported beside VaR (coherence, Artzner et al. 1999); the word hit, conditional coverage, the exact binomial probability beside Kupiec's chi-squared approximation and the halving of a two-sided probability; and what a static forecast scored after the event tests. GARCH is now spelled out first in Chapter 2, so Chapter 3 uses the abbreviation alone. This narrows the exclusion list at the head of this entry: GARCH is left out beyond the one sentence that defines it. One reference was added, Bollerslev (1986); Artzner et al. (1999) was already in the bibliography.

**Closing review.** The expanded chapter was reviewed as a whole on 11 December by a constructive and an adversarial peer review and a check of coverage and mechanics. Every finding used was verified against Chapters 4 to 8 and the code first. The author decided: fix every verified error and small item and trim the repetition left by the nine section PRs, but do not move material out of section 2.5; remove repeated expansions of abbreviations in every chapter, captions included; leave the later chapters' "not slower" and "showed no fall" wording, which reports estimates with intervals, and say in section 2.11 that the rule against "no change" concerns a test that fails to reject; and research the INE night-session question before any text changes. The corrections are indexed in `errata.md` section 1 (11 December rows). The main ones: the sign reading of the adjustment coefficient of SC now carries its condition that SC's weight is negative; the lag rule is stated as the pre-registered rule from which the headline departs; disjoint intervals are stricter only when the intervals have their coverage; both kinds of bootstrap test are described; the threshold delay is fixed in advance; the KPSS sentence no longer claims to catch a root very close to one; the strong law of one price is tested on the estimated relation; and the VaR backtest is read without attributing it to the closure. Also: information criteria, chi-squared, autocorrelation and the F statistic are defined where first needed; the hedged-position variance that section 2.5 promised is written out in section 2.10; Brent's basket is described with WTI Midland, cited to the S&P Global press release of 2 May 2023; spurious regression is also cited to Granger and Newbold (1974), checked against Crossref; eponymous test names take an en dash.

**INE night session.** The adversarial review asked whether the first SC price after the split includes trades from before the war. It does: by INE's trading rules, its 2026 holiday notice and its crude oil manual, the trading day of 2 March 2026 began with the night session of Friday 27 February, about 12 hours before the operations of 28 February, and the settlement price the series uses averages over the whole trading day (`docs/research/2026-12-11/ine_trading_day_check.md`, which also lists what stayed unverified). The author decided to disclose it and not to re-estimate: the analysis froze on 8 November, and the difference concerns one daily observation. Sections 2.1 and 4.2 now say so, with the INE manual and holiday notice cited, and `limitations.md` carries it. The alternatives were a robustness run with 2 March dropped or the split moved to 3 March, which would be new analysis after the freeze.

**Why.** The 10 October review that created the chapter (D-030) found concepts used before they were explained; the chapter written then covered the methods in a paragraph or two each, and the later chapters still rely on inference that no chapter explains.

**Cost.** The chapter grows from about seven pages to about nineteen when finished, the first section adding four. Hamilton (1994) is not among the held texts, so it is cited without chapter or page pinpoints until a copy is checked. The analysis freeze is unaffected: no stage or number changes.

## D-094 — A whole-thesis review against the code, and the fixes it leads to (THS-123, 2026-12-12)

**What was decided.** On 12 December the author asked for the whole thesis to be checked again against its code, its purpose, how easy it is to follow and how humane its prose is. The thesis was checked part by part. No number in the thesis was found contradicted by the code. Twelve findings were rated high; once duplicates were merged there were nine, of which seven were confirmed against the code and two reduced to medium. The most important is that the evidence of a wider band after the closure is counted at delays where the test of linearity does not reject, so that no threshold is identified there, and that the thesis reports that test before the war and not after it. The author decided:
- fix every confirmed high finding and every medium finding that holds when checked against the text;
- correct the label of the closure announcement in the chronology, which now has a source, by editing that one row in `src/description/chronology.py` and rerunning that stage alone, so that no number or candidate date changes;
- fix the band claim first, in one change across the abstract and Chapters 1, 5, 6 and 8, then the rest chapter by chapter;
- state plainly when the refiner's tail was added: 11 November (D-078), after the planned freeze date of 8 November and before the freeze was tagged on 14 November (D-085).

**Why.** The band claim appears in five places and has to read the same in all of them. The counts restricted to delays where linearity is rejected are computed in Typst from the band tables the chapters already load, so no stage is rerun and no number is typed.

**Cost.** The thesis says less in favour of a wider band. The low findings (126, mostly long sentences and drifting terms) are applied only where they sit in a sentence that is being changed anyway.

### Errata (2026-12-14)

- Chapter 6, Reconciling the Adjustment Estimates, typed "Di et al." four times for the paper that
  `refs.bib` and Crossref (DOI 10.1016/j.energy.2021.120050) give as Zhang, Di and Farnoosh (2021),
  and that every `#cite` in the thesis renders as "Zhang et al. (2021)". A reader saw two names for one
  paper. The four are now `#cite(<di2021shanghai>, form: "prose")`. The bibliography key and the code's
  `di_` names keep the old label: renaming them would change fingerprinted sources and numbers keys
  after the freeze.

## D-095 — A readability pass over the prose (THS-123, 2026-12-14)

**What was decided.** The prose of every chapter, the appendices and the abstract was edited to be easier to read: long
sentences were split and lists hidden in sentences became bullet lists. No number, citation, formula, reference or
verdict was to change, and each edited passage was compared with the original for any shift in a claim's strength or scope.

**Cost.** Prose that had been reviewed was rewritten and had to be checked again. Some sentences stay long because a split
would separate a cited finding from its citation, or a value from the one it is compared with.

## D-096 — Fixes from a review of the PDF alone: errors and gaps, not density (THS-123, 2026-12-15)

**Decision.** The rendered `thesis.pdf` was reviewed on 14 and 15 December without the source at hand, and every finding
was then checked against the source. The author chose to fix the errors, the wrong labels and
pointers and the missing disclosures, and to leave the findings about dense prose. No estimate was rerun and no number changed.

**What changed beyond the errata.**
- Appendix A, section 7.1 and section 8.2 now say that some detected Brent and WTI roll dates are probably market moves
  (D-011 recorded it; the thesis did not).
- Table 6.14 prints the block intervals of T33 beside those from independent draws, so that its "Claim, blocks" column can be checked.
- Chapter 8 and section 6.10 set the two readings of reversion side by side: the re-estimated relation has an estimated
  half-life, and the pre-war relation applied after the closure is not shown to revert at the headline delay.
- Section 8.2 names the settlement times as a reason the daily panel may show Shanghai responding, and says that the band was not
  estimated on a spread with Shanghai's roll gaps taken out.
- Section 5.6 lists the refiner's tail among the later additions. The analysis freeze is defined where it is named.
- Chapter 7 says why Shanghai futures are not the hedge.

**What did not change, and why.**
- The role "Robustness only" of the spot series in Table 4.1 stays, because the data rules require that label. The caption
  now says the comparison was not made.
- The power of the headline test is still given in words. A figure would be a new computed quantity after the freeze, and it
  stays with the author (`errata.md`, section 3).
- The labels that overlap the date lines in Figure 6.2 stay, because moving them means redrawing the figure. The caption names the dates.
