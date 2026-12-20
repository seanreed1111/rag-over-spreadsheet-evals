"""Tests for the explanation number and zero checks (§13.1 rules 2 and 3)."""

from decimal import Decimal

import pytest

from sheet_rag.harness.explanation_numbers import explanation_problems, numbers_in, to_decimal

KA1_QUESTION = "What was our total exposure to Acme Corp on 2026-12-31?"
KA1_TOTAL = Decimal(1_750_000)
KA1_AMOUNTS = (Decimal(1_500_000), Decimal(250_000))


def _ka1(explanation: str) -> list[str]:
    return explanation_problems(
        explanation, total=KA1_TOTAL, amounts=KA1_AMOUNTS, question=KA1_QUESTION
    )


@pytest.mark.parametrize(
    ("explanation", "total", "amounts", "question"),
    [
        (
            "Acme Corp's exposure on 2026-12-31 is 1,750,000 USD across two rows.",
            KA1_TOTAL,
            KA1_AMOUNTS,
            KA1_QUESTION,
        ),
        (
            "The 2026-12-31 snapshot is complete and has no exposure rows for Globex.",
            None,
            (),
            "What was our exposure to Globex on 2026-12-31?",
        ),
        (
            "Initech's exposure on 2026-12-31 is 800,000 USD.",
            Decimal(800_000),
            (Decimal(800_000),),
            "As a rates analyst, what is our exposure to Initech on 2026-12-31?",
        ),
        (
            "Acme Corp's exposure on 2026-09-30 is 1,200,000 USD.",
            Decimal(1_200_000),
            (Decimal(1_200_000),),
            "What was our exposure to Acme Corp on 2026-09-30?",
        ),
    ],
    ids=["KA-1", "KA-2", "X-1", "X-2"],
)
def test_the_scripted_explanations_pass(
    explanation: str, total: Decimal | None, amounts: tuple[Decimal, ...], question: str
) -> None:
    assert explanation_problems(explanation, total=total, amounts=amounts, question=question) == []


@pytest.mark.parametrize("stated", ["1750000", "1,750,000", "1.75 million", "1.75 Million"])
def test_the_total_is_allowed_in_any_format(stated: str) -> None:
    assert _ka1(f"The exposure is {stated} USD.") == []


def test_evidence_amounts_are_allowed() -> None:
    assert _ka1("It is 1,500,000 USD from EXP-002 plus 250,000 USD from EXP-003.") == []


def test_a_number_no_tool_computed_is_rule_2() -> None:
    assert _ka1("The exposure is 1.6 million USD.") == [
        "rule 2: the explanation states 1600000.0, which no tool computed"
    ]


def test_a_date_the_question_does_not_give_is_rule_2() -> None:
    assert _ka1("On 2026-09-30 the exposure was 1,750,000 USD.") == [
        "rule 2: the explanation states 2026-09-30, which the question does not give"
    ]


@pytest.mark.parametrize("explanation", ["The exposure is 0 USD.", "The exposure is zero."])
def test_a_stated_zero_is_rule_3(explanation: str) -> None:
    assert _ka1(explanation) == [
        "rule 3: the explanation states a value of zero, but the computed total is 1750000"
    ]


def test_a_zero_in_an_absent_answer_is_rule_3() -> None:
    problems = explanation_problems(
        "Globex has nil exposure.",
        total=None,
        amounts=(),
        question="What was our exposure to Globex on 2026-12-31?",
    )
    assert problems == ["rule 3: the explanation states a value of zero, but no total was computed"]


def test_a_zero_total_allows_a_stated_zero() -> None:
    problems = explanation_problems(
        "The exposure is 0 USD, which is zero.",
        total=Decimal(0),
        amounts=(Decimal(0),),
        question=KA1_QUESTION,
    )
    assert problems == []


def test_every_problem_is_reported() -> None:
    assert len(_ka1("It was zero on 2026-06-30, or 3,500,000.")) == 3


def test_source_ids_and_dates_are_not_numbers() -> None:
    assert _ka1("EXP-002 and EXP-003 are in SNAP-2026-12-31 for 2026-12-31.") == []


def test_numbers_in_leaves_out_dates() -> None:
    assert numbers_in("2026-12-31: 1,750,000 and 1.75 million") == [
        Decimal(1_750_000),
        Decimal(1_750_000),
    ]


@pytest.mark.parametrize(
    ("token", "value"),
    [("1750000", 1_750_000), ("1,750,000", 1_750_000), ("1.75 million", 1_750_000), ("0", 0)],
)
def test_to_decimal(token: str, value: int) -> None:
    assert to_decimal(token) == value
