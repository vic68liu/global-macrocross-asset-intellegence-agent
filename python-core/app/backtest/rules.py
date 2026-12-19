"""A-share trading rules (E3-003): T+1, price limits, suspensions.

Direction convention: positive = buy/increase, negative = sell/reduce.
"""

from __future__ import annotations


def can_trade(
    *,
    suspended: bool,
    limit_up: bool = False,
    limit_down: bool = False,
    direction: int,
) -> bool:
    """Whether a buy (>0) or sell (<0) can execute given market state."""
    blocked = suspended or (direction > 0 and limit_up) or (direction < 0 and limit_down)
    return not blocked


def available_to_sell(holding: float, bought_today: float) -> float:
    """Shares sellable today under T+1 (today's purchases are locked)."""
    return max(0.0, holding - bought_today)


def allowed_delta(
    *, target_delta: float, holding: float, bought_today: float
) -> float:
    """Clamp a desired position change under T+1 (cannot sell today's buys)."""
    if target_delta >= 0:
        return target_delta
    sellable = available_to_sell(holding, bought_today)
    return -min(-target_delta, sellable)