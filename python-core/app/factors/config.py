"""Configurable factor weights from the ``factor_config`` table (E2-006)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.regime.trend import TrendScorer
from app.store.models import FactorConfig


def load_enabled_weights(session: Session) -> dict[str, float]:
    """Return ``{name: weight}`` for enabled factor_config rows."""
    rows = session.scalars(select(FactorConfig).where(FactorConfig.enabled.is_(True))).all()
    return {row.name: float(row.weight) for row in rows}


def build_trend_scorer(session: Session, **kwargs) -> TrendScorer:
    """Build a TrendScorer using DB-configured weights (defaults fill the rest)."""
    return TrendScorer(weights=load_enabled_weights(session), **kwargs)