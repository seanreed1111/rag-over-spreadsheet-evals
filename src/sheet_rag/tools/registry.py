"""The tool allowlist (architecture §11).

The run loop hands every validated tool call to `run_tool`, which dispatches to the matching tool.
Only the tools in `ToolCall` can be called at all: any other name fails validation before it gets
here. Each tool does its own permission and input checks, so the registry adds none. The registry
also knows where cited sources live (DuckDB tables and the policy index), so answer validation can
check that a cited source exists (§13.1 rule 5) without knowing either.

Policy searches and policy sources go to the `PolicyIndex` the caller passes, always explicitly,
so a run can never search an empty index by accident. Dispatch is async because a vector or
hybrid policy search embeds the query with a network call (Step 75); the exposure lookup and a
BM25 search stay synchronous inside it.
"""

from typing import Final

import duckdb

from sheet_rag.contracts.models import LookupExposuresCall, SearchPolicyCall, ToolResult
from sheet_rag.tools.exposures import lookup_exposures
from sheet_rag.tools.policy_search import PolicyIndex

SOURCE_EXISTS_SQL: Final = (
    "SELECT EXISTS (SELECT 1 FROM exposures WHERE row_id = $source_id) "
    "OR EXISTS (SELECT 1 FROM snapshots WHERE snapshot_id = $source_id)"
)


async def run_tool(
    connection: duckdb.DuckDBPyConnection,
    call: LookupExposuresCall | SearchPolicyCall,
    user_id: str,
    *,
    policy_index: PolicyIndex,
) -> ToolResult:
    """Run the tool the call names, as `user_id`."""
    if isinstance(call, LookupExposuresCall):
        return lookup_exposures(connection, call.args, user_id)
    return await policy_index.find(call.args)


def source_exists(
    connection: duckdb.DuckDBPyConnection,
    source_id: str,
    *,
    policy_index: PolicyIndex,
) -> bool:
    """Whether a source id names a stored exposure row or snapshot, or an indexed policy."""
    if policy_index.has_document(source_id):
        return True
    row = connection.execute(SOURCE_EXISTS_SQL, {"source_id": source_id}).fetchone()
    return row is not None and row[0] is True
