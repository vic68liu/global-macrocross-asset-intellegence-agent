"""FRED macro ingestion (E1-004).

Fetches macro series from the St. Louis Fed API and converts them into
``macro_series`` rows. FRED observations are keyed by period date, so
``release_time`` defaults to the end of that day (UTC) — a safe lower bound for
look-ahead filtering (E1-007/008). Revision-accurate vintages (ALFRED) are a
future enhancement.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from datetime import UTC, date, datetime, time
from decimal import Decimal
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.store.lookahead import filter_released
from app.store.upsert import Row, upsert_macro

DEFAULT_BASE_URL = "https://api.stlouisfed.org/fred"

# Internal macro key -> FRED series id. DXY uses FRED's broad dollar index proxy.
DEFAULT_SERIES: dict[str, str] = {
    "DXY": "DTWEXBGS",
    "US10Y": "DGS10",
    "US2Y": "DGS2",
    "USDCNY": "DEXCHUS",
    "VIX": "VIXCLS",
}


def _release_time(as_of: date) -> datetime:
    return datetime.combine(as_of, time.max, tzinfo=UTC)


def parse_observations(
    payload: Mapping[str, Any], *, key: str, source: str = "FRED"
) -> list[Row]:
    """Convert a FRED ``series/observations`` payload into macro_series rows."""
    rows: list[Row] = []
    for observation in payload.get("observations", []):
        raw_value = observation.get("value")
        if raw_value in (None, "."):
            continue
        as_of = date.fromisoformat(str(observation["date"]))
        rows.append(
            {
                "key": key,
                "as_of_date": as_of,
                "release_time": _release_time(as_of),
                "value": Decimal(str(raw_value)),
                "source": source,
                "quality": "ok",
            }
        )
    return rows


class FredClient:
    """Minimal FRED REST client (only what the macro ingest needs)."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        http_client: httpx.Client | None = None,
        timeout: float = 10.0,
    ) -> None:
        if not api_key:
            raise ValueError("FRED API key is required")
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._http_client = http_client
        self._timeout = timeout

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> FredClient:
        source = env if env is not None else os.environ
        for name in ("FRED_API_KEY", "fred-key", "FRED_KEY", "fred_key"):
            value = source.get(name)
            if value:
                return cls(value)
        for name, value in source.items():
            if value and name.replace("-", "_").lower() in {"fred_api_key", "fred_key"}:
                return cls(value)
        raise ValueError("FRED_API_KEY is not set (checked FRED_API_KEY / fred-key)")

    def fetch_observations(
        self,
        series_id: str,
        *,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict[str, Any]:
        params: dict[str, str] = {
            "series_id": series_id,
            "api_key": self.api_key,
            "file_type": "json",
        }
        if start_date is not None:
            params["observation_start"] = start_date.isoformat()
        if end_date is not None:
            params["observation_end"] = end_date.isoformat()

        url = f"{self.base_url}/series/observations"
        if self._http_client is not None:
            response = self._http_client.get(url, params=params)
        else:
            with httpx.Client(timeout=self._timeout) as client:
                response = client.get(url, params=params)
        response.raise_for_status()
        return response.json()


def ingest_macro(
    session: Session,
    client: FredClient,
    series: Mapping[str, str] | None = None,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
    cutoff: datetime | None = None,
) -> int:
    """Fetch each FRED series and idempotently upsert into macro_series."""
    mapping = dict(series or DEFAULT_SERIES)
    total = 0
    for key, series_id in mapping.items():
        payload = client.fetch_observations(series_id, start_date=start_date, end_date=end_date)
        rows = parse_observations(payload, key=key)
        if cutoff is not None:
            rows = filter_released(rows, cutoff)
        total += upsert_macro(session, rows)
    return total