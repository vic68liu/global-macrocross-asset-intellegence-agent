"""Structured news analysis parsing (E4-001/002/003/006/007/008/009/010).

Validates LLM JSON into a typed :class:`NewsAnalysis`, clips out-of-range values,
maps event/impact/credibility to fixed enums, and provides surprise + dedup
helpers. Numeric market data (actual/expected) is never taken from the LLM.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class EventType(StrEnum):
    FED = "fed"
    US_CN = "us_cn"
    GEOPOLITICS = "geopolitics"
    FISCAL = "fiscal"
    CENTRAL_BANK = "central_bank"
    TECH = "tech"
    CORPORATE = "corporate"


class Impact(StrEnum):
    SHORT = "short"
    TREND = "trend"


class Credibility(StrEnum):
    OFFICIAL = "official"
    MEDIA = "media"
    RUMOR = "rumor"


EVENT_ALIASES: dict[str, EventType] = {
    "fed": EventType.FED,
    "fomc": EventType.FED,
    "美联储": EventType.FED,
    "us_cn": EventType.US_CN,
    "中美": EventType.US_CN,
    "us-china": EventType.US_CN,
    "geopolitics": EventType.GEOPOLITICS,
    "地缘": EventType.GEOPOLITICS,
    "war": EventType.GEOPOLITICS,
    "fiscal": EventType.FISCAL,
    "财政": EventType.FISCAL,
    "central_bank": EventType.CENTRAL_BANK,
    "央行": EventType.CENTRAL_BANK,
    "pboc": EventType.CENTRAL_BANK,
    "ecb": EventType.CENTRAL_BANK,
    "tech": EventType.TECH,
    "科技": EventType.TECH,
    "corporate": EventType.CORPORATE,
    "企业": EventType.CORPORATE,
}

IMPACT_ALIASES: dict[str, Impact] = {
    "short": Impact.SHORT,
    "短期": Impact.SHORT,
    "trend": Impact.TREND,
    "long": Impact.TREND,
    "趋势": Impact.TREND,
}

CREDIBILITY_ALIASES: dict[str, Credibility] = {
    "official": Credibility.OFFICIAL,
    "官方": Credibility.OFFICIAL,
    "media": Credibility.MEDIA,
    "媒体": Credibility.MEDIA,
    "rumor": Credibility.RUMOR,
    "传闻": Credibility.RUMOR,
}


class InvalidAnalysis(ValueError):
    """Raised when an analysis payload cannot be validated."""


@dataclass(frozen=True)
class NewsAnalysis:
    summary: str
    sentiment: float
    event_type: EventType
    impact: Impact
    confidence: float
    credibility: Credibility


def clip(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _enum(raw: str, aliases: Mapping[str, Any], field: str) -> Any:
    key = str(raw).strip().lower()
    if key not in aliases:
        raise InvalidAnalysis(f"unknown {field}: {raw}")
    return aliases[key]


def parse_analysis(payload: Mapping[str, Any]) -> NewsAnalysis:
    try:
        summary = str(payload["summary"]).strip()
        sentiment = clip(float(payload["sentiment"]), -1.0, 1.0)
        confidence = clip(float(payload.get("confidence", 0.5)), 0.0, 1.0)
        event_type = _enum(payload["event_type"], EVENT_ALIASES, "event_type")
        impact = _enum(payload.get("impact", "trend"), IMPACT_ALIASES, "impact")
        credibility = _enum(
            payload.get("credibility", "media"), CREDIBILITY_ALIASES, "credibility"
        )
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, InvalidAnalysis):
            raise
        raise InvalidAnalysis(str(exc)) from exc

    if not summary:
        raise InvalidAnalysis("empty summary")
    return NewsAnalysis(
        summary=summary,
        sentiment=sentiment,
        event_type=event_type,
        impact=impact,
        confidence=confidence,
        credibility=credibility,
    )


def parse_llm_json(text: str) -> NewsAnalysis:
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise InvalidAnalysis("invalid json") from exc
    if not isinstance(payload, Mapping):
        raise InvalidAnalysis("analysis must be a JSON object")
    return parse_analysis(payload)


def market_surprise(actual: float, expected: float) -> float:
    """surprise = actual - expected (from data sources, not the LLM)."""
    return actual - expected


def is_digested(price_move: float, *, threshold: float = 0.02) -> bool:
    """Whether the post-event move shows the market has absorbed the event."""
    return abs(price_move) >= threshold


def dedupe_by(items: Iterable[Any], key: Callable[[Any], Any]) -> list[Any]:
    seen: set[Any] = set()
    result: list[Any] = []
    for item in items:
        marker = key(item)
        if marker in seen:
            continue
        seen.add(marker)
        result.append(item)
    return result


def sum_unique_sentiment(
    items: Iterable[Any], *, key: Callable[[Any], Any], sentiment: Callable[[Any], float]
) -> float:
    """Sum sentiment once per dedup key (repeat news must not double-count)."""
    return sum(sentiment(item) for item in dedupe_by(items, key))