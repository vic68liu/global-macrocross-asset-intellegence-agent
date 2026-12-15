"""Domestic macro ingest tests (E1-005) with mocked provider records."""

from datetime import UTC, date, datetime, time
from decimal import Decimal

from sqlalchemy import func, select

from app.ingest.domestic import (
    ingest_domestic_macro,
    ingest_macro_records,
    normalize_macro_records,
)
from app.store.models import MacroSeries


def test_normalize_macro_records_skips_missing_values() -> None:
    records = [
        {"date": "2024-01-02", "value": "2.35"},
        {"date": "2024-01-03", "value": "-"},
        {"date": "2024-01-04", "value": None},
    ]

    rows = normalize_macro_records(records, key="SHIBOR_3M", source="akshare")

    assert len(rows) == 1
    row = rows[0]
    assert row["key"] == "SHIBOR_3M"
    assert row["as_of_date"] == date(2024, 1, 2)
    assert row["value"] == Decimal("2.35")
    assert row["release_time"] == datetime.combine(date(2024, 1, 2), time.max, tzinfo=UTC)
    assert row["source"] == "akshare"
    assert row["quality"] == "ok"


def test_normalize_macro_records_uses_release_field() -> None:
    records = [
        {
            "date": "2024-01-02",
            "value": 120.5,
            "released": "2024-01-03T09:30:00Z",
        }
    ]

    rows = normalize_macro_records(
        records,
        key="NORTHBOUND",
        source="akshare",
        release_field="released",
    )

    assert rows[0]["release_time"] == datetime(2024, 1, 3, 9, 30, tzinfo=UTC)


def test_ingest_macro_records_is_idempotent(session) -> None:
    records = [
        {"date": "2024-01-02", "value": "2.35"},
        {"date": "2024-01-03", "value": "2.40"},
    ]

    ingest_macro_records(session, records, key="DR007", source="akshare")
    session.commit()
    ingest_macro_records(session, [{"date": "2024-01-02", "value": "2.36"}], key="DR007", source="akshare")
    session.commit()

    count = session.scalar(select(func.count()).select_from(MacroSeries))
    assert count == 2
    row = session.get(MacroSeries, ("DR007", date(2024, 1, 2)))
    assert row is not None
    assert float(row.value) == 2.36


def test_ingest_domestic_macro_multiple_series(session) -> None:
    batch = {
        "SHIBOR_3M": [{"date": "2024-01-02", "value": "2.35"}],
        "MARGIN_BALANCE": [{"date": "2024-01-02", "value": "16000.5"}],
    }

    ingest_domestic_macro(session, batch)
    session.commit()

    values = {
        row.key: float(row.value)
        for row in session.scalars(select(MacroSeries))
    }
    assert values == {"SHIBOR_3M": 2.35, "MARGIN_BALANCE": 16000.5}