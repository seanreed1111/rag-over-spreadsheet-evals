"""Build, write and summarize the eval report (architecture §15.7)."""

import hashlib
import importlib.metadata
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from sheet_rag.contracts.models import CaseResult, EvalReport, FormatRun
from sheet_rag.evaluation.scoring import count_stages

TRACKED_DEPENDENCIES: Final = ("docling", "duckdb", "pydantic")


def build_report(
    run: FormatRun,
    results: Sequence[CaseResult],
    *,
    project_root: Path,
    dataset_dirs: Iterable[Path],
    must_not_ship: Sequence[str] = (),
) -> EvalReport:
    """Assemble the report for one format's eval run."""
    return EvalReport(
        created_at=datetime.now(tz=UTC),
        project_version=importlib.metadata.version("sheet-rag"),
        git_commit=git_commit(project_root),
        dependency_versions={
            name: importlib.metadata.version(name) for name in TRACKED_DEPENDENCIES
        },
        dataset_hash=dataset_hash(dataset_dirs),
        run=run,
        model=answering_model(results),
        stage_counts=count_stages(results),
        cases=list(results),
        must_not_ship=list(must_not_ship),
    )


def answering_model(results: Sequence[CaseResult]) -> str | None:
    """The model id the answers name; several are joined, and None when no answer names one."""
    named = (result.answer.model for result in results)
    models = sorted({model for model in named if model is not None})
    return ", ".join(models) if models else None


def write_report(report: EvalReport, reports_dir: Path) -> Path:
    """Write the report as JSON and return its path."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    stamp = report.created_at.strftime("%Y%m%dT%H%M%S%fZ")
    path = reports_dir / f"eval-{stamp}-{report.run.format}.json"
    path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return path


def summarize(report: EvalReport) -> str:
    """Stage counts with denominators, one per line, the must-not-ship hits and any parity."""
    width = max(len(count.stage) for count in report.stage_counts)
    retrieval = retrieval_of(report)
    shown = "" if retrieval == "bm25" else f", retrieval {retrieval}"  # the default goes unsaid
    lines = [f"format {report.run.format}: {len(report.cases)} cases{shown}"]
    lines += [f"  {count.stage:<{width}}  {count.label}" for count in report.stage_counts]
    lines.append(f"must-not-ship hits: {len(report.must_not_ship)}")
    lines += [f"  {hit}" for hit in report.must_not_ship]
    if report.parity is not None:
        lines.append(report.parity)
    judged = judge_line(report)
    if judged is not None:
        lines.append(judged)
    return "\n".join(lines)


def judge_line(report: EvalReport) -> str | None:
    """How the judge's verdicts came out, or None when no case was judged (§15.8)."""
    results = [case.judge for case in report.cases]
    if all(result is None for result in results):
        return None
    passed = sum(1 for r in results if r is not None and r.passed)
    errors = sum(1 for r in results if r is not None and r.error is not None)
    not_judged = results.count(None)
    failed = len(results) - passed - errors - not_judged
    return (
        f"judge: {passed} pass, {failed} fail, {errors} errors, {not_judged} not judged"
        " (explanations only; not calibrated)"
    )


def retrieval_of(report: EvalReport) -> str:
    """The policy retrieval a run used; a report without settings predates it and used BM25."""
    return report.run.settings.retrieval if report.run.settings is not None else "bm25"


def dataset_hash(dirs: Iterable[Path]) -> str:
    """SHA-256 over every file's relative path and bytes, in sorted path order."""
    digest = hashlib.sha256()
    for directory in dirs:
        for path in sorted(p for p in directory.rglob("*") if p.is_file()):
            digest.update(path.relative_to(directory.parent).as_posix().encode())
            digest.update(b"\0")
            digest.update(path.read_bytes())
            digest.update(b"\0")
    return digest.hexdigest()


def git_commit(project_root: Path) -> str | None:
    """The checked-out commit, read from `.git` without running git; None if unavailable."""
    git_dir = project_root / ".git"
    head_file = git_dir / "HEAD"
    if not head_file.is_file():
        return None
    head = head_file.read_text(encoding="utf-8").strip()
    if not head.startswith("ref: "):
        return head or None
    ref = head.removeprefix("ref: ")
    ref_file = git_dir / ref
    if ref_file.is_file():
        return ref_file.read_text(encoding="utf-8").strip() or None
    return _packed_ref(git_dir / "packed-refs", ref)


def _packed_ref(packed_refs: Path, ref: str) -> str | None:
    if not packed_refs.is_file():
        return None
    for line in packed_refs.read_text(encoding="utf-8").splitlines():
        sha, _, name = line.partition(" ")
        if name == ref:
            return sha
    return None
