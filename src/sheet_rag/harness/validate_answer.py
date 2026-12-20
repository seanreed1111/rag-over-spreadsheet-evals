"""Build the final answer from a tool result and the explainer's draft (§12.3, §13.1).

Status, value, unit and citations always come from the tool result. The draft supplies only the
explanation, the ids of the sources it relied on and, for policy answers, whether the passage
answers the question. All five rules of §13.1 apply; rules 2 and 3, the number and zero checks
on an exposure explanation, are in `explanation_numbers.py`. A failed check gives a `failed`
answer with `validation_failed` that names the check, never a quietly corrected answer.
"""

from collections.abc import Callable
from dataclasses import dataclass

from pydantic import ValidationError

from sheet_rag.contracts.models import Answer, DraftAnswer, Reason, Status, ToolResult
from sheet_rag.harness.explanation_numbers import explanation_problems

SourceCheck = Callable[[str], bool]


@dataclass(frozen=True)
class AnswerChecks:
    """What the §13.1 rules check a draft against: the question asked and the stored sources."""

    question: str  # rule 2: the dates an explanation may state
    source_exists: SourceCheck  # rule 5


def failed(run_id: str, reason: Reason, detail: str, model: str | None = None) -> Answer:
    """A failed run, with what went wrong as the explanation."""
    return Answer(
        run_id=run_id, status=Status.FAILED, reason=reason, explanation=detail, model=model
    )


def unanswered(run_id: str, reason: Reason, model: str | None = None) -> Answer:
    """A run that ends without an answer, for a reason the code determined."""
    return Answer(run_id=run_id, status=Status.UNANSWERED, reason=reason, model=model)


def answer_for_unanswered_result(run_id: str, result: ToolResult, model: str | None) -> Answer:
    """The answer when the tool itself found no answer; the explainer is not called."""
    if result.finding != "unanswered" or result.reason is None:
        msg = f"expected an unanswered tool result with a reason, got {result.finding}"
        raise ValueError(msg)
    return unanswered(run_id, result.reason, model)


def answer_from_result(
    run_id: str,
    result: ToolResult,
    draft: DraftAnswer,
    *,
    model: str,
    checks: AnswerChecks,
) -> Answer:
    """The final answer for a `found` or `absent` result, after the §13.1 checks.

    Only a found exposure result carries a value and unit; a policy answer is its cited passages.
    """
    if result.finding == "unanswered":
        msg = "an unanswered tool result has no draft to validate"
        raise ValueError(msg)
    if result.tool == "search_policy" and not draft.supported:
        return unanswered(run_id, Reason.NO_SUPPORTING_PASSAGE, model)
    problem = _check(result, draft, checks)
    if problem is not None:
        return failed(run_id, Reason.VALIDATION_FAILED, problem, model)
    has_value = result.tool == "lookup_exposures" and result.finding == "found"
    try:
        return Answer(
            run_id=run_id,
            status=Status.ANSWERED if result.finding == "found" else Status.ABSENT,
            value=result.total_usd if has_value else None,
            unit="USD" if has_value else None,
            explanation=draft.explanation,
            citations=[evidence.citation for evidence in result.evidence],
            model=model,
        )
    except ValidationError as error:
        detail = f"answer contract: {error.errors()[0]['msg']}"
        return failed(run_id, Reason.VALIDATION_FAILED, detail, model)


def explanation_problem(result: ToolResult, draft: DraftAnswer, question: str) -> str | None:
    """Rules 2 and 3: every number and zero the explanation states that code did not compute.

    Only exposure explanations are checked; a policy explanation restates its passage, numbers
    included (KA-5's "1,000"). None when the explanation passes.
    """
    if result.tool != "lookup_exposures":
        return None
    amounts = [item.amount_usd for item in result.evidence if item.amount_usd is not None]
    problems = explanation_problems(
        draft.explanation, total=result.total_usd, amounts=amounts, question=question
    )
    return "; ".join(problems) or None


def _check(result: ToolResult, draft: DraftAnswer, checks: AnswerChecks) -> str | None:
    """The first broken rule, described, or None when the draft and result pass."""
    evidence_ids = [evidence.source_id for evidence in result.evidence]
    not_in_evidence = sorted(set(draft.cited_source_ids) - set(evidence_ids))
    if not_in_evidence:
        return f"rule 1: cited sources not in the evidence: {', '.join(not_in_evidence)}"
    if result.tool == "lookup_exposures" and result.finding == "found" and result.total_usd is None:
        return "a found exposure result has no total"
    numbers = explanation_problem(result, draft, checks.question)
    if numbers is not None:
        return numbers
    missing = [
        evidence.citation.source_id
        for evidence in result.evidence
        if not checks.source_exists(evidence.citation.source_id)
    ]
    if missing:
        return f"rule 5: cited sources not in the store: {', '.join(missing)}"
    return None
