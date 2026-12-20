"""Answer one question (architecture §12.3).

The model routes the request, code runs the chosen tool, the model explains the result, and code
builds the answer. Every model output is validated; invalid output gets one re-ask with the
validation error, and so does an explanation that breaks §13.1 rule 2 or 3 (a number or zero
that code did not compute). The bounds of §12.2 apply to the whole run, and the call budget
counts every attempt, the client's retries included. Each model call is kept in the record with
its raw output, so the run can be replayed through a scripted model. A tool's own exceptions
(a database error, bad stored provenance) are not model failures and are raised.
"""

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Annotated, Final
from uuid import uuid4

import duckdb
from pydantic import Field, TypeAdapter, ValidationError

from sheet_rag.contracts.models import (
    Answer,
    DraftAnswer,
    Frozen,
    ModelCallRecord,
    NoToolCall,
    Reason,
    Request,
    RunRecord,
    ToolCall,
    ToolResult,
)
from sheet_rag.harness.validate_answer import (
    AnswerChecks,
    answer_for_unanswered_result,
    answer_from_result,
    explanation_problem,
    failed,
    unanswered,
)
from sheet_rag.model.base import (
    CallKind,
    ChatModel,
    ModelError,
    ModelOutput,
    ModelTimeoutError,
    Repair,
)
from sheet_rag.tools.policy_search import PolicyIndex
from sheet_rag.tools.registry import run_tool, source_exists

TOOL_CALL: TypeAdapter[ToolCall] = TypeAdapter(ToolCall)


class RunLimits(Frozen):
    """The bounds on one run (§12.2)."""

    max_model_calls: Annotated[int, Field(ge=1)] = 4  # counting repairs and retries
    max_repairs: Annotated[int, Field(ge=0)] = 1  # re-asks per model output
    run_timeout_s: Annotated[float, Field(gt=0)] = 60.0


class _InvalidOutputError(Exception):
    """Model output still invalid after the allowed repairs."""


class _RuleBrokenError(Exception):
    """An explanation that breaks a §13.1 rule; after the allowed repairs it fails validation."""


class _BudgetExceededError(Exception):
    """The run needed more model calls than allowed."""


async def run_question(
    request: Request,
    *,
    model: ChatModel,
    connection: duckdb.DuckDBPyConnection,
    policy_index: PolicyIndex,
    limits: RunLimits | None = None,
) -> RunRecord:
    """Route, run the tool, explain and validate; every outcome is a `RunRecord`.

    Exposure lookups read `connection`; policy searches go to `policy_index`, always passed
    explicitly, so a run never searches an empty index by accident.
    """
    run = _Run(request, model, _Sources(connection, policy_index), limits or RunLimits())
    started = time.perf_counter()
    answer = await run.answer()
    return RunRecord(
        answer=answer,
        tool_call=run.tool_call,
        tool_result=run.tool_result,
        model_calls=run.model_calls,
        calls=run.calls,
        schema_valid=run.schema_valid,
        latency_ms=(time.perf_counter() - started) * 1000,
    )


@dataclass(frozen=True)
class _Sources:
    """Where tools read from: DuckDB for exposures, the policy index for policies."""

    connection: duckdb.DuckDBPyConnection
    policy_index: PolicyIndex

    def exists(self, source_id: str) -> bool:
        """§13.1 rule 5: the cited source is stored in DuckDB or the policy index."""
        return source_exists(self.connection, source_id, policy_index=self.policy_index)


class _Run:
    """The state of one run: what was called, how often, and with which model."""

    def __init__(
        self,
        request: Request,
        model: ChatModel,
        sources: _Sources,
        limits: RunLimits,
    ) -> None:
        self.request = request
        self.model = model
        self.sources = sources
        self.limits = limits
        self.run_id = uuid4().hex
        self.model_id: str | None = None
        self.model_calls = 0
        self.calls: list[ModelCallRecord] = []
        self.schema_valid = True
        self.tool_call: ToolCall | None = None
        self.tool_result: ToolResult | None = None

    async def answer(self) -> Answer:
        """The run's answer; model and budget failures become `failed` answers."""
        try:
            async with asyncio.timeout(self.limits.run_timeout_s):
                return await self._steps()
        except TimeoutError:
            detail = f"run took longer than {self.limits.run_timeout_s} s"
            return failed(self.run_id, Reason.BUDGET_EXCEEDED, detail, self.model_id)
        except _FAILURES as error:
            return failed(self.run_id, _failure_reason(error), str(error), self.model_id)

    async def _steps(self) -> Answer:
        request = self.request
        call, _ = await self._ask(
            CallKind.ROUTE,
            lambda repair: self.model.route(request, repair=repair),
            TOOL_CALL.validate_json,
        )
        self.tool_call = call
        if isinstance(call, NoToolCall):
            return unanswered(self.run_id, Reason.NO_TOOL_APPLIES, self.model_id)
        result = await run_tool(
            self.sources.connection,
            call,
            request.user_id,
            policy_index=self.sources.policy_index,
        )
        self.tool_result = result
        if result.finding == "unanswered":
            return answer_for_unanswered_result(self.run_id, result, self.model_id)

        def checked_draft(text: str) -> DraftAnswer:
            draft = DraftAnswer.model_validate_json(text)
            problem = explanation_problem(result, draft, request.question)
            if problem is not None:
                raise _RuleBrokenError(problem)
            return draft

        draft, model_id = await self._ask(
            CallKind.EXPLAIN,
            lambda repair: self.model.explain(request, result, repair=repair),
            checked_draft,
        )
        checks = AnswerChecks(question=request.question, source_exists=self.sources.exists)
        return answer_from_result(self.run_id, result, draft, model=model_id, checks=checks)

    async def _ask[T](
        self,
        kind: CallKind,
        call: Callable[[Repair | None], Awaitable[ModelOutput]],
        parse: Callable[[str], T],
    ) -> tuple[T, str]:
        """Call the model and validate its output, re-asking with the error when allowed.

        Returns the parsed output and the id of the model that produced it. Output that is still
        rejected after the repairs raises `_InvalidOutputError` when it did not parse, or the
        `_RuleBrokenError` that rejected it when it parsed but broke a rule.
        """
        repair: Repair | None = None
        broken: _RuleBrokenError | None = None
        for _ in range(self.limits.max_repairs + 1):
            self._start_call()
            started = time.perf_counter()
            output = await call(repair)
            latency_ms = (time.perf_counter() - started) * 1000
            self.calls.append(_call_record(kind, output, latency_ms, repair=repair is not None))
            self.model_id = output.model
            self._add_retries(output.attempts - 1)
            try:
                return parse(output.text), output.model
            except ValidationError as error:
                repair = Repair(previous_output=output.text, error=str(error))
                broken = None
            except _RuleBrokenError as error:
                repair = Repair(previous_output=output.text, error=str(error))
                broken = error
        if broken is not None:
            raise broken
        self.schema_valid = False
        msg = f"model output invalid after {self.limits.max_repairs} repair(s)"
        raise _InvalidOutputError(msg)

    def _start_call(self) -> None:
        """Count one call, or stop the run if the budget is used up; a call that raises counts."""
        if self.model_calls >= self.limits.max_model_calls:
            msg = f"more than {self.limits.max_model_calls} model calls"
            raise _BudgetExceededError(msg)
        self.model_calls += 1

    def _add_retries(self, retries: int) -> None:
        """Count a call's retries, and stop the run if they took it over the budget."""
        self.model_calls += retries
        if self.model_calls > self.limits.max_model_calls:
            msg = f"{self.model_calls} model attempts, more than {self.limits.max_model_calls}"
            raise _BudgetExceededError(msg)


def _call_record(
    kind: CallKind, output: ModelOutput, latency_ms: float, *, repair: bool
) -> ModelCallRecord:
    """What the record keeps of one model call."""
    usage = output.usage
    return ModelCallRecord(
        kind=kind.value,
        model=output.model,
        attempts=output.attempts,
        latency_ms=latency_ms,
        status_code=output.status_code,
        prompt_tokens=usage.prompt_tokens if usage else None,
        completion_tokens=usage.completion_tokens if usage else None,
        total_tokens=usage.total_tokens if usage else None,
        repair=repair,
        raw_text=output.text,
    )


_FAILURE_REASONS: Final[tuple[tuple[type[Exception], Reason], ...]] = (
    (_BudgetExceededError, Reason.BUDGET_EXCEEDED),
    (_InvalidOutputError, Reason.INVALID_MODEL_OUTPUT),
    (_RuleBrokenError, Reason.VALIDATION_FAILED),
    (ModelTimeoutError, Reason.MODEL_TIMEOUT),  # before ModelError, its base class
    (ModelError, Reason.MODEL_ERROR),
)
_FAILURES: Final = tuple(kind for kind, _ in _FAILURE_REASONS)


def _failure_reason(error: Exception) -> Reason:
    """The reason a run that raised `error` failed with: the first matching entry."""
    return next(reason for kind, reason in _FAILURE_REASONS if isinstance(error, kind))
