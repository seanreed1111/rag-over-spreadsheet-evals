# sheet-rag

An evaluation-first tutorial project that answers questions about counterparty credit exposure
from spreadsheet data (CSV or XLSX) and Markdown policy documents, with a citation for every
answer. The design is in [docs/spreadsheet-rag-architecture-v2.md](docs/spreadsheet-rag-architecture-v2.md);
progress is tracked in [docs/steps_log.md](docs/steps_log.md).

## Setup

```bash
uv sync
uv run pytest
uv run ruff check && uv run ruff format --check && uv run ty check
uv run sheet-rag --help
```
