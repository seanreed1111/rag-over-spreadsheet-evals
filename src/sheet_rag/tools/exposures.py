"""The `lookup_exposures` tool (architecture §11.1).

Every check runs in code, in the order the section gives: user, counterparty, permission,
snapshot, then the fixed parameterized query. Permission is checked before any exposure row is
read, so a denied answer reveals nothing about the rows. The caller owns the (read-only) DuckDB
connection; the tool never opens one. A database error or bad stored provenance is raised, for
the harness to report as a failed run.
"""

from collections.abc import Sequence
from decimal import Decimal
from typing import Final

import duckdb
from pydantic import ConfigDict

from sheet_rag.contracts.models import Evidence, Frozen, LookupExposuresArgs, Reason, ToolResult
from sheet_rag.ingest.units import to_usd
from sheet_rag.tools.provenance import citation_from_provenance, read_provenance

USER_DESKS_SQL: Final = "SELECT desk FROM user_desks WHERE user_id = $user_id ORDER BY desk"
COUNTERPARTY_SQL: Final = (
    "SELECT cp_id, desk FROM counterparties "
    "WHERE lower(name) = lower($counterparty) OR lower(cp_id) = lower($counterparty) "
    "ORDER BY cp_id"
)
SNAPSHOT_SQL: Final = (
    "SELECT snapshot_id, src_file, src_kind, src_line, src_sheet, src_range, src_text, src_status "
    "FROM snapshots WHERE as_of = $as_of"
)
EXPOSURE_SQL: Final = (
    "SELECT row_id, amount, unit, amount_usd, src_file, src_kind, src_line, "
    "src_sheet, src_range, src_text, src_status "
    "FROM exposures "
    "WHERE cp_id = $cp_id AND as_of = $as_of "
    "ORDER BY row_id"
)


class StoredAmountError(ValueError):
    """A stored `amount_usd` that disagrees with converting `amount` by its unit."""


class _ExposureRow(Frozen):
    """The business columns of one row from `EXPOSURE_SQL`."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    row_id: str
    amount: Decimal
    unit: str
    amount_usd: Decimal


def lookup_exposures(
    connection: duckdb.DuckDBPyConnection, args: LookupExposuresArgs, user_id: str
) -> ToolResult:
    """Total exposure to one counterparty on one snapshot date, as `user_id` may see it."""
    resolved = _permitted_counterparty(connection, args.counterparty, user_id)
    if isinstance(resolved, Reason):
        return _unanswered(resolved)
    cp_id = resolved
    snapshot = connection.execute(SNAPSHOT_SQL, {"as_of": args.as_of}).fetchone()
    if snapshot is None:
        return _unanswered(Reason.NO_SNAPSHOT)

    rows = connection.execute(EXPOSURE_SQL, {"cp_id": cp_id, "as_of": args.as_of}).fetchall()
    recorded = {"cp_id": cp_id, "as_of": args.as_of.isoformat()}
    if not rows:
        return ToolResult(
            tool="lookup_exposures",
            finding="absent",
            evidence=[_snapshot_evidence(snapshot)],
            sql=EXPOSURE_SQL,
            sql_params=recorded,
        )
    evidence: list[Evidence] = []
    total = Decimal(0)
    for row in rows:
        exposure = _exposure_evidence(row)
        evidence.append(exposure.evidence)
        total += exposure.amount_usd
    return ToolResult(
        tool="lookup_exposures",
        finding="found",
        evidence=evidence,
        total_usd=total,
        sql=EXPOSURE_SQL,
        sql_params=recorded,
    )


def _permitted_counterparty(
    connection: duckdb.DuckDBPyConnection, counterparty: str, user_id: str
) -> str | Reason:
    """The counterparty's id if `user_id` may see it, otherwise why not (§11.1 steps 1-3)."""
    desks = {row[0] for row in connection.execute(USER_DESKS_SQL, {"user_id": user_id}).fetchall()}
    if not desks:
        return Reason.UNKNOWN_USER
    matches = connection.execute(COUNTERPARTY_SQL, {"counterparty": counterparty}).fetchall()
    if not matches:
        return Reason.UNKNOWN_COUNTERPARTY
    if len(matches) > 1:
        return Reason.AMBIGUOUS_COUNTERPARTY
    cp_id, desk = matches[0]
    if desk not in desks:
        return Reason.ACCESS_DENIED
    return str(cp_id)


def _unanswered(reason: Reason) -> ToolResult:
    return ToolResult(tool="lookup_exposures", finding="unanswered", reason=reason)


def _snapshot_evidence(row: Sequence[object]) -> Evidence:
    snapshot_id = str(row[0])
    citation = citation_from_provenance(snapshot_id, read_provenance(row[1:]))
    return Evidence(source_id=snapshot_id, kind="snapshot", citation=citation)


class _Exposure(Frozen):
    evidence: Evidence
    amount_usd: Decimal


def _exposure_evidence(row: Sequence[object]) -> _Exposure:
    fields = _ExposureRow.model_validate(
        dict(zip(("row_id", "amount", "unit", "amount_usd"), row[:4], strict=True))
    )
    converted, conversion = to_usd(fields.amount, fields.unit)
    if converted != fields.amount_usd:
        msg = (
            f"{fields.row_id}: stored amount_usd {fields.amount_usd}, conversion gives {converted}"
        )
        raise StoredAmountError(msg)
    citation = citation_from_provenance(fields.row_id, read_provenance(row[4:]))
    evidence = Evidence(
        source_id=fields.row_id,
        kind="exposure_row",
        citation=citation,
        amount_usd=fields.amount_usd,
        conversion=conversion,
    )
    return _Exposure(evidence=evidence, amount_usd=fields.amount_usd)
