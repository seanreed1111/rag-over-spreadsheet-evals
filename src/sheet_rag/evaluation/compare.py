"""Compare two eval reports case by case (architecture §15.7).

The comparison answers "what changed between these runs?": a stage that flipped, a status,
reason or value that changed, a citation added, dropped or moved to another location, and the
run-wide facts (model, counts, must-not-ship hits, parity). It is a pure function over two
`EvalReport`s, so `sheet-rag report` only reads the files and prints the lines. Comparing a CSV
report with an XLSX one shows every citation as moved and nothing else, when the formats agree.
"""

from sheet_rag.contracts.models import CaseResult, Citation, EvalReport, Frozen
from sheet_rag.evaluation.report import retrieval_of


class CaseChange(Frozen):
    """What changed in one case, one line per change."""

    case_id: str
    changes: list[str]


class ReportComparison(Frozen):
    """Every difference between two reports."""

    run_changes: list[str]
    case_changes: list[CaseChange]

    @property
    def unchanged(self) -> bool:
        """No run-wide fact and no case changed."""
        return not self.run_changes and not self.case_changes

    def lines(self) -> list[str]:
        """The comparison as printable lines."""
        if self.unchanged:
            return ["no changes"]
        lines = list(self.run_changes)
        for case in self.case_changes:
            lines.append(f"{case.case_id}:")
            lines += [f"  {change}" for change in case.changes]
        return lines


def compare_reports(old: EvalReport, new: EvalReport) -> ReportComparison:
    """List what differs between an older and a newer report."""
    old_cases = {case.case_id: case for case in old.cases}
    new_cases = {case.case_id: case for case in new.cases}
    case_changes: list[CaseChange] = []
    for case_id in [*old_cases, *(case_id for case_id in new_cases if case_id not in old_cases)]:
        before, after = old_cases.get(case_id), new_cases.get(case_id)
        if before is None:
            changes = ["case added"]
        elif after is None:
            changes = ["case removed"]
        else:
            changes = _case_changes(before, after)
        if changes:
            case_changes.append(CaseChange(case_id=case_id, changes=changes))
    return ReportComparison(run_changes=_run_changes(old, new), case_changes=case_changes)


def _changed(name: str, before: object, after: object) -> list[str]:
    return [] if before == after else [f"{name}: {before} -> {after}"]


def _run_changes(old: EvalReport, new: EvalReport) -> list[str]:
    changes: list[str] = [
        *_changed("format", old.run.format, new.run.format),
        *_changed("model", old.model, new.model),
        *_changed("dataset hash", old.dataset_hash, new.dataset_hash),
        *_changed("retrieval", retrieval_of(old), retrieval_of(new)),
        *_changed("must-not-ship hits", len(old.must_not_ship), len(new.must_not_ship)),
        *_changed("parity", old.parity, new.parity),
    ]
    old_counts = {count.stage: count.label for count in old.stage_counts}
    for count in new.stage_counts:
        changes += _changed(count.stage, old_counts.get(count.stage), count.label)
    return changes


def _case_changes(before: CaseResult, after: CaseResult) -> list[str]:
    old, new = before.answer, after.answer
    changes: list[str] = [
        *_changed("status", old.status.value, new.status.value),
        *_changed("reason", old.reason, new.reason),
        *_changed("value", old.value, new.value),
        *_changed("tool", before.tool, after.tool),
    ]
    old_stages = {stage.stage: stage for stage in before.stages}
    for stage in after.stages:
        was = old_stages.get(stage.stage)
        if was is None or was.passed != stage.passed:
            verdict = "passed" if stage.passed else f"failed ({stage.detail})"
            changes.append(f"stage {stage.stage}: now {verdict}")
    return changes + _citation_changes(old.citations, new.citations)


def _citation_changes(before: list[Citation], after: list[Citation]) -> list[str]:
    old = {citation.source_id: citation for citation in before}
    new = {citation.source_id: citation for citation in after}
    changes = [f"citation dropped: {source}" for source in old if source not in new]
    for source, citation in new.items():
        was = old.get(source)
        if was is None:
            changes.append(f"citation added: {source} at {citation.location_label}")
        elif was.location != citation.location:
            changes.append(
                f"citation {source} moved: {was.location_label} -> {citation.location_label}"
            )
        elif was.quote != citation.quote:
            changes.append(f"citation {source} quote changed")
    return changes
