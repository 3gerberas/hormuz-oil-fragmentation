"""Tests for the download validation helpers (src.ingest.download), THS-19.

Both cases here are regressions found by code review of PR #28, not
hypotheticals: each one shipped and each one would have failed silently or on a
future date rather than at the point of the mistake.
"""

from __future__ import annotations

import datetime as dt
from datetime import UTC, datetime

import pytest

import config
from src.ingest.download import _check_reaches_cutoff, _cutoff_date, _yfinance_end


def test_yfinance_end_is_one_day_past_the_cutoff():
    """yfinance's `end` is exclusive, unlike akshare's and FRED's.

    Passing config.CUTOFF straight through dropped the cutoff day itself from
    BZ=F and CL=F while SC0 kept it, so the three system series could not be
    aligned at the cutoff.
    """
    cutoff = dt.date.fromisoformat(config.CUTOFF)
    assert _yfinance_end() == (cutoff + dt.timedelta(days=1)).isoformat()


def test_series_reaching_the_cutoff_passes_regardless_of_today():
    """The check must not depend on when it is run.

    Measured against today instead of the cutoff, this raised for complete data
    as soon as the cutoff was more than the allowance in the past -- with
    CUTOFF = 2026-09-30 and a 10-day budget, from 2026-10-11 onward.
    """
    _check_reaches_cutoff(_cutoff_date(), "TEST")


def test_series_short_of_the_cutoff_raises():
    short = _cutoff_date() - dt.timedelta(days=30)
    with pytest.raises(RuntimeError, match="short of"):
        _check_reaches_cutoff(short, "TEST")


def test_publication_lag_is_tolerated_up_to_its_own_allowance():
    # DEXCHUS is a weekly Monday release, so it gets a wider budget than the
    # futures series rather than a blanket one.
    lagging = _cutoff_date() - dt.timedelta(days=14)
    _check_reaches_cutoff(lagging, "DEXCHUS", max_gap_days=21)
    with pytest.raises(RuntimeError, match="short of"):
        _check_reaches_cutoff(lagging, "DCOILBRENTEU", max_gap_days=10)


def test_observation_past_the_cutoff_raises():
    beyond = _cutoff_date() + dt.timedelta(days=1)
    with pytest.raises(RuntimeError, match="past the cutoff"):
        _check_reaches_cutoff(beyond, "TEST")


def test_sina_zero_settlement_becomes_null_not_a_price():
    """Sina reports settle = 0.0 on 5 dates in SC0's history.

    They are missing values wearing a zero: each has a normal open/high/low/
    close and heavy volume, so a zero settlement is impossible. Left as zero
    they divided to inf in the SC0-vs-nearest comparison and could have turned
    a spot-check sample date into a phantom settlement mismatch (D-013).
    """
    import pandas as pd

    from src.ingest.download import SC_COLUMN_MAP, _normalise_sc

    chinese = {v: k for k, v in SC_COLUMN_MAP.items()}
    raw = pd.DataFrame(
        {
            chinese["date"]: ["2018-03-26", "2018-03-27"],
            chinese["open"]: [440.0, 429.9],
            chinese["high"]: [447.1, 431.7],
            chinese["low"]: [426.3, 412.6],
            chinese["close"]: [429.9, 424.0],
            chinese["volume"]: [40656, 40602],
            chinese["open_interest"]: [311400, 3936],
            chinese["settle"]: [0.0, 426.4],
        }
    )
    out = _normalise_sc(raw)
    assert out["settle"][0] is None, "a zero settlement must not survive as a price"
    assert out["settle"][1] == 426.4
    # A real price must never be nulled, and the other columns are untouched.
    assert out["close"].to_list() == [429.9, 424.0]
    assert out["volume"].to_list() == [40656, 40602]


def test_prices_match_is_none_when_either_side_is_missing():
    from src.ingest.download import _prices_match

    assert _prices_match(100.0, 100.02) is True
    assert _prices_match(100.0, 101.0) is False
    # None, not False: the comparison is impossible, not failed. D-009's
    # contract-identity conclusion is read off these flags.
    assert _prices_match(None, 100.0) is None
    assert _prices_match(100.0, None) is None


def test_cutoff_in_the_future_does_not_fail_every_series(monkeypatch):
    """The mirror image of the bug this check replaced.

    Measured against the cutoff alone, a cutoff that has not arrived yet makes
    every series fail by exactly the days left to run -- no vendor can have
    data for the future. Measuring against min(cutoff, today) handles both a
    past and a future cutoff.
    """
    import src.ingest.download as dl

    today = datetime.now(tz=UTC).date()
    monkeypatch.setattr(config, "CUTOFF", (today + dt.timedelta(days=60)).isoformat())
    dl._check_reaches_cutoff(today, "BZ=F")
    with pytest.raises(RuntimeError, match="short of"):
        dl._check_reaches_cutoff(today - dt.timedelta(days=30), "BZ=F")


def _fred(first: str, last: str):
    """A synthetic FRED frame: one weekday observation from `first` to `last`, with a holiday blank."""
    import polars as pl

    dates = pl.date_range(
        dt.date.fromisoformat(first),
        dt.date.fromisoformat(last),
        "1d",
        eager=True,
    )
    dates = dates.filter(dates.dt.weekday() <= 5)
    values = [None if i == 3 else 100.0 + i for i in range(len(dates))]
    return pl.DataFrame({"date": dates, "value": values})


def test_a_validation_series_must_cover_the_pre_invasion_sample():
    """The replication needs 4 Jan 2016 to 1 Jan 2026 (the sample sizes count the rows after the event);
    a series that starts later or ends earlier is no use.

    A gold index that FRED had stopped updating in 2023 would otherwise download cleanly and give
    wrong 'after' counts only inside the replication, with nothing to say the download was at fault.
    """
    from src.ingest import download

    download._validate_validation(_fred("2016-01-04", "2026-01-05"), "X")
    with pytest.raises(RuntimeError, match="starts"):
        download._validate_validation(_fred("2017-06-01", "2026-01-05"), "X")
    with pytest.raises(RuntimeError, match="ends"):
        download._validate_validation(_fred("2016-01-04", "2022-02-10"), "X")
    with pytest.raises(RuntimeError, match="ends"):
        download._validate_validation(_fred("2016-01-04", "2023-06-30"), "X")


def test_validation_files_are_recorded_under_ids_of_their_own(monkeypatch, tmp_path):
    """The 2016-start Brent spot file must not take the id of the 2018-start one the pipeline reads.

    `snapshot.resolve` takes the newest download of an id, so one id for both would let a file
    that begins two years earlier replace the robustness series without any table noticing.
    """
    import polars as pl

    from src.ingest import download

    monkeypatch.setattr(config, "ROOT", tmp_path)
    monkeypatch.setattr(config, "DATA_RAW", tmp_path / "data" / "raw")
    monkeypatch.setattr(config, "LOG", tmp_path / "data" / "log")
    monkeypatch.setattr(config, "MANIFEST", tmp_path / "data" / "log" / "MANIFEST.csv")
    calls = []

    def fake(fred_id, start):
        calls.append((fred_id, start))
        frame = _fred("2016-01-04", "2026-01-05")
        csv = frame.rename({"date": "observation_date", "value": fred_id}).write_csv()
        return csv.encode(), frame

    monkeypatch.setattr(download, "_fred_csv", fake)
    log = download._log_path()
    download.download_validation("2026-10-27", log)
    manifest = pl.read_csv(config.MANIFEST)
    assert sorted(manifest["series_id"]) == [
        "DCOILBRENTEU@2016",
        "DEXUSEU",
        "NASDAQQGLDI",
    ]
    assert {c[1] for c in calls} == {config.VALIDATION_START}
    assert all(
        (config.raw_dir("2026-10-27") / f"{n}.csv").exists()
        for n in ("val_brent_spot", "val_usd_eur", "val_gold")
    )

    download.download_validation("2026-10-27", log)
    assert len(calls) == 3, "a second run the same day must not fetch again"
