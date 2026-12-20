"""Command-line interface for sheet-rag.

Commands (ingest, inspect, ask, evaluate, fixtures, report) are added lesson by lesson.
"""

import typer

app = typer.Typer(
    name="sheet-rag",
    help="Evaluation-first RAG over spreadsheet and policy data, with citations.",
    no_args_is_help=True,
)


@app.callback()
def main() -> None:
    """Evaluation-first RAG over spreadsheet and policy data, with citations."""
