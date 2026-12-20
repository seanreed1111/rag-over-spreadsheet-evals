"""The Mistral chat model (architecture §12.1, §12.2): the second `ChatModel`, after the scripted.

`MistralClient` posts each call to `{base_url}/chat/completions` on an `httpx.AsyncClient`, with
temperature 0 and the strict JSON schema of Decision 24, and returns the reply text with the
model id the API reported. It does not validate the reply: the run loop does that, and repairs.
`chat` takes any messages and reply format, so the eval's judge (Step 79) can send its own
prompt without the client knowing about judging. `embed` posts to `{base_url}/embeddings` for
lesson 8's vector search (`docs/mistral-findings.md` §6). All of them go through one retry loop:
failures are retried by `RetryPolicy`. Timeouts that outlast the retries raise
`ModelTimeoutError`; every other failure raises `ModelError`. No message it raises contains the
key or the request headers: an API error is described by its status, type and message only.

Tests pass an `httpx.MockTransport` and a `Pacing` that does not sleep, so no request leaves the
machine and no test waits.
"""

import asyncio
import json
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from http import HTTPStatus
from types import TracebackType
from typing import Annotated, Self

import httpx
from pydantic import Field, SecretStr, ValidationError

from sheet_rag.config import Settings
from sheet_rag.contracts.models import Frozen, Request, ToolResult
from sheet_rag.model.base import (
    CallKind,
    ModelError,
    ModelOutput,
    ModelTimeoutError,
    Repair,
    TokenUsage,
)
from sheet_rag.model.prompts import (
    ChatMessage,
    explainer_messages,
    response_format,
    router_messages,
)
from sheet_rag.model.retry import RetryPolicy, is_retryable_status


def _utc_now() -> datetime:
    return datetime.now(tz=UTC)


@dataclass(frozen=True)
class ClientConfig:
    """Which model to call, where, and how patiently."""

    model: str
    base_url: str
    request_timeout_s: float
    retry: RetryPolicy

    @classmethod
    def from_settings(cls, settings: Settings) -> Self:
        """The client's configuration from the project's settings."""
        return cls(
            model=settings.model,
            base_url=str(settings.mistral_base_url),
            request_timeout_s=settings.request_timeout_s,
            retry=RetryPolicy(max_retries=settings.max_retries),
        )


@dataclass(frozen=True)
class Pacing:
    """How the client waits between retries and reads the time: real by default."""

    sleep: Callable[[float], Awaitable[None]] = field(default=asyncio.sleep)
    clock: Callable[[], datetime] = field(default=_utc_now)


class Embeddings(Frozen):
    """The vectors for a list of texts, in input order, with the model id the API reported."""

    vectors: list[list[float]]
    model: str
    attempts: Annotated[int, Field(ge=1)] = 1
    usage: TokenUsage | None = None


class _FailedAttemptError(Exception):
    """One attempt that may be retried; `timed_out` marks a timeout."""

    def __init__(self, detail: str, *, timed_out: bool, retry_after: str | None = None) -> None:
        super().__init__(detail)
        self.timed_out = timed_out
        self.retry_after = retry_after


class MistralClient:
    """Route and explain with a Mistral chat model. Use it as an async context manager."""

    def __init__(
        self,
        api_key: SecretStr,
        config: ClientConfig,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
        pacing: Pacing | None = None,
    ) -> None:
        self.config = config
        self._pacing = pacing or Pacing()
        self._http = httpx.AsyncClient(
            base_url=config.base_url,
            headers={"Authorization": f"Bearer {api_key.get_secret_value()}"},
            timeout=config.request_timeout_s,
            transport=transport,
        )

    async def __aenter__(self) -> Self:
        """The client, ready to call."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Close the HTTP connection pool."""
        await self._http.aclose()

    async def route(self, request: Request, *, repair: Repair | None = None) -> ModelOutput:
        """Choose a tool for the request; the reply should be a `ToolCall` as JSON."""
        return await self.chat(router_messages(request, repair), response_format(CallKind.ROUTE))

    async def explain(
        self, request: Request, result: ToolResult, *, repair: Repair | None = None
    ) -> ModelOutput:
        """Explain the tool result; the reply should be a `DraftAnswer` as JSON."""
        messages = explainer_messages(request, result, repair)
        return await self.chat(messages, response_format(CallKind.EXPLAIN))

    async def embed(self, texts: Sequence[str], *, model: str) -> Embeddings:
        """Embed the texts in one call; the vectors come back in the order of `texts`."""
        if not texts:
            msg = "nothing to embed: the API refuses an empty input"
            raise ValueError(msg)
        body: dict[str, object] = {"model": model, "input": list(texts)}
        return await self._call("/embeddings", body, _embeddings_parser(len(texts)))

    async def chat(
        self, messages: Sequence[ChatMessage], reply_format: dict[str, object]
    ) -> ModelOutput:
        """One chat call at temperature 0, retried by the policy; raises when every attempt failed.

        The reply is returned as text, unvalidated: the caller parses it against the schema it
        asked for.
        """
        body: dict[str, object] = {
            "model": self.config.model,
            "temperature": 0,
            "messages": [message.model_dump() for message in messages],
            "response_format": reply_format,
        }
        return await self._call("/chat/completions", body, _model_output)

    async def _call[T: (ModelOutput, Embeddings)](
        self, path: str, body: dict[str, object], parse: Callable[[httpx.Response], T]
    ) -> T:
        """Post `body` to `path`, retried by the policy; raises when every attempt failed."""
        retry = self.config.retry
        outcome = await self._try(path, body, parse)
        for retry_number in range(retry.max_retries):
            if not isinstance(outcome, _FailedAttemptError):
                return outcome.model_copy(update={"attempts": retry_number + 1})
            now = self._pacing.clock()
            await self._pacing.sleep(retry.delay_s(retry_number, outcome.retry_after, now))
            outcome = await self._try(path, body, parse)
        if not isinstance(outcome, _FailedAttemptError):
            return outcome.model_copy(update={"attempts": retry.max_retries + 1})
        detail = f"{outcome} (after {retry.max_retries + 1} attempt(s))"
        raise ModelTimeoutError(detail) if outcome.timed_out else ModelError(detail)

    async def _try[T: (ModelOutput, Embeddings)](
        self, path: str, body: dict[str, object], parse: Callable[[httpx.Response], T]
    ) -> T | _FailedAttemptError:
        """One attempt: the parsed reply, or the failure if it is worth retrying."""
        try:
            return await self._attempt(path, body, parse)
        except _FailedAttemptError as error:
            return error

    async def _attempt[T: (ModelOutput, Embeddings)](
        self, path: str, body: dict[str, object], parse: Callable[[httpx.Response], T]
    ) -> T:
        """One HTTP call: the parsed reply, or `_FailedAttemptError` if worth retrying."""
        try:
            response = await self._http.post(path, json=body)
        except httpx.TimeoutException as error:
            detail = f"Mistral timed out: {type(error).__name__}"
            raise _FailedAttemptError(detail, timed_out=True) from None
        except httpx.TransportError as error:
            detail = f"could not reach Mistral: {type(error).__name__}"
            raise _FailedAttemptError(detail, timed_out=False) from None
        if response.status_code == HTTPStatus.OK:
            return parse(response)
        detail = _describe_error(response)
        if is_retryable_status(response.status_code):
            retry_after = response.headers.get("retry-after")
            raise _FailedAttemptError(detail, timed_out=False, retry_after=retry_after)
        raise ModelError(detail)


def _embeddings_parser(count: int) -> Callable[[httpx.Response], Embeddings]:
    """A parser for an embeddings reply that must hold exactly `count` vectors."""

    def parse(response: httpx.Response) -> Embeddings:
        data = _json_object(response)
        items, model = data.get("data"), data.get("model")
        if not isinstance(items, list) or not isinstance(model, str):
            msg = "Mistral embeddings reply has no data list or model id"
            raise ModelError(msg)
        by_index: dict[int, list[float]] = {}
        for item in items:
            index, vector = _embedding_item(item)
            by_index[index] = vector
        if sorted(by_index) != list(range(count)) or len(items) != count:
            msg = f"Mistral returned {len(items)} embeddings for {count} texts"
            raise ModelError(msg)
        vectors = [by_index[index] for index in range(count)]
        if len({len(vector) for vector in vectors}) != 1:
            msg = "Mistral returned embeddings of different lengths"
            raise ModelError(msg)
        return Embeddings(vectors=vectors, model=model, usage=_usage(data))

    return parse


def _embedding_item(item: object) -> tuple[int, list[float]]:
    """One `{index, embedding}` entry, checked for shape."""
    index = item.get("index") if isinstance(item, dict) else None
    vector = item.get("embedding") if isinstance(item, dict) else None
    numbers = (int, float)
    if (
        not isinstance(index, int)
        or not isinstance(vector, list)
        or not vector
        or not all(isinstance(x, numbers) and not isinstance(x, bool) for x in vector)
    ):
        msg = "Mistral embeddings reply has an entry without an index and a list of numbers"
        raise ModelError(msg)
    return index, [float(x) for x in vector]


def _model_output(response: httpx.Response) -> ModelOutput:
    """The reply text and model id from a 200 response, checked for shape."""
    data = _json_object(response)
    choices = data.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        msg = "Mistral reply has no choices"
        raise ModelError(msg)
    choice = choices[0]
    message = choice.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    model = data.get("model")
    if not isinstance(content, str) or not isinstance(model, str):
        msg = "Mistral reply has no message content or model id"
        raise ModelError(msg)
    if choice.get("finish_reason") == "error":
        msg = "Mistral ended the reply with an error"
        raise ModelError(msg)
    return ModelOutput(
        text=content, model=model, status_code=response.status_code, usage=_usage(data)
    )


def _usage(data: dict[str, object]) -> TokenUsage | None:
    """The reply's token counts, or None when the reply has none in the expected shape.

    Only the three counts are read; the API's other usage fields (cached and reasoning tokens,
    the service tier) are left out.
    """
    usage = data.get("usage")
    if not isinstance(usage, dict):
        return None
    counts = {name: usage.get(name) for name in TokenUsage.model_fields}
    try:
        return TokenUsage.model_validate(counts, strict=True)
    except ValidationError:
        return None


def _describe_error(response: httpx.Response) -> str:
    """An API error as status, type and message; never the request or its headers."""
    try:
        data = _json_object(response)
    except ModelError:
        return f"Mistral returned {response.status_code}"
    kind, message = data.get("type"), data.get("message")
    parts = [str(part) for part in (kind, message) if isinstance(part, str)]
    return f"Mistral returned {response.status_code}: {': '.join(parts)}".rstrip(": ")


def _json_object(response: httpx.Response) -> dict[str, object]:
    try:
        data = json.loads(response.text)
    except json.JSONDecodeError:
        msg = f"Mistral returned {response.status_code} with a body that is not JSON"
        raise ModelError(msg) from None
    if not isinstance(data, dict):
        msg = f"Mistral returned {response.status_code} with a body that is not a JSON object"
        raise ModelError(msg)
    return {str(key): value for key, value in data.items()}
