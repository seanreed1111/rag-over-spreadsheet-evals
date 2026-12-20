"""Tests for building, writing and summarizing the eval report."""

from pathlib import Path

from sheet_rag.contracts.models import (
    CaseResult,
    EvalReport,
    FormatRun,
    JudgeResult,
    JudgeVerdict,
    RunRecord,
)
from sheet_rag.evaluation.citations import CitationChecker
from sheet_rag.evaluation.report import (
    answering_model,
    build_report,
    dataset_hash,
    git_commit,
    judge_line,
    summarize,
    write_report,
)
from sheet_rag.evaluation.scoring import score_case
from sheet_rag.tests.builders import csv_citation, failed_answer, make_case


def _report(tmp_path: Path) -> EvalReport:
    data = tmp_path / "data"
    data.mkdir()
    (data / "a.csv").write_text("x\n1\n", encoding="utf-8")
    checker = CitationChecker(project_root=tmp_path, table_files={})
    result = score_case(
        make_case(),
        RunRecord(answer=failed_answer()),
        run_format="csv",
        parse_ok=False,
        citations=checker,
    )
    return build_report(
        FormatRun(format="csv"), [result], project_root=tmp_path, dataset_dirs=[data]
    )


def test_report_round_trips_through_json_with_answers(tmp_path: Path) -> None:
    report = _report(tmp_path)
    path = write_report(report, tmp_path / "reports")
    assert path.name.startswith("eval-")
    assert path.name.endswith("-csv.json")
    restored = EvalReport.model_validate_json(path.read_text(encoding="utf-8"))
    assert restored == report
    assert restored.cases[0].answer.reason == "model_error"


def test_report_records_versions_and_no_git_outside_a_repo(tmp_path: Path) -> None:
    report = _report(tmp_path)
    assert set(report.dependency_versions) == {"docling", "duckdb", "pydantic"}
    assert report.git_commit is None
    assert len(report.dataset_hash) == 64


def test_summary_shows_counts_with_denominators(tmp_path: Path) -> None:
    summary = summarize(_report(tmp_path))
    assert summary.splitlines()[0] == "format csv: 1 cases"
    assert "route" in summary
    assert "0/1" in summary
    assert "%" not in summary


def test_dataset_hash_changes_when_a_file_changes(tmp_path: Path) -> None:
    data = tmp_path / "data"
    data.mkdir()
    (data / "a.csv").write_text("x\n1\n", encoding="utf-8")
    before = dataset_hash([data])
    (data / "a.csv").write_text("x\n2\n", encoding="utf-8")
    assert dataset_hash([data]) != before


def test_git_commit_follows_head_to_a_loose_or_packed_ref(tmp_path: Path) -> None:
    git = tmp_path / ".git"
    (git / "refs/heads").mkdir(parents=True)
    (git / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    (git / "packed-refs").write_text("abc123 refs/heads/main\n", encoding="utf-8")
    assert git_commit(tmp_path) == "abc123"
    (git / "refs/heads/main").write_text("def456\n", encoding="utf-8")
    assert git_commit(tmp_path) == "def456"


def test_report_keeps_citations_with_locations_and_quotes(tmp_path: Path) -> None:
    citation = csv_citation()
    assert citation.quote in citation.model_dump_json()
    report = _report(tmp_path)
    assert report.cases[0].answer.citations == []


def _named(result: CaseResult, model: str | None) -> CaseResult:
    return result.model_copy(update={"answer": result.answer.model_copy(update={"model": model})})


def test_the_report_names_the_answering_model(tmp_path: Path) -> None:
    [result] = _report(tmp_path).cases
    assert answering_model([result]) is None
    assert answering_model([_named(result, "mistral-medium-2604"), result]) == "mistral-medium-2604"
    both = [_named(result, "mistral-medium-2604"), _named(result, "mistral-large-4")]
    assert answering_model(both) == "mistral-large-4, mistral-medium-2604"


def _judged(report: EvalReport, *results: JudgeResult | None) -> EvalReport:
    (case,) = report.cases
    cases = [case.model_copy(update={"judge": result}) for result in results]
    return report.model_copy(update={"cases": cases})


def test_an_unjudged_run_has_no_judge_line(tmp_path: Path) -> None:
    report = _report(tmp_path)
    assert judge_line(report) is None
    assert "judge:" not in summarize(report)


def test_the_judge_line_counts_each_outcome(tmp_path: Path) -> None:
    passed = JudgeResult(verdict=JudgeVerdict(verdict="pass", reason="clear"))
    failed = JudgeResult(verdict=JudgeVerdict(verdict="fail", reason="vague"))
    error = JudgeResult(error="malformed verdict (1 problems)")
    report = _judged(_report(tmp_path), passed, passed, failed, error, None)
    expected = "judge: 2 pass, 1 fail, 1 errors, 1 not judged (explanations only; not calibrated)"
    assert judge_line(report) == expected
    assert summarize(report).splitlines()[-1] == expected
