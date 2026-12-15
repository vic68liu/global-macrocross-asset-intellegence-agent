"""Multi-source price adapters + fallback tests (E1-003)."""

from datetime import date
from decimal import Decimal

import httpx
import pytest
from sqlalchemy import select

from app.ingest.prices import (
    AksharePriceSource,
    FallbackPriceSource,
    PriceSourceError,
    SinaPriceSource,
    ingest_prices_from_source,
    parse_akshare_records,
    parse_sina_klines,
    sina_symbol,
)
from app.store.models import Instrument, Price

SINA_PAYLOAD = [
    {
        "day": "2024-01-02 00:00:00",
        "open": "3.500",
        "high": "3.560",
        "low": "3.490",
        "close": "3.550",
        "volume": "1000",
    },
    {
        "day": "2024-01-03 00:00:00",
        "open": "3.550",
        "high": "3.610",
        "low": "3.540",
        "close": "3.600",
        "volume": "1200",
    },
]


class _BoomSource:
    name = "boom"

    def fetch_daily(self, code, *, start=None, end=None):
        raise httpx.ConnectError("boom")


class _EmptySource:
    name = "empty"

    def fetch_daily(self, code, *, start=None, end=None):
        return []


def _sina() -> SinaPriceSource:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["symbol"] == "sh510300"
        return httpx.Response(200, json=SINA_PAYLOAD)

    return SinaPriceSource(http_client=httpx.Client(transport=httpx.MockTransport(handler)))


def test_sina_symbol() -> None:
    assert sina_symbol("510300") == "sh510300"
    assert sina_symbol("159915") == "sz159915"


def test_parse_sina_klines() -> None:
    rows = parse_sina_klines(SINA_PAYLOAD)

    assert len(rows) == 2
    assert rows[0]["date"] == date(2024, 1, 2)
    assert rows[0]["close"] == Decimal("3.550")
    assert rows[0]["amount"] is None


def test_parse_akshare_records() -> None:
    records = [
        {
            "日期": "2024-01-02",
            "开盘": 3.5,
            "收盘": 3.55,
            "最高": 3.56,
            "最低": 3.49,
            "成交量": 1000,
            "成交额": 3550,
        }
    ]

    rows = parse_akshare_records(records)

    assert rows[0]["date"] == date(2024, 1, 2)
    assert rows[0]["close"] == Decimal("3.55")
    assert rows[0]["amount"] == Decimal(3550)


def test_akshare_source_uses_injected_frame() -> None:
    records = [{"日期": "2024-01-02", "开盘": 3.5, "收盘": 3.55, "最高": 3.56, "最低": 3.49}]
    source = AksharePriceSource(fetch_frame=lambda code, start, end: records)

    rows = source.fetch_daily("510300")

    assert rows[0]["close"] == Decimal("3.55")


def test_fallback_uses_first_working_source() -> None:
    fallback = FallbackPriceSource([_BoomSource(), _EmptySource(), _sina()])

    rows = fallback.fetch_daily("510300")

    assert len(rows) == 2
    assert rows[0]["_source"] == "sina"


def test_fallback_raises_when_all_sources_fail() -> None:
    fallback = FallbackPriceSource([_BoomSource(), _EmptySource()])

    with pytest.raises(PriceSourceError):
        fallback.fetch_daily("510300")


def test_ingest_with_fallback_records_winning_source(session) -> None:
    fallback = FallbackPriceSource([_BoomSource(), _sina()])

    ingest_prices_from_source(session, fallback, code="510300", name="沪深300ETF")
    session.commit()

    instrument = session.scalar(select(Instrument).where(Instrument.code == "510300"))
    assert instrument is not None
    price = session.get(Price, (instrument.id, date(2024, 1, 2)))
    assert price is not None
    assert price.source == "sina"