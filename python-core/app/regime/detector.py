"""Regime detection (E2-002).

Classifies risk-on / neutral / risk-off from standardized factor z-scores. Each
factor has a direction (+1 supports risk-on, -1 opposes); a weight-normalized
score is compared against thresholds. Missing/unknown factors are ignored so the
detector degrades to neutral instead of failing (E2-005 groundwork).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum

# Direction of each factor's contribution to risk-on (+1 / -1).
DEFAULT_DIRECTIONS: dict[str, float] = {
    "vix": -1.0,
    "credit_spread": -1.0,
    "hy_oas": -1.0,
    "usd": -1.0,
    "us10y": -1.0,
    "equity_momentum": 1.0,
    "northbound": 1.0,
    "margin": 1.0,
    "liquidity": 1.0,
}


class Regime(StrEnum):
    RISK_ON = "risk_on"
    NEUTRAL = "neutral"
    RISK_OFF = "risk_off"


@dataclass(frozen=True)
class RegimeResult:
    regime: Regime
    score: float
    contributions: dict[str, float]
    used: tuple[str, ...]


class RegimeDetector:
    def __init__(
        self,
        *,
        weights: Mapping[str, float] | None = None,
        directions: Mapping[str, float] | None = None,
        risk_on_threshold: float = 0.5,
        risk_off_threshold: float = -0.5,
    ) -> None:
        self.directions: dict[str, float] = {**DEFAULT_DIRECTIONS, **(directions or {})}
        self.weights: dict[str, float] = dict.fromkeys(self.directions, 1.0)
        if weights:
            self.weights.update(weights)
        self.risk_on_threshold = risk_on_threshold
        self.risk_off_threshold = risk_off_threshold

    def detect(self, factors: Mapping[str, float | None]) -> RegimeResult:
        contributions: dict[str, float] = {}
        total_weight = 0.0
        for name, value in factors.items():
            if value is None or name not in self.directions:
                continue
            weight = self.weights.get(name, 1.0)
            contributions[name] = self.directions[name] * value * weight
            total_weight += abs(weight)

        if total_weight == 0:
            return RegimeResult(Regime.NEUTRAL, 0.0, {}, ())

        score = sum(contributions.values()) / total_weight
        if score >= self.risk_on_threshold:
            regime = Regime.RISK_ON
        elif score <= self.risk_off_threshold:
            regime = Regime.RISK_OFF
        else:
            regime = Regime.NEUTRAL
        return RegimeResult(
            regime=regime,
            score=score,
            contributions=contributions,
            used=tuple(sorted(contributions)),
        )