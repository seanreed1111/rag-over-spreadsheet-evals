"""Write and summarize the ingestion report (architecture §9.5)."""

from pathlib import Path

from sheet_rag.contracts.models import IngestionReport


def write_ingestion_report(report: IngestionReport, reports_dir: Path) -> Path:
    """Write the report as JSON and return its path."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    stamp = report.created_at.strftime("%Y%m%dT%H%M%S%fZ")
    path = reports_dir / f"ingest-{stamp}.json"
    path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return path


def summarize_ingestion(report: IngestionReport) -> str:
    """Rows read and loaded per table, then every finding, one per line."""
    lines = [f"manifest {report.manifest}: {'ok' if report.ok else 'FAILED'}"]
    tables = list(dict.fromkeys([*report.rows_read, *report.rows_loaded]))
    width = max((len(table) for table in tables), default=0)
    lines += [
        f"  {table:<{width}}  read {report.rows_read.get(table, 0)}"
        f"  loaded {report.rows_loaded.get(table, 0)}"
        for table in tables
    ]
    sections = (
        ("dropped duplicate", [location.label for location in report.dropped_duplicates]),
        ("blank line", report.blank_lines),
        ("unit conversion", report.unit_conversions),
        ("normalization", report.normalizations),
        ("warning", report.warnings),
        ("error", report.errors),
    )
    for name, items in sections:
        lines += [f"  {name}: {item}" for item in items]
    return "\n".join(lines)
