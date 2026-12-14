"""Store tests: idempotent upsert (E1-002) and look-ahead safety (E1-007/008)."""

from datetime import UTC, date, datetime

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.store.models import Base, Instrument, MacroSeries, News, Price
from app.store.upsert import (
    upsert_instruments,
    upsert_macro,
    upsert_news,
    upsert_prices,
    visible_macro,
    visible_prices,
)


@pytest.fixture()
def session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def _add_instrument(session: Session) -> Instrument:
    upsert_instruments(
        session,
        [{"code": "510300", "name": "沪深300ETF", "market": "CN", "type": "ETF"}],
    )
    session.commit()
    instrument = session.scalar(select(Instrument).where(Instrument.code == "510300"))
    assert instrument is not None
    return instrument


def _price_row(instrument_id: int, day: date, close: float) -> dict:
    return {
        "instrument_id": instrument_id,
        "trade_date": day,
        "close": close,
        "as_of_date": day,
        "release_time": datetime(day.year, day.month, day.day, 15, tzinfo=UTC),
        "adj_factor": 1,
        "quality": "ok",
    }


def test_upsert_prices_is_idempotent(session: Session) -> None:
    instrument = _add_instrument(session)
    rows = [
        _price_row(instrument.id, date(2024, 1, 2), 3.50),
        _price_row(instrument.id, date(2024, 1, 3), 3.60),
    ]

    upsert_prices(session, rows)
    session.commit()
    upsert_prices(session, rows)
    session.commit()

    count = session.scalar(select(func.count()).select_from(Price))
    assert count == 2

    upsert_prices(session, [_price_row(instrument.id, date(2024, 1, 2), 3.55)])
    session.commit()
    price = session.get(Price, (instrument.id, date(2024, 1, 2)))
    assert price is not None
    assert float(price.close) == 3.55


def test_upsert_macro_is_idempotent(session: Session) -> None:
    rows = [
        {
            "key": "US10Y",
            "as_of_date": date(2024, 1, 2),
            "release_time": datetime(2024, 1, 2, 21, tzinfo=UTC),
            "value": 3.95,
            "source": "FRED",
        }
    ]
    upsert_macro(session, rows)
    session.commit()
    upsert_macro(session, [{**rows[0], "value": 4.01}])
    session.commit()

    count = session.scalar(select(func.count()).select_from(MacroSeries))
    assert count == 1
    row = session.get(MacroSeries, ("US10Y", date(2024, 1, 2)))
    assert row is not None
    assert float(row.value) == 4.01


def test_upsert_news_dedups_by_url(session: Session) -> None:
    row = {
        "ts": datetime(2024, 1, 2, 9, tzinfo=UTC),
        "url": "https://example.com/news/1",
        "title": "Fed holds rates",
        "lang": "en",
    }
    upsert_news(session, [row])
    session.commit()
    upsert_news(session, [{**row, "title": "duplicate"}])
    session.commit()

    count = session.scalar(select(func.count()).select_from(News))
    assert count == 1
    saved = session.scalar(select(News))
    assert saved is not None
    assert saved.title == "Fed holds rates"


def test_visible_prices_excludes_future_release(session: Session) -> None:
    instrument = _add_instrument(session)
    decision_time = datetime(2024, 1, 3, 12, tzinfo=UTC)
    upsert_prices(
        session,
        [
            _price_row(instrument.id, date(2024, 1, 2), 3.50),
            _price_row(instrument.id, date(2024, 1, 4), 3.70),
        ],
    )
    session.commit()

    visible = visible_prices(session, instrument.id, decision_time)

    assert [p.trade_date for p in visible] == [date(2024, 1, 2)]


def test_visible_macro_excludes_future_release(session: Session) -> None:
    upsert_macro(
        session,
        [
            {
                "key": "DXY",
                "as_of_date": date(2024, 1, 2),
                "release_time": datetime(2024, 1, 2, 21, tzinfo=UTC),
                "value": 102.5,
            },
            {
                "key": "DXY",
                "as_of_date": date(2024, 1, 5),
                "release_time": datetime(2024, 1, 5, 21, tzinfo=UTC),
                "value": 103.1,
            },
        ],
    )
    session.commit()

    decision_time = datetime(2024, 1, 3, 0, tzinfo=UTC)
    visible = visible_macro(session, "DXY", decision_time)

    assert [row.as_of_date for row in visible] == [date(2024, 1, 2)]