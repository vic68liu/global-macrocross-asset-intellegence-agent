"""Sector / fund-flow factor tests (E2-009 / T-E2-08)."""

import pytest

from app.factors.flows import (
    etf_fund_flow,
    excess_returns,
    market_breadth,
    relative_strength_index,
)


def test_excess_returns() -> None:
    assert excess_returns([0.02, -0.01], [0.01, 0.0]) == [
        pytest.approx(0.01),
        pytest.approx(-0.01),
    ]


def test_excess_returns_handles_none() -> None:
    assert excess_returns([0.02, None], [0.01, 0.0]) == [pytest.approx(0.01), None]


def test_relative_strength_index() -> None:
    result = relative_strength_index([4.0, 5.0], [2.0, 2.0])

    assert result == [pytest.approx(2.0), pytest.approx(2.5)]


def test_relative_strength_zero_benchmark_is_none() -> None:
    assert relative_strength_index([4.0], [0.0]) == [None]


def test_etf_fund_flow() -> None:
    assert etf_fund_flow(1_000_000, 3.5) == pytest.approx(3_500_000)


def test_market_breadth() -> None:
    assert market_breadth(60, 40) == pytest.approx(0.6)
    assert market_breadth(0, 0) == 0.5