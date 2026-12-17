"""Missing-factor neutral filling tests (E2-005 / T-E2-05)."""

from app.factors.missing import fill_missing


def test_fill_missing_marks_and_neutralizes() -> None:
    result = fill_missing(
        {"macro": 1.0},
        ["macro", "technical", "news"],
    )

    assert result.filled == {"macro": 1.0, "technical": 0.0, "news": 0.0}
    assert result.missing == ("technical", "news")


def test_none_counts_as_missing() -> None:
    result = fill_missing({"macro": None, "technical": 0.4}, ["macro", "technical"])

    assert result.filled == {"macro": 0.0, "technical": 0.4}
    assert result.missing == ("macro",)


def test_custom_neutral_value() -> None:
    result = fill_missing({}, ["macro"], neutral=0.5)

    assert result.filled["macro"] == 0.5
    assert result.missing == ("macro",)


def test_empty_input_does_not_crash() -> None:
    result = fill_missing({}, [])

    assert result.filled == {}
    assert result.missing == ()