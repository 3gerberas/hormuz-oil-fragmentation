# hormuz-oil-fragmentation

Bachelor thesis: **"Did the 2026 Strait of Hormuz closure fragment the world crude oil market?"**
Cointegration, structural-break and threshold tests on Brent, WTI and Shanghai INE futures,
with the impact on cross-hedging risk.

Nguyen Dong Truong Duc, School of Electrical and Electronic Engineering, HUST.
Supervisor: Dr. La Tai Anh.

## The question

The 2 March 2026 closure cut the physical arbitrage channel between one Gulf-linked benchmark,
Shanghai INE SC, and the Atlantic pair, Brent and WTI. The thesis tests whether the long-run
price relationship among the three survived, on futures data from 26 March 2018 to the
30 September 2026 cutoff.

| Question | Test |
|---|---|
| Did the error-correction structure change? (headline) | Shanghai's adjustment coefficient, pre versus post 2 March, one-sided z-test with a bootstrap check and an LR test |
| Did the no-arbitrage band widen? | Band-TAR threshold model, trimming 10/90, every delay reported, bootstrap CIs (the planned M-TAR variant was not built, D-062) |
| Is 2 March a break, and are there others? | Gregory-Hansen, Bai-Perron and a shift test at the closure, cross-checked against contract rolls; the break search is checked on the 2022 invasion of Ukraine |
| What does it cost a hedger? | Cross-hedging ratios, VaR/ES, Kupiec and Christoffersen tests |

The outcome is a parameter, not a profit: there is no backtest and no performance metric.
Scope is the full one, Tier B with a full risk chapter. The manuscript
has eight chapters and three appendices.

The design, the pre-registered decision rules and the replication targets (the
Fanelli-Fontana-Rotondi weekly VECM) are in [`docs/plan/PROPOSAL.md`](docs/plan/PROPOSAL.md)
(§7 Stage A for the targets, §10 for the rules); the invariants the code keeps are in
[`ARCHITECTURE.md`](ARCHITECTURE.md) §14.

## How it fits together

Vendors are read once into a dated, hash-recorded raw snapshot. Every published number is
regenerated from that snapshot by one offline command and written out under a key, never
typed by hand. [`ARCHITECTURE.md`](ARCHITECTURE.md) is the full account: the design, the
four claims and what each demands of the code, then the data flow, the layers, the stages,
the outputs contract and the invariants. **Start there.**

For the project explained without the econometrics -- what the question means, how the
three markets differ, what goes in and what comes out, and how to read a result -- see
[`docs/GUIDE.md`](docs/GUIDE.md). It assumes no statistics and quotes no generated
numbers, pointing at the tables and figures instead.

## Quick start

Everything runs through [uv](https://docs.astral.sh/uv/); do not call `python` or `pip` directly.

```bash
uv python install            # the version in .python-version (3.12)
uv sync                      # creates .venv from uv.lock; installs core_lib and src editable

uv run pytest -q
uv run ruff check . && uv run ruff format .

uv run -m src.run_all        # rebuild every table and number from data/raw; no network
uv run -m src.run_all --list # the stages currently registered
uv run -m src.run_all --stage currency  # one stage: data | missing | sc_series | rolls
                             #   | currency | panels | descriptives | chronology | unitroot
                             #   | johansen | vecm | reconcile | alpha_checks | prewar
                             #   | split_sample | lop | headline | rolling | breaks
                             #   | break_compare | closure | closure_checks | validation_2022
                             #   | tar | post_break | review | hedge | var | backtest
uv run -m src.ingest.download       # needs network; writes data/raw/<date>/ and appends the manifest
uv run -m src.ingest.freeze         # archive one raw vintage; never uploads

uv run --with jupyter jupyter lab    # notebooks (exploration only)
```

## Repository map

```
core_lib/       General-purpose econometric code, no oil-specific logic: jump detection,
                unit-root tests, cointegration and tests on the error-correction model,
                Gregory-Hansen, Bai-Perron, mean shifts, threshold models, hedging, and VaR
                with its coverage tests. Pure functions, each tested against a planted answer.
src/            The thesis pipeline, in eight sub-packages by phase: common, ingest,
                description, cointegration, breaks, tar, robustness, risk. Stages rebuild an
                output from data/raw; download and freeze are separate commands;
                common/outputs.py is the only writer of tables, figures and numbers.json.
                Imports core_lib, never the reverse.
tests/          pytest; every core_lib function gets a simulation test with a known answer.
notebooks/      Exploration only, 18 notebooks in project order: contract identity, rolls and
                the calendar, descriptives and unit roots, cointegration and the error-correction
                model, the break tests and their checks, the 2022 validation and the pre-war
                threshold.
config.py       Single source of truth for dates, paths, seeds.
data/           raw/, interim/, processed/, frozen/ are gitignored; data/log/MANIFEST.csv is committed.
docs/           GUIDE.md, the non-technical guide to the project, plus five folders:
                plan/ (PROPOSAL.md, main_result.md), logs/ (decision log, errata, limitations),
                papers/ (summaries committed, PDFs local only),
                research/<date>/ (investigation reports), images/ (the guide's figures).
reports/thesis/ Typst manuscript: main.typ, ch1-ch8, appendices, refs.bib.
```

Data is never committed. The raw snapshot is frozen and stored outside git;
its sha256 goes in the manifest. The paper PDFs under `docs/papers/` are local only.

## Thesis

```bash
# Typst is a separate CLI; the fixed timestamp keeps the committed PDF byte-identical,
# and --input public=true is the public build (no student ID, no draft placeholders)
SOURCE_DATE_EPOCH=1767200400 typst compile --input public=true reports/thesis/main.typ reports/thesis/thesis.pdf
```

Tables and figures are written by code into `reports/thesis/tables/` and
`reports/thesis/figures/`; numbers quoted in the text come from `tables/numbers.json`, never
typed by hand.

## Working conventions

- Pull requests use [`.github/pull_request_template.md`](.github/pull_request_template.md),
  which carries the Definition of Done.
- Every choice is logged in [`docs/logs/decision_log.md`](docs/logs/decision_log.md); every
  known imperfection in [`docs/logs/limitations.md`](docs/logs/limitations.md); anything
  written down that turned out wrong in [`docs/logs/errata.md`](docs/logs/errata.md).
- statsmodels is pinned to `>=0.15,<0.16` because 0.16 changes the `adfuller`/`kpss` return
  type (the unit-root suite is `arch`'s now; the pin stays for Johansen and VECM).

## Licence

MIT, see [`LICENSE`](LICENSE).
