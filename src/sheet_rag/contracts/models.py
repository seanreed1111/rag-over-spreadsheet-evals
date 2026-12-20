"""Every boundary model in sheet-rag (architecture §7).

Data crosses a boundary only as one of these models: source rows, requests, tool calls and
results, citations, answers, eval cases and reports. All use Pydantic v2 and are frozen and
strict about extra fields, so a typo in a field name fails validation instead of being dropped.
"""

from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

SourceFormat = Literal["csv", "xlsx"]
TableName = Literal["exposures", "counterparty_map", "snapshots", "user_desks"]
ToolName = Literal["lookup_exposures", "search_policy", "none"]
Fault = Literal["model_timeout"]


class Frozen(BaseModel):
    """Base for every contract: immutable, and unknown fields are an error."""

    model_config = ConfigDict(extra="forbid", frozen=True)


# --------------------------------------------------------------------------- §7.1 ----


class Status(StrEnum):
    """Outcome of a run."""

    ANSWERED = "answered"  # supported answer with citations
    ABSENT = "absent"  # the source affirmatively shows there is nothing
    UNANSWERED = "unanswered"  # missing, ambiguous, out of scope or not permitted
    FAILED = "failed"  # the run itself broke


class Reason(StrEnum):
    """Why a run is `unanswered` or `failed`."""

    # unanswered
    NO_SNAPSHOT = "no_snapshot"
    UNKNOWN_COUNTERPARTY = "unknown_counterparty"
    AMBIGUOUS_COUNTERPARTY = "ambiguous_counterparty"
    ACCESS_DENIED = "access_denied"
    UNKNOWN_USER = "unknown_user"
    NO_TOOL_APPLIES = "no_tool_applies"
    NO_SUPPORTING_PASSAGE = "no_supporting_passage"
    INVALID_REQUEST = "invalid_request"
    # failed
    MODEL_TIMEOUT = "model_timeout"
    MODEL_ERROR = "model_error"
    INVALID_MODEL_OUTPUT = "invalid_model_output"
    BUDGET_EXCEEDED = "budget_exceeded"
    VALIDATION_FAILED = "validation_failed"
    INGESTION_FAILED = "ingestion_failed"  # the format was not run (Decision 18)


_NEEDS_CITATION = frozenset({Status.ANSWERED, Status.ABSENT})


# --------------------------------------------------------------------------- §7.2 ----


class CsvLocation(Frozen):
    """One line of a CSV file."""

    kind: Literal["csv"] = "csv"
    file: str  # path relative to the project root, e.g. "data/exposures.csv"
    line: Annotated[int, Field(ge=2)]  # line 1 is the header
    raw_text: str  # the original line, byte for byte (no trailing newline)

    @property
    def label(self) -> str:
        """Short human-readable form, e.g. ``data/exposures.csv:3``."""
        return f"{self.file}:{self.line}"


class XlsxLocation(Frozen):
    """A cell range on an XLSX sheet."""

    kind: Literal["xlsx"] = "xlsx"
    file: str
    sheet: str
    cell_range: str  # A1 notation, e.g. "A3:E3"
    cell_values: list[str]  # cell values in column order, as loaded
    provenance_status: Literal["verified", "table_level", "sheet_level"]

    @property
    def label(self) -> str:
        """Short form; names the cell range only once coordinates are verified."""
        if self.provenance_status == "verified":
            return f"{self.file}!{self.sheet}!{self.cell_range}"
        return f"{self.file}!{self.sheet}"


class PolicyLocation(Frozen):
    """A line range of a policy document."""

    kind: Literal["policy"] = "policy"
    file: str  # e.g. "data/policies/POL-001.md"
    line_start: Annotated[int, Field(ge=1)]
    line_end: Annotated[int, Field(ge=1)]

    @model_validator(mode="after")
    def _check_line_order(self) -> Self:
        if self.line_end < self.line_start:
            msg = f"line_end {self.line_end} is before line_start {self.line_start}"
            raise ValueError(msg)
        return self

    @property
    def label(self) -> str:
        """Short form, e.g. ``data/policies/POL-001.md:3-4``."""
        return f"{self.file}:{self.line_start}-{self.line_end}"


Location = Annotated[CsvLocation | XlsxLocation | PolicyLocation, Field(discriminator="kind")]
RowLocation = Annotated[CsvLocation | XlsxLocation, Field(discriminator="kind")]


class Citation(Frozen):
    """A source the answer relies on, with where it is and what it says."""

    source_id: str  # EXP-002, SNAP-2026-12-31, POL-001
    location: Location
    quote: str  # retrieved text: the raw line, the joined cells, or the sentence

    @property
    def location_label(self) -> str:
        """Where the cited text is, e.g. ``data/exposures.csv:3``."""
        return self.location.label


# --------------------------------------------------------------------------- §7.3 ----


class SourceRow(Frozen):
    """One raw row from a loader, the same shape for CSV and XLSX."""

    table: TableName
    values: dict[str, str]  # raw string values keyed by logical column name
    location: RowLocation


class PolicyChunk(Frozen):
    """One sentence of a policy document, with the citation that points at it (§8.5)."""

    chunk_id: Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]+#s[1-9][0-9]*$")]  # POL-003#s1
    citation: Citation  # source_id: the document id; quote: the exact sentence

    @model_validator(mode="after")
    def _check_policy_citation(self) -> Self:
        if not isinstance(self.citation.location, PolicyLocation):
            msg = f"{self.chunk_id}: a policy chunk needs a policy location"
            raise ValueError(msg)  # noqa: TRY004 - pydantic reports ValueError, not TypeError
        if self.chunk_id.partition("#")[0] != self.citation.source_id:
            msg = f"{self.chunk_id}: chunk id does not belong to {self.citation.source_id}"
            raise ValueError(msg)
        return self

    @property
    def text(self) -> str:
        """The sentence, as searched and quoted."""
        return self.citation.quote


# --------------------------------------------------------------------------- §7.4 ----


class Request(Frozen):
    """A user's question."""

    question: Annotated[str, Field(min_length=3, max_length=500)]
    user_id: Annotated[str, Field(pattern=r"^[a-z0-9_-]{1,32}$")]


class LookupExposuresArgs(Frozen):
    """Arguments for `lookup_exposures`."""

    counterparty: Annotated[str, Field(min_length=1, max_length=80)]
    as_of: date


class SearchPolicyArgs(Frozen):
    """Arguments for `search_policy`."""

    query: Annotated[str, Field(min_length=2, max_length=200)]


class LookupExposuresCall(Frozen):
    """The router chose `lookup_exposures`."""

    tool: Literal["lookup_exposures"]
    args: LookupExposuresArgs


class SearchPolicyCall(Frozen):
    """The router chose `search_policy`."""

    tool: Literal["search_policy"]
    args: SearchPolicyArgs


class NoToolCall(Frozen):
    """The router found no tool that applies."""

    tool: Literal["none"]
    note: Annotated[str, Field(max_length=300)]


# The allowlist at the schema level: any other tool name fails validation before anything runs.
ToolCall = Annotated[
    LookupExposuresCall | SearchPolicyCall | NoToolCall,
    Field(discriminator="tool"),
]


class Evidence(Frozen):
    """One piece of evidence a tool found, with its citation."""

    source_id: str
    kind: Literal["exposure_row", "snapshot", "policy_passage"]
    citation: Citation
    amount_usd: Decimal | None = None  # converted amount, exposure rows only
    conversion: str | None = None  # e.g. "250 USD_THOUSANDS x 1000"


class ToolResult(Frozen):
    """What a tool returned, computed entirely in code."""

    tool: Literal["lookup_exposures", "search_policy"]
    finding: Literal["found", "absent", "unanswered"]
    reason: Reason | None = None
    evidence: list[Evidence] = Field(default_factory=list)
    total_usd: Decimal | None = None
    sql: str | None = None
    sql_params: dict[str, str] = Field(default_factory=dict)


# --------------------------------------------------------------------------- §7.5 ----


class DraftAnswer(Frozen):
    """What the explainer model may return."""

    explanation: Annotated[str, Field(min_length=1, max_length=1200)]
    cited_source_ids: list[str] = Field(default_factory=list, max_length=20)
    supported: bool  # policy questions: does the passage answer the question?


class Answer(Frozen):
    """The final answer. Status, value, unit and citations come from code."""

    run_id: str
    status: Status
    value: Decimal | None = None
    unit: Literal["USD"] | None = None
    explanation: str = ""
    citations: list[Citation] = Field(default_factory=list)
    reason: Reason | None = None
    model: str | None = None  # exact model id used

    @model_validator(mode="after")
    def _check_status_rules(self) -> Self:
        if self.status in _NEEDS_CITATION:
            if not self.citations:
                msg = f"a {self.status} answer needs at least one citation"
                raise ValueError(msg)
            if self.reason is not None:
                msg = f"a {self.status} answer must not have a reason"
                raise ValueError(msg)
        elif self.reason is None:
            msg = f"an {self.status} answer needs a reason"
            raise ValueError(msg)
        if self.value is not None and self.status is not Status.ANSWERED:
            msg = f"only an answered answer may have a value, not {self.status}"
            raise ValueError(msg)
        return self


# --------------------------------------------------------------------------- §7.6 ----


class ModelCallRecord(Frozen):
    """One model call in a run, for the trace and for replay (§12.3, §19).

    `attempts` counts the client's retries of this call; `raw_text` is the reply exactly as
    returned, so the run can be played back through a scripted model. The token counts are
    None when the client did not report them, as a scripted model does not.
    """

    kind: Literal["route", "explain"]
    model: str
    attempts: Annotated[int, Field(ge=1)]
    latency_ms: Annotated[float, Field(ge=0)]
    status_code: int | None = None
    prompt_tokens: Annotated[int, Field(ge=0)] | None = None
    completion_tokens: Annotated[int, Field(ge=0)] | None = None
    total_tokens: Annotated[int, Field(ge=0)] | None = None
    repair: bool  # the call was a re-ask with a validation error
    raw_text: str


class RunRecord(Frozen):
    """Everything one run produced, for scoring: the answer and what led to it."""

    answer: Answer
    tool_call: ToolCall | None = None  # None: the run never got a valid routing decision
    tool_result: ToolResult | None = None  # None: no tool ran
    model_calls: Annotated[int, Field(ge=0)] = 0  # every attempt, retries included
    calls: list[ModelCallRecord] = Field(default_factory=list)  # in the order they were made
    schema_valid: bool = True  # every model output validated without exhausting repairs
    latency_ms: Annotated[float, Field(ge=0)] = 0.0


class CaseExpectation(Frozen):
    """One row of `evals/case_expectations.csv`."""

    case_id: str
    expected_reason: Reason | None
    expected_tool: ToolName
    expected_locations: list[str]  # logical rows, e.g. "exposures:EXP-002", "POL-001:3-4"
    fault: Fault | None


class Case(Frozen):
    """One evaluation case: a known answer or extra case merged with its expectation."""

    case_id: str
    question: str
    user_id: str
    expected_status: Status
    expected_value: Decimal | None
    expected_sources: list[str]
    why: str
    expected_reason: Reason | None
    expected_tool: ToolName
    expected_locations: list[str]
    fault: Fault | None

    @model_validator(mode="after")
    def _check_consistency(self) -> Self:
        needs_reason = self.expected_status not in _NEEDS_CITATION
        if needs_reason != (self.expected_reason is not None):
            msg = f"{self.case_id}: status {self.expected_status} and reason disagree"
            raise ValueError(msg)
        if self.expected_value is not None and self.expected_status is not Status.ANSWERED:
            msg = f"{self.case_id}: only an answered case may expect a value"
            raise ValueError(msg)
        return self


class Stage(StrEnum):
    """The stages every case is scored on (§15.2)."""

    PARSE = "parse"
    ROUTE = "route"
    RETRIEVAL = "retrieval"
    STATUS = "status"
    REASON = "reason"
    VALUE = "value"
    CITATIONS = "citations"
    CITATION_VERIFIED = "citation_verified"
    SCHEMA_VALID = "schema_valid"
    COMPLETED = "completed"


class StageResult(Frozen):
    """Whether one case passed one stage, and why."""

    stage: Stage
    passed: bool
    detail: str = ""


class JudgeVerdict(Frozen):
    """The LLM judge's reply (§15.8): explanation quality only, never numbers or citations."""

    verdict: Literal["pass", "fail"]
    reason: Annotated[str, Field(min_length=1, max_length=500)]


class JudgeResult(Frozen):
    """One judged answer: a verdict, or the error that kept it from one. An error never passes."""

    verdict: JudgeVerdict | None = None
    error: str | None = None
    model: str | None = None  # the model id that judged, when a reply came back

    @model_validator(mode="after")
    def _verdict_or_error(self) -> Self:
        if (self.verdict is None) == (self.error is None):
            msg = "a judge result has either a verdict or an error"
            raise ValueError(msg)
        return self

    @property
    def passed(self) -> bool:
        """True only for a `pass` verdict."""
        return self.verdict is not None and self.verdict.verdict == "pass"


class CaseResult(Frozen):
    """One case's full result: the answer with its citations, and every stage."""

    case_id: str
    format: SourceFormat
    answer: Answer
    tool: ToolName | None
    evidence_source_ids: list[str]
    stages: list[StageResult]
    failure_label: str | None  # set only when the value is wrong (§15.6)
    model_calls: int
    latency_ms: float
    judge: JudgeResult | None = None  # §15.8, apart from the stages: never changes a score


class StageCount(Frozen):
    """Passes out of total for one stage; reported as a count, never a percentage."""

    stage: Stage
    passed: int
    total: int

    @property
    def label(self) -> str:
        """``passed/total``, e.g. ``10/11``."""
        return f"{self.passed}/{self.total}"


class IngestionReport(Frozen):
    """What ingesting one manifest found (§9.5)."""

    created_at: datetime
    manifest: str
    detected_formats: dict[str, SourceFormat] = Field(default_factory=dict)
    docling_version: str | None = None
    rows_read: dict[str, int] = Field(default_factory=dict)  # data records read per table
    rows_loaded: dict[str, int] = Field(default_factory=dict)  # rows kept after validation
    dropped_duplicates: list[RowLocation] = Field(default_factory=list)
    blank_lines: list[str] = Field(default_factory=list)  # location labels of skipped lines
    unit_conversions: list[str] = Field(default_factory=list)
    normalizations: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    file_hashes: dict[str, str] = Field(default_factory=dict)

    @property
    def ok(self) -> bool:
        """True when ingestion reported no errors."""
        return not self.errors


class EvalSettings(Frozen):
    """The settings one eval run used (§15.7): the model asked for, the budgets, retrieval."""

    live: bool  # False: the per-case scripts stood in for the model
    requested_model: str | None  # the configured model id; None for the scripted eval
    max_model_calls: Annotated[int, Field(ge=1)]
    max_repairs: Annotated[int, Field(ge=0)]
    run_timeout_s: Annotated[float, Field(gt=0)]
    request_timeout_s: Annotated[float, Field(gt=0)]
    max_retries: Annotated[int, Field(ge=0)]
    policy_top_k: Annotated[int, Field(ge=1)]
    policy_min_score: float
    retrieval: Literal["bm25", "vector", "hybrid"] = "bm25"  # reports before Step 76 used BM25


class FormatRun(Frozen):
    """What one eval run used: format, manifest, ingestion outcome and settings."""

    format: SourceFormat
    manifest: str | None = None
    ingestion: IngestionReport | None = None  # None: nothing was ingested
    settings: EvalSettings | None = None

    @property
    def parse_ok(self) -> bool:
        """True when ingestion ran and reported no errors."""
        return self.ingestion is not None and self.ingestion.ok


class EvalReport(Frozen):
    """One eval run over every case in one format (§15.7)."""

    created_at: datetime
    project_version: str
    git_commit: str | None
    dependency_versions: dict[str, str]
    dataset_hash: str
    run: FormatRun
    model: str | None  # the model id(s) the answers name, as returned by the API
    stage_counts: list[StageCount]
    cases: list[CaseResult]
    must_not_ship: list[str] = Field(default_factory=list)
    parity: str | None = None
