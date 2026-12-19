"""Look-ahead (truncation stability) tests (E3-006 / T-E3-01)."""

from app.backtest.lookahead import positions_from_strategy, verify_truncation_stability

RETURNS = [0.01, -0.02, 0.03, -0.01, 0.02, 0.0, -0.03, 0.04] * 4


def _momentum(history):
    if not history:
        return 0.0
    return 1.0 if sum(history[-3:]) > 0 else -1.0


def test_past_signals_stable_under_truncation() -> None:
    assert verify_truncation_stability(RETURNS, _momentum, cutoff=20)


def test_positions_only_depend_on_history() -> None:
    positions = positions_from_strategy(RETURNS, _momentum)

    assert positions[0] == 0.0
    assert positions[1] == _momentum(RETURNS[:1])
    assert positions[5] == _momentum(RETURNS[:5])


def test_full_equals_truncated_without_cutoff() -> None:
    assert verify_truncation_stability(RETURNS, _momentum)