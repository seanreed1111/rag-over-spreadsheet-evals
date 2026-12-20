"""Tests for the per-case model scripts."""

import pytest
from pydantic import TypeAdapter

from sheet_rag.contracts.models import (
    Case,
    DraftAnswer,
    LookupExposuresCall,
    NoToolCall,
    ToolCall,
)
from sheet_rag.evaluation.cases import load_cases
from sheet_rag.evaluation.scripts import SCRIPTS, script_for
from sheet_rag.model.scripted import ScriptedFault
from sheet_rag.tests.builders import make_case

TOOL_CALL: TypeAdapter[ToolCall] = TypeAdapter(ToolCall)


@pytest.fixture(scope="module")
def cases(pytestconfig: pytest.Config) -> list[Case]:
    root = pytestconfig.rootpath
    return load_cases(
        root / "data/known_answers.csv",
        root / "evals/extra_cases.csv",
        root / "evals/case_expectations.csv",
    )


def test_every_case_has_a_script(cases: list[Case]) -> None:
    assert set(SCRIPTS) == {case.case_id for case in cases}


def test_each_script_routes_to_the_expected_tool_and_names_the_question(
    cases: list[Case],
) -> None:
    for case in cases:
        route, *rest = script_for(case)
        assert isinstance(route, str)
        call = TOOL_CALL.validate_json(route)
        assert call.tool == case.expected_tool, case.case_id
        if isinstance(call, LookupExposuresCall):
            assert call.args.counterparty in case.question, case.case_id
            assert call.args.as_of.isoformat() in case.question, case.case_id
        if isinstance(call, NoToolCall):
            assert rest == [], case.case_id


def test_explainer_drafts_parse_and_cite_the_expected_sources(cases: list[Case]) -> None:
    for case in cases:
        steps = script_for(case)
        if len(steps) < 2 or not isinstance(draft_text := steps[1], str):
            continue
        draft = DraftAnswer.model_validate_json(draft_text)
        assert draft.cited_source_ids == case.expected_sources, case.case_id


def test_cases_whose_tool_finds_something_have_an_explainer_draft(cases: list[Case]) -> None:
    """Without a draft the run would run out of script instead of reaching validation."""
    for case in cases:
        if case.expected_sources and case.fault is None:
            assert len(script_for(case)) == 2, case.case_id


def test_ka_6_routes_like_ka_1_then_times_out_explaining(cases: list[Case]) -> None:
    by_id = {case.case_id: case for case in cases}
    route, fault = script_for(by_id["KA-6"])
    assert route == script_for(by_id["KA-1"])[0]
    assert isinstance(fault, ScriptedFault)
    assert fault.fault == "timeout"


def test_a_case_without_a_script_gets_an_empty_one() -> None:
    assert script_for(make_case(case_id="X-99")) == []
