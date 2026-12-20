"""Tests for comparing two eval reports."""

import shutil
from decimal import Decimal

import pytest
from typer.testing import CliRunner

from sheet_rag.cli import app
from sheet_rag.contracts.models import CaseResult, EvalReport, StageResult
from sheet_rag.evaluation.compare import compare_reports
from sheet_rag.evaluation.report import summarize


@pytest.fixture(scope="module")
def reports(
    pytestconfig: pytest.Config, tmp_path_factory: pytest.TempPathFactory
) -> dict[str, EvalReport]:
    """The scripted CSV and XLSX reports of a fresh project copy, by format."""
    root = pytestconfig.rootpath
    project = tmp_path_factory.mktemp("project")
    for folder in ("data", "evals"):
        shutil.copytree(root / folder, project / folder)
    for manifest in ("sources.toml", "sources.xlsx.toml"):
        shutil.copy(root / manifest, project / manifest)
    out = project / "reports"
    args = ["evaluate", "--root", str(project), "--reports-dir", str(out), "--format", "both"]
    result = CliRunner().invoke(app, args)
    assert result.exit_code == 0, result.output
    return {
        run_format: EvalReport.model_validate_json(
            next(out.glob(f"eval-*-{run_format}.json")).read_text(encoding="utf-8")
        )
        for run_format in ("csv", "xlsx")
    }


def _with_case(report: EvalReport, case_id: str, case: CaseResult) -> EvalReport:
    cases = [case if each.case_id == case_id else each for each in report.cases]
    return report.model_copy(update={"cases": cases})


def _case(report: EvalReport, case_id: str) -> CaseResult:
    return next(case for case in report.cases if case.case_id == case_id)


def test_a_report_compared_with_itself_is_unchanged(reports: dict[str, EvalReport]) -> None:
    comparison = compare_reports(reports["csv"], reports["csv"])
    assert comparison.unchanged
    assert comparison.lines() == ["no changes"]


def test_csv_and_xlsx_differ_only_in_format_and_locations(
    reports: dict[str, EvalReport],
) -> None:
    comparison = compare_reports(reports["csv"], reports["xlsx"])
    assert comparison.run_changes == ["format: csv -> xlsx"]
    changes = [change for case in comparison.case_changes for change in case.changes]
    assert len(changes) == 5  # KA-1's two rows, KA-2's snapshot, X-1's and X-2's rows
    assert all(" moved: data/" in change for change in changes)
    assert (
        "citation EXP-002 moved: data/exposures.csv:3 -> "
        "artifacts/fixtures/xlsx/practice.xlsx!exposures!A3:E3"
    ) in changes


def test_a_flipped_stage_a_dropped_citation_and_a_new_value_are_named(
    reports: dict[str, EvalReport],
) -> None:
    old = reports["csv"]
    ka1 = _case(old, "KA-1")
    answer = ka1.answer.model_copy(
        update={"value": Decimal("3500000.00"), "citations": ka1.answer.citations[:1]}
    )
    stages = [
        StageResult(stage="value", passed=False, detail="3500000 is not 1750000")
        if stage.stage == "value"
        else stage
        for stage in ka1.stages
    ]
    new = _with_case(old, "KA-1", ka1.model_copy(update={"answer": answer, "stages": stages}))

    comparison = compare_reports(old, new)

    (case,) = comparison.case_changes
    assert case.case_id == "KA-1"
    assert case.changes == [
        "value: 1750000.00 -> 3500000.00",
        "stage value: now failed (3500000 is not 1750000)",
        "citation dropped: EXP-003",
    ]
    assert comparison.lines()[-3:] == [f"  {change}" for change in case.changes]


def test_added_and_removed_cases_and_run_facts_are_listed(
    reports: dict[str, EvalReport],
) -> None:
    old = reports["csv"]
    new = old.model_copy(
        update={
            "cases": old.cases[1:],
            "model": "other-model",
            "must_not_ship": ["KA-2: a hit"],
        }
    )
    comparison = compare_reports(old, new)
    assert comparison.run_changes == [
        "model: scripted -> other-model",
        "must-not-ship hits: 0 -> 1",
    ]
    assert comparison.case_changes[0].case_id == "KA-1"
    assert comparison.case_changes[0].changes == ["case removed"]


def _with_retrieval(report: EvalReport, retrieval: str) -> EvalReport:
    settings = report.run.settings
    assert settings is not None
    run = report.run.model_copy(
        update={"settings": settings.model_copy(update={"retrieval": retrieval})}
    )
    return report.model_copy(update={"run": run})


def test_a_change_of_retrieval_is_listed(reports: dict[str, EvalReport]) -> None:
    old = reports["csv"]
    assert old.run.settings is not None
    assert old.run.settings.retrieval == "bm25"
    comparison = compare_reports(old, _with_retrieval(old, "hybrid"))
    assert comparison.run_changes == ["retrieval: bm25 -> hybrid"]
    assert compare_reports(old, _with_retrieval(old, "bm25")).unchanged


def test_a_report_without_settings_counts_as_bm25(reports: dict[str, EvalReport]) -> None:
    old = reports["csv"]
    no_settings = old.model_copy(update={"run": old.run.model_copy(update={"settings": None})})
    assert compare_reports(no_settings, old).unchanged
    assert compare_reports(no_settings, _with_retrieval(old, "vector")).run_changes == [
        "retrieval: bm25 -> vector"
    ]


def test_the_summary_names_a_retrieval_other_than_bm25(reports: dict[str, EvalReport]) -> None:
    old = reports["csv"]
    assert summarize(old).splitlines()[0] == "format csv: 11 cases"
    hybrid = summarize(_with_retrieval(old, "hybrid"))
    assert hybrid.splitlines()[0] == "format csv: 11 cases, retrieval hybrid"
