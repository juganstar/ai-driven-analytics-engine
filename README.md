# AI-Driven Analytics Engine

A portfolio project exploring how a data analyst at a small or medium-sized company can automate repetitive analysis while retaining responsibility for data quality, interpretation and business recommendations.

**Implemented through M2.2** — A reusable Excel ingestion and quality engine and its first case, [Online Retail II](docs/DATASET_SELECTION.md). Inspect the [quality report](docs/quality.md), [overlap investigation](docs/INVESTIGATION.md), [extended review](docs/EXTENDED_REVIEW.md) and [quality method](docs/QUALITY_METHOD.md). All 1,067,371 source lines are preserved. Scenario labels are provisional. No cleaning has been applied.

## Reproduce the profile

Run from the repository root in PowerShell with Python 3.12. The reference environment used Python 3.12.16 on Windows. The source command downloads the [UCI archive](https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip) if absent. Subsequent runs reuse and verify local originals.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m cases.source
.\.venv\Scripts\python.exe -m cases.report
.\.venv\Scripts\python.exe -m cases.investigate
.\.venv\Scripts\python.exe -m cases.extended
.\.venv\Scripts\python.exe -m pytest -q
```

The last command also works before acquisition, skipping snapshot tests. The source command rebuilds ignored Parquet and manifest files in `data/derived/`. The report command overwrites the quality reports and the investigation command regenerates [aggregate evidence](docs/investigation.json). Timings, local download timestamp and derived file hash may vary. Compare the quality JSON `profile` and `retail` sections for reproducibility. A source hash mismatch requires human review. Keep raw and derived records local.

The extended command rechecks M1 and regenerates [extended aggregate evidence](docs/extended.json), including code-level scenario ranks. It needs no network access after acquisition. Run it against the frozen snapshot only. The owner approved P5–P6 for controlled preparation.

**Attribution** — Chen, D. (2012). [Online Retail II](https://doi.org/10.24432/C5CG6D). UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reports summarize the original workbook. No source records are distributed here.

## Planned demonstration

Follow one business question from a real public source to a report a reviewer can reproduce. Preserve the original records, flag quality issues and let AI propose explanations. A human reviews proposed changes before cleaning. Deterministic calculations produce the metrics. A separate check tests the findings before the analyst signs off.

The portfolio will show which work the analyst performed, which suggestions AI contributed, what reviewers rejected and how much effort the process took. Claims about time savings require a measured baseline.

## Portfolio constraints

Target approximately 25 hours of human involvement. Prioritize a working end-to-end example and defer extra infrastructure. Protect credentials and confidential information. Paid API dependencies require prior approval. Report uncertainty and avoid causal claims from correlations.

## Project guide

- Start with [current state](PROJECT_STATE.md), [roadmap](TASKS.md) and [operating rules](AGENTS.md).
- Review [business requirements](docs/BUSINESS_REQUIREMENTS.md), [data dictionary](docs/DATA_DICTIONARY.md) and [architecture](docs/ARCHITECTURE.md).
- Inspect [decisions](docs/DECISION_LOG.md), [validation evidence](docs/TEST_RESULTS.md) and [AI contributions](docs/AI_AUDIT_LOG.md).
