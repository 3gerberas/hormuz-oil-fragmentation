"""Coverage backtests of the pre-war value at risk against the closure, and the shortfall it left out:
T20 and F8 (THS-61, D-077, D-078).

    uv run -m src.run_all --stage backtest

**The forecast is the pre-war VaR.** A refiner who sized the book with the value at risk of the
pre-war window (`src.risk.var`) held that number through the closure; the question is whether the
post-break returns exceeded it as often as the level promised. For each hedge instrument, arm of
`returns`, position (unhedged, or hedged with the pre-war ratio of the same arm) and level (95 and
99 per cent), the VaR of the pre-war window is the forecast and a **hit** is a post-break return
strictly below minus it. The hit sequence, in the order of the days, goes to Kupiec's
unconditional-coverage test, Christoffersen's independence test and their sum, the conditional
coverage (`core_lib.coverage`), and beside Kupiec's two-sided chi-squared test goes the exact
one-sided binomial test of too many hits, because at 99 per cent the post-break window holds about
one expected hit and the asymptotic reference is poor there (D-077). No level is the primary one:
both are reported and no verdict is written into the table.

**Two sides.** A holder of barrels loses when the price falls and a refiner, who buys them, when it
rises, so every row is tested on both tails (`returns.SIDES`, D-078): the price-fall side is the lower
tail of the returns, as in D-077, and the price-rise side is the lower tail of the negated returns,
with the same pre-war ratio. A hit of the price-rise side is a post-break return above the pre-war
VaR of the negated returns. The rows, seeds and keys of the price-fall side are those of D-077; the
price-rise keys carry `rise`. F8 draws both tails in each panel.

**The return across the closure is not scored.** The return from the last pre-war day (27 February)
to the first post-break one (2 March) belongs to neither window (`returns`), so it is neither in the
pre-war sample that fixes the forecast nor among the returns scored. It is a gain of 6.95 per cent for
the exposure, a roll row of both legs, and below minus the price-fall VaR at neither level in either
position, so scoring it would add no price-fall hit and one quiet day to that sequence (D-077). It is
above the price-rise VaR at both levels, so for the refiner it is a loss that this test leaves out. The
headline arm would drop it as a roll row in any case; in the unadjusted arm each price-rise hit count
is one short of what scoring it would give (D-078). T20 records it: each row has the return across the
closure of its position (`closure_return`) and whether it would be a hit against the row's forecast
(`closure_beyond`), and the keys `bt_closure_*` publish the return and the rows beyond each side's
forecast (D-079).

**The roll rows dropped in the headline arm are not hit-free days.** The hit sequence is the
sequence of the kept returns, so two kept returns can be separated by a dropped roll row and
independence is read on neighbours in the kept sample; the unadjusted arm keeps every row
(limitations, D-077).

**The shortfall it left out.** Each row also carries the extra shortfall, the expected shortfall of
the post-break window less that of the pre-war window at the same level, in dollars per barrel (the
reference price of `var`), with a percentile interval from the post-break draws less the pre-war
draws (`core_lib.coverage.risk_draws`, separate streams for the two windows, which are disjoint) and
the share of those differences at or below zero. At 99 per cent the post-break tail holds two
returns and the interval says so.

Each row has its own seeds (`seed`), `config.N_BOOT` draws and mean block `config.BLOCK`, at the
interval level of `rolling.LEVEL`; the ratio and the VaR use no draws.
"""

from __future__ import annotations

import numpy as np
import polars as pl

import config
from core_lib import coverage
from src.cointegration import prewar
from src.common import outputs, style
from src.risk import hedge, returns, var
from src.risk.returns import ARMS, DROPPED, HEDGES, POSITIONS, POST, PRE, SIDES

#: Marks the seeds of this table (T20); 17, 32, 34, 35, 36 and 37 are other tables'.
SEED_TAG = 38
#: The confidence levels of the forecasts, those of T19.
LEVELS = var.LEVELS
#: Significant digits a float of T20 keeps, so that a rebuild does not change its last bit.
DIGITS = 12
#: The key suffix of each arm, as in T19.
SUFFIX = var.SUFFIX
#: The labels in F8, in the order of `SIDES`, of the post-break returns that exceed the 95 per cent
#: forecast of each side.
HIT_LABELS = ("price-fall hit (95 per cent)", "price-rise hit (95 per cent)")
#: The colour of each side in F8.
COLOURS = ("#b2182b", "#2166ac")
#: The columns of a row that a key quotes.
QUOTED = (
    "hits",
    "expected",
    "kupiec_p",
    "binom_p",
    "ind_p",
    "cc_p",
    "es_extra_usd",
    "es_extra_usd_lo",
    "es_extra_usd_hi",
)


def seed(
    hedge_name: str, arm: str, position: int, level: int, side: int = 0
) -> list[int]:
    """The seed of one row, to which a window index is appended for each window's draws (0 the
    pre-war window, 1 the post-break one); `position`, `level` and `side` are indices into
    `POSITIONS`, `LEVELS` and `SIDES` (`returns.side_position`)."""
    return returns.seed(
        SEED_TAG, hedge_name, arm, returns.side_position(position, side), level
    )


def backtest_row(
    pre: np.ndarray,
    post: np.ndarray,
    level: float,
    seed: list[int],
    price: float,
    reps: int,
) -> dict:
    """The backtest of one position at `level`: the VaR of the returns `pre` as the forecast of the
    returns `post`, the four tests of the hit sequence, and the extra shortfall with its interval
    in dollars (`price` times a return). The draws of the two windows come from `seed` with the
    window index (0 pre-war, 1 post-break) appended."""
    cutoff = coverage.value_at_risk(pre, level)
    hits = coverage.exceedances(post, cutoff)
    uc = coverage.kupiec(hits, level)
    ind = coverage.independence(hits)
    cc = coverage.conditional_coverage(hits, level)
    exact = coverage.binomial_excess(hits, level)
    draws = [
        coverage.risk_draws(x, level, config.BLOCK, reps, [*seed, w])[:, 1]
        for w, x in enumerate((pre, post))
    ]
    # `difference` takes the first window less the second; here the post-break rise is wanted.
    extra = hedge.difference(draws[1], draws[0])
    es_pre = coverage.expected_shortfall(pre, level)
    es_post = coverage.expected_shortfall(post, level)
    return {
        "nobs_pre": len(pre),
        "nobs_post": len(post),
        "var_pre": cutoff,
        "var_pre_usd": cutoff * price,
        "hits": uc["exceedances"],
        "expected": uc["expected"],
        "rate": uc["rate"],
        "kupiec_stat": uc["stat"],
        "kupiec_p": uc["p_value"],
        "binom_p": exact["p_value"],
        "ind_stat": ind["stat"],
        "ind_p": ind["p_value"],
        "cc_stat": cc["stat"],
        "cc_p": cc["p_value"],
        **{c: ind[c] for c in ("n00", "n01", "n10", "n11")},
        "es_pre_usd": es_pre * price,
        "es_post_usd": es_post * price,
        "es_extra_usd": (es_post - es_pre) * price,
        "es_extra_usd_lo": extra["lo"] * price,
        "es_extra_usd_hi": extra["hi"] * price,
        "es_extra_share_le0": extra["share_le0"],
    }


def rows_of(
    hedge_name: str, arm: str, all_rows: pl.DataFrame, price: float, reps: int
) -> list[dict]:
    """The eight rows (two sides, two positions, two levels) of one hedge and arm. Each also carries
    the return across the closure for its position, which neither window holds, and whether it would
    be a hit against the row's forecast (`closure_beyond`)."""
    ratio = returns.pre_war_ratio(all_rows, arm)
    pre = returns.sample(all_rows, arm, PRE)
    post = returns.sample(all_rows, arm, POST)
    before, after = (returns.positions(window, ratio) for window in (pre, post))
    closing = returns.positions(all_rows.filter(pl.col("window").is_null()), ratio)
    cell = {
        "hedge": hedge_name,
        "arm": arm,
        "post_start": post["previous"].min(),
        "post_end": post["date"].max(),
        "ref_price": price,
    }
    out = []
    for s, side in enumerate(SIDES):
        for p, position in enumerate(POSITIONS):
            for k, level in enumerate(LEVELS):
                test = backtest_row(
                    returns.oriented(before[position], s),
                    returns.oriented(after[position], s),
                    level,
                    seed(hedge_name, arm, p, k, s),
                    price,
                    reps,
                )
                crossing = float(closing[position][0])
                beyond = coverage.exceedances(
                    returns.oriented(closing[position], s), test["var_pre"]
                )
                out.append(
                    {
                        **cell,
                        "side": side,
                        "position": position,
                        "level": round(100 * level),
                        "h": ratio if position == "hedged" else None,
                        "closure_return": crossing,
                        "closure_beyond": bool(beyond[0]),
                        **test,
                    }
                )
    return out


def build(
    panels: dict[tuple[str, str], pl.DataFrame],
    t2: pl.DataFrame,
    reps: int = config.N_BOOT,
) -> pl.DataFrame:
    """T20 as a frame: every hedge, arm, side, position and level."""
    frame = returns.panel_rows(panels)
    price = var.reference_price(frame)
    rows = []
    for hedge_name in HEDGES:
        all_rows = returns.returns(frame, t2, hedge_name)
        for arm in ARMS:
            rows += rows_of(hedge_name, arm, all_rows, price, reps)
    table = pl.DataFrame(rows, infer_schema_length=None)
    return table.with_columns(pl.col(pl.Float64).round_sig_figs(DIGITS))


def scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The numbers the risk chapter quotes about the backtests, every key `bt_*`: for each cell the
    hits, the expected hits, the p-values of the four tests and the extra shortfall with its
    interval. The keys of the price-fall side are those of D-077; those of the price-rise side carry
    `rise` before the measure."""
    out: dict[str, int | float] = {}
    for row in table.iter_rows(named=True):
        stem = f"bt_{row['hedge'].lower()}_{row['position']}_{row['level']}"
        stem += returns.KEY_INFIX[row["side"]]
        out |= {f"{stem}_{c}{SUFFIX[row['arm']]}": row[c] for c in QUOTED}
    out |= closure_scalars(table)
    out["bt_reps"] = config.N_BOOT
    out["bt_block"] = config.BLOCK
    out["bt_level_pct"] = round(100 * var.INTERVAL)
    return out


def closure_scalars(table: pl.DataFrame) -> dict[str, int | float]:
    """The return across the closure, which neither window holds, and in how many rows of each side it
    would be a hit: the exposure's return (the same in every row of the unhedged position), the rows
    of a side, and the rows in which it lies beyond the pre-war forecast of the price fall and of the
    price rise."""
    fall, rise = SIDES

    def beyond(side: str) -> int:
        return table.filter((pl.col("side") == side) & pl.col("closure_beyond")).height

    return {
        "bt_closure_return": table.filter(pl.col("position") == "unhedged")[
            "closure_return"
        ][0],
        "bt_closure_cells": table.filter(pl.col("side") == fall).height,
        "bt_closure_fall_beyond": beyond(fall),
        "bt_closure_rise_beyond": beyond(rise),
    }


def post_series(
    panels: dict[tuple[str, str], pl.DataFrame], t2: pl.DataFrame
) -> dict[tuple[str, str], tuple[list, np.ndarray]]:
    """The post-break returns of each hedge and position in the headline arm, with their dates,
    for F8."""
    frame = returns.panel_rows(panels)
    out = {}
    for hedge_name in HEDGES:
        all_rows = returns.returns(frame, t2, hedge_name)
        post = returns.sample(all_rows, DROPPED, POST)
        held = returns.positions(post, returns.pre_war_ratio(all_rows, DROPPED))
        out |= {(hedge_name, p): (post["date"].to_list(), held[p]) for p in POSITIONS}
    return out


def draw_hits(ax, dates: list, values: np.ndarray, cuts: tuple) -> None:
    """One panel of F8: the returns, a line at each forecast of each side (`cuts` holds the 95 and 99
    per cent forecasts of each side in the order of `SIDES`), and the returns that exceed the 95 per
    cent forecast of a side marked in the colour of that side. A loss of a side is a return below
    minus its forecast once the returns are `oriented` to it, which is where the sign lives."""
    import matplotlib.dates as mdates

    days = np.array(dates, dtype=object)
    hit = [returns.oriented(values, s) < -cut95 for s, (cut95, _) in enumerate(cuts)]
    quiet = ~(hit[0] | hit[1])
    ax.scatter(days[quiet], values[quiet], color="0.45", s=7)
    for s, (cut95, cut99) in enumerate(cuts):
        ax.scatter(
            days[hit[s]], values[hit[s]], color=COLOURS[s], s=12, label=HIT_LABELS[s]
        )
        for cut, colour, style_ in ((cut95, COLOURS[s], "--"), (cut99, "0.1", ":")):
            ax.axhline(
                -returns.oriented(cut, s), color=colour, linewidth=0.8, linestyle=style_
            )
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))


def figure_hits(table: pl.DataFrame, series: dict):
    """F8: the post-break returns of each hedge and position (a row per hedge, a column per
    position) against the pre-war VaR at 95 and 99 per cent of each side, in the headline arm: minus
    the price-fall VaR below zero and the price-rise VaR above it, the returns beyond the 95 per cent
    lines marked."""
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(
        len(HEDGES),
        len(POSITIONS),
        figsize=(style.FIGSIZE[0], 5.8),
        sharex=True,
        sharey="row",
    )
    head = table.filter(pl.col("arm") == DROPPED)
    cut = {
        (row["hedge"], row["position"], row["side"], row["level"]): row["var_pre"]
        for row in head.iter_rows(named=True)
    }
    for r, hedge_name in enumerate(HEDGES):
        for c, position in enumerate(POSITIONS):
            dates, values = series[(hedge_name, position)]
            cuts = tuple(
                tuple(cut[hedge_name, position, side, lv] for lv in (95, 99))
                for side in SIDES
            )
            draw_hits(axes[r][c], dates, values, cuts)
            axes[r][c].set_title(f"{hedge_name}, {position}")
        axes[r][0].set_ylabel("Daily log return")
    handles = [
        plt.Line2D([], [], color=colour, marker="o", linestyle="", label=label)
        for colour, label in zip(COLOURS, HIT_LABELS, strict=True)
    ] + [
        plt.Line2D([], [], color="0.4", linestyle="--", label="VaR 95"),
        plt.Line2D([], [], color="0.1", linestyle=":", label="VaR 99"),
    ]
    for ax in axes[-1]:
        ax.set_xlabel(f"Day, {config.BREAK[:4]}")
    fig.legend(handles=handles, loc="lower center", fontsize=6.5, ncol=4, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


def main() -> None:
    style.apply()
    panels = prewar.load_panels()
    t2 = returns.read_rolls()
    table = build(panels, t2)
    outputs.write_table(20, "backtest", table)
    outputs.update_numbers(scalars(table))
    outputs.write_figure(8, "var_backtest", figure_hits(table, post_series(panels, t2)))


if __name__ == "__main__":
    main()
