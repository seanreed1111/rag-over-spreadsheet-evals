"""Tests for the Mistral client, against `httpx.MockTransport`: no request leaves the machine."""

import asyncio
import json
import os
from collections.abc import Callable
from datetime import UTC, datetime

import httpx
import pytest
from pydantic import SecretStr

from sheet_rag.config import Settings
from sheet_rag.contracts.models import Request, ToolResult
from sheet_rag.mistral_settings import require_mistral_key
from sheet_rag.model.base import (
    ChatModel,
    ModelError,
    ModelOutput,
    ModelTimeoutError,
    Repair,
    TokenUsage,
)
from sheet_rag.model.client import ClientConfig, Embeddings, MistralClient, Pacing
from sheet_rag.model.prompts import ChatMessage
from sheet_rag.model.retry import RetryPolicy

FAKE_KEY = "mstrlK4vQ9xT2bLmFAKEFAKEFAKEp7RzW3nYc8HdJ5"
REQUEST = Request(
    question="What was our total exposure to Acme Corp on 2026-12-31?", user_id="sean"
)
ROUTE_TEXT = (
    '{"tool": "lookup_exposures", "args": {"counterparty": "Acme Corp", "as_of": "2026-12-31"}}'
)
ABSENT = ToolResult(tool="lookup_exposures", finding="absent")
NOW = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)

Handler = Callable[[httpx.Request], httpx.Response]


def _reply(text: str = ROUTE_TEXT, *, model: str = "mistral-medium-3-5") -> httpx.Response:
    body = {
        "id": "cmpl-1",
        "model": model,
        "choices": [
            {"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": "stop"}
        ],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
    }
    return httpx.Response(200, json=body)


def _error(status: int, *, headers: dict[str, str] | None = None) -> httpx.Response:
    body = {"object": "error", "message": "nope", "type": "some_error", "code": "1"}
    return httpx.Response(status, json=body, headers=headers)


class _Recorder:
    """Plays back responses (or raises) in order, and records every request and sleep."""

    def __init__(self, *outcomes: httpx.Response | type[httpx.TransportError]) -> None:
        self.outcomes = list(outcomes)
        self.requests: list[httpx.Request] = []
        self.sleeps: list[float] = []

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, httpx.Response):
            return outcome
        msg = "simulated"
        raise outcome(msg, request=request)

    async def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)

    def client(self, max_retries: int = 2) -> MistralClient:
        config = ClientConfig(
            model="mistral-medium-3-5",
            base_url="https://api.mistral.ai/v1",
            request_timeout_s=20.0,
            retry=RetryPolicy(max_retries=max_retries, random_fraction=lambda: 1.0),
        )
        return MistralClient(
            SecretStr(FAKE_KEY),
            config,
            transport=httpx.MockTransport(self.handle),
            pacing=Pacing(sleep=self.sleep, clock=lambda: NOW),
        )


def _route(recorder: _Recorder, max_retries: int = 2) -> ModelOutput:
    async def call() -> ModelOutput:
        async with recorder.client(max_retries) as client:
            return await client.route(REQUEST)

    return asyncio.run(call())


def _route_error(recorder: _Recorder, kind: type[ModelError] = ModelError) -> str:
    with pytest.raises(kind) as exc_info:
        _route(recorder)
    message = str(exc_info.value)
    assert FAKE_KEY not in message
    assert "Bearer" not in message
    return message


def test_a_routed_reply_carries_the_text_and_the_returned_model_id() -> None:
    recorder = _Recorder(_reply(model="mistral-medium-2604"))
    output = _route(recorder)
    assert (output.text, output.model) == (ROUTE_TEXT, "mistral-medium-2604")


def test_a_reply_reports_one_attempt_its_status_and_its_usage() -> None:
    output = _route(_Recorder(_reply()))
    assert output.attempts == 1
    assert output.status_code == 200
    assert output.usage == TokenUsage(prompt_tokens=10, completion_tokens=5, total_tokens=15)


def test_a_reply_after_retries_reports_every_attempt() -> None:
    recorder = _Recorder(_error(429, headers={"Retry-After": "1"}), _error(503), _reply())
    output = _route(recorder)
    assert output.attempts == 3
    assert output.status_code == 200


@pytest.mark.parametrize(
    "usage",
    [
        None,
        "lots",
        {"prompt_tokens": 10},
        {"prompt_tokens": "10", "completion_tokens": 5, "total_tokens": 15},
    ],
    ids=["absent", "not-an-object", "partial", "string-count"],
)
def test_a_reply_without_usable_usage_gives_none(usage: object) -> None:
    body = {"model": "m", "choices": [{"message": {"content": "x"}, "finish_reason": "stop"}]}
    if usage is not None:
        body["usage"] = usage
    assert _route(_Recorder(httpx.Response(200, json=body))).usage is None


def test_the_api_s_extra_usage_fields_are_left_out() -> None:
    reply = _reply()
    data = json.loads(reply.content)
    data["usage"]["prompt_tokens_details"] = {"cached_tokens": 0}
    output = _route(_Recorder(httpx.Response(200, json=data)))
    assert output.usage == TokenUsage(prompt_tokens=10, completion_tokens=5, total_tokens=15)


def test_a_scripted_output_keeps_the_defaults() -> None:
    output = ModelOutput(text="{}", model="scripted")
    assert (output.attempts, output.status_code, output.usage) == (1, None, None)


def test_the_request_body_and_headers() -> None:
    recorder = _Recorder(_reply())
    _route(recorder)
    (sent,) = recorder.requests
    assert sent.method == "POST"
    assert str(sent.url) == "https://api.mistral.ai/v1/chat/completions"
    assert sent.headers["authorization"] == f"Bearer {FAKE_KEY}"
    body = json.loads(sent.content)
    assert body["model"] == "mistral-medium-3-5"
    assert body["temperature"] == 0
    assert body["response_format"]["json_schema"]["name"] == "tool_call"
    assert body["response_format"]["json_schema"]["strict"] is True
    assert [m["role"] for m in body["messages"]] == ["system", "user"]


def test_an_explained_reply_asks_for_a_draft_and_carries_a_repair() -> None:
    recorder = _Recorder(_reply('{"explanation": "x", "supported": true}'))
    repair = Repair(previous_output="{}", error="field required")

    async def call() -> ModelOutput:
        async with recorder.client() as client:
            return await client.explain(REQUEST, ABSENT, repair=repair)

    output = asyncio.run(call())
    assert output.text == '{"explanation": "x", "supported": true}'
    body = json.loads(recorder.requests[0].content)
    assert body["response_format"]["json_schema"]["name"] == "draft"
    assert [m["role"] for m in body["messages"]] == ["system", "user", "assistant", "user"]


def test_chat_sends_the_caller_s_messages_and_reply_format_as_given() -> None:
    recorder = _Recorder(_reply('{"verdict": "pass"}'))
    messages = [ChatMessage(role="system", content="rubric"), ChatMessage(role="user", content="q")]
    reply_format: dict[str, object] = {"type": "json_schema", "json_schema": {"name": "verdict"}}

    async def call() -> ModelOutput:
        async with recorder.client() as client:
            return await client.chat(messages, reply_format)

    output = asyncio.run(call())
    assert output.text == '{"verdict": "pass"}'
    body = json.loads(recorder.requests[0].content)
    assert body["response_format"] == reply_format
    assert body["messages"] == [message.model_dump() for message in messages]
    assert body["temperature"] == 0


def test_a_429_is_retried_after_the_retry_after_delay() -> None:
    recorder = _Recorder(_error(429, headers={"Retry-After": "3"}), _reply())
    assert _route(recorder).text == ROUTE_TEXT
    assert len(recorder.requests) == 2
    assert recorder.sleeps == [3.0]


def test_a_5xx_is_retried_with_backoff_then_succeeds() -> None:
    recorder = _Recorder(_error(503), _error(500), _reply())
    assert _route(recorder).text == ROUTE_TEXT
    assert recorder.sleeps == [0.5, 1.0]


def test_a_400_is_not_retried() -> None:
    recorder = _Recorder(_error(400), _reply())
    message = _route_error(recorder)
    assert message == "Mistral returned 400: some_error: nope"
    assert len(recorder.requests) == 1
    assert recorder.sleeps == []


def test_repeated_timeouts_end_in_model_timeout() -> None:
    recorder = _Recorder(httpx.ReadTimeout, httpx.ReadTimeout, httpx.ConnectTimeout)
    message = _route_error(recorder, ModelTimeoutError)
    assert message == "Mistral timed out: ConnectTimeout (after 3 attempt(s))"
    assert len(recorder.sleeps) == 2


def test_a_connection_error_is_retried_then_fails_as_a_model_error() -> None:
    recorder = _Recorder(httpx.ConnectError, httpx.ConnectError, httpx.ConnectError)
    message = _route_error(recorder)
    assert message == "could not reach Mistral: ConnectError (after 3 attempt(s))"


def test_a_timeout_then_a_5xx_fails_by_the_last_failure() -> None:
    recorder = _Recorder(httpx.ReadTimeout, _error(502), _error(502))
    with pytest.raises(ModelError) as exc_info:
        _route(recorder)
    assert type(exc_info.value) is ModelError
    assert str(exc_info.value).startswith("Mistral returned 502")


def test_no_retries_means_one_attempt() -> None:
    recorder = _Recorder(_error(503))
    with pytest.raises(ModelError, match="after 1 attempt"):
        _route(recorder, max_retries=0)


@pytest.mark.parametrize(
    ("response", "message"),
    [
        (httpx.Response(200, text="not json"), "not JSON"),
        (httpx.Response(200, json=[1, 2]), "not a JSON object"),
        (httpx.Response(200, json={"model": "m", "choices": []}), "no choices"),
        (httpx.Response(200, json={"choices": [{"message": {"content": "x"}}]}), "model id"),
        (
            httpx.Response(
                200,
                json={
                    "model": "m",
                    "choices": [{"message": {"content": "x"}, "finish_reason": "error"}],
                },
            ),
            "ended the reply with an error",
        ),
        (httpx.Response(401, text="<html>"), "Mistral returned 401"),
    ],
    ids=["not-json", "not-object", "no-choices", "no-model", "finish-error", "html-error"],
)
def test_a_malformed_reply_is_a_model_error(response: httpx.Response, message: str) -> None:
    assert message in _route_error(_Recorder(response))


def test_the_client_is_a_chat_model() -> None:
    async def build() -> None:
        async with _Recorder().client() as client:
            model: ChatModel = client
            assert isinstance(model, MistralClient)

    asyncio.run(build())


def test_the_config_comes_from_the_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SHEET_RAG_MAX_RETRIES", "5")
    monkeypatch.setenv("SHEET_RAG_MODEL", "mistral-large-latest")
    config = ClientConfig.from_settings(Settings())
    assert config.model == "mistral-large-latest"
    assert config.base_url == "https://api.mistral.ai/v1"
    assert config.request_timeout_s == 20.0
    assert config.retry.max_retries == 5


# --------------------------------------------------------------------------- embeddings ----

EMBED_MODEL = "mistral-embed"


def _embed_reply(vectors: list[list[float]], *, order: list[int] | None = None) -> httpx.Response:
    indexes = order if order is not None else list(range(len(vectors)))
    data = [{"object": "embedding", "index": i, "embedding": vectors[i]} for i in indexes]
    usage = {"prompt_tokens": 7, "completion_tokens": 0, "total_tokens": 7}
    body = {"id": "e-1", "object": "list", "model": EMBED_MODEL, "data": data, "usage": usage}
    return httpx.Response(200, json=body)


def _embed(recorder: _Recorder, texts: list[str]) -> Embeddings:
    async def call() -> Embeddings:
        async with recorder.client() as client:
            return await client.embed(texts, model=EMBED_MODEL)

    return asyncio.run(call())


def test_an_embedding_request_names_the_model_and_the_texts() -> None:
    recorder = _Recorder(_embed_reply([[1.0, 0.0], [0.0, 1.0]]))
    result = _embed(recorder, ["first", "second"])
    (sent,) = recorder.requests
    assert str(sent.url) == "https://api.mistral.ai/v1/embeddings"
    assert sent.headers["authorization"] == f"Bearer {FAKE_KEY}"
    assert json.loads(sent.content) == {"model": EMBED_MODEL, "input": ["first", "second"]}
    assert result == Embeddings(
        vectors=[[1.0, 0.0], [0.0, 1.0]],
        model=EMBED_MODEL,
        usage=TokenUsage(prompt_tokens=7, completion_tokens=0, total_tokens=7),
    )


def test_vectors_come_back_in_input_order_whatever_the_reply_order() -> None:
    recorder = _Recorder(_embed_reply([[1.0], [2.0], [3.0]], order=[2, 0, 1]))
    assert _embed(recorder, ["a", "b", "c"]).vectors == [[1.0], [2.0], [3.0]]


@pytest.mark.parametrize(
    ("response", "message"),
    [
        (_embed_reply([[1.0]]), "returned 1 embeddings for 2 texts"),
        (_embed_reply([[1.0], [2.0]], order=[0, 0]), "returned 2 embeddings for 2 texts"),
        (_embed_reply([[1.0], [2.0, 3.0]]), "embeddings of different lengths"),
        (_embed_reply([[1.0], []]), "without an index and a list of numbers"),
        (_embed_reply([[1.0], [True]]), "without an index and a list of numbers"),
        (httpx.Response(200, json={"data": []}), "no data list or model id"),
    ],
)
def test_a_malformed_embeddings_reply_is_a_model_error(
    response: httpx.Response, message: str
) -> None:
    with pytest.raises(ModelError, match=message):
        _embed(_Recorder(response), ["a", "b"])


def test_an_embedding_call_is_retried_like_a_chat_call() -> None:
    recorder = _Recorder(_error(429, headers={"Retry-After": "2"}), _embed_reply([[1.0]]))
    result = _embed(recorder, ["a"])
    assert result.attempts == 2
    assert recorder.sleeps == [2.0]


def test_a_400_embedding_call_is_not_retried() -> None:
    recorder = _Recorder(_error(400), _embed_reply([[1.0]]))
    with pytest.raises(ModelError, match="Mistral returned 400"):
        _embed(recorder, ["a"])
    assert len(recorder.requests) == 1


def test_an_empty_input_is_refused_before_any_request() -> None:
    recorder = _Recorder()
    with pytest.raises(ValueError, match="nothing to embed"):
        _embed(recorder, [])
    assert recorder.requests == []


@pytest.mark.live
@pytest.mark.skipif(
    "MISTRAL_API_KEY" not in os.environ,
    reason="live: run through ~/.local/bin/with-mistral to call Mistral",
)
def test_live_mistral_embed_returns_one_unit_vector() -> None:
    async def call() -> Embeddings:
        config = ClientConfig.from_settings(Settings())
        async with MistralClient(require_mistral_key(), config) as client:
            return await client.embed(["Amounts are stored in thousands."], model=EMBED_MODEL)

    result = asyncio.run(call())
    (vector,) = result.vectors
    assert result.model == EMBED_MODEL
    assert len(vector) == 1024
    assert abs(sum(x * x for x in vector) - 1.0) < 1e-3
