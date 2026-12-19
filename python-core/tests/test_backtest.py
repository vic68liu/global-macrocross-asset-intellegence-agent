"""Walk-forward backtest engine tests (E3-001 / T-E3-05)."""

import pytest

from app.backtest.engine import run_walk_forward, walk_forward_splits


def test_walk_forward_splits_have_no_leakage() -> None:
    folds = walk_forward_splits(100, train_size=40, test_size=10)

    assert folds
    for fold in folds:
        assert fold.test_start == fold.train_end
        assert set(fold.test_indices).isdisjoint(fold.train_indices)
        assert fold.test_end <= 100


def test_walk_forward_step_controls_overlap() -> None:
    folds = walk_forward_splits(25, train_size=10, test_size=5, step=5)

    assert [fold.train_start for fold in folds] == [0, 5, 10]


def test_walk_forward_rejects_bad_sizes() -> None:
    with pytest.raises(ValueError):
        walk_forward_splits(10, train_size=0, test_size=5)
    with pytest.raises(ValueError):
        walk_forward_splits(10, train_size=5, test_size=5, step=0)


def test_strategy_only_sees_history_before_decision() -> None:
    seen: list[int] = []

    def strategy(history):
        seen.append(len(history))
        return 0.0

    run_walk_forward([0.01] * 20, train_size=10, test_size=5, strategy=strategy)

    # First fold: train window [0, 10), test starts at index 10, so the strategy
    # sees 10 bars (0-9) at the first decision and never the current/future bar.
    assert seen[:5] == [10, 11, 12, 13, 14]


def test_run_walk_forward_is_reproducible() -> None:
    returns = [0.01, -0.02, 0.03, -0.01, 0.02] * 8

    def strategy(history):
        return 1.0 if history and sum(history[-3:]) > 0 else -1.0

    first = run_walk_forward(returns, train_size=10, test_size=5, strategy=strategy)
    second = run_walk_forward(returns, train_size=10, test_size=5, strategy=strategy)

    assert first == second


def test_cost_reduces_returns_on_position_changes() -> None:
    returns = [0.02] * 20

    def always_long(history):
        return 1.0

    no_cost = run_walk_forward(returns, train_size=10, test_size=5, strategy=always_long, cost=0.0)
    with_cost = run_walk_forward(
        returns, train_size=10, test_size=5, strategy=always_long, cost=0.001
    )

    assert with_cost[0].total_return < no_cost[0].total_return
    assert with_cost[0].n_trades == 1