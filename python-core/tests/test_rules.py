"""Transmission rules tests (E2-007 / T-E2-06)."""

from app.factors.rules import TransmissionEngine


def _by_asset(results):
    return {result.asset: result for result in results}


def test_rate_hike_pressures_growth_via_discount_rate() -> None:
    results = _by_asset(
        TransmissionEngine().evaluate({"event": "rate_change", "direction": "hike"})
    )

    growth = results["growth_stocks"]
    assert growth.direction == -1
    assert "折现率" in "".join(growth.chain)


def test_preventive_vs_recessionary_cut_differ() -> None:
    engine = TransmissionEngine()

    preventive = _by_asset(
        engine.evaluate({"event": "rate_change", "direction": "cut", "kind": "preventive"})
    )
    recessionary = _by_asset(
        engine.evaluate({"event": "rate_change", "direction": "cut", "kind": "recessionary"})
    )

    assert preventive["growth_stocks"].direction == 1
    assert recessionary["equities"].direction == -1


def test_real_yield_up_pressures_gold() -> None:
    results = _by_asset(
        TransmissionEngine().evaluate(
            {"event": "yield_change", "direction": "up", "real": True}
        )
    )

    assert results["gold"].direction == -1


def test_usd_up_pressures_em_assets() -> None:
    results = _by_asset(
        TransmissionEngine().evaluate({"event": "usd_change", "direction": "up"})
    )

    assert results["em_assets"].direction == -1


def test_oil_up_helps_energy_and_hurts_airlines() -> None:
    results = _by_asset(
        TransmissionEngine().evaluate(
            {"event": "commodity_change", "commodity": "oil", "direction": "up"}
        )
    )

    assert results["energy"].direction == 1
    assert results["airlines"].direction == -1
    assert all(0.0 <= result.strength <= 1.0 for result in results.values())


def test_unknown_event_returns_empty() -> None:
    assert TransmissionEngine().evaluate({"event": "unknown"}) == []