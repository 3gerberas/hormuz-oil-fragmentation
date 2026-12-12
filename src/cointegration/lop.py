"""The law-of-one-price test on each pair, T16 (THS-51 / CORE-03).

The strong form of the law of one price says the spread between two benchmarks has a
coefficient of one: the cointegrating vector is `(1, -1)` on the pair
(`docs/plan/PROPOSAL.md` section 4, Stage C). It is tested inside the thesis's own
three-series system, so the relation is the one the adjustment coefficients of T15
belong to, and not in a separate two-series model: Johansen's likelihood-ratio test
(`core_lib.vecm_tests.lr_beta_restriction`) that the rank-one vector is `(1, -1, 0)`,
`(1, 0, -1)` or `(0, 1, -1)` (Brent and Shanghai, Brent and WTI, Shanghai and WTI), with
`N - 1 = 2` degrees of freedom.

**The cells are T14's**: the pre-war and the post-break window, daily and weekly, the
pre-war window on both calendars of D-043, USD levels and logarithms where defined, and
every order T14 runs (`split_sample.specifications`). The post-break rows are descriptive
and carry the same `thin` flag. Rank one is imposed, as in T9, whatever the trace test says
in the cell; the free `beta` is beside each row, normalised on Brent, so that a rejection
shows what the data prefer.

**What a rejection means.** The test is of the vector, not of the relation: it does not
say that the pair is not cointegrated, and a pair absent from the estimated relation
(a free coefficient near zero) is rejected as a matter of course. The rows are not
corrected for the three pairs tried.
"""

from __future__ import annotations

import numpy as np
import polars as pl

from core_lib import vecm_tests
from src.cointegration import johansen, prewar, split_sample
from src.common import outputs

#: The vectors, in `johansen.SERIES` order (Brent, Shanghai, WTI), by pair.
PAIRS = {
    "Brent and Shanghai": (1.0, -1.0, 0.0),
    "Brent and WTI": (1.0, 0.0, -1.0),
    "Shanghai and WTI": (0.0, 1.0, -1.0),
}
LEVEL = 0.05


def rows_for(
    frequency: str, window: str, calendar: str, frame: pl.DataFrame
) -> list[dict]:
    """T16 rows for one cell: one per specification and pair."""
    cell = split_sample.cell_columns(frequency, window, calendar, frame)
    rows = []
    for transform, y, k, pick in split_sample.specifications(window, frame):
        free = vecm_tests.reduced_rank_beta(y, k)
        t_eff = len(y) - 1 - k
        for pair, beta in PAIRS.items():
            test = vecm_tests.lr_beta_restriction(y, k, np.array(beta))
            rows.append(
                {
                    **cell,
                    "transform": transform,
                    "k_ar_diff": k,
                    "nobs": len(y),
                    "t_eff": t_eff,
                    "pair": pair,
                    "lr": test["lr"],
                    "df": test["df"],
                    "p": test["p"],
                    "reject": test["p"] < LEVEL,
                    "beta_brent": float(free[0]),
                    "beta_shanghai": float(free[1]),
                    "beta_wti": float(free[2]),
                    "sic_selected": pick["sic_selected"],
                    "aic_selected": pick["aic_selected"],
                    "thin": split_sample.is_thin(k, t_eff),
                    "headline": transform == johansen.HEADLINE_TRANSFORM
                    and k == johansen.HEADLINE_LAGS,
                }
            )
    return rows


def build() -> pl.DataFrame:
    """T16 as a frame."""
    panels = prewar.load_panels()
    rows = []
    for frequency, window, calendar in split_sample.cells():
        frame = split_sample.window_rows(panels, frequency, window, calendar)
        rows += rows_for(frequency, window, calendar, frame)
    return pl.DataFrame(rows, infer_schema_length=None)


def slug(text: str) -> str:
    return text.lower().replace(" and ", "_")


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the prose quotes about the law of one price.

    `lop_lr_<pair>_<window>_<frequency>` and `lop_p_...` are the statistic and its p-value
    on the headline cell: USD levels, two lagged differences, 2020-04-20 kept, with the
    pair `brent_shanghai`, `brent_wti` or `shanghai_wti`, the window `pre` or `post`.
    `lop_rejected_<pair>_<window>` counts, over every specification of the window that is
    not thin, those rejected at 5 per cent, and `lop_specs_<window>` how many there are.
    """
    out = {}
    head = table.filter(
        pl.col("headline") & (pl.col("calendar") == split_sample.PRESERVED)
    )
    for row in head.iter_rows(named=True):
        tag = f"{slug(row['pair'])}_{split_sample.tag(row['window'], row['frequency'])}"
        out[f"lop_lr_{tag}"] = row["lr"]
        out[f"lop_p_{tag}"] = row["p"]
    solid = table.filter(~pl.col("thin"))
    for (pair, window), part in solid.group_by("pair", "window"):
        when = "pre" if window == split_sample.PRE else "post"
        out[f"lop_rejected_{slug(pair)}_{when}"] = int(part["reject"].sum())
        out[f"lop_specs_{when}"] = part.height
    return out


def main() -> None:
    table = build()
    outputs.write_table(16, "lop_beta_restriction", table)
    outputs.update_numbers(scalars(table))


if __name__ == "__main__":
    main()
