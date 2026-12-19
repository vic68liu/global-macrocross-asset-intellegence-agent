"""E2E pipeline (T-E7-01/T-E7-03): mock ingest -> decision -> signals row.

Runs against the live PostgreSQL/TimescaleDB; skipped when unavailable.
"""

from __future__ import annotations

import os
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.ingest.prices import ingest_prices_from_source
from app.regime.decision import decide
from app.store.db import make_engine
from app.store.models import Instrument, Signal
from app.store.upsert import visible_prices

pytestmark = pytest.mark.integration

DATABASE_URL = (
    os.environ.get("TEST_DATABASE_URL")
    or os.environ.get("DATABASE_URL")
    or "postgresql+psycopg://macro:macro_dev_pw@localhost:5432/macro"
)


class _StaticSource:
    name = "mock"

    def fetch_daily(self, code, *, start=None, end=None):
        return [
            {"date": date(2024, 1, 2), "open": 3.4, "high": 3.5, "low": 3.3,
             "close": 3.45, "volume": 1000, "amount": 3450},
            {"date": date(2024, 1, 3), "open": 3.45, "high": 3.6, "low": 3.4,
             "close": 3.55, "volume": 1200, "amount": 4260},
            {"date": date(2024, 1, 4), "open": 3.55, "high": 3.7, "low": 3.5,
             "close": 3.65, "volume": 1500, "amount": 5475},
        ]


@pytest.fixture()
def pg_session():
    engine = make_engine(DATABASE_URL, connect_args={"connect_timeout": 3})
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"PostgreSQL not available: {exc}")
    with Session(engine, expire_on_commit=False) as session:
        yield session
    engine.dispose()


def test_pipeline_persists_signal(pg_session: Session) -> None:
    session = pg_session
    code = "E2E01"
    session.execute(text("DELETE FROM instruments WHERE code = :code"), {"code": code})
    session.commit()
    try:
        upserted = ingest_prices_from_source(
            session, _StaticSource(), code=code, name="E2E ETF"
        )
        session.commit()
        assert upserted == 3

        instrument = session.scalar(select(Instrument).where(Instrument.code == code))
        assert instrument is not None
        bars = visible_prices(session, instrument.id, datetime(2024, 1, 5, tzinfo=UTC))
        closes = [float(bar.close) for bar in bars]
        technical = 1.0 if closes[-1] > closes[0] else -1.0
        decision = decide({"technical": technical, "macro": 0.3, "liquidity": 0.2})

        session.add(
            Signal(
                instrument_id=instrument.id,
                as_of_date=bars[-1].trade_date,
                horizon="medium",
                regime="risk_on",
                score=Decimal(str(round(decision.score, 2))),
                label=decision.label,
                confidence=Decimal(str(round(decision.confidence, 3))),
                risk_level=decision.risk_level,
                invalidation="; ".join(decision.invalidation),
            )
        )
        session.commit()

        stored = session.scalar(
            select(Signal).where(
                Signal.instrument_id == instrument.id, Signal.horizon == "medium"
            )
        )
        assert stored is not None
        assert stored.label == decision.label
        assert 0.0 <= float(stored.confidence) <= 1.0
        assert 0.0 <= float(stored.score) <= 100.0
    finally:
        session.rollback()
        session.execute(text("DELETE FROM instruments WHERE code = :code"), {"code": code})
        session.commit()