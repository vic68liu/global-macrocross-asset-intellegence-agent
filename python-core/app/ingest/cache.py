"""Disk cache for price fetches (E1-003).

Caches raw bars as JSON so repeated ingests avoid refetching (and survive source
outages). Values are serialized with ``default=str``; downstream normalization
parses the string dates/numbers back.
"""

from __future__ import annotations

import hashlib
import json
import time
from collections.abc import Iterable
from datetime import date
from pathlib import Path

from app.ingest.prices import PriceSource
from app.store.upsert import Row


class RowCache:
    """A tiny file-backed cache of row lists with a freshness TTL."""

    def __init__(self, directory: str | Path, *, ttl_seconds: int = 86_400) -> None:
        self.directory = Path(directory)
        self.ttl_seconds = ttl_seconds

    def _path(self, key: str) -> Path:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return self.directory / f"{digest}.json"

    def get(self, key: str) -> list[Row] | None:
        path = self._path(key)
        if not path.exists():
            return None
        if 0 <= self.ttl_seconds < time.time() - path.stat().st_mtime:
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return data if isinstance(data, list) else None

    def set(self, key: str, rows: Iterable[Row]) -> None:
        self.directory.mkdir(parents=True, exist_ok=True)
        self._path(key).write_text(
            json.dumps(list(rows), default=str), encoding="utf-8"
        )


class CachedPriceSource:
    """Wrap a :class:`PriceSource` with a row cache keyed by source/code/range."""

    def __init__(self, source: PriceSource, cache: RowCache) -> None:
        self.source = source
        self.cache = cache
        self.name = source.name

    def fetch_daily(
        self, code: str, *, start: date | None = None, end: date | None = None
    ) -> list[Row]:
        key = f"{self.source.name}|{code}|{start!s}|{end!s}"
        cached = self.cache.get(key)
        if cached is not None:
            return cached
        rows = self.source.fetch_daily(code, start=start, end=end)
        self.cache.set(key, rows)
        return rows