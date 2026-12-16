# Architecture

**PROPOSED** — No implementation or technology choice has been approved. The design below is a candidate for one small, reproducible workflow.

| Stage | Proposed approach | Review evidence |
| --- | --- | --- |
| Acquire | Keep a local, unchanged source snapshot and separate derived files | Source URL, license, retrieval time and checksum |
| Profile | Run deterministic Python and SQL checks for schema, missing values, duplicates and unusual values | Counts and flagged records linked to source identifiers |
| Investigate | Give a human reviewer and AI assistant a minimal, non-sensitive summary | Hypotheses, alternative explanations and checks that could disprove them |
| Clean | Apply only explicitly approved rules to a derived copy | Reviewer, rule version, affected rows and reconciliation |
| Analyze | Calculate metrics in SQL and reproduce key totals independently in Python | Query, parameters, differences and resolution |
| Report | Render a chart and short decision brief from verified outputs | Run identifier, limitations and human sign-off |

## Open choices

- **PROPOSED** — Local files and an embedded SQL engine. Assess data size and formats before selecting storage, engine and Python libraries.
- **PROPOSED** — A manual AI review step with a versioned approval record. Decide the AI interface, safe inputs and approval format before use.
- **PROPOSED** — A local repeatable run producing a static report. Decide the runner, environment pinning, visualization format and independent validation tolerances after defining the KPI.

See the [decision log](DECISION_LOG.md) for approval status.
