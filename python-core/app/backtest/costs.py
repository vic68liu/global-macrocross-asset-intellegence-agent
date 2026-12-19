"""Transaction-cost modeling (E3-002).

Commission and slippage apply on both sides; stamp tax applies on the sell side
(reducing exposure). Costs are fractions of traded notional.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CostModel:
    commission: float = 0.0003
    slippage: float = 0.0005
    stamp_tax: float = 0.0005

    def cost(self, delta_position: float) -> float:
        notional = abs(delta_position)
        total = notional * (self.commission + self.slippage)
        if delta_position < 0:
            total += notional * self.stamp_tax
        return total