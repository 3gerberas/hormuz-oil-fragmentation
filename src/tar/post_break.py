"""The post-break band threshold model and its comparison with the pre-war one, T32 and T33 (THS-52 / CORE-04).

    uv run -m src.run_all --stage post_break

Did the band of inaction widen after the closure? T17 estimates the band of the pre-war spread; this
stage estimates it on the post-break spread, `config.BREAK` to `config.CUTOFF`, with the same model
(`core_lib.threshold`), the same four steps of Fattouh, the same trimming, grid and delays, and then
sets the two thresholds side by side.

**The spread is the pre-war one, out of sample.** The relation of Brent on Shanghai and WTI is
fitted on the rows up to `config.PREWAR_END` and evaluated on the post-break rows, as `src.common.spread`
does for the break searches. It is run in both currencies of Shanghai, dollars and yuan (THS-53); the
dollar rows and keys are the headline, the yuan ones sit beside them (`tarpost_cny_*`), and the two
currencies have separate bootstrap streams. The threshold is in dollars per barrel of Brent either way,
because Brent is the dependent variable of the relation. The threshold is then in the same dollars per barrel as T17's, so the two
are comparable. The post-break spread does not have the pre-war one's moments: it is centred on a
positive mean and is about twice as volatile (`tarpost_spread_mean`, `tarpost_spread_sd`).

**Two arms (T32).** The headline arm is the symmetric band around zero, the pre-registered model. The
re-centred arm subtracts the post-break mean from the spread first, so that a reader can see how much of
any difference in the band is the shift of the mean and not a change in the width. Only the headline arm
has the Caner-Hansen bootstrap and the interval for the threshold; the other carries the estimates.

**Daily only.** The weekly post-break window is too short for a three-regime model: the smaller outer
regime holds a handful of rows (`tarpost_weekly_outer_min` to `_max`, over the delays). No weekly
post-break threshold is estimated, reported or compared; the counts are the reason.

**Widened (T33).** "The band widened" is claimed only if the post-break threshold is above the pre-war
one at the delay and the two 90 per cent bootstrap intervals do not overlap (`PROPOSAL.md` §10). It is
read at every delay, on the independent-draw interval and on the block one, which T17 reports side by
side. An interval that is not defined (every draw ran away) is not evidence of anything, so it cannot
make a band widen, and one marked unreliable (more than `inference.UNRELIABLE` of the draws ran away,
as T17 marks it) is not read as a 90 per cent interval: `widened` is the rule on the intervals as they
stand, `reliable` says both sides rest on enough draws, and `claim` is the two together, the only one
the thesis may call a widening. The pre-war side is read from T17, so this stage follows `tar`.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import polars as pl

import config
from core_lib import threshold
from src.cointegration import prewar, reconcile
from src.common import outputs
from src.tar import inference, tar

#: Marks the seeds of this table, so that no other can draw from its streams (T17's is 17).
SEED_TAG = 32
HEADLINE_ARM = "Pre-war relation, centred at zero"
RECENTRED_ARM = "Re-centred on the post-break mean"
ARMS = (HEADLINE_ARM, RECENTRED_ARM)
#: The columns of T17 that T33 sets beside the post-break ones.
PRE_T17 = "T17_tar_prewar.csv"
BREAK = dt.date.fromisoformat(config.BREAK)


def post_spread(
    panels: dict, frequency: str = tar.DAILY, currency: str = "USD"
) -> tuple[np.ndarray, float]:
    """The spread of the post-break rows of `frequency`, from the pre-war relation with Shanghai in
    `currency`, and the mean Brent price over them. The relation is fitted on the rows up to
    `config.PREWAR_END` of the full panel."""
    full = reconcile.cell_rows(panels, frequency, reconcile.FULL, reconcile.PRESERVED)
    z = tar.cell_spread(full, currency)
    after = (full["date"] >= BREAK).to_numpy()
    return z[after], float(full.filter(pl.col("date") >= BREAK)["brent"].mean())


def prewar_sd(panels: dict, currency: str = "USD") -> float:
    """The standard deviation of the same spread over the rows up to `config.PREWAR_END`."""
    full = reconcile.cell_rows(panels, tar.DAILY, reconcile.FULL, reconcile.PRESERVED)
    before = (full["date"] <= dt.date.fromisoformat(config.PREWAR_END)).to_numpy()
    return float(np.std(tar.cell_spread(full, currency)[before], ddof=1))


def currency_rows(
    panels: dict, currency: str, reps: int, workers: int | None
) -> list[dict]:
    """The T32 rows of one currency: each arm at every delay, and on the headline arm the bootstrap.
    The stream of a currency is its place in `tar.CURRENCIES`, so the dollar draws are the ones T32
    had before the yuan was added."""
    z, price = post_spread(panels, currency=currency)
    cell = {
        "frequency": tar.DAILY,
        "calendar": reconcile.PRESERVED,
        "currency": currency,
        "headline_cell": currency == "USD",
        "mean_brent": price,
    }
    rows = []
    for arm, series in ((HEADLINE_ARM, z), (RECENTRED_ARM, z - z.mean())):
        made = tar.spread_rows(series, tar.DAILY, cell)
        if reps and arm == HEADLINE_ARM:
            drawn = inference.run(
                series,
                made[0]["k"],
                tar.DELAYS[tar.DAILY],
                tar.CURRENCIES.index(currency),
                reps,
                workers,
                tar.TRIM,
                tar.GRID,
                config.BLOCK,
                SEED_TAG,
            )
            made = [{**row, **drawn[row["m"]]} for row in made]
        rows += [{"arm": arm, **row} for row in made]
    return rows


def build(
    panels: dict[tuple[str, str], pl.DataFrame],
    reps: int = config.N_BOOT,
    workers: int | None = None,
) -> pl.DataFrame:
    """T32: the post-break rows, one for each currency, delay and arm, and on the headline arm the
    bootstrap p-values and intervals from `reps` draws of each kind. With no draws, the point
    estimates alone."""
    rows = [
        row
        for currency in tar.CURRENCIES
        for row in currency_rows(panels, currency, reps, workers)
    ]
    table = pl.DataFrame(rows, infer_schema_length=None)
    return table.with_columns(pl.col(pl.Float64).round_sig_figs(tar.DIGITS))


def overlap(lo_a: float, hi_a: float, lo_b: float, hi_b: float) -> bool | None:
    """Whether two closed intervals share a point; none if either is not defined."""
    if any(np.isnan(v) for v in (lo_a, hi_a, lo_b, hi_b)):
        return None
    return lo_a <= hi_b and lo_b <= hi_a


def widened(lam_pre: float, lam_post: float, shared: bool | None) -> bool:
    """The post-break band is wider if its threshold is higher and the intervals do not overlap."""
    return bool(lam_post > lam_pre and shared is False)


def comparison(pre: pl.DataFrame, post: pl.DataFrame) -> pl.DataFrame:
    """T33: for each currency and delay, the pre-war threshold with its intervals beside the post-break
    one, whether the intervals overlap and whether the band widened, on the independent and the block
    interval.

    `pre` is T17 and `post` is T32; for each currency only the daily cell of T17 that keeps the
    negative day and the headline arm of T32 are compared, the cells that carry the bootstrap. A
    currency is only ever set against itself.
    """
    rows = []
    for currency in tar.CURRENCIES:
        before = pre.filter(
            (pl.col("frequency") == tar.DAILY)
            & (pl.col("calendar") == reconcile.PRESERVED)
            & (pl.col("currency") == currency)
        )
        after = post.filter(
            (pl.col("arm") == HEADLINE_ARM) & (pl.col("currency") == currency)
        )
        rows += compare_currency(before, after, currency)
    return pl.DataFrame(rows, infer_schema_length=None)


def compare_currency(
    before: pl.DataFrame, after: pl.DataFrame, currency: str
) -> list[dict]:
    """The T33 rows of one currency, one for each delay of `after`."""
    rows = []
    for m in sorted(after["m"].to_list()):
        a = before.filter(pl.col("m") == m).row(0, named=True)
        b = after.filter(pl.col("m") == m).row(0, named=True)
        reliable = not (bool(a["lam_unreliable"]) or bool(b["lam_unreliable"]))
        row = {
            "currency": currency,
            "m": m,
            "headline_m": m == tar.HEADLINE_M,
            "reliable": reliable,
            "lam_pre": a["lam"],
            "lam_post": b["lam"],
            "diff": b["lam"] - a["lam"],
            "ratio": b["lam"] / a["lam"],
            "unreliable_pre": bool(a["lam_unreliable"]),
            "unreliable_post": bool(b["lam_unreliable"]),
            "at_bound_pre": bool(a["at_bound"]),
            "at_bound_post": bool(b["at_bound"]),
            "n_low_post": b["n_low"],
            "n_in_post": b["n_in"],
            "n_high_post": b["n_high"],
        }
        for tag, lo, hi in (
            ("", "lam_lo", "lam_hi"),
            ("_block", "lam_lo_block", "lam_hi_block"),
        ):
            row |= {
                f"lo_pre{tag}": a[lo],
                f"hi_pre{tag}": a[hi],
                f"lo_post{tag}": b[lo],
                f"hi_post{tag}": b[hi],
            }
            shared = overlap(a[lo], a[hi], b[lo], b[hi])
            row[f"overlap{tag}"] = shared
            row[f"widened{tag}"] = widened(a["lam"], b["lam"], shared)
            row[f"claim{tag}"] = row[f"widened{tag}"] and reliable
        rows.append(row)
    return rows


def weekly_outer(panels: dict) -> tuple[int, int, int]:
    """Why the weekly post-break window is not estimated: its rows, and the fewest and the most rows
    that the smaller outer regime holds, over the delays, in the band model at the Akaike lag."""
    z, _ = post_spread(panels, tar.WEEKLY)
    k = threshold.select_lag(z, tar.KMAX[tar.WEEKLY])["aic"]
    smaller = []
    for m in tar.DELAYS[tar.WEEKLY]:
        fit = threshold.statistics(z, k, m, tar.TRIM, tar.GRID)["fit"]
        smaller.append(min(fit["n_low"], fit["n_high"]))
    return len(z), min(smaller), max(smaller)


#: The stem of the keys of each currency: the dollar keys are the headline and keep the names they had.
STEM = {"USD": "tarpost_", "CNY": "tarpost_cny_"}


def currency_scalars(
    post: pl.DataFrame,
    compared: pl.DataFrame,
    z: np.ndarray,
    pre_sd: float,
    currency: str,
) -> dict[str, int | float | str]:
    """The numbers the prose quotes about the post-break threshold of one currency and its comparison.

    `tarpost_*` (`tarpost_cny_*` for the yuan) read the headline arm at the headline delay
    (`tar.HEADLINE_M`) from `tar.KEYS`, with the threshold's range over the delays (`_lam_min`,
    `_lam_max`) and `_delays` how many there are; `_rc_lam`, `_lam_min` and `_lam_max` are the
    re-centred arm's. From T33: `_lam_pre` and `_diff` at the headline delay, and over the delays how
    many are `_widened` and `_overlap` on the independent interval and on the block one (`_block`), how
    many `_claim`s (widened on intervals that both rest on enough draws) and how many delays are
    `_reliable`. `_dropped_pct` is the share of the independent threshold draws at the headline delay
    that ran away, in per cent. `_spread_mean` and `_spread_sd` are the post-break spread's,
    `_prewar_spread_sd` the pre-war one's.
    """
    s = STEM[currency]
    post = post.filter(pl.col("currency") == currency)
    compared = compared.filter(pl.col("currency") == currency)
    head = post.filter(pl.col("arm") == HEADLINE_ARM)
    row = head.filter(pl.col("headline_m")).row(0, named=True)
    out: dict[str, int | float | str] = {
        f"{s}{key}": row[column] for key, column in tar.KEYS.items()
    }
    out |= {
        f"{s}lam_min": head["lam"].min(),
        f"{s}lam_max": head["lam"].max(),
        f"{s}delays": head.height,
        f"{s}p_sup_wald_max": head["p_sup_wald"].max(),
        f"{s}t_out_sig": int((head["p_t_out"] < tar.SIGNIFICANCE).sum()),
        f"{s}bound_delays": int(head["at_bound"].sum()),
        f"{s}unreliable_delays": int(head["lam_unreliable"].sum()),
        f"{s}dropped_pct": 100 * row["lam_dropped"],
        f"{s}mean_brent": row["mean_brent"],
        f"{s}k_bic": row["k_bic"],
    }
    recentred = post.filter(pl.col("arm") == RECENTRED_ARM)
    out |= {
        f"{s}rc_lam": recentred.filter(pl.col("headline_m"))["lam"][0],
        f"{s}rc_lam_min": recentred["lam"].min(),
        f"{s}rc_lam_max": recentred["lam"].max(),
    }
    at = compared.filter(pl.col("headline_m")).row(0, named=True)
    out |= {
        f"{s}lam_pre": at["lam_pre"],
        f"{s}diff": at["diff"],
        f"{s}ratio": at["ratio"],
        f"{s}widened_headline": int(at["widened"]),
        f"{s}widened_headline_block": int(at["widened_block"]),
        f"{s}claim_headline": int(at["claim"]),
        f"{s}claim_headline_block": int(at["claim_block"]),
        f"{s}widened": int(compared["widened"].sum()),
        f"{s}widened_block": int(compared["widened_block"].sum()),
        f"{s}claim": int(compared["claim"].sum()),
        f"{s}claim_block": int(compared["claim_block"].sum()),
        f"{s}reliable": int(compared["reliable"].sum()),
        f"{s}overlap": int(compared["overlap"].fill_null(False).sum()),
        f"{s}overlap_block": int(compared["overlap_block"].fill_null(False).sum()),
        f"{s}higher": int((compared["diff"] > 0).sum()),
        f"{s}spread_mean": float(np.mean(z)),
        f"{s}spread_sd": float(np.std(z, ddof=1)),
        f"{s}prewar_spread_sd": pre_sd,
    }
    return out


def scalars(
    post: pl.DataFrame,
    compared: pl.DataFrame,
    spreads: dict[str, tuple[np.ndarray, float]],
    weekly: tuple[int, int, int],
) -> dict[str, int | float | str]:
    """The numbers of `currency_scalars` for each currency in `spreads` (the post-break spread and the
    pre-war standard deviation of each), and the counts that say why the weekly window is not run,
    `tarpost_weekly_nobs`, `_weekly_outer_min` and `_weekly_outer_max` (dollars), and `tarpost_reps`."""
    out: dict[str, int | float | str] = {}
    for currency, (z, pre_sd) in spreads.items():
        out |= currency_scalars(post, compared, z, pre_sd, currency)
    out |= {
        "tarpost_weekly_nobs": weekly[0],
        "tarpost_weekly_outer_min": weekly[1],
        "tarpost_weekly_outer_max": weekly[2],
        "tarpost_reps": config.N_BOOT,
    }
    return out


def main() -> None:
    panels = prewar.load_panels()
    post = build(panels)
    pre = pl.read_csv(config.TABLES / PRE_T17)
    compared = comparison(pre, post)
    outputs.write_table(32, "tar_postbreak", post)
    outputs.write_table(33, "tar_comparison", compared)
    spreads = {
        currency: (
            post_spread(panels, currency=currency)[0],
            prewar_sd(panels, currency),
        )
        for currency in tar.CURRENCIES
    }
    outputs.update_numbers(scalars(post, compared, spreads, weekly_outer(panels)))


if __name__ == "__main__":
    main()
