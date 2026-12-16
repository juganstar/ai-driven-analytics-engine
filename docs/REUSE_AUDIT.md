# Reusability audit through M7

## M5 baseline before NYC 311

**Evidence boundary** — The dispatch fixtures exercise a different synthetic schema. The scale test uses a four-column XLSX, and the detector adapter builds a tagged relation from synthetic JSON. The second real-world case followed in M6.

| Component | Evidence of reuse | Remaining assumptions or work |
| --- | --- | --- |
| [Ingestion](../engine/ingest.py) | Multi-size dispatch workbook to Parquet | Rectangular trusted XLSX, common header, decoded values and source position. Other formats require adapters |
| [Profile](../engine/profile.py) | Generic type, repeat and numeric summaries | Requires records, positional type tags, sheet and ID columns. Exact grouping is sensitive to business key choice |
| [Quality](../engine/quality.py) | Segments, predicates, zone dependency, internal gaps, rolling scores and MAD | Supply trusted rules, support thresholds and calendar. Boundary gaps, master uniqueness and reconciliation require explicit contracts. Row localization is benchmark adapter code |
| [Preparation](../engine/clean.py) | Synthetic approval checks, reversible views and failure rollback | Trusted registry, protected names and case validator. No identity service. Approval alone cannot verify correctness |
| [Analysis](../engine/analysis.py) | Existing reusable ranked event interface | Needs normalized event, entity, exposure, currency and period semantics. No second business decision validated here |
| [Reporting](../engine/reporting.py) | Generic cards and static summary reused at all sizes | Narrative and evidence pins belong to a case. M4 charts and navigation need a new case adapter |
| Retail application | Workbook checksums, sheet names, fixed overlap, cancellation rules, Q3, GBP, overrides, support and five slots remain in cases | Never assume applicability to another dataset. The benchmark fee and depot rules likewise stay in benchmark |

At M5 commands were separate modules. There was no generic intake validator, discovery scheduler, run registry, secure approval service or automated cross-case report builder. A benchmark subprocess is local test isolation. No production orchestrator or autonomous agent was added.

## Minimum proposed handoff

| Input | Required meaning |
| --- | --- |
| Dataset location | Approved local path or source, license, permitted disclosure, format, version and checksum. Identify related tables, joins, grain, keys, types and units |
| Business objective | Decision owner, question, actionable choices, KPI formula, population, materiality, acceptance and tie handling |
| Reporting period | Inclusive start and exclusive end where relevant, time convention, expected calendar and known exclusions |
| Known rules | Required fields, dictionaries, cardinalities, permitted exceptions, reconciliation tolerance, independent verification source |
| Investigation budget | Time, passes, tools, approval boundaries, stop criteria and escalation contact |
| Human approvals | Named source, transformation and release decision makers. Preserve versions, logs, lineage, preview, rollback and validation criteria |

Before any future intake, verify permissions and reject ambiguous units or missing critical definitions for analysis. D025 subsequently authorized [NYC 311 intake](NYC311_INTAKE.md) only. D027 subsequently approved the [diagnostic plan](NYC311_PLAN.md).

## D027 real cohort implementation delta

Relative to the existing uncommitted D025 intake, 215 physical lines in [screen.py](../cases/nyc311/screen.py) including validation, 16 in [one new test](../tests/test_nyc311_screen.py), four config values updated. Counts include blanks. Zero engine edits, new dependencies, source downloads or persistent data products. Reused source verification and registration, engine.profile profile and distribution, engine.quality rule and gaps. New work covers closure windows, status exceptions, comparisons, ranking, mix adjustment and raw replay. The existing monetary event ranking assumes amount and exposure semantics absent here. Preparation and release paths stayed idle. No architecture decision. See [timings](TEST_RESULTS.md).

## M6 close | Real case reuse

Compared with 6aa3a19, zero existing engine lines changed. Physical lines include blanks. The JSON source and view preparation adapter uses 117 Python lines plus 71 PowerShell acquisition lines, a 37-line configuration and 92-line provenance manifest. No curated output was permitted. The diagnostic and independent replay take 228 lines after adding release checks, report composition 111, package marker one and three test files 87. Counts exclude generated HTML and documentation.

Shared code actually called includes identifier quoting, profile and distribution, rule and gap checks, and offline page, cards, comparison, percent and table helpers with the same stylesheet. Workbook parsing, retail overlap policy, monetary rankings, curated catalog, interactive dashboard and benchmark were not used. Adapting the domain required fresh SQL, replay, operational definitions and narrative. Line counts measure implementation surface only.

## M7 | Two cases through one interface

The same ten-stage runner completed both cases. Shared coordination and request generation comprise 246 physical lines in engine/workflow.py. Registry and CLI take 82, retail adapter 72 and NYC adapter 74. Workflow tests take 119. Counts include blanks and exclude configuration, docs and generated outputs. Two existing retail functions received a keyword parameter for a run-local DuckDB path. Their legacy defaults are unchanged.

Each case still needs an intake contract, deterministic checks, review history, analysis, independent replay and presentation logic. NYC has an explicit read-only preparation stage. The two adapters reused existing case-specific calculations, including their internal integrity checks. No generic discovery automation, authenticated approval or arbitrary dataset support was demonstrated. See [timed replays](TEST_RESULTS.md).
