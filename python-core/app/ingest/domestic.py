"""Domestic macro-series normalization (E1-005).

akshare/other providers return heterogeneous frames; this module normalizes
already-fetched records into ``macro_series`` rows (Shibor/LPR/DR007/CGB/north-
bound/margin) with dual timestamps and idempotent upserts. Providers are mocked
in tests; concrete akshare fetchers are wired later.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, time
from decimal import Decimal, InvalidOperation
from typing import Any

from sqlalchemy.orm import Session

from app.store.lookahead import filter_released
from app.store.upsert import Row, upsert_macro

DOMESTIC_KEYS = (
    "SHIBOR_3M",
    "LPR_1Y",
    "DR007",
    "CGB_10Y",
    "NORTHBOUND",
    "MARGIN_BALANCE",
)


def _to_decimal(value: Any) -> Decimal | None:
    if value is None:
        return None
    text = str(value).strip()
    if text in ("", "-", "None", "nan", "NaN"):
        return None
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def _as_date(value: Any) -> date | None:
    if value is None:
        return None
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def _as_datetime(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=UTC)
    try:
        parsed = datetime.fromisoformat(str(value))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def normalize_macro_records(
    records: Sequence[Mapping[str, Any]],
    *,
    key: str,
    source: str,
    date_field: str = "date",
    value_field: str = "value",
    release_field: str | None = None,
) -> list[Row]:
    """Convert provider records into ``macro_series`` rows (dual timestamps)."""
    rows: list[Row] = []
    for record in records:
        as_of = _as_date(record.get(date_field))
        value = _to_decimal(record.get(value_field))
        if as_of is None or value is None:
            continue
        release_time = None
        if release_field:
            release_time = _as_datetime(record.get(release_field))
        if release_time is None:
            release_time = datetime.combine(as_of, time.max, tzinfo=UTC)
        rows.append(
            {
                "key": key,
                "as_of_date": as_of,
                "release_time": release_time,
                "value": value,
                "source": source,
                "quality": "ok",
            }
        )
    return rows


def ingest_macro_records(
    session: Session,
    records: Sequence[Mapping[str, Any]],
    *,
    key: str,
    source: str,
    date_field: str = "date",
    value_field: str = "value",
    release_field: str | None = None,
    cutoff: datetime | None = None,
) -> int:
    rows = normalize_macro_records(
        records,
        key=key,
        source=source,
        date_field=date_field,
        value_field=value_field,
        release_field=release_field,
    )
    if cutoff is not None:
        rows = filter_released(rows, cutoff)
    return upsert_macro(session, rows)


def ingest_domestic_macro(
    session: Session,
    records_by_key: Mapping[str, Sequence[Mapping[str, Any]]],
    *,
    source: str = "akshare",
    cutoff: datetime | None = None,
) -> int:
    """Ingest a batch of domestic series, keyed by internal macro key."""
    total = 0
    for key, records in records_by_key.items():
        total += ingest_macro_records(
            session, records, key=key, source=source, cutoff=cutoff
        )
    return total