"""Signal decision (confidence + invalidation) tests (E2-004 / T-E2-04)."""

from app.regime.decision import decide
from app.regime.trend import TrendScorer


def test_strong_bullish_has_confident_bounded_output() -> None:
    decision = decide(
        {"technical": 1.0, "macro": 1.0, "liquidity": 1.0, "news": 0.8}
    )

    assert decision.label == "bullish"
    assert 0.0 <= decision.confidence <= 1.0
    assert decision.confidence > 0.5
    assert decision.invalidation
    assert decision.risk_level == "low"


def test_strong_bearish_includes_invalidation() -> None:
    decision = decide({"credit": -1.0, "usd": -1.0, "technical": -1.0})

    assert decision.label == "bearish"
    assert 0.0 <= decision.confidence <= 1.0
    assert any("60" in condition for condition in decision.invalidation)


def test_empty_signals_are_low_confidence_with_data_note() -> None:
    decision = decide({})

    assert decision.label == "neutral"
    assert decision.confidence == 0.0
    assert decision.risk_level == "high"
    assert any("数据不足" in condition for condition in decision.invalidation)


def test_confidence_is_always_in_range() -> None:
    samples = [
        {},
        {"macro": 1.0},
        {"macro": -1.0, "technical": 1.0},
        {"macro": 0.3, "rates": -0.2, "news": 0.1},
        {"technical": 5.0},
    ]
    for signals in samples:
        confidence = decide(signals).confidence
        assert 0.0 <= confidence <= 1.0


def test_custom_scorer_weight_keeps_bounds() -> None:
    decision = decide({"technical": -1.0}, scorer=TrendScorer(weights={"technical": 12.0}))

    assert 0.0 <= decision.confidence <= 1.0
    assert decision.label == "bearish"