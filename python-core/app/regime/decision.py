"""Signal decision: confidence + invalidation (E2-004).

Wraps :class:`TrendScorer` to add a 0–1 confidence (score magnitude, factor
agreement, data coverage) and human-readable invalidation conditions.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from app.regime.trend import TrendResult, TrendScorer


@dataclass(frozen=True)
class SignalDecision:
    score: float
    label: str
    confidence: float
    risk_level: str
    invalidation: tuple[str, ...]
    contributions: dict[str, float]


def _agreement(contributions: Mapping[str, float], label: str) -> float:
    total = sum(abs(value) for value in contributions.values())
    if total == 0:
        return 0.0
    if label == "bullish":
        aligned = sum(value for value in contributions.values() if value > 0)
    elif label == "bearish":
        aligned = sum(-value for value in contributions.values() if value < 0)
    else:
        return 0.0
    return max(0.0, aligned) / total


def _risk_level(confidence: float) -> str:
    if confidence < 0.4:
        return "high"
    if confidence < 0.7:
        return "medium"
    return "low"


def _invalidation(result: TrendResult) -> tuple[str, ...]:
    if result.label == "bullish":
        conditions = ["趋势分数跌破 40（转中性/看空）", "regime 转为 risk-off"]
    elif result.label == "bearish":
        conditions = ["趋势分数升破 60（转中性/看多）", "regime 转为 risk-on"]
    else:
        conditions = ["趋势分数突破 40/60 区间"]

    if not result.contributions:
        conditions.append("数据不足：补齐关键因子后再评估")
    else:
        driver = max(result.contributions.items(), key=lambda item: abs(item[1]))[0]
        conditions.append(f"关键驱动 '{driver}' 反转")
    return tuple(conditions)


def decide(
    signals: Mapping[str, float | None],
    *,
    scorer: TrendScorer | None = None,
) -> SignalDecision:
    scorer = scorer or TrendScorer()
    result = scorer.score(signals)

    magnitude = abs(result.score - 50.0) / 50.0
    agreement = _agreement(result.contributions, result.label)
    coverage = min(1.0, len(result.contributions) / max(1, len(scorer.weights)))
    confidence = max(0.0, min(1.0, 0.5 * magnitude + 0.3 * agreement + 0.2 * coverage))

    return SignalDecision(
        score=result.score,
        label=result.label,
        confidence=confidence,
        risk_level=_risk_level(confidence),
        invalidation=_invalidation(result),
        contributions=result.contributions,
    )