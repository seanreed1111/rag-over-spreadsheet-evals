"""The `search_policy` tool (architecture §11.2), stubbed until lesson 4.

There is no policy index yet, so no passage can score above the threshold. The stub returns what
the real tool returns in that case: `unanswered` with `no_supporting_passage` and no evidence.
Lesson 4 replaces the body with BM25 over sentence chunks and keeps the signature.
"""

from sheet_rag.contracts.models import Reason, SearchPolicyArgs, ToolResult


def search_policy(args: SearchPolicyArgs) -> ToolResult:
    """Find policy passages for the query; the stub never finds one."""
    del args  # no index to search until lesson 4
    return ToolResult(
        tool="search_policy", finding="unanswered", reason=Reason.NO_SUPPORTING_PASSAGE
    )
