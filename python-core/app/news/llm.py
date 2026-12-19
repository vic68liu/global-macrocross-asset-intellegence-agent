"""LLM news analysis with retries and graceful degradation (E4-001/E4-004).

On invalid JSON or a failing LLM call, retries are attempted; if all fail the
article is skipped (``analysis=None``) with a flag and is not scored.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from app.news.analysis import InvalidAnalysis, NewsAnalysis, parse_llm_json

PROMPT_TEMPLATE = (
    "Analyze the macro news and return ONLY JSON with keys: "
    "summary, sentiment (-1..1), event_type "
    "(fed|us_cn|geopolitics|fiscal|central_bank|tech|corporate), "
    "impact (short|trend), confidence (0..1), credibility "
    "(official|media|rumor).\n\nNews:\n"
)


@dataclass(frozen=True)
class AnalysisOutcome:
    analysis: NewsAnalysis | None
    degraded: bool
    flag: str | None
    attempts: int


def build_prompt(article: str) -> str:
    return PROMPT_TEMPLATE + article


def analyze(
    article: str,
    llm: Callable[[str], str],
    *,
    retries: int = 1,
) -> AnalysisOutcome:
    last_flag = "llm_error"
    attempts = 0
    for _ in range(retries + 1):
        attempts += 1
        try:
            raw = llm(build_prompt(article))
            return AnalysisOutcome(parse_llm_json(raw), degraded=False, flag=None, attempts=attempts)
        except InvalidAnalysis:
            last_flag = "invalid_output"
        except Exception:  # noqa: BLE001 - any provider failure degrades gracefully
            last_flag = "llm_error"
    return AnalysisOutcome(analysis=None, degraded=True, flag=last_flag, attempts=attempts)