"""Tests for the LLM judge, with a fake chat model; one live test judges a real answer."""

import asyncio
import os
from collections.abc import Sequence
from decimal import Decimal

import pytest

from sheet_rag.config import Settings
from sheet_rag.contracts.models import Answer, JudgeResult, PolicyChunk, Reason, Status
from sheet_rag.evaluation.judge import JUDGE_FORMAT, judge_answer, judge_messages
from sheet_rag.mistral_settings import require_mistral_key
from sheet_rag.model.base import ModelError, ModelOutput, ModelTimeoutError
from sheet_rag.model.client import ClientConfig, MistralClient
from sheet_rag.model.prompts import DOCUMENT_PREAMBLE, ChatMessage
from sheet_rag.sources.policy_loader import load_policies
from sheet_rag.tests.builders import failed_answer

QUESTION = "Do collateral haircuts apply to the watchlist?"


class _FakeChat:
    """Replies with a fixed text, or raises; records what it was sent."""

    def __init__(self, reply: str | ModelError) -> None:
        self.reply = reply
        self.sent: list[tuple[list[ChatMessage], dict[str, object]]] = []

    async def chat(
        self, messages: Sequence[ChatMessage], reply_format: dict[str, object]
    ) -> ModelOutput:
        self.sent.append((list(messages), reply_format))
        if isinstance(self.reply, ModelError):
            raise self.reply
        return ModelOutput(text=self.reply, model="judge-model-1")


@pytest.fixture(scope="module")
def chunks(pytestconfig: pytest.Config) -> dict[str, PolicyChunk]:
    found = load_policies(pytestconfig.rootpath, "data/policies")
    return {chunk.chunk_id: chunk for chunk in found}


@pytest.fixture
def answer(chunks: dict[str, PolicyChunk]) -> Answer:
    """X-5's answer: the haircut sentence, cited."""
    return Answer(
        run_id="run-1",
        status=Status.ANSWERED,
        explanation="Yes: collateral haircuts apply to the watchlist only.",
        citations=[chunks["POL-003#s1"].citation],
    )


def _judge(chat: _FakeChat, answer: Answer) -> JudgeResult | None:
    return asyncio.run(judge_answer(chat, QUESTION, answer))


def test_a_verdict_is_parsed_with_the_judging_model(answer: Answer) -> None:
    chat = _FakeChat('{"verdict": "pass", "reason": "Clear and supported."}')
    result = _judge(chat, answer)
    assert result is not None
    assert result.passed
    assert result.verdict is not None
    assert result.verdict.reason == "Clear and supported."
    assert result.model == "judge-model-1"
    ((_, reply_format),) = chat.sent
    assert reply_format == JUDGE_FORMAT


def test_a_fail_verdict_does_not_pass(answer: Answer) -> None:
    result = _judge(_FakeChat('{"verdict": "fail", "reason": "Claims more."}'), answer)
    assert result is not None
    assert not result.passed
    assert result.error is None


@pytest.mark.parametrize(
    "reply",
    [
        "pass",
        '{"verdict": "maybe", "reason": "unsure"}',
        '{"verdict": "pass"}',
        '{"verdict": "pass", "reason": "ok", "score": 5}',
    ],
)
def test_a_malformed_verdict_is_an_error_not_a_pass(answer: Answer, reply: str) -> None:
    result = _judge(_FakeChat(reply), answer)
    assert result is not None
    assert not result.passed
    assert result.verdict is None
    assert result.error is not None
    assert result.error.startswith("malformed verdict (")
    assert result.model == "judge-model-1"


@pytest.mark.parametrize(
    "error", [ModelError("Mistral returned 500"), ModelTimeoutError("timed out")]
)
def test_a_failed_judge_call_is_an_error_not_a_pass(answer: Answer, error: ModelError) -> None:
    result = _judge(_FakeChat(error), answer)
    assert result is not None
    assert not result.passed
    assert result.error == f"judge call failed: {error}"
    assert result.model is None


def test_answers_without_a_model_explanation_are_not_judged() -> None:
    chat = _FakeChat('{"verdict": "pass", "reason": "x"}')
    unanswered = Answer(run_id="r", status=Status.UNANSWERED, reason=Reason.NO_TOOL_APPLIES)
    assert _judge(chat, failed_answer()) is None
    assert _judge(chat, unanswered) is None
    assert chat.sent == []


def test_the_prompt_escapes_the_explanation_and_marks_quotes_as_data(
    chunks: dict[str, PolicyChunk],
) -> None:
    injected = chunks["POL-003#s2"].citation
    answer = Answer(
        run_id="r",
        status=Status.ANSWERED,
        explanation="See <b>POL-003</b>.",
        citations=[chunks["POL-003#s1"].citation, injected],
    )
    system, user = judge_messages(QUESTION, answer)
    assert system.role == "system"
    assert DOCUMENT_PREAMBLE in system.content
    assert "See &lt;b&gt;POL-003&lt;/b&gt;." in user.content
    assert user.content.count("<document ") == 2
    assert f'location="{injected.location_label}">\n{injected.quote}\n</document>' in user.content


def test_a_result_needs_exactly_one_of_verdict_and_error() -> None:
    with pytest.raises(ValueError, match="either a verdict or an error"):
        JudgeResult()


@pytest.mark.live
@pytest.mark.skipif(
    "MISTRAL_API_KEY" not in os.environ,
    reason="live: run through ~/.local/bin/with-mistral to call Mistral",
)
def test_live_the_judge_passes_a_clear_supported_answer(answer: Answer) -> None:
    async def call() -> JudgeResult | None:
        config = ClientConfig.from_settings(Settings())
        async with MistralClient(require_mistral_key(), config) as client:
            return await judge_answer(client, QUESTION, answer)

    result = asyncio.run(call())
    assert result is not None
    assert result.error is None, result.error
    assert result.passed, result.verdict


def test_the_prompt_shows_a_value_as_computed_by_code(chunks: dict[str, PolicyChunk]) -> None:
    citation = chunks["POL-001#s2"].citation
    total = Answer(
        run_id="r",
        status=Status.ANSWERED,
        value=Decimal("1750000.00"),
        unit="USD",
        explanation="Total exposure is 1750000.00 USD.",
        citations=[citation],
    )
    (system, user) = judge_messages(QUESTION, total)
    assert "Value computed and checked by code: 1750000.00 USD" in user.content
    assert "A value computed by code is correct" in system.content
    without = total.model_copy(update={"value": None, "unit": None})
    assert "Value computed" not in judge_messages(QUESTION, without)[1].content
