"""Build the final answer from a tool result and the explainer's draft (§12.3, §13.1).

Status, value, unit and citations always come from the tool result. The draft supplies only the
explanation, the ids of the sources it relied on and, for policy answers, whether the passage
answers the question. Lesson 3 applies rules 1, 4 and 5 of §13.1; the number and zero checks
(rules 2 and 3) arrive with lesson 4. A failed check gives a `failed` answer with
`validation_failed` that names the check, never a quietly corrected answer.
"""

from collections.abc import Callable

from pydantic import ValidationError

from sheet_rag.contracts.models import Answer, DraftAnswer, Reason, Status, ToolResult

SourceCheck = Callable[[str], bool]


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
    source_exists: SourceCheck,
) -> Answer:
    """The final answer for a `found` or `absent` result, after the §13.1 checks.

    Only a found exposure result carries a value and unit; a policy answer is its cited passages.
    """
    if result.finding == "unanswered":
        msg = "an unanswered tool result has no draft to validate"
        raise ValueError(msg)
    if result.tool == "search_policy" and not draft.supported:
        return unanswered(run_id, Reason.NO_SUPPORTING_PASSAGE, model)
    problem = _check(result, draft, source_exists)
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


def _check(result: ToolResult, draft: DraftAnswer, source_exists: SourceCheck) -> str | None:
    """The first broken rule, described, or None when the draft and result pass."""
    evidence_ids = [evidence.source_id for evidence in result.evidence]
    not_in_evidence = sorted(set(draft.cited_source_ids) - set(evidence_ids))
    if not_in_evidence:
        return f"rule 1: cited sources not in the evidence: {', '.join(not_in_evidence)}"
    if result.tool == "lookup_exposures" and result.finding == "found" and result.total_usd is None:
        return "a found exposure result has no total"
    missing = [
        evidence.citation.source_id
        for evidence in result.evidence
        if not source_exists(evidence.citation.source_id)
    ]
    if missing:
        return f"rule 5: cited sources not in the store: {', '.join(missing)}"
    return None
