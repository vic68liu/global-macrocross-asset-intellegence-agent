"""A-share ETF/index price ingestion (E1-001).

Normalizes daily OHLCV bars into ``prices`` rows with dual timestamps and
idempotent upserts. The Eastmoney adapter is implemented here; akshare/Sina
adapters (and source fallback, E1-003) come later behind the same protocol.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime, time, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Protocol

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.store.lookahead import filter_released
from app.store.models import Instrument
from app.store.upsert import Row, upsert_instruments, upsert_prices

EASTMONEY_KLINE_URL = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
EASTMONEY_UT = "fa5fd1943c7b386f172d6893dbfba10b"

# Public quote endpoints drop connections from non-browser clients; send a UA.
HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}

# A-share market close (UTC+8, no DST) in UTC.
CN_MARKET_TZ = timezone(timedelta(hours=8))
MARKET_CLOSE = time(15, 0)


class PriceSource(Protocol):
    name: str

    def fetch_daily(
        self, code: str, *, start: date | None = None, end: date | None = None
    ) -> list[Row]: ...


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


def eastmoney_secid(code: str) -> str:
    """Map a 6-digit code to Eastmoney's ``<market>.<code>`` secid."""
    market = "1" if code and code[0] in "569" else "0"
    return f"{market}.{code}"


def market_close_release_time(trade_date: date) -> datetime:
    """When a daily A-share bar becomes known: 15:00 Asia/Shanghai, as UTC."""
    return datetime.combine(trade_date, MARKET_CLOSE, tzinfo=CN_MARKET_TZ).astimezone(UTC)


def parse_eastmoney_klines(payload: Mapping[str, Any]) -> list[Row]:
    """Parse Eastmoney kline strings into raw OHLCV rows.

    Column order of ``fields2`` (f51..f58): date, open, close, high, low,
    volume, amount, amplitude.
    """
    data = payload.get("data") or {}
    rows: list[Row] = []
    for line in data.get("klines") or []:
        parts = str(line).split(",")
        if len(parts) < 7:
            continue
        rows.append(
            {
                "date": date.fromisoformat(parts[0]),
                "open": _to_decimal(parts[1]),
                "close": _to_decimal(parts[2]),
                "high": _to_decimal(parts[3]),
                "low": _to_decimal(parts[4]),
                "volume": _to_decimal(parts[5]),
                "amount": _to_decimal(parts[6]),
            }
        )
    return rows


def normalize_price_rows(
    raw_rows: list[Row], *, instrument_id: int, source: str
) -> list[Row]:
    """Turn raw bars into ``prices`` rows with dual timestamps + provenance."""
    rows: list[Row] = []
    for raw in raw_rows:
        raw_date = raw.get("date")
        trade_date = raw_date if isinstance(raw_date, date) else date.fromisoformat(str(raw_date))
        release_time = raw.get("release_time") or market_close_release_time(trade_date)
        row_source = raw.get("_source") or source
        rows.append(
            {
                "instrument_id": instrument_id,
                "trade_date": trade_date,
                "open": _to_decimal(raw.get("open")),
                "high": _to_decimal(raw.get("high")),
                "low": _to_decimal(raw.get("low")),
                "close": _to_decimal(raw.get("close")),
                "volume": _to_decimal(raw.get("volume")),
                "amount": _to_decimal(raw.get("amount")),
                "adj_factor": _to_decimal(raw.get("adj_factor")) or Decimal(1),
                "as_of_date": trade_date,
                "release_time": release_time,
                "source": row_source,
                "quality": raw.get("quality", "ok"),
            }
        )
    return rows


def get_or_create_instrument(
    session: Session,
    *,
    code: str,
    name: str,
    market: str = "CN",
    instrument_type: str = "ETF",
) -> Instrument:
    upsert_instruments(
        session,
        [{"code": code, "name": name, "market": market, "type": instrument_type}],
    )
    instrument = session.scalar(
        select(Instrument).where(Instrument.market == market, Instrument.code == code)
    )
    if instrument is None:  # pragma: no cover - defensive
        raise RuntimeError(f"failed to upsert instrument {market}.{code}")
    return instrument


class EastmoneyPriceSource:
    """Daily OHLCV via Eastmoney's public kline endpoint."""

    name = "eastmoney"

    def __init__(
        self,
        *,
        http_client: httpx.Client | None = None,
        timeout: float = 10.0,
        adjust: int = 1,
    ) -> None:
        self._http_client = http_client
        self._timeout = timeout
        self._adjust = adjust

    def fetch_daily(
        self, code: str, *, start: date | None = None, end: date | None = None
    ) -> list[Row]:
        params = {
            "secid": eastmoney_secid(code),
            "fields1": "f1,f2,f3,f4,f5,f6",
            "fields2": "f51,f52,f53,f54,f55,f56,f57,f58",
            "klt": "101",
            "fqt": str(self._adjust),
            "beg": (start or date(1990, 1, 1)).strftime("%Y%m%d"),
            "end": (end or date(2100, 1, 1)).strftime("%Y%m%d"),
            "lmt": "1000000",
            "ut": EASTMONEY_UT,
        }
        if self._http_client is not None:
            response = self._http_client.get(EASTMONEY_KLINE_URL, params=params, headers=HTTP_HEADERS)
        else:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.get(EASTMONEY_KLINE_URL, params=params, headers=HTTP_HEADERS)
        response.raise_for_status()
        return parse_eastmoney_klines(response.json())


SINA_KLINE_URL = (
    "https://money.finance.sina.com.cn/quotes_service/api/json_v2.php/"
    "CN_MarketData.getKLineData"
)


def sina_symbol(code: str) -> str:
    """Map a 6-digit code to Sina's ``sh``/``sz``-prefixed symbol."""
    market = "sh" if code and code[0] in "569" else "sz"
    return f"{market}{code}"


def parse_sina_klines(payload: Sequence[Mapping[str, Any]]) -> list[Row]:
    """Parse Sina's daily kline JSON list into raw OHLCV rows."""
    rows: list[Row] = []
    for item in payload or []:
        raw_day = item.get("day")
        if not raw_day:
            continue
        rows.append(
            {
                "date": date.fromisoformat(str(raw_day)[:10]),
                "open": _to_decimal(item.get("open")),
                "close": _to_decimal(item.get("close")),
                "high": _to_decimal(item.get("high")),
                "low": _to_decimal(item.get("low")),
                "volume": _to_decimal(item.get("volume")),
                "amount": None,
            }
        )
    return rows


class SinaPriceSource:
    """Daily OHLCV via Sina's public kline endpoint."""

    name = "sina"

    def __init__(
        self,
        *,
        http_client: httpx.Client | None = None,
        timeout: float = 10.0,
        datalen: int = 1023,
    ) -> None:
        self._http_client = http_client
        self._timeout = timeout
        self._datalen = datalen

    def fetch_daily(
        self, code: str, *, start: date | None = None, end: date | None = None
    ) -> list[Row]:
        params = {
            "symbol": sina_symbol(code),
            "scale": "240",
            "ma": "no",
            "datalen": str(self._datalen),
        }
        if self._http_client is not None:
            response = self._http_client.get(SINA_KLINE_URL, params=params, headers=HTTP_HEADERS)
        else:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.get(SINA_KLINE_URL, params=params, headers=HTTP_HEADERS)
        response.raise_for_status()
        rows = parse_sina_klines(response.json())
        return [
            row
            for row in rows
            if (start is None or row["date"] >= start) and (end is None or row["date"] <= end)
        ]


AKSHARE_COLUMNS = {
    "日期": "date",
    "开盘": "open",
    "收盘": "close",
    "最高": "high",
    "最低": "low",
    "成交量": "volume",
    "成交额": "amount",
}


def parse_akshare_records(records: Sequence[Mapping[str, Any]]) -> list[Row]:
    """Parse akshare frames (Chinese column names) into raw OHLCV rows."""
    rows: list[Row] = []
    for record in records:
        mapped = {AKSHARE_COLUMNS.get(key, key): value for key, value in record.items()}
        raw_day = mapped.get("date")
        if raw_day is None:
            continue
        day = raw_day if isinstance(raw_day, date) else date.fromisoformat(str(raw_day)[:10])
        rows.append(
            {
                "date": day,
                "open": _to_decimal(mapped.get("open")),
                "close": _to_decimal(mapped.get("close")),
                "high": _to_decimal(mapped.get("high")),
                "low": _to_decimal(mapped.get("low")),
                "volume": _to_decimal(mapped.get("volume")),
                "amount": _to_decimal(mapped.get("amount")),
            }
        )
    return rows


class AksharePriceSource:
    """Daily OHLCV via akshare (optional dependency, imported lazily)."""

    name = "akshare"

    def __init__(
        self,
        *,
        fetch_frame: Any = None,
        instrument_type: str = "ETF",
        adjust: str = "qfq",
    ) -> None:
        self._fetch_frame = fetch_frame
        self._instrument_type = instrument_type
        self._adjust = adjust

    def _load_frame(self, code: str, start: date | None, end: date | None) -> Any:
        if self._fetch_frame is not None:
            return self._fetch_frame(code, start, end)
        import akshare as ak

        kwargs: dict[str, Any] = {
            "symbol": code,
            "period": "daily",
            "adjust": self._adjust,
        }
        if start is not None:
            kwargs["start_date"] = start.strftime("%Y%m%d")
        if end is not None:
            kwargs["end_date"] = end.strftime("%Y%m%d")
        if self._instrument_type.upper() == "INDEX":
            return ak.index_zh_a_hist(**kwargs)
        return ak.fund_etf_hist_em(**kwargs)

    def fetch_daily(
        self, code: str, *, start: date | None = None, end: date | None = None
    ) -> list[Row]:
        frame = self._load_frame(code, start, end)
        records = frame.to_dict("records") if hasattr(frame, "to_dict") else list(frame)
        return parse_akshare_records(records)


class PriceSourceError(RuntimeError):
    """Raised when every price source fails to return data."""


class FallbackPriceSource:
    """Try each source in order and return the first non-empty result.

    The winning source name is tagged on each row (``_source``) so provenance is
    preserved through normalization (E1-003).
    """

    def __init__(self, sources: Sequence[PriceSource], *, name: str = "fallback") -> None:
        if not sources:
            raise ValueError("FallbackPriceSource requires at least one source")
        self.sources = list(sources)
        self.name = name

    def fetch_daily(
        self, code: str, *, start: date | None = None, end: date | None = None
    ) -> list[Row]:
        errors: list[str] = []
        for source in self.sources:
            try:
                rows = source.fetch_daily(code, start=start, end=end)
            except Exception as exc:  # noqa: BLE001 - fall back on any source failure
                errors.append(f"{source.name}: {exc}")
                continue
            if rows:
                return [{**row, "_source": source.name} for row in rows]
            errors.append(f"{source.name}: empty")
        raise PriceSourceError(f"all price sources failed for {code}: {'; '.join(errors)}")


def ingest_prices_from_source(
    session: Session,
    source: PriceSource,
    *,
    code: str,
    name: str,
    market: str = "CN",
    instrument_type: str = "ETF",
    start: date | None = None,
    end: date | None = None,
    cutoff: datetime | None = None,
) -> int:
    """Fetch history from ``source`` and idempotently upsert it.

    When ``cutoff`` is given, only rows released at or before it are persisted
    (no look-ahead, E1-007).
    """
    instrument = get_or_create_instrument(
        session, code=code, name=name, market=market, instrument_type=instrument_type
    )
    raw_rows = source.fetch_daily(code, start=start, end=end)
    rows = normalize_price_rows(raw_rows, instrument_id=instrument.id, source=source.name)
    if cutoff is not None:
        rows = filter_released(rows, cutoff)
    return upsert_prices(session, rows)