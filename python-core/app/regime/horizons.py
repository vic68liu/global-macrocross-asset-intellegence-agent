"""Multi-horizon trend scoring (E2-010).

Scores short/medium/long independently with horizon-specific dimension weights,
so differing horizon conclusions are preserved rather than collapsed.
"""

from __future__ import annotations

from collections.abc import Mapping

from app.regime.trend import TrendResult, TrendScorer

HORIZONS = ("short", "medium", "long")

# Partial overrides; unlisted dimensions fall back to TrendScorer defaults.
DEFAULT_HORIZON_WEIGHTS: dict[str, dict[str, float]] = {
    "short": {"technical": 3.0, "news": 2.0, "macro": 0.5, "liquidity": 0.5},
    "medium": {},
    "long": {"macro": 2.0, "liquidity": 1.5, "rates": 1.2, "credit": 1.2, "technical": 0.8},
}


class MultiHorizonScorer:
    def __init__(
        self,
        weights_by_horizon: Mapping[str, Mapping[str, float]] | None = None,
    ) -> None:
        overrides = weights_by_horizon or DEFAULT_HORIZON_WEIGHTS
        self.scorers: dict[str, TrendScorer] = {
            horizon: TrendScorer(weights=dict(overrides.get(horizon, {})))
            for horizon in HORIZONS
        }

    def score(
        self, signals_by_horizon: Mapping[str, Mapping[str, float | None]]
    ) -> dict[str, TrendResult]:
        return {
            horizon: self.scorers[horizon].score(signals_by_horizon.get(horizon, {}))
            for horizon in HORIZONS
        }