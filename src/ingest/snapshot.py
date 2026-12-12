"""Resolve one coherent data snapshot from `data/log/MANIFEST.csv`.

Reads the manifest only, never the network, so offline stages can use it.

**Why this exists.** Every stage that loads raw data has to turn a series id
into a `data/raw/<date>/` folder, and resolving each series independently lets a
table mix vintages. `src.ingest.download` refreshes the six ordinary series in under a
minute while the SC contract archive costs about 35 minutes and is opt-in, so
the normal rhythm is to refresh the six often and the archive rarely. Resolving
`BZ=F` to today and `SC_ALL` to last week is then the DEFAULT outcome, not an
edge case, and T2 would be built from two different days with nothing said.

The fix is to pick a single date that carries *every* series the caller needs
and load all of them from it. A table is then reproducible from one folder,
which is what `ARCHITECTURE.md` invariant 1 requires of every output. Fresher data for some
series is deliberately ignored rather than silently mixed in; the caller is told
which, so the choice is visible instead of quiet.

This also consolidates manifest reading, which had drifted into three separate
implementations (`src.ingest.download._read_manifest`, and a `_latest_download_date`
in each of `src.ingest.rolls` and `src.ingest.sc_series`).
"""

from __future__ import annotations

from collections.abc import Sequence

import polars as pl

import config

# The series ids T2 needs, and the command that produces each if it is absent.
PRODUCING_COMMAND = {
    "BZ=F": "uv run -m src.ingest.download",
    "CL=F": "uv run -m src.ingest.download",
    "SC0": "uv run -m src.ingest.download",
    "DCOILBRENTEU": "uv run -m src.ingest.download",
    "DCOILWTICO": "uv run -m src.ingest.download",
    "DEXCHUS": "uv run -m src.ingest.download",
    "SC_ALL": "uv run -m src.ingest.download --sc-contracts",
}


# The three series of the 2022 validation (D-059): Liao and Wang's (2026) daily FRED series from
# config.VALIDATION_START, keyed by the id the manifest records, which differs from FRED's for Brent spot.
# The pipeline already reads DCOILBRENTEU from 2018, and the manifest is keyed on (series id, download
# date), so a validation row under the same id would replace the ordinary one on a day both are pulled.
# Value: (FRED id, file stem). They are deliberately not in PRODUCING_COMMAND, which `freeze` resolves
# for the vintage; they are frozen on their own (`freeze --validation`).
VALIDATION_SERIES = {
    "DCOILBRENTEU@2016": ("DCOILBRENTEU", "val_brent_spot"),
    "DEXUSEU": ("DEXUSEU", "val_usd_eur"),
    "NASDAQQGLDI": ("NASDAQQGLDI", "val_gold"),
}
VALIDATION_STEMS = tuple(stem for _, stem in VALIDATION_SERIES.values())
VALIDATION_COMMAND = "uv run -m src.ingest.download --validation"


def _shown(path) -> str:
    """The manifest path as the repo sees it, falling back to the full path.

    `Path.relative_to` RAISES when the target is not under the root, so using it
    unguarded made the error messages below crash instead of printing -- which a
    test that points `config.MANIFEST` outside the repo found immediately.
    """
    try:
        return str(path.relative_to(config.ROOT))
    except ValueError:
        return str(path)


def manifest() -> pl.DataFrame:
    """Every raw file currently recorded, one row per series and download date."""
    if not config.MANIFEST.exists():
        raise SystemExit(
            f"{_shown(config.MANIFEST)} not found; run `uv run -m src.ingest.download` first"
        )
    return pl.read_csv(config.MANIFEST)


def latest_date(series_id: str) -> str | None:
    """The most recent download date carrying `series_id`, or None if absent."""
    dates = manifest().filter(pl.col("series_id") == series_id)["download_date"]
    return dates.max() if dates.len() else None


def resolve(series_ids: Sequence[str]) -> dict:
    """The newest download date that carries EVERY id in `series_ids`.

    Returns `{"date": str, "ignored": {series_id: newer_date}}`. `ignored` names
    the series that have fresher data than the chosen snapshot, which is how the
    caller reports that it is deliberately not using the newest file available.
    It is empty whenever every series' newest file belongs to the same day, so a
    clean single-vintage repository stays silent.

    Raises `SystemExit` naming the command to run when a series is missing
    entirely, or when no single date carries all of them -- the latter means the
    manifest records each series but never together, and the fix is one more
    download, not a code change.
    """
    rows = manifest().filter(pl.col("series_id").is_in(list(series_ids)))
    missing = [
        s for s in series_ids if rows.filter(pl.col("series_id") == s).is_empty()
    ]
    if missing:
        commands = sorted(
            {PRODUCING_COMMAND.get(s, "uv run -m src.ingest.download") for s in missing}
        )
        raise SystemExit(
            f"{_shown(config.MANIFEST)} has no rows for "
            f"{', '.join(missing)}; run " + " and ".join(f"`{c}`" for c in commands)
        )

    by_date = rows.group_by("download_date").agg(
        pl.col("series_id").n_unique().alias("n")
    )
    complete = by_date.filter(pl.col("n") == len(set(series_ids)))["download_date"]
    if not complete.len():
        per_series = {s: latest_date(s) for s in series_ids}
        raise SystemExit(
            "no single download date carries all of "
            f"{', '.join(series_ids)} (newest per series: {per_series}); "
            "run `uv run -m src.ingest.download --sc-contracts` to bring them onto one day"
        )

    date = complete.max()
    ignored = {
        s: newest
        for s in series_ids
        if (newest := latest_date(s)) is not None and newest > date
    }
    return {"date": date, "ignored": ignored}


def describe(resolution: dict) -> str:
    """A one-line report of a resolution, for a stage's own stdout."""
    line = f"snapshot {resolution['date']}"
    if resolution["ignored"]:
        newer = ", ".join(
            f"{s} has {d}" for s, d in sorted(resolution["ignored"].items())
        )
        line += (
            f" -- ignoring newer data ({newer}) to keep one coherent vintage; "
            "run `uv run -m src.ingest.download --sc-contracts` to move the whole snapshot forward"
        )
    return line
