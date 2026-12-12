"""Tests for the T1 data sources table (src.ingest.data), THS-22 / WRT-02.

The table's three measured columns are the point of generating it rather than
typing it, so these tests concentrate there: coverage must be counted over
observations that exist, not over rows the vendor padded, and the date column
has to survive the exchange feed's integer dates.
"""

from __future__ import annotations

import polars as pl
import pytest

import config
from src.ingest import data


@pytest.fixture
def raw_at(tmp_path, monkeypatch):
    """Write a raw file into a throwaway vintage and point `config` at it."""

    def _set(stem: str, body: str) -> str:
        vintage = tmp_path / "2026-10-05"
        vintage.mkdir(parents=True, exist_ok=True)
        (vintage / f"{stem}.csv").write_text(body)
        monkeypatch.setattr(config, "DATA_RAW", tmp_path)
        monkeypatch.setattr(config, "raw_dir", lambda d: tmp_path / d)
        return "2026-10-05"

    return _set


FRED = data.Source(
    "CNY per USD",
    "Currency conversion",
    "Exchange rate",
    "DEXCHUS",
    "FRED",
    "cny_usd_fx",
    "observation_date",
    "DEXCHUS",
    "business days",
)


def test_coverage_counts_observations_not_rows(raw_at):
    """A FRED holiday is a padded row, not an observation.

    FRED returns a row for every weekday with the value blank on holidays,
    so counting rows would overstate coverage and, worse, would
    report a `last_obs` on a day that carries no price.
    """
    date = raw_at(
        "cny_usd_fx",
        "observation_date,DEXCHUS\n"
        "2026-09-23,6.7111\n"
        "2026-09-24,6.7128\n"
        "2026-09-25,6.7110\n"
        "2026-09-28,\n"
        "2026-09-29,\n",
    )
    cover = data.coverage(FRED, date)
    assert cover["observations"] == 3
    assert cover["last_obs"] == "2026-09-25"
    assert cover["first_obs"] == "2026-09-23"


def test_integer_dates_from_the_exchange_feed_are_parsed(raw_at):
    # `sc_all_contracts.csv` stores the date as the integer 20260930. Left as
    # i64 the min/max would still be numbers, so `last_obs` would read "20260930"
    # rather than a date -- and any later date arithmetic would raise.
    sc = data.Source(
        "Shanghai SC",
        "System variable",
        "Futures",
        "SC_ALL",
        "akshare",
        "sc_all_contracts",
        "date",
        "settle",
        "contract-days",
    )
    date = raw_at(
        "sc_all_contracts",
        "symbol,date,settle\nSC2610,20260929,700.1\nSC2611,20260930,696.1\n",
    )
    cover = data.coverage(sc, date)
    assert cover["first_obs"] == "2026-09-29"
    assert cover["last_obs"] == "2026-09-30"
    assert cover["observations"] == 2


def test_every_declared_source_has_a_distinct_series_id():
    ids = [s.series_id for s in data.SOURCES]
    assert len(ids) == len(set(ids))


def test_exactly_three_system_variables_are_declared():
    # `PROPOSAL.md` §6.2 fixes the design at N = 3. If a later issue adds a fourth
    # system variable without the author deciding to, this fails rather than
    # quietly widening the system.
    system = [s for s in data.SOURCES if s.role == "System variable"]
    assert [s.series_id for s in system] == ["BZ=F", "CL=F", "SC_ALL"]


def test_spot_series_are_labelled_robustness_only():
    # §6 rule 1: the FRED series are SPOT and are robustness-only, "always
    # labelled as such". The role column is where that label lives in T1.
    for sid in ["DCOILBRENTEU", "DCOILWTICO"]:
        source = next(s for s in data.SOURCES if s.series_id == sid)
        assert source.role == "Robustness only"
        assert "Spot" in source.instrument


def test_main_contract_series_is_not_a_system_variable():
    # D-009: akshare's SC0 is the MAIN contract, not the nearest, so no reported
    # result may rest on it. T1 has to say so rather than list it beside the
    # series the tests actually run on.
    sc0 = next(s for s in data.SOURCES if s.series_id == "SC0")
    assert sc0.role != "System variable"
    assert "D-009" in sc0.role


def test_build_returns_one_row_per_source_with_the_shared_schema(monkeypatch):
    monkeypatch.setattr(
        data,
        "coverage",
        lambda s, d: {"first_obs": "x", "last_obs": "y", "observations": 1},
    )
    table = data.build(download_date="2026-10-05")
    assert table.height == len(data.SOURCES)
    assert list(table.columns) == list(data.T1_SCHEMA)
    assert table.schema == pl.Schema(data.T1_SCHEMA)
