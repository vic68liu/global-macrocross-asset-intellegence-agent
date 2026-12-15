"""Data-quality checks tests (E1-009) with synthetic series."""

from datetime import date, timedelta
from decimal import Decimal

from app.store.quality import assess_series, find_anomalies, find_missing_days


def _dates(count: int) -> list[date]:
    start = date(2024, 1, 1)
    return [start + timedelta(days=offset) for offset in range(count)]


def test_find_missing_days_reports_gaps_within_range() -> None:
    calendar = _dates(5)
    observed = [calendar[0], calendar[1], calendar[4]]

    missing = find_missing_days(observed, calendar)

    assert missing == [calendar[2], calendar[3]]


def test_find_missing_days_ignores_outside_range() -> None:
    calendar = _dates(6)
    observed = [calendar[2], calendar[3]]

    assert find_missing_days(observed, calendar) == []


def test_find_anomalies_flags_outlier() -> None:
    dates = _dates(6)
    values = [Decimal("1.0")] * 5 + [Decimal("100.0")]

    anomalies = find_anomalies(dates, values, z_threshold=2.0)

    assert anomalies == [dates[-1]]


def test_find_anomalies_needs_enough_points() -> None:
    dates = _dates(3)
    values = [Decimal("1.0"), Decimal("2.0"), Decimal("100.0")]

    assert find_anomalies(dates, values) == []


def test_assess_series_clean_and_dirty() -> None:
    calendar = _dates(6)
    clean = [Decimal("1.0")] * 6
    dirty = [Decimal("1.0")] * 5 + [Decimal("100.0")]

    assert assess_series(calendar, clean, calendar).is_clean()

    report = assess_series(calendar, dirty, calendar, z_threshold=2.0)
    assert report.anomalies == [calendar[-1]]
    assert not report.is_clean()