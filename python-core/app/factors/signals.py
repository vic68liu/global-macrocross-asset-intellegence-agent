"""Dimension signal composition (E2-003 follow-up).

Builds the seven model dimensions — macro, liquidity, rates, usd, credit, news,
technical — from raw standardized inputs. Each dimension has one definition and
one source of truth:

- ``macro`` comes only from growth/tightening macro inputs (PMI/LPR/Shibor/DR007).
  It is deliberately **not** derived from rates or USD, because those are separate
  dimensions; deriving it would double-count them in ``TrendScorer``.
- ``rates`` and ``usd`` are their own dimensions.
- Missing dimensions stay ``None`` and must be reported via :func:`to_verify`.

All outputs are in ``[-1, 1]`` unless noted.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from statistics import pstdev

from app.factors.standardize import Series

DIMENSIONS = ("macro", "liquidity", "rates", "usd", "credit", "news", "technical")


def _clamp(value: float) -> float:
    return max(-1.0, min(1.0, value))


def _mean(values: Sequence[float]) -> float | None:
    return sum(values) / len(values) if values else None


def rates_signal(us10y_z: float | None, us2y_z: float | None) -> float | None:
    """Rates dimension: higher yields are a tightening headwind."""
    if us10y_z is None or us2y_z is None:
        return None
    return _clamp(-(us10y_z + us2y_z) / 2.0)


def usd_risk_signal(dxy_z: float | None, usdcny_z: float | None) -> float | None:
    """USD dimension as a risk signal: a stronger dollar is risk-negative."""
    if dxy_z is None or usdcny_z is None:
        return None
    return _clamp(-(dxy_z + usdcny_z) / 2.0)


def qdii_fx_translation(usdcny_z: float | None) -> float | None:
    """CNY-translation return for a QDII holding USD assets.

    When USDCNY rises (CNY depreciates), the CNY return of a USD asset rises.
    This is a **return adjustment**, not a risk signal, and must not be folded
    into :func:`usd_risk_signal`.
    """
    return None if usdcny_z is None else _clamp(usdcny_z)


def macro_signal(
    *,
    pmi_z: float | None = None,
    lpr_z: float | None = None,
    shibor_z: float | None = None,
    dr007_z: float | None = None,
) -> float | None:
    """Macro dimension from growth/tightening inputs only.

    PMI is growth-positive; higher LPR/Shibor/DR007 are tightening (negative).
    """
    values: list[float] = []
    if pmi_z is not None:
        values.append(pmi_z)
    if lpr_z is not None:
        values.append(-lpr_z)
    if shibor_z is not None:
        values.append(-shibor_z)
    if dr007_z is not None:
        values.append(-dr007_z)
    mean = _mean(values)
    return None if mean is None else _clamp(mean)


def liquidity_signal(
    *,
    net_liquidity_z: float | None = None,
    northbound_z: float | None = None,
    margin_z: float | None = None,
) -> float | None:
    """Liquidity dimension: more liquidity / inflows are supportive."""
    values = [value for value in (net_liquidity_z, northbound_z, margin_z) if value is not None]
    mean = _mean(values)
    return None if mean is None else _clamp(mean)


def credit_signal(vix_z: float | None, hy_oas_z: float | None = None) -> float | None:
    """Credit dimension: higher VIX/spreads are risk-negative."""
    values: list[float] = []
    if vix_z is not None:
        values.append(-vix_z)
    if hy_oas_z is not None:
        values.append(-hy_oas_z)
    mean = _mean(values)
    return None if mean is None else _clamp(mean)


def news_signal(score: float | None) -> float | None:
    """News dimension: already a bounded score."""
    return None if score is None else _clamp(score)


def technical_signal(
    closes: Series,
    *,
    lookback: int = 20,
    window: int = 120,
    min_points: int = 30,
) -> float | None:
    """Risk-adjusted multi-day momentum in ``[-1, 1]``.

    Uses a ``lookback``-day return normalized by the trailing daily-return
    volatility, then squashes with ``tanh``. This replaces single-day return
    z-scores, which are mean-reverting and too noisy to act as a trend signal.
    """
    clean = [float(value) for value in closes if value is not None]
    if lookback < 2 or len(clean) <= lookback:
        return None
    returns = [
        clean[index] / clean[index - 1] - 1.0
        for index in range(1, len(clean))
        if clean[index - 1] != 0
    ]
    trailing = returns[-window:] if window > 0 else returns
    if len(trailing) < min_points:
        return None
    sigma = pstdev(trailing)
    momentum = clean[-1] / clean[-1 - lookback] - 1.0
    if sigma == 0:
        return 0.0
    z = momentum / (sigma * math.sqrt(lookback))
    return _clamp(math.tanh(z / 2.0))


def _compact(signals: Mapping[str, float | None]) -> dict[str, float]:
    return {name: value for name, value in signals.items() if value is not None}


def compose_from_inputs(
    *,
    pmi_z: float | None = None,
    lpr_z: float | None = None,
    shibor_z: float | None = None,
    dr007_z: float | None = None,
    net_liquidity_z: float | None = None,
    northbound_z: float | None = None,
    margin_z: float | None = None,
    us10y_z: float | None = None,
    us2y_z: float | None = None,
    dxy_z: float | None = None,
    usdcny_z: float | None = None,
    vix_z: float | None = None,
    hy_oas_z: float | None = None,
    news_score: float | None = None,
    closes: Series | None = None,
) -> dict[str, float]:
    """Compose the seven dimension signals, omitting dimensions without inputs."""
    return _compact(
        {
            "macro": macro_signal(pmi_z=pmi_z, lpr_z=lpr_z, shibor_z=shibor_z, dr007_z=dr007_z),
            "liquidity": liquidity_signal(
                net_liquidity_z=net_liquidity_z, northbound_z=northbound_z, margin_z=margin_z
            ),
            "rates": rates_signal(us10y_z, us2y_z),
            "usd": usd_risk_signal(dxy_z, usdcny_z),
            "credit": credit_signal(vix_z, hy_oas_z),
            "news": news_signal(news_score),
            "technical": None if closes is None else technical_signal(closes),
        }
    )


def to_verify(signals: Mapping[str, float | None]) -> tuple[str, ...]:
    """Dimensions that have no signal and must be flagged as unverified."""
    return tuple(name for name in DIMENSIONS if signals.get(name) is None)