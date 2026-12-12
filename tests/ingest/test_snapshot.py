"""Tests for coherent snapshot resolution (src.ingest.snapshot), THS-19.

The hazard being guarded is not hypothetical: `src.ingest.download` refreshes the six
ordinary series in under a minute while the SC contract archive is opt-in and
costs ~35 minutes, so a repository where `BZ=F` is newer than `SC_ALL` is the
NORMAL state. Resolving each series independently therefore mixed vintages by
default rather than in an edge case.
"""

from __future__ import annotations

import polars as pl
import pytest

import config
from src.ingest import snapshot

ROWS = ["file", "source", "series_id", "download_date", "rows", "sha256"]


def _manifest(tmp_path, entries: list[tuple[str, str]]):
    """Write a manifest of (series_id, download_date) pairs and point config at it."""
    df = pl.DataFrame(
        {
            "file": [f"data/raw/{d}/{s}.csv" for s, d in entries],
            "source": ["test"] * len(entries),
            "series_id": [s for s, _ in entries],
            "download_date": [d for _, d in entries],
            "rows": [1] * len(entries),
            "sha256": ["x"] * len(entries),
        }
    ).select(ROWS)
    path = tmp_path / "MANIFEST.csv"
    df.write_csv(path)
    return path


@pytest.fixture
def manifest_at(tmp_path, monkeypatch):
    def _set(entries):
        monkeypatch.setattr(config, "MANIFEST", _manifest(tmp_path, entries))

    return _set


def test_single_vintage_resolves_silently(manifest_at):
    manifest_at(
        [("BZ=F", "2026-10-04"), ("CL=F", "2026-10-04"), ("SC_ALL", "2026-10-04")]
    )
    out = snapshot.resolve(["BZ=F", "CL=F", "SC_ALL"])
    assert out["date"] == "2026-10-04"
    # Nothing newer exists, so a clean repository produces no noise.
    assert out["ignored"] == {}
    assert snapshot.describe(out) == "snapshot 2026-10-04"


def test_newer_partial_data_is_ignored_not_mixed(manifest_at):
    """The actual hazard: the six series refreshed, the SC archive not.

    The older complete date must win, and the caller must be told which series
    had fresher data, so ignoring it is visible rather than silent.
    """
    manifest_at(
        [
            ("BZ=F", "2026-10-04"),
            ("CL=F", "2026-10-04"),
            ("SC_ALL", "2026-10-04"),
            ("BZ=F", "2026-11-01"),
            ("CL=F", "2026-11-01"),
        ]
    )
    out = snapshot.resolve(["BZ=F", "CL=F", "SC_ALL"])
    assert out["date"] == "2026-10-04", "must not mix a Nov Brent with an Oct SC"
    assert out["ignored"] == {"BZ=F": "2026-11-01", "CL=F": "2026-11-01"}
    assert "ignoring newer data" in snapshot.describe(out)
    assert "BZ=F has 2026-11-01" in snapshot.describe(out)


def test_a_fully_newer_snapshot_is_preferred(manifest_at):
    manifest_at(
        [
            ("BZ=F", "2026-10-04"),
            ("CL=F", "2026-10-04"),
            ("SC_ALL", "2026-10-04"),
            ("BZ=F", "2026-11-01"),
            ("CL=F", "2026-11-01"),
            ("SC_ALL", "2026-11-01"),
        ]
    )
    out = snapshot.resolve(["BZ=F", "CL=F", "SC_ALL"])
    assert out["date"] == "2026-11-01"
    assert out["ignored"] == {}


def test_missing_series_names_the_command_that_produces_it(manifest_at):
    manifest_at([("BZ=F", "2026-10-04"), ("CL=F", "2026-10-04")])
    with pytest.raises(SystemExit, match=r"no rows for SC_ALL.*--sc-contracts"):
        snapshot.resolve(["BZ=F", "CL=F", "SC_ALL"])


def test_series_present_but_never_on_the_same_day_raises(manifest_at):
    # Each series exists, so the "missing" check passes, but no single date
    # carries both -- a code change cannot fix this, one more download can.
    manifest_at([("BZ=F", "2026-10-04"), ("SC_ALL", "2026-09-27")])
    with pytest.raises(SystemExit, match="no single download date carries all"):
        snapshot.resolve(["BZ=F", "SC_ALL"])


def test_latest_date_is_none_for_an_unknown_series(manifest_at):
    manifest_at([("BZ=F", "2026-10-04")])
    assert snapshot.latest_date("BZ=F") == "2026-10-04"
    assert snapshot.latest_date("NOPE") is None


def test_absent_manifest_names_the_download_command(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "MANIFEST", tmp_path / "does-not-exist.csv")
    with pytest.raises(SystemExit, match="not found.*src.ingest.download"):
        snapshot.manifest()
