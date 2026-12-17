"""Rich signal output tests (E2-011 / T-E2-10)."""

from dataclasses import asdict

from app.regime.output import build_output


def test_output_has_complete_fields() -> None:
    output = build_output(
        {"technical": 1.0, "macro": -1.0, "liquidity": 0.5},
        horizon="medium",
        to_verify=("news",),
    )

    fields = asdict(output)
    for name in (
        "score",
        "label",
        "horizon",
        "confidence",
        "risk_level",
        "positive_drivers",
        "reverse_risks",
        "to_verify",
        "invalidation",
    ):
        assert name in fields

    assert output.horizon == "medium"
    assert 0.0 <= output.confidence <= 1.0
    assert output.risk_level in {"low", "medium", "high"}
    assert output.invalidation


def test_drivers_are_split_by_sign() -> None:
    output = build_output({"technical": 1.0, "liquidity": 0.5, "macro": -1.0})

    assert output.positive_drivers == ("technical", "liquidity")
    assert output.reverse_risks == ("macro",)
    assert output.to_verify == ()


def test_to_verify_passthrough() -> None:
    output = build_output({"technical": 0.2}, to_verify=("liquidity", "news"))

    assert output.to_verify == ("liquidity", "news")