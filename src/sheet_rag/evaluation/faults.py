"""Faults injected into a live model, so cases like KA-6 can run against the real API.

The scripted eval puts a case's fault in its script (`evaluation/scripts.py`). A live run has no
script, and a real timeout cannot be ordered up, so the fault is a wrapper instead: the route
call goes to the real model, and the explain call fails as the fault says without calling the
API (Decision 19: KA-6 routes like KA-1, the tool runs, and the explainer call times out).
"""

from sheet_rag.contracts.models import Fault, Request, ToolResult
from sheet_rag.model.base import ChatModel, ModelOutput, ModelTimeoutError, Repair


class TimeoutOnExplain:
    """A `ChatModel` that routes with the wrapped model and times out on every explain call."""

    def __init__(self, model: ChatModel, detail: str) -> None:
        """Wrap `model`; `detail` is the injected timeout's message."""
        self._model = model
        self._detail = detail

    async def route(self, request: Request, *, repair: Repair | None = None) -> ModelOutput:
        """The wrapped model's routing decision."""
        return await self._model.route(request, repair=repair)

    async def explain(
        self, request: Request, result: ToolResult, *, repair: Repair | None = None
    ) -> ModelOutput:
        """Raise the injected timeout; the wrapped model is not called."""
        del request, result, repair
        raise ModelTimeoutError(self._detail)


def with_fault(model: ChatModel, fault: Fault | None, *, case_id: str) -> ChatModel:
    """`model` with `fault` injected, or `model` itself when there is no fault."""
    if fault is None:
        return model
    return TimeoutOnExplain(model, f"{case_id}: injected {fault}")
