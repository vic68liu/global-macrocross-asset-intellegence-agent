"""Look-ahead safety helpers (E1-007).

Drops rows whose ``release_time`` is unknown or after the decision cutoff, so an
ingest run only persists information that was actually available by that time.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime

from app.store.upsert import Row


def filter_released(rows: Iterable[Row], cutoff: datetime) -> list[Row]:
    """Keep only rows with a known ``release_time`` at or before ``cutoff``."""
    kept: list[Row] = []
    for row in rows:
        release_time = row.get("release_time")
        if release_time is not None and release_time <= cutoff:
            kept.append(row)
    return kept