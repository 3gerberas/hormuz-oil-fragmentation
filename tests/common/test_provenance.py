"""Tests for the notebook staleness check (src.common.provenance), THS-73 / ADM-08.

Notebooks are committed with their outputs (D-052), so an output can outlive the numbers it showed.
Each notebook ends with a cell that prints `provenance.stamp(files, prefixes)`: a fingerprint of the
committed files and `numbers.json` keys it reads. The tests here prove that the fingerprint moves when
an input moves and only then, that a stale, unstamped, unexecuted or failed notebook is reported with a
reason, and that every committed notebook is current. The real notebooks are read as files; no test
reads `data/raw/` or `data/processed/`, and the synthetic ones live in `tmp_path`.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import config
from src.common import provenance

NOTEBOOKS = sorted(config.ROOT.glob("notebooks/*.ipynb"))
FILES = ["reports/thesis/tables/input_table.csv", "core_lib/method.py"]


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A tiny repository: two input files and a `numbers.json`, as `config` sees it."""
    (tmp_path / "reports/thesis/tables").mkdir(parents=True)
    (tmp_path / "core_lib").mkdir()
    (tmp_path / FILES[0]).write_text("a,b\n1,2\n")
    (tmp_path / FILES[1]).write_text("x = 1\n")
    write_numbers(tmp_path, {"desc_n": 10, "desc_sd": 0.5, "gh_n": 3})
    monkeypatch.setattr(config, "ROOT", tmp_path)
    monkeypatch.setattr(config, "TABLES", tmp_path / "reports/thesis/tables")
    return tmp_path


def write_numbers(root: Path, values: dict) -> None:
    (root / "reports/thesis/tables/numbers.json").write_text(json.dumps(values))


def notebook(
    stamp: str | None, *, executed=True, error=False, extra_stamp=False
) -> dict:
    """A minimal notebook whose last code cell printed `stamp`."""
    out = (
        [{"output_type": "stream", "name": "stdout", "text": [stamp + "\n"]}]
        if stamp
        else []
    )
    if error:
        out.append(
            {
                "output_type": "error",
                "ename": "AssertionError",
                "evalue": "",
                "traceback": [],
            }
        )
    cells = [
        {
            "cell_type": "code",
            "execution_count": 1 if executed else None,
            "source": ["1"],
            "outputs": [],
        },
        {
            "cell_type": "code",
            "execution_count": 2 if executed else None,
            "source": ["print()"],
            "outputs": out,
        },
    ]
    if extra_stamp:
        cells[0]["outputs"] = [
            {"output_type": "stream", "name": "stdout", "text": [stamp + "\n"]}
        ]
    return {"cells": cells}


def problems(nb: dict) -> list[str]:
    return provenance.problems(nb)


def test_the_fingerprint_moves_with_a_listed_file_and_not_with_an_unlisted_one(repo):
    before = provenance.fingerprint(FILES, ["desc_"])
    (repo / FILES[0]).write_text("a,b\n1,3\n")
    assert provenance.fingerprint(FILES, ["desc_"]) != before
    (repo / FILES[0]).write_text("a,b\n1,2\n")
    assert provenance.fingerprint(FILES, ["desc_"]) == before
    (repo / "core_lib/other.py").write_text("y = 2\n")
    assert provenance.fingerprint(FILES, ["desc_"]) == before


def test_the_fingerprint_moves_with_a_key_of_a_listed_family_and_not_with_another(repo):
    before = provenance.fingerprint(FILES, ["desc_"])
    write_numbers(repo, {"desc_n": 10, "desc_sd": 0.5, "gh_n": 4})
    assert provenance.fingerprint(FILES, ["desc_"]) == before
    write_numbers(repo, {"desc_n": 11, "desc_sd": 0.5, "gh_n": 4})
    assert provenance.fingerprint(FILES, ["desc_"]) != before
    write_numbers(repo, {"desc_n": 10, "desc_sd": 0.5, "gh_n": 3, "desc_new": 1})
    assert provenance.fingerprint(FILES, ["desc_"]) != before


def test_a_key_is_matched_by_prefix_so_one_family_may_name_a_whole_stage(repo):
    both = provenance.fingerprint(FILES, ["desc_", "gh_"])
    write_numbers(repo, {"desc_n": 10, "desc_sd": 0.5, "gh_n": 4})
    assert provenance.fingerprint(FILES, ["desc_", "gh_"]) != both
    assert provenance.fingerprint(FILES, ["gh_"]) != provenance.fingerprint(
        FILES, ["desc_"]
    )


def test_the_fingerprint_does_not_depend_on_the_order_the_inputs_are_listed_in(repo):
    assert provenance.fingerprint(FILES, ["gh_", "desc_"]) == provenance.fingerprint(
        FILES[::-1], ["desc_", "gh_"]
    )


def test_a_file_name_is_part_of_the_fingerprint(repo):
    """Two inputs with the same content are not interchangeable with one."""
    (repo / "core_lib/copy.py").write_text("x = 1\n")
    one = provenance.fingerprint([FILES[1]])
    other = provenance.fingerprint(["core_lib/copy.py"])
    assert one != other


def test_a_stamp_round_trips_through_its_text(repo):
    line = provenance.stamp(FILES, ["desc_", "gh_"])
    assert line.startswith("provenance ")
    sha, files, prefixes = provenance.parse(line)
    assert (files, prefixes) == (sorted(FILES), ["desc_", "gh_"])
    assert sha == provenance.fingerprint(FILES, ["desc_", "gh_"])
    assert provenance.parse("not a stamp") is None


def test_a_stamp_with_no_key_family_round_trips_too(repo):
    _sha, files, prefixes = provenance.parse(provenance.stamp(FILES))
    assert (files, prefixes) == (sorted(FILES), [])


def test_a_current_executed_notebook_has_no_problem(repo):
    assert problems(notebook(provenance.stamp(FILES, ["desc_"]))) == []


def test_a_notebook_is_stale_when_a_table_it_reads_changed(repo):
    nb = notebook(provenance.stamp(FILES, ["desc_"]))
    (repo / FILES[0]).write_text("a,b\n9,9\n")
    got = problems(nb)
    assert len(got) == 1 and "stale" in got[0] and "re-execute" in got[0]


def test_a_notebook_is_stale_when_a_published_number_it_reads_changed(repo):
    nb = notebook(provenance.stamp(FILES, ["desc_"]))
    write_numbers(repo, {"desc_n": 99, "desc_sd": 0.5, "gh_n": 3})
    assert any("stale" in p for p in problems(nb))


def test_a_notebook_is_not_stale_for_a_number_it_does_not_read(repo):
    nb = notebook(provenance.stamp(FILES, ["desc_"]))
    write_numbers(repo, {"desc_n": 10, "desc_sd": 0.5, "gh_n": 99})
    assert problems(nb) == []


def test_a_notebook_without_a_stamp_is_reported(repo):
    assert any("no provenance" in p for p in problems(notebook(None)))


def test_a_notebook_with_two_stamps_is_reported(repo):
    line = provenance.stamp(FILES, ["desc_"])
    assert any("more than one" in p for p in problems(notebook(line, extra_stamp=True)))


def test_a_notebook_with_an_unexecuted_cell_is_reported(repo):
    got = problems(notebook(provenance.stamp(FILES, ["desc_"]), executed=False))
    assert any("not executed" in p for p in got)


def test_a_notebook_with_an_error_output_is_reported(repo):
    got = problems(notebook(provenance.stamp(FILES, ["desc_"]), error=True))
    assert any("error" in p for p in got)


def test_a_stamp_naming_a_file_that_does_not_exist_is_reported_and_not_raised(repo):
    nb = notebook(provenance.stamp(FILES, ["desc_"]))
    (repo / FILES[0]).unlink()
    got = problems(nb)
    assert got and any("missing" in p or "stale" in p for p in got)


@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda p: p.name)
def test_every_committed_notebook_is_executed_stamped_and_current(path):
    """The check itself, on the real notebooks. A failure names the notebook and the fix."""
    got = problems(json.loads(path.read_text()))
    assert not got, (
        f"{path.name}: {'; '.join(got)}. From notebooks/: "
        f"uv run --with jupyter jupyter nbconvert --to notebook --execute --inplace {path.name}"
    )


def test_there_is_a_notebook_to_check():
    """An empty glob would make the parametrised test above pass by running nothing."""
    assert len(NOTEBOOKS) >= 14
