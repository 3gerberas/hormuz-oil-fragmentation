"""Direct tests for `src.cointegration.alpha_rows`, the schema every alpha check writes through.

`T23_alpha_robustness.csv` is one long table fed by three modules, so a row that
lost a column, or a rank read off the wrong critical-value column, would reach the
table without any one check noticing. These pin the schema and the planted ranks.
"""

from __future__ import annotations

import numpy as np

from src.cointegration import alpha_rows
from tests.simulated import adjusting_system


def test_row_has_every_column_and_fills_only_what_it_is_given():
    """Every column is present; unused ones are None; `values` fills its own."""
    cell = ("Weekly", "Replication", "Forward-filled")
    r = alpha_rows.row("bootstrap", cell, 2, 1, "SC", alpha=0.5, boot_p=0.1)
    assert set(r) == set(alpha_rows.COLUMNS)
    assert r["check"] == "bootstrap"
    assert (r["frequency"], r["sample"], r["calendar"]) == cell
    assert (r["k_ar_diff"], r["rank"], r["series"]) == (2, 1, "SC")
    assert (r["alpha"], r["boot_p"]) == (0.5, 0.1)
    assert r["alpha_se"] is None and r["lr"] is None and r["nobs"] is None


def test_trace_rank_finds_the_planted_rank_one():
    """A system with one planted cointegrating relation has trace rank 1."""
    ranks = [
        alpha_rows.trace_rank(adjusting_system(np.random.default_rng(s), 400), 1)
        for s in range(10)
    ]
    assert ranks.count(1) >= 7


def test_all_series_rows_gives_one_row_per_series_with_the_trace_rank():
    """One row per series, each carrying the same rank found on the whole system."""
    y = adjusting_system(np.random.default_rng(3), 400)
    cell = ("Weekly", "Replication", "Forward-filled")
    rows = alpha_rows.all_series_rows("order", cell, y, 1)
    assert [r["series"] for r in rows] == list(alpha_rows.LABELS)
    assert {r["johansen_rank"] for r in rows} == {alpha_rows.trace_rank(y, 1)}
    assert all(r["nobs"] == len(y) and r["alpha_se"] > 0 for r in rows)
