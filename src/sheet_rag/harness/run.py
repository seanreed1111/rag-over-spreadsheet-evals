"""Answer one question (architecture §12.3).

Lesson 1 stub: there are no loaders, tools or model yet, so every run fails visibly. The stub
exists so the eval loop, scoring and report can be built and checked end to end first. Lesson 3
replaces it with the real run loop.
"""

from uuid import uuid4

from sheet_rag.contracts.models import Answer, Reason, Request, RunRecord, Status

STUB_EXPLANATION = "The harness is not implemented yet (lesson 1 stub)."


def run_question(request: Request) -> RunRecord:
    """Return a `failed` answer for any request; nothing is routed or retrieved."""
    del request  # the stub answers every request the same way
    answer = Answer(
        run_id=uuid4().hex,
        status=Status.FAILED,
        reason=Reason.MODEL_ERROR,
        explanation=STUB_EXPLANATION,
    )
    return RunRecord(answer=answer)
