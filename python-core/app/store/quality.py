"""Data-quality checks for time series (E1-009).

Pure helpers to detect trading-calendar gaps and statistical outliers before
rows are trusted downstream. Records themselves carry ``source``/``quality``
provenance in the store.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from statistics import mean, pstdev


@dataclass(frozen=True)
class QualityReport:
    """Outcome of validating one series."""

    missing_trading_days: list[date] = field(default_factory=list)
    anomalies: list[date] = field(default_factory=list)

    def is_clean(self) -> bool:
        return not self.missing_trading_days and not self.anomalies


def find_missing_days(
    observed: Iterable[date], trading_calendar: Sequence[date]
) -> list[date]:
    """Trading days inside the observed range that are absent from the series."""
    seen = set(observed)
    if not seen:
        return []
    lower, upper = min(seen), max(seen)
    return [day for day in trading_calendar if lower <= day <= upper and day not in seen]


def find_anomalies(
    dates: Sequence[date],
    values: Sequence[Decimal],
    *,
    z_threshold: float = 4.0,
    min_points: int = 5,
) -> list[date]:
    """Dates whose z-score exceeds ``z_threshold`` (needs enough points)."""
    if len(values) < min_points or len(values) != len(dates):
        return []
    floats = [float(value) for value in values]
    mu = mean(floats)
    sigma = pstdev(floats)
    if sigma == 0:
        return []
    return [
        day
        for day, value in zip(dates, floats, strict=True)
        if abs((value - mu) / sigma) > z_threshold
    ]


def assess_series(
    dates: Sequence[date],
    values: Sequence[Decimal],
    trading_calendar: Sequence[date],
    *,
    z_threshold: float = 4.0,
    min_points: int = 5,
) -> QualityReport:
    """Run gap and anomaly checks, returning a combined report."""
    return QualityReport(
        missing_trading_days=find_missing_days(dates, trading_calendar),
        anomalies=find_anomalies(
            dates, values, z_threshold=z_threshold, min_points=min_points
        ),
    )