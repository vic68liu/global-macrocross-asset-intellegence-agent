"""Price ingest tests (E1-001): Eastmoney parsing + idempotent upsert."""

from datetime import UTC, date, datetime
from decimal import Decimal

import httpx
from sqlalchemy import func, select

from app.ingest.prices import (
    EastmoneyPriceSource,
    eastmoney_secid,
    ingest_prices_from_source,
    market_close_release_time,
    parse_eastmoney_klines,
)
from app.store.models import Instrument, Price

PAYLOAD = {
    "data": {
        "code": "510300",
        "market": 1,
        "name": "沪深300ETF",
        "klines": [
            "2024-01-02,3.500,3.550,3.560,3.490,1000,3550.00,2.0",
            "2024-01-03,3.550,3.600,3.610,3.540,1200,4320.00,1.9",
        ],
    }
}


def test_eastmoney_secid() -> None:
    assert eastmoney_secid("510300") == "1.510300"
    assert eastmoney_secid("159915") == "0.159915"


def test_parse_eastmoney_klines_maps_columns() -> None:
    rows = parse_eastmoney_klines(PAYLOAD)

    assert len(rows) == 2
    first = rows[0]
    assert first["date"] == date(2024, 1, 2)
    assert first["open"] == Decimal("3.500")
    assert first["close"] == Decimal("3.550")
    assert first["high"] == Decimal("3.560")
    assert first["low"] == Decimal("3.490")
    assert first["volume"] == Decimal(1000)


def test_market_close_release_time() -> None:
    assert market_close_release_time(date(2024, 1, 2)) == datetime(2024, 1, 2, 7, tzinfo=UTC)


def _source(payload: dict) -> EastmoneyPriceSource:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["secid"] == "1.510300"
        assert request.url.params["klt"] == "101"
        return httpx.Response(200, json=payload)

    return EastmoneyPriceSource(
        http_client=httpx.Client(transport=httpx.MockTransport(handler))
    )


def test_ingest_respects_cutoff(session) -> None:
    source = _source(PAYLOAD)
    cutoff = datetime(2024, 1, 2, 12, tzinfo=UTC)

    ingest_prices_from_source(session, source, code="510300", name="沪深300ETF", cutoff=cutoff)
    session.commit()

    dates = [price.trade_date for price in session.scalars(select(Price))]
    assert dates == [date(2024, 1, 2)]


def test_ingest_prices_from_source_is_idempotent(session) -> None:
    source = _source(PAYLOAD)

    ingest_prices_from_source(session, source, code="510300", name="沪深300ETF")
    session.commit()
    ingest_prices_from_source(session, source, code="510300", name="沪深300ETF")
    session.commit()

    count = session.scalar(select(func.count()).select_from(Price))
    assert count == 2

    instrument = session.scalar(select(Instrument).where(Instrument.code == "510300"))
    assert instrument is not None
    price = session.get(Price, (instrument.id, date(2024, 1, 2)))
    assert price is not None
    assert float(price.close) == 3.55
    assert price.source == "eastmoney"
    assert price.as_of_date == date(2024, 1, 2)
    assert price.release_time is not None