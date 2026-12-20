"""Builders for contract objects, shared by tests across sheet_rag packages."""

from decimal import Decimal

from sheet_rag.contracts.models import (
    Answer,
    Case,
    Citation,
    CsvLocation,
    Reason,
    Status,
)

EXP_002_LINE = "EXP-002,CP-001,2026-12-31,1500000,USD"


def csv_citation(
    source_id: str = "EXP-002", line: int = 3, raw_text: str = EXP_002_LINE
) -> Citation:
    """A citation to one line of `data/exposures.csv`."""
    location = CsvLocation(file="data/exposures.csv", line=line, raw_text=raw_text)
    return Citation(source_id=source_id, location=location, quote=raw_text)


def failed_answer(reason: Reason = Reason.MODEL_ERROR) -> Answer:
    """A failed answer, as the lesson 1 stub returns."""
    return Answer(run_id="run-1", status=Status.FAILED, reason=reason)


def make_case(**overrides: object) -> Case:
    """A validated case: KA-1, with any fields replaced by `overrides`."""
    fields: dict[str, object] = {
        "case_id": "KA-1",
        "question": "Total exposure to Acme Corp as of 2026-12-31?",
        "user_id": "sean",
        "expected_status": Status.ANSWERED,
        "expected_value": Decimal(1_750_000),
        "expected_sources": ["EXP-002", "EXP-003"],
        "why": "test case",
        "expected_reason": None,
        "expected_tool": "lookup_exposures",
        "expected_locations": ["exposures:EXP-002", "exposures:EXP-003"],
        "fault": None,
    }
    return Case.model_validate(fields | overrides)
