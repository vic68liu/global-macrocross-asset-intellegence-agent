"""Rich signal output for display/persistence (E2-011).

Composes a confidence/invalidation decision with per-horizon framing and the
positive/reverse/to-verify breakdown expected by the signals table/API.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from app.regime.decision import decide
from app.regime.trend import TrendScorer


@dataclass(frozen=True)
class SignalOutput:
    score: float
    label: str
    horizon: str
    confidence: float
    risk_level: str
    positive_drivers: tuple[str, ...]
    reverse_risks: tuple[str, ...]
    to_verify: tuple[str, ...]
    invalidation: tuple[str, ...]


def build_output(
    signals: Mapping[str, float | None],
    *,
    horizon: str = "medium",
    to_verify: Sequence[str] = (),
    scorer: TrendScorer | None = None,
) -> SignalOutput:
    decision = decide(signals, scorer=scorer)

    positive = tuple(
        sorted(
            (name for name, value in decision.contributions.items() if value > 0),
            key=lambda name: -decision.contributions[name],
        )
    )
    negative = tuple(
        sorted(
            (name for name, value in decision.contributions.items() if value < 0),
            key=lambda name: decision.contributions[name],
        )
    )

    return SignalOutput(
        score=decision.score,
        label=decision.label,
        horizon=horizon,
        confidence=decision.confidence,
        risk_level=decision.risk_level,
        positive_drivers=positive,
        reverse_risks=negative,
        to_verify=tuple(to_verify),
        invalidation=decision.invalidation,
    )