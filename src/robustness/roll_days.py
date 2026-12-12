"""The roll-day checks of the adversarial review (THS-57, D-072).

The headline model runs on unadjusted front-line levels (`ARCHITECTURE.md` invariant 4), so on a roll
day the series steps from one contract to the next. The roll table (T2) dates every roll. A reviewer
asks whether the contrast between the windows is a property of the market or of the roll calendar.

- **Arms.** A one-day dummy on every roll day of the chosen series (on the next row when Shanghai did
  not trade that day, since the step is then in that row's change), in the Johansen step and in the
  regression, so the vector is re-estimated without those days: every roll day (A), the SC rolls and
  the Brent and WTI rolls the jump detector found (B, the only Brent and WTI rolls that are not
  assumed from the expiry rule), the SC rolls alone (C), the Brent and WTI rolls alone (D). Beside
  them arm A with the vector held at the headline's, which separates what the days do to the
  adjustment from what they do to the vector, and SC's measured gaps taken out of its level (the
  series of T29), which is a crude arm: a back-adjusted level is not a price.
- **Placebo.** The same number of dummies on days chosen at random from those that are not roll
  days, `PLACEBO_DRAWS` times, so that the effect of arm A can be read against the effect of that
  many dummies.
- **Shares.** What share of the rows, and of the numerator of the adjustment coefficient, the roll
  days carry (Frisch and Waugh; `vecm_tests.alpha_contributions`).
"""

from __future__ import annotations

from bisect import bisect_left

import numpy as np
import polars as pl

import config
from core_lib import vecm_tests
from src.breaks import closure_checks
from src.cointegration import split_sample
from src.robustness import arms
from src.robustness.arms import SC, K, blank, fit, row

SEED_TAG = 35
PLACEBO_DRAWS = 300
CHECK = "roll_days"
PLACEBO_ARM = "placebo, dummies on random non-roll days (medians)"

GROUPS = {
    "A every roll day": pl.lit(True),
    "B SC rolls and detected Brent and WTI rolls": (pl.col("series") == "SC")
    | (pl.col("method") == "jump_detected"),
    "C SC rolls only": pl.col("series") == "SC",
    "D Brent and WTI rolls only": pl.col("series") != "SC",
}
SHARED = {
    "SC": pl.col("series") == "SC",
    "Brent and WTI": pl.col("series") != "SC",
    "any series": pl.lit(True),
}


def days_of(t2: pl.DataFrame, selector: pl.Expr) -> set:
    return set(t2.filter(selector)["roll_date"].to_list())


def window_pair(panels: dict) -> dict:
    """Each window's dates and headline levels, on the calendar that keeps every day."""
    out = {}
    for window in (split_sample.PRE, split_sample.POST):
        frame = split_sample.window_rows(
            panels, "Daily", window, split_sample.PRESERVED
        )
        out[window] = (frame["date"].to_list(), arms.headline_levels(frame))
    return out


def stepped_rows(dates: list, days: set) -> list[int]:
    """The rows the roll days step on: a day's own row or, when Shanghai did not trade that day (its
    holidays, on which Brent and WTI still roll), the next one, whose change carries the step. Days
    outside the window are left out."""
    first, last = dates[0], dates[-1]
    return sorted({bisect_left(dates, d) for d in days if first <= d <= last})


def dummies(dates: list, days: set) -> np.ndarray:
    return vecm_tests.impulse_columns(len(dates), stepped_rows(dates, days), K)


def contrast(windows: dict, days: set | None, held: bool = False) -> tuple[dict, dict]:
    """Both windows' fits with a dummy on each of `days` (none if `days` is None)."""
    fits = []
    for window in (split_sample.PRE, split_sample.POST):
        dates, y = windows[window]
        exog = None if days is None else dummies(dates, days)
        beta = vecm_tests.reduced_rank_beta(y, K) if held else None
        fits.append(fit(y, K, exog, beta))
    return fits[0], fits[1]


def arm_rows(panels: dict, t2: pl.DataFrame) -> list[dict]:
    windows = window_pair(panels)
    rows = [row(CHECK, "none (headline)", K, *contrast(windows, None))]
    for arm, selector in GROUPS.items():
        rows.append(row(CHECK, arm, K, *contrast(windows, days_of(t2, selector))))
    every = days_of(t2, GROUPS["A every roll day"])
    held = contrast(windows, every, held=True)
    rows.append(row(CHECK, "A, vector held at the headline's", K, *held))
    adjusted = window_pair(closure_checks.adjust_panels(panels, t2))
    rows.append(
        row(
            CHECK,
            "SC measured gaps removed from its level",
            K,
            *contrast(adjusted, None),
        )
    )
    return rows


def placebo_row(panels: dict, t2: pl.DataFrame, reference: dict) -> dict:
    """`PLACEBO_DRAWS` draws of as many dummies as arm A has, on days that are not roll days."""
    windows = window_pair(panels)
    every = days_of(t2, GROUPS["A every roll day"])
    rng = np.random.default_rng([config.SEED, SEED_TAG])
    pools, counts = {}, {}
    for window, (dates, _) in windows.items():
        rolls = set(stepped_rows(dates, every))
        pools[window] = [i for i in range(len(dates)) if i not in rolls and i > K]
        counts[window] = dummies(dates, every).shape[1]
    draws = []
    for _ in range(PLACEBO_DRAWS):
        fits = []
        for window, (dates, y) in windows.items():
            chosen = rng.choice(pools[window], counts[window], replace=False)
            fits.append(fit(y, K, vecm_tests.impulse_columns(len(dates), chosen, K)))
        z = (fits[0]["alpha"] - fits[1]["alpha"]) / np.hypot(
            fits[0]["se"], fits[1]["se"]
        )
        draws.append((fits[0]["alpha"], fits[1]["alpha"], z))
    d = np.array(draws)
    return blank(
        CHECK,
        PLACEBO_ARM,
        k_ar_diff=K,
        n_dummy_pre=counts[split_sample.PRE],
        n_dummy_post=counts[split_sample.POST],
        alpha_pre=float(np.median(d[:, 0])),
        alpha_post=float(np.median(d[:, 1])),
        z=float(np.median(d[:, 2])),
        draws=PLACEBO_DRAWS,
        alpha_pre_p05=float(np.percentile(d[:, 0], 5)),
        alpha_pre_p95=float(np.percentile(d[:, 0], 95)),
        share_at_or_below=float((d[:, 0] <= reference["alpha_pre"]).mean()),
    )


def share_rows(panels: dict, t2: pl.DataFrame) -> list[dict]:
    """The share of the rows and of the numerator of alpha_SC that the roll days carry, before the
    war. After the closure the estimate is nearly zero, so a share of it is not a share of anything."""
    rows = []
    for window, (dates, y) in window_pair(panels).items():
        if window != split_sample.PRE:
            continue
        beta = vecm_tests.reduced_rank_beta(y, K)
        contrib, _ = vecm_tests.alpha_contributions(y, K, beta, SC)
        for group, selector in SHARED.items():
            days = days_of(t2, selector)
            mask = np.isin(np.arange(K + 1, len(dates)), stepped_rows(dates, days))
            rows.append(
                blank(
                    "roll_share",
                    group,
                    window=window,
                    k_ar_diff=K,
                    row_share=float(mask.mean()),
                    numerator_share=float(contrib[mask].sum() / contrib.sum()),
                )
            )
    return rows


def roll_rows(panels: dict, t2: pl.DataFrame) -> list[dict]:
    rows = arm_rows(panels, t2)
    reference = next(r for r in rows if r["arm"].startswith("A every"))
    return rows + [placebo_row(panels, t2, reference)] + share_rows(panels, t2)
