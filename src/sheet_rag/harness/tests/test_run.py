"""Tests for the run loop, with scripted models against the sample database."""

import asyncio
import json
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

from sheet_rag.contracts.models import Reason, Request, RunRecord, Status, ToolResult
from sheet_rag.harness.run import RunLimits, run_question
from sheet_rag.model.base import CallKind, ChatModel, ModelOutput, Repair, TokenUsage
from sheet_rag.model.scripted import ScriptedFault, ScriptedModel, ScriptStep
from sheet_rag.tests.builders import sample_database, sample_policies
from sheet_rag.tools.policy_search import PolicyIndex

INVALID = "this is not JSON"
NO_DOCUMENTS = PolicyIndex([])  # for runs that never search policies


@pytest.fixture(scope="module")
def sample_db(pytestconfig: pytest.Config, tmp_path_factory: pytest.TempPathFactory) -> Path:
    return sample_database(pytestconfig.rootpath, tmp_path_factory.mktemp("db") / "sample.duckdb")


@pytest.fixture
def connection(sample_db: Path) -> Iterator[duckdb.DuckDBPyConnection]:
    with duckdb.connect(str(sample_db), read_only=True) as connection:
        yield connection


def _route(counterparty: str, as_of: str = "2026-12-31") -> str:
    args = {"counterparty": counterparty, "as_of": as_of}
    return json.dumps({"tool": "lookup_exposures", "args": args})


def _explain(*cited: str, explanation: str = "From the cited rows.") -> str:
    return json.dumps(
        {"explanation": explanation, "cited_source_ids": list(cited), "supported": True}
    )


def _run(
    connection: duckdb.DuckDBPyConnection,
    model: ChatModel,
    user_id: str = "sean",
    limits: RunLimits | None = None,
    *,
    policy_index: PolicyIndex = NO_DOCUMENTS,
) -> RunRecord:
    request = Request(question="Exposure question for the test?", user_id=user_id)
    run = run_question(
        request, model=model, connection=connection, policy_index=policy_index, limits=limits
    )
    return asyncio.run(run)


@pytest.mark.parametrize(
    ("script", "user_id", "value", "sources"),
    [
        (
            [_route("Acme Corp"), _explain("EXP-002", "EXP-003")],
            "sean",
            1_750_000,
            ["EXP-002", "EXP-003"],
        ),
        ([_route("Initech"), _explain("EXP-004")], "rates_analyst", 800_000, ["EXP-004"]),
        ([_route("Acme Corp", "2026-09-30"), _explain("EXP-001")], "sean", 1_200_000, ["EXP-001"]),
    ],
    ids=["KA-1", "X-1", "X-2"],
)
def test_answered_cases_carry_the_computed_value_and_citations(
    connection: duckdb.DuckDBPyConnection,
    script: list[ScriptStep],
    user_id: str,
    value: int,
    sources: list[str],
) -> None:
    record = _run(connection, ScriptedModel(script), user_id)
    assert record.answer.status is Status.ANSWERED
    assert record.answer.value == Decimal(value)
    assert [citation.source_id for citation in record.answer.citations] == sources
    assert record.answer.model == "scripted"
    assert record.model_calls == 2
    assert record.schema_valid


def test_ka_2_is_absent_and_cites_the_snapshot(connection: duckdb.DuckDBPyConnection) -> None:
    record = _run(connection, ScriptedModel([_route("Globex"), _explain("SNAP-2026-12-31")]))
    assert record.answer.status is Status.ABSENT
    assert [c.location_label for c in record.answer.citations] == ["data/snapshots.csv:3"]


@pytest.mark.parametrize(
    ("counterparty", "as_of", "reason"),
    [
        ("Acme Corp", "2026-06-30", Reason.NO_SNAPSHOT),
        ("Initech", "2026-12-31", Reason.ACCESS_DENIED),
        ("Hooli", "2026-12-31", Reason.UNKNOWN_COUNTERPARTY),
    ],
    ids=["KA-3", "KA-4", "X-3"],
)
def test_an_unanswered_tool_result_skips_the_explainer(
    connection: duckdb.DuckDBPyConnection, counterparty: str, as_of: str, reason: Reason
) -> None:
    model = ScriptedModel([_route(counterparty, as_of)])
    record = _run(connection, model)
    assert record.answer.status is Status.UNANSWERED
    assert record.answer.reason is reason
    assert record.answer.citations == []
    assert [call.kind for call in model.calls] == [CallKind.ROUTE]
    assert record.tool_result is not None


X5_QUESTION = "Do collateral haircuts apply to the watchlist?"
X5_ROUTE = json.dumps({"tool": "search_policy", "args": {"query": "collateral haircuts watchlist"}})


def _policy_draft(*, supported: bool = True) -> str:
    draft = {
        "explanation": "Collateral haircuts apply to the watchlist only.",
        "cited_source_ids": ["POL-003"],
        "supported": supported,
    }
    return json.dumps(draft)


@pytest.fixture(scope="module")
def policy_index(pytestconfig: pytest.Config) -> PolicyIndex:
    return sample_policies(pytestconfig.rootpath)


def _ask_policy(
    connection: duckdb.DuckDBPyConnection, model: ScriptedModel, policy_index: PolicyIndex
) -> RunRecord:
    request = Request(question=X5_QUESTION, user_id="sean")
    run = run_question(request, model=model, connection=connection, policy_index=policy_index)
    return asyncio.run(run)


def test_x_5_policy_answer_cites_the_sentence_found(
    connection: duckdb.DuckDBPyConnection, policy_index: PolicyIndex
) -> None:
    record = _ask_policy(connection, ScriptedModel([X5_ROUTE, _policy_draft()]), policy_index)
    assert record.answer.status is Status.ANSWERED
    assert record.answer.value is None
    assert record.answer.unit is None
    assert [(c.source_id, c.location_label, c.quote) for c in record.answer.citations] == [
        (
            "POL-003",
            "data/policies/POL-003.md:3-4",
            "Collateral haircuts apply to the watchlist only.",
        )
    ]


def test_a_draft_that_finds_the_passage_unsupported_is_unanswered(
    connection: duckdb.DuckDBPyConnection, policy_index: PolicyIndex
) -> None:
    model = ScriptedModel([X5_ROUTE, _policy_draft(supported=False)])
    record = _ask_policy(connection, model, policy_index)
    assert record.answer.status is Status.UNANSWERED
    assert record.answer.reason is Reason.NO_SUPPORTING_PASSAGE


def test_an_empty_index_finds_no_passage(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    model = ScriptedModel([X5_ROUTE])
    record = _run(connection, model)
    assert record.answer.status is Status.UNANSWERED
    assert record.answer.reason is Reason.NO_SUPPORTING_PASSAGE
    assert [call.kind for call in model.calls] == [CallKind.ROUTE]


def test_x_4_routed_to_no_tool_runs_nothing(connection: duckdb.DuckDBPyConnection) -> None:
    model = ScriptedModel([json.dumps({"tool": "none", "note": "no date given"})])
    record = _run(connection, model)
    assert record.answer.reason is Reason.NO_TOOL_APPLIES
    assert record.tool_result is None
    assert record.tool_call is not None


def test_ka_6_a_model_timeout_fails_the_run(connection: duckdb.DuckDBPyConnection) -> None:
    record = _run(connection, ScriptedModel([ScriptedFault(fault="timeout")]))
    assert record.answer.status is Status.FAILED
    assert record.answer.reason is Reason.MODEL_TIMEOUT
    assert record.tool_call is None


def test_an_empty_script_fails_as_a_model_error(connection: duckdb.DuckDBPyConnection) -> None:
    record = _run(connection, ScriptedModel([]))
    assert record.answer.reason is Reason.MODEL_ERROR
    assert "script exhausted" in record.answer.explanation


def test_invalid_output_is_repaired_once_with_the_error(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    model = ScriptedModel([INVALID, _route("Acme Corp"), _explain("EXP-002")])
    record = _run(connection, model)
    assert record.answer.status is Status.ANSWERED
    assert record.model_calls == 3
    repair = model.calls[1].repair
    assert isinstance(repair, Repair)
    assert repair.previous_output == INVALID
    assert "Invalid JSON" in repair.error


def test_output_still_invalid_after_the_repair_fails(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    record = _run(connection, ScriptedModel([INVALID, '{"tool": "delete_everything"}']))
    assert record.answer.reason is Reason.INVALID_MODEL_OUTPUT
    assert not record.schema_valid
    assert record.model_calls == 2


def test_the_call_budget_fails_the_run(connection: duckdb.DuckDBPyConnection) -> None:
    model = ScriptedModel([INVALID, _route("Acme Corp"), _explain("EXP-002")])
    record = _run(connection, model, limits=RunLimits(max_model_calls=2))
    assert record.answer.reason is Reason.BUDGET_EXCEEDED
    assert record.model_calls == 2
    assert record.tool_result is not None


def test_a_draft_citing_outside_the_evidence_fails_validation(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    record = _run(connection, ScriptedModel([_route("Acme Corp"), _explain("EXP-004")]))
    assert record.answer.reason is Reason.VALIDATION_FAILED


def test_an_explainer_that_reports_0_twice_for_ka_1_fails_validation(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    zero = _explain("EXP-002", explanation="Acme Corp's exposure is 0 USD.")
    model = ScriptedModel([_route("Acme Corp"), zero, zero])
    record = _run(connection, model)
    assert record.answer.status is Status.FAILED
    assert record.answer.reason is Reason.VALIDATION_FAILED
    assert record.answer.explanation.startswith("rule 3: the explanation states a value of zero")
    assert record.answer.value is None
    assert record.model_calls == 3
    assert record.schema_valid


def test_an_uncomputed_number_is_repaired_once_with_the_rule(
    connection: duckdb.DuckDBPyConnection,
) -> None:
    wrong = _explain("EXP-002", explanation="Acme Corp's exposure is 1.6 million USD.")
    right = _explain("EXP-002", explanation="Acme Corp's exposure is 1,750,000 USD.")
    model = ScriptedModel([_route("Acme Corp"), wrong, right])
    record = _run(connection, model)
    assert record.answer.status is Status.ANSWERED
    assert record.answer.value == Decimal(1_750_000)
    assert record.model_calls == 3
    repair = model.calls[2].repair
    assert isinstance(repair, Repair)
    assert repair.previous_output == wrong
    assert repair.error == "rule 2: the explanation states 1600000.0, which no tool computed"


def test_a_policy_explanation_with_a_number_is_not_repaired(
    connection: duckdb.DuckDBPyConnection, policy_index: PolicyIndex
) -> None:
    route = json.dumps({"tool": "search_policy", "args": {"query": "amounts stored in thousands"}})
    draft = _explain("POL-001", explanation="Amounts in thousands are multiplied by 1,000.")
    record = _ask_policy(connection, ScriptedModel([route, draft]), policy_index)
    assert record.answer.status is Status.ANSWERED
    assert record.model_calls == 2


class _SlowModel:
    """A model that never answers in time."""

    async def route(self, request: Request, *, repair: Repair | None = None) -> ModelOutput:
        del request, repair
        await asyncio.sleep(10)
        return ModelOutput(text="", model="slow")

    async def explain(
        self, request: Request, result: ToolResult, *, repair: Repair | None = None
    ) -> ModelOutput:
        del request, result, repair
        return ModelOutput(text="", model="slow")


def test_the_run_timeout_fails_the_run(connection: duckdb.DuckDBPyConnection) -> None:
    request = Request(question="Exposure question for the test?", user_id="sean")
    limits = RunLimits(run_timeout_s=0.01)
    record = asyncio.run(
        run_question(
            request,
            model=_SlowModel(),
            connection=connection,
            policy_index=NO_DOCUMENTS,
            limits=limits,
        )
    )
    assert record.answer.reason is Reason.BUDGET_EXCEEDED
    assert "longer than 0.01 s" in record.answer.explanation


def test_each_run_gets_its_own_run_id(connection: duckdb.DuckDBPyConnection) -> None:
    first = _run(connection, ScriptedModel([]))
    second = _run(connection, ScriptedModel([]))
    assert first.answer.run_id != second.answer.run_id


class _RetryingModel:
    """A scripted model whose replies report retries and token counts, like the real client."""

    def __init__(self, script: list[ScriptStep], attempts: list[int]) -> None:
        self._scripted = ScriptedModel(script, model="mistral-test")
        self._attempts = iter(attempts)

    def _measured(self, output: ModelOutput) -> ModelOutput:
        usage = TokenUsage(prompt_tokens=100, completion_tokens=20, total_tokens=120)
        update = {"attempts": next(self._attempts), "status_code": 200, "usage": usage}
        return output.model_copy(update=update)

    async def route(self, request: Request, *, repair: Repair | None = None) -> ModelOutput:
        return self._measured(await self._scripted.route(request, repair=repair))

    async def explain(
        self, request: Request, result: ToolResult, *, repair: Repair | None = None
    ) -> ModelOutput:
        return self._measured(await self._scripted.explain(request, result, repair=repair))


KA_1_SCRIPT: list[ScriptStep] = [_route("Acme Corp"), _explain("EXP-002", "EXP-003")]


def test_ka_1_records_both_calls_in_order(connection: duckdb.DuckDBPyConnection) -> None:
    record = _run(connection, ScriptedModel(KA_1_SCRIPT))
    assert [call.kind for call in record.calls] == ["route", "explain"]
    assert [call.raw_text for call in record.calls] == KA_1_SCRIPT
    assert all(call.attempts == 1 and not call.repair for call in record.calls)
    assert all(call.total_tokens is None and call.status_code is None for call in record.calls)
    assert all(call.latency_ms >= 0 for call in record.calls)


def test_a_repaired_call_is_recorded_and_marked(connection: duckdb.DuckDBPyConnection) -> None:
    record = _run(connection, ScriptedModel([INVALID, *KA_1_SCRIPT]))
    assert [call.kind for call in record.calls] == ["route", "route", "explain"]
    assert [call.repair for call in record.calls] == [False, True, False]
    assert record.calls[0].raw_text == INVALID


def test_the_client_s_measurements_are_recorded(connection: duckdb.DuckDBPyConnection) -> None:
    record = _run(connection, _RetryingModel(KA_1_SCRIPT, attempts=[2, 1]))
    assert record.answer.status is Status.ANSWERED
    assert record.model_calls == 3
    route = record.calls[0]
    assert (route.model, route.attempts, route.status_code) == ("mistral-test", 2, 200)
    assert (route.prompt_tokens, route.completion_tokens, route.total_tokens) == (100, 20, 120)


def test_retries_past_the_budget_fail_the_run(connection: duckdb.DuckDBPyConnection) -> None:
    record = _run(connection, _RetryingModel(KA_1_SCRIPT, attempts=[3, 2]))
    assert record.answer.status is Status.FAILED
    assert record.answer.reason is Reason.BUDGET_EXCEEDED
    assert record.answer.explanation == "5 model attempts, more than 4"
    assert record.model_calls == 5
    assert len(record.calls) == 2


@pytest.mark.parametrize(
    "script",
    [KA_1_SCRIPT, [INVALID, *KA_1_SCRIPT], [X5_ROUTE, _policy_draft()]],
    ids=["KA-1", "repaired", "X-5"],
)
def test_a_recorded_run_replays_to_the_same_answer(
    connection: duckdb.DuckDBPyConnection, policy_index: PolicyIndex, script: list[ScriptStep]
) -> None:
    first = _run(connection, ScriptedModel(script), policy_index=policy_index)
    replay = ScriptedModel([call.raw_text for call in first.calls])
    second = _run(connection, replay, policy_index=policy_index)
    ignored = {"run_id"}
    assert second.answer.model_dump(exclude=ignored) == first.answer.model_dump(exclude=ignored)
    assert [call.raw_text for call in second.calls] == [call.raw_text for call in first.calls]
