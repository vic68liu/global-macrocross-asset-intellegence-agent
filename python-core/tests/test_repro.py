"""Reproducibility tests (E3-007 / T-E3-06)."""

from app.backtest.costs import CostModel
from app.backtest.engine import run_walk_forward
from app.backtest.repro import fingerprint

RETURNS = [0.01, -0.02, 0.03, -0.01, 0.02] * 6


def _strategy(history):
    return 1.0 if history and sum(history[-3:]) > 0 else -1.0


def test_same_params_same_fingerprint() -> None:
    first = run_walk_forward(RETURNS, train_size=10, test_size=5, strategy=_strategy)
    second = run_walk_forward(RETURNS, train_size=10, test_size=5, strategy=_strategy)

    assert fingerprint(first) == fingerprint(second)


def test_different_params_change_fingerprint() -> None:
    free = run_walk_forward(RETURNS, train_size=10, test_size=5, strategy=_strategy)
    costly = run_walk_forward(
        RETURNS,
        train_size=10,
        test_size=5,
        strategy=_strategy,
        cost_model=CostModel(),
    )

    assert fingerprint(free) != fingerprint(costly)