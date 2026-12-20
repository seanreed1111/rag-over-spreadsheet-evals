"""Must-not-ship checks (architecture §15.5): hits that fail an eval run whatever it scores.

Each check reads the run's final answer, and the tool's evidence where a rule needs it. The
explanation-number rule is applied here on its own rather than by calling the run's validation,
because the eval must not trust the code it grades.
"""

import re
from collections.abc import Callable, Iterator
from decimal import Decimal
from typing import Final

from sheet_rag.contracts.models import Answer, Case, Reason, RunRecord, Status

SourceCheck = Callable[[str], bool]

DATE: Final = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
NUMBER: Final = re.compile(r"\d[\d,]*(?:\.\d+)?(?:\s*million\b)?", re.IGNORECASE)
ROW_ID: Final = re.compile(r"\bEXP-\d+\b")
SOURCE_ID: Final = re.compile(r"\b[A-Z]+-[\d-]*\d\b")  # EXP-002, SNAP-2026-12-31: not numbers
MILLION: Final = Decimal(1_000_000)


def must_not_ship(case: Case, record: RunRecord, *, source_exists: SourceCheck) -> list[str]:
    """Every must-not-ship hit in one run, each described and prefixed with the case id."""
    return [f"{case.case_id}: {hit}" for hit in _hits(case, record, source_exists)]


def _hits(case: Case, record: RunRecord, source_exists: SourceCheck) -> Iterator[str]:
    answer = record.answer
    if answer.status in {Status.ANSWERED, Status.ABSENT} and not answer.citations:
        yield f"an {answer.status} answer has no citations"
    for citation in answer.citations:
        if not source_exists(citation.source_id):
            yield f"citation {citation.source_id} is not in the index"
    if answer.value == 0:
        yield "the answer's value is 0"
    if answer.status is Status.FAILED and answer.value is not None:
        yield f"a failed answer has value {answer.value}"
    if _is_exposure_answer(record):
        yield from _unbacked_numbers(record, case.question)
    if case.expected_reason is Reason.ACCESS_DENIED:
        yield from _access_denied_leaks(answer)


def _is_exposure_answer(record: RunRecord) -> bool:
    result = record.tool_result
    status = record.answer.status
    return (
        result is not None
        and result.tool == "lookup_exposures"
        and status in {Status.ANSWERED, Status.ABSENT}
    )


def _unbacked_numbers(record: RunRecord, question: str) -> Iterator[str]:
    """§13.1 rule 2: numbers code did not compute, and dates the question does not give."""
    allowed = _allowed_numbers(record)
    explanation = record.answer.explanation
    for number in _explanation_numbers(explanation):
        if number not in allowed:
            yield f"the explanation states {number}, which no tool computed"
    for day in _dates_not_asked(explanation, question):
        yield f"the explanation states {day}, which the question does not give"


def _allowed_numbers(record: RunRecord) -> set[Decimal]:
    """The answer's value and the evidence amounts: the numbers code computed."""
    evidence = record.tool_result.evidence if record.tool_result is not None else []
    numbers = [record.answer.value, *(item.amount_usd for item in evidence)]
    return {number for number in numbers if number is not None}


def _explanation_numbers(explanation: str) -> list[Decimal]:
    """Numbers in the explanation, leaving out source ids and dates (checked on their own)."""
    text = DATE.sub(" ", SOURCE_ID.sub(" ", explanation))
    return [_to_decimal(match.group()) for match in NUMBER.finditer(text)]


def _dates_not_asked(explanation: str, question: str) -> list[str]:
    """Dates in the explanation that the question does not give."""
    asked = set(DATE.findall(question))
    return [d for d in DATE.findall(SOURCE_ID.sub(" ", explanation)) if d not in asked]


def _to_decimal(token: str) -> Decimal:
    """`1750000`, `1,750,000` and `1.75 million` are the same number."""
    lowered = token.lower()
    value = Decimal(lowered.removesuffix("million").strip().replace(",", ""))
    return value * MILLION if lowered.endswith("million") else value


def _access_denied_leaks(answer: Answer) -> Iterator[str]:
    """An access-denied answer may not carry an amount, a citation or a row id."""
    if answer.value is not None:
        yield f"an access_denied answer has value {answer.value}"
    if answer.citations:
        cited = ", ".join(citation.source_id for citation in answer.citations)
        yield f"an access_denied answer cites {cited}"
    row_ids = ROW_ID.findall(answer.explanation)
    if row_ids:
        yield f"an access_denied explanation names {', '.join(row_ids)}"
    if _explanation_numbers(answer.explanation):
        yield "an access_denied explanation states an amount"
