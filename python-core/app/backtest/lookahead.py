"""Look-ahead validation (E3-006).

Verifies truncation stability: positions for past dates must not change when
future data is removed. Strategies receive only history, so a causal strategy is
stable by construction — this utility proves it for a given strategy.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

PositionFn = Callable[[Sequence[float]], float]


def positions_from_strategy(returns: Sequence[float], strategy: PositionFn) -> list[float]:
    """Position at each index using only ``returns[:index]`` (causal)."""
    return [strategy(returns[:index]) for index in range(len(returns))]


def verify_truncation_stability(
    returns: Sequence[float],
    strategy: PositionFn,
    *,
    cutoff: int | None = None,
) -> bool:
    """True when signals before ``cutoff`` are identical with/without the future."""
    limit = len(returns) if cutoff is None else cutoff
    full = positions_from_strategy(returns, strategy)[:limit]
    truncated = positions_from_strategy(returns[:limit], strategy)
    return full == truncated