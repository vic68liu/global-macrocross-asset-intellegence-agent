"""Transmission rules engine (E2-007).

Maps macro events (rate moves, yields, USD, commodities) to affected assets with
a direction (+1 supportive / -1 adverse), the transmission chain, and a strength
in [0, 1]. Rules are a declarative table so they can be tuned/extended.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Rule:
    event: str
    when: Mapping[str, Any]
    asset: str
    direction: int
    chain: tuple[str, ...]
    strength: float


@dataclass(frozen=True)
class Transmission:
    asset: str
    direction: int
    chain: tuple[str, ...]
    strength: float
    rule: str


DEFAULT_RULES: tuple[Rule, ...] = (
    Rule(
        event="rate_change",
        when={"direction": "hike"},
        asset="growth_stocks",
        direction=-1,
        chain=("加息", "资金成本↑", "折现率↑", "成长股估值承压"),
        strength=0.8,
    ),
    Rule(
        event="rate_change",
        when={"direction": "cut", "kind": "preventive"},
        asset="growth_stocks",
        direction=1,
        chain=("预防性降息", "估值修复", "成长股受益"),
        strength=0.6,
    ),
    Rule(
        event="rate_change",
        when={"direction": "cut", "kind": "recessionary"},
        asset="equities",
        direction=-1,
        chain=("衰退式降息", "盈利下滑+信用风险", "股票仍可能下跌"),
        strength=0.7,
    ),
    Rule(
        event="yield_change",
        when={"direction": "up", "real": True},
        asset="gold",
        direction=-1,
        chain=("实际利率↑", "无息资产吸引力↓", "黄金承压"),
        strength=0.7,
    ),
    Rule(
        event="yield_change",
        when={"direction": "up"},
        asset="long_duration",
        direction=-1,
        chain=("长端收益率↑", "融资成本↑", "长久期资产承压"),
        strength=0.6,
    ),
    Rule(
        event="usd_change",
        when={"direction": "up"},
        asset="em_assets",
        direction=-1,
        chain=("美元↑", "新兴市场资金面承压"),
        strength=0.5,
    ),
    Rule(
        event="commodity_change",
        when={"commodity": "oil", "direction": "up"},
        asset="energy",
        direction=1,
        chain=("原油↑", "能源板块盈利改善"),
        strength=0.6,
    ),
    Rule(
        event="commodity_change",
        when={"commodity": "oil", "direction": "up"},
        asset="airlines",
        direction=-1,
        chain=("原油↑", "燃油成本↑", "航空/运输承压"),
        strength=0.6,
    ),
)


class TransmissionEngine:
    def __init__(self, rules: Sequence[Rule] | None = None) -> None:
        self.rules = list(DEFAULT_RULES if rules is None else rules)

    def evaluate(self, event: Mapping[str, Any]) -> list[Transmission]:
        results: list[Transmission] = []
        for rule in self.rules:
            if event.get("event") != rule.event:
                continue
            if all(event.get(key) == value for key, value in rule.when.items()):
                results.append(
                    Transmission(
                        asset=rule.asset,
                        direction=rule.direction,
                        chain=rule.chain,
                        strength=rule.strength,
                        rule=f"{rule.event}->{rule.asset}",
                    )
                )
        return results