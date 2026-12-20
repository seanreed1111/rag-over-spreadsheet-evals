"""The tool allowlist (architecture §11).

The run loop hands every validated tool call to `run_tool`, which dispatches to the matching tool.
Only the tools in `ToolCall` can be called at all: any other name fails validation before it gets
here. Each tool does its own permission and input checks, so the registry adds none. The registry
also knows which tables the tools cite, so answer validation can check that a cited source exists
(§13.1 rule 5) without knowing the schema.
"""

from typing import Final

import duckdb

from sheet_rag.contracts.models import LookupExposuresCall, SearchPolicyCall, ToolResult
from sheet_rag.tools.exposures import lookup_exposures

SOURCE_EXISTS_SQL: Final = (
    "SELECT EXISTS (SELECT 1 FROM exposures WHERE row_id = $source_id) "
    "OR EXISTS (SELECT 1 FROM snapshots WHERE snapshot_id = $source_id)"
)


class ToolUnavailableError(Exception):
    """A tool in the allowlist whose implementation arrives in a later lesson."""


def run_tool(
    connection: duckdb.DuckDBPyConnection,
    call: LookupExposuresCall | SearchPolicyCall,
    user_id: str,
) -> ToolResult:
    """Run the tool the call names, as `user_id`."""
    if isinstance(call, LookupExposuresCall):
        return lookup_exposures(connection, call.args, user_id)
    msg = f"{call.tool} arrives in lesson 4"
    raise ToolUnavailableError(msg)


def source_exists(connection: duckdb.DuckDBPyConnection, source_id: str) -> bool:
    """Whether a source id names a stored exposure row or snapshot."""
    row = connection.execute(SOURCE_EXISTS_SQL, {"source_id": source_id}).fetchone()
    return row is not None and row[0] is True
