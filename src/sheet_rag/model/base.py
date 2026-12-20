"""What the harness may ask of a model (architecture §12.1).

A model does two things: route a request to a tool, and explain a tool result. Each call returns
the raw text the model produced, with the exact model id, and the harness validates that text
itself. Prompts stay behind this interface: each implementation builds its own. The interface is
async because the Mistral client is built on `httpx.AsyncClient`.
"""

from enum import StrEnum
from typing import Annotated, Protocol

from pydantic import Field

from sheet_rag.contracts.models import Frozen, Request, ToolResult


class TokenUsage(Frozen):
    """The tokens one reply used, as the API reported them."""

    prompt_tokens: Annotated[int, Field(ge=0)]
    completion_tokens: Annotated[int, Field(ge=0)]
    total_tokens: Annotated[int, Field(ge=0)]


class ModelOutput(Frozen):
    """One model reply: the raw text, unvalidated, and the exact model id that produced it.

    The rest is what only the model's client knows about the call, for the trace and the run's
    budget: how many attempts it took, the reply's HTTP status, and the tokens used. A scripted
    model keeps the defaults.
    """

    text: str
    model: str
    attempts: Annotated[int, Field(ge=1)] = 1
    status_code: int | None = None
    usage: TokenUsage | None = None


class Repair(Frozen):
    """A re-ask after invalid output: what the model said and why it was rejected (§12.2)."""

    previous_output: str
    error: str


class CallKind(StrEnum):
    """Which of the two model calls was made."""

    ROUTE = "route"
    EXPLAIN = "explain"


class ModelError(Exception):
    """A model call failed after any retries; the run fails with `model_error`."""


class ModelTimeoutError(ModelError):
    """A model call kept timing out; the run fails with `model_timeout`."""


class ChatModel(Protocol):
    """A model the harness can route and explain with."""

    async def route(self, request: Request, *, repair: Repair | None = None) -> ModelOutput:
        """Choose a tool for the request; the text should be a `ToolCall` as JSON."""
        ...

    async def explain(
        self, request: Request, result: ToolResult, *, repair: Repair | None = None
    ) -> ModelOutput:
        """Explain the tool result; the text should be a `DraftAnswer` as JSON."""
        ...
