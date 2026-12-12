"""Single source of truth for dates, paths and seeds (`ARCHITECTURE.md` invariant 1).

Never hard-code any of these elsewhere. Changing CUTOFF and rerunning
`uv run -m src.run_all` must regenerate every table and figure.
"""

from pathlib import Path

START = "2018-03-26"
CUTOFF = "2026-09-30"
BREAK = "2026-03-02"
FFR_END = "2023-06-30"

# The replication target's own effective start, which is NOT our START. FFR's
# published counts (1373 daily, 273 weekly) reconcile only from 2018-03-27:
# its v3 revision silently dropped 2018-03-26, SC's launch day, even though the
# paper still prints t0 = 03/26/2018. Starting from START instead reproduces
# v1's 1374/274 -- which is how this constant was found, by the panel missing
# the published count by exactly one (decision log D-016).
FFR_START = "2018-03-27"

# The replication target's out-of-sample test window opens here (D-007). Only
# its start is needed: it ends at FFR_END. Used to count the Mondays and
# Fridays in that window, which is the evidence that its weekly series is
# Monday-sampled -- 52 Mondays against 53 Fridays, where the paper reports 52.
FFR_TEST_START = "2022-07-01"

# The short sample of the alpha reconciliation (PROPOSAL section 4.2): Di, Zhang
# and Farnoosh estimate on 2018-03 to 2019-12, and find Shanghai does not adjust.
# Our panels start at START and FFR's at FFR_START; the sample ends here (D-036).
RECON_END = "2019-12-31"

# The day WTI settled at -$37.63. The replication target silently removes it,
# which is what reconciles its 1374 daily to 1373 and 274 weekly to 273; our
# own panels keep it (D-016). Here rather than in a module because section 5
# allows no hard-coded date anywhere else.
WTI_NEGATIVE_SETTLEMENT = "2020-04-20"
PREWAR_END = "2026-02-27"

# The 2022 validation (D-059). The event is Russia's invasion of Ukraine; Liao and Wang (2026) take it as the
# known intervention date and estimate their pre-intervention baseline on their daily sample from VALIDATION_START
# to VALIDATION_EVENT inclusive (1,514 common-calendar rows; 939 follow it to 1 January 2026).
VALIDATION_EVENT = "2022-02-24"
VALIDATION_START = "2016-01-04"
VALIDATION_END = "2026-01-01"

FILL_CAP = 3
SEED = 20260925
N_BOOT = 2000
BLOCK = 20

# Roll-table detection (THS-18/THS-19). ROLL_SEARCH_DAYS is the window, in
# business days each side of a contract's computed expiry, searched for an
# anomalous jump in the continuous series. ROLL_JUMP_Z is how many robust
# standard deviations (MAD-based) a day's return must clear to be flagged as
# the roll date instead of the computed expiry itself. The return itself is a
# sign-safe one (diff(price) / abs(previous price)), not a log-return -- a log
# return is NaN across WTI's negative 2020-04-20 settlement (src/ingest/rolls.py).
ROLL_SEARCH_DAYS = 5
ROLL_JUMP_Z = 4.0

ROOT = Path(__file__).resolve().parent
DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
# Frozen raw snapshots (THS-23). Gitignored: the archive is stored outside the
# repository and identified by the sha256 recorded in MANIFEST.csv (§6 rule 7).
DATA_FROZEN = ROOT / "data" / "frozen"
LOG = ROOT / "data" / "log"
MANIFEST = LOG / "MANIFEST.csv"
THESIS = ROOT / "reports" / "thesis"
TABLES = THESIS / "tables"
FIGURES = THESIS / "figures"
IMAGES = THESIS / "images"


def raw_dir(download_date: str) -> Path:
    """The data/raw/ subdirectory holding one calendar day's downloads.

    Files land at `raw_dir(download_date) / "<name>.csv"`, e.g.
    `data/raw/2026-09-27/brent_futures.csv`. One folder per day rather than a
    date suffix on every filename, matching the same convention as
    `docs/research/<date>/` and `log_dir`.
    """
    return DATA_RAW / download_date


def log_dir(date: str) -> Path:
    """The data/log/ subdirectory holding one calendar day's run logs.

    Files land at `log_dir(date) / "<command>_<time>.jsonl"`, e.g.
    `data/log/2026-09-27/download_194549Z.jsonl` -- one folder per day, matching
    `raw_dir`, with only the time-of-day left in the filename since the date
    is already the folder name. The time component keeps multiple runs on the
    same day as separate files. `data/log/` also holds `MANIFEST.csv` directly
    (not inside a date folder), moved here from `data/MANIFEST.csv` so every
    downloaded-data artifact lives under `data/` (decision log D-012); it is
    the one file in this directory that is committed, the rest is gitignored.
    """
    return LOG / date
