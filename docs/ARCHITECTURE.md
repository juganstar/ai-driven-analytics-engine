# Architecture

**Approved boundary (D008)** — Keep the reusable engine independent of case rules. Use Python, Pandas, DuckDB, OpenPyXL, Parquet and Pytest with Codex for supervised investigation. M4 uses Plotly offline. No Streamlit service is required.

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

**Scope limits** — The reader expects trusted rectangular XLSX sheets, one shared header on row one and reliable worksheet dimensions. Blank rows inside those dimensions retain their positions. The in-memory DuckDB table and repeat grouping require memory proportional to the data. The workbook remains authoritative for formatting, precision and original Excel representation. At M1 there was no general file-format adapter, orchestrator or autonomous agent.

## M2.2 capability audit and additions

| Area | Audited baseline | M2.2 action |
| --- | --- | --- |
| Implemented | Frozen acquisition, type tags, schema checks, immutable lineage, exact groups, null counts, quartiles, IQR and dates. M1 report and snapshot tests | Reuse unchanged. Recheck hashes, lineage, profile and case screens before analysis |
| Partially implemented | Two-sheet reconciliation, date boundaries, selected missingness intersections, retail sign checks, fixed P99, overlap sensitivity and independent counts | Retain [M2.1](../cases/investigate.py) and shared retail activity. Add segmented analysis, continuity, cross-field predicates, drift and scenario impacts |
| Previously missing | Dependency screening, conditional robust methods, ranked scenarios, quality indicator contract, independent financial replay and a permanent discovery loop | [Generic checks](../engine/quality.py), [case application](../cases/extended.py), [sensitivity](../cases/sensitivity.py), [method](QUALITY_METHOD.md) and [Excel validation](../tests/test_financial.py) |
| Remaining limits | No product master, accounting ledger, expected calendar, delivery SLA or parent tables | Defer external verification, referential checks against actual masters and entity resolution. No automated correction or autonomous investigation |

The engine accepts a DuckDB relation, column names and trusted developer-authored predicates. Never pass user or model text directly to SQL. The case creates temporary tables in memory and persists aggregate JSON only. Candidate dependencies are scoped by the caller. Exhaustive key mining, universal reconciliation adapters and model-based detection are outside this slice. Reporting periods must be checked for continuity before interpreting rolling scores. Text labels, support thresholds and P1 dates live only in the case. The tests cover unrelated sensor data and legitimate exceptions.

## M2.3 · Four logical layers

| Layer | Implementation | Responsibility |
| --- | --- | --- |
| Raw | Frozen UCI archive and workbook, Parquet mirror exposed as `records` | Typed source values, worksheet, row, ID and file hashes |
| Profiled | `facts` and `profiled` views | Typed projections, quality and eligibility flags, investigation references |
| Curated | `curated` view | All original positions with reversible links and provisional Q3 evidence |
| Business | [Six views](PREPARATION.md) | Five Q3 scopes and one full-history population |

[Generic engine](../engine/clean.py) accepts immutable versioned rule definitions, an approved registry, protected relation names, an optional amount column and a validation callback. It executes only registered single SELECT projections in a transaction. The matching helper accepts source and identity columns, ordered positions, a comparison key and a reviewed scope. A preview rolls back. A failed validation raises a review exception and rolls back. To reverse a treatment use the parent view, or rebuild from the preserved snapshot under the previous approved version.

[Case definitions](../cases/layers.py) provide the dataset-specific sheet titles, dates, typed fields, labels, fixed thresholds and calculations. [Case runner](../cases/curate.py) verifies the frozen inputs and checks the ordered rule fingerprint and canonical policy digest. It builds a local catalog pointing at the absolute Parquet path. Full populations stay logical. Six compact lookup tables retain candidate IDs, three conflict key sets, paired IDs and code evidence. The local catalog therefore contains sensitive identifiers and is excluded from Git.

The approved registry, stored fingerprints and validation functions are trusted, reviewed application code. They control accidental or unauthorized plan changes through the runner. They do not authenticate reviewers or protect against modification of the program itself. Do not execute arbitrary SQL from a policy file, user or model. The checked-in report is written after database commit. If writing the report fails, rerun and verify before release. Use the same frozen inputs and rebuild after relocation. The DuckDB file is a local derivative, not a second source of truth.

## M3 · Reproducible business analysis

[Reusable summaries and ranking](../engine/analysis.py) take a normalized event stream, segment dimensions, ordering and support thresholds. They compute event, account, geographic and daily concentration at the requested grain. No retail codes, dates or policy labels are embedded in the engine.

[Case adapter](../cases/business.py) verifies inputs and the approved plan fingerprint, opens the local catalog read-only and uses session-only tables and views. It maps A and the curated positive comparison population to measures and runs twelve rankings. [Independent validation](../cases/validate_business.py) reads Parquet fields, replays eligibility and compares sets, Decimal sums and rank positions without using the primary analytical SQL. The [release](business.json) has no customer or invoice IDs. Only the aggregate JSON is generated. The short narrative is maintained separately. No credentials, new infrastructure, cleaning changes or autonomous agent are required.

## M4 · Aggregate reporting

[Case adapter](../cases/publish.py) reads five JSON releases. It compares source and policy references, checks Q3 totals, before and after controls and scenario arithmetic, then verifies a SHA-256 digest of selected evidence. The digest binds the narrative to the reviewed release. It omits variable timings and local file metadata. It detects drift, without authenticating a reviewer. Changes require new reconciliation and review. A failed check leaves earlier exports on disk.

[Components](../engine/reporting.py) accept trusted application markup and escaped text. Cards, proportional bars, tables, selectors and column series share [styles](../engine/report.css) and a [small client](../engine/report.js). Plotly is embedded in the dashboard. The renderer uses preformatted decimal labels and numerical coordinates. The browser only switches panels and draws the supplied series. No API, model, customer identifiers, invoices or row extracts travel with the dashboard. Reports link to repository evidence for review.

## M5 · Isolated evaluation

The [benchmark package](../benchmark/__init__.py) has no retail imports. The [evaluator](../benchmark/evaluate.py) verifies the frozen contract, materializes synthetic inputs and invokes a [packet-only detector](../benchmark/detect.py) in a subprocess. The evaluator saves predictions before consulting labels for [per-category scoring](../benchmark/score.py). The shared filesystem is not a security boundary. [Safety fixtures](../benchmark/safety.py) use disposable DuckDB transactions. The [timing worker](../benchmark/performance.py) uses a fresh process for each size. [Report generation](../benchmark/report.py) checks for drift in the scored evidence before publishing Markdown, SVG and JSON.

The participant archive includes only the approved input types described in the [trial protocol](DISCOVERY_TRIAL.md). No AI model executes in any benchmark command. See the [reuse audit](REUSE_AUDIT.md) for limits and minimum future inputs.

## M5.2 · Sealed decision evaluation

The [trial adapter](../benchmark/trial.py) checks the participant manifest and input references, verifies links and UTC intervals and maps final decisions to the original schema. The original scorer handles all three arms. The [release](evaluation.json) stores a pinned extract of the synthetic decisions, their verdicts and the pretrial status. The report renderer checks original A/B evidence and recomputes C before writing. Submission verification is separate and read-only. No participant scripts run as part of regeneration. [Trial audit](TRIAL_EVALUATION.md) documents the separate manual replay and limits of isolation.

## Later decisions

- **Implemented for this case** — Codex-assisted suggestions, human decisions recorded in Git and a pinned policy. A separate approval service is outside scope.
- **Approved for the current case** — D021 accepts M4. Reuse of that format for a future case remains proposed.

See the [decision log](DECISION_LOG.md) for approval status.

## M6 | Separate NYC 311 intake

[NYC 311](NYC311_INTAKE.md) uses a restricted server-side field list and source-time window, an ignored local JSON snapshot, a tracked manifest and a case-specific DuckDB view adapter. The reusable engine and retail adapter are unchanged. D027 exercises the interface on the pinned cohort in memory. [Case diagnostics](NYC311_FINDINGS.md) add no shared catalog or persistent transformed population.

[NYC reporting](../cases/nyc311/publish.py) replays the frozen screen, requires SQL and raw Python agreement, checks approved aggregates and renders local pages through engine.reporting. [Reuse accounting](REUSE_AUDIT.md).

## M7 | Local execution

The [CLI and registry](../cases/__main__.py) bind the two reviewed contracts to [retail](../cases/retail_workflow.py) and [NYC](../cases/nyc311/workflow.py). The [runner](../engine/workflow.py) imports no case code. It validates a contract, coordinates ten stages, generates an interactive request, checks owner references, records timings and compares reports to the local release. Each adapter supplies intake, profile, quality, preparation, analysis, validation and report functions. The CLI handles arguments and status.

One ignored output directory per run. A single writer publishes completed stage directories by rename and replaces a checksummed JSON state after each. That sequence allows recovery from caught stage failures. It is not a cross-file transaction. Retain the run for review on a hard crash. Preflight checks selected Python packages, engine and adapter files, plan and registered inputs. Local trusted files and owner references are assumptions. See [execution and limits](EXECUTION.md).
