"""Freeze one raw vintage into a verifiable archive (THS-23 / DATA-07).

    uv run -m src.ingest.freeze
    uv run -m src.ingest.freeze --allow-stale-fx

The data rule: after Gate 1 the frozen raw snapshot is zipped and stored
outside git, and its sha256 goes in the manifest. This produces that archive
and records the hash. It does **not** upload anything: moving the file
off-site is a deliberate act for the author to take, and this command prints
where the file is and what to do with it.

**Not a `src.run_all` stage.** `run_all` regenerates outputs and must be safe
to run repeatedly; this writes a dated archive and records it in the committed
manifest, which is archival rather than derivable. It sits beside
`src.ingest.download` as a command of its own for the same reason. Re-running it on one
vintage replaces that vintage's manifest row rather than adding a second, since
`_append_manifest` upserts on (series id, download date).

**The archive is reproducible.** Entries are written in sorted order with a
fixed timestamp, so re-running on an unchanged vintage produces a byte-identical
zip and therefore the same sha256. Left to its own devices `zipfile` stamps each
entry with the time of writing, and the hash would then change on every run --
making the recorded digest useless for the one thing it exists to do, namely
proving later that the data behind a published number has not moved. Same
reasoning as the `SC_ARCHIVE_DTYPES` pinning in `src.ingest.download` (D-013).

The guarantee is per-toolchain, not universal: the DEFLATE byte stream comes
from the system zlib, so a different zlib build could compress identical input
into a different archive. That is a limit on re-deriving this zip elsewhere, not
on verifying the data, because `MANIFEST.csv` already carries a sha256 for every
individual raw file -- content can be checked file by file without reproducing
the container at all.

**Two guards, because a frozen snapshot is hard to unfreeze.** The vintage must
carry all three system variables out to `config.CUTOFF`, and the exchange rate
must be fresh enough that the cutoff's own dollar price is inside
`config.FILL_CAP`. The second is not hypothetical: `DEXCHUS` is released weekly
(D-017), so a snapshot taken on the wrong day carries a cutoff FX rate exactly
at the cap with no margin. Freezing that and discovering it later is worse than
waiting for the next release, so it refuses unless `--allow-stale-fx` says the
author knows.
"""

from __future__ import annotations

import argparse
import datetime as dt
import zipfile
from pathlib import Path

import numpy as np

import config
from src.ingest import currency, data, snapshot
from src.ingest.download import _append_manifest, _sha256

ARCHIVE_SERIES_ID = "RAW_SNAPSHOT"
VALIDATION_ARCHIVE_ID = "VALIDATION_SNAPSHOT"
SYSTEM_SERIES = ("BZ=F", "CL=F", "SC_ALL")

# A fixed DOS timestamp for every entry. The value is arbitrary; what matters
# is that it does not vary between runs. 1980-01-01 is the zip epoch.
FIXED_TIMESTAMP = (1980, 1, 1, 0, 0, 0)


def archive_path(vintage: str) -> Path:
    return config.DATA_FROZEN / f"raw-{vintage}.zip"


def _business_days(start: dt.date, end: dt.date) -> int:
    """Monday-to-Friday days from `start` to `end`, the same convention and the
    same holiday-table caveat as `src.ingest.currency`."""
    return int(np.busday_count(np.datetime64(start, "D"), np.datetime64(end, "D")))


def check_ready(vintage: str, allow_stale_fx: bool) -> list[str]:
    """Reasons `vintage` should not be frozen; empty when it is ready."""
    cutoff = dt.date.fromisoformat(config.CUTOFF)
    problems = []
    for series_id in SYSTEM_SERIES:
        last = dt.date.fromisoformat(
            data.coverage(data.by_id(series_id), vintage)["last_obs"]
        )
        if last < cutoff:
            problems.append(
                f"{series_id} reaches only {last}, not the {config.CUTOFF} cutoff"
            )
    fx_last = dt.date.fromisoformat(
        data.coverage(data.by_id(currency.FX_SERIES_ID), vintage)["last_obs"]
    )
    lag = _business_days(fx_last, cutoff)
    if lag >= config.FILL_CAP and not allow_stale_fx:
        problems.append(
            f"{currency.FX_SERIES_ID} reaches only {fx_last}, {lag} business days "
            f"before the cutoff (cap {config.FILL_CAP}), so the cutoff's dollar "
            "price would sit at or past the fill cap with no margin. It is "
            "released weekly (D-017): re-run `uv run -m src.ingest.download "
            "--sc-contracts` after the next release, or pass --allow-stale-fx "
            "to freeze anyway"
        )
    return problems


def validation_archive_path(vintage: str) -> Path:
    return config.DATA_FROZEN / f"raw-validation-{vintage}.zip"


def _is_validation(path: Path) -> bool:
    return path.stem in snapshot.VALIDATION_STEMS


def build_archive(vintage: str) -> tuple[Path, str, int]:
    """Zip `data/raw/<vintage>/` reproducibly, without the validation files; return (path, sha256, n_files).

    The validation files (`snapshot.VALIDATION_STEMS`) are left out: they can land in a vintage's folder
    when `download --validation` runs on the day of a download, one of them carries FRED's approval tag
    for redistribution, and the archive is the file stored off-site. They have an archive of their own.
    """
    files = sorted(
        p
        for p in config.raw_dir(vintage).iterdir()
        if p.is_file() and not _is_validation(p)
    )
    return _zip_files(archive_path(vintage), vintage, files)


def build_validation_archive(vintage: str) -> tuple[Path, str, int]:
    """Zip only the validation files of `data/raw/<vintage>/`, reproducibly, as `build_archive` does."""
    files = sorted(
        p
        for p in config.raw_dir(vintage).iterdir()
        if p.is_file() and _is_validation(p)
    )
    return _zip_files(validation_archive_path(vintage), vintage, files)


def _zip_files(target: Path, vintage: str, files: list[Path]) -> tuple[Path, str, int]:
    config.DATA_FROZEN.mkdir(parents=True, exist_ok=True)
    # No compresslevel: `writestr` ignores the archive's level when it is handed
    # a prebuilt ZipInfo, so passing one would only suggest a control we do not
    # have. zlib's default is what every entry actually uses.
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in files:
            info = zipfile.ZipInfo(f"{vintage}/{path.name}", date_time=FIXED_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, path.read_bytes())
    return target, _sha256(target.read_bytes()), len(files)


def freeze_validation() -> None:
    """Archive the validation files of the newest download that carries all three, and record the hash."""
    resolution = snapshot.resolve(list(snapshot.VALIDATION_SERIES))
    print(snapshot.describe(resolution))
    vintage = resolution["date"]
    target, digest, n_files = build_validation_archive(vintage)
    _append_manifest(
        [
            {
                "file": str(target.relative_to(config.ROOT)),
                "source": "freeze",
                "series_id": VALIDATION_ARCHIVE_ID,
                "download_date": vintage,
                "rows": n_files,
                "sha256": digest,
            }
        ]
    )
    print(
        f"froze {n_files} validation files from {vintage}: {target.relative_to(config.ROOT)}"
    )
    print(f"  sha256 {digest}")
    print(
        "  NOT uploaded and gitignored; one of the three files carries FRED's approval tag for redistribution."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--allow-stale-fx",
        action="store_true",
        help="freeze even though the cutoff's exchange rate is at the fill cap",
    )
    parser.add_argument(
        "--validation",
        action="store_true",
        help=(
            "freeze only the three validation files (D-059), in an archive of their own, "
            "so that T30 can be rebuilt from a restored checkout without touching the vintage's archive"
        ),
    )
    args = parser.parse_args()

    if args.validation:
        freeze_validation()
        return

    resolution = snapshot.resolve(list(snapshot.PRODUCING_COMMAND))
    print(snapshot.describe(resolution))
    vintage = resolution["date"]

    problems = check_ready(vintage, args.allow_stale_fx)
    if problems:
        raise SystemExit(
            f"not freezing {vintage}:\n" + "\n".join(f"  - {p}" for p in problems)
        )

    target, digest, n_files = build_archive(vintage)
    _append_manifest(
        [
            {
                "file": str(target.relative_to(config.ROOT)),
                "source": "freeze",
                "series_id": ARCHIVE_SERIES_ID,
                "download_date": vintage,
                "rows": n_files,
                "sha256": digest,
            }
        ]
    )
    size_mb = target.stat().st_size / 1_000_000
    print(f"froze {n_files} files from vintage {vintage}")
    print(f"  {target.relative_to(config.ROOT)}  ({size_mb:.1f} MB)")
    print(f"  sha256 {digest}")
    print(f"  recorded in {config.MANIFEST.relative_to(config.ROOT)}")
    print(
        "\nThis archive is NOT uploaded and is gitignored. Store it outside the "
        "repository (a private release asset or cloud drive) and keep the sha256 "
        "above as its identity; `uv run -m src.ingest.freeze` rebuilds a byte-identical "
        "zip from an unchanged vintage, so the hash can be re-verified at any time."
    )


if __name__ == "__main__":
    main()
