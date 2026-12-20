"""Step definitions for `answer_contract.feature`.

Steps assert with explicit messages, because pytest rewrites asserts only in test modules.

pytest-bdd puts each step's fixture into the module that defines it, so steps defined here would
not be seen by a test module elsewhere. Following pytest-bdd's guide to generated steps, the test
module calls `answer_contract_steps()` once, and `stacklevel` puts the steps into that module.
"""

import asyncio
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest
from pytest_bdd import given, parsers, then, when

from sheet_rag.contracts.models import Case, Request, RunRecord
from sheet_rag.evaluation.cases import load_cases
from sheet_rag.evaluation.citations import CitationChecker
from sheet_rag.evaluation.scripts import script_for
from sheet_rag.harness.run import run_question
from sheet_rag.model.scripted import ScriptedModel
from sheet_rag.sources.manifest import load_manifest
from sheet_rag.tests.builders import sample_database, sample_policies

MANIFESTS = {"csv": "sources.toml"}  # XLSX joins in lesson 6


def _case(root: Path, case_id: str) -> Case:
    cases = load_cases(
        root / "data/known_answers.csv",
        root / "evals/extra_cases.csv",
        root / "evals/case_expectations.csv",
    )
    (case,) = (case for case in cases if case.case_id == case_id)
    return case


def _checker(root: Path) -> CitationChecker:
    manifest = load_manifest(root / MANIFESTS["csv"])
    table_files = {spec.file: table for table, spec in manifest.tables.items()}
    return CitationChecker(project_root=root, table_files=table_files)


def answer_contract_steps(stacklevel: int = 1) -> None:
    """Define the feature's steps in the calling module."""
    stacklevel += 1

    @given(
        parsers.parse('the "{source_format}" sources are loaded'),
        target_fixture="connection",
        stacklevel=stacklevel,
    )
    def sources_loaded(
        source_format: str,
        pytestconfig: pytest.Config,
        tmp_path: Path,
        request: pytest.FixtureRequest,
    ) -> duckdb.DuckDBPyConnection:
        if source_format not in MANIFESTS:
            pytest.fail(f"no {source_format} sources until lesson 6")
        db_path = sample_database(pytestconfig.rootpath, tmp_path / "contract.duckdb")
        connection = duckdb.connect(str(db_path), read_only=True)
        request.addfinalizer(connection.close)
        return connection

    @given(
        parsers.parse('the model is scripted for case "{case_id}"'),
        target_fixture="model",
        stacklevel=stacklevel,
    )
    def model_scripted(case_id: str, pytestconfig: pytest.Config) -> ScriptedModel:
        return ScriptedModel(script_for(_case(pytestconfig.rootpath, case_id)))

    @when(
        parsers.parse('user "{user_id}" asks the question for case "{case_id}"'),
        target_fixture="record",
        stacklevel=stacklevel,
    )
    def user_asks(
        user_id: str,
        case_id: str,
        pytestconfig: pytest.Config,
        connection: duckdb.DuckDBPyConnection,
        model: ScriptedModel,
    ) -> RunRecord:
        question = _case(pytestconfig.rootpath, case_id).question
        request = Request(question=question, user_id=user_id)
        policies = sample_policies(pytestconfig.rootpath)
        run = run_question(request, model=model, connection=connection, policy_index=policies)
        return asyncio.run(run)

    @then(parsers.parse('the status is "{status}"'), stacklevel=stacklevel)
    def status_is(status: str, record: RunRecord) -> None:
        answer = record.answer
        assert answer.status == status, f"status {answer.status}, expected {status}: {answer}"

    @then(parsers.re(r'the reason is "(?P<reason>[a-z_]*)"'), stacklevel=stacklevel)
    def reason_is(reason: str, record: RunRecord) -> None:
        expected = reason or None
        assert record.answer.reason == expected, (
            f"reason {record.answer.reason}, expected {expected}"
        )

    @then(parsers.re(r'the value is "(?P<value>\d*)"'), stacklevel=stacklevel)
    def value_is(value: str, record: RunRecord) -> None:
        expected = Decimal(value) if value else None
        assert record.answer.value == expected, f"value {record.answer.value}, expected {expected}"

    @then("every citation verifies against the source file", stacklevel=stacklevel)
    def citations_verify(record: RunRecord, pytestconfig: pytest.Config) -> None:
        checker = _checker(pytestconfig.rootpath)
        failures = [
            f"{report.source_id}: {report.check.detail}"
            for report in map(checker.check, record.answer.citations)
            if not report.check.passed
        ]
        assert not failures, f"citations not verified: {failures}"

    @then(parsers.re(r'the citations point to "(?P<locations>[^"]*)"'), stacklevel=stacklevel)
    def citations_point_to(locations: str, record: RunRecord, pytestconfig: pytest.Config) -> None:
        checker = _checker(pytestconfig.rootpath)
        cited = sorted(str(checker.logical_location(c)) for c in record.answer.citations)
        expected = sorted(filter(None, locations.split(";")))
        assert cited == expected, f"citations point to {cited}, expected {expected}"
