"""复权对齐 (E3-004): apply adjustment factors so splits/dividends don't create
fake returns. Series are assumed already date-aligned.
"""

from __future__ import annotations

from collections.abc import Sequence


def apply_adjustment(
    raw_prices: Sequence[float], adj_factors: Sequence[float]
) -> list[float]:
    """Multiply each price by its adjustment factor."""
    return [
        price * factor
        for price, factor in zip(raw_prices, adj_factors, strict=True)
    ]


def adjusted_returns(
    raw_prices: Sequence[float], adj_factors: Sequence[float]
) -> list[float | None]:
    """Period returns on adjusted prices; first value is ``None``."""
    adjusted = apply_adjustment(raw_prices, adj_factors)
    if not adjusted:
        return []
    result: list[float | None] = [None]
    for index in range(1, len(adjusted)):
        previous = adjusted[index - 1]
        result.append(None if previous == 0 else adjusted[index] / previous - 1)
    return result


def to_latest_basis(
    raw_prices: Sequence[float], adj_factors: Sequence[float]
) -> list[float]:
    """Adjusted prices normalized so the most recent value is 1.0."""
    adjusted = apply_adjustment(raw_prices, adj_factors)
    if not adjusted:
        return []
    base = adjusted[-1]
    return [value / base if base != 0 else 0.0 for value in adjusted]