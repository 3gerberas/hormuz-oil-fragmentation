"""The committed thesis PDF is what its sources compile to.

`thesis.pdf` is committed so the deliverable is available without a local Typst
install, which means it can go stale against its
sources. It did on 18 October: a merge carried a PDF built before that change's
review fixes, and nothing noticed for a day. This compiles the public build
(`--input public=true`, which hides the student ID and turns draft mode off)
with the pinned timestamp and compares the bytes, so a PDF left behind by an
edit fails here. It is skipped where Typst is not installed.
"""

from __future__ import annotations

import os
import shutil
import subprocess

import pytest

import config


@pytest.mark.skipif(shutil.which("typst") is None, reason="typst is not installed")
def test_the_committed_pdf_is_what_the_sources_compile_to(tmp_path):
    built = tmp_path / "built.pdf"
    subprocess.run(
        [
            "typst",
            "compile",
            "--input",
            "public=true",
            str(config.THESIS / "main.typ"),
            str(built),
        ],
        env={**os.environ, "SOURCE_DATE_EPOCH": "1767200400"},
        check=True,
    )
    committed = config.THESIS / "thesis.pdf"
    assert built.read_bytes() == committed.read_bytes(), (
        f"{committed.name} is stale: rebuild it with the command in README.md"
    )
