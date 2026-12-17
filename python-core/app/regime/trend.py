"""Weighted trend scoring (E2-003).

Combines normalized dimension signals (each in [-1, 1]) into a 0–100 PoC score
with configurable weights, so macro/liquidity/rates/USD/credit/news/technical
views can be re-weighted without code changes.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

DEFAULT_WEIGHTS: dict[str, float] = {
    "macro": 1.0,
    "liquidity": 1.0,
    "rates": 1.0,
    "usd": 1.0,
    "credit": 1.0,
    "news": 1.0,
    "technical": 1.0,
}


@dataclass(frozen=True)
class TrendResult:
    score: float
    label: str
    contributions: dict[str, float]


class TrendScorer:
    def __init__(
        self,
        *,
        weights: Mapping[str, float] | None = None,
        bullish_threshold: float = 60.0,
        bearish_threshold: float = 40.0,
    ) -> None:
        self.weights: dict[str, float] = {**DEFAULT_WEIGHTS, **(weights or {})}
        self.bullish_threshold = bullish_threshold
        self.bearish_threshold = bearish_threshold

    def score(self, signals: Mapping[str, float | None]) -> TrendResult:
        contributions: dict[str, float] = {}
        total_weight = 0.0
        for name, value in signals.items():
            if value is None or name not in self.weights:
                continue
            weight = self.weights[name]
            clamped = max(-1.0, min(1.0, value))
            contributions[name] = weight * clamped
            total_weight += weight

        if total_weight == 0:
            return TrendResult(50.0, "neutral", {})

        weighted = sum(contributions.values()) / total_weight
        score = 50.0 + 50.0 * weighted
        if score >= self.bullish_threshold:
            label = "bullish"
        elif score <= self.bearish_threshold:
            label = "bearish"
        else:
            label = "neutral"
        return TrendResult(score=score, label=label, contributions=contributions)