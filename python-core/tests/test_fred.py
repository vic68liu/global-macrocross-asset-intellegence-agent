"""FRED macro ingest tests (E1-004), fully offline via httpx.MockTransport."""

from datetime import UTC, date, datetime, time
from decimal import Decimal

import httpx
import pytest
from sqlalchemy import func, select

from app.ingest.fred import FredClient, ingest_macro, parse_observations
from app.store.models import MacroSeries


def _client(payload: dict) -> FredClient:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["file_type"] == "json"
        return httpx.Response(200, json=payload)

    return FredClient(
        api_key="test",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
    )


def test_parse_observations_skips_missing_and_keeps_release_time() -> None:
    payload = {
        "observations": [
            {"date": "2024-01-02", "value": "3.95", "realtime_start": "2024-01-02"},
            {"date": "2024-01-03", "value": ".", "realtime_start": "2024-01-03"},
            {"date": "2024-01-04", "value": "4.01"},
        ]
    }

    rows = parse_observations(payload, key="US10Y")

    assert len(rows) == 2
    assert rows[0]["as_of_date"] == date(2024, 1, 2)
    assert rows[0]["value"] == Decimal("3.95")
    assert rows[0]["release_time"] == datetime.combine(date(2024, 1, 2), time.max, tzinfo=UTC)
    assert rows[1]["release_time"] == datetime.combine(date(2024, 1, 4), time.max, tzinfo=UTC)


def test_ingest_macro_is_idempotent(session) -> None:
    payload = {
        "observations": [
            {"date": "2024-01-02", "value": "3.95", "realtime_start": "2024-01-02"}
        ]
    }
    client = _client(payload)

    ingest_macro(session, client, {"US10Y": "DGS10"})
    session.commit()
    ingest_macro(session, client, {"US10Y": "DGS10"})
    session.commit()

    count = session.scalar(select(func.count()).select_from(MacroSeries))
    assert count == 1
    row = session.get(MacroSeries, ("US10Y", date(2024, 1, 2)))
    assert row is not None
    assert float(row.value) == 3.95


def test_ingest_macro_respects_cutoff(session) -> None:
    payload = {
        "observations": [
            {"date": "2024-01-02", "value": "3.95", "realtime_start": "2024-01-02"},
            {"date": "2024-01-05", "value": "4.10", "realtime_start": "2024-01-05"},
        ]
    }
    client = _client(payload)

    ingest_macro(session, client, {"US10Y": "DGS10"}, cutoff=datetime(2024, 1, 3, tzinfo=UTC))
    session.commit()

    rows = list(session.scalars(select(MacroSeries)))
    assert [row.as_of_date for row in rows] == [date(2024, 1, 2)]


def test_client_requires_api_key() -> None:
    with pytest.raises(ValueError):
        FredClient(api_key="")


def test_from_env_accepts_hyphen_name() -> None:
    client = FredClient.from_env({"fred-key": "abc123"})

    assert client.api_key == "abc123"