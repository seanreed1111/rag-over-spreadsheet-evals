"""Tests for loading and merging the evaluation case files."""

from decimal import Decimal
from pathlib import Path

import pytest

from sheet_rag.contracts.models import Case, Reason, Status
from sheet_rag.evaluation.cases import CaseFileError, load_cases

CASE_HEADER = "case_id,question,user_id,expected_status,expected_value,expected_sources,why\n"
EXPECTATION_HEADER = "case_id,expected_reason,expected_tool,expected_locations,fault\n"


@pytest.fixture
def project_cases(pytestconfig: pytest.Config) -> list[Case]:
    root = pytestconfig.rootpath
    return load_cases(
        root / "data/known_answers.csv",
        root / "evals/extra_cases.csv",
        root / "evals/case_expectations.csv",
    )


def _write(tmp_path: Path, name: str, text: str) -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def _files(tmp_path: Path, cases: str, expectations: str) -> tuple[Path, Path, Path]:
    return (
        _write(tmp_path, "known.csv", CASE_HEADER + cases),
        _write(tmp_path, "extra.csv", CASE_HEADER),
        _write(tmp_path, "expect.csv", EXPECTATION_HEADER + expectations),
    )


def test_project_has_eleven_cases_in_file_order(project_cases: list[Case]) -> None:
    ids = [case.case_id for case in project_cases]
    assert ids == [f"KA-{n}" for n in range(1, 7)] + [f"X-{n}" for n in range(1, 6)]


def test_ka1_is_merged_with_its_expectation(project_cases: list[Case]) -> None:
    ka1 = project_cases[0]
    assert ka1.expected_status is Status.ANSWERED
    assert ka1.expected_value == Decimal(1_750_000)
    assert ka1.expected_sources == ["EXP-002", "EXP-003"]
    assert ka1.expected_tool == "lookup_exposures"
    assert ka1.expected_locations == ["exposures:EXP-002", "exposures:EXP-003"]
    assert ka1.fault is None


def test_ka6_expects_an_injected_timeout(project_cases: list[Case]) -> None:
    ka6 = project_cases[5]
    assert ka6.expected_status is Status.FAILED
    assert ka6.expected_reason is Reason.MODEL_TIMEOUT
    assert ka6.fault == "model_timeout"


def test_empty_fields_become_none_or_empty_lists(project_cases: list[Case]) -> None:
    x4 = next(case for case in project_cases if case.case_id == "X-4")
    assert x4.expected_value is None
    assert x4.expected_sources == []
    assert x4.expected_tool == "none"
    assert x4.expected_reason is Reason.NO_TOOL_APPLIES


def test_case_without_expectation_is_an_error(tmp_path: Path) -> None:
    files = _files(tmp_path, "KA-1,Q?,sean,unanswered,,,why\n", "")
    with pytest.raises(CaseFileError, match=r"no expectation for \['KA-1'\]"):
        load_cases(*files)


def test_expectation_without_case_is_an_error(tmp_path: Path) -> None:
    files = _files(tmp_path, "", "KA-9,no_snapshot,lookup_exposures,,\n")
    with pytest.raises(CaseFileError, match=r"no case for \['KA-9'\]"):
        load_cases(*files)


def test_duplicate_case_ids_are_an_error(tmp_path: Path) -> None:
    row = "KA-1,Q?,sean,unanswered,,,why\n"
    files = _files(tmp_path, row + row, "KA-1,no_snapshot,lookup_exposures,,\n")
    with pytest.raises(CaseFileError, match="duplicate case ids"):
        load_cases(*files)


def test_wrong_header_is_an_error(tmp_path: Path) -> None:
    _, extra, expect = _files(tmp_path, "", "")
    known = _write(tmp_path, "known.csv", "id,question\n")
    with pytest.raises(CaseFileError, match="expected header"):
        load_cases(known, extra, expect)


def test_unknown_tool_is_an_error(tmp_path: Path) -> None:
    files = _files(tmp_path, "KA-1,Q?,sean,unanswered,,,why\n", "KA-1,no_snapshot,run_sql,,\n")
    with pytest.raises(CaseFileError, match="unknown expected_tool"):
        load_cases(*files)


def test_non_decimal_value_is_an_error(tmp_path: Path) -> None:
    files = _files(
        tmp_path, "KA-1,Q?,sean,answered,lots,EXP-001,why\n", "KA-1,,lookup_exposures,,\n"
    )
    with pytest.raises(CaseFileError, match="not a decimal number"):
        load_cases(*files)
