"""RegimeDetector tests (E2-002 / T-E2-02)."""

from app.regime.detector import Regime, RegimeDetector


def test_vix_up_and_spreads_widening_is_risk_off() -> None:
    detector = RegimeDetector()

    result = detector.detect({"vix": 2.0, "credit_spread": 1.5})

    assert result.regime is Regime.RISK_OFF
    assert result.score < 0
    assert set(result.contributions) == {"vix", "credit_spread"}


def test_low_vix_and_positive_momentum_is_risk_on() -> None:
    detector = RegimeDetector()

    result = detector.detect({"vix": -1.5, "equity_momentum": 1.5, "northbound": 0.5})

    assert result.regime is Regime.RISK_ON
    assert result.score > 0


def test_small_signals_stay_neutral() -> None:
    detector = RegimeDetector()

    result = detector.detect({"vix": 0.1, "credit_spread": -0.1})

    assert result.regime is Regime.NEUTRAL


def test_missing_and_unknown_factors_are_ignored() -> None:
    detector = RegimeDetector()

    result = detector.detect({"vix": None, "unknown_factor": 5.0})

    assert result.regime is Regime.NEUTRAL
    assert result.score == 0.0
    assert result.used == ()


def test_weights_shift_the_score() -> None:
    factors = {"vix": 1.0, "equity_momentum": 1.0}
    equal = RegimeDetector().detect(factors)
    vix_heavy = RegimeDetector(weights={"vix": 5.0}).detect(factors)

    assert equal.score == 0.0
    assert vix_heavy.score < 0