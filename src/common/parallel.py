"""The pool of worker processes the heavy stages share (THS-48).

It lived in `src.breaks.closure` until the threshold stage needed it too, and a stage in
another package cannot import `breaks` without breaking the layering `ARCHITECTURE.md` §9 pins.
Shared and not a stage: it owns no output.
"""

from __future__ import annotations

import contextlib
import os
from concurrent.futures import ProcessPoolExecutor


@contextlib.contextmanager
def workers_pool(workers: int | None):
    """A pool of `workers` processes, or `None` for one worker, which runs in-process.

    By default eight or the number of cores if fewer: a replication fills several large arrays, so it
    is limited by memory and not by the processor, and more workers measured no faster (about 1.8 times
    one worker's speed at four, six, eight and sixteen).
    """
    if workers == 1:
        yield None
        return
    with ProcessPoolExecutor(
        max_workers=workers or min(8, os.cpu_count() or 1)
    ) as pool:
        yield pool
