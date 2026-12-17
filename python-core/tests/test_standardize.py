"""Factor standardization tests (E2-001 / T-E2-01), hand-checked."""

import pytest

from app.factors.standardize import rolling_zscore, zscore


def test_zscore_matches_hand_calculation() -> None:
    result = zscore([1.0, 2.0, 3.0])

    expected = [-1.224744871391589, 0.0, 1.224744871391589]
    for actual, value in zip(result, expected, strict=True):
        assert actual == pytest.approx(value)


def test_zscore_insufficient_points() -> None:
    assert zscore([1.0]) == [None]


def test_zscore_constant_series_is_zero() -> None:
    assert zscore([5.0, 5.0, 5.0]) == [0.0, 0.0, 0.0]


def test_zscore_handles_none() -> None:
    result = zscore([1.0, None, 3.0])

    assert result[1] is None
    assert result[0] == pytest.approx(-1.0)
    assert result[2] == pytest.approx(1.0)


def test_rolling_zscore_uses_trailing_window() -> None:
    result = rolling_zscore([1.0, 2.0, 3.0, 4.0], window=3)

    assert result[0] is None
    assert result[1] is None
    assert result[2] == pytest.approx(1.224744871391589)
    assert result[3] == pytest.approx(1.224744871391589)


def test_rolling_zscore_rejects_bad_window() -> None:
    with pytest.raises(ValueError):
        rolling_zscore([1.0, 2.0], window=1)