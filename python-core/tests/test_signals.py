"""Dimension signal composition + corrected 159659 case (E2-003 follow-up)."""

import pytest

from app.factors.signals import (
    DIMENSIONS,
    compose_from_inputs,
    macro_signal,
    qdii_fx_translation,
    rates_signal,
    technical_signal,
    to_verify,
    usd_risk_signal,
)
from app.regime.decision import decide
from app.regime.horizons import HORIZONS, MultiHorizonScorer


def test_rates_and_usd_signs() -> None:
    assert rates_signal(-0.43, 0.65) == pytest.approx(-0.11)
    assert usd_risk_signal(1.00, 0.02) == pytest.approx(-0.51)


def test_qdii_translation_is_not_the_risk_signal() -> None:
    assert qdii_fx_translation(0.02) == pytest.approx(0.02)
    assert qdii_fx_translation(-0.02) == pytest.approx(-0.02)
    assert qdii_fx_translation(None) is None


def test_macro_does_not_use_rates_or_usd() -> None:
    signals = compose_from_inputs(us10y_z=-0.43, us2y_z=0.65, dxy_z=1.00, usdcny_z=0.02)
    assert "macro" not in signals
    assert "macro" in to_verify(signals)
    assert signals["rates"] == pytest.approx(-0.11)
    assert signals["usd"] == pytest.approx(-0.51)


def test_macro_from_growth_and_tightening_inputs() -> None:
    assert macro_signal(pmi_z=0.4) == pytest.approx(0.4)
    assert macro_signal(lpr_z=0.2, shibor_z=0.4) == pytest.approx(-0.3)
    assert macro_signal() is None


def test_technical_is_multi_day_risk_adjusted_momentum() -> None:
    trending = [100.0 + index for index in range(200)]
    signal = technical_signal(trending, lookback=20)
    assert signal is not None and signal > 0.8
    flat = [100.0] * 200
    assert technical_signal(flat) == 0.0
    assert technical_signal([100.0, 101.0, 102.0]) is None


def test_compose_full_set() -> None:
    closes = [100.0 + index for index in range(200)]
    signals = compose_from_inputs(
        pmi_z=0.3,
        net_liquidity_z=0.2,
        us10y_z=0.1,
        us2y_z=0.1,
        dxy_z=0.1,
        usdcny_z=0.1,
        vix_z=0.1,
        news_score=0.2,
        closes=closes,
    )
    assert set(signals) == set(DIMENSIONS)
    assert to_verify(signals) == ()


def test_corrected_159659_case_removes_double_counting() -> None:
    """The status case added macro=(rates+usd)/2 on top of rates and usd.

    With macro required to come from real macro inputs, the case collapses to
    four dimensions: short stays bullish, medium/long stay neutral, and macro is
    reported as unverified rather than synthesized.
    """
    signals = compose_from_inputs(us10y_z=-0.43, us2y_z=0.65, dxy_z=1.00, usdcny_z=0.02, vix_z=0.01)
    signals["technical"] = 0.714

    assert "macro" in to_verify(signals)
    scorer = MultiHorizonScorer()
    results = scorer.score({horizon: signals for horizon in HORIZONS})

    assert results["short"].score == pytest.approx(62.6, abs=0.2)
    assert results["short"].label == "bullish"
    assert results["medium"].score == pytest.approx(51.05, abs=0.2)
    assert results["medium"].label == "neutral"
    assert results["long"].score == pytest.approx(49.01, abs=0.2)
    assert results["long"].label == "neutral"

    medium = decide(signals, scorer=scorer.scorers["medium"])
    assert medium.confidence < 0.2