"""Sector / fund-flow intermediate factors (E2-009).

Relative strength, ETF fund flow, and market breadth — simple, hand-checkable
computations used by trend scoring.
"""

from __future__ import annotations

from collections.abc import Sequence

Series = Sequence[float | None]


def excess_returns(asset_returns: Series, benchmark_returns: Series) -> list[float | None]:
    """Per-period return of asset minus benchmark."""
    return [
        None if asset is None or benchmark is None else asset - benchmark
        for asset, benchmark in zip(asset_returns, benchmark_returns, strict=True)
    ]


def relative_strength_index(asset_prices: Series, benchmark_prices: Series) -> list[float | None]:
    """Price ratio asset/benchmark (rising = outperformance)."""
    return [
        None if asset is None or benchmark in (None, 0) else asset / benchmark
        for asset, benchmark in zip(asset_prices, benchmark_prices, strict=True)
    ]


def etf_fund_flow(net_units: float, nav: float) -> float:
    """Approximate net fund flow = net unit change * NAV."""
    return net_units * nav


def market_breadth(advancers: float, decliners: float) -> float:
    """Share of advancing names in [0, 1]; 0.5 when there is no data."""
    total = advancers + decliners
    if total <= 0:
        return 0.5
    return advancers / total