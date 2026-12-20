"""The number and zero checks on an exposure explanation (architecture §13.1 rules 2 and 3).

The explainer may restate what code computed, never add to it. Every number in an exposure
explanation must be the computed total or an evidence amount, in any of the formats `1750000`,
`1,750,000` or `1.75 million`, and every date must be one the question gives (rule 2). The
explanation may not state a value of zero unless the computed total is zero (rule 3); "no
exposure rows" is not a stated zero, because an absent answer is not a value of 0.

The eval applies the same rules with its own parser (Decision 22), so a bug here is not hidden
from it.
"""

import re
from collections.abc import Iterable
from decimal import Decimal
from typing import Final

DATE: Final = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
SOURCE_ID: Final = re.compile(r"\b[A-Z]+-[\d-]*\d\b")  # EXP-002, SNAP-2026-12-31
NUMBER: Final = re.compile(r"\b\d[\d,]*(?:\.\d+)?(?:\s*million\b)?", re.IGNORECASE)
ZERO_WORD: Final = re.compile(r"\b(?:zero|nil)\b", re.IGNORECASE)
MILLION: Final = Decimal(1_000_000)


def explanation_problems(
    explanation: str,
    *,
    total: Decimal | None,
    amounts: Iterable[Decimal],
    question: str,
) -> list[str]:
    """Every broken rule in the explanation, each prefixed with its rule; empty when it passes.

    `total` is the computed total (None for an absent answer) and `amounts` the evidence amounts
    in USD.
    """
    without_ids = SOURCE_ID.sub(" ", explanation)
    numbers = numbers_in(without_ids)
    problems: list[str] = []
    if total != 0 and (0 in numbers or ZERO_WORD.search(without_ids)):
        computed = "no total was computed" if total is None else f"the computed total is {total}"
        problems.append(f"rule 3: the explanation states a value of zero, but {computed}")
    allowed = {*amounts, *([] if total is None else [total])}
    problems.extend(
        f"rule 2: the explanation states {number}, which no tool computed"
        for number in numbers
        if number != 0 and number not in allowed
    )
    asked = set(DATE.findall(question))
    problems.extend(
        f"rule 2: the explanation states {day}, which the question does not give"
        for day in DATE.findall(without_ids)
        if day not in asked
    )
    return problems


def numbers_in(text: str) -> list[Decimal]:
    """The numbers in `text`, leaving out ISO dates, which are checked on their own."""
    return [to_decimal(match.group()) for match in NUMBER.finditer(DATE.sub(" ", text))]


def to_decimal(token: str) -> Decimal:
    """`1750000`, `1,750,000` and `1.75 million` are the same number."""
    lowered = token.lower()
    value = Decimal(lowered.removesuffix("million").strip().replace(",", ""))
    return value * MILLION if lowered.endswith("million") else value
