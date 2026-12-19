"""Performance metrics tests (E3-005 / T-E3-07), hand-checked."""

import pytest

from app.backtest.metrics import (
    annualized_return,
    annualized_volatility,
    equity_curve,
    max_drawdown,
    sharpe_ratio,
    total_return,
)


def test_equity_curve_and_total_return() -> None:
    curve = equity_curve([0.1, -0.1])

    assert curve == pytest.approx([1.0, 1.1, 0.99])
    assert total_return(curve) == pytest.approx(-0.01)


def test_max_drawdown() -> None:
    assert max_drawdown([1.0, 1.2, 0.9, 1.0]) == pytest.approx(0.25)


def test_max_drawdown_monotonic_is_zero() -> None:
    assert max_drawdown([1.0, 1.1, 1.2]) == 0.0


def test_annualized_return() -> None:
    assert annualized_return([0.1, 0.1], periods_per_year=2) == pytest.approx(0.21)


def test_annualized_volatility_hand_calc() -> None:
    expected = 0.0081649658 * (252**0.5)
    assert annualized_volatility([0.01, 0.02, 0.03]) == pytest.approx(expected)


def test_sharpe_ratio_hand_calc() -> None:
    expected = 38.887
    assert sharpe_ratio([0.01, 0.02, 0.03]) == pytest.approx(expected, rel=1e-3)


def test_sharpe_zero_volatility() -> None:
    assert sharpe_ratio([0.01, 0.01, 0.01]) == 0.0