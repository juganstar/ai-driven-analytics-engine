# Reusability audit and proposed M6 input contract

**Evidence boundary** — The dispatch fixtures exercise a different synthetic schema. The scale test uses a four-column XLSX, and the detector adapter builds a tagged relation from synthetic JSON. No second real-world case was implemented.

| Component | Evidence of reuse | Remaining assumptions or work |
| --- | --- | --- |
| [Ingestion](../engine/ingest.py) | Multi-size dispatch workbook to Parquet | Rectangular trusted XLSX, common header, decoded values and source position. Other formats require adapters |
| [Profile](../engine/profile.py) | Generic type, repeat and numeric summaries | Requires records, positional type tags, sheet and ID columns. Exact grouping is sensitive to business key choice |
| [Quality](../engine/quality.py) | Segments, predicates, zone dependency, internal gaps, rolling scores and MAD | Supply trusted rules, support thresholds and calendar. Boundary gaps, master uniqueness and reconciliation require explicit contracts. Row localization is benchmark adapter code |
| [Preparation](../engine/clean.py) | Synthetic approval checks, reversible views and failure rollback | Trusted registry, protected names and case validator. No identity service. Approval alone cannot verify correctness |
| [Analysis](../engine/analysis.py) | Existing reusable ranked event interface | Needs normalized event, entity, exposure, currency and period semantics. No second business decision validated here |
| [Reporting](../engine/reporting.py) | Generic cards and static summary reused at all sizes | Narrative and evidence pins belong to a case. M4 charts and navigation need a new case adapter |
| Retail application | Workbook checksums, sheet names, fixed overlap, cancellation rules, Q3, GBP, overrides, support and five slots remain in cases | Never assume applicability to another dataset. The benchmark fee and depot rules likewise stay in benchmark |

Current commands are separate modules. There is no generic intake validator, discovery scheduler, run registry, secure approval service or automated cross-case report builder. A benchmark subprocess is local test isolation. No production orchestrator or autonomous agent was added.

## Minimum proposed handoff

| Input | Required meaning |
| --- | --- |
| Dataset location | Approved local path or source, license, permitted disclosure, format, version and checksum. Identify related tables, joins, grain, keys, types and units |
| Business objective | Decision owner, question, actionable choices, KPI formula, population, materiality, acceptance and tie handling |
| Reporting period | Inclusive start and exclusive end where relevant, time convention, expected calendar and known exclusions |
| Known rules | Required fields, dictionaries, cardinalities, permitted exceptions, reconciliation tolerance, independent verification source |
| Investigation budget | Time, passes, tools, approval boundaries, stop criteria and escalation contact |
| Human approvals | Named source, transformation and release decision makers. Preserve versions, logs, lineage, preview, rollback and validation criteria |

Before any future intake, verify permissions and reject ambiguous units or missing critical definitions. Propose the smallest adapter and a clean and abnormal fixture pair. Require owner acceptance before implementation. This is a proposed contract only. M6 is unauthorized.
