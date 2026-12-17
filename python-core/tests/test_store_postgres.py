"""Integration tests against the live PostgreSQL/TimescaleDB (E0-002/003, E1).

Requires the docker-compose postgres to be up; skipped otherwise. Override the
connection with ``TEST_DATABASE_URL`` / ``DATABASE_URL``.
"""

from __future__ import annotations

import os
from datetime import UTC, date, datetime

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.ingest.prices import get_or_create_instrument, normalize_price_rows
from app.store.db import make_engine
from app.store.models import MacroSeries, News, Price
from app.store.upsert import upsert_macro, upsert_news, upsert_prices, visible_prices

pytestmark = pytest.mark.integration

DATABASE_URL = (
    os.environ.get("TEST_DATABASE_URL")
    or os.environ.get("DATABASE_URL")
    or "postgresql+psycopg://macro:macro_dev_pw@localhost:5432/macro"
)


@pytest.fixture()
def pg_session():
    engine = make_engine(DATABASE_URL, connect_args={"connect_timeout": 3})
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001 - skip when DB is unavailable
        pytest.skip(f"PostgreSQL not available: {exc}")
    with Session(engine, expire_on_commit=False) as session:
        yield session
    engine.dispose()


def test_schema_tables_and_hypertables(pg_session: Session) -> None:
    tables = {
        row[0]
        for row in pg_session.execute(
            text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
        )
    }
    expected = {
        "instruments",
        "prices",
        "macro_series",
        "news",
        "signals",
        "reports",
        "job_runs",
        "alert_channels",
        "factor_config",
    }
    assert expected <= tables

    hypertables = {
        row[0]
        for row in pg_session.execute(
            text("SELECT hypertable_name FROM timescaledb_information.hypertables")
        )
    }
    assert {"prices", "macro_series"} <= hypertables


def test_upsert_prices_idempotent_on_postgres(pg_session: Session) -> None:
    session = pg_session
    code = "IT0001"
    session.execute(text("DELETE FROM instruments WHERE code = :c"), {"c": code})
    session.commit()
    try:
        instrument = get_or_create_instrument(
            session, code=code, name="IT ETF", instrument_type="ETF"
        )
        raw = [
            {
                "date": date(2024, 1, 2),
                "open": 3.50,
                "high": 3.56,
                "low": 3.49,
                "close": 3.55,
                "volume": 1000,
                "amount": 3550,
            },
            {
                "date": date(2024, 1, 3),
                "open": 3.55,
                "high": 3.61,
                "low": 3.54,
                "close": 3.60,
                "volume": 1200,
                "amount": 4320,
            },
        ]
        rows = normalize_price_rows(raw, instrument_id=instrument.id, source="it-eastmoney")
        upsert_prices(session, rows)
        session.commit()
        upsert_prices(session, rows)
        session.commit()

        count = session.scalar(
            select(func.count()).select_from(Price).where(Price.instrument_id == instrument.id)
        )
        assert count == 2

        updated = normalize_price_rows(
            [{**raw[0], "close": 3.57}], instrument_id=instrument.id, source="it-eastmoney"
        )
        upsert_prices(session, updated)
        session.commit()
        price = session.get(Price, (instrument.id, date(2024, 1, 2)))
        assert price is not None
        assert float(price.close) == 3.57

        visible = visible_prices(session, instrument.id, datetime(2024, 1, 3, tzinfo=UTC))
        assert [bar.trade_date for bar in visible] == [date(2024, 1, 2)]
    finally:
        session.rollback()
        session.execute(text("DELETE FROM instruments WHERE code = :c"), {"c": code})
        session.commit()


def test_macro_and_news_upsert_on_postgres(pg_session: Session) -> None:
    session = pg_session
    key = "IT_US10Y"
    url = "https://example.com/it-news-1"
    session.execute(text("DELETE FROM macro_series WHERE key = :k"), {"k": key})
    session.execute(text("DELETE FROM news WHERE url = :u"), {"u": url})
    session.commit()
    try:
        upsert_macro(
            session,
            [
                {
                    "key": key,
                    "as_of_date": date(2024, 1, 2),
                    "release_time": datetime(2024, 1, 2, 21, tzinfo=UTC),
                    "value": 3.95,
                    "source": "it",
                }
            ],
        )
        session.commit()
        upsert_macro(
            session,
            [
                {
                    "key": key,
                    "as_of_date": date(2024, 1, 2),
                    "release_time": datetime(2024, 1, 2, 21, tzinfo=UTC),
                    "value": 4.01,
                    "source": "it",
                }
            ],
        )
        session.commit()
        macro = session.get(MacroSeries, (key, date(2024, 1, 2)))
        assert macro is not None
        assert float(macro.value) == 4.01

        news_row = {
            "ts": datetime(2024, 1, 2, 9, tzinfo=UTC),
            "lang": "en",
            "source": "it",
            "title": "headline",
            "url": url,
            "summary": None,
            "as_of_date": date(2024, 1, 2),
            "release_time": datetime(2024, 1, 2, 9, tzinfo=UTC),
        }
        upsert_news(session, [news_row])
        session.commit()
        upsert_news(session, [{**news_row, "title": "duplicate"}])
        session.commit()
        count = session.scalar(select(func.count()).select_from(News).where(News.url == url))
        assert count == 1
    finally:
        session.rollback()
        session.execute(text("DELETE FROM macro_series WHERE key = :k"), {"k": key})
        session.execute(text("DELETE FROM news WHERE url = :u"), {"u": url})
        session.commit()