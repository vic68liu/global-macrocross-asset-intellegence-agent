"""Adjusted-price alignment tests (E3-004)."""

import pytest

from app.backtest.adjust import adjusted_returns, apply_adjustment, to_latest_basis


def test_split_does_not_create_fake_return() -> None:
    raw = [100.0, 50.0]
    factors = [1.0, 2.0]

    returns = adjusted_returns(raw, factors)

    assert returns[0] is None
    assert returns[1] == pytest.approx(0.0)


def test_adjusted_returns_reflect_real_move() -> None:
    raw = [100.0, 50.0, 55.0]
    factors = [1.0, 2.0, 2.0]

    returns = adjusted_returns(raw, factors)

    assert returns[1] == pytest.approx(0.0)
    assert returns[2] == pytest.approx(0.1)


def test_apply_adjustment() -> None:
    assert apply_adjustment([10.0, 20.0], [1.0, 0.5]) == [10.0, 10.0]


def test_to_latest_basis_normalizes_last() -> None:
    basis = to_latest_basis([100.0, 50.0, 55.0], [1.0, 2.0, 2.0])

    assert basis[-1] == pytest.approx(1.0)
    assert basis == pytest.approx([100.0 / 110.0, 100.0 / 110.0, 1.0])


def test_empty_series() -> None:
    assert adjusted_returns([], []) == []
    assert to_latest_basis([], []) == []