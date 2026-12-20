> [!WARNING]
> **Deprecated.** This document is superseded by
> [spreadsheet-rag-architecture-v2.md](spreadsheet-rag-architecture-v2.md), which is the current
> version. It is kept for reference only; do not build from it.

https://chatgpt.com/share/6b27dfeb-b70c-83ea-9c7d-18e710a2eda2?ogimg=cif1


I can provide the Markdown document, including a clickable table of contents, but I can’t attach a verified downloadable `.md` file in this session because the file-generation tool is unavailable.

I also don’t have the full text of the earlier specification available verbatim—only its architecture and requirements. I can reconstruct it as a complete, standalone Markdown document rather than pretend I’m reproducing the original exactly.

You can save it as `spreadsheet-rag-architecture.md`.

### Spreadsheet RAG: Reference Architecture and Implementation Plan

### Table of Contents

-   Project Overview
-   Goals and Non-Goals
-   Architecture
-   Technology Stack
-   Repository Structure
-   Document Ingestion with Docling
-   Data Extraction and Normalization
-   Data Models
-   Provenance and Evidence
-   DuckDB Storage Design
-   Semantic Indexing
-   Retrieval and Query Processing
-   Numerical Analysis and SQL Execution
-   Answer Generation
-   Evaluation-First Design
-   Evaluation Dataset
-   Testing Strategy
-   CLI Design
-   Configuration
-   Error Handling and Observability
-   Security and Reliability
-   Implementation Roadmap
-   Definition of Done
-   Coding-Agent Instructions

### 1. Project Overview

Build an evaluation-first Retrieval-Augmented Generation (RAG) application for Excel workbooks.

The application must answer questions about spreadsheet contents using two complementary approaches:

-   Structured retrieval: DuckDB SQL for filtering, aggregation, grouping, sorting, counting, and numerical calculations.
-   Semantic retrieval: Embedding-based retrieval for finding relevant descriptions, notes, explanations, business context, and narrative information.

The system must preserve evidence and provenance so that answers can be traced back to their source workbook, worksheet, table, and rows wherever possible.

The ingestion pipeline must use Docling’s native XLSX parsing capabilities. It must not convert workbooks into Markdown as an intermediate representation.

The project should be built around measurable quality, not merely a working demonstration. Evaluation datasets and automated tests should be developed alongside the ingestion and retrieval components.

### 2. Goals and Non-Goals

### Goals

-   Ingest `.xlsx` workbooks through Docling.
-   Preserve worksheet and table structure.
-   Extract typed values from spreadsheet content.
-   Store structured data in DuckDB.
-   Build a semantic index for contextual retrieval.
-   Route numerical questions to SQL.
-   Route contextual questions to semantic retrieval.
-   Support hybrid questions requiring both approaches.
-   Preserve source evidence and provenance.
-   Generate answers with traceable supporting evidence.
-   Evaluate parsing, retrieval, numerical correctness, and answer quality.
-   Support repeatable ingestion and evaluation.

### Non-Goals

The initial implementation does not need to:

-   Reproduce Excel’s full calculation engine.
-   Preserve every visual formatting feature.
-   Edit or write back to workbooks.
-   Support arbitrary spreadsheet macros.
-   Execute formulas or macros from untrusted workbooks.
-   Build a general-purpose BI platform.
-   Rely on an LLM to perform arithmetic that SQL can perform deterministically.

### 3. Architecture

                       Excel Workbooks
                             |
                             v
                    Docling XLSX Parser
                             |
                             v
                    Native Document Model
                             |
                             v
                  Structured Extraction Layer
                             |
                 +-----------+-----------+
                 |                       |
                 v                       v
           Typed Data Model        Semantic Documents
                 |                       |
                 v                       v
              DuckDB                Embedding Model
                 |                       |
                 v                       v
          Structured Retrieval     Vector Database
                 |                       |
                 +-----------+-----------+
                             |
                             v
                      Query Router
                             |
                 +-----------+-----------+
                 |           |           |
                 v           v           v
                SQL      Semantic      Hybrid
              Retrieval   Retrieval   Retrieval
                 |           |           |
                 +-----------+-----------+
                             |
                             v
                       Evidence Layer
                             |
                             v
                      Answer Generation
                             |
                             v
                     Citation Validation
                             |
                             v
                      Final Answer
                             |
                             v
                      Evaluation Suite

### Architectural principle

The LLM should interpret questions, help identify relevant information, and communicate results. It should not replace deterministic computation.

For example:

-   “What is the total revenue for 2025?” → SQL.
-   “What does the operations team say about delivery delays?” → Semantic retrieval.
-   “Which region had the highest revenue, and what explains its performance?” → Hybrid retrieval.

### 4. Technology Stack

Component

Recommended technology

Language

Python 3.11+

Spreadsheet parsing

Docling

Data validation

Pydantic 2

Structured storage

DuckDB

Semantic storage

ChromaDB or equivalent adapter

Embeddings

Provider abstraction

LLM

Provider abstraction

Evaluation

DeepEval

Unit/integration testing

pytest

CLI

Typer

Configuration

python-dotenv

Logging

Python logging

Package management

uv or pip

### Important constraints

-   Use Docling’s native XLSX parsing.
-   Do not export spreadsheets to Markdown as an ingestion step.
-   Do not use pandas.
-   Do not directly import or use openpyxl in application code.
-   DuckDB must perform structured numerical calculations.
-   Every answer must be supported by collected evidence.
-   Keep embedding and LLM providers replaceable.

Docling may use other libraries internally as implementation details. The application itself should use Docling’s public API rather than bypassing it.

Pin dependency versions and verify compatibility in the project environment.

### 5. Repository Structure

    spreadsheet-rag/
    │
    ├── README.md
    ├── pyproject.toml
    ├── .env.example
    ├── .gitignore
    │
    ├── data/
    │   ├── raw/
    │   │   ├── sales_workbook.xlsx
    │   │   ├── finance_workbook.xlsx
    │   │   └── operations_workbook.xlsx
    │   │
    │   └── evaluation/
    │       ├── questions.jsonl
    │       └── expected_results.jsonl
    │
    ├── artifacts/
    │   ├── duckdb/
    │   ├── vector_store/
    │   ├── ingestion_reports/
    │   └── evaluation_reports/
    │
    ├── src/
    │   └── spreadsheet_rag/
    │       ├── __init__.py
    │       ├── config.py
    │       ├── cli.py
    │       │
    │       ├── ingestion/
    │       │   ├── __init__.py
    │       │   ├── docling_parser.py
    │       │   ├── workbook_extractor.py
    │       │   ├── table_extractor.py
    │       │   ├── type_inference.py
    │       │   └── ingestion_service.py
    │       │
    │       ├── models/
    │       │   ├── __init__.py
    │       │   ├── workbook.py
    │       │   ├── worksheet.py
    │       │   ├── table.py
    │       │   ├── cell.py
    │       │   ├── row.py
    │       │   └── evidence.py
    │       │
    │       ├── storage/
    │       │   ├── __init__.py
    │       │   ├── duckdb_store.py
    │       │   ├── vector_store.py
    │       │   └── repository.py
    │       │
    │       ├── indexing/
    │       │   ├── __init__.py
    │       │   ├── document_builder.py
    │       │   ├── chunking.py
    │       │   └── embedding_service.py
    │       │
    │       ├── retrieval/
    │       │   ├── __init__.py
    │       │   ├── query_classifier.py
    │       │   ├── semantic_retriever.py
    │       │   ├── structured_retriever.py
    │       │   ├── hybrid_retriever.py
    │       │   └── evidence_collector.py
    │       │
    │       ├── query/
    │       │   ├── __init__.py
    │       │   ├── query_service.py
    │       │   ├── sql_generator.py
    │       │   ├── sql_validator.py
    │       │   ├── answer_generator.py
    │       │   └── answer_validator.py
    │       │
    │       ├── evaluation/
    │       │   ├── __init__.py
    │       │   ├── dataset_loader.py
    │       │   ├── retrieval_metrics.py
    │       │   ├── numerical_metrics.py
    │       │   ├── deepeval_runner.py
    │       │   └── report_generator.py
    │       │
    │       └── utils/
    │           ├── __init__.py
    │           ├── hashing.py
    │           ├── logging.py
    │           └── identifiers.py
    │
    ├── tests/
    │   ├── unit/
    │   ├── integration/
    │   ├── ingestion/
    │   ├── retrieval/
    │   ├── evaluation/
    │   └── fixtures/
    │
    └── scripts/
        ├── ingest.py
        ├── evaluate.py
        └── create_test_workbooks.py

### 6. Document Ingestion with Docling

### 6.1 Ingestion workflow

-   Accept an XLSX file path.
-   Calculate a content hash.
-   Check whether the workbook has already been ingested.
-   Initialize Docling’s document converter with XLSX support.
-   Convert the workbook.
-   Access the native `DoclingDocument`.
-   Inspect document items and table structures.
-   Extract tables and their cells.
-   Associate tables with worksheets where the parser provides reliable information.
-   Normalize and type values.
-   Construct provenance metadata.
-   Persist structured data in DuckDB.
-   Create semantic documents.
-   Embed and store semantic documents.
-   Generate an ingestion report.

### 6.2 Native Docling representation

The implementation should use the native Docling document model.

Important concepts include:

-   `DoclingDocument`
-   `TableItem`
-   `TableData`
-   `TableCell`
-   `TableData.grid`
-   `num_rows`
-   `num_cols`
-   `table_cells`

The implementation must inspect the actual installed Docling version and verify its public API before writing extraction code.

### 6.3 Critical parser verification

Do not assume that Docling table row and column offsets correspond directly to Excel worksheet coordinates.

Build a parser inspection script that verifies:

-   How worksheet names are represented.
-   How tables are associated with worksheets.
-   Whether cell positions are zero-based or one-based.
-   Whether coordinates are table-relative or worksheet-relative.
-   Whether blank cells are retained.
-   How merged cells are represented.
-   How formulas are represented.
-   Whether cached formula results are available.
-   How number formats are represented.
-   How source provenance is exposed.

Record these findings in a parser compatibility report.

### 6.4 Preserve parser limitations

If the parser cannot establish a precise cell reference, do not invent one.

Use a provenance status such as:

-   `verified`
-   `table_level`
-   `worksheet_level`
-   `document_level`
-   `unavailable`

This prevents fabricated Excel coordinates from appearing in citations.

### 7. Data Extraction and Normalization

### 7.1 Table extraction

For every extracted table:

-   Identify its source workbook.
-   Identify its worksheet if possible.
-   Assign a stable table identifier.
-   Preserve its original row and column structure.
-   Extract cell values.
-   Preserve source information.
-   Determine whether a row is a header.
-   Identify empty and duplicate headers.
-   Infer data types.

### 7.2 Header normalization

Headers should be normalized for SQL use while retaining their original labels.

Example:

Original header

Normalized header

Sales Region

sales_region

Total Revenue ($)

total_revenue

Order Date

order_date

Customer ID

customer_id

Keep both values:

    original_header = "Total Revenue ($)"
    normalized_header = "total_revenue"

### 7.3 Type inference

Support:

-   String
-   Integer
-   Decimal
-   Float
-   Boolean
-   Date
-   Datetime
-   Currency
-   Percentage
-   Null
-   Unknown

Do not assume that a column is numeric simply because most of its values are numeric.

For example, a column containing `"1,250"`, `"1,300"`, and `"N/A"` requires deliberate normalization.

Store the original value and the normalized value separately where appropriate.

### 7.4 Numeric precision

Use decimal arithmetic for financial values.

Avoid silently converting monetary amounts into binary floating-point values.

Preserve the original representation when a normalized value is generated.

### 8. Data Models

Use Pydantic models for validation and consistent serialization.

### Workbook

    class Workbook:
        workbook_id: str
        filename: str
        file_hash: str
        source_path: str
        ingestion_timestamp: datetime
        parser_version: str

### Worksheet

    class Worksheet:
        worksheet_id: str
        workbook_id: str
        name: str
        position: int

### Table

    class SpreadsheetTable:
        table_id: str
        workbook_id: str
        worksheet_id: str | None
        name: str
        row_count: int
        column_count: int
        headers: list[str]

### Cell

    class SpreadsheetCell:
        cell_id: str
        table_id: str
        row_index: int
        column_index: int
        original_value: object | None
        normalized_value: object | None
        inferred_type: str
        source_reference: str | None

### Row

    class SpreadsheetRow:
        row_id: str
        table_id: str
        row_index: int
        values: dict[str, object]

### Evidence

    class Evidence:
        evidence_id: str
        workbook_id: str
        worksheet_id: str | None
        table_id: str | None
        row_ids: list[str]
        source_reference: str | None
        evidence_type: str
        content: str

These are conceptual schemas. Implement them as actual Pydantic models with explicit validation, serialization, and field constraints.

### 9. Provenance and Evidence

Provenance is a core architectural requirement.

Every extracted value and generated answer should be traceable to its source to the extent supported by the parser.

### Provenance hierarchy

    Workbook
      └── Worksheet
            └── Table
                  └── Row
                        └── Cell

### Provenance fields

Each evidence record should contain:

-   Workbook ID.
-   Original filename.
-   Worksheet name.
-   Table ID.
-   Row ID.
-   Column name.
-   Original value.
-   Normalized value.
-   Source coordinate, if verified.
-   Provenance confidence/status.

### Aggregation evidence

For SQL calculations, preserve:

-   SQL statement.
-   SQL parameters.
-   Result.
-   Contributing row IDs, where practical.
-   Table IDs.
-   Metric definition.
-   Filters applied.

Example:

    {
      "evidence_type": "aggregation",
      "metric": "total_revenue",
      "sql": "SELECT SUM(revenue) FROM sales",
      "parameters": {},
      "result": "125000.00",
      "table_id": "sales_table",
      "row_ids": ["row_001", "row_002"]
    }

For large aggregations, avoid storing enormous lists of row IDs in the answer payload. Use an evidence reference and preserve the detailed lineage in storage.

### 10. DuckDB Storage Design

DuckDB is the primary structured query engine.

Suggested tables:

### `workbooks`

Stores workbook-level metadata.

### `worksheets`

Stores worksheet metadata.

### `spreadsheet_tables`

Stores extracted table metadata.

### `spreadsheet_rows`

Stores normalized rows.

### `spreadsheet_cells`

Stores cell-level values and provenance.

### `table_schemas`

Stores original and normalized column names and inferred types.

### `ingestion_runs`

Stores ingestion status, timestamps, parser version, and errors.

### `evidence_records`

Stores source and calculation evidence.

### Storage principles

-   Use stable IDs.
-   Preserve original values.
-   Preserve normalized values.
-   Keep source metadata separate from business data.
-   Make ingestion idempotent.
-   Avoid creating a new copy of the same workbook on every run.
-   Track schema changes between workbook versions.

For structured querying, create table representations with normalized column names and appropriate SQL types.

Do not make the LLM responsible for converting spreadsheet rows into SQL tables.

### 11. Semantic Indexing

Semantic retrieval should complement DuckDB, not replace it.

### What to embed

Recommended semantic documents:

-   Workbook summaries.
-   Worksheet summaries.
-   Table descriptions.
-   Row-level documents.
-   Narrative notes.
-   Explanatory text.
-   Business definitions.
-   Relevant header and column descriptions.

Avoid blindly embedding every individual cell. Cell-level embeddings often add noise without providing useful context.

### Example row document

    Workbook: sales_workbook.xlsx
    Worksheet: Regional Sales
    Table: sales
    
    Region: North
    Product: Product A
    Revenue: 12500.00
    Order Date: 2025-03-10
    Customer Segment: Enterprise

### Metadata

Each semantic document should include:

-   `workbook_id`
-   `worksheet_id`
-   `table_id`
-   `row_id`
-   `document_type`
-   `embedding_model`
-   `embedding_version`
-   `ingestion_version`

### Indexing requirements

-   Support incremental indexing.
-   Detect changed source workbooks.
-   Avoid duplicate documents.
-   Track embedding model versions.
-   Support deletion and replacement of stale documents.

### 12. Retrieval and Query Processing

### 12.1 Query classification

Classify user questions into:

-   `structured`
-   `semantic`
-   `hybrid`

Examples:

Question

Classification

What was total revenue?

Structured

What does the report say about delays?

Semantic

Which region performed best and why?

Hybrid

How many orders were placed in March?

Structured

What risks are described in the notes?

Semantic

The classifier should return a structured object rather than an informal text label.

### 12.2 Metric resolution

Before generating SQL, resolve metric names to actual schema fields.

For example:

-   Revenue → `sales.revenue`
-   Sales amount → `sales.revenue`
-   Number of orders → `COUNT(DISTINCT order_id)`

Use a metric catalog or schema metadata.

Do not assume that similar business terms always map to the same column.

### 12.3 Structured retrieval

Workflow:

-   Retrieve relevant schema metadata.
-   Identify relevant tables.
-   Resolve requested metrics.
-   Generate SQL.
-   Validate SQL.
-   Execute using DuckDB.
-   Collect calculation evidence.
-   Return the result and provenance.

### 12.4 Semantic retrieval

Workflow:

-   Embed the query.
-   Search the vector index.
-   Apply workbook and worksheet filters if relevant.
-   Retrieve top-k documents.
-   Rerank if appropriate.
-   Collect source metadata.
-   Return relevant context.

### 12.5 Hybrid retrieval

For hybrid questions:

-   Execute the structured calculation.
-   Retrieve supporting narrative context.
-   Combine the results in an evidence object.
-   Generate an answer grounded in both.

Example question:

“Which region had the highest revenue, and what explains its performance?”

Structured retrieval identifies the leading region.

Semantic retrieval finds narrative material discussing the region.

The final answer combines both, clearly distinguishing measured results from explanatory statements.

### 13. Numerical Analysis and SQL Execution

Numerical correctness is one of the most important requirements.

### SQL execution rules

-   Use read-only access where practical.
-   Validate generated SQL.
-   Restrict queries to approved tables.
-   Block destructive statements.
-   Apply execution timeouts.
-   Limit returned rows.
-   Use parameterized queries.
-   Record the executed SQL and parameters.

### Supported operations

-   SUM
-   AVG
-   MIN
-   MAX
-   COUNT
-   COUNT DISTINCT
-   GROUP BY
-   ORDER BY
-   Filtering
-   Date ranges
-   Joins
-   Percentages
-   Ratios
-   Ranking
-   Period-over-period comparisons

### Numerical answer evidence

Every calculated answer should include:

-   Metric definition.
-   Source table.
-   SQL expression.
-   Filters.
-   Result.
-   Units.
-   Relevant evidence references.

The LLM should format the result, not recalculate it.

### 14. Answer Generation

The answer generator receives:

-   Original question.
-   Query classification.
-   Structured results.
-   Semantic results.
-   Evidence records.
-   Relevant schema metadata.

### Answer requirements

-   Answer the question directly.
-   Do not invent facts.
-   Distinguish calculations from narrative explanations.
-   Include source citations.
-   State units.
-   Explain assumptions.
-   Indicate missing or ambiguous information.
-   Abstain when evidence is insufficient.

### Citation example

    The North region had the highest revenue at $125,000.
    
    Source:
    - Workbook: sales_workbook.xlsx
    - Worksheet: Regional Sales
    - Table: sales
    - Calculation: SUM(revenue)

Citations should link to evidence identifiers and, where verified, spreadsheet coordinates.

### Answer validation

Before returning the response, validate:

-   Every numerical claim has calculation evidence.
-   Every contextual claim has supporting semantic evidence.
-   Every citation references an existing evidence record.
-   The answer does not claim unsupported precision.
-   The answer does not contradict the retrieved data.

### 15. Evaluation-First Design

Evaluation must be built into the architecture from the beginning.

Do not wait until the entire RAG application is complete.

Evaluate these layers independently:

Layer

What to measure

Parsing

Correct workbook and table extraction

Structure

Correct headers, rows, and columns

Types

Correct type inference

Provenance

Correct source references

Structured retrieval

Correct SQL result

Semantic retrieval

Relevant document retrieval

Hybrid retrieval

Correct combination of sources

Answer generation

Faithfulness and relevance

End-to-end

Correct final answer

### DeepEval

Use DeepEval for LLM-oriented evaluation.

Potential metrics include:

-   Faithfulness.
-   Answer relevancy.
-   Contextual relevancy.
-   Contextual precision.
-   Contextual recall.

Use deterministic pytest assertions for numerical correctness and parsing. Do not rely on LLM-as-judge metrics to verify arithmetic.

### Evaluation reports

Each evaluation run should record:

-   Timestamp.
-   Git commit or version.
-   Dependency versions.
-   Dataset version.
-   Embedding model.
-   LLM model.
-   Retrieval parameters.
-   Individual test results.
-   Aggregate metrics.
-   Failed examples.

### 16. Evaluation Dataset

Create synthetic workbooks with known expected answers.

### Workbook 1: Sales

`sales_workbook.xlsx`

Suggested worksheets:

-   Regional Sales.
-   Product Performance.
-   Customer Orders.
-   Sales Notes.

### Workbook 2: Finance

`finance_workbook.xlsx`

Suggested worksheets:

-   Monthly Revenue.
-   Expenses.
-   Budget vs Actual.
-   Financial Commentary.

### Workbook 3: Operations

`operations_workbook.xlsx`

Suggested worksheets:

-   Delivery Performance.
-   Inventory.
-   Supplier Performance.
-   Operations Notes.

### Question categories

Create at least 30 initial questions.

Category

Example

Aggregation

What was total revenue?

Filtering

What was revenue in the North region?

Ranking

Which product generated the most revenue?

Date filtering

How many orders were placed in March?

Comparison

Which region had the largest increase?

Semantic

What problems are described in the operations notes?

Hybrid

Which region performed best and why?

Provenance

Which worksheet contains the relevant data?

Ambiguity

Which revenue measure should be used?

Missing data

Is there enough information to answer?

### Difficult parser cases

Include:

-   Blank rows.
-   Blank columns.
-   Duplicate headers.
-   Missing headers.
-   Merged headers.
-   Numeric values stored as text.
-   Date values.
-   Currency values.
-   Percentages.
-   Nulls.
-   Formula cells.
-   Formula cells without cached results.
-   Hidden worksheets, where supported.
-   Multiple tables on one worksheet.
-   Tables with different schemas.
-   Special characters in headers.

Expected results should be independently verified and stored separately from the system’s generated answers.

### 17. Testing Strategy

### Unit tests

Test:

-   Header normalization.
-   Type inference.
-   Value normalization.
-   Stable ID generation.
-   Provenance construction.
-   SQL validation.
-   Query classification.
-   Evidence validation.

### Ingestion tests

Test:

-   Workbook conversion.
-   Worksheet identification.
-   Table extraction.
-   Row and cell extraction.
-   Blank-cell handling.
-   Merged-cell handling.
-   Duplicate headers.
-   Formula behavior.
-   Source coordinate accuracy.

### Retrieval tests

Test:

-   Structured retrieval.
-   Semantic retrieval.
-   Hybrid retrieval.
-   Metadata filtering.
-   Ranking.
-   Evidence collection.

### Numerical tests

Test exact results for:

-   Sums.
-   Averages.
-   Counts.
-   Percentages.
-   Ratios.
-   Date filters.
-   Grouped calculations.
-   Rankings.

### End-to-end tests

Run questions against the synthetic workbooks and compare:

-   Expected answer.
-   Actual answer.
-   Expected evidence.
-   Actual evidence.
-   Numerical correctness.
-   Citation correctness.

### 18. CLI Design

Use Typer to expose repeatable commands.

Example:

    spreadsheet-rag ingest data/raw/sales_workbook.xlsx

    spreadsheet-rag ingest-all data/raw/

    spreadsheet-rag ask "What was total revenue?"

    spreadsheet-rag ask "Which region performed best and why?"

    spreadsheet-rag inspect data/raw/sales_workbook.xlsx

    spreadsheet-rag evaluate

    spreadsheet-rag evaluate --dataset data/evaluation/questions.jsonl

    spreadsheet-rag report

The `inspect` command is particularly important during early development because it makes parser behavior observable.

### 19. Configuration

Use environment variables for provider configuration and secrets.

Example `.env.example`:

    APP_ENV=development
    LOG_LEVEL=INFO
    
    DUCKDB_PATH=artifacts/duckdb/spreadsheet_rag.duckdb
    VECTOR_STORE_PATH=artifacts/vector_store
    
    EMBEDDING_PROVIDER=
    EMBEDDING_MODEL=
    
    LLM_PROVIDER=
    LLM_MODEL=
    LLM_API_KEY=
    
    RETRIEVAL_TOP_K=8
    SEMANTIC_SCORE_THRESHOLD=0.5
    
    SQL_TIMEOUT_SECONDS=30
    MAX_SQL_ROWS=1000

Do not commit actual API keys.

Keep configuration centralized in `config.py`.

### 20. Error Handling and Observability

The application should distinguish between:

-   Unsupported workbook.
-   Parser failure.
-   Empty workbook.
-   Missing worksheet metadata.
-   Unsupported cell type.
-   Type inference failure.
-   DuckDB storage failure.
-   Embedding provider failure.
-   Vector database failure.
-   SQL validation failure.
-   SQL execution failure.
-   Insufficient evidence.

Every ingestion run should produce an ingestion report.

Every query should produce an execution trace containing:

-   Query ID.
-   Query classification.
-   Retrieval steps.
-   SQL statement, if applicable.
-   Retrieved evidence IDs.
-   Execution time.
-   Final answer status.

Do not expose credentials or sensitive workbook content in logs.

### 21. Security and Reliability

-   Treat workbooks as untrusted input.
-   Never execute spreadsheet macros.
-   Do not execute arbitrary formulas.
-   Validate file extensions and file sizes.
-   Restrict SQL execution.
-   Use parameterized queries.
-   Keep API keys out of source control.
-   Limit query execution time.
-   Limit retrieved context.
-   Validate citations.
-   Make ingestion idempotent.
-   Track parser and model versions.
-   Keep source files unchanged.

### 22. Implementation Roadmap

### Stage 1: Project foundation

-   Create repository.
-   Configure dependencies.
-   Create package structure.
-   Add configuration.
-   Add logging.
-   Add CLI skeleton.
-   Add pytest setup.

Deliverable: Runnable project skeleton.

### Stage 2: Docling parser investigation

-   Install and pin Docling.
-   Build a parser inspection script.
-   Convert representative XLSX files.
-   Inspect native document structures.
-   Verify worksheet and table association.
-   Verify coordinate semantics.
-   Document unsupported features.

Deliverable: Verified XLSX parser adapter and compatibility report.

### Stage 3: Structured extraction

-   Implement Pydantic models.
-   Extract tables.
-   Normalize headers.
-   Infer types.
-   Generate stable IDs.
-   Build provenance metadata.
-   Add ingestion tests.

Deliverable: Reliable typed extraction pipeline.

### Stage 4: DuckDB storage

-   Create schema.
-   Implement repositories.
-   Store workbook metadata.
-   Store tables and rows.
-   Store provenance.
-   Implement idempotent ingestion.
-   Test SQL access.

Deliverable: Queryable structured spreadsheet data.

### Stage 5: Semantic indexing

-   Build semantic documents.
-   Implement chunking.
-   Integrate embedding provider.
-   Implement vector-store adapter.
-   Add metadata filtering.
-   Add indexing tests.

Deliverable: Searchable semantic index.

### Stage 6: Query and answer pipeline

-   Implement query classifier.
-   Implement metric resolution.
-   Implement SQL generation.
-   Implement SQL validation.
-   Implement structured retrieval.
-   Implement semantic retrieval.
-   Implement hybrid retrieval.
-   Implement evidence collection.
-   Implement answer generation and validation.

Deliverable: End-to-end spreadsheet RAG.

### Stage 7: Evaluation

-   Create synthetic workbooks.
-   Create evaluation questions.
-   Create expected results.
-   Add numerical tests.
-   Add retrieval metrics.
-   Add DeepEval evaluation.
-   Generate evaluation reports.

Deliverable: Repeatable evaluation suite.

### Stage 8: Hardening

-   Add robust error handling.
-   Add ingestion reports.
-   Add query traces.
-   Add regression tests.
-   Document limitations.
-   Verify clean installation.
-   Run complete evaluation suite.

Deliverable: Reproducible reference implementation.

### 23. Definition of Done

The project is complete when:

-   Docling parses XLSX files through its native document model.
-   Application code does not use pandas.
-   Application code does not directly use openpyxl.
-   No Markdown conversion is used as an ingestion intermediate.
-   Worksheet and table extraction behavior is verified.
-   Cell coordinate semantics are verified or explicitly marked unavailable.
-   Values are typed and normalized.
-   Original values are retained.
-   Provenance is persisted.
-   DuckDB stores structured data.
-   Semantic indexing works.
-   Structured questions execute through SQL.
-   Semantic questions use vector retrieval.
-   Hybrid questions combine both retrieval methods.
-   Numerical results are deterministic.
-   Answers include evidence.
-   Unsupported claims are rejected or qualified.
-   Evaluation datasets exist.
-   pytest tests pass.
-   DeepEval evaluation runs.
-   Evaluation reports are generated.
-   Repeated ingestion does not create duplicates.
-   Documentation describes limitations and setup.

### 24. Coding-Agent Instructions

The following section can be pasted into a coding agent as the implementation request.

### Master implementation request

Build a complete, evaluation-first Python reference implementation for RAG over Excel workbooks.

Follow the architecture and constraints in this document.

Mandatory requirements:

-   Use Docling’s native XLSX parsing capabilities.
-   Do not convert XLSX files to Markdown as an ingestion intermediate.
-   Do not use pandas.
-   Do not directly import or use openpyxl in application code.
-   Use DuckDB for structured storage and numerical calculations.
-   Use a vector-store abstraction for semantic retrieval.
-   Use Pydantic models for extracted data and evidence.
-   Preserve workbook, worksheet, table, row, and cell provenance wherever the parser supports it.
-   Do not invent Excel cell coordinates.
-   Implement structured, semantic, and hybrid retrieval.
-   Validate generated SQL before execution.
-   Preserve SQL, parameters, results, and evidence references.
-   Require evidence for generated answers.
-   Use DeepEval for appropriate LLM evaluation.
-   Use pytest for deterministic tests.
-   Build synthetic evaluation workbooks and a minimum of 30 evaluation questions.
-   Make ingestion idempotent.
-   Track parser, embedding, and model versions.

### Development approach

Do not generate the entire project in one unverified pass.

Implement the project in stages.

After each stage:

-   Run the relevant tests.
-   Inspect the generated files.
-   Report what works.
-   Report known limitations.
-   Do not proceed while critical tests are failing.

### First task

Start with the project skeleton and Docling parser investigation.

Before implementing extraction, inspect the installed Docling version and verify its actual XLSX document model and provenance behavior.

Produce a parser compatibility report with concrete examples from a test workbook.

Do not guess API behavior.

### Final deliverables

The completed repository must include:

-   Fully implemented Python package.
-   Dependency configuration.
-   CLI.
-   Docling ingestion.
-   Typed extraction.
-   DuckDB storage.
-   Semantic index.
-   Structured retrieval.
-   Semantic retrieval.
-   Hybrid retrieval.
-   Evidence and provenance layer.
-   Answer generation and validation.
-   Synthetic XLSX fixtures.
-   Evaluation dataset.
-   pytest suite.
-   DeepEval runner.
-   Evaluation reports.
-   README with setup and usage.
-   Documented limitations.

Priority: correctness, traceability, reproducibility, and measurable evaluation over feature count.

Recommended first milestone: complete Stage 2—the Docling parser investigation—before building the rest. It is the architectural risk that could affect every downstream component.