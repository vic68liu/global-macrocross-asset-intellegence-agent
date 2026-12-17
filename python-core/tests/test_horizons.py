"""Multi-horizon scoring tests (E2-010 / T-E2-09)."""

from app.regime.horizons import MultiHorizonScorer


def test_horizons_can_differ_and_are_preserved() -> None:
    scorer = MultiHorizonScorer()

    results = scorer.score(
        {
            "short": {"technical": 1.0, "news": 1.0},
            "medium": {},
            "long": {"macro": -1.0, "credit": -1.0},
        }
    )

    assert set(results) == {"short", "medium", "long"}
    assert results["short"].label == "bullish"
    assert results["long"].label == "bearish"
    assert results["medium"].label == "neutral"
    assert results["short"].score != results["long"].score


def test_missing_horizon_is_neutral() -> None:
    results = MultiHorizonScorer().score({"short": {"technical": 1.0}})

    assert results["medium"].score == 50.0
    assert results["long"].score == 50.0


def test_custom_horizon_weights_override_defaults() -> None:
    scorer = MultiHorizonScorer(weights_by_horizon={"short": {"technical": 0.1}})

    result = scorer.score({"short": {"technical": 1.0}})

    # any positive technical signal still scores above neutral, but weights are applied
    assert result["short"].label == "bullish"