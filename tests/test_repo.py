"""Tests that the documentation still describes the repository.

These assert agreement, not behaviour. A rename, a new module or a new stage
leaves prose behind, and prose is where the next reader starts: the README
claimed `src.run_all` did not exist for a week after it was built.

Every check here is over a *closed* set -- a list of modules, a list of stages,
a set of ignore rules -- where "wrong" is unambiguous. Deliberately absent is a
check that every path named in prose exists: a trial run flagged 28 and none
were real. `../knowledge_base.md` resolves from its own folder,
`core_lib/bai_perron.py` is named before it is written, and `data/MANIFEST.csv`
appears in `decision_log.md` precisely because D-012 recorded the move away from
it. A check that is wrong nine times in ten gets muted within a week.
"""

from __future__ import annotations

import ast
import csv
import datetime as dt
import json
import re
import subprocess

import pytest

import config
from src.ingest import data
from src.run_all import STAGES

#: Folders whose contents never enter git: licensed data and copyrighted papers.
LOCAL_ONLY = (
    "data/raw",
    "data/interim",
    "data/processed",
    "data/frozen",
    "docs/papers/precedented_papers",
    "reports/references",
)

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
TABLE_ROW = re.compile(r"^\| `(\w+)` \|", re.MULTILINE)
CODE_SPAN = re.compile(r"`[^`]*`")


def git(*args: str) -> str:
    """Run git in the repository root and return its stdout."""
    return subprocess.run(
        ["git", *args], cwd=config.ROOT, capture_output=True, text=True, check=True
    ).stdout


def tracked(pattern: str) -> list[str]:
    """Paths git tracks under `pattern`."""
    return git("ls-files", pattern).split()


def ignored(path: str) -> bool:
    """Whether `.gitignore` covers `path`. The path need not exist.

    `--no-index` is load-bearing. Without it `git check-ignore` reports any
    *tracked* file as not ignored whatever the rules say, so an assertion about
    a committed file would hold however `.gitignore` changed.
    """
    done = subprocess.run(
        ["git", "check-ignore", "--no-index", "-q", path], cwd=config.ROOT, check=False
    )
    return done.returncode == 0


def read(name: str) -> str:
    """The text of a file, relative to the repository root."""
    return (config.ROOT / name).read_text(encoding="utf-8")


def modules(package: str) -> set[str]:
    """The modules `package` actually holds, `__init__` aside."""
    return {p.stem for p in (config.ROOT / package).rglob("*.py")} - {"__init__"}


def claimed(pattern: str) -> set:
    """Every figure ARCHITECTURE.md states through `pattern`, as a set.

    A set rather than a list, so a figure written in more than one place has to
    agree with itself: 51 appears five times, and an edit that missed one would
    arrive here as two values instead of one.
    """
    found = re.findall(pattern, read("ARCHITECTURE.md"))
    assert found, f"ARCHITECTURE.md states no figure matching {pattern!r}"
    return {tuple(int(g) for g in m) if isinstance(m, tuple) else int(m) for m in found}


#: A row of ARCHITECTURE.md's module map: a package path, its modules, what it may import.
MAP_ROW = re.compile(
    r"^\| `((?:core_lib|src)/[\w/]*)` \| ([^|]*) \| ([^|]*) \|$", re.MULTILINE
)


def inventory(package: str) -> set[str]:
    """The module names ARCHITECTURE.md's module map lists for `package` and its sub-packages.

    The map is a table, so the prose around it cannot leak in. Its first column
    is a path (`src/tar/`), which the stage-table pattern `TABLE_ROW` cannot match.
    """
    return {
        name
        for path, names, _ in MAP_ROW.findall(read("ARCHITECTURE.md"))
        if path.startswith(package)
        for name in re.findall(r"`(\w+)`", names)
    }


def table_rows(name: str) -> list[dict]:
    """A committed table under `reports/thesis/tables/`, one dict per row."""
    with open(config.TABLES / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def published() -> dict:
    """The scalars `src.common.outputs` has written, which is a committed file."""
    return json.loads(read("reports/thesis/tables/numbers.json"))


def kinds_table_stages() -> set[str]:
    """The stage names in the Stage row of ARCHITECTURE.md's three-kinds table (section 9).

    Checked because PR #46 added a stage, updated two lists of stages, and left
    a third calling `descriptives` planned.
    """
    row = next(
        line
        for line in read("ARCHITECTURE.md").splitlines()
        if line.startswith("| Stage — ")
    )
    return set(re.findall(r"`(\w+)`", row.split("|")[2]))


def documented_stages() -> set[str]:
    """The stage names in the README's `--stage` help."""
    names: set[str] = set()
    for line in read("README.md").split("one stage:", 1)[1].splitlines():
        part = line.split("#", 1)[-1] if line.lstrip().startswith("#") else line
        if "|" not in part:
            break
        names |= {t.strip() for t in part.split("|") if t.strip()}
    return names


def test_markdown_links_resolve():
    """Every relative link in a committed .md file points at something.

    This is the check that catches a rename. `docs/plan/new_proposal.md` became
    `PROPOSAL.md` across 21 files; two of the links to it were in README.md.

    Inline code is stripped first. A link inside backticks is a sample of link
    syntax, not a link: this test failed on its own decision-log entry, which
    cites the shape of the thing it matches.
    """
    broken = []
    for name in tracked("*.md"):
        path = config.ROOT / name
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for target in LINK.findall(CODE_SPAN.sub(" ", line)):
                target = target.split("#", 1)[0].strip()
                if not target or "://" in target or target.startswith("mailto:"):
                    continue
                if not (path.parent / target).exists():
                    broken.append(f"{name}:{number} -> {target}")
    assert not broken, "links pointing at nothing:\n" + "\n".join(broken)


def test_architecture_figures_match_the_repository():
    """ARCHITECTURE.md's counts still describe the repository.

    Unchecked, and for two different reasons. "6 parquet files" and "4 aligned
    panels" count gitignored artefacts, which no test may depend on, because a
    fresh clone does not have them. The per-stage key counts in the stage table are only
    knowable by running each stage against `data/raw/`, which is the same
    prohibition. "7 files per vintage" survives both because
    `src.ingest.data.SOURCES`, not the folder, is the authority for it.
    """
    core = (len(modules("core_lib/")), len(inventory("core_lib/")))
    assert claimed(r"(\d+) modules") == {len(modules("src/"))}
    assert claimed(r"jumps\.py, (\d+) of (\d+)") == {core}
    assert claimed(r"holds (\d+) of its (\d+) files") == {core}
    assert claimed(r"(\d+)(?= (?:published )?(?:scalars|keys))") == {len(published())}
    assert claimed(r"(\d+) tables and") == {
        len(tracked("reports/thesis/tables/T*.csv"))
    }
    assert claimed(r"(\d+) files per vintage") == {len(data.SOURCES)}
    assert claimed(r"all (\d+) raw series") == {len(data.SOURCES)}
    assert claimed(r"(\d+) stages") == {len(STAGES)}


@pytest.mark.parametrize("package", ["src/", "core_lib/"])
def test_every_module_is_documented(package):
    """ARCHITECTURE.md's module map names every module that exists.

    One direction only: the map also names `core_lib/bootstrap.py`, which was
    planned and never written, and section 15 says why.
    """
    listed = inventory(package)
    assert listed, f"no inventory found for {package} in ARCHITECTURE.md"
    actual = modules(package)
    assert actual <= listed, (
        f"{package} modules absent from ARCHITECTURE.md: {sorted(actual - listed)}"
    )


def test_every_stage_is_documented():
    """The registered stages are exactly the ones the documentation lists."""
    assert documented_stages() == set(STAGES)
    assert set(TABLE_ROW.findall(read("ARCHITECTURE.md"))) == set(STAGES)
    assert kinds_table_stages() == set(STAGES)


#: Counts as ARCHITECTURE.md spells them out.
NUMBER_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
    "twenty": 20,
}


def test_architecture_never_spells_out_a_stale_stage_count():
    r"""A count written as a word walked past the digit-matching guard.

    `## 10. The six stages` survived the seventh stage being added, because
    `test_architecture_figures_match_the_repository` matches `(\d+) stages` and
    a spelled-out number has no digits in it. Words are checked here against the
    same registry, so the heading cannot drift from the table beneath it again.
    """
    found = re.findall(r"\b([A-Za-z]+) stages\b", read("ARCHITECTURE.md"))
    spelled = {NUMBER_WORDS[w.lower()] for w in found if w.lower() in NUMBER_WORDS}
    assert spelled <= {len(STAGES)}, (
        f"ARCHITECTURE.md spells a stage count of {spelled}, "
        f"but {len(STAGES)} stages are registered"
    )


def test_architecture_core_lib_paragraph_names_every_module():
    """The prose list of `core_lib` modules is the one place no count guard reaches.

    Adding `gregory_hansen.py` updated the "4 of 9" in the diagram and in the
    closing note, and the digit guards passed, while the paragraph between them
    still listed three modules and said "the other six". It names each module
    that exists, and the number of the rest, which is spelled out and so has no
    digits for `test_architecture_figures_match_the_repository` to match.
    """
    text = read("ARCHITECTURE.md")
    paragraph = text.split("**`core_lib/`** holds", 1)[1].split("\n\n", 1)[0]
    missing = {m for m in modules("core_lib/") if f"`{m}.py`" not in paragraph}
    assert not missing, f"the core_lib paragraph omits {sorted(missing)}"
    rest = re.search(r"The other (\w+) (?:are|is) listed", paragraph)
    assert rest, "the core_lib paragraph no longer says how many modules are to come"
    assert NUMBER_WORDS[rest.group(1)] == len(inventory("core_lib/")) - len(
        modules("core_lib/")
    )


@pytest.mark.parametrize("folder", LOCAL_ONLY)
def test_local_only_folder_never_enters_git(folder):
    """Licensed data, copyrighted PDFs and the private material stay out of the repository.

    The probe is a file *inside* the folder, not the folder itself: a pattern
    ending in a slash does not match a directory git cannot see, so probing
    `data/frozen` reports "not ignored" only because the folder does not exist
    yet.
    """
    assert ignored(f"{folder}/probe.txt"), f"{folder} is not covered by .gitignore"
    assert not tracked(folder), f"tracked under {folder}: {tracked(folder)}"


def test_the_manifest_is_the_one_committed_data_file():
    """`data/log/` is ignored apart from the manifest, which is the provenance record."""
    assert ignored("data/log/2026-09-27/download_194549Z.jsonl")
    assert not ignored("data/log/MANIFEST.csv")
    assert tracked("data/log/MANIFEST.csv") == ["data/log/MANIFEST.csv"]


def test_architecture_diagram_draws_one_node_per_stage():
    """The run_all diagram has a box for every registered stage.

    The count checks above read only the digit in "9 stages", so a diagram whose
    title was bumped while its boxes were not still passed. This is the defect
    PR #60's review found.
    """
    diagram = read("ARCHITECTURE.md").split('subgraph runall["', 1)[1]
    diagram = diagram.split("\n    end", 1)[0]
    assert len(re.findall(r"^\s+S\d+\[", diagram, re.MULTILINE)) == len(STAGES)


def test_prose_quotes_published_keys_and_does_no_arithmetic_on_them():
    """A count derived in Typst from `nums.<key>` is not a published key, so the
    `#num` completeness guard in `src.run_all` cannot see it. Differences are
    published by the stage that owns them instead.
    """
    for path in sorted(config.THESIS.glob("*.typ")):
        found = re.findall(
            r"nums\.(?:\w+|at\([^)]*\))\s*[-+*/]", path.read_text(encoding="utf-8")
        )
        assert not found, f"{path.name} computes with nums keys: {found}"


def test_the_ambiguous_unit_root_verdicts_are_the_pattern_the_prose_describes():
    """ch6 says that in every ambiguous case ADF and PP fail to reject, KPSS
    rejects and DF-GLS rejects. That is typed prose about generated data, so the
    committed table is checked against it: a new vintage that produces another
    pattern fails here instead of leaving a sentence that is no longer true.
    """
    ambiguous = [
        r
        for r in table_rows("T06_unit_roots.csv")
        if r["form"] == "level"
        and (r["trend"], r["lag_criterion"]) == ("c", "bic")
        and r["sample"] == "Full"
        and r["verdict"] == "ambiguous"
    ]
    assert ambiguous, "no ambiguous baseline row: the prose paragraph is now wrong"
    for r in ambiguous:
        assert float(r["adf_p"]) >= 0.05 and float(r["pp_p"]) >= 0.05, r["series"]
        assert float(r["kpss_p"]) < 0.05 and float(r["dfgls_p"]) < 0.05, r["series"]


def test_the_unqualified_claims_in_the_integration_order_prose_hold():
    """ch6 says "all" of the first differences are stationary, "all" of the
    replication-window combinations are I(1), and that Zivot-Andrews rejects in
    none. Each is a sentence that is only true while a published count equals
    its total, so the counts are pinned to the sentences.
    """
    n = published()
    assert n["ur_diff_i0"] == n["ur_diff_total"]
    assert n["ur_rep_spec_i1"] == n["ur_rep_spec_rows"]
    assert n["ur_za_rejects"] == 0
    # "depends on the deterministic term and not on the lag criterion"
    assert n["ur_changed_under_aic"] == 0
    assert n["ur_changed_under_trend"] > 0
    # "the I(1) verdicts are also close to the margin"
    assert n["ur_own_i1_marginal"] > 0


def test_the_lag_order_and_rank_claims_in_the_results_prose_hold():
    """ch6 says the criteria agree on the training window and disagree on the
    full one, that no root lies inside the unit circle, that the headline rank is
    one in both windows under every reading of the correction, that the
    estimates sit a little above the published statistics, and that the second
    full-window statistic is just under its critical value. Each is typed prose
    about generated data, so a new vintage that breaks one fails here and not in
    the manuscript.
    """
    n = published()
    # "both select one lagged difference" on the training window, and "disagree"
    # on the full one, where Schwarz selects none and Akaike two.
    assert n["jo_sic_k_train"] == n["jo_aic_k_train"] == 1
    assert (n["jo_sic_k_full"], n["jo_aic_k_full"]) == (0, 2)
    # "its value for one lagged difference is almost the same", full window, dollars.
    sic = {
        int(r["k_ar_diff"]): float(r["sic"])
        for r in table_rows("T07_lag_selection.csv")
        if (r["transform"], r["window"]) == ("USD levels", "Full")
    }
    assert abs(sic[0] - sic[1]) < 0.01
    # "in no model estimated does a characteristic root lie inside the unit
    # circle": every row of T7, not only the headline.
    assert all(int(r["roots_inside"]) == 0 for r in table_rows("T07_lag_selection.csv"))
    assert n["jo_roots_inside_full"] == n["jo_roots_inside_train"] == 0
    # "two lie close to one ... and a third is clearly outside it", headline VAR.
    for tag in ("full", "train"):
        assert 1 < n[f"jo_min_root_{tag}"] <= n[f"jo_second_root_{tag}"] < 1.1
        assert n[f"jo_third_root_{tag}"] - n[f"jo_second_root_{tag}"] > 0.1
    # "the rank is one" in both windows, unchanged by the correction.
    for tag in ("full", "train"):
        assert n[f"jo_rank_{tag}"] == n[f"jo_rank_ra_{tag}"] == 1
        assert n[f"jo_rank_ra_hr_{tag}"] == 1
        assert n[f"jo_trace_ra_r0_{tag}"] < n[f"jo_trace_r0_{tag}"]
        assert n[f"jo_trace_ra_r1_{tag}"] < n[f"jo_trace_r1_{tag}"]
    # "above them by a small margin", on the training window.
    for tag in ("r0", "r1"):
        assert 0 < n[f"jo_trace_{tag}_train"] - n[f"jo_ffr_trace_{tag}"] < 1
    # "falls only just below its critical value", on the full window.
    assert 0 < n["jo_cv5_r1"] - n["jo_trace_r1_full"] < 1


def test_the_rank_grid_is_the_pattern_the_results_prose_describes():
    """ch6 says that with dollar prices rank one occurs on the training window at
    every order tried and on the full window only with two lagged differences;
    that with logarithms it occurs once, on the full window at the long order the
    Akaike criterion selects; and that every other logarithmic cell gives rank
    two, except the training window at its Akaike order, which gives none.
    """
    rows = [r for r in table_rows("T08_johansen.csv") if r["null"] == "r = 0"]
    rank = {
        (r["transform"], r["window"], int(r["k_ar_diff"])): int(r["rank"]) for r in rows
    }
    aic = {
        (r["transform"], r["window"]): int(r["k_ar_diff"])
        for r in table_rows("T07_lag_selection.csv")
        if r["aic_selected"] == "true"
    }
    log_full, log_train = aic[("Log levels", "Full")], aic[("Log levels", "Training")]
    assert min(log_full, log_train) > 2, "the Akaike orders are no longer 'long'"
    ones = {key for key, value in rank.items() if value == 1}
    assert ones == {
        ("USD levels", "Full", 2),
        ("USD levels", "Training", 0),
        ("USD levels", "Training", 1),
        ("USD levels", "Training", 2),
        ("Log levels", "Full", log_full),
    }
    for (transform, window, k), value in rank.items():
        if transform == "Log levels" and (window, k) != ("Full", log_full):
            assert value == (0 if (window, k) == ("Training", log_train) else 2), (
                window,
                k,
            )
    n = published()
    assert (n["jo_levels_specs"], n["jo_levels_rank1"]) == (6, 4)
    assert (n["jo_logs_specs"], n["jo_logs_rank1"]) == (8, 1)


def test_the_dollar_and_training_window_unit_root_claims_in_the_results_prose_hold():
    """ch6 says that on dollar prices every series is I(1) over the whole
    replication window and over the training weeks, and that in logarithms over
    the training weeks one series is ambiguous: Shanghai SC in yuan, where none of
    the four tests rejects, KPSS included. Each is typed prose about generated
    data, so the counts and that one row are pinned to the sentences.
    """
    n = published()
    assert n["ur_rep_lev_i1"] == n["ur_rep_lev_series"] > 0
    assert n["ur_train_lev_i1"] == n["ur_train_lev_series"] > 0
    assert n["ur_train_log_ambiguous"] == 1
    ambiguous = [
        r
        for r in table_rows("T06_unit_roots.csv")
        if (r["sample"], r["transform"], r["form"])
        == ("Replication training", "log", "level")
        and (r["trend"], r["lag_criterion"]) == ("c", "bic")
        and r["verdict"] == "ambiguous"
    ]
    assert [r["series"] for r in ambiguous] == ["Shanghai SC, CNY"]
    row = ambiguous[0]
    assert all(float(row[f"{t}_p"]) >= 0.05 for t in ("adf", "pp", "dfgls", "kpss"))


def test_the_adjustment_claims_in_the_results_prose_hold():
    """ch6 says that in both windows Shanghai adjusts, with weak exogeneity
    rejected, and Brent and WTI do not, with statistics well below the critical
    value; that the two tests give the same verdict in every dollar cell; that it
    holds in each dollar cell, whose trace test finds one relation in some and two
    on the full window with fewer than two lagged differences; that in logarithms
    neither Brent nor WTI adjusts in any cell and Shanghai adjusts only with no
    lagged difference and at the long Akaike order on the full window, the one
    logarithm cell with a single relation; and that the betas sum to close to
    zero. Each is typed prose about generated data, so a new vintage that breaks
    one fails here and not in the manuscript.
    """
    n = published()
    rows = table_rows("T09_vecm_replication.csv")
    shanghai = "Shanghai SC, USD"
    levels = [r for r in rows if r["transform"] == "USD levels"]
    logs = [r for r in rows if r["transform"] == "Log levels"]
    # "Shanghai adjusts ... weak exogeneity is rejected", both windows, with an
    # estimate in the gate band and a significant t-test.
    for tag in ("full", "train"):
        assert n[f"vecm_lr_sc_{tag}"] > n["vecm_lr_cv5"]
        assert (
            n["vecm_gate_alpha_lo"]
            <= n[f"vecm_alpha_sc_{tag}"]
            <= n["vecm_gate_alpha_hi"]
        )
        assert n[f"vecm_alpha_sc_{tag}"] / n[f"vecm_se_sc_{tag}"] > 1.96
        # "well below it", and "small beside their standard errors".
        for short in ("brent", "wti"):
            assert n[f"vecm_lr_{short}_{tag}"] < n["vecm_lr_cv5"] / 3
            assert abs(n[f"vecm_alpha_{short}_{tag}"]) < n[f"vecm_se_{short}_{tag}"]
        # "close to zero in each case".
        assert abs(n[f"vecm_sum_beta_{tag}"]) < 0.05
    assert abs(n["vecm_ffr_sum_beta"]) < 0.05
    # "In every dollar cell the two give the same verdict", and "in each of the
    # dollar cells" the gate counts are the number of cells.
    assert all(
        (float(r["alpha_p"]) < 0.05) == (float(r["lr_p"]) < 0.05) for r in levels
    )
    assert n["vecm_sc_cells"] == n["vecm_others_cells"] == n["vecm_levels_specs"]
    # "one relation in (jo_levels_rank1) of these cells, and two on the full window
    # with fewer than two lagged differences".
    ranks = {
        (r["window"], int(r["k_ar_diff"])): int(r["johansen_rank"]) for r in levels
    }
    assert ranks == {
        ("Full", 0): 2,
        ("Full", 1): 2,
        ("Full", 2): 1,
        ("Training", 0): 1,
        ("Training", 1): 1,
        ("Training", 2): 1,
    }
    assert sum(v == 1 for v in ranks.values()) == n["jo_levels_rank1"]
    # Logarithms: "neither Brent nor WTI adjusts significantly in any" cell; Shanghai
    # significant in exactly the cells with no lagged difference and the long
    # Akaike order on the full window, which is the one cell with a single
    # relation; "not significant at one and two lagged differences, where the
    # trace test finds two relations, nor at the Akaike order on the training
    # window, where it finds none".
    assert n["vecm_logs_others_cells"] == n["vecm_logs_specs"]
    long_full = max(int(r["k_ar_diff"]) for r in logs if r["window"] == "Full")
    long_train = max(int(r["k_ar_diff"]) for r in logs if r["window"] == "Training")
    assert min(long_full, long_train) > 2
    adjusts = {
        (r["window"], int(r["k_ar_diff"]))
        for r in logs
        if r["series"] == shanghai and float(r["alpha_p"]) < 0.05
    }
    assert adjusts == {("Full", 0), ("Training", 0), ("Full", long_full)}
    assert n["vecm_logs_sc_cells"] == len(adjusts)
    log_ranks = {
        (r["window"], int(r["k_ar_diff"])): int(r["johansen_rank"]) for r in logs
    }
    assert log_ranks[("Full", long_full)] == 1
    assert log_ranks[("Training", long_train)] == 0
    assert all(v == 2 for (w, k), v in log_ranks.items() if k in (0, 1, 2))


def test_the_pre_war_claims_in_the_results_prose_hold():
    """ch6 says of the pre-war window, at the headline order, that with the day
    dropped Shanghai adjusts at both frequencies and neither Brent nor WTI does;
    that with it kept the weekly cell has Shanghai not adjusting and WTI
    adjusting; and that the daily cell has all three adjusting at 5 per cent.
    Typed prose about generated data, so a new vintage that breaks one fails here
    and not in the manuscript. "Adjusts" is the table's likelihood-ratio p-value;
    the t-test p-value must give the same verdict, or the prose would depend on
    which test a reader looked at. The sentences themselves are checked in ch6 as
    well, so a rewording that drops a claim fails here and not unnoticed.
    """
    prose = " ".join((config.THESIS / "ch6.typ").read_text().split())
    for claim in (
        (
            "With the day dropped, Shanghai adjusts at both frequencies and neither "
            "Brent nor WTI does"
        ),
        "With it kept, the weekly cell has Shanghai not adjusting and WTI adjusting",
        "the daily cell has all three series adjusting at 5 per cent",
    ):
        assert claim in prose, f"ch6 no longer says: {claim}"
    rows = [
        r for r in table_rows("T22_vecm_prewar.csv") if r["headline"].lower() == "true"
    ]
    # One cell per frequency and calendar, three series each, dollars only.
    assert {r["transform"] for r in rows} == {"USD levels"}
    assert len(rows) == 12
    adjusts = {}
    for r in rows:
        lr, t = float(r["lr_p"]) < 0.05, float(r["alpha_p"]) < 0.05
        assert lr == t, (r["frequency"], r["calendar"], r["series"])
        adjusts[(r["frequency"], r["calendar"], r["series"])] = lr
    kept, dropped = "Nulls preserved", "Nulls preserved, day dropped"
    sc = "Shanghai SC, USD"
    assert adjusts == {
        ("Daily", dropped, "Brent"): False,
        ("Daily", dropped, sc): True,
        ("Daily", dropped, "WTI"): False,
        ("Weekly", dropped, "Brent"): False,
        ("Weekly", dropped, sc): True,
        ("Weekly", dropped, "WTI"): False,
        ("Weekly", kept, sc): False,
        ("Weekly", kept, "WTI"): True,
        ("Weekly", kept, "Brent"): False,
        ("Daily", kept, "Brent"): True,
        ("Daily", kept, sc): True,
        ("Daily", kept, "WTI"): True,
    }


def test_the_reconciliation_claims_in_the_results_prose_hold():
    """ch6 says Shanghai adjusts in all the short-sample cells; that the exceptions
    are the one weekly replication-sample cell that keeps 20 April 2020, at every
    fixed order; that removing the day restores Shanghai and silences WTI, while
    keeping it makes WTI adjust; that changing the frequency, the sample or the
    panel convention alone changes no verdict; that WTI adjusts in the daily cells on
    the short sample and both it and Brent in the daily cell that holds the day; and
    that before the day the third calendar repeats the second. Each is typed prose
    about generated data, so a new vintage that breaks one fails here.
    """
    n = published()
    rows = table_rows("T10_alpha_reconciliation.csv")
    sc = "Shanghai SC, USD"
    fixed = {0, 1, 2}
    day_kept = ("Weekly", "Replication", "Nulls preserved")

    def cell(r):
        return (r["frequency"], r["sample"], r["calendar"])

    shanghai = [r for r in rows if r["series"] == sc and int(r["k_ar_diff"]) in fixed]
    distinct = [
        r
        for r in shanghai
        if not (
            r["sample"] == "Early" and r["calendar"] == "Nulls preserved, day dropped"
        )
    ]
    adjusts = [r for r in distinct if float(r["lr_p"]) < 0.05]
    assert n["reconcile_fixed_cells"] == len(distinct)
    assert n["reconcile_sc_fixed"] == len(adjusts)
    early = [r for r in distinct if r["sample"] == "Early"]
    assert n["reconcile_early_fixed"] == len(early)
    assert (
        n["reconcile_early_sc"]
        == len(early)
        == sum(float(r["lr_p"]) < 0.05 for r in early)
    )
    # "The exceptions are one cell, run at three orders".
    failing = {
        (cell(r), int(r["k_ar_diff"])) for r in distinct if float(r["lr_p"]) >= 0.05
    }
    assert failing == {(day_kept, k) for k in fixed}
    # The day is in the exception, and the only other cell that holds it is the daily
    # one on the same sample and calendar.
    holding = {cell(r) for r in rows if r["has_negative_day"] == "true"}
    assert holding == {day_kept, ("Daily", "Replication", "Nulls preserved")}

    def at_headline(series, **where):
        (row,) = [
            r
            for r in rows
            if r["headline"] == "true"
            and r["series"] == series
            and all(r[k] == v for k, v in where.items())
        ]
        return row

    weekly = {"frequency": "Weekly", "sample": "Replication"}
    kept = {**weekly, "calendar": "Nulls preserved"}
    dropped = {**weekly, "calendar": "Nulls preserved, day dropped"}
    # "WTI ... appears to adjust significantly"; "WTI no longer adjusts".
    assert float(at_headline("WTI", **kept)["lr_p"]) < 0.05
    assert float(at_headline("WTI", **dropped)["lr_p"]) >= 0.05
    assert float(at_headline(sc, **dropped)["lr_p"]) < 0.05
    assert float(at_headline(sc, **kept)["lr_p"]) >= 0.05
    assert n["reconcile_p_sc_wk_kept"] == pytest.approx(
        float(at_headline(sc, **kept)["lr_p"])
    )
    # "changes the verdict in none of N pairs ... for each".
    assert (
        n["reconcile_pairs_frequency"]
        == n["reconcile_pairs_sample"]
        == n["reconcile_pairs_padding"]
    )
    assert (
        n["reconcile_flips_frequency"]
        == n["reconcile_flips_sample"]
        == n["reconcile_flips_padding"]
        == 0
    )
    assert n["reconcile_flips_day"] == len(failing) == 3
    # "WTI adjusts in the daily cells on the short sample, and both do in the daily
    # cell that holds the day".
    for calendar in ("Forward-filled", "Nulls preserved"):
        early_daily = {"frequency": "Daily", "sample": "Early", "calendar": calendar}
        assert float(at_headline("WTI", **early_daily)["lr_p"]) < 0.05
    daily_kept = {
        "frequency": "Daily",
        "sample": "Replication",
        "calendar": "Nulls preserved",
    }
    assert float(at_headline("Brent", **daily_kept)["lr_p"]) < 0.05
    assert float(at_headline("WTI", **daily_kept)["lr_p"]) < 0.05
    # "Neither Brent nor WTI adjusts significantly in N of the M cells".
    headline_cells = {
        cell(r)
        for r in rows
        if r["headline"] == "true"
        and not (
            r["sample"] == "Early" and r["calendar"] == "Nulls preserved, day dropped"
        )
    }
    quiet = sum(
        all(
            float(at_headline(s, frequency=f, sample=sm, calendar=c)["lr_p"]) >= 0.05
            for s in ("Brent", "WTI")
        )
        for f, sm, c in headline_cells
    )
    assert n["reconcile_cells"] == len(headline_cells)
    assert n["reconcile_others_cells"] == quiet
    # "Before 2020 the last two are the same rows".
    for frequency in ("Daily", "Weekly"):
        pair = [
            [
                r["alpha"]
                for r in rows
                if r["frequency"] == frequency
                and r["sample"] == "Early"
                and r["calendar"] == calendar
                and r["headline"] == "true"
            ]
            for calendar in ("Nulls preserved", "Nulls preserved, day dropped")
        ]
        assert pair[0] == pair[1] and pair[0]


def test_the_reconciliation_checks_claims_in_the_results_prose_hold():
    """ch6 says: Shanghai is significant at 5 per cent in every Di-setting test at
    rank two and the other two series in none, on the same number of rows as T10's
    short daily padded cell; that leaving out each week leaves it significant only
    for the negative day's, and that no other week lifts its coefficient above
    the one quoted; that the dummies leave Shanghai significant and the other two
    not; that WTI's coefficient is above one and its weight in the vector more
    negative with the day; and the rank counts, which add up to the distinct runs.
    """
    n = published()
    checks = table_rows("T23_alpha_robustness.csv")
    t10 = table_rows("T10_alpha_reconciliation.csv")
    sc, others = "Shanghai SC, USD", ("Brent", "WTI")

    di = [r for r in checks if r["check"] == "Di setting" and r["rank"] == "2"]
    assert {int(r["k_ar_diff"]) for r in di} == {0, 1, 2, 3}
    assert all(float(r["lr_p"]) < 0.05 for r in di if r["series"] == sc)
    assert all(float(r["lr_p"]) >= 0.05 for r in di if r["series"] in others)
    daily_padded = {
        r["nobs"]
        for r in t10
        if (r["frequency"], r["sample"], r["calendar"])
        == ("Daily", "Early", "Forward-filled")
    }
    assert daily_padded == {str(int(n["reconcile_di_n"]))}

    loo = [r for r in checks if r["check"] == "leave one out"]
    significant = [r for r in loo if float(r["lr_p"]) < 0.05]
    assert [r["dropped_date"] for r in significant] == [n["wti_negative_settlement"]]
    kept_weeks = [
        r
        for r in t10
        if (r["frequency"], r["sample"], r["calendar"])
        == ("Weekly", "Replication", "Nulls preserved")
        and r["headline"] == "true"
        and r["series"] == sc
    ]
    assert len(loo) == int(kept_weeks[0]["nobs"]) == n["reconcile_n_wk_kept"]
    assert (
        max(float(r["alpha"]) for r in loo if r not in significant)
        == n["reconcile_loo_alpha_other_max"]
    )

    dummy = [r for r in checks if r["check"] == "impulse dummy"]
    assert all(float(r["lr_p"]) < 0.05 for r in dummy if r["series"] == sc)
    assert all(float(r["lr_p"]) >= 0.05 for r in dummy if r["series"] in others)

    assert n["reconcile_alpha_wti_wk_kept"] > 1
    assert n["reconcile_beta_wti_wk_kept"] < n["reconcile_beta_wti_wk_dropped"] < 0

    pairs = [n[f"reconcile_rank_{r}_pairs"] for r in (1, 2, 3)]
    assert sum(pairs) == n["reconcile_specs"]
    assert n["reconcile_rank1_fixed_sc"] == n["reconcile_rank1_fixed"]
    assert n["reconcile_cells_sc_all"] == n["reconcile_cells"] - 1
    ranks = {
        (r["frequency"], r["sample"], r["calendar"]): r["johansen_rank"]
        for r in t10
        if r["headline"] == "true" and r["series"] == sc
    }
    early_trimmed = {
        (f, "Early", "Nulls preserved, day dropped") for f in ("Daily", "Weekly")
    }
    shown = [v for k, v in ranks.items() if k not in early_trimmed]
    assert shown.count("1") == n["reconcile_rank1_cells"]


def test_the_arm_and_inference_claims_in_the_results_prose_hold():
    """ch6 says: in logarithms every run on the short sample and every daily run is
    significant and the exceptions are weekly replication-sample runs; in yuan the
    exceptions are runs of the day-bearing weekly cell and of the weekly short-sample
    cell with our calendar below two lagged differences; at three lagged differences
    the day-bearing cell splits as at the others; the bootstrap with independent
    resampling gives the chi-squared verdict in every cell, with larger p-values in the
    weekly cells, and the block length sets a larger median than independent
    resampling in every cell. Each is typed prose about generated data.
    """
    n = published()
    rows = table_rows("T23_alpha_robustness.csv")
    ours, _, trimmed = (
        "Nulls preserved",
        "Forward-filled",
        "Nulls preserved, day dropped",
    )

    def significant(r):
        return float(r["lr_p"]) < 0.05

    logs = [
        r
        for r in rows
        if r["check"] == "logarithms" and r["series"] == "Shanghai SC, USD"
    ]
    failing = [r for r in logs if not significant(r)]
    assert len(logs) == n["reconcile_logs_runs"]
    assert len(logs) - len(failing) == n["reconcile_logs_sc"]
    assert {(r["frequency"], r["sample"]) for r in failing} == {
        ("Weekly", "Replication")
    }
    assert all(r["sample"] != "Early" and r["frequency"] != "Daily" for r in failing)

    yuan = [
        r for r in rows if r["check"] == "yuan" and r["series"] == "Shanghai SC, CNY"
    ]
    failing = [r for r in yuan if not significant(r)]
    assert len(yuan) == n["reconcile_yuan_runs"]
    assert len(yuan) - len(failing) == n["reconcile_yuan_sc"]
    day_cell = {(r["frequency"], r["sample"], r["calendar"]) for r in failing} >= {
        ("Weekly", "Replication", ours)
    }
    short_cell = [
        r
        for r in failing
        if (r["frequency"], r["sample"], r["calendar"]) == ("Weekly", "Early", ours)
    ]
    assert day_cell and short_cell
    assert all(int(r["k_ar_diff"]) < 2 for r in short_cell)
    assert all(
        (r["frequency"], r["sample"], r["calendar"])
        in {("Weekly", "Replication", ours), ("Weekly", "Early", ours)}
        for r in failing
    )

    k3 = {
        (r["calendar"], r["series"]): float(r["lr_p"])
        for r in rows
        if r["check"] == "order three"
    }
    assert k3[(ours, "Shanghai SC, USD")] >= 0.05 > k3[(trimmed, "Shanghai SC, USD")]
    assert k3[(ours, "WTI")] < 0.05 <= k3[(trimmed, "WTI")]

    boot = [r for r in rows if r["check"] == "bootstrap"]
    assert len(boot) == n["reconcile_boot_cells"]
    assert all(
        (float(r["boot_p_iid"]) < 0.05) == (float(r["lr_p"]) < 0.05) for r in boot
    )
    assert sum(float(r["boot_p"]) < 0.05 for r in boot) == n["reconcile_boot_sig"]
    assert n["reconcile_boot_sig"] < n["reconcile_boot_iid_sig"]
    weekly = [r for r in boot if r["frequency"] == "Weekly" and float(r["lr_p"]) < 0.05]
    assert all(float(r["boot_p_iid"]) > float(r["lr_p"]) for r in weekly)
    assert all(float(r["boot_med"]) > float(r["boot_med_iid"]) for r in boot)
    assert n["reconcile_boot_draws"] == config.N_BOOT
    assert n["reconcile_boot_block"] == config.BLOCK
    weekly_kept = next(
        r
        for r in boot
        if (r["frequency"], r["sample"], r["calendar"])
        == ("Weekly", "Replication", ours)
    )
    assert n["reconcile_boot_iid_p_kept"] == pytest.approx(
        float(weekly_kept["boot_p_iid"])
    )

    res = [r for r in rows if r["check"] == "residuals"]
    assert len(res) == n["reconcile_resid_series"]
    assert sum(float(r["lb_p"]) < 0.05 for r in res) == n["reconcile_resid_lb"]
    assert sum(float(r["arch_p"]) < 0.05 for r in res) == n["reconcile_resid_arch"]


def test_every_table_file_named_in_code_notebooks_and_typst_exists():
    """A renamed table must not leave a stale name behind in a place no other test reads.

    Renaming the pre-war and robustness tables to T22 and T23 left notebook 09
    reading the old robustness file name, which no longer existed; nothing ran the
    notebook, so nothing noticed. This scans the sources that name a table file
    and requires each name to be a file in `reports/thesis/tables/`.
    """
    sources = [
        *config.ROOT.glob("src/**/*.py"),
        *config.ROOT.glob("tests/**/*.py"),
        *config.ROOT.glob("notebooks/*.ipynb"),
        *config.ROOT.glob("reports/thesis/*.typ"),
    ]
    existing = {p.name for p in config.TABLES.glob("T[0-9][0-9]_*.csv")}
    named = {
        (p.name, name)
        for p in sources
        for name in re.findall(r"T[0-9]{2}_[a-z0-9_]+\.csv", p.read_text("utf-8"))
    }
    assert {pair for pair in named if pair[1] not in existing} == set()


def test_the_break_dates_claims_in_the_results_prose_hold():
    """ch6's Break Dates section, and the checks moved from it to Appendix B, type claims about generated data that the keys and tables it
    quotes do not carry: that the first break of the daily cells is a roll date of both the Brent and the Shanghai
    contracts and the second of the weekly cells the day WTI settled below zero; that only the 5 per
    cent search puts a break near an event, one in each cell; that the daily pseudo-closure dates
    as large as the real one form one episode; that the SC rolls from the closure all have gaps upwards; and that WTI
    carries at least Shanghai's weight in the spread. A new vintage that breaks one fails here and not
    in the manuscript, and so does a rewording that drops the sentence. The section was cut to its
    page budget on 2026-10-27; the claims it no longer makes (the weekly Gregory-Hansen statistic
    against the daily one, the criterion's use of nearly all five breaks, the weekly placebo
    episode) are not pinned.
    """
    nums = published()
    prose = " ".join(
        " ".join((config.THESIS / name).read_text().split())
        for name in ("ch6.typ", "appb.typ")
    )
    for claim in (
        "is a roll date of both the Brent and the Shanghai contracts",
        "are the day on which WTI settled below zero",
        "one episode",
        "all in the same direction",
    ):
        assert claim in prose, f"ch6 no longer says: {claim}"
    daily = nums["bp_head_daily_t05_dates"].split(",")
    weekly = nums["bp_head_weekly_t05_dates"].split(",")
    t25 = table_rows("T25_break_comparison.csv")
    bp = [r for r in t25 if r["method"] == "Bai-Perron"]
    assert any(
        r["break_date"] == daily[0]
        and r["roll_series"] == "BZ=F"
        and r["roll_days"] == "0"
        for r in bp
    )
    assert any(
        r["series"] == "SC" and daily[0] in (r["roll_date"], r["window_start"])
        for r in table_rows("T02_roll_dates.csv")
    )
    assert weekly[1] == config.WTI_NEGATIVE_SETTLEMENT
    assert {r["trim"] for r in bp if r["near_event"] == "true"} == {"0.05"}
    assert nums["bc_bp_near_event"] == nums["bp_cells_t05"]

    span = dt.date.fromisoformat(nums["cl_placebo_last_daily"]) - dt.date.fromisoformat(
        nums["cl_placebo_first_daily"]
    )
    assert span.days < 200
    for tag in ("daily", "weekly"):
        assert nums[f"bp_spread_{tag}_wti"] >= nums[f"bp_spread_{tag}_sc"]

    gaps = [
        float(r["roll_gap_pct"])
        for r in table_rows("T02_roll_dates.csv")
        if r["series"] == "SC" and r["roll_date"] >= config.BREAK
    ]
    assert len(gaps) == nums["cc_rolls_after"] + 1 and all(g > 0 for g in gaps)


#: Which sibling packages each `src` package may import, in the order of the data flow.
LAYERS = {
    "common": set(),
    "ingest": {"common"},
    "description": {"common"},
    "cointegration": {"common"},
    "breaks": {"common", "ingest", "description", "cointegration"},
    "tar": {"common", "cointegration"},
    "robustness": {"common", "ingest", "cointegration", "breaks"},
    "risk": {"common", "cointegration"},
}


def imported_packages(path) -> set[str]:
    """The `src` sub-packages a file imports from, however the import is spelled."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module:
            parts = node.module.split(".")
            if parts[0] == "src" and len(parts) > 1:
                found.add(parts[1])
            elif node.module == "src":
                found |= {a.name for a in node.names}
        elif isinstance(node, ast.Import):
            found |= {
                a.name.split(".")[1] for a in node.names if a.name.startswith("src.")
            }
    return found & set(LAYERS)


def test_src_packages_import_only_from_the_layers_below_them():
    """ARCHITECTURE.md section 9: a package imports only from itself and the ones the map lists.

    Pinned because the split into packages is only worth having while it stays acyclic.
    Without this, one convenient import from `breaks` into `ingest` is enough to make the
    packages a folder layout rather than a dependency order.
    """
    src = config.ROOT / "src"
    assert {p.name for p in src.glob("*.py")} == {"__init__.py", "run_all.py"}
    assert {
        p.name for p in src.iterdir() if p.is_dir() and p.name != "__pycache__"
    } == set(LAYERS)
    breaches = [
        f"{path.relative_to(config.ROOT)} imports {sorted(used - LAYERS[package] - {package})}"
        for package in LAYERS
        for path in sorted((src / package).glob("*.py"))
        if (used := imported_packages(path)) - LAYERS[package] - {package}
    ]
    assert not breaches, "\n".join(breaches)


def test_module_map_states_the_layers_the_import_test_enforces():
    """The "May import" column of ARCHITECTURE.md's module map is `LAYERS`, package by package.

    The map is what a reader consults before adding an import, and `LAYERS` is
    what the test above enforces; the two must not drift apart.
    """
    documented = {
        path.removeprefix("src/").strip("/"): set(re.findall(r"`(\w+)`", imports))
        for path, _, imports in MAP_ROW.findall(read("ARCHITECTURE.md"))
        if path.startswith("src/") and path != "src/"
    }
    assert documented == LAYERS


def test_every_test_file_sits_in_the_folder_of_the_module_it_tests():
    """ARCHITECTURE.md section 16: `tests/<package>/test_<module>.py` tests `<package>/<module>.py`.

    Pinned so the folders stay a mirror of `src/` and `core_lib/` and not a second place to
    look things up. A file at the top is allowed only if it belongs to no package, and test
    names must be unique because the folders carry no `__init__.py`.
    """
    tests = config.ROOT / "tests"
    top = {p.name for p in tests.glob("*.py")}
    assert top == {
        "simulated.py",
        "test_repo.py",
        "test_run_all.py",
        "test_simulated.py",
        "test_thesis_pdf.py",
    }
    homeless = []
    for folder in sorted(
        p for p in tests.iterdir() if p.is_dir() and p.name != "__pycache__"
    ):
        home = config.ROOT / (
            "core_lib" if folder.name == "core_lib" else f"src/{folder.name}"
        )
        assert home.is_dir(), f"tests/{folder.name} mirrors nothing"
        homeless += [
            f"tests/{folder.name}/{p.name}"
            for p in sorted(folder.glob("*.py"))
            if not (home / f"{p.name.removeprefix('test_')}").exists()
        ]
    assert not homeless, f"test files with no module beside them: {homeless}"
    names = [p.name for p in tests.rglob("test_*.py")]
    assert len(names) == len(set(names))


def test_the_2022_validation_claims_in_the_results_prose_hold():
    """ch6's validation subsection makes claims that the keys and tables it quotes do not carry, and states
    two published sample sizes. Pinned so that a new vintage that breaks one fails here and not in the
    manuscript, and so does a rewording that drops the sentence:

    - the 90 per cent interval of both daily dollar breaks at 15 and 10 per cent trimming holds the date,
      and both are the same distance from it, since the prose gives one number for the two;
    - every daily cell in yuan has a break before the invasion, within the window;
    - the weekly headline cell has no break within the window at any trimming, and no Gregory-Hansen
      specification dates one within it;
    - the 5 per cent dollar cell misses 2022. That 5 per cent is the only trimming that sees the 2026
      closure is a claim of the Break Dates section and is pinned in the test of that section;
    - the lag that reproduces Table 2 and the lagged differences that reproduce Table 3 are the constants
      the prose quotes as keys, the lag of the search is said to have been found by matching, the
      published sample sizes are 1,514 and 939, and the three trace statistics, whose sequential rule
      gives rank one, are reproduced where the published critical values are not.
    """
    prose = " ".join((config.THESIS / "ch6.typ").read_text().split())
    for claim in (
        "the 90 per cent interval of both holds the date",
        "among them every daily cell in yuan,",
        'the weekly headline cell has none within #num("bc_near_days") days at any trimming',
        'No Gregory--Hansen specification dates a break within #num("bc_near_days") days of the invasion',
        'At a lag of #num("v22_lags") in all three tests',
        "though that lag was found by searching for the one that reproduces their level statistics",
        "their three trace statistics are reproduced as well",
        'no lag from 0 to #num("v22_baseline_lag_max") reproduces them together',
        "1,514 rows through the day of the invasion and 939 after it",
        "their critical values are not the asymptotic ones used here",
    ):
        assert claim in prose, f"ch6 no longer says: {claim}"
    t13 = table_rows("T13_validation_dates.csv")
    bp = [r for r in t13 if r["method"] == "Bai-Perron"]
    daily_usd = {
        r["trim"]: r
        for r in bp
        if (r["frequency"], r["calendar"], r["currency"])
        == ("Daily", "Nulls preserved", "USD")
    }
    for trim in ("0.15", "0.1"):
        assert daily_usd[trim]["holds"] == "true" and daily_usd[trim]["near"] == "true"
    assert daily_usd["0.15"]["distance_days"] == daily_usd["0.1"]["distance_days"]
    assert daily_usd["0.05"]["near"] == "false", (
        "the finest trimming misses 2022 in the headline cell"
    )
    yuan = [r for r in bp if r["frequency"] == "Daily" and r["currency"] == "CNY"]
    assert len(yuan) == 6 and all(
        r["near"] == "true" and -6 <= int(r["distance_days"]) <= -2 for r in yuan
    )
    weekly = [
        r
        for r in bp
        if (r["frequency"], r["calendar"], r["currency"])
        == ("Weekly", "Nulls preserved", "USD")
    ]
    assert len(weekly) == 3 and all(r["near"] == "false" for r in weekly)
    gh = [r for r in t13 if r["method"] == "Gregory-Hansen"]
    assert len(gh) == 4 and all(float(r["near_share"]) == 0 for r in gh)

    from src.breaks import validation_2022 as v

    assert (v.LAGS, v.JOHANSEN_LAGS, list(v.BASELINE_LAGS)) == (7, 2, list(range(9)))
    assert (v.PUBLISHED_SAMPLE["before"], v.PUBLISHED_SAMPLE["after"]) == (1514, 939)
    t30 = table_rows("T30_validation_replication.csv")
    trace = [r for r in t30 if r["table"] == "Table 3" and r["grid"] == "false"]
    ours = {(r["quantity"], r["series"]): float(r["ours"]) for r in trace}
    assert all(r["reproduced"] == "true" for r in trace if r["quantity"] == "trace")
    assert all(
        r["reproduced"] == "false"
        for r in trace
        if r["quantity"] == "5% critical value"
    )
    assert ours[("trace", "r <= 0")] > ours[("5% critical value", "r <= 0")]
    assert ours[("trace", "r <= 1")] < ours[("5% critical value", "r <= 1")], (
        "the rule stops at rank one"
    )


def test_the_main_result_draft_quotes_the_published_numbers():
    """`docs/plan/main_result.md` types the numbers behind each clause of the one-sentence result in a
    table between two markers. Each must equal its key in `numbers.json` at the digits written, so a
    rebuild that moves one fails here and not in the sentence; the figures the sentence itself
    quotes must be the table's; and each claim it makes about the delays (every delay, some delays,
    not the headline one) must still follow from the keys, so a rebuild cannot leave it stale. The
    wording rule it cites must be in Chapter 1, where the thesis commits to it."""
    text = read("docs/plan/main_result.md")
    block = text.split("<!-- keys:start -->")[1].split("<!-- keys:end -->")[0]
    nums = published()
    rows = {}
    for line in block.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[1].startswith("`"):
            rows[cells[1].strip("`")] = cells[2]
    assert len(rows) >= 15
    for key, written in rows.items():
        digits = len(written.split(".")[1]) if "." in written else 0
        assert round(nums[key], digits) == float(written), f"{key}: {written}"
    sentence = " ".join(
        line.lstrip("> ").strip() for line in text.splitlines() if line.startswith("> ")
    )
    for key in (
        "head_alpha_pre_daily",
        "head_alpha_post_daily",
        "head_z_daily",
        "head_p_daily",
    ):
        assert rows[key] in sentence, (
            f"the sentence no longer quotes {key} as {rows[key]}"
        )
    claims = {
        "at every delay": nums["tarpost_higher"] == nums["tarpost_delays"],
        "holds at some delays": nums["tarpost_claim"] > 0,
        "not at the headline one": nums["tarpost_claim_headline"] == 0,
    }
    for phrase, holds in claims.items():
        assert phrase not in sentence or holds, (
            f"the sentence says '{phrase}' and the keys no longer bear it out"
        )
    thesis = " ".join(read("reports/thesis/ch1.typ").split())
    assert "not detectable in this sample" in thesis
    assert "pre-registered wording" not in text


def test_the_post_break_vecm_claims_in_the_thesis_prose_hold():
    """ch6's section on the error-correction model after the closure is the headline result, and it
    makes claims that the keys it quotes do not carry. Each is pinned to the table that shows it, so a
    new vintage that breaks one fails here and not in the manuscript, and so does a rewording that
    drops the sentence:

    - the rank is lower after the closure on both panels, and the headline test, its bootstrap checks
      and the likelihood-ratio test of zero adjustment do not reject, in dollars and in yuan;
    - every series adjusts before the closure; after it Shanghai and Brent do not and WTI does;
    - Shanghai's coefficient in the vector is large before the closure and near zero after it, and the
      vector held at its pre-war value still does not reject;
    - every daily specification that rejects has fewer than two lagged differences, none with two or
      more does, two others sit at the margin, and no weekly one rejects;
    - the data do not show the spread slower after the closure, the half-life intervals overlap, and
      overlap is not read as equality;
    - the pairs with Shanghai are rejected after the closure, Brent and WTI before it and not after;
    - no date is typed in the section.
    """
    ch6 = " ".join((config.THESIS / "ch6.typ").read_text().split())
    section = ch6[
        ch6.index("== The Error-Correction Model After the Closure") : ch6.index(
            "== The Adjustment Through Time"
        )
    ]
    for claim in (
        "In the headline specification the adjustment of Shanghai crude is not detectably lower after the closure",
        "The rank is lower after the closure",
        "after it at the headline order (@tab-postbreak-model), and the weekly panel gives",
        "estimated with one relation imposed in each window whatever the trace test finds",
        "is that of the replication, which was itself chosen after a preliminary run",
        "and neither criterion selects it here",
        "The two specifications at the margin are the Schwarz order after the closure and the Akaike order",
        "it is a description and not a test",
        "so the test does not reject at 5 per cent",
        "By the rule fixed in advance the fall is not detectable in this sample, which is not the same as no change",
        "so that a window this short cannot reliably tell a fall to zero from no fall at all",
        "In the window before the closure every series adjusts to the relation",
        "the coefficients of Shanghai and of Brent are not distinguishable from zero and that of WTI is",
        "No statement is made about the direction of adjustment across the two windows, because the vector differs",
        "All of them use fewer than two lagged differences, and none of the specifications with two or more does",
        "none is the headline, and two of the others lie at the margin of rejection",
        "The rows are not corrected for the number of specifications tried, and none is picked",
        "The data do not show the spread correcting more slowly after the closure",
        "Overlapping intervals do not show that the two half-lives are equal",
        "The two systems are not the same system in other units",
        "None of this is read as fragmentation",
    ):
        assert claim in section, f"ch6 no longer says: {claim}"
    assert not re.search(
        r"\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) 20\d\d\b",
        section,
    ), "a date is typed in the section; use #longdate"
    nums = published()
    assert nums["split_rank_post_daily"] < nums["split_rank_pre_daily"]
    assert nums["split_rank_post_weekly"] < nums["split_rank_pre_weekly"]
    assert nums["split_rank_ra_post_weekly"] == 0 and nums["split_thin_post_weekly"] > 0
    for key in (
        "head_p_daily",
        "head_boot_p_daily",
        "head_boot_p_iid_daily",
        "head_alpha_post_lr_p_daily",
        "head_alpha_post_boot_p_daily",
        "head_common_p_daily",
        "head_p_cny_daily",
    ):
        assert nums[key] > 0.05, key
    assert nums["head_rejected_weekly"] == 0
    assert (
        nums["head_rejected_cny_daily"] == 0 and nums["head_rejected_cny_weekly"] == 0
    )
    assert abs(nums["head_alpha_pre_cny_daily"]) < 1.96 * nums["head_se_pre_cny_daily"]
    assert nums["head_alpha_pre_daily"] > 1.96 * nums["head_se_pre_daily"]
    common, pre = nums["head_common_alpha_post_daily"], nums["head_alpha_pre_daily"]
    assert abs(common) < 1.96 * nums["head_common_se_post_daily"]
    assert abs(common - pre) < 1.96 * nums["head_common_se_post_daily"]
    t15 = [
        r
        for r in table_rows("T15_vecm_pre_post.csv")
        if r["frequency"] == "Daily"
        and r["currency"] == "USD"
        and r["calendar"] == "Nulls preserved"
        and r["headline"] == "true"
    ]
    lr_p = {(r["window"], r["series"]): float(r["lr_p"]) for r in t15}
    for series in ("Brent", "Shanghai SC, USD", "WTI"):
        assert lr_p["Pre-war", series] < 0.05
    assert (
        lr_p["Post-break", "Brent"] > 0.05
        and lr_p["Post-break", "Shanghai SC, USD"] > 0.05
    )
    assert lr_p["Post-break", "WTI"] < 0.05
    t31 = [r for r in table_rows("T31_headline_test.csv") if r["currency"] == "USD"]
    daily = [r for r in t31 if r["frequency"] == "Daily"]
    weekly = [r for r in t31 if r["frequency"] == "Weekly"]
    rejecting = [r for r in daily if r["reject"] == "true"]
    assert len(rejecting) == nums["head_rejected_daily"] == 5
    assert all(int(r["k_ar_diff"]) < 2 for r in rejecting)
    assert not any(r["reject"] == "true" for r in daily if int(r["k_ar_diff"]) >= 2)
    margin = [
        r for r in daily if r["reject"] == "false" and 0.045 < float(r["p"]) < 0.055
    ]
    assert len(margin) == 2 and not any(
        r["headline"] == "true" for r in rejecting + margin
    )
    assert not any(r["reject"] == "true" for r in weekly)
    held = [r for r in daily if r["reject_c"] == "true"]
    assert len(held) == 2 and all(int(r["k_ar_diff"]) < 2 for r in held)
    assert sum(r["thin_post"] == "true" for r in weekly) >= 1
    head = next(r for r in daily if r["headline"] == "true")
    assert (
        abs(float(head["beta_sc_pre"])) > 0.2 and abs(float(head["beta_sc_post"])) < 0.1
    )
    assert nums["head_half_life_post_daily"] < nums["head_half_life_pre_daily"]
    assert nums["head_half_life_lo_post_daily"] <= nums["head_half_life_hi_pre_daily"]
    assert nums["head_half_life_lo_pre_daily"] <= nums["head_half_life_hi_post_daily"]
    for key in ("lop_p_brent_shanghai_post_daily", "lop_p_shanghai_wti_post_daily"):
        assert nums[key] < 0.05, key
    assert nums["lop_p_brent_wti_pre_daily"] < 0.05 < nums["lop_p_brent_wti_post_daily"]
    cell = [
        r
        for r in table_rows("T15_vecm_pre_post.csv")
        if r["frequency"] == "Daily"
        and r["currency"] == "USD"
        and r["calendar"] == "Nulls preserved"
        and r["transform"] == "USD levels"
        and r["series"].startswith("Shanghai")
    ]

    def pick(window, criterion):
        (row,) = [
            r
            for r in cell
            if r["window"] == window and r[f"{criterion}_selected"] == "true"
        ]
        return int(row["k_ar_diff"])

    picks = {
        (w, c): pick(w, c) for w in ("Pre-war", "Post-break") for c in ("sic", "aic")
    }
    assert int(head["k_ar_diff"]) not in picks.values()
    assert picks["Pre-war", "aic"] == picks["Post-break", "aic"]
    levels_kept = [
        r
        for r in daily
        if r["transform"] == "USD levels" and r["pre_calendar"] == "Nulls preserved"
    ]
    assert picks["Pre-war", "sic"] not in {int(r["k_ar_diff"]) for r in levels_kept}
    assert {int(r["k_ar_diff"]) for r in margin} == {
        picks["Post-break", "sic"],
        picks["Pre-war", "aic"],
    }


def test_the_rolling_adjustment_claims_in_the_thesis_prose_hold():
    """ch6's section on the adjustment through time makes claims that the keys it quotes do not
    carry, so a new vintage that breaks one fails here and not in the manuscript, and so does a
    rewording that drops the sentence:

    - the estimate varies widely before the war and the estimate after the closure lies inside
      that range in both arms, with at least one earlier window as low or lower;
    - the last window is the sample after the closure, so its estimate is the headline one;
    - the band of the last window holds the estimate of the whole pre-war window, in both arms,
      which is what "cannot tell a fall from the variation that is there without one" rests on;
    - no date is typed in the section.
    """
    ch6 = " ".join((config.THESIS / "ch6.typ").read_text().split())
    section = ch6[
        ch6.index("== The Adjustment Through Time") : ch6.index(
            "== The Band of Inaction"
        )
    ]
    for claim in (
        "the estimate for the sample after the closure lies within that variation",
        "have an estimate as low or lower",
        "These are descriptions and not tests",
        "so the figure is not read for a trend",
        "the last is the only one wholly after it, so the estimate after the closure is descriptive",
        "A window of this length cannot tell a fall in adjustment from the variation that is there without one",
        "and not in place of it",
        "does not support it (@sec-prewar)",
    ):
        assert claim in section, f"ch6 no longer says: {claim}"
    assert not re.search(
        r"\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) 20\d\d\b",
        section,
    ), "a date is typed in the section; use #longdate"
    nums = published()
    rows = table_rows("T34_alpha_rolling.csv")
    last = rows[-1]
    before = [
        r
        for r in rows
        if r["straddles_break"] == "false" and r["after_break"] == "false"
    ]
    assert (
        last["after_break"] == "true" and len(before) == nums["rolling_prewar_windows"]
    )
    for arm, tag in (("own", ""), ("fixed", "_fixed")):
        alphas = [float(r[f"alpha_{arm}"]) for r in before]
        assert min(alphas) < float(last[f"alpha_{arm}"]) < max(alphas)
        assert nums[f"rolling_prewar_below_last{tag}"] >= 1
        assert float(last[f"lo_{arm}"]) <= nums["head_alpha_pre_daily"]
        assert nums["head_alpha_pre_daily"] <= float(last[f"hi_{arm}"])
    own = [float(r["alpha_own"]) for r in before]
    assert max(own) - min(own) > 0.5
    assert nums["rolling_last_alpha"] == pytest.approx(
        nums["head_alpha_post_daily"], rel=1e-6
    )


def test_the_split_sample_and_threshold_method_claims_in_the_thesis_prose_hold():
    """ch5's split-sample section, its Weiner subsection and the end of its threshold section
    describe what the stages do. Each statement is pinned to the table that shows it, so a stage
    that changes fails here and not in the manuscript, and so does a rewording that drops one:

    - the rank after the closure is labelled descriptive and the rank before it is not, in both
      currencies, and some weekly post-closure specifications are flagged thin but not all;
    - the bootstrap checks of the headline test exist on the headline cells only, in dollars and in
      yuan, at two lagged differences with the negative day kept, and the common-vector arm exists
      in every row;
    - the law-of-one-price test is run in dollars only, on three pairs, with two degrees of freedom;
    - the post-break threshold is estimated on daily data only, with the bootstrap on the headline
      arm only, and no weekly threshold is estimated because the smaller outer regime is below the
      trimming share.
    """
    ch5 = " ".join((config.THESIS / "ch5.typ").read_text().split())
    for claim in (
        "so the rank found there is labelled descriptive wherever it is quoted",
        "is flagged as thin and reported, not dropped",
        "A second arm holds the vector of the earlier window",
        "does not depend on the units of Shanghai's price",
        "The headline cell in yuan has its own bootstrap checks of the same kind",
        "The test is run in dollars only",
        "chi-squared distribution with two degrees of freedom",
        "The bootstrap is run on the first arm only",
        "No threshold is estimated on weekly data after the closure",
        "Three limits remain, and the results are read within them",
        "The band is a description of how the spread behaved and not a measured cost of arbitrage",
        "is not described as a fragmentation of the market unless the threshold test also finds",
        "so the comparison is repeated at the vector of the earlier window",
        "The reliability condition makes a claim harder to reach",
        "is the dollar price multiplied by the exchange rate",
    ):
        assert claim in ch5, f"ch5 no longer says: {claim}"
    t14 = table_rows("T14_split_sample_johansen.csv")
    assert {r["currency"] for r in t14} == {"USD", "CNY"}
    assert all(r["descriptive"] == "true" for r in t14 if r["window"] == "Post-break")
    assert all(r["descriptive"] == "false" for r in t14 if r["window"] == "Pre-war")
    nums = published()
    assert 0 < nums["split_thin_post_weekly"] < nums["split_specs_post_weekly"]
    t31 = table_rows("T31_headline_test.csv")
    headline = [r for r in t31 if r["headline"] == "true"]
    assert {(r["currency"], r["frequency"]) for r in headline} == {
        (c, f) for c in ("USD", "CNY") for f in ("Daily", "Weekly")
    }
    assert {r["k_ar_diff"] for r in headline} == {"2"}
    assert {r["pre_calendar"] for r in headline} == {"Nulls preserved"}
    assert all(r["boot_p"] != "" for r in headline)
    assert all(r["boot_p"] == "" for r in t31 if r["headline"] != "true")
    assert all(r["alpha_post_c"] != "" for r in t31)
    t16 = table_rows("T16_lop_beta_restriction.csv")
    assert {r["currency"] for r in t16} == {"USD"} and {r["df"] for r in t16} == {"2"}
    assert {r["pair"] for r in t16} == {
        "Brent and Shanghai",
        "Brent and WTI",
        "Shanghai and WTI",
    }
    t32 = table_rows("T32_tar_postbreak.csv")
    assert {r["frequency"] for r in t32} == {"Daily"}
    assert {r["currency"] for r in t32} == {"USD", "CNY"}
    for r in t32:
        assert (r["lam_lo"] != "") == (r["arm"].startswith("Pre-war relation"))
    assert nums["tarpost_weekly_outer_min"] < 0.1 * nums["tarpost_weekly_nobs"]


def test_the_threshold_claims_in_the_thesis_prose_hold():
    """ch5's threshold section and ch6's band section make claims that the keys they quote do not
    carry. Pinned so that a new vintage that breaks one fails here and not in the manuscript, and so
    does a rewording that drops the sentence:

    - linearity is rejected at 5 per cent at every delay of both headline cells;
    - at the headline delay the slope inside the band does not reject a unit root and the slope outside
      it does, in both cells, but the outside slope does not reject at every delay;
    - the daily headline estimate is at the trimming bound and its independent interval is narrower than
      the blocked one, which is why the prose says the width is not a measure of precision;
    - some headline interval is unreliable and it is a weekly one, and the unit-root verdict of the spread
      is ambiguous in every cell;
    - the headline delay is fixed in advance and the second bootstrap is an analogue, as ch5 says.
    """
    ch6 = " ".join((config.THESIS / "ch6.typ").read_text().split())
    ch5 = " ".join((config.THESIS / "ch5.typ").read_text().split())
    for claim in (
        "Linearity is rejected at the 5 per cent level at every one of the",
        "does not reject a unit root",
        "How far that reading holds depends on the delay",
        "The daily interval from independent draws is narrow, but the estimate lies at the edge",
        "so its width is not a measure of precision",
        "is ambiguous under the pre-registered unit-root rule in all",
        "marked as not reliable",
        "do not give the cost of arbitrage in dollars",
    ):
        assert claim in ch6, f"ch6 no longer says: {claim}"
    for claim in (
        "it was fixed as the headline reading before any estimate was seen",
        "so the second is an analogue of theirs and not their own",
        "the larger of the two $p$-values",
    ):
        assert claim in ch5, f"ch5 no longer says: {claim}"
    rows = table_rows("T17_tar_prewar.csv")
    head = [r for r in rows if r["headline_cell"] == "true"]
    assert all(float(r["p_sup_wald"]) < 0.05 for r in head)
    for frequency in ("Daily", "Weekly"):
        first = next(
            r for r in head if r["frequency"] == frequency and r["headline_m"] == "true"
        )
        assert float(first["p_t_in"]) >= 0.05 and float(first["p_t_out"]) < 0.05
    nums = published()
    for tag in ("daily", "weekly"):
        assert nums[f"tar_{tag}_t_out_sig"] < nums[f"tar_{tag}_delays"]
    daily = next(
        r for r in head if r["frequency"] == "Daily" and r["headline_m"] == "true"
    )
    assert daily["at_bound"] == "true"
    independent = float(daily["lam_hi"]) - float(daily["lam_lo"])
    assert independent < float(daily["lam_hi_block"]) - float(daily["lam_lo_block"])
    unreliable = [r for r in head if r["lam_unreliable"] == "true"]
    assert unreliable and {r["frequency"] for r in unreliable} == {"Weekly"}
    assert nums["tar_ambiguous_cells"] == nums["tar_cells"]
    assert nums["tar_bound_specs"] > 0


def test_the_band_comparison_claims_in_the_thesis_prose_hold():
    """ch6's closing paragraphs on the band make claims that the keys they quote do not carry, so a
    new vintage that breaks one fails here and not in the manuscript, and so does a rewording that
    drops the sentence:

    - the yuan cell that drops the day has an interval that contains the headline estimate, the other
      two cells' independent intervals lie wholly outside it, and no interval of the four daily cells
      is unreliable;
    - the threshold after the closure is higher than before at every delay in both currencies, but in
      dollars the claim does not stand at the headline delay (its interval after the closure is
      unreliable) and in yuan it stands on independent draws only, on a thin lower outer regime;
    - the claim is weaker in yuan than in dollars, and the yuan spread is less dispersed;
    - the slope outside the band rejects a unit root after the closure at some delays but not all, in
      both currencies, which is what lets the prose decline to write fragmentation.
    """
    ch6 = " ".join((config.THESIS / "ch6.typ").read_text().split())
    for claim in (
        "lie wholly outside the headline interval",
        "that contains the headline estimate",
        "It does not say how far the threshold moves with the treatment of that day",
        "That reading is weakest at the headline delay",
        "does not stand at the headline delay on either",
        "it rests on a lower outer regime that holds only",
        "do not give the cost of arbitrage in dollars",
        "They are not read as a fragmentation of the market",
        "though not at the headline delay",
        "is as thin at each of them as at the headline delay",
        "The yuan estimates therefore cannot say whether the outer regime reverts",
        "per cent of the independent draws of the threshold run away",
    ):
        assert claim in ch6, f"ch6 no longer says: {claim}"
    band = ch6[ch6.index("== The Band of Inaction") :]
    assert "a proportion of" not in band
    assert not re.search(
        r"\b\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) 20\d\d\b",
        band,
    ), "a date is typed in the band section; use #longdate"
    nums = published()
    head = (nums["tar_daily_lo"], nums["tar_daily_hi"])
    usd_trimmed = (nums["tar_daily_usd_trimmed_lo"], nums["tar_daily_usd_trimmed_hi"])
    cny = (nums["tar_daily_cny_lo"], nums["tar_daily_cny_hi"])
    cny_trimmed = (nums["tar_daily_cny_trimmed_lo"], nums["tar_daily_cny_trimmed_hi"])
    assert usd_trimmed[1] < head[0] and cny[0] > head[1]
    assert cny_trimmed[0] <= nums["tar_daily_lam"] <= cny_trimmed[1]
    assert nums["tar_daily_usd_trimmed_unreliable"] == 0
    assert nums["tar_daily_cny_unreliable"] == 0
    assert nums["tar_daily_cny_trimmed_unreliable"] == 0
    daily = [r for r in table_rows("T17_tar_prewar.csv") if r["frequency"] == "Daily"]
    assert len(daily) == 40 and all(r["lam_unreliable"] == "false" for r in daily)
    assert nums["tarpost_higher"] == nums["tarpost_delays"]
    assert nums["tarpost_cny_higher"] == nums["tarpost_cny_delays"]
    assert nums["tarpost_claim_headline"] == 0 and nums["tarpost_unreliable_delays"] > 0
    assert nums["tarpost_cny_claim_headline"] == 1
    assert nums["tarpost_cny_claim_headline_block"] == 0
    assert nums["tarpost_cny_n_low"] < nums["tarpost_n_low"]
    assert nums["tarpost_cny_claim"] < nums["tarpost_claim"]
    assert nums["tarpost_cny_claim_block"] <= nums["tarpost_claim_block"]
    assert nums["tarpost_cny_spread_sd"] < nums["tarpost_spread_sd"]
    assert nums["tarpost_dropped_pct"] == pytest.approx(100 * nums["tarpost_dropped"])
    first = [
        r
        for r in table_rows("T32_tar_postbreak.csv")
        if r["arm"].startswith("Pre-war relation")
    ]

    def rejecting(currency):
        return [
            r for r in first if r["currency"] == currency and float(r["p_t_out"]) < 0.05
        ]

    at_one = {r["currency"]: r for r in first if r["m"] == "1"}
    usd, cny = rejecting("USD"), rejecting("CNY")
    assert float(at_one["USD"]["p_t_out"]) >= 0.05
    assert (
        len(usd) == nums["tarpost_t_out_sig"] and 0 < len(usd) < nums["tarpost_delays"]
    )
    assert any(float(r["rho_out"]) > -1 for r in usd)
    assert len(cny) == nums["tarpost_cny_t_out_sig"] > 0
    assert all(r["n_low"] == at_one["CNY"]["n_low"] for r in cny)
    assert sum(float(r["rho_out"]) < -1 for r in cny) >= 3


def test_the_review_claims_in_the_thesis_prose_hold():
    """ch6 reports what the review of the headline test found, and says in words some things its keys
    do not carry: that no arm rejects at the headline order, that every rejecting specification has
    residuals that are not white before the war, that the highest order is at the margin and does not
    reject, that moving the split rejects only away from the headline order, that no placebo draw is
    as low as the roll-day arm, and that dummies with the vector held leave the pre-war adjustment where
    it was. Each is pinned to the keys and to T35, so a rebuild that changes one fails here and not in the
    sentence that states it."""
    nums = published()
    rows = table_rows("T35_review_checks.csv")
    z_crit = 1.6449
    assert nums["review_lb_pre_headline"] < 0.05
    assert nums["review_resid_rejects"] == nums["review_resid_rejects_unclean"]
    assert nums["review_resid_clean_rejects"] == 0
    assert 1.6 < nums["review_highest_z"] < z_crit
    assert nums["review_main_z"] < z_crit
    assert nums["review_split_z_max"] < z_crit
    split = [r for r in rows if r["check"] == "split_date"]
    assert nums["review_split_rejects"] == sum(r["reject"] == "true" for r in split)
    assert nums["review_split_rejects"] > 0
    assert not [r for r in split if r["reject"] == "true" and r["k_ar_diff"] == "2"]
    for arm in "abcd":
        assert nums[f"review_roll_{arm}_z"] < z_crit, arm
    assert nums["review_placebo_share_at_or_below"] == 0
    assert nums["review_roll_a_alpha_pre"] < nums["review_placebo_alpha_pre_p05"]
    assert (
        abs(nums["review_roll_held_alpha_pre"] - nums["review_roll_none_alpha_pre"])
        < 0.01
    )
    assert abs(nums["review_roll_a_beta_pre"]) < abs(nums["review_roll_none_beta_pre"])
    assert nums["review_roll_held_alpha_post"] > nums["review_roll_none_alpha_post"]
    assert nums["review_roll_held_z"] < nums["review_roll_none_z"]
    assert nums["review_share_num_any"] < nums["review_share_rows_any"] + 0.05
    text = " ".join(read("reports/thesis/ch6.typ").split())
    assert "Ljung and Box, ten lags" in text
    assert "review_roll_a_z" in text and "review_placebo_draws" in text
