"""News LLM analysis tests (E4-001..E4-010)."""

import pytest

from app.news.analysis import (
    Credibility,
    EventType,
    Impact,
    InvalidAnalysis,
    is_digested,
    market_surprise,
    parse_analysis,
    parse_llm_json,
    sum_unique_sentiment,
)
from app.news.llm import analyze


def test_sentiment_is_clipped_to_range() -> None:
    high = parse_analysis({"summary": "x", "sentiment": 5, "event_type": "fed"})
    low = parse_analysis({"summary": "x", "sentiment": -9, "event_type": "fed"})

    assert high.sentiment == 1.0
    assert low.sentiment == -1.0


def test_event_impact_credibility_aliases() -> None:
    analysis = parse_analysis(
        {
            "summary": "美联储加息",
            "sentiment": -0.5,
            "event_type": "美联储",
            "impact": "短期",
            "credibility": "官方",
        }
    )

    assert analysis.event_type is EventType.FED
    assert analysis.impact is Impact.SHORT
    assert analysis.credibility is Credibility.OFFICIAL


def test_confidence_is_clipped() -> None:
    analysis = parse_analysis(
        {"summary": "x", "sentiment": 0, "event_type": "fed", "confidence": 9}
    )

    assert analysis.confidence == 1.0


def test_unknown_event_type_raises() -> None:
    with pytest.raises(InvalidAnalysis):
        parse_analysis({"summary": "x", "sentiment": 0, "event_type": "nope"})


def test_missing_summary_raises() -> None:
    with pytest.raises(InvalidAnalysis):
        parse_analysis({"sentiment": 0, "event_type": "fed"})


def test_invalid_json_raises() -> None:
    with pytest.raises(InvalidAnalysis):
        parse_llm_json("{not json")


def test_analyze_degrades_on_invalid_output() -> None:
    outcome = analyze("news", lambda prompt: "not json", retries=1)

    assert outcome.degraded is True
    assert outcome.analysis is None
    assert outcome.flag == "invalid_output"
    assert outcome.attempts == 2


def test_analyze_degrades_on_provider_error() -> None:
    def llm(prompt):
        raise TimeoutError("boom")

    outcome = analyze("news", llm, retries=0)

    assert outcome.degraded is True
    assert outcome.flag == "llm_error"
    assert outcome.attempts == 1


def test_analyze_succeeds_after_retry() -> None:
    calls = {"n": 0}

    def llm(prompt):
        calls["n"] += 1
        if calls["n"] == 1:
            return "bad"
        return '{"summary":"ok","sentiment":0.2,"event_type":"tech"}'

    outcome = analyze("news", llm, retries=1)

    assert outcome.degraded is False
    assert outcome.analysis is not None
    assert outcome.analysis.event_type is EventType.TECH


def test_market_surprise_is_actual_minus_expected() -> None:
    assert market_surprise(actual=5.2, expected=5.0) == pytest.approx(0.2)


def test_is_digested_threshold() -> None:
    assert is_digested(0.03)
    assert not is_digested(0.01)


def test_dedupe_prevents_double_counting() -> None:
    items = [
        {"url": "a", "s": 0.5},
        {"url": "a", "s": 0.5},
        {"url": "b", "s": -0.2},
    ]

    total = sum_unique_sentiment(
        items, key=lambda item: item["url"], sentiment=lambda item: item["s"]
    )

    assert total == pytest.approx(0.3)