"""Liquidity/credit/real-rate factor tests (E2-008 / T-E2-07)."""

import pytest

from app.factors.macro import (
    credit_spread,
    net_liquidity,
    real_rate_factor,
    series_change,
    series_pct_change,
)


def test_net_liquidity() -> None:
    assert net_liquidity(8000.0, 500.0, 400.0) == 7100.0


def test_credit_spread_weighted() -> None:
    assert credit_spread(400.0, 120.0) == pytest.approx(288.0)


def test_series_change() -> None:
    assert series_change([1.0, 2.0, 4.0]) == [None, 1.0, 2.0]


def test_series_change_handles_none() -> None:
    assert series_change([1.0, None, 4.0]) == [None, None, None]


def test_series_pct_change() -> None:
    assert series_pct_change([100.0, 110.0, 99.0]) == [None, pytest.approx(0.1), pytest.approx(-0.1)]


def test_series_pct_change_zero_base_is_none() -> None:
    assert series_pct_change([0.0, 5.0]) == [None, None]


def test_real_rate_factor_passthrough() -> None:
    assert real_rate_factor(1.75) == 1.75