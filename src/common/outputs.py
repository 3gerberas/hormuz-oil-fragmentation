"""The only writer of thesis tables, figures and inline numbers (`ARCHITECTURE.md`).

Every `src` stage routes its output through here rather than calling
`write_csv` itself, so the T##/F## numbering of the detailed plan §11 lives in
one place and no number reaches the manuscript except through a file this
module wrote.

Created by THS-19, the first issue that has a table to ship (T2, roll dates);
it grows a function per output kind as later issues need them, rather than
being written speculatively up front (`ARCHITECTURE.md`).
"""

from __future__ import annotations

import json
import re

import polars as pl

import config


def _display(path) -> str:
    """`path` relative to the repository root, or absolute if it lies outside.

    `relative_to` raises rather than falling back, so a test that redirects
    `config.TABLES` or `config.FIGURES` to a `tmp_path` would fail inside a
    print statement rather than on anything it meant to assert.
    """
    try:
        return str(path.relative_to(config.ROOT))
    except ValueError:
        return str(path)


def write_table(number: int, name: str, df: pl.DataFrame) -> str:
    """Write `reports/thesis/tables/T##_name.csv` and return its stem.

    `number` is the T-number from the detailed plan §11 (T2 -> `T02_`), zero
    padded so the directory sorts in table order rather than lexically. A table the
    plan does not list takes the next number after its last (T22 to T30).

    Note for anyone reading one of these back with Polars: a column that is null
    for the first rows (T2's `roll_gap_pct` is empty for every Brent and WTI row,
    and those come first) is inferred as `String`, because the default inference
    window is 100 rows. Pass `infer_schema_length=None` to get the numeric dtype.
    Typst reads every cell as text, so the thesis is unaffected either way.
    """
    stem = f"T{number:02d}_{name}"
    config.TABLES.mkdir(parents=True, exist_ok=True)
    path = config.TABLES / f"{stem}.csv"
    df.write_csv(path)
    print(f"wrote {_display(path)}  ({df.height} rows)")
    return stem


def write_figure(number: int, name: str, fig) -> str:
    """Write `reports/thesis/figures/F##_name.svg` and return its stem.

    `number` is the F-number from the detailed plan §11, zero padded as for
    tables. SVG because the manuscript is Typst and a vector figure scales with
    the page; `src.common.style` owns how the figure looks, this owns where it goes.

    The figure is closed on the way out, so a stage that builds several does not
    accumulate them and trip matplotlib's open-figure warning.

    `metadata={"Date": None}` suppresses the creation timestamp matplotlib
    otherwise embeds. Without it every rebuild rewrites every figure with a new
    date and `git status` reports all of them as modified, which would make a
    real change impossible to spot in a diff. With it, and with the fixed
    `svg.hashsalt` in `src.common.style`, an unchanged figure re-renders byte for byte
    -- provided the caller has run `src.common.style.apply()`, which is what sets that
    salt. Every stage calls it at the top of `main()`; one that does not would
    still produce a correct figure, but a differently salted one on each run.

    `matplotlib` is imported here rather than at module scope so that the
    table-only stages, and the tests that exercise them, do not pay for it.
    """
    import matplotlib.pyplot as plt

    stem = f"F{number:02d}_{name}"
    config.FIGURES.mkdir(parents=True, exist_ok=True)
    path = config.FIGURES / f"{stem}.svg"
    fig.savefig(path, format="svg", metadata={"Date": None})
    plt.close(fig)
    print(f"wrote {_display(path)}")
    return stem


def update_numbers(values: dict[str, object]) -> None:
    """Merge scalars into `reports/thesis/tables/numbers.json`.

    A merge, not a rewrite: each stage owns only its own keys, and
    `src.run_all` may run one stage alone, which must not blank the others'
    values. Typst reads this file through `template.typ`'s `nums`, so a scalar
    quoted in the prose is never typed by hand (`ARCHITECTURE.md` invariant 6).
    """
    config.TABLES.mkdir(parents=True, exist_ok=True)
    path = config.TABLES / "numbers.json"
    current = json.loads(path.read_text()) if path.exists() else {}
    current.update(values)
    path.write_text(json.dumps(dict(sorted(current.items())), indent=2) + "\n")
    print(f"updated {_display(path)}  ({len(values)} keys)")


# `template.typ` quotes a scalar as `#num("key")`, optionally with a rounding
# argument: `#num("roll_gap_abs_median_pct_sc", digits: 2)`. Matching the call
# here rather than keeping a hand-written list of expected keys means the check
# below cannot drift from the manuscript: a new sentence that quotes a number is
# picked up the next time the pipeline runs.
#
# The match therefore stops at the closing quote of the key and does NOT require
# the call to end there. Anchoring it to `")` instead silently skipped every
# call that passes `digits:` -- two in `appa.typ` when this was written, both
# float keys written by `src.ingest.rolls`, so the check reported success while those
# sentences would have rendered `?key`. Floats are precisely the values that
# need `digits:`, and §7 requires a standard error or interval beside every
# reported number, so that blind spot would have widened with each chapter.
# The key itself is matched as "anything but a quote" rather than as
# `[a-z0-9_]+`: a narrower class silently SKIPS a key it does not recognise,
# which is the same false negative as above wearing a different hat. The failure
# directions are not symmetric -- a spurious complaint is loud and costs a
# minute, while a missed key ships a hole in the PDF -- so this errs towards
# complaining. The cost is that a `#num` call inside a `//` comment would be
# reported; there is no such call today, and the fix would be to delete the
# commented-out call rather than to narrow this pattern.
#
# `#cnt` and `#longdate` are matched as well: they read the same file, and
# `prewar_last_weekly` is published by one stage only. An absent key does not
# fail alike: `#num` and `#longdate` render a red `?key`, but `#cnt` has no
# default, so an absent key fails the Typst build outright.
NUM_KEY_PATTERN = re.compile(r'#(?:num|cnt|longdate)\(\s*"([^"]+)"')


def missing_numbers_keys() -> list[str]:
    """Keys the manuscript quotes that `numbers.json` does not carry.

    The guard covers `#num`, `#cnt` and `#longdate`. `template.typ`'s `#num` and
    `#longdate` render an absent key as a red `?key` rather than failing the Typst
    build, so an incomplete pipeline run produces a PDF that looks finished except
    for holes in the prose; `#cnt` has no default, so an absent key fails the build
    (loud already, but only once Typst runs). (That applies to a key missing
    from the file. A missing file is different: `template.typ`'s
    `json("tables/numbers.json")` fails the build outright, which is already
    loud. This function treats an absent file as every key missing, which is the
    useful answer for a caller deciding whether the pipeline finished.) `src.run_all` calls this after
    a full run and refuses to report success while any key is unresolved.

    Returns the sorted difference, empty when every quoted key is present.
    Extra keys are not reported: a stage may legitimately publish a number the
    prose has not come to quote yet.
    """
    path = config.TABLES / "numbers.json"
    present = set(json.loads(path.read_text())) if path.exists() else set()
    quoted: set[str] = set()
    for typ in sorted(config.THESIS.glob("*.typ")):
        quoted |= set(NUM_KEY_PATTERN.findall(typ.read_text()))
    return sorted(quoted - present)
