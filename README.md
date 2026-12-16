# AI-Driven Analytics Engine

A portfolio project exploring how a data analyst at a small or medium-sized company can automate repetitive analysis while retaining responsibility for data quality, interpretation and business recommendations.

**NYC 311** — The [January 2025 diagnostic](docs/NYC311_FINDINGS.md) reconciles 348,241 requests. Read the [executive brief](reports/nyc311/executive.html) and [technical record](reports/nyc311/technical.html). D028 approves a recommendation for future review only. The workflow below concerns the original retail demonstration.

## Which five cases should operations investigate?

A simulated UK retailer has five review slots. The [Online Retail II](docs/DATASET_SELECTION.md) workbook contains £131,157.38 of eligible cancellation-marked activity in Q3 2011. Only £50,707.97 falls in the provisional merchandise class. The largest code describes marketplace fees. Treating every marked line as a product problem could send the investigation to the wrong team.

**Open locally** — Double-click [dashboard.html](reports/dashboard.html) in a browser with JavaScript enabled. The Plotly dashboard works offline without a server or source data. Use the population selector for the cards and monthly chart. Change the investigation mandate independently. Wide tables scroll horizontally on phones. Read the [executive brief](reports/executive.html) or [technical report](reports/technical.html) alongside it. Keep the repository layout for evidence links.

**Preview on GitHub** — HTML files need a local browser. These captures show the actual offline dashboard.

| [Complete activity and rankings](docs/figures/dashboard.png) | [Merchandise selection](docs/figures/products.png) |
| --- | --- |
| [Data quality and preservation](docs/figures/quality.png) | [Hypothetical exclusions](docs/figures/sensitivity.png) |

![Supported merchandise compared with the full quarter](docs/figures/products.png)

## What the evidence changes

- **Operational review** — AMAZONFEE, M, D, 71477 and 22423 cover £80,566.65, or 61.43% of complete marked value. Finance can reconcile the first three. Operations can trace the last two. The amounts establish neither losses nor savings.
- **Decision sensitivity** — Two same-day invoices account for 98.70% of 71477. The owner retained that targeted check. POST is the alternative if activity across dates matters more. Only two choices carry over to a merchandise-only review. See the [five cases and challenges](docs/BUSINESS_FINDINGS.md).
- **Data quality** — Cell completeness of 97.103% masks 243,007 missing customer IDs. Excluding unidentified Q3 lines would reduce the KPI by 41.88%. A blanket repeat rule would suppress 11,812 more workbook positions than the evidence supports.

## How the workflow runs

```mermaid
flowchart LR
  A[Unchanged UCI workbook] --> B[Typed Parquet + source positions]
  B --> C[Profile and investigate]
  C --> D[Owner approval]
  D --> E[Reversible DuckDB views]
  E --> F[SQL analysis]
  B --> G[Python Decimal replay]
  G --> H{Reconcile}
  F --> H
  H -->|Match| I[Aggregate JSON]
  I --> J[Offline dashboard + reports]
  J --> K[Human review]
  H -->|Difference| L[Withhold release]
```

The [analysis plan](docs/ANALYSIS_PLAN.md), [method](docs/BUSINESS_METHOD.md), [validated aggregates](docs/business.json) and [visualization rationale](docs/REPORTING.md) connect each decision to its calculation. The generic engine handles ingestion, profiling, approved projections, ranking and presentation. Case adapters define retail rules and interpretations.

All 1,067,371 source lines remain available. See the [preparation report](docs/PREPARATION.md), [quality profile](docs/quality.md), [overlap investigation](docs/INVESTIGATION.md), [extended review](docs/EXTENDED_REVIEW.md) and [quality method](docs/QUALITY_METHOD.md).

## Reproduce the workflow

For **reporting only**, run the first two setup commands and then `.\.venv\Scripts\python.exe -m cases.publish` using the checked-in evidence. The report command overwrites the three HTML files. It stops on evidence drift. For a full local replay, use the whole sequence below.

Run from the repository root in PowerShell with Python 3.12. The reference environment used Python 3.12.16 on Windows. The source command downloads the [UCI archive](https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip) if absent. Subsequent runs reuse and verify local originals.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m cases.source
.\.venv\Scripts\python.exe -m cases.report
.\.venv\Scripts\python.exe -m cases.investigate
.\.venv\Scripts\python.exe -m cases.extended
.\.venv\Scripts\python.exe -m cases.curate --dry-run
.\.venv\Scripts\python.exe -m cases.curate
.\.venv\Scripts\python.exe -m cases.business
.\.venv\Scripts\python.exe -m cases.publish
.\.venv\Scripts\python.exe -m pytest -q
```

The last command also works before acquisition, skipping snapshot tests. The source command rebuilds ignored Parquet and manifest files in `data/derived/`. The report command overwrites the quality reports and the investigation command regenerates [aggregate evidence](docs/investigation.json). Timings, local download timestamp and derived file hash may vary. Compare the quality JSON `profile` and `retail` sections for reproducibility. A source hash mismatch requires human review. Keep raw and derived records local.

The extended command rechecks M1 and regenerates [extended aggregate evidence](docs/extended.json). After acquisition all commands work offline. The preview prints aggregate JSON and rolls back in memory. Review it before publishing. The normal run builds the ignored local DuckDB catalog and writes [preparation.json](docs/preparation.json). Rebuild after moving the project or recreating the snapshot. Never distribute the catalog or source data.

Open the catalog read-only from the project root for aggregate verification.

```python
import duckdb

with duckdb.connect("data/derived/analytics.duckdb", read_only=True) as db:
    print(db.execute("SELECT count(*), sum(magnitude) FROM q3_all").fetchall())
```

The primary view contains 2,158 eligible lines and £131,157.38 in cancellation-marked activity. Merchandise is a separate provisional interpretation. With the M2.3 catalog already present, run `python -m cases.business` to replay M3. It reads approved data and writes aggregate JSON after independent validation. Run `python -m cases.publish` to regenerate the reports.

**Attribution** — Chen, D. (2012). [Online Retail II](https://doi.org/10.24432/C5CG6D). UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reports summarize the original workbook. No source records are distributed here.

## How reliable are the checks?

[M5 evaluation](docs/EVALUATION.md) compares conventional profiling and configured diagnostics on four synthetic dispatch packets. The [frozen methodology](docs/EVALUATION_METHOD.md) separates anomaly detection, classification and escalation. Both approaches flagged five repeated groups. Neither could distinguish message replays from legitimate loads. Advanced checks found both fee errors but missed a subtle shift and raised one false shift alert.

In [one assisted trial](docs/TRIAL_EVALUATION.md), a separate Codex session found a depot pattern among five already flagged contacts and correctly rejected the false shift alert. It dismissed a genuine shift and two timing errors that the advanced engine had also missed. No additional defect or root cause was confirmed. The evaluator also designed the benchmark. Technical isolation was unverified.

![Measured detection F1 by problem category](docs/figures/discovery.svg)

The [machine-readable results](docs/evaluation.json) include per-category confusion matrices, seven blocked transformations and six timed runs. The first million-row XLSX run took 29.38 seconds on this machine. That measures a four-column test path through a small summary. It cannot establish analyst time savings. See the [runtime chart](docs/figures/runtime.svg) and [reuse audit](docs/REUSE_AUDIT.md).

### Replay M5 without retail data

Use the pinned environment from the setup above. Run from the repository root. Synthetic work files stay under ignored `artifacts/benchmark/` or the system temporary directory.

```powershell
.\.venv\Scripts\python.exe -m benchmark.evaluate
.\.venv\Scripts\python.exe -m benchmark.performance
.\.venv\Scripts\python.exe -m benchmark.report
.\.venv\Scripts\python.exe -m pytest -q tests/test_benchmark.py tests/test_trial.py
```

The first command verifies the freeze, recreates the fixtures and reproduces the original A/B evaluation. The second runs two passes per size. The third re-scores the checked-in C decision extract and replaces the evaluation JSON, report and charts with the local measurements. It runs no model. Wall times, memory and generated workbook hashes can vary. Tests work independently against checked-in evidence.

Evaluators with access to the original sealed submission can also run `python -m benchmark.trial <submission-directory>` to verify hashes, evidence links, decision mapping and time logs without running participant scripts. See the [original protocol](docs/DISCOVERY_TRIAL.md) and [actual review](docs/TRIAL_EVALUATION.md).

## Accountability

- **Implemented through M5.2** — Deterministic Python and SQL, independent replay, offline reporting, controlled synthetic evaluation, assisted trial scoring and automated tests.
- **AI-assisted** — Codex proposed investigations, alternatives and presentation choices, wrote code and interpreted verified outcomes. No model executes inside the workflow.
- **Human-approved** — The owner selected the source, KPI and preparation policy, provisionally accepted the D019 priority rule and approved M4 reporting. No independently authored human hypothesis has been provided.
- **Pending** — A matched manual comparison and independent replication require fresh participants. Autonomous investigation remains a future possibility. Productivity savings have not been measured.

## Portfolio constraints

Target approximately 25 hours of human involvement. Prioritize a working end-to-end example and defer extra infrastructure. Protect credentials and confidential information. Paid API dependencies require prior approval. Report uncertainty and avoid causal claims from correlations.

## Project guide

- Start with [current state](PROJECT_STATE.md), [roadmap](TASKS.md) and [operating rules](AGENTS.md).
- Review [business requirements](docs/BUSINESS_REQUIREMENTS.md), [data dictionary](docs/DATA_DICTIONARY.md) and [architecture](docs/ARCHITECTURE.md).
- Inspect [decisions](docs/DECISION_LOG.md), [validation evidence](docs/TEST_RESULTS.md) and [AI contributions](docs/AI_AUDIT_LOG.md).
