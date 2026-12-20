"""A model that plays back a script, for tests, evals and replay (architecture §12.1).

Each call takes the next step of the script: a raw output to return, or a fault to raise. Every
call is recorded with its inputs, so a test can check what the harness asked. A call past the end
of the script raises `ScriptExhaustedError`, a `ModelError`, so a run with too short a script
fails the way a broken model would and says why.
"""

from collections.abc import Sequence
from typing import Literal

from sheet_rag.contracts.models import Frozen, Request, ToolResult
from sheet_rag.model.base import (
    CallKind,
    ModelError,
    ModelOutput,
    ModelTimeoutError,
    Repair,
)

SCRIPTED_MODEL_ID = "scripted"


class ScriptedFault(Frozen):
    """A script step that raises instead of returning output."""

    fault: Literal["timeout", "error"]
    detail: str = "scripted fault"


ScriptStep = str | ScriptedFault


class ModelCall(Frozen):
    """One call the harness made, with everything it passed."""

    kind: CallKind
    request: Request
    result: ToolResult | None = None
    repair: Repair | None = None


class ScriptExhaustedError(ModelError):
    """The harness made more model calls than the script has steps."""


class ScriptedModel:
    """Returns scripted outputs in order, raising scripted faults, and records every call."""

    def __init__(self, script: Sequence[ScriptStep], model: str = SCRIPTED_MODEL_ID) -> None:
        """Play back `script`, reporting `model` as the model id."""
        self._script = list(script)
        self._model = model
        self._calls: list[ModelCall] = []

    @property
    def calls(self) -> tuple[ModelCall, ...]:
        """Every call made so far, in order."""
        return tuple(self._calls)

    async def route(self, request: Request, *, repair: Repair | None = None) -> ModelOutput:
        """Record a route call and play the next step."""
        return self._play(ModelCall(kind=CallKind.ROUTE, request=request, repair=repair))

    async def explain(
        self, request: Request, result: ToolResult, *, repair: Repair | None = None
    ) -> ModelOutput:
        """Record an explain call and play the next step."""
        call = ModelCall(kind=CallKind.EXPLAIN, request=request, result=result, repair=repair)
        return self._play(call)

    def _play(self, call: ModelCall) -> ModelOutput:
        self._calls.append(call)
        position = len(self._calls)
        if position > len(self._script):
            msg = (
                f"script exhausted: call {position} ({call.kind}) but the script has "
                f"{len(self._script)} step(s)"
            )
            raise ScriptExhaustedError(msg)
        step = self._script[position - 1]
        if isinstance(step, ScriptedFault):
            if step.fault == "timeout":
                raise ModelTimeoutError(step.detail)
            raise ModelError(step.detail)
        return ModelOutput(text=step, model=self._model)
