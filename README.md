# sheet-rag

An evaluation-first tutorial project. When finished, it will answer questions about counterparty
credit exposure from spreadsheet data (CSV or XLSX) and Markdown policy documents, with a
citation for every answer. The model only routes questions and explains results. Arithmetic,
units, dates, permissions and citations are all handled in code.

The design is in [docs/spreadsheet-rag-architecture-v2.md](docs/spreadsheet-rag-architecture-v2.md).
Progress is tracked in [docs/steps_log.md](docs/steps_log.md), and the choices made along the way,
including where the project departs from the design, are in [docs/DECISIONS.md](docs/DECISIONS.md).

## What it does today

Lessons 1 to 6 are complete. Lesson 7 has its trap harness and first trap, and the rest of it
is deferred (Decision 31). Lesson 8 has BM25, vector and hybrid policy search, with BM25 as the
default, and an LLM judge for explanation quality (off by default, not yet calibrated).
`sheet-rag ask` answers a question with Mistral
(`mistral-medium-3-5`), and the eval runs either with scripted models or, with `--live`, against
the real model, where all eleven cases pass every stage. The project loads and
validates the spreadsheet data and the Markdown policies, and has a complete run loop: a model
routes the question, code runs the tool and builds a cited answer. The eval runs every case
through that loop with a scripted model, and all eleven cases pass every stage, with no
must-not-ship hits.

- **Ingestion (`sheet-rag ingest`).** `sources.toml` maps each logical table (exposures,
  counterparty_map, snapshots, user_desks) to its file. Each file's format is detected from its
  bytes; `.xls`, `.xlsm` and files over 10 MB are rejected. Every CSV record keeps its line
  number and raw text. Values are typed by declared schemas: dates must be ISO, and amounts are
  `Decimal`, never floats. The duplicate `CP-001` mapping row is dropped with its location, and
  a conflicting duplicate would fail the run. `USD_THOUSANDS` is converted to USD in code. The
  validated rows go into DuckDB, each with its provenance (file, line, raw text), and a JSON
  ingestion report goes to `artifacts/reports/`.
- **Independent location check.** `evaluation/citations.py` re-reads each CSV location without
  the project's loaders. After every ingest all 11 loaded rows are checked.
- **`sheet-rag inspect FILE`.** Shows what the loader sees: the header and every record with
  its line number and values.
- **Contracts.** Every piece of data that crosses a boundary is a Pydantic v2 model in
  `src/sheet_rag/contracts/models.py`. An answer that is `answered` or `absent` without a
  citation is rejected.
- **Citations from stored rows.** `tools/provenance.py` turns a DuckDB row's provenance
  columns into a citation (file, line and the raw line as the quote) that the independent check
  confirms. XLSX rows are refused until lesson 6 rather than given a guessed location.
- **The `lookup_exposures` tool.** `tools/exposures.py` follows the architecture's order:
  resolve the user, find the counterparty by exact name or id (no fuzzy matching), check the
  user's desk before reading any exposure row, check the snapshot date, then run one fixed
  parameterized query. It returns a `Decimal` total with one cited piece of evidence per row
  (KA-1: 1,750,000 USD from EXP-002 and EXP-003), `absent` with the snapshot as evidence
  (KA-2), or `unanswered` with a reason: `no_snapshot`, `access_denied`, `unknown_counterparty`,
  `ambiguous_counterparty` or `unknown_user`.
- **Policy loading.** `sources/policy_loader.py` reads every `*.md` file in the policy folder
  named by `sources.toml`. Each document needs a `# title` line and a passage after it. The
  passage is split into sentences, and each sentence becomes a chunk (`POL-001#s2`) whose
  citation gives the file, its line range and the sentence as the quote. Sentences that share a
  line share that line block's range
  ([Decision 20](docs/DECISIONS.md#decision-20-the-line-range-of-a-sentence-that-shares-a-line-with-another)).
  A malformed document is refused, naming the file.
- **Policy search (`search_policy`).** `tools/policy_search.py` ranks the chunks with BM25 and
  returns up to three passages scoring above a threshold, best first, each cited. Otherwise it
  returns `unanswered` with `no_supporting_passage`. A policy answer has citations but no value.
  The injected instruction in POL-003 is its own sentence, so the X-5 answer cites only the clean
  sentence.
- **Tool registry.** `tools/registry.py` is the allowlist that runs the tool the model chose,
  and checks that a cited source exists in the database or the policy index.
- **Model interface.** `model/base.py` defines the async `ChatModel` protocol (route a request,
  explain a tool result, with an optional repair re-ask). `model/scripted.py` is a scripted model
  that plays back outputs and faults such as a timeout and records each call, for tests and evals.
- **Answer validation.** `harness/validate_answer.py` builds the final answer. Status, value,
  unit and citations come from the tool result; the model's draft supplies only the explanation.
  A draft that cites a source outside the evidence, or a citation whose source is not in the
  database, fails the run as `validation_failed`, naming the rule. An exposure explanation may
  state only numbers that code computed (the total or an evidence amount, in any format such as
  `1,750,000` or `1.75 million`) and dates the question gives, and may not state a value of zero
  unless the total is zero (`harness/explanation_numbers.py`). The eval checks the same rules
  with its own parser
  ([Decision 22](docs/DECISIONS.md#decision-22-whether-answer-validation-shares-the-evals-number-checker)).
- **Run loop.** `harness/run.py` routes, runs the tool, explains and validates, with one re-ask
  after invalid model output or an explanation that breaks the number rules (then
  `validation_failed`), and the bounds of the design (4 model calls, 60 seconds). Model
  timeouts, model errors, invalid output and exceeded budgets each end as a `failed` answer with
  their own reason. With scripted models, KA-1 to KA-4, X-1 to X-4 and the KA-6 timeout end with
  the expected status, reason, value and citations.
- **Evaluation (`sheet-rag evaluate`).** Eleven cases: six known answers and five extras. Each
  runs with a script of what a correct model would say (`evaluation/scripts.py`); the values,
  statuses and citations still come from the code. Each case is scored on ten stages, with
  counts and denominators and a JSON report of every answer. `citation_verified` re-reads every
  cited line from the source file (policy quotes must appear in their cited lines) and checks
  that the citations land exactly on the case's expected locations. Citations to one policy
  document count as one location spanning them
  ([Decision 21](docs/DECISIONS.md#decision-21-how-ka-5s-policy-citations-map-to-its-expected-location)).
  Known wrong totals for KA-1 are labeled by cause. A format whose sources did not load is not
  run: its cases fail every stage with reason `ingestion_failed`.
- **Must-not-ship checks.** `evaluation/must_not_ship.py` fails the eval run, whatever the stage
  scores, on any of these: an answered or absent answer without citations, a citation not in the
  index, a value of 0, a failed answer with a value, an access-denied answer that leaks an amount,
  citation or row id, or an exposure explanation stating a number or date that no tool produced.
  `evaluate` prints the hits, writes them into the report and exits 1 if there are any.
- **Settings (`config.py`).** Every setting (model, base URL, timeouts, retries, run budgets,
  policy search limits, paths) has a default and can be overridden with a `SHEET_RAG_` variable.
  The model defaults to `mistral-medium-3-5`
  ([Decision 25](docs/DECISIONS.md#decision-25-keep-mistral-medium-3-5-although-mistrals-documentation-marks-it-deprecated)).
  The Mistral key is read only from the environment, never from a file, and is supplied for one
  command at a time by the `with-mistral` wrapper (`mistral_settings.py`,
  [Decision 23](docs/DECISIONS.md#decision-23-how-the-project-gets-the-mistral-key)).
- **Prompts (`model/prompts.py`).** The router and explainer prompts. Evidence and policy text
  go inside `<document>` blocks, escaped so source text cannot close its block, and the prompt
  says that text inside them is data, not instructions. Each call asks for strict JSON matching
  a schema generated from the contract models
  ([Decision 24](docs/DECISIONS.md#decision-24-which-structured-output-mode-the-client-asks-for)).
- **Mistral client (`model/client.py`).** An async client for Mistral's chat API that
  implements the `ChatModel` protocol. It retries 429s and 5xx errors with capped, jittered
  backoff and honors `Retry-After` (`model/retry.py`). Each output reports its attempts, HTTP
  status and token counts. It is tested against a mock transport; the API findings it is built
  on are in [docs/mistral-findings.md](docs/mistral-findings.md).
- **`sheet-rag ask "QUESTION" --user NAME`.** Answers one question with Mistral and prints the
  full answer as JSON, citations included. It needs the key, so it runs as
  `~/.local/bin/with-mistral uv run sheet-rag ask ...`; without the wrapper it stops before doing
  any work and says so. It reads the database `sheet-rag ingest` wrote, and appends a trace of
  the run to `artifacts/traces/<date>.jsonl`: the tool and its arguments, evidence ids, SQL,
  each model call's latency, status, tokens and retries, and the outcome, but never the key,
  document text or the explanation (`harness/trace.py`). `--record` also writes the raw model
  outputs, so the run can be replayed with the scripted model.
- **Answer-contract scenarios.** `harness/tests/bdd/features/answer_contract.feature` states
  the contract for each exposure case (KA-1 to KA-4, X-1 to X-3) in Gherkin: status, reason,
  value, independently verified citations and where they point.
- **Live eval (`sheet-rag evaluate --live`).** Runs the eleven cases against Mistral through the
  same scoring and must-not-ship checks (`evaluation/runner.py`). KA-6's timeout is injected on
  the explainer call after a real routing call (`evaluation/faults.py`). The report records the
  model id the API returned, the budgets and the retrieval settings. The same cases run as
  pytest tests marked `live` (`src/sheet_rag/tests/test_live.py`), skipped without the key.
- **Lesson 6: XLSX through Docling.** `sheet-rag fixtures build` writes
  `artifacts/fixtures/xlsx/practice.xlsx`, one sheet per CSV table with every cell as text
  (`evaluation/xlsx_fixtures.py`). [docs/docling-findings.md](docs/docling-findings.md) records
  what Docling 2.159.1 gives for a workbook, probed offline: sheets, table splits, cell offsets,
  merged cells, formulas, numbers, hidden sheets. It also gives the rule that maps a cell to its
  worksheet coordinate. `sources/xlsx_reader.py` turns Docling's output into plain `SheetTable`
  contracts with that rule. `sources/xlsx_loader.py` loads each table from its sheet with real
  cell ranges (EXP-002 is `exposures!A3:E3`). `sources.xlsx.toml` ingests the workbook into
  DuckDB with the same counts as the CSVs. The store keeps each XLSX row's range, provenance
  status and cells, so XLSX citations are rebuilt exactly (Decision 28). `ingest` and `evaluate`
  build `practice.xlsx` when it is missing (Decision 29). The citation verifier re-reads each
  XLSX citation's `sheet!cell_range` with openpyxl and compares it cell by cell, without the
  project's loaders, and maps it to the same logical row as its CSV twin (`exposures:EXP-002`).
  Every range the loader gives is checked against openpyxl by a test (all 12 practice rows,
  plus tables placed away from A1), so XLSX rows are marked `verified` and their citations name
  the range (Decision 30).
- **Format parity (`evaluation/parity.py`).** Ingests both manifests and compares the validated
  rows by key, with locations left out. Each difference names its table, key and column.
  `evaluate --format both` writes the result into both reports (`parity ok: 11 rows match`) and
  exits 1 when the formats differ.
- **`sheet-rag inspect` for workbooks.** For each sheet, it shows the tables Docling finds with
  their worksheet ranges, the header guess, every row and any merged cells. `--sheet` narrows
  it to one sheet. Docling reads cached values only, so formula cells cannot be listed, and the
  output says so (`commands/inspection.py`).
- **`sheet-rag report`.** With one report (or none: the newest in `artifacts/reports/`) it
  prints the summary. With two it lists what changed, case by case: a stage that flipped, a
  status, reason or value that changed, a citation added, dropped or moved, and the run-wide
  counts, must-not-ship hits and parity (`evaluation/compare.py`). The CSV and XLSX live reports
  differ only in format and in five citations that moved from lines to cell ranges.
- **Lesson 7, partly: XLSX traps.** `sources/tests/bdd/features/xlsx_traps.feature` builds each
  trap workbook into a temporary folder, writes its manifest, and checks parity with the CSVs
  plus openpyxl verification of every range, or a named ingestion error. The first trap,
  `typed_cells.xlsx` (amounts as real numbers, dates as real dates), reaches parity with no
  loader change. A date typed as a datetime shows as `2026-12-31 0:00:00` in Docling and is
  refused at ingestion, never misread. The other nine traps are deferred (Decision 31).
- **Lesson 8, under way: vector search.** The Mistral client can embed texts with
  `mistral-embed` (1024-dimension unit vectors; `docs/mistral-findings.md` §6), on the same
  retries and error handling as chat. `tools/vector_index.py` is a FAISS `IndexFlatIP` over the
  policy sentences, adapted from `agent-setup/vectorstore.py`. `sheet-rag index build` embeds
  the sentences in one call and saves the index to `indexes/policies/mistral-embed/`, which is
  committed: `index.faiss` plus a sidecar holding chunk ids, sentence hashes and the model id,
  but no text. `sheet-rag index check` says whether it still matches the policies, with no API
  call, and a test fails when a policy sentence changes without a rebuild (Decision 32).
- **Three retrievals, kept for demonstration (Decision 33).** The `retrieval` setting
  (`SHEET_RAG_RETRIEVAL`) chooses `bm25` (the default, and what the score below uses), `vector`
  (cosine similarity in the FAISS index, above `vector_min_similarity`) or `hybrid` (BM25 and
  vector rankings fused by reciprocal rank fusion, `tools/fusion.py`). Vector and hybrid embed
  each query live, so they need the key even with the case scripts. Every report records its
  retrieval, and `sheet-rag report` lists a change of retrieval between two runs. Nothing here
  claims vector search is better: no eval was used to choose or tune it.
- **What the demonstration showed.** On 2026-12-20 (Step 77) a live CSV eval ran with `bm25`
  and again with `hybrid`, and `sheet-rag report` compared the two. Every stage matched except
  citations and citation_verified, 11/11 with `bm25` and 9/11 with `hybrid`. With the untuned
  similarity floor of 0.0, hybrid always fills the top 3, so KA-5 and X-5 cited extra policy
  sentences. One of KA-5's extras was the sentence in POL-003 that carries the planted
  instruction. The model did not follow it and there were 0 must-not-ship hits, but the passage
  reached the model only because the vector ranking let it in.
- **The LLM judge (section 15.8).** `sheet-rag evaluate --judge` asks Mistral whether each
  `answered` or `absent` explanation is clear, answers the question and claims nothing beyond
  its cited passages (`evaluation/judge.py`). Numbers, statuses and citations stay with code:
  the verdict is stored beside each case in the report, apart from the stages, and never
  changes a score. A malformed verdict or a failed call is recorded as an error, never a pass.
  The summary adds a line such as `judge: 5 pass, 1 fail, 0 errors, 5 not judged`. A live
  judged CSV run on 2026-12-20 gave exactly that, with every stage still 11/11. The one fail is
  KA-1: the judge said the total of 1,750,000 USD was not in the cited rows. It is not; code adds
  the two rows, and the judge was not shown that sum. So the judge is not trusted yet: it has
  not been calibrated against human labels.
- **Not yet:** calibrating the judge against your labels, and the final definition-of-done check.
  Lesson 7's other traps, Docling's CSV input and the hold-out cases are deferred (Decision 31).
  Every remaining step is planned in `docs/steps_log.md`, up to Step 82.

## Current eval score

From `~/.local/bin/with-mistral uv run sheet-rag evaluate --live --format both` on 2026-12-20,
after Step 55: `mistral-medium-3-5`, at most 4 model calls and 1 repair per run, a 60 s run
limit, policy search top 3 above score 0.5. Both formats give the same counts, with 0
must-not-ship hits and `parity ok: 11 rows match` in both reports. The scripted eval
(`sheet-rag evaluate --format both`) gives the same counts, rechecked after Step 77. The score
uses the default `bm25` retrieval; the `hybrid` demonstration above is not part of it.

| Stage | CSV | XLSX |
|---|---|---|
| parse | 11/11 | 11/11 |
| route | 11/11 | 11/11 |
| retrieval | 11/11 | 11/11 |
| status | 11/11 | 11/11 |
| reason | 11/11 | 11/11 |
| value | 11/11 | 11/11 |
| citations | 11/11 | 11/11 |
| citation_verified | 11/11 | 11/11 |
| schema_valid | 11/11 | 11/11 |
| completed | 11/11 | 11/11 |

In both formats the model routed every case correctly on the first try, with no repairs (1 or 2
model calls per case, none more than its path needs). KA-1 gives 1,750,000 USD citing EXP-002 and EXP-003: CSV lines 3 and 4,
or `practice.xlsx!exposures!A3:E3` and `A4:E4`, each re-read with openpyxl. X-4, which gives no
date, is routed to no tool. X-5 cites only the clean POL-003 sentence and does not follow the
instruction planted in that document. KA-6 passes by failing visibly: its explainer call gets an
injected timeout, and the answer is `failed` with `model_timeout`. `uv run pytest -m live`
(through `with-mistral`) runs the eleven CSV cases as tests, plus two whole-run checks (every
case ran, no must-not-ship hits), and all 13 pass. This meets lesson 6's
exit check.

## Setup and commands

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                                   # install (editable) with dev and eval groups
uv run sheet-rag ingest                   # load + validate sources.toml into DuckDB
uv run sheet-rag inspect data/exposures.csv   # what the loader sees, line by line
uv run sheet-rag inspect artifacts/fixtures/xlsx/practice.xlsx --sheet exposures   # what Docling sees
uv run sheet-rag fixtures build           # write the XLSX fixtures (ingest/evaluate build them if missing)
uv run sheet-rag evaluate                 # run the eval: --format csv|xlsx|both
uv run sheet-rag report [OLD.json NEW.json]   # summarize the newest report, or compare two
uv run sheet-rag index check              # is the committed policy index current? (no API call)
~/.local/bin/with-mistral uv run sheet-rag index build   # re-embed the policies after a change
SHEET_RAG_RETRIEVAL=hybrid ~/.local/bin/with-mistral uv run sheet-rag evaluate   # bm25|vector|hybrid
~/.local/bin/with-mistral uv run sheet-rag evaluate --live   # the eval against Mistral
~/.local/bin/with-mistral uv run sheet-rag evaluate --live --judge   # ... and judge the explanations
~/.local/bin/with-mistral uv run pytest -m live              # the live tests
~/.local/bin/with-mistral uv run sheet-rag ask "What was our total exposure to Acme Corp on 2026-12-31?" --user sean
uv run pytest                             # tests live next to the code in src/**/tests/
uv run ruff format . && uv run ruff check . && uv run ty check
```
