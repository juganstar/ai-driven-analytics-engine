# Architecture

**Approved boundary (D008)** — Keep the reusable engine independent of case rules. Use Python, Pandas, DuckDB, OpenPyXL, Parquet and Pytest with Codex for supervised investigation. Defer Plotly and Streamlit until reporting. The workflow below describes the target.

| Stage | Proposed approach | Review evidence |
| --- | --- | --- |
| Acquire | Keep a local, unchanged source snapshot and separate derived files | Source URL, license, retrieval time and checksum |
| Profile | Run deterministic Python and SQL checks for schema, missing values, duplicates and unusual values | Counts and flagged records linked to source identifiers |
| Investigate | Give a human reviewer and AI assistant a minimal, non-sensitive summary | Hypotheses, alternative explanations and checks that could disprove them |
| Clean | Apply only explicitly approved rules to a derived copy | Reviewer, rule version, affected rows and reconciliation |
| Analyze | Calculate metrics in SQL and reproduce key totals independently in Python | Query, parameters, differences and resolution |
| Report | Render a chart and short decision brief from verified outputs | Run identifier, limitations and human sign-off |

## Implemented through M1

1. [Case acquisition](../cases/source.py) pins the UCI archive and workbook hashes. Original files are created only when absent. A mismatch stops the run. The local manifest connects the source hash to a derived Parquet hash.
2. [Generic ingestion](../engine/ingest.py) streams OpenPyXL cells in batches of 25,000 through Pandas into DuckDB. DuckDB writes one local Parquet file. Each value has a decoded type tag. Sheet, Excel row and a workbook-scoped source ID travel with it.
3. [Generic profiling](../engine/profile.py) consumes the DuckDB records view, optional expected types and fields excluded from range reporting. It has no case imports. Another consumer can call it with an unrelated workbook as shown by the weather fixture.
4. [Retail configuration](../cases/retail.py) defines the schema and uses a separate typed SQL view to screen lines. [Report generation](../cases/report.py) verifies the hashes, sheet counts and lineage, then runs the checks with a single DuckDB thread and emits aggregate Markdown and JSON. Only the local snapshot carries row identifiers.

**Scope limits** — The reader expects trusted rectangular XLSX sheets, one shared header on row one and reliable worksheet dimensions. Blank rows inside those dimensions retain their positions. The in-memory DuckDB table and repeat grouping require memory proportional to the data. The workbook remains authoritative for formatting, precision and original Excel representation. No general file-format adapter, orchestrator or autonomous agent is implemented.

## M2.2 capability audit and additions

| Area | Audited baseline | M2.2 action |
| --- | --- | --- |
| Implemented | Frozen acquisition, type tags, schema checks, immutable lineage, exact groups, null counts, quartiles, IQR and dates. M1 report and snapshot tests | Reuse unchanged. Recheck hashes, lineage, profile and case screens before analysis |
| Partially implemented | Two-sheet reconciliation, date boundaries, selected missingness intersections, retail sign checks, fixed P99, overlap sensitivity and independent counts | Retain [M2.1](../cases/investigate.py) and shared retail activity. Add segmented analysis, continuity, cross-field predicates, drift and scenario impacts |
| Previously missing | Dependency screening, conditional robust methods, ranked scenarios, quality indicator contract, independent financial replay and a permanent discovery loop | [Generic checks](../engine/quality.py), [case application](../cases/extended.py), [sensitivity](../cases/sensitivity.py), [method](QUALITY_METHOD.md) and [Excel validation](../tests/test_financial.py) |
| Remaining limits | No product master, accounting ledger, expected calendar, delivery SLA or parent tables | Defer external verification, referential checks against actual masters and entity resolution. No automated correction or autonomous investigation |

The engine accepts a DuckDB relation, column names and trusted developer-authored predicates. Never pass user or model text directly to SQL. The case creates temporary tables in memory and persists aggregate JSON only. Candidate dependencies are scoped by the caller. Exhaustive key mining, universal reconciliation adapters and model-based detection are outside this slice. Reporting periods must be checked for continuity before interpreting rolling scores. Text labels, support thresholds and P1 dates live only in the case. The tests cover unrelated sensor data and legitimate exceptions.

## Later decisions

- **PROPOSED** — A manual AI review step with a versioned approval record. Decide the AI interface, safe inputs and approval format before use.
- **PROPOSED** — Choose the business visualization and reporting format in M4. The M1 quality report is a diagnostic artifact.

See the [decision log](DECISION_LOG.md) for approval status.
