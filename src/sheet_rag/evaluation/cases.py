"""Load the evaluation cases (architecture §15.1).

`data/known_answers.csv` (read-only) and `evals/extra_cases.csv` share one set of columns; each
case also has exactly one row in `evals/case_expectations.csv`. The three files merge into
`Case` models. Any mismatch between the files is an error, never a silently skipped case.
"""

import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from sheet_rag.contracts.models import Case, CaseExpectation, Reason, Status, ToolName

CASE_COLUMNS = (
    "case_id",
    "question",
    "user_id",
    "expected_status",
    "expected_value",
    "expected_sources",
    "why",
)
EXPECTATION_COLUMNS = (
    "case_id",
    "expected_reason",
    "expected_tool",
    "expected_locations",
    "fault",
)


class CaseFileError(ValueError):
    """A case file is malformed or the case files disagree with each other."""


def load_cases(known_answers: Path, extra_cases: Path, expectations: Path) -> list[Case]:
    """Merge the case files into `Case` models, in file order (known answers first)."""
    rows = _read_rows(known_answers, CASE_COLUMNS) + _read_rows(extra_cases, CASE_COLUMNS)
    by_id = _expectations_by_id(expectations)
    case_ids = _unique_ids(rows, known_answers.name + " + " + extra_cases.name)
    missing = sorted(set(case_ids) - set(by_id))
    unused = sorted(set(by_id) - set(case_ids))
    if missing or unused:
        msg = f"case files disagree: no expectation for {missing}, no case for {unused}"
        raise CaseFileError(msg)
    return [_merge(row, by_id[row["case_id"]]) for row in rows]


def _expectations_by_id(path: Path) -> dict[str, CaseExpectation]:
    rows = _read_rows(path, EXPECTATION_COLUMNS)
    _unique_ids(rows, path.name)
    return {row["case_id"]: _expectation(row) for row in rows}


def _expectation(row: dict[str, str]) -> CaseExpectation:
    fault = row["fault"]
    return CaseExpectation(
        case_id=row["case_id"],
        expected_reason=Reason(row["expected_reason"]) if row["expected_reason"] else None,
        expected_tool=_tool_name(row["expected_tool"]),
        expected_locations=_split(row["expected_locations"]),
        fault="model_timeout" if fault == "model_timeout" else _no_fault(fault),
    )


def _merge(row: dict[str, str], expectation: CaseExpectation) -> Case:
    return Case(
        case_id=row["case_id"],
        question=row["question"],
        user_id=row["user_id"],
        expected_status=Status(row["expected_status"]),
        expected_value=_decimal_or_none(row["expected_value"], row["case_id"]),
        expected_sources=_split(row["expected_sources"]),
        why=row["why"],
        expected_reason=expectation.expected_reason,
        expected_tool=expectation.expected_tool,
        expected_locations=expectation.expected_locations,
        fault=expectation.fault,
    )


def _read_rows(path: Path, columns: tuple[str, ...]) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None or tuple(header) != columns:
            msg = f"{path}: expected header {','.join(columns)}, got {header}"
            raise CaseFileError(msg)
        rows: list[dict[str, str]] = []
        for line_number, values in enumerate(reader, start=2):
            if len(values) != len(columns):
                msg = f"{path}:{line_number}: expected {len(columns)} fields, got {len(values)}"
                raise CaseFileError(msg)
            rows.append(dict(zip(columns, values, strict=True)))
        return rows


def _unique_ids(rows: list[dict[str, str]], where: str) -> list[str]:
    ids = [row["case_id"] for row in rows]
    duplicates = sorted({case_id for case_id in ids if ids.count(case_id) > 1})
    if duplicates:
        msg = f"{where}: duplicate case ids {duplicates}"
        raise CaseFileError(msg)
    return ids


def _split(field: str) -> list[str]:
    return [part.strip() for part in field.split(";") if part.strip()]


def _decimal_or_none(field: str, case_id: str) -> Decimal | None:
    if not field:
        return None
    try:
        return Decimal(field)
    except InvalidOperation as error:
        msg = f"{case_id}: expected_value {field!r} is not a decimal number"
        raise CaseFileError(msg) from error


def _tool_name(field: str) -> ToolName:
    if field == "lookup_exposures":
        return "lookup_exposures"
    if field == "search_policy":
        return "search_policy"
    if field == "none":
        return "none"
    msg = f"unknown expected_tool {field!r}"
    raise CaseFileError(msg)


def _no_fault(field: str) -> None:
    if field:
        msg = f"unknown fault {field!r}"
        raise CaseFileError(msg)
