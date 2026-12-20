"""Traces of runs, and the redaction filter for logs (architecture §19).

A trace is one JSON line per run in `artifacts/traces/<date>.jsonl`. It records what happened
and how long it took, never what anything said: the `Trace` model has no field for the API key,
request headers, document or cell text, policy text or the explanation, so none can leak into it.
The question is kept only as a hash and a length. Raw model outputs, which can quote documents,
are written only on request (`--record`), to a separate file.
"""

import hashlib
import json
import logging
import re
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path
from typing import Annotated, Final, Literal, override

from pydantic import Field, TypeAdapter

from sheet_rag.contracts.models import (
    Frozen,
    ModelCallRecord,
    NoToolCall,
    Reason,
    Request,
    RunRecord,
    Status,
    ToolCall,
    ToolName,
)

REDACTED: Final = "[REDACTED]"
BEARER: Final = re.compile(r"Bearer\s+\S+", re.IGNORECASE)
TOOL_ARGS: Final[TypeAdapter[dict[str, str]]] = TypeAdapter(dict[str, str])


class TraceCall(Frozen):
    """One model call as the trace keeps it: measurements only, no text."""

    kind: Literal["route", "explain"]
    model: str
    attempts: Annotated[int, Field(ge=1)]
    latency_ms: Annotated[float, Field(ge=0)]
    status_code: int | None
    prompt_tokens: int | None
    completion_tokens: int | None
    total_tokens: int | None
    repair: bool


class Trace(Frozen):
    """The trace of one run: exactly the fields §19 lists."""

    run_id: str
    at: datetime
    user_id: str
    question_sha256: str
    question_length: Annotated[int, Field(ge=0)]
    tool: ToolName | None  # None: the run never got a valid routing decision
    tool_args: dict[str, str] | None
    finding: Literal["found", "absent", "unanswered"] | None
    tool_reason: Reason | None
    evidence_ids: list[str]
    sql: str | None
    sql_param_names: list[str]
    model: str | None
    calls: list[TraceCall]
    model_calls: Annotated[int, Field(ge=0)]  # every attempt, retries included
    retries: Annotated[int, Field(ge=0)]
    repairs: Annotated[int, Field(ge=0)]
    schema_valid: bool
    status: Status
    reason: Reason | None
    latency_ms: Annotated[float, Field(ge=0)]


def trace_for(record: RunRecord, request: Request, *, at: datetime) -> Trace:
    """The trace of the run that produced `record` for `request`, timestamped `at`."""
    call, result = record.tool_call, record.tool_result
    return Trace(
        run_id=record.answer.run_id,
        at=at,
        user_id=request.user_id,
        question_sha256=hashlib.sha256(request.question.encode()).hexdigest(),
        question_length=len(request.question),
        tool=call.tool if call else None,
        tool_args=_tool_args(call),
        finding=result.finding if result else None,
        tool_reason=result.reason if result else None,
        evidence_ids=[evidence.source_id for evidence in result.evidence] if result else [],
        sql=result.sql if result else None,
        sql_param_names=sorted(result.sql_params) if result else [],
        model=record.answer.model,
        calls=[_trace_call(model_call) for model_call in record.calls],
        model_calls=record.model_calls,
        retries=sum(model_call.attempts - 1 for model_call in record.calls),
        repairs=sum(model_call.repair for model_call in record.calls),
        schema_valid=record.schema_valid,
        status=record.answer.status,
        reason=record.answer.reason,
        latency_ms=record.latency_ms,
    )


def _tool_args(call: ToolCall | None) -> dict[str, str] | None:
    """The validated arguments the model chose, or None when no tool was chosen."""
    if call is None or isinstance(call, NoToolCall):
        return None
    return TOOL_ARGS.validate_python(call.args.model_dump(mode="json"))


def _trace_call(call: ModelCallRecord) -> TraceCall:
    return TraceCall.model_validate(call.model_dump(exclude={"raw_text"}))


def write_trace(trace: Trace, traces_dir: Path) -> Path:
    """Append `trace` as one line to the day's file in `traces_dir`; returns the file."""
    traces_dir.mkdir(parents=True, exist_ok=True)
    path = traces_dir / f"{trace.at.date().isoformat()}.jsonl"
    with path.open("a", encoding="utf-8") as file:
        file.write(trace.model_dump_json() + "\n")
    return path


def write_raw_outputs(record: RunRecord, traces_dir: Path) -> Path:
    """Write the run's raw model outputs for replay (`--record` only); returns the file.

    The outputs are written in call order, so `ScriptedModel([o["raw_text"] for o in ...])`
    replays the run.
    """
    traces_dir.mkdir(parents=True, exist_ok=True)
    path = traces_dir / f"{record.answer.run_id}.raw.json"
    outputs = [call.model_dump(include={"kind", "repair", "raw_text"}) for call in record.calls]
    path.write_text(json.dumps(outputs, indent=2) + "\n", encoding="utf-8")
    return path


def redact(text: str, secrets: Iterable[str]) -> str:
    """`text` with every secret value and every `Bearer ...` token replaced by `[REDACTED]`."""
    for secret in secrets:
        if secret:
            text = text.replace(secret, REDACTED)
    return BEARER.sub(REDACTED, text)


class RedactionFilter(logging.Filter):
    """A logging filter that redacts secrets from each record's message before it is emitted."""

    def __init__(self, secrets: Iterable[str]) -> None:
        """Redact each of `secrets` (empty strings are ignored) and every bearer token."""
        super().__init__()
        self._secrets = tuple(secrets)

    @override
    def filter(self, record: logging.LogRecord) -> bool:
        """Replace the record's message with its redacted text; never drops a record."""
        record.msg = redact(record.getMessage(), self._secrets)
        record.args = None
        return True
