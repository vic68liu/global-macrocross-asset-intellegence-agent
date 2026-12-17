"""Liquidity / credit / real-rate factor math (E2-008).

Pure computations over raw macro series (Fed balance sheet, TGA, RRP, OAS,
TIPS). Directional interpretation happens later in regime/trend scoring.
"""

from __future__ import annotations

from collections.abc import Sequence

Series = Sequence[float | None]


def net_liquidity(fed_balance_sheet: float, tga: float, rrp: float) -> float:
    """Net USD liquidity = Fed balance sheet - TGA - RRP."""
    return fed_balance_sheet - tga - rrp


def credit_spread(
    hy_oas: float, ig_oas: float, *, hy_weight: float = 0.6, ig_weight: float = 0.4
) -> float:
    """Weighted credit spread (HY more informative than IG)."""
    return hy_weight * hy_oas + ig_weight * ig_oas


def series_change(values: Series) -> list[float | None]:
    """First difference; first point and null-adjacent points are ``None``."""
    result: list[float | None] = [None]
    for index in range(1, len(values)):
        previous, current = values[index - 1], values[index]
        if previous is None or current is None:
            result.append(None)
        else:
            result.append(current - previous)
    return result


def series_pct_change(values: Series) -> list[float | None]:
    """Period-over-period % change; ``None`` for nulls or a zero base."""
    result: list[float | None] = [None]
    for index in range(1, len(values)):
        previous, current = values[index - 1], values[index]
        if previous is None or current is None or previous == 0:
            result.append(None)
        else:
            result.append((current - previous) / previous)
    return result


def real_rate_factor(tips_10y: float) -> float:
    """10Y TIPS real yield (higher = tighter conditions)."""
    return tips_10y