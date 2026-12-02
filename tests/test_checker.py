import pytest

from groundedness import check_groundedness


REFERENCE = (
    "Customers can return products within 30 days of purchase. "
    "Products must be unused."
)


def test_fully_supported_claim():
    result = check_groundedness(
        REFERENCE,
        "Customers can return products within 30 days of purchase.",
    )

    assert result.overall_verdict == "supported"
    assert len(result.claims) == 1
    assert result.claims[0].verdict == "supported"
    assert result.claims[0].evidence == [
        "Customers can return products within 30 days of purchase."
    ]


def test_unsupported_claim():
    result = check_groundedness(
        REFERENCE,
        "Customers can return products within 60 days.",
    )

    assert result.overall_verdict == "unsupported"
    assert result.claims[0].verdict == "unsupported"
    assert result.claims[0].evidence == []


def test_numeric_claim_is_not_supported_when_reference_omits_number():
    result = check_groundedness(
        "Customers can return products after purchase.",
        "Customers can return products within 30 days.",
    )

    assert result.claims[0].verdict != "supported"


def test_partially_supported_answer_with_two_claims():
    result = check_groundedness(
        REFERENCE,
        "Products must be unused. Refunds are processed within 5 business days.",
    )

    assert result.overall_verdict == "partially_supported"
    assert [claim.verdict for claim in result.claims] == [
        "supported",
        "unsupported",
    ]


@pytest.mark.parametrize(
    ("reference", "answer"),
    [
        ("", "An answer."),
        ("A policy.", ""),
        ("   ", "An answer."),
    ],
)
def test_rejects_empty_inputs(reference, answer):
    with pytest.raises(ValueError):
        check_groundedness(reference, answer)
