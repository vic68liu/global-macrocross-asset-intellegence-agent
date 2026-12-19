"""Transaction-cost model tests (E3-002 / T-E3-02)."""

import pytest

from app.backtest.costs import CostModel
from app.backtest.engine import run_walk_forward


def test_buy_cost_is_commission_plus_slippage() -> None:
    model = CostModel(commission=0.0003, slippage=0.0005, stamp_tax=0.0005)

    assert model.cost(1.0) == pytest.approx(0.0008)


def test_sell_cost_adds_stamp_tax() -> None:
    model = CostModel(commission=0.0003, slippage=0.0005, stamp_tax=0.0005)

    assert model.cost(-1.0) == pytest.approx(0.0013)


def test_cost_model_reduces_returns() -> None:
    returns = [0.02] * 20

    def always_long(history):
        return 1.0

    free = run_walk_forward(
        returns, train_size=10, test_size=5, strategy=always_long, cost_model=None
    )
    costly = run_walk_forward(
        returns,
        train_size=10,
        test_size=5,
        strategy=always_long,
        cost_model=CostModel(commission=0.0003, slippage=0.0005, stamp_tax=0.0005),
    )

    assert costly[0].total_return < free[0].total_return


def test_zero_cost_model_matches_no_cost() -> None:
    returns = [0.01, -0.02, 0.03, -0.01, 0.02] * 4

    def strategy(history):
        return 1.0 if history and history[-1] > 0 else -1.0

    free = run_walk_forward(returns, train_size=8, test_size=4, strategy=strategy)
    zero = run_walk_forward(
        returns,
        train_size=8,
        test_size=4,
        strategy=strategy,
        cost_model=CostModel(commission=0.0, slippage=0.0, stamp_tax=0.0),
    )

    assert free[0].total_return == pytest.approx(zero[0].total_return)