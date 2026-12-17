"""Configurable factor weights tests (E2-006)."""

from app.factors.config import build_trend_scorer, load_enabled_weights
from app.regime.trend import TrendScorer
from app.store.models import FactorConfig


def _seed(session) -> None:
    session.add_all(
        [
            FactorConfig(name="macro", weight=5.0),
            FactorConfig(name="technical", weight=1.0),
            FactorConfig(name="news", weight=9.0, enabled=False),
        ]
    )
    session.commit()


def test_load_enabled_weights_skips_disabled(session) -> None:
    _seed(session)

    weights = load_enabled_weights(session)

    assert weights == {"macro": 5.0, "technical": 1.0}


def test_db_weights_change_score_direction(session) -> None:
    _seed(session)
    signals = {"macro": -1.0, "technical": 0.5}

    db_scorer = build_trend_scorer(session)
    default_scorer = TrendScorer()

    assert db_scorer.score(signals).score < default_scorer.score(signals).score
    assert db_scorer.score(signals).label == "bearish"


def test_build_scorer_without_rows_uses_defaults(session) -> None:
    scorer = build_trend_scorer(session)

    assert scorer.weights == TrendScorer().weights