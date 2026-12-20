"""Tests for the scripted model and its fit to the model interface."""

import asyncio

import pytest

from sheet_rag.contracts.models import Reason, Request, ToolResult
from sheet_rag.model.base import (
    CallKind,
    ChatModel,
    ModelError,
    ModelOutput,
    ModelTimeoutError,
    Repair,
)
from sheet_rag.model.scripted import (
    SCRIPTED_MODEL_ID,
    ModelCall,
    ScriptedFault,
    ScriptedModel,
    ScriptExhaustedError,
)

REQUEST = Request(question="Total exposure to Acme Corp as of 2026-12-31?", user_id="sean")
ROUTE_TEXT = '{"tool": "none", "note": "no date"}'
DENIED = ToolResult(tool="lookup_exposures", finding="unanswered", reason=Reason.ACCESS_DENIED)


async def _route_then_explain(model: ChatModel) -> tuple[ModelOutput, ModelOutput]:
    routed = await model.route(REQUEST)
    explained = await model.explain(REQUEST, DENIED)
    return routed, explained


def test_outputs_come_back_in_order_with_the_model_id() -> None:
    model = ScriptedModel([ROUTE_TEXT, "not json"], model="mistral-medium-test")
    routed, explained = asyncio.run(_route_then_explain(model))
    assert routed == ModelOutput(text=ROUTE_TEXT, model="mistral-medium-test")
    assert explained == ModelOutput(text="not json", model="mistral-medium-test")


def test_every_call_is_recorded_with_its_kind_and_inputs() -> None:
    model = ScriptedModel([ROUTE_TEXT, ROUTE_TEXT, "{}"])
    repair = Repair(previous_output="not json", error="invalid JSON")

    async def calls() -> None:
        await model.route(REQUEST)
        await model.route(REQUEST, repair=repair)
        await model.explain(REQUEST, DENIED)

    asyncio.run(calls())
    assert model.calls == (
        ModelCall(kind=CallKind.ROUTE, request=REQUEST),
        ModelCall(kind=CallKind.ROUTE, request=REQUEST, repair=repair),
        ModelCall(kind=CallKind.EXPLAIN, request=REQUEST, result=DENIED),
    )


def test_a_scripted_timeout_raises_the_interface_timeout_error() -> None:
    model = ScriptedModel([ScriptedFault(fault="timeout", detail="read timed out")])
    with pytest.raises(ModelTimeoutError, match="read timed out"):
        asyncio.run(model.route(REQUEST))
    assert [call.kind for call in model.calls] == [CallKind.ROUTE]


def test_a_scripted_error_is_a_model_error_but_not_a_timeout() -> None:
    model = ScriptedModel([ScriptedFault(fault="error")])
    with pytest.raises(ModelError) as raised:
        asyncio.run(model.route(REQUEST))
    assert not isinstance(raised.value, ModelTimeoutError)


def test_a_call_past_the_end_of_the_script_fails_clearly() -> None:
    model = ScriptedModel([ROUTE_TEXT])
    asyncio.run(model.route(REQUEST))
    with pytest.raises(ScriptExhaustedError, match=r"call 2 \(explain\) but the script has 1 step"):
        asyncio.run(model.explain(REQUEST, DENIED))


def test_an_empty_script_fails_the_first_call_as_a_model_error() -> None:
    model = ScriptedModel([])
    with pytest.raises(ModelError, match="script exhausted"):
        asyncio.run(model.route(REQUEST))
    assert model.calls[0].kind is CallKind.ROUTE


def test_the_default_model_id_names_the_script() -> None:
    routed = asyncio.run(ScriptedModel([ROUTE_TEXT]).route(REQUEST))
    assert routed.model == SCRIPTED_MODEL_ID
