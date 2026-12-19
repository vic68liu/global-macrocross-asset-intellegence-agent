"""A-share trading rules tests (E3-003 / T-E3-03, T-E3-04)."""

from app.backtest.rules import allowed_delta, available_to_sell, can_trade


def test_suspended_blocks_all_trades() -> None:
    assert not can_trade(suspended=True, direction=1)
    assert not can_trade(suspended=True, direction=-1)


def test_limit_up_blocks_buy_but_not_sell() -> None:
    assert not can_trade(suspended=False, limit_up=True, direction=1)
    assert can_trade(suspended=False, limit_up=True, direction=-1)


def test_limit_down_blocks_sell_but_not_buy() -> None:
    assert not can_trade(suspended=False, limit_down=True, direction=-1)
    assert can_trade(suspended=False, limit_down=True, direction=1)


def test_t_plus_1_available_to_sell() -> None:
    assert available_to_sell(holding=1000, bought_today=400) == 600
    assert available_to_sell(holding=1000, bought_today=0) == 1000


def test_t_plus_1_blocks_selling_same_day_buys() -> None:
    assert allowed_delta(target_delta=-800, holding=1000, bought_today=400) == -600
    assert allowed_delta(target_delta=-200, holding=1000, bought_today=400) == -200


def test_buy_is_unconstrained_by_t_plus_1() -> None:
    assert allowed_delta(target_delta=500, holding=1000, bought_today=400) == 500