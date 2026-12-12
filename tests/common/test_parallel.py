"""Tests for the worker pool the stages share (src.common.parallel), THS-48.

The pool moved here from `src.breaks.closure` so that a stage in another package can use it
without importing `breaks`; nothing tested it before.
"""

from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor

import pytest

from src.common import parallel


def test_one_worker_means_no_pool_and_the_caller_runs_in_process():
    with parallel.workers_pool(1) as pool:
        assert pool is None


def test_a_pool_has_the_workers_asked_for_and_does_the_work():
    with parallel.workers_pool(2) as pool:
        assert isinstance(pool, ProcessPoolExecutor)
        assert pool._max_workers == 2
        assert list(pool.map(abs, [-1, -2, -3])) == [1, 2, 3]


def test_the_default_is_eight_workers_or_the_cores_if_fewer():
    """Eight, because the replications are limited by memory and more workers measured no
    faster; fewer on a machine with fewer cores."""
    with parallel.workers_pool(None) as pool:
        assert pool._max_workers == min(8, os.cpu_count() or 1)


def test_the_pool_is_shut_down_when_the_block_ends():
    with parallel.workers_pool(2) as pool:
        pass
    with pytest.raises(RuntimeError):
        pool.submit(abs, -1)
