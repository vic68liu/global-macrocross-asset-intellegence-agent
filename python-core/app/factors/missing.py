"""Missing-factor neutral filling (E2-005).

Guarantees every expected factor has a value (neutral by default) while
recording which ones were absent, so scoring degrades gracefully instead of
failing.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class FilledFactors:
    filled: dict[str, float]
    missing: tuple[str, ...]


def fill_missing(
    signals: Mapping[str, float | None],
    expected: Sequence[str],
    *,
    neutral: float = 0.0,
) -> FilledFactors:
    """Fill absent/``None`` expected factors with ``neutral`` and mark them."""
    filled: dict[str, float] = {}
    missing: list[str] = []
    for name in expected:
        value = signals.get(name)
        if value is None:
            filled[name] = neutral
            missing.append(name)
        else:
            filled[name] = value
    return FilledFactors(filled=filled, missing=tuple(missing))