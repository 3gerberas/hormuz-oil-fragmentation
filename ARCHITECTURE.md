# Architecture

What this repository is for, and why it is built the way it is.

Part I is the **design**: the question, the claims it makes, and the constraints
those claims put on any code that answers them. It is drawn from
`docs/plan/PROPOSAL.md` (the design), and it is the part that will not change.

Part II is the **machine**: what exists today, how a number gets from a vendor
to a published table, and the rules that keep it true.

This file covers the **data and the code**, and stops where the code stops —
at `reports/thesis/tables/`. The manuscript that reads from there
is the Typst source in `reports/thesis/`.

Read Part I before adding a module, and Part II before touching data.
Accurate as of 15 November 2026: the analysis is frozen, every
stage of the design is built except the two named in section 15, and a full run on 15 November reproduced
every published scalar and figure.

---

# Part I — The design

## 1. What the repository is for

One question: **did the effective closure of the Strait of Hormuz on 2 March
2026 fragment the world crude oil market?** The market is represented by three
exchange-settled futures series — Brent, WTI and Shanghai INE SC — and the test
is whether the long-run relationship linking them survived the shock
(`PROPOSAL.md` §2).

Three facts about the question shape everything downstream.

**The outcome is a parameter, not a profit** (§1). The answer is an adjustment
coefficient with a standard error, so the repository is a measurement
instrument. It has no backtest, no strategy and no performance metric, and
adding one would not be an extension but a different thesis.

**The design has one moving part** (§1, §11). The predecessor project built
about twenty pipeline stages in eight weeks and could verify almost none of
them. The response is a three-series system examined before and after a known
date, with each step checked before the next begins. That is why `src/` is plain
modules, grouped by phase, rather than a framework, and why a module is created
by the issue that needs it instead of stubbed in advance.

**The shock is dated in advance, and so are the decision rules** (§10). The
break date, the sample windows, the unit-root rule, the rank rule and the
headline test statistic were all written down before any post-break number was
computed. Pre-registration is the reason `config.py` is a single source of
constants and `docs/logs/decision_log.md` is a committed file: a rule that can
be edited after seeing the result is not a rule.

## 2. The claims, and what each one demands of the code

The four sub-questions are deliberately ranked by how formal the claim is
(`PROPOSAL.md` §2, §4.4). The ranking is architectural, because each rank
imposes a different obligation on the pipeline.

| # | Claim | Status | Pre-war reference | What it obliges the code to do |
|---|---|---|---|---|
| **Q2** | Has Shanghai's adjustment coefficient $\alpha_{SC}$ fallen towards zero? | **Formal, falsifiable** | FFR: $0.419$ (se $0.121$) | Estimate pre and post **separately** — a full-sample fit assumes the stability under test; carry a standard error on every estimate |
| **Q2b** | Did the no-arbitrage band widen, and is the spread a partial unit root inside it? | **Formal**, via bootstrap CIs | Fattouh: \$11.70–13.30/bbl for physical pairs | Report **every** delay $m$, lag and trimming searched, not the winner; a widening claim needs non-overlapping 90% CIs |
| **Q1** | Did the cointegrating rank fall? | **Descriptive only** | FFR: $r = 1$ | Label it descriptive in the output itself, and publish the Reinsel–Ahn-corrected statistic alongside the raw one |
| **Q3** | How much did cross-hedge basis risk rise for an Asian refiner? | Applied payoff | Zhang et al. (2021): HE $0.109$ Brent/Shengli vs $0.359$ SC/Shengli | Carry a **second return convention** — roll-gap-adjusted — in the same repository as the unadjusted levels |

Q1 is descriptive because Johansen asymptotics cannot be trusted on roughly 140
post-break daily observations; Liao & Wang (2026) report power of 0.252 at
$N = 200$ (§4.4). The code therefore cannot present rank and adjustment as two
results of equal standing, and `src` has to make that distinction visible rather
than leaving it to the prose.

## 3. Four constraints that fall out of the design

Each of these is a design decision from the plan, followed by the thing in the
repository that implements it.

**One fixed cutoff, one command.** The sample ends at `CUTOFF = 2026-09-30`
(§10.6). Changing that constant and rerunning must regenerate every table,
figure and inline number — so no date, seed or path may live anywhere but
`config.py`, and the rebuild must not need the network.

**Two correct answers to the same question.** Cointegration is a statement about
*levels*, so it needs unadjusted front-line series; hedge ratios and VaR are
statements about *returns*, so they need roll-gap-adjusted ones (§6.3). The same
raw files feed both conventions, and the roll table is what joins them. This is
one dataset with two legitimate readings, not a preference.

**The calendar is evidence, not plumbing.** Nulls are preserved and fills capped
at three days, because forward-filling manufactures zero returns, biases
volatility down and pushes ADF towards spurious non-stationarity — and the one
study whose $\alpha$ result is the outlier is also the one that forward-filled
across markets that trade on different days (§6.4). The missing-data audit is therefore a published
table, not a diagnostic print.

**Replication comes before extension.** Gate 2 reproduces a published result
with numeric pass conditions before any post-break estimate is computed
(§7 Stage A). The pipeline has to be able to build a *second*, deliberately
unfaithful-to-us panel — FFR's padded-weekday convention — so the
comparison is like for like, and so the unit-root stage can show that the panel
Gate 2 estimates on is integrated of order one, and the lag-order, rank and
error-correction tables can estimate on it, and the forward-filled arm of the
alpha reconciliation (D-033, D-034, D-035, D-036).

## 4. Design to artifact

```mermaid
flowchart LR
    subgraph claims["The claims, ranked"]
        direction TB
        Q2["<b>Q2</b> adjustment<br/>alpha-SC, pre vs post<br/><i>formal, falsifiable</i>"]
        Q2B["<b>Q2b</b> band of inaction<br/>lambda, pre vs post<br/><i>formal, bootstrap CIs</i>"]
        Q1["<b>Q1</b> rank<br/>r, pre vs post<br/><i>descriptive only</i>"]
        Q3["<b>Q3</b> basis risk<br/>HE, VaR coverage<br/><i>applied payoff</i>"]
    end

    subgraph stages["Methodology, PROPOSAL.md section 7"]
        direction TB
        G1["<b>Data preparation</b><br/>sources, contract identity, rolls,<br/>calendar, panels<br/><b>BUILT</b>"]
        A["<b>Stage A</b> pre-war baseline<br/>and FFR replication<br/>integration order and<br/>FFR replication built<br/>(T7 to T10, T22, T23)"]
        B["<b>Stage B</b> break detection<br/>plus the 2022 validation case<br/>Gregory-Hansen and Bai-Perron built<br/>(T11, T12, T24), compared with the chronology and rolls (T25, F4),<br/>the shift at the closure and its checks (T26 to T29), 2022 validation built (T13, T30)"]
        C["<b>Stage C</b> post-break structure<br/>split-sample VECM, headline test,<br/>rolling estimate and its review built<br/>(T14 to T16, T31, T34, T35, F5)"]
        D["<b>Stage D</b> threshold cointegration<br/>band-TAR built, pre-war and post-break<br/>(T17, T32, T33, F6); M-TAR not built"]
        E["<b>Stage E</b> risk application<br/>hedge, VaR/ES, backtests<br/>hedge ratios, VaR/ES and backtests built<br/>(T18, T19, T20, F7, F8)"]
        G1 --> A --> B --> C --> D --> E
    end

    C ==> Q2
    D ==> Q2B
    C --> Q1
    E ==> Q3

    OUT["<b>Generated artifacts</b><br/>T1-T20 tables, F1-F8 figures (T21 was not built),<br/>plus T22 to T35 and F9, and numbers.json scalars<br/><br/>34 tables and 2065 scalars exist today"]
    stages --> OUT
```

The thick arrows carry the formal claims. The artifact list in the project plan is
fixed in advance, so a table takes its number from that list; the fourteen tables built
beyond it, T22 to T35, and the figure F9 continue the numbering after its last entries. The diagram stops at the generated artifacts:
what consumes them is the manuscript, and that is not part of this
architecture.

## 5. Stage to module

The module map in §9 is not a guess about future structure.
It is the methodology, one module per stage.

| Methodology stage | `src/` module | `core_lib/` support | Artifacts | State |
|---|---|---|---|---|
| Data preparation | `data` `missing` `sc_series` `rolls` `currency` `panels` | `jumps` | T1 T2 T3, 6 parquets | **built** |
| Descriptives | `descriptives` `style` | — | T4, F1 F2 F3, 19 of the 2065 scalars | **built** |
| Chronology | `chronology` | — | T5 | **built** |
| A · integration order | `unitroot` | `integration` | T6 | **built** |
| A · lag order and rank | `johansen` | `cointegration` | T7 T8 | **built** |
| A · VECM and adjustment | `vecm` | `cointegration` | T9 | **built** |
| A · alpha reconciliation | `reconcile` `alpha_checks` | `cointegration` | T10, T23, F9 | **built** |
| A · pre-war window | `prewar` | `cointegration` | T22 | **built** |
| B · break detection | `breaks` `break_compare` `closure` `closure_checks` `validation_2022` | `gregory_hansen` `bai_perron` `mean_shift` `integration` `cointegration` | T11 T12 T24 T25 T26 T27 T28 T29 T13 T30, F4 | T11, T12, T13, T24, T25, T26, T27, T28, T29 and T30 and F4 **built** |
| C · post-break structure | `split_sample` `lop` `headline` `rolling` | `cointegration` `vecm_tests` `bootstrap` | T14 T15 T16 T31 T34, F5 | T14, T15, T16 and T31 **built**, T14, T15 and T31 also in CNY; T34 and F5, the rolling estimate of Shanghai's adjustment, **built** |
| D · threshold | `tar` `post_break` | `threshold` | T17 T32 T33, F6 | **built** for the pre-war window and the post-break daily window; no post-break figure; the momentum variant (M-TAR) of the design was not built, and the thesis says so |
| Review of the headline test (D-003, D-072) | `review` `arms` `roll_days` | `vecm_tests` | T35 | **built**: residual tests by order, roll-day arms with a placebo, main contract, displaced splits, White errors |
| E · risk application | `hedge` `returns` `var` `backtest` (in `risk`) | `hedging` `coverage` `bootstrap` | T18 T19 T20, F7 F8 | `hedge` and `hedging` **built** (D-073), T18 and F7 generated; `var` **built** (D-075), T19 generated; `backtest` **built** (D-077), T20 and F8 generated, both tails in T19 and T20 (D-078) |
| Sensitivity sweeps (PROPOSAL §10.4) | `sweeps` (in `robustness`) | — | T21 | **not built** (D-080): the sweep was replaced by an audit of what the existing results already vary, reported in Appendix B of the thesis |


Reading the table the other way round is the useful direction: a module that
does not appear in it has no stage to justify it, and that is the check to run
before creating one.

---

# Part II — The machine

## 6. The whole pipeline in one sentence

Vendors are read **once** into a dated, hash-recorded raw snapshot; every
published number is then regenerated from that snapshot by one offline command,
and is written out under a key rather than typed anywhere.

Three properties follow, and each is load-bearing:

- **Reproducible.** `uv run -m src.run_all` rebuilds every table, panel and
  inline scalar from `data/raw/` with no network access.
- **Provenanced.** Every raw file has a sha256 in `data/log/MANIFEST.csv`, so a
  published figure can be traced to the bytes it came from.
- **No typed numbers.** Tables leave as CSV and scalars as `numbers.json`
  entries, so a number cannot be published without a stage having computed it.

## 7. Data flow

```mermaid
flowchart TD
    subgraph vendors["Vendors (network)"]
        YF["yfinance<br/>BZ=F, CL=F"]
        AK["akshare<br/>SC0, SC_ALL"]
        FRED["FRED CSV<br/>DCOILBRENTEU, DCOILWTICO, DEXCHUS"]
    end

    DL["<b>src.ingest.download</b><br/>the only networked command"]
    YF --> DL
    AK --> DL
    FRED --> DL

    RAW[("data/raw/&lt;date&gt;/<br/>7 files per vintage<br/>never edited by hand")]
    MAN[("data/log/MANIFEST.csv<br/>sha256 per file<br/>THE ONE COMMITTED DATA FILE")]
    DL --> RAW
    DL --> MAN

    FRZ["<b>src.ingest.freeze</b><br/>reproducible zip + hash<br/>never uploads"]
    RAW --> FRZ
    FRZ --> FROZEN[("data/frozen/raw-&lt;date&gt;.zip<br/>stored outside git")]
    FRZ -.records hash.-> MAN

    SNAP{{"<b>src.ingest.snapshot</b><br/>resolve ONE vintage<br/>carrying every series a stage needs"}}
    RAW --> SNAP
    MAN --> SNAP

    subgraph runall["src.run_all — 29 stages, offline"]
        direction TB
        S1["data<br/>sources inventory"]
        S2["missing<br/>gap audit"]
        S3["sc_series<br/>SC front-line series"]
        S4["rolls<br/>contract switches"]
        S5["currency<br/>CNY and USD"]
        S6["panels<br/>4 aligned panels"]
        S7["descriptives<br/>T4 and F1-F3"]
        S8["chronology<br/>T5"]
        S9["unitroot<br/>T6"]
        S10["johansen<br/>T7 and T8"]
        S11["vecm<br/>T9"]
        S12["reconcile<br/>T10"]
        S13["alpha_checks<br/>T23 and F9"]
        S14["prewar<br/>T22"]
        S15["split_sample<br/>T14"]
        S16["lop<br/>T16"]
        S17["headline<br/>T15 and T31"]
        S18["rolling<br/>T34 and F5"]
        S19["breaks<br/>T11, T12, T24"]
        S20["break_compare<br/>T25 and F4"]
        S21["closure<br/>T26 and T27"]
        S22["closure_checks<br/>T28 and T29"]
        S23["validation_2022<br/>T13 and T30"]
        S24["tar<br/>T17 and F6"]
        S25["post_break<br/>T32 and T33"]
        S26["review<br/>T35"]
        S27["hedge<br/>T18 and F7"]
        S28["var<br/>T19"]
        S29["backtest<br/>T20 and F8"]
        S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9 --> S10 --> S11 --> S12 --> S13 --> S14 --> S15 --> S16 --> S17 --> S18 --> S19 --> S20 --> S21 --> S22 --> S23 --> S24 --> S25 --> S26 --> S27 --> S28 --> S29
    end
    SNAP --> runall

    OUT["<b>src.common.outputs</b><br/>the ONLY writer of<br/>tables, figures, numbers.json"]
    runall --> OUT
    runall --> PROC[("data/processed/<br/>6 parquet files")]

    OUT --> TBL[("reports/thesis/tables/<br/>T01-T20, T22-T35, F01-F08, F09<br/>numbers.json — 2065 keys")]

    GUARD{"every num key<br/>in the prose resolves?"}
    OUT --> GUARD
    GUARD -->|no| FAIL["exit non-zero"]
    GUARD -->|yes| OK["all stages complete"]

    CORE["core_lib/<br/>generic methods"] -.imported by.-> runall
    CFG["config.py<br/>every date, seed, path"] -.-> DL
    CFG -.-> runall
    CFG -.-> FRZ
```

The dotted edges matter: `config.py` is the single source of every constant, and
`core_lib` is imported by `src` but never the reverse.

## 8. Three entry points

| Command | Network | Writes | Why it is separate |
|---|---|---|---|
| `uv run -m src.ingest.download` | **yes** | `data/raw/<date>/`, manifest rows | Vendor histories get revised, so folding this into a rebuild would make output depend on the day it ran |
| `uv run -m src.run_all` | no | `data/processed/`, `reports/thesis/tables/` | The reproducibility guarantee. Must work from an archived vintage years later |
| `uv run -m src.ingest.freeze` | no | `data/frozen/`, one manifest row | Archival, not derivable: it appends to a committed file, so a rebuild must not repeat it |

`--sc-contracts` on `download` additionally pulls the full per-contract INE
listing (`SC_ALL`), which is one request per trading day and therefore opt-in.
Omitting it on a re-pull produces a vintage without `SC_ALL`, and `snapshot` will
then ignore that whole vintage — fresher FX included — for every stage that
needs the SC leg.

## 9. Layers

```mermaid
flowchart LR
    CL["<b>core_lib/</b><br/>bai_perron.py, cointegration.py, gregory_hansen.py, integration.py, mean_shift.py, threshold.py, vecm_tests.py, hedging.py, coverage.py, jumps.py, 10 of 11<br/><br/>pure functions, NumPy in/out<br/>never imports src or config"]
    SRC["<b>src/</b><br/>46 modules<br/><br/>knows Brent, SC,<br/>roll dates, paths"]
    CFG["<b>config.py</b>"]
    OUT[("<b>reports/thesis/tables/</b><br/>CSV + numbers.json<br/><br/>the handover point")]

    CL --> SRC --> OUT
    CFG --> SRC
```

**`core_lib/`** holds methods that would work unchanged on any time series —
rainfall as readily as crude. Pure: no file I/O, no globals, no `config`. Each
function cites the paper it implements and is tested against a *planted* answer,
so the test proves the method rather than pinning today's output. Today:
`jumps.py` (`modified_z_scores`, `detect_jump_near`), `integration.py`
(`unit_root_tests`, `verdict`), `cointegration.py` (`select_lag`,
`var_roots`, `johansen_trace`, `rank_from_trace`, `reinsel_ahn_factor`,
`vecm_rank_one`, `lr_weak_exogeneity`, `bootstrap_lr_weak_exogeneity`, `impulse_dummies`),
`gregory_hansen.py` (`gregory_hansen`, `CRITICAL_VALUES`), `bai_perron.py`
(`partitions`, `bic`, `residuals`, `long_run_variance`, `sup_f`, `sup_f_critical_values`,
`break_date_halfwidth`, `break_date_intervals`), `mean_shift.py` (`newey_west_variance`,
`shift_at`, `fit_ar`, `simulate_ar`, `replicate`, `summarise`) and `threshold.py` (`search`,
`statistics`, `null_statistics`, `p_value`, `decomposition`, `lam_draw`, `interval`, `select_lag`, `unrestricted`) and `vecm_tests.py` (`reduced_rank_beta`, `ecm_given_beta`, `half_life`, `half_life_interval`, `lr_beta_restriction`, `simulate_ecm`, `bootstrap_alpha_z`) and `hedging.py` (`hedge_regression`, `effectiveness`, `bootstrap_hedge`) and `coverage.py` (`value_at_risk`, `expected_shortfall`, `bootstrap_risk`, `exceedances`, `kupiec`, `independence`, `conditional_coverage`). The other one is listed in §5, each created by the issue that needs it.

A module here must not share a name with one in `src/`. It was
`core_lib/rolls.py` until 2026-10-06 while `src/ingest/rolls.py` imported from it —
two files with one name, one depending on the other.

**`src/`** is the thesis pipeline: anything that knows about a benchmark, a
contract rule, the cutoff or a file path. Eight sub-packages, one level deep, in
the order of the data flow: `common`, `ingest`, `description`, `cointegration`,
`breaks`, `tar`, `robustness` and `risk`. A package imports only from its own and the ones
the module map below lists for it, and a test pins that. Put a module where its imports say it
belongs, not where its topic does.

**The module map.** Every module, by package, with what each package may import.
`tests/test_repo.py` checks that every module that exists is listed here, and that the last
column agrees with the layering it enforces. The `core_lib/` row also lists `bootstrap`, the
one planned module that was not written (§15).

| Package | Modules | May import |
|---|---|---|
| `core_lib/` | `jumps` `integration` `cointegration` `gregory_hansen` `bai_perron` `mean_shift` `threshold` `vecm_tests` `hedging` `coverage` `bootstrap` | nothing in src, and not config |
| `src/` | `run_all` | every package, since it dispatches the stages |
| `src/common/` | `outputs` `style` `provenance` `spread` `parallel` | none |
| `src/ingest/` | `download` `freeze` `snapshot` `data` `missing` `sc_series` `rolls` `currency` `panels` | `common` |
| `src/description/` | `descriptives` `chronology` `unitroot` | `common` |
| `src/cointegration/` | `johansen` `vecm` `reconcile` `prewar` `split_sample` `lop` `headline` `rolling` `alpha_rows` `alpha_arms` `alpha_inference` `alpha_checks` | `common` |
| `src/breaks/` | `breaks` `break_compare` `closure` `closure_checks` `validation_2022` | `common` `ingest` `description` `cointegration` |
| `src/tar/` | `tar` `inference` `figure` `post_break` | `common` `cointegration` |
| `src/robustness/` | `review` `arms` `roll_days` | `common` `ingest` `cointegration` `breaks` |
| `src/risk/` | `hedge` `returns` `var` `backtest` | `common` `cointegration` |

Within the packages, three kinds of module:

| Kind | Modules |
|---|---|
| Stage — rebuilds an output from `data/raw/` | `data` `missing` `sc_series` `rolls` `currency` `panels` `descriptives` `chronology` `unitroot` `johansen` `vecm` `reconcile` `alpha_checks` `prewar` `split_sample` `lop` `headline` `rolling` `breaks` `break_compare` `closure` `closure_checks` `validation_2022` `tar` `post_break` `review` `hedge` `var` `backtest` |
| Command — must not run on every rebuild | `download` `freeze` |
| Shared — owns no output | `outputs` `snapshot` `style` `alpha_rows` `alpha_arms` `alpha_inference` `spread` `provenance` `parallel` `arms` `roll_days` `inference` `figure` `returns` |

**`chronology` is the one stage whose input is not the archive.** Its rows are curated in the
module and checked against `refs.bib` by a test, and it reads `panel_daily` only to date three
price landmarks. It is registered anyway, because the alternative is a hand-maintained CSV in
`reports/thesis/tables/`, a generated-only directory, and a table nothing regenerates cannot be
checked against its sources.

**`reports/thesis/tables/`** is where the code stops. Everything downstream of
it — the Typst manuscript — only reads. The one rule the architecture imposes across that boundary
is invariant 6: nothing downstream may compute or retype a number.

## 10. The 29 stages

Order is the data flow and exists for a legible log, not for correctness, with
twenty-three exceptions: `descriptives`, `chronology`, `unitroot`, `johansen`, `vecm`,
`reconcile`, `alpha_checks`, `prewar`, `split_sample`, `lop`, `headline`, `rolling`, `breaks`, `break_compare`, `closure`, `closure_checks`, `validation_2022`, `tar`, `post_break`, `review`, `hedge`, `var` and `backtest` read the panels `panels` writes, so they must follow it. Every other stage resolves its own
snapshot and reads `data/raw/` directly and consumes no other's output file.

| Stage | Reads | Writes | Keys |
|---|---|---|---|
| `data` | all 7 raw series | **T1** data sources | 4 |
| `missing` | `SC_ALL`, `BZ=F`, `CL=F` + `holidays` | **T3** missing data | 11 |
| `sc_series` | `SC_ALL` | no table of its own | 13 |
| `rolls` | `BZ=F`, `CL=F`, `SC_ALL` | **T2** roll dates | 9 |
| `currency` | `SC_ALL`, `DEXCHUS` | `sc_cny.parquet`, `sc_usd.parquet` | 5 |
| `panels` | `SC_ALL`, `DEXCHUS`, `BZ=F`, `CL=F` | 4 panel parquets | 9 |
| `descriptives` | `panel_daily`, `panel_weekly` | **T4** descriptives · **F1** levels · **F2** spreads · **F3** volatility | 19 |
| `chronology` | curated events + `panel_daily` | **T5** event chronology | 11 |
| `unitroot` | `panel_daily`, `panel_weekly`, `panel_ffr_weekly` | **T6** unit roots | 25 |
| `johansen` | `panel_ffr_weekly` | **T7** lag selection · **T8** Johansen trace | 36 |
| `vecm` | `panel_ffr_weekly` | **T9** VECM replication | 46 |
| `reconcile` | `panel_daily`, `panel_weekly`, `panel_ffr_daily`, `panel_ffr_weekly` | **T10** alpha reconciliation | 40 |
| `alpha_checks` | the four panels and T10 | **T23** (rank two, leave one out, dummy, logs, yuan, order three, residuals, bootstrap) · **F9** forest plot | 36 |
| `prewar` | `panel_daily`, `panel_weekly` | **T22** (the pre-war window) | 20 |
| `split_sample` | `panel_daily`, `panel_weekly` | **T14** (the Johansen test on the pre-war and the post-break windows, estimated apart, in USD and in CNY) | 48 |
| `lop` | `panel_daily`, `panel_weekly` | **T16** (the law-of-one-price test, beta = (1, -1), on each pair; USD only, because the restriction is scale-dependent) | 32 |
| `headline` | `panel_daily`, `panel_weekly` | **T15** (the error-correction model before and after the closure, with half-lives) · **T31** (the headline test of Shanghai's adjustment, the common-beta arm and the bootstrap checks), each in USD and in CNY | 140 |
| `rolling` | `panel_daily`, `panel_weekly` | **T34** the adjustment of Shanghai crude through time: the headline model on a window as long as the sample after the closure, laid back from the last day at half a window, with the vector re-estimated and held at its pre-war value, and the studentised 90 per cent bootstrap bands from blocks and independent draws · **F5** the rolling estimate with both arms and both bands | 29 |
| `breaks` | `panel_daily`, `panel_weekly` | **T11** Gregory-Hansen on the full sample · **T12** Bai-Perron breaks with 90 per cent intervals · **T24** their BIC and sup-F sequence, with critical values that allow for a persistent spread in the headline cells | 127 |
| `break_compare` | `panel_daily`, `panel_weekly`, T2, T11 and T12, and the candidate dates of T5 | **T25** each detected break against the chronology and the roll table · **F4** the spread with the breaks | 17 |
| `closure` | `panel_daily`, `panel_weekly`, T12 and the candidate dates of T5 | **T26** the shift in the spread at 2 March 2026 tested at its known date · **T27** how often the break search puts a break near it by chance (for both, a reference simulated for each reading and a placebo; the variance ratio with its interval) | 113 |
| `closure_checks` | `panel_daily`, `panel_weekly` and T2 | **T28** whether the pre-war spread is stationary (Engle-Granger, Phillips-Ouliaris) · **T29** the shift and the nearest break with the SC roll gaps taken out | 49 |
| `validation_2022` | `panel_daily`, `panel_weekly`, T11 and T12, and three validation files of `data/raw` | **T13** where the break searches put a break relative to 24 February 2022, and how often they do when nothing moved there · **T30** Liao and Wang's pre-invasion baseline reproduced on FRED, with every specification tried | 85 |
| `tar` | `panel_daily`, `panel_weekly` | **T17** the pre-war band threshold model: every cell and every delay, and on the headline cells and the three daily sensitivity cells (the day dropped, and Shanghai in yuan) the Caner-Hansen bootstrap and the interval for the threshold · **F6** the spread with the band at every delay, and the threshold against the delay (headline cells only) | 139 |
| `post_break` | `panel_daily`, `panel_weekly` and T17 | **T32** the band threshold model of the post-break daily spread, in dollars and in yuan, the pre-war relation out of sample, centred at zero and re-centred on its mean, with the bootstrap and the interval on the headline arm · **T33** the thresholds before and after the closure at every delay and in each currency, their intervals, whether they overlap and whether the band widened | 106 |
| `review` | `panel_daily`, `panel_weekly`, T2 and `sc_main.csv` of `data/raw` | **T35** the five checks of the adversarial review of the headline test: residual tests by order, roll-day dummies with a placebo, the main contract in place of the nearest, displaced splits, White errors | 79 |
| `hedge` | `panel_daily` and T2 | **T18** the minimum-variance hedge ratio of Shanghai in dollars on Brent and on WTI futures and the hedge effectiveness, before and after the closure, with roll days of either leg dropped and unadjusted, the effectiveness after the closure of the pre-war ratio and the fall in effectiveness, each with a stationary-bootstrap interval, and the rolling ratio over a window as long as the sample after the closure and over 52 weeks · **F7** the rolling ratio of each kind with its band | 134 |
| `var` | `panel_daily` and T2 | **T19** the value at risk and expected shortfall of Shanghai crude in dollars, unhedged and hedged with Brent or with WTI futures at the pre-war ratio, at 95 and 99 per cent, before and after the closure, on both tails (the loss of a holder of barrels, a price fall, and of a refiner, a price rise; D-078), in returns and in dollars per barrel, with roll days of either leg dropped and unadjusted, each with a stationary-bootstrap standard error and interval | 388 |
| `backtest` | `panel_daily` and T2 | **T20** the pre-war value at risk of each position as the forecast of the post-break returns: the hits against it, Kupiec's, Christoffersen's and the conditional-coverage tests, the exact one-sided binomial test, and the extra expected shortfall after the closure in dollars per barrel with a stationary-bootstrap interval, at 95 and 99 per cent, on both tails (D-078), roll days dropped and unadjusted · **F8** the post-break returns against the pre-war VaR of each tail | 295 |

The key counts are measured by running each stage alone against an empty
`numbers.json`; they sum to the 2065 keys a full run produces.

`panels` calls `currency.build` internally, so the two SC parquets are written
twice in a full run. The `currency` stage is still required, because it alone
publishes the FX coverage keys.

**Why `sc_series` exists at all.** `akshare`'s `SC0` is the *main* (most active)
contract, not the nearest. Design constraint 2 of §3 needs unadjusted front-line
levels, so the SC leg is rebuilt from the full per-contract listing: the listed
contract with the earliest delivery month strictly after the current one, taken
on each trading day. `SC0` is kept only as the evidence for that finding.

**The four panels.** `panel_daily` (2,068 rows) and `panel_weekly` (404) are
ours, on the Shanghai calendar with nulls preserved and fills capped and
flagged. `panel_ffr_daily` (1,373) and `panel_ffr_weekly` (273) pad weekdays
instead, reproducing the convention of the study being replicated; they exist
for Gate 2 only, apart from the replication-window rows of T6 (D-033) and the lag-order and
rank tables T7 and T8 (D-034) and the error-correction table T9 (D-035), and are
labelled as such wherever they appear. The alpha reconciliation T10 (D-036) reads
all four panels, ours and theirs, as the arms of one comparison, each row naming its
arm.

## 11. The vintage model

A **vintage** is one `data/raw/<date>/` folder: the unit of reproducibility.
`src.ingest.snapshot` resolves the newest date carrying *every* series a stage needs and
reports which fresher files it therefore ignored.

This is not defensive plumbing. The six ordinary series refresh in under a
minute while the SC archive costs about 35 minutes and is opt-in, so resolving
each series independently made *mixing two vintages in one table* the default
outcome rather than an edge case.

Two consequences worth knowing before touching data:

- `snapshot` **trusts the manifest and never checks the files exist.** Deleting a
  vintage folder without removing its manifest rows makes every stage resolve to
  a folder that is gone.
- `download` keys each vintage on the **UTC** date and skips a series already
  present for it. In a UTC+7 timezone, a re-pull between midnight and 07:00 local
  is *skipped rather than attempted*.

## 12. The outputs contract

`src.common.outputs` is the only writer of `reports/thesis/tables/T##_*.csv`,
`figures/F##_*.svg` and `numbers.json`. No stage calls `write_csv` itself. Table
numbers come from the project plan; a table or figure the plan does not list takes the next
number after its last (T22 to T35, F9).

**`update_numbers` merges rather than rewrites**, so a single stage can be rerun
without blanking the others' keys. The corollary: a key a stage *stops* writing
lingers forever, and deleting `numbers.json` then running `run_all` in full is
the only cleanup.

**The guard.** A full run ends by extracting every `#num("key")`, `#cnt("key")`
and `#longdate("key")` from the `.typ` sources and checking it exists, exiting
non-zero otherwise. It exists because `template.typ`'s `#num` and `#longdate`
render an absent key as a red `?key` *inside the PDF* while the Typst build
still succeeds (`#cnt` has no default, so an absent key fails the build) — so an incomplete rebuild used to produce
a document that looked finished. The expectation is read from the manuscript by
regex rather than kept as a second list, so it cannot drift from the prose.

## 13. Where state lives

| | Committed | Local only | Outside the repo |
|---|---|---|---|
| Code, tests, config | yes | | |
| Generated tables and `numbers.json` | yes | | |
| Paper summaries, plan, logs, research | yes | | |
| **Raw, interim, processed, frozen data** | | yes | frozen zip, by hand |
| `data/log/MANIFEST.csv` | **yes** | | |
| Copyrighted PDFs and textbook chapters | | yes | |

The copyright boundary is enforced by `.gitignore`, which means **a folder move
must update `.gitignore` in the same commit, before `git add`** — a pattern
naming an old path stops matching silently.

## 14. Invariants

Breaking one of these does not raise an error; it produces a wrong number that
looks right.

1. **`config.py` holds every constant.** Changing `CUTOFF` and rerunning
   `run_all` must regenerate everything. No date, seed or path elsewhere.
2. **Futures, not spot**, for all three system variables. The FRED spot series
   are robustness-only and labelled as such wherever they appear.
3. **Align to the Shanghai calendar, preserve nulls, forward-fill at most
   `FILL_CAP` days.** Never fill across calendars. Every carried value is
   flagged in its own column.
4. **Unadjusted front-line levels** for cointegration, VECM and threshold tests;
   roll-gap-**adjusted returns** for hedge ratios and risk measures.
5. **Never edit `data/raw/` by hand.** A hand-edited file makes its sha256 a lie.
6. **No number typed into a `.typ` file.** Published values from a cited paper
   are the one exception and carry the citation.
7. **Every reported number has a standard error, CI or critical value.** A bare
   proportion carrying a "therefore" has none.

Rules 1–4 are pre-registered: they restate `PROPOSAL.md` §6 and §10.

## 15. What does not exist yet

**As of 15 November 2026 the pipeline is complete and frozen.** Three things in the design or in the module lists were never built, each by a recorded decision and none pending: the sensitivity-sweep module and its table T21 (D-080); the momentum variant of the threshold model, which Stage D of the design names beside the band model; and `core_lib/bootstrap.py`, the one listed module that was not written, because each bootstrap ended up beside the method it serves (`cointegration.py`, `vecm_tests.py`, `threshold.py`, `hedging.py`, `coverage.py`, `mean_shift.py`) on top of `arch`'s stationary bootstrap. The rest of this section records where each output lives.

`risk` holds the code of T18, T19, T20, F7 and F8 (the hedge ratios, the value at risk, its coverage backtests, and the refiner's tail in both), `robustness` holds T35 (the review of the headline test), `tar` holds T17 (the pre-war threshold), `post_break` T32 and T33 (the post-break threshold and its comparison with the pre-war band), and `breaks` holds T11, T12 and T24 (the Gregory-Hansen test and Bai-Perron) `break_compare` T25 and F4 `closure` T26 and T27 (the audit follow-up of the Bai-Perron work, D-054) `closure_checks` T28 and T29 (the review of the break-detection prose, D-056) and `validation_2022` T13 and T30 (D-059), and `rolling` T34 and F5; `core_lib/`
holds 10 of its 11 files (`mean_shift.py` landed with the audit follow-up). Table T21 was not built. `src/common/style.py` and `src/description/descriptives.py` landed together,
which is why `reports/thesis/figures/` is no longer empty.

Of the 2065 published scalars, every one comes from data preparation, the
descriptive stage, the chronology, the unit-root counts, the lag-order, rank
and error-correction estimates of the replication window and the reconciliation
of its adjustment coefficients across frequency, sample and calendar, which
estimates on the thesis's own panels as well as the replication pair, with three
checks on it, the same model on the pre-war window, the Johansen test on the pre-war
and the post-break windows estimated apart, the error-correction model on both with the headline test and the law of one price on each pair, the Gregory-Hansen test on the
full sample, Bai and Perron's breaks in the pre-war spread (with critical values that
allow for a persistent spread in the headline cells), the comparison of those breaks
with the chronology and the roll table, the shift in the spread's mean at the closure
with its simulated reference, its placebo and the calibration of the break search, and
the two checks on the premises of that analysis, the stationarity of the spread and the
shift with the roll gaps of the Shanghai leg taken out, and the 2022 validation, the date test of the
searches at the invasion and the replication of Liao and Wang's pre-invasion baseline, and the pre-war band
threshold model (the threshold in dollars per barrel at every delay, with its bootstrap tests and interval on
the headline cells) and the same model on the post-break daily window with its comparison with the pre-war band. The post-break threshold model is estimated on the daily window only (T32, and T33 beside the pre-war band). What is published about the closure is the shift in the mean of the spread (T26 and T29) and, descriptively, the post-break rank, the error-correction model, the headline test, the law of one price and the post-break band (T14, T15, T16, T31, T32 and T33). The review of the headline test publishes what each of its five checks found (T35, the `review_*` keys). The hedge ratios publish T18 and F7 and the `hedge_*` keys, and the value at risk and expected shortfall T19 and the `var_*` keys, and the coverage backtests of that value at risk T20, F8 and the `bt_*` keys.

## 16. Finding your way

`tests/` mirrors the code: `tests/<package>/test_<module>.py` tests `<package>/<module>.py`,
and the top level holds only what belongs to no package (`test_repo.py`, `test_run_all.py`,
`test_thesis_pdf.py`, and `simulated.py` with its `test_simulated.py`). No test reads `data/raw/`
or `data/processed/`, which are gitignored, so the suite passes on a fresh clone. A `core_lib`
test proves a method on simulated data with a planted answer; a `src` test pins a decision or a
defect. `tests/test_repo.py` checks that this file and the README still describe the repository.

`docs/logs/` is the project's own record: `decision_log.md` for a choice and its
cost, `errata.md` for something written down that turned out wrong plus the
register of outstanding items, and `limitations.md` for imperfections kept to
submission.
