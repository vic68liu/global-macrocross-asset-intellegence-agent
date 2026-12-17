"""TrendScorer tests (E2-003 / T-E2-03)."""

from app.regime.trend import TrendScorer


def test_weights_shift_score_direction() -> None:
    signals = {"macro": -1.0, "technical": 0.5}

    base = TrendScorer().score(signals)
    macro_heavy = TrendScorer(weights={"macro": 5.0}).score(signals)
    tech_heavy = TrendScorer(weights={"technical": 5.0}).score(signals)

    assert macro_heavy.score < base.score
    assert tech_heavy.score > base.score
    assert tech_heavy.label == "bullish"
    assert macro_heavy.label == "bearish"


def test_signals_are_clamped_to_unit_range() -> None:
    result = TrendScorer().score({"technical": 5.0})

    assert result.score == 100.0
    assert result.label == "bullish"
    assert result.contributions == {"technical": 1.0}


def test_neutral_when_no_known_signals() -> None:
    result = TrendScorer().score({"unknown": 1.0, "macro": None})

    assert result.score == 50.0
    assert result.label == "neutral"
    assert result.contributions == {}


def test_score_is_bounded() -> None:
    strong_bear = TrendScorer().score({"macro": -1.0, "technical": -1.0, "credit": -1.0})

    assert 0.0 <= strong_bear.score <= 100.0
    assert strong_bear.score < 50.0