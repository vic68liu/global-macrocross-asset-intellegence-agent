"""Factor standardization (E2-001).

Turns raw factor series into comparable z-scores. Handles missing values and
degenerate (zero-variance) windows, which later feed regime/trend scoring.
"""

from __future__ import annotations

from collections.abc import Sequence
from statistics import mean, pstdev

Series = Sequence[float | None]


def zscore(values: Series, *, min_points: int = 2) -> list[float | None]:
    """Whole-series z-score; ``None`` stays ``None`` and sparse input is nulled."""
    present = [value for value in values if value is not None]
    if len(present) < min_points:
        return [None] * len(values)
    mu = mean(present)
    sigma = pstdev(present)
    if sigma == 0:
        return [None if value is None else 0.0 for value in values]
    return [None if value is None else (value - mu) / sigma for value in values]


def rolling_zscore(
    values: Series,
    window: int,
    *,
    min_points: int | None = None,
) -> list[float | None]:
    """Trailing-window z-score; early/sparse points are ``None``."""
    if window < 2:
        raise ValueError("window must be >= 2")
    needed = window if min_points is None else min_points
    result: list[float | None] = []
    for index in range(len(values)):
        start = max(0, index - window + 1)
        chunk = [value for value in values[start : index + 1] if value is not None]
        current = values[index]
        if len(chunk) < needed or current is None:
            result.append(None)
            continue
        mu = mean(chunk)
        sigma = pstdev(chunk)
        result.append(0.0 if sigma == 0 else (current - mu) / sigma)
    return result