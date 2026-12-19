"""Walk-forward backtest engine (E3-001).

A lightweight, dependency-free engine: splits a return series into sequential
train/test folds and evaluates a strategy on each test window using only the
causal history before each decision point (no look-ahead). Portfolio weights are
clipped to [-1, 1]; transaction cost is applied on position changes (E3-002).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from app.backtest.costs import CostModel

PositionFn = Callable[[Sequence[float]], float]


@dataclass(frozen=True)
class Fold:
    train_start: int
    train_end: int
    test_start: int
    test_end: int

    @property
    def train_indices(self) -> range:
        return range(self.train_start, self.train_end)

    @property
    def test_indices(self) -> range:
        return range(self.test_start, self.test_end)


@dataclass(frozen=True)
class FoldResult:
    fold: Fold
    total_return: float
    n_trades: int


def walk_forward_splits(
    n_samples: int, train_size: int, test_size: int, step: int | None = None
) -> list[Fold]:
    """Sequential train-then-test folds; test starts where train ends."""
    if train_size <= 0 or test_size <= 0:
        raise ValueError("train_size and test_size must be positive")
    step = test_size if step is None else step
    if step <= 0:
        raise ValueError("step must be positive")

    folds: list[Fold] = []
    start = 0
    while start + train_size + test_size <= n_samples:
        folds.append(
            Fold(
                train_start=start,
                train_end=start + train_size,
                test_start=start + train_size,
                test_end=start + train_size + test_size,
            )
        )
        start += step
    return folds


def run_walk_forward(
    returns: Sequence[float],
    *,
    train_size: int,
    test_size: int,
    strategy: PositionFn,
    step: int | None = None,
    cost: float = 0.0,
    cost_model: CostModel | None = None,
) -> list[FoldResult]:
    """Evaluate ``strategy`` on each test fold; history is strictly causal."""
    results: list[FoldResult] = []
    for fold in walk_forward_splits(len(returns), train_size, test_size, step):
        equity = 1.0
        previous_position = 0.0
        trades = 0
        for index in fold.test_indices:
            history = returns[fold.train_start:index]
            position = max(-1.0, min(1.0, strategy(history)))
            if position != previous_position:
                trades += 1
            delta = position - previous_position
            trade_cost = cost_model.cost(delta) if cost_model is not None else cost * abs(delta)
            equity *= 1.0 + position * returns[index] - trade_cost
            previous_position = position
        results.append(FoldResult(fold=fold, total_return=equity - 1.0, n_trades=trades))
    return results