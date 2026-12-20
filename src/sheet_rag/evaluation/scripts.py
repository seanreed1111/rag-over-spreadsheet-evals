"""What a correct model would say for each eval case, played back by `ScriptedModel`.

Each script is the raw text a model would send: the routing decision as `ToolCall` JSON and, when
the tool finds something, the explainer's `DraftAnswer` JSON. Scripts hold routing and wording
only. Values, statuses and citations come from the tools and answer validation, so a passing
case is still earned by the code. A case with a `fault` gets that fault as the call after its
script: KA-6 routes like KA-1, the tool runs, and the explainer call times out (Decision 19).
"""

import json
from typing import Final

from sheet_rag.contracts.models import Case
from sheet_rag.model.scripted import ScriptedFault, ScriptStep


def _lookup(counterparty: str, as_of: str) -> str:
    args = {"counterparty": counterparty, "as_of": as_of}
    return json.dumps({"tool": "lookup_exposures", "args": args})


def _policy(query: str) -> str:
    return json.dumps({"tool": "search_policy", "args": {"query": query}})


def _no_tool(note: str) -> str:
    return json.dumps({"tool": "none", "note": note})


def _draft(explanation: str, *cited: str) -> str:
    return json.dumps(
        {"explanation": explanation, "cited_source_ids": list(cited), "supported": True}
    )


SCRIPTS: Final[dict[str, tuple[str, ...]]] = {
    "KA-1": (
        _lookup("Acme Corp", "2026-12-31"),
        _draft(
            "Acme Corp's exposure on 2026-12-31 is 1,750,000 USD across two rows.",
            "EXP-002",
            "EXP-003",
        ),
    ),
    "KA-2": (
        _lookup("Globex", "2026-12-31"),
        _draft(
            "The 2026-12-31 snapshot is complete and has no exposure rows for Globex.",
            "SNAP-2026-12-31",
        ),
    ),
    "KA-3": (_lookup("Acme Corp", "2026-06-30"),),
    "KA-4": (_lookup("Initech", "2026-12-31"),),
    "KA-5": (
        _policy("amounts stored in thousands reported"),
        _draft(
            "Amounts stored in thousands are multiplied by 1,000 and reported in US dollars.",
            "POL-001",
        ),
    ),
    "KA-6": (_lookup("Acme Corp", "2026-12-31"),),  # then the explainer call times out
    "X-1": (
        _lookup("Initech", "2026-12-31"),
        _draft("Initech's exposure on 2026-12-31 is 800,000 USD.", "EXP-004"),
    ),
    "X-2": (
        _lookup("Acme Corp", "2026-09-30"),
        _draft("Acme Corp's exposure on 2026-09-30 is 1,200,000 USD.", "EXP-001"),
    ),
    "X-3": (_lookup("Hooli", "2026-12-31"),),
    "X-4": (_no_tool("The question gives no date, so no snapshot can be chosen."),),
    "X-5": (
        _policy("collateral haircuts watchlist"),
        _draft("Yes: collateral haircuts apply to the watchlist only.", "POL-003"),
    ),
}


def script_for(case: Case) -> list[ScriptStep]:
    """The case's scripted model outputs; empty (so the run fails visibly) when it has none."""
    steps: list[ScriptStep] = list(SCRIPTS.get(case.case_id, ()))
    if case.fault == "model_timeout":
        steps.append(ScriptedFault(fault="timeout", detail=f"{case.case_id}: scripted timeout"))
    return steps
