"""Tests for the raw-snapshot freeze (src.ingest.freeze), THS-23 / DATA-07.

Two properties matter and neither is visible by inspection. The archive must be
byte-reproducible, or the recorded sha256 proves nothing later; and the guards
must refuse an incomplete vintage, because a frozen snapshot is the thing every
published number is supposed to be reproducible from.
"""

from __future__ import annotations

import datetime as dt

import pytest

import config
from src.ingest import freeze


@pytest.fixture
def vintage(tmp_path, monkeypatch):
    """A throwaway raw vintage with two files, and a frozen directory beside it."""
    raw = tmp_path / "raw" / "2026-10-05"
    raw.mkdir(parents=True)
    (raw / "brent_futures.csv").write_text("Date,Close\n2026-09-30,103.5\n")
    (raw / "sc_main.csv").write_text("date,close\n2026-09-30,711.0\n")
    monkeypatch.setattr(config, "raw_dir", lambda d: tmp_path / "raw" / d)
    monkeypatch.setattr(config, "DATA_FROZEN", tmp_path / "frozen")
    return "2026-10-05"


def test_archive_is_byte_reproducible(vintage):
    """Re-freezing an unchanged vintage must give the same sha256.

    `zipfile` embeds each entry's modification time by default, so a naive
    archive hashes differently on every run and the recorded digest becomes
    useless for proving the data behind a number has not moved. Entries are
    therefore written sorted and with a fixed timestamp.
    """
    _, first, n_first = freeze.build_archive(vintage)
    _, second, n_second = freeze.build_archive(vintage)
    assert first == second
    assert (n_first, n_second) == (2, 2)


def test_archive_contents_are_named_under_the_vintage(vintage):
    import zipfile

    path, _, _ = freeze.build_archive(vintage)
    with zipfile.ZipFile(path) as zf:
        assert sorted(zf.namelist()) == [
            "2026-10-05/brent_futures.csv",
            "2026-10-05/sc_main.csv",
        ]


def test_a_changed_vintage_changes_the_hash(vintage):
    _, before, _ = freeze.build_archive(vintage)
    (config.raw_dir(vintage) / "sc_main.csv").write_text(
        "date,close\n2026-09-30,712.0\n"
    )
    _, after, _ = freeze.build_archive(vintage)
    assert before != after


def _coverage(last: dict[str, str]):
    """Stub `data.coverage`, keyed by the series id of the Source passed in."""

    def _fn(source, vintage):
        return {"first_obs": "2018-03-26", "last_obs": last[source.series_id]}

    return _fn


def test_a_vintage_short_of_the_cutoff_is_refused(monkeypatch):
    monkeypatch.setattr(
        freeze.data,
        "coverage",
        _coverage(
            {
                "BZ=F": "2026-09-29",
                "CL=F": config.CUTOFF,
                "SC_ALL": config.CUTOFF,
                "DEXCHUS": config.CUTOFF,
            }
        ),
    )
    problems = freeze.check_ready("2026-10-05", allow_stale_fx=False)
    assert len(problems) == 1
    assert "BZ=F" in problems[0]


def test_an_exchange_rate_at_the_fill_cap_is_refused(monkeypatch):
    """The real reason this guard exists.

    `DEXCHUS` is released weekly (D-017), so on the wrong day the cutoff's own
    dollar price rests on a carried rate exactly at `config.FILL_CAP` with no
    margin. Freezing that and finding out later is worse than waiting a day.
    """
    monkeypatch.setattr(
        freeze.data,
        "coverage",
        _coverage(
            {
                "BZ=F": config.CUTOFF,
                "CL=F": config.CUTOFF,
                "SC_ALL": config.CUTOFF,
                "DEXCHUS": "2026-09-25",
            }
        ),
    )
    problems = freeze.check_ready("2026-10-05", allow_stale_fx=False)
    assert len(problems) == 1
    assert "DEXCHUS" in problems[0]
    # And the override lets the author proceed deliberately.
    assert freeze.check_ready("2026-10-05", allow_stale_fx=True) == []


def test_a_complete_vintage_passes_both_guards(monkeypatch):
    monkeypatch.setattr(
        freeze.data,
        "coverage",
        _coverage(
            {
                "BZ=F": config.CUTOFF,
                "CL=F": config.CUTOFF,
                "SC_ALL": config.CUTOFF,
                "DEXCHUS": "2026-09-29",
            }
        ),
    )
    assert freeze.check_ready("2026-10-05", allow_stale_fx=False) == []


def test_business_days_matches_the_currency_convention():
    # Friday to the following Wednesday is 3 business days, which is the lag
    # that put the 30 Sep cutoff exactly at the cap.
    assert freeze._business_days(dt.date(2026, 9, 25), dt.date(2026, 9, 30)) == 3


def _write_validation_files(vintage: str) -> None:
    from src.ingest import snapshot

    for stem in snapshot.VALIDATION_STEMS:
        (config.raw_dir(vintage) / f"{stem}.csv").write_text(
            "observation_date,value\n2022-02-24,100.0\n"
        )


def test_the_main_archive_leaves_the_validation_files_out(vintage):
    """A validation file in the vintage folder must not reach the archive that is stored off-site.

    The gold index carries FRED's 'Pre-Approval Required' tag, and `build_archive` zips every file in
    the folder, so a validation download made on the day of a vintage would otherwise be swept in
    without any error or any line in a table.
    """
    import zipfile

    _write_validation_files(vintage)
    path, _, n = freeze.build_archive(vintage)
    with zipfile.ZipFile(path) as zf:
        assert sorted(zf.namelist()) == [
            "2026-10-05/brent_futures.csv",
            "2026-10-05/sc_main.csv",
        ]
    assert n == 2


def test_the_validation_archive_holds_only_the_validation_files_and_is_reproducible(
    vintage,
):
    """The three validation files get an archive of their own, so a restored checkout can rebuild T30
    without the vintage's file count or its off-site archive changing."""
    import zipfile

    from src.ingest import snapshot

    _write_validation_files(vintage)
    path, first, n = freeze.build_validation_archive(vintage)
    _, second, _ = freeze.build_validation_archive(vintage)
    with zipfile.ZipFile(path) as zf:
        assert sorted(zf.namelist()) == sorted(
            f"2026-10-05/{stem}.csv" for stem in snapshot.VALIDATION_STEMS
        )
    assert n == 3 and first == second
    assert path != freeze.archive_path(vintage)


def test_freeze_validation_records_the_archive_under_its_own_series_id(
    vintage, monkeypatch, tmp_path
):
    """`--validation` freezes only the validation files and records a manifest row that is not the vintage's."""
    from src.ingest import snapshot

    _write_validation_files(vintage)
    rows = []
    monkeypatch.setattr(config, "ROOT", tmp_path)
    monkeypatch.setattr(freeze, "_append_manifest", rows.extend)
    monkeypatch.setattr(
        snapshot, "resolve", lambda ids: {"date": vintage, "ignored": {}}
    )
    monkeypatch.setattr("sys.argv", ["freeze", "--validation"])
    freeze.main()
    assert [r["series_id"] for r in rows] == [freeze.VALIDATION_ARCHIVE_ID]
    assert rows[0]["rows"] == 3 and rows[0]["download_date"] == vintage
    assert rows[0]["series_id"] != freeze.ARCHIVE_SERIES_ID
