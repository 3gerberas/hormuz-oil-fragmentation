# Did the 2026 Strait of Hormuz Closure Fragment the World Crude Oil Market?

Evidence from Brent, WTI and Shanghai INE futures.

Bachelor thesis by **Nguyen Dong Truong Duc**, School of Electrical and Electronic Engineering,
Hanoi University of Science and Technology. Supervisor: **Dr. La Tai Anh**.

**Read the thesis:** [`reports/thesis/thesis.pdf`](reports/thesis/thesis.pdf)

## The question

On 2 March 2026 the Strait of Hormuz closed, cutting the physical route that links Gulf crude,
and so Shanghai's INE SC contract, to the Atlantic benchmarks Brent and WTI. The thesis asks
whether the three prices kept their long-run relation through the closure, or whether the world
market split into regions. It uses daily and weekly futures prices from 26 March 2018 to
30 September 2026.

| Question | Method |
|---|---|
| Did Shanghai stop correcting towards Brent and WTI? | Vector error-correction model before and after 2 March; one-sided test on Shanghai's adjustment speed, with a bootstrap and a likelihood-ratio check |
| Did the band within which arbitrage does not act widen? | Band threshold autoregression, every delay reported, bootstrap intervals for the threshold |
| Is 2 March a break in the data, and are there others? | Gregory-Hansen and Bai-Perron break tests and a shift test at the closure, checked against contract rolls and against the 2022 invasion of Ukraine |
| What did the closure mean for a hedger? | Cross-hedge ratios of Shanghai crude with Brent or WTI, value at risk and expected shortfall, Kupiec and Christoffersen backtests |

## The answer, in brief

The speed at which Shanghai crude corrects towards Brent and WTI is not detectably lower after
the closure on the headline test, although some of the daily specifications tried do reject. The
threshold of the no-arbitrage band is higher after the closure at every delay, but the evidence
that the band widened does not hold at the delay fixed in advance. The cointegrating rank is lower
after the closure, but that comparison is descriptive. The thesis therefore does not claim that
the market fragmented, and the window after the closure is too short to show that it stayed
integrated.

The risk results part company. A hedge of Shanghai crude with Brent futures removed little of the
variance before or after the closure, and no fall in its effectiveness was detected. But a
value-at-risk model fitted before the closure was exceeded more often than its level allows after
it, and a refiner holding the expected shortfall estimated before the closure as a buffer would
have fallen short. The values, their uncertainty and every specification searched are in the
thesis.

## Reproducing the results

Everything runs through [uv](https://docs.astral.sh/uv/) and Python 3.12.

```bash
uv python install            # installs the Python version in .python-version
uv sync                      # creates the environment from uv.lock

uv run pytest -q             # the test suite
uv run -m src.run_all        # rebuild every table, figure and number from data/raw, offline
uv run -m src.run_all --list # list the stages
uv run -m src.run_all --stage currency  # one stage: data | missing | sc_series | rolls
                             #   | currency | panels | descriptives | chronology | unitroot
                             #   | johansen | vecm | reconcile | alpha_checks | prewar
                             #   | split_sample | lop | headline | rolling | breaks
                             #   | break_compare | closure | closure_checks | validation_2022
                             #   | tar | post_break | review | hedge | var | backtest
uv run -m src.ingest.download  # download a fresh copy of the data (needs the network)
```

The full pipeline takes about 35 to 50 minutes, most of it in the Monte Carlo stages.

The thesis is built with [Typst](https://typst.app):

```bash
SOURCE_DATE_EPOCH=1767200400 typst compile --input public=true reports/thesis/main.typ reports/thesis/thesis.pdf
```

**Data.** The raw price files are not in the repository. Brent (`BZ=F`) and WTI (`CL=F`) come
from Yahoo Finance, Shanghai SC from INE via `akshare`, and the dollar-yuan rate from FRED.
[`data/log/MANIFEST.csv`](data/log/MANIFEST.csv) records the SHA-256 hash of every raw file the
results were built from, so a fresh download can be checked against them. The archive of the
original files is available from the author on request.

## What is where

```
reports/thesis/  The manuscript (Typst source and PDF), with its generated tables and figures
src/             The pipeline: raw data to panels, tests, tables and figures, one stage per step
core_lib/        General econometric methods, each tested on simulated data with a known answer
tests/           The test suite
notebooks/       Exploration notebooks, executed and committed with their outputs
config.py        Every date, path and seed in one place
data/log/        The manifest of the raw files
docs/            The guide, the research design, the logs, paper summaries and research notes
```

- [`ARCHITECTURE.md`](ARCHITECTURE.md): how the code is organised and the rules it keeps.
- [`docs/GUIDE.md`](docs/GUIDE.md): the project explained without the econometrics.
- [`docs/plan/PROPOSAL.md`](docs/plan/PROPOSAL.md): the research design and the decision rules fixed in advance.
- [`docs/logs/decision_log.md`](docs/logs/decision_log.md): every choice and its reason.
- [`docs/logs/limitations.md`](docs/logs/limitations.md) and [`docs/logs/errata.md`](docs/logs/errata.md): known limitations and corrections.

## Licence

MIT, see [`LICENSE`](LICENSE).
