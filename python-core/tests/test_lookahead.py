"""Look-ahead filter tests (E1-007)."""

from datetime import UTC, datetime

from app.store.lookahead import filter_released


def test_filter_released_drops_future_and_unknown() -> None:
    cutoff = datetime(2024, 1, 3, tzinfo=UTC)
    rows = [
        {"id": 1, "release_time": datetime(2024, 1, 2, tzinfo=UTC)},
        {"id": 2, "release_time": datetime(2024, 1, 4, tzinfo=UTC)},
        {"id": 3, "release_time": None},
    ]

    kept = filter_released(rows, cutoff)

    assert [row["id"] for row in kept] == [1]