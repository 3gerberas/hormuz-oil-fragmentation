"""Tests for the one-command rebuild (src.run_all) and the `numbers.json`
completeness check it relies on (src.common.outputs), THS-24 / DATA-08.

The hazard here is specific and has already happened: each stage merges only
its own keys into `numbers.json`, so running three of the four stages leaves
the fourth's keys absent, and `template.typ`'s `#num` prints a red `?key` into
the PDF instead of failing the build. A half rebuild therefore produced a
document that looked finished. These tests pin both halves of the fix -- the
check must actually report a missing key, and a full run must dispatch every
registered stage in order.
"""

from __future__ import annotations

import json

import pytest

import config
from src import run_all
from src.common import outputs


@pytest.fixture
def thesis_at(tmp_path, monkeypatch):
    """Point `config` at a throwaway manuscript and tables directory.

    Returns a setter taking the `#num` keys the prose quotes and the keys
    `numbers.json` carries, so each test states only the mismatch it is about.
    """

    def _set(quoted: list[str], present: list[str], *, write_json: bool = True):
        thesis, tables = tmp_path / "thesis", tmp_path / "thesis" / "tables"
        tables.mkdir(parents=True)
        body = " ".join(f'#num("{k}")' for k in quoted)
        (thesis / "ch3.typ").write_text(f"Some prose quoting {body}.\n")
        if write_json:
            (tables / "numbers.json").write_text(json.dumps({k: 1 for k in present}))
        monkeypatch.setattr(config, "THESIS", thesis)
        monkeypatch.setattr(config, "TABLES", tables)

    return _set


def test_no_missing_keys_when_every_quoted_key_is_present(thesis_at):
    thesis_at(["sc_trading_days", "fill_cap"], ["sc_trading_days", "fill_cap"])
    assert outputs.missing_numbers_keys() == []


def test_a_key_the_prose_quotes_but_no_stage_wrote_is_reported(thesis_at):
    # The real failure mode: `currency` never ran, so its keys are absent while
    # every other stage's are present. Without this the PDF renders `?fill_cap`.
    thesis_at(["sc_trading_days", "fill_cap"], ["sc_trading_days"])
    assert outputs.missing_numbers_keys() == ["fill_cap"]


def test_a_key_quoted_with_a_rounding_argument_is_still_checked(thesis_at):
    """`#num("key", digits: 2)` must be matched, not skipped.

    Anchoring the pattern to `")` made this form invisible, so the check
    reported success while those sentences would have rendered `?key`. Both
    affected keys were floats written by `src.ingest.rolls`, and floats are exactly the
    values that need a rounding argument, so the blind spot sat on the kind of
    number the manuscript quotes most (`PROPOSAL.md` §10 requires a standard error or
    interval beside every reported number).
    """
    thesis_at([], ["present_key"])
    (config.THESIS / "appa.typ").write_text(
        'Rounded #num("roll_gap_abs_median_pct_sc", digits: 2)% and '
        'plain #num("present_key").\n'
    )
    assert outputs.missing_numbers_keys() == ["roll_gap_abs_median_pct_sc"]


def test_whitespace_inside_the_num_call_does_not_hide_a_key(thesis_at):
    thesis_at([], ["sc_trading_days"])
    (config.THESIS / "appa.typ").write_text('#num( "fill_cap" )\n')
    assert outputs.missing_numbers_keys() == ["fill_cap"]


def test_the_num_definition_itself_is_not_mistaken_for_a_quoted_key(thesis_at):
    # `template.typ` defines `#let num(key, digits: 3)`. The parameter is not
    # quoted, so it must not be collected as a key the prose asks for.
    thesis_at([], [])
    (config.THESIS / "template.typ").write_text(
        "#let num(key, digits: 3) = { nums.at(key, default: none) }\n"
    )
    assert outputs.missing_numbers_keys() == []


def test_extra_keys_in_numbers_json_are_not_reported(thesis_at):
    # A stage may publish a number the prose has not come to quote yet; that is
    # not an error, and reporting it would make the check cry wolf.
    thesis_at(["sc_trading_days"], ["sc_trading_days", "roll_switches_sc"])
    assert outputs.missing_numbers_keys() == []


def test_absent_numbers_json_reports_every_quoted_key(thesis_at):
    # The state of a fresh clone: nothing has run, so every key is missing
    # rather than the check crashing on the unreadable file.
    thesis_at(["sc_trading_days", "fill_cap"], [], write_json=False)
    assert outputs.missing_numbers_keys() == ["fill_cap", "sc_trading_days"]


def test_every_typ_file_is_scanned_not_only_the_first(thesis_at, tmp_path):
    # Keys are quoted across ch3, appa and others; globbing but reading one file
    # would silently pass while the appendix rendered `?key`.
    thesis_at(["sc_trading_days"], ["sc_trading_days"])
    (config.THESIS / "appa.typ").write_text('#num("roll_switches_sc")\n')
    assert outputs.missing_numbers_keys() == ["roll_switches_sc"]


def test_registered_stages_are_callable_and_ordered():
    # Order is part of the contract: the log has to read as the data flows, and
    # `--stage` advertises these names in its help.
    assert list(run_all.STAGES) == [
        "data",
        "missing",
        "sc_series",
        "rolls",
        "currency",
        "panels",
        "descriptives",
        "chronology",
        "unitroot",
        "johansen",
        "vecm",
        "reconcile",
        "alpha_checks",
        "prewar",
        "split_sample",
        "lop",
        "headline",
        "rolling",
        "breaks",
        "break_compare",
        "closure",
        "closure_checks",
        "validation_2022",
        "tar",
        "post_break",
        "review",
        "hedge",
        "var",
        "backtest",
    ]
    assert all(callable(fn) for fn in run_all.STAGES.values())


def test_archival_commands_are_not_stages():
    """`download` needs the network; `freeze` writes a dated archive.

    `ARCHITECTURE.md` requires `run_all` to rebuild from `data/raw` WITHOUT the
    network, and a rebuild must be repeatable, which an archival write that
    appends to the committed manifest is not.
    """
    assert "download" not in run_all.STAGES
    assert "freeze" not in run_all.STAGES


def test_download_is_not_a_stage():
    # `ARCHITECTURE.md`: run_all must rebuild from data/raw WITHOUT the
    # network, so the one command that needs it is deliberately excluded.
    assert "download" not in run_all.STAGES


def test_full_run_dispatches_every_stage_in_order(monkeypatch):
    called: list[str] = []
    monkeypatch.setattr(
        run_all,
        "STAGES",
        {name: (lambda n=name: called.append(n)) for name in run_all.STAGES},
    )
    monkeypatch.setattr(outputs, "missing_numbers_keys", list)
    monkeypatch.setattr("sys.argv", ["run_all"])
    run_all.main()
    assert called == [
        "data",
        "missing",
        "sc_series",
        "rolls",
        "currency",
        "panels",
        "descriptives",
        "chronology",
        "unitroot",
        "johansen",
        "vecm",
        "reconcile",
        "alpha_checks",
        "prewar",
        "split_sample",
        "lop",
        "headline",
        "rolling",
        "breaks",
        "break_compare",
        "closure",
        "closure_checks",
        "validation_2022",
        "tar",
        "post_break",
        "review",
        "hedge",
        "var",
        "backtest",
    ]


def test_single_stage_runs_only_that_stage(monkeypatch):
    called: list[str] = []
    monkeypatch.setattr(
        run_all,
        "STAGES",
        {name: (lambda n=name: called.append(n)) for name in run_all.STAGES},
    )
    monkeypatch.setattr("sys.argv", ["run_all", "--stage", "currency"])
    run_all.main()
    assert called == ["currency"]


def test_single_stage_does_not_run_the_completeness_check(monkeypatch):
    """A lone stage must not fail on the other stages' keys.

    Rerunning one stage is the supported way to refresh one table, and at that
    moment the other stages' keys are whatever the last full run left. Checking
    there would report the normal case as a failure.
    """
    monkeypatch.setattr(run_all, "STAGES", {"currency": lambda: None})

    def _fail():
        raise AssertionError("the check ran after a single stage")

    monkeypatch.setattr(outputs, "missing_numbers_keys", _fail)
    monkeypatch.setattr("sys.argv", ["run_all", "--stage", "currency"])
    run_all.main()


def test_full_run_refuses_to_report_success_while_a_key_is_unresolved(monkeypatch):
    monkeypatch.setattr(run_all, "STAGES", {"currency": lambda: None})
    monkeypatch.setattr(outputs, "missing_numbers_keys", lambda: ["fill_cap"])
    monkeypatch.setattr("sys.argv", ["run_all"])
    with pytest.raises(SystemExit, match="fill_cap"):
        run_all.main()


def test_stages_that_read_the_panel_follow_the_stage_that_writes_it():
    """`descriptives`, `chronology`, `unitroot`, `johansen`, `vecm`, `reconcile`,
    `alpha_checks`, `prewar`, `split_sample`, `lop`, `headline`, `rolling`, `breaks`, `break_compare`, `closure`, `closure_checks`, `validation_2022`, `tar`, `post_break`, `review`, `hedge`, `var` and `backtest` read the panels `panels` writes.

    The PR #52 review found the documentation still claiming no stage consumes
    another's output. They do, and the registry order is what makes a full run
    work, so the order is pinned rather than left to read as cosmetic.
    """
    order = list(run_all.STAGES)
    for reader in (
        "descriptives",
        "chronology",
        "unitroot",
        "johansen",
        "vecm",
        "reconcile",
        "alpha_checks",
        "prewar",
        "split_sample",
        "lop",
        "headline",
        "rolling",
        "breaks",
        "break_compare",
        "closure",
        "closure_checks",
        "validation_2022",
        "tar",
        "post_break",
        "review",
        "hedge",
        "var",
        "backtest",
    ):
        assert order.index("panels") < order.index(reader), reader
    assert order.index("reconcile") < order.index("alpha_checks")
    assert order.index("breaks") < order.index("break_compare")
    assert order.index("breaks") < order.index("closure")
    assert order.index("closure") < order.index("closure_checks")
    assert order.index("rolls") < order.index("closure_checks")
    assert order.index("rolls") < order.index("break_compare")
    assert order.index("breaks") < order.index("validation_2022")
    assert order.index("tar") < order.index("post_break")
    assert order.index("rolls") < order.index("review")
    assert order.index("post_break") < order.index("review")
    # `hedge` reads T2 for the roll days it drops, and the window length of `rolling`.
    assert order.index("rolls") < order.index("hedge")
    assert order.index("rolling") < order.index("hedge")
    # `var` reads T2 for the roll days it drops; it estimates its own pre-war ratio, so it reads nothing `hedge` writes.
    assert order.index("rolls") < order.index("var")
    # `backtest` reads T2 for the roll days it drops and estimates everything from returns, so it reads nothing `var` writes.
    assert order.index("rolls") < order.index("backtest")


def test_keys_quoted_through_the_other_helpers_are_checked_too(thesis_at, tmp_path):
    """The guard covers `#cnt` and `#longdate` as well as `#num`.

    An absent key renders a red `?key` through `#num` and `#longdate`, and fails
    the Typst build through `#cnt` (no default in `template.typ`).

    The pattern once matched `#num` only, so a key published by a single stage and
    quoted through `#longdate` (`prewar_last_weekly`) could go missing while the
    check reported success.
    """
    thesis_at(["a"], ["a"])
    (config.THESIS / "ch3.typ").write_text(
        '#num("a") #cnt("b") #longdate("c") #longdate("a")\n'
    )
    assert outputs.missing_numbers_keys() == ["b", "c"]
