"""Price-fetch cache tests (E1-003)."""

import os
import time
from datetime import date
from decimal import Decimal

from app.ingest.cache import CachedPriceSource, RowCache


class _CountingSource:
    name = "counting"

    def __init__(self) -> None:
        self.calls = 0

    def fetch_daily(self, code, *, start=None, end=None):
        self.calls += 1
        return [{"date": date(2024, 1, 2), "open": Decimal("1.0"), "close": Decimal("1.1")}]


def test_cache_hit_avoids_refetch(tmp_path) -> None:
    inner = _CountingSource()
    source = CachedPriceSource(inner, RowCache(tmp_path, ttl_seconds=3600))

    first = source.fetch_daily("510300", start=date(2024, 1, 2), end=date(2024, 1, 10))
    second = source.fetch_daily("510300", start=date(2024, 1, 2), end=date(2024, 1, 10))

    assert inner.calls == 1
    assert len(first) == 1
    assert second[0]["date"] in ("2024-01-02", date(2024, 1, 2))


def test_cache_expiry_refetches(tmp_path) -> None:
    inner = _CountingSource()
    source = CachedPriceSource(inner, RowCache(tmp_path, ttl_seconds=3600))

    source.fetch_daily("510300", start=date(2024, 1, 2), end=date(2024, 1, 10))
    cached_file = next(tmp_path.glob("*.json"))
    old = time.time() - 7200
    os.utime(cached_file, (old, old))

    source.fetch_daily("510300", start=date(2024, 1, 2), end=date(2024, 1, 10))

    assert inner.calls == 2


def test_distinct_ranges_use_distinct_keys(tmp_path) -> None:
    inner = _CountingSource()
    source = CachedPriceSource(inner, RowCache(tmp_path, ttl_seconds=3600))

    source.fetch_daily("510300", start=date(2024, 1, 2), end=date(2024, 1, 10))
    source.fetch_daily("510300", start=date(2024, 2, 1), end=date(2024, 2, 10))

    assert inner.calls == 2