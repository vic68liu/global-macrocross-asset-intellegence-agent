"""Performance metrics (E3-005): equity curve, return, drawdown, Sharpe, vol.

Deterministic (population stdev) so results are reproducible and hand-checkable.
"""

from __future__ import annotations

from collections.abc import Sequence
from math import sqrt
from statistics import mean, pstdev


def equity_curve(returns: Sequence[float], initial: float = 1.0) -> list[float]:
    """Cumulative equity including the initial point."""
    curve = [initial]
    value = initial
    for period_return in returns:
        value *= 1.0 + period_return
        curve.append(value)
    return curve


def total_return(equity: Sequence[float]) -> float:
    if len(equity) < 2 or equity[0] == 0:
        return 0.0
    return equity[-1] / equity[0] - 1.0


def max_drawdown(equity: Sequence[float]) -> float:
    """Largest peak-to-trough decline as a positive fraction."""
    peak = None
    worst = 0.0
    for value in equity:
        if peak is None or value > peak:
            peak = value
        if peak and peak > 0:
            worst = max(worst, (peak - value) / peak)
    return worst


def annualized_return(returns: Sequence[float], *, periods_per_year: int = 252) -> float:
    if not returns:
        return 0.0
    growth = 1.0
    for period_return in returns:
        growth *= 1.0 + period_return
    return growth ** (periods_per_year / len(returns)) - 1.0


def annualized_volatility(
    returns: Sequence[float], *, periods_per_year: int = 252
) -> float:
    if not returns:
        return 0.0
    return pstdev(returns) * sqrt(periods_per_year)


def sharpe_ratio(
    returns: Sequence[float],
    *,
    periods_per_year: int = 252,
    risk_free_per_period: float = 0.0,
) -> float:
    if not returns:
        return 0.0
    excess = [period_return - risk_free_per_period for period_return in returns]
    sigma = pstdev(excess)
    if sigma == 0:
        return 0.0
    return mean(excess) / sigma * sqrt(periods_per_year)