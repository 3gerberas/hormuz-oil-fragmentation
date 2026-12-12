"""Rebuild every thesis output from `data/raw/` with one command (THS-24).

    uv run -m src.run_all                   # every stage, in the order below
    uv run -m src.run_all --stage currency  # one stage
    uv run -m src.run_all --list            # the registered stages

**Why this exists.** The design requires that one command rebuild everything
from `data/raw`, and the Definition of Done (§10, point 2) holds every issue to
it. Until now the pipeline was four separate module invocations that had to be
remembered in the right order. Each stage writes only its own `numbers.json`
keys -- `src.common.outputs.update_numbers` merges rather than rewrites, precisely so a
single stage can be rerun -- so forgetting one does not fail anything: it leaves
that stage's keys at their previous values, or absent altogether, and
`template.typ`'s `#num` and `#longdate` then print a red `?key` into the PDF (and
`#cnt`, which has no default, fails the Typst build). A full run ends by checking
every key quoted through `#num`, `#cnt` and `#longdate`. A silent half
rebuild was therefore the default outcome of a four-command pipeline, which is
what this module removes.

`src.ingest.download` is deliberately NOT a stage. It is the one command that needs the
network, and keeping it out is what lets this module rebuild offline from an
existing raw vintage (`ARCHITECTURE.md` §8). `src.ingest.freeze` is excluded for a different
reason: it writes a dated archive and appends to the committed manifest, which
is archival rather than derivable, so it must not run on every rebuild. Refreshing the data is a separate,
deliberate act; reproducing the outputs from whatever was last downloaded is
this one.

**Stage order** is the order below, which reads as the data flows: the two raw
inventories (what the sources are, and what is missing from them), then the SC
front-line series, then the roll table that summarises its switches, then the
currency conversion, then the panels, then the descriptives, the event
chronology, the unit-root tests built on them, the lag-order and Johansen
tests that follow them, the error-correction model on the same panel, the
reconciliation of its adjustment coefficients, the same model on the pre-war window, the Johansen test on the pre-war and the post-break
windows apart (`split_sample`), the law-of-one-price test on each pair (`lop`), the error-correction model before and after the closure with the headline test (`headline`), the rolling estimate of Shanghai's adjustment with its bands (`rolling`), the
Gregory-Hansen test on the full sample and Bai and Perron's breaks in the pre-war spread, and
the comparison of those breaks with the chronology and the roll table, and the shift at the closure
with how often that search finds one by chance, and the two checks on the premises of that
analysis (the spread's stationarity and the SC roll gaps), and last the 2022 validation, the same searches read at the
invasion of 24 February 2022 against their chance rate, and a replication of a published baseline, and after it the pre-war
threshold model (`tar`), its post-break comparison (`post_break`), the adversarial review of the headline test (`review`) the hedge ratios of the risk chapter (`hedge`), their value at risk and expected shortfall (`var`) and last the coverage backtests of that value at risk (`backtest`). It is not the order the
stages were written in -- `data` came last and sits first. Most stages are
independent in fact -- each resolves its own snapshot and reads `data/raw/`
directly -- so for them the order is for a legible log rather than for
correctness. Twenty-three are not: `descriptives`, `chronology`, `unitroot`, `johansen`,
`vecm`, `reconcile`, `alpha_checks`, `prewar`, `split_sample`, `lop`, `headline`, `rolling`, `breaks`, `break_compare`, `closure`, `closure_checks`, `validation_2022`, `tar`, `post_break`, `review`, `hedge`, `var` and `backtest` read the panels `panels` writes
(`chronology` and `descriptives` the daily one, `descriptives` also the weekly one,
`unitroot` the daily, weekly and replication ones, `johansen` and `vecm` the replication
one only, `reconcile` and `alpha_checks` all four, the second also reading T10,
`prewar`, `split_sample`, `lop`, `headline`, `rolling` and `breaks` the thesis's own two, `break_compare` those two and T2, T11 and T12, `closure` those two,
T12 and the candidate dates of `chronology`, `closure_checks` those two and T2, `validation_2022` those two, T11 and T12 and, alone among them, three validation files of `data/raw` that `uv run -m src.ingest.download --validation` writes, `tar` the thesis's own two, `review` those two and T2 and, with `validation_2022`, a raw file of `data/raw`, `sc_main.csv`, `hedge`, `var` and `backtest` the daily one and T2), so all twenty-three must come after it, and `--stage` on any of them fails on a fresh checkout until `panels`
has run.
`tests/test_run_all.py` pins that ordering. `break_compare` also reads what `rolls` and `breaks`
write (T2, T11, T12), so it must follow both; `closure` reads T12 and the candidate dates of `chronology`, so it must follow
`breaks` and `chronology`; and `closure_checks` reads T2 and borrows code from `breaks` and `closure` (it reads none of their
outputs, but it runs after them so that a log reads in the order of the analysis). `rolls` is upstream of `panels` anyway, and
`validation_2022` reads T11 and T12, so it must follow `breaks`; `tests/test_run_all.py` pins the others. One consequence is visible in that
log: `src.ingest.panels` calls `src.ingest.currency.build` itself, so `sc_cny.parquet` and
`sc_usd.parquet` are written twice in a full run. The `currency` stage is still
needed, because it alone writes the FX coverage keys.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable

from src.breaks import (
    break_compare,
    breaks,
    closure,
    closure_checks,
    validation_2022,
)
from src.cointegration import (
    alpha_checks,
    headline,
    johansen,
    lop,
    prewar,
    reconcile,
    rolling,
    split_sample,
    vecm,
)
from src.common import outputs
from src.description import chronology, descriptives, unitroot
from src.ingest import currency, data, missing, panels, rolls, sc_series
from src.risk import backtest, hedge, var
from src.robustness import review
from src.tar import post_break, tar

# Ordered: a full run executes these top to bottom. See the module docstring on
# why the order is for legibility rather than correctness.
STAGES: dict[str, Callable[[], None]] = {
    "data": data.main,
    "missing": missing.main,
    "sc_series": sc_series.main,
    "rolls": rolls.main,
    "currency": currency.main,
    "panels": panels.main,
    "descriptives": descriptives.main,
    "chronology": chronology.main,
    "unitroot": unitroot.main,
    "johansen": johansen.main,
    "vecm": vecm.main,
    "reconcile": reconcile.main,
    "alpha_checks": alpha_checks.main,
    "prewar": prewar.main,
    "split_sample": split_sample.main,
    "lop": lop.main,
    "headline": headline.main,
    "rolling": rolling.main,
    "breaks": breaks.main,
    "break_compare": break_compare.main,
    "closure": closure.main,
    "closure_checks": closure_checks.main,
    "validation_2022": validation_2022.main,
    "tar": tar.main,
    "post_break": post_break.main,
    "review": review.main,
    "hedge": hedge.main,
    "var": var.main,
    "backtest": backtest.main,
}


def run_stage(name: str) -> None:
    """Run one stage, announcing it so a full run's log stays readable."""
    print(f"\n=== {name} ===")
    STAGES[name]()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stage",
        choices=list(STAGES),
        help="run a single stage instead of all of them",
    )
    parser.add_argument(
        "--list", action="store_true", help="print the registered stages and exit"
    )
    args = parser.parse_args()

    if args.list:
        print("\n".join(STAGES))
        return

    if args.stage:
        run_stage(args.stage)
        # No completeness check after a single stage: the other stages' keys are
        # expected to be whatever the last full run left, so checking here would
        # report the normal case as a failure.
        return

    for name in STAGES:
        run_stage(name)

    missing = outputs.missing_numbers_keys()
    if missing:
        raise SystemExit(
            "\nevery stage ran, but the manuscript asks for "
            f"{len(missing)} number(s) no stage wrote: {', '.join(missing)}. "
            "Either a stage lost a key it used to write, or the prose quotes a "
            "key nothing produces yet -- the thesis would render each as `?key`."
        )
    print(f"\nall {len(STAGES)} stages complete; every #num key resolves")


if __name__ == "__main__":
    main()
