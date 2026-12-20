"""Tests for the eval runner, with the per-case scripts on the CSV sources."""

import asyncio
from pathlib import Path

import pytest

from sheet_rag.contracts.models import Case, CaseResult, FormatRun, Reason, SearchPolicyArgs
from sheet_rag.evaluation.cases import load_cases
from sheet_rag.evaluation.runner import (
    LoadedFormat,
    citation_checker,
    policy_index,
    run_and_score,
)
from sheet_rag.evaluation.scripts import script_for
from sheet_rag.harness.run import RunLimits
from sheet_rag.ingest.pipeline import ingest
from sheet_rag.model.scripted import ScriptedModel

KA_5_QUERY = "amounts stored in thousands reported"  # its scripted query, which finds two sentences


@pytest.fixture(scope="module")
def cases(pytestconfig: pytest.Config) -> list[Case]:
    root = pytestconfig.rootpath
    return load_cases(
        root / "data/known_answers.csv",
        root / "evals/extra_cases.csv",
        root / "evals/case_expectations.csv",
    )


@pytest.fixture(scope="module")
def loaded(pytestconfig: pytest.Config) -> LoadedFormat:
    manifest = pytestconfig.rootpath / "sources.toml"
    result = ingest(manifest)
    assert result.tables is not None
    run = FormatRun(format="csv", manifest=str(manifest), ingestion=result.report)
    policies = policy_index(manifest, top_k=3, min_score=0.5)
    return LoadedFormat(run, result.tables, policies, citation_checker(manifest))


class _Scripted:
    """Gives each case its script, and records which cases asked for a model."""

    def __init__(self) -> None:
        self.case_ids: list[str] = []

    def __call__(self, case: Case) -> ScriptedModel:
        self.case_ids.append(case.case_id)
        return ScriptedModel(script_for(case))


@pytest.fixture(scope="module")
def scripted_run(
    cases: list[Case], loaded: LoadedFormat
) -> tuple[list[CaseResult], list[str], _Scripted]:
    model_for = _Scripted()
    scored = run_and_score(cases, loaded, model_for=model_for, limits=RunLimits())
    results, hits = asyncio.run(scored)
    return results, hits, model_for


def test_the_scripts_pass_every_stage_of_every_case(
    cases: list[Case], scripted_run: tuple[list[CaseResult], list[str], _Scripted]
) -> None:
    results, hits, _ = scripted_run
    assert [result.case_id for result in results] == [case.case_id for case in cases]
    failed = [
        (result.case_id, stage.stage)
        for result in results
        for stage in result.stages
        if not stage.passed
    ]
    assert failed == []
    assert hits == []


def test_each_case_asks_for_its_model_once(
    cases: list[Case], scripted_run: tuple[list[CaseResult], list[str], _Scripted]
) -> None:
    _, _, model_for = scripted_run
    assert model_for.case_ids == [case.case_id for case in cases]


def test_the_run_limits_bound_every_case(cases: list[Case], loaded: LoadedFormat) -> None:
    ka_1 = [case for case in cases if case.case_id == "KA-1"]
    tight = RunLimits(max_model_calls=1)
    results, _ = asyncio.run(run_and_score(ka_1, loaded, model_for=_Scripted(), limits=tight))
    [result] = results
    assert result.answer.reason is Reason.BUDGET_EXCEEDED
    assert result.model_calls == 1


@pytest.mark.parametrize(("top_k", "found"), [(3, 2), (1, 1)])
def test_the_policy_index_uses_the_limits_given(
    loaded: LoadedFormat, top_k: int, found: int
) -> None:
    manifest = loaded.run.manifest
    assert manifest is not None
    index = policy_index(Path(manifest), top_k=top_k, min_score=0.5)
    result = index.search(SearchPolicyArgs(query=KA_5_QUERY))
    assert len(result.evidence) == found
