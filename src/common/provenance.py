"""The fingerprint that tells whether a committed notebook's outputs are stale (THS-73 / ADM-08).

Notebooks are committed with their outputs (D-052), so what a cell printed can outlive the numbers
it showed: a stage is rerun, its table changes, and the notebook still displays the old result.
Nothing in a notebook says so, and no test would notice, because the notebook is never run by one.

**The stamp.** The last cell of every notebook prints `stamp(files, prefixes)`: a fingerprint of the
files it reads (repository-relative paths, hashed by content and name) and of the `numbers.json` keys
that begin with any of its prefixes. `problems` reads that line back out of the saved outputs,
recomputes the fingerprint from the repository as it is now, and reports the notebook as stale if the
two differ. `tests/common/test_provenance.py` runs it over every notebook.

**What to list.** A stage's notebook lists the committed tables it rebuilds and compares against and
the key family its stage publishes: the tables are derived from the gitignored panels, which a test may
not read, so a change in the data shows up in them. A notebook on raw data (01 to 03) lists
`data/log/MANIFEST.csv`, which holds the sha256 of every raw file. A notebook that proves a `core_lib`
method on simulated data lists that module's source, so a change to the method forces a rerun.
Over-listing only makes a notebook stale more often; under-listing hides a change, so list what it reads.

**What it does not catch.** An edit to the notebook's own code cells that was not followed by a rerun
(the outputs of the old code are still there and the inputs have not moved), and a change to an
input it does not list. It also cannot tell a change that matters from one that does not: a table
regenerated with different floating-point noise in the last digit is stale, as it should be.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Sequence

import config

STAMP = re.compile(r"^provenance ([0-9a-f]{16}) files=(\S*) keys=(\S*)$")


def fingerprint(files: Sequence[str], prefixes: Sequence[str] = ()) -> str:
    """Sixteen hex digits over the content of `files` and the values of the matching keys.

    `files` are paths relative to `config.ROOT`; each is hashed with its name, so the same content
    under two names is two inputs. A key of `numbers.json` counts if it starts with any of
    `prefixes`. The order of both arguments does not matter.
    """
    digest = hashlib.sha256()
    for name in sorted(files):
        digest.update(name.encode())
        digest.update((config.ROOT / name).read_bytes())
    numbers = json.loads((config.TABLES / "numbers.json").read_text())
    for key in sorted(k for k in numbers if k.startswith(tuple(prefixes))):
        digest.update(f"{key}={numbers[key]!r}".encode())
    return digest.hexdigest()[:16]


def stamp(files: Sequence[str], prefixes: Sequence[str] = ()) -> str:
    """The line a notebook prints in its last cell."""
    return (
        f"provenance {fingerprint(files, prefixes)} "
        f"files={','.join(sorted(files))} keys={','.join(prefixes)}"
    )


def parse(line: str) -> tuple[str, list[str], list[str]] | None:
    """`(fingerprint, files, prefixes)` of a stamp line, or `None` if it is not one."""
    found = STAMP.match(line.strip())
    if found is None:
        return None
    sha, files, prefixes = found.groups()
    return (
        sha,
        [f for f in files.split(",") if f],
        [p for p in prefixes.split(",") if p],
    )


def stamps(notebook: dict) -> list[str]:
    """Every stamp line in the saved outputs of `notebook` (a parsed `.ipynb`)."""
    lines = []
    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue
        for output in cell.get("outputs", []):
            text = "".join(output.get("text", []))
            lines += [x for x in text.splitlines() if STAMP.match(x.strip())]
    return lines


def problems(notebook: dict) -> list[str]:
    """Why `notebook` cannot be trusted as committed: an empty list means it can.

    Reported: a code cell that was not executed, an error output, a missing or repeated stamp, a stamp
    naming a file that no longer exists, and a stamp that no longer matches the repository.
    """
    found = []
    code = [c for c in notebook["cells"] if c["cell_type"] == "code"]
    unrun = [
        i
        for i, c in enumerate(notebook["cells"])
        if c["cell_type"] == "code" and c.get("execution_count") is None
    ]
    if unrun:
        found.append(
            f"cell {unrun[0]} was not executed ({len(unrun)} of {len(code)} code cells)"
        )
    if any(o["output_type"] == "error" for c in code for o in c.get("outputs", [])):
        found.append("a cell saved an error output")
    lines = stamps(notebook)
    if not lines:
        found.append(
            "no provenance stamp: end the notebook with print(provenance.stamp(files, prefixes))"
        )
    elif len(lines) > 1:
        found.append("more than one provenance stamp")
    else:
        sha, files, prefixes = parse(lines[0])
        try:
            now = fingerprint(files, prefixes)
        except FileNotFoundError as missing:
            found.append(f"the stamp names a missing file: {missing.filename}")
        else:
            if now != sha:
                found.append(
                    f"stale: what it reads changed since it was executed ({sha} then, {now} now); re-execute it"
                )
    return found
