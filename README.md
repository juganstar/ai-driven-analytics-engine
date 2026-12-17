# AI-Driven Analytics Engine

**Where should an analyst spend limited review time?** This Python and DuckDB framework turns messy operational records into a shortlist a manager can challenge. It shows how missing data, unusual transactions and competing definitions change the decision. SQL calculates the results, independent Python checks reproduce them, and a human owner approves the scope and rules.

[Dashboard preview](docs/figures/dashboard.png) · [Retail case](docs/BUSINESS_FINDINGS.md) · [NYC 311 case](docs/NYC311_FINDINGS.md) · [AI benchmark](docs/EVALUATION.md) · [Quick start](#quick-start-without-source-data)

| Evidence | What it shows |
| --- | --- |
| **1,415,612 source records** across **two domains** | 1,067,371 retail lines and 348,241 municipal service requests. This counts source positions, including repeated lines. |
| **10 quality dimensions** and **86 regression tests** | [Quality method](docs/QUALITY_METHOD.md) and [validation evidence](docs/TEST_RESULTS.md) cover lineage, approval gates, failure recovery and report reconciliation. |
| **2 of 15 detection categories improved** | One supervised Codex review found a missed pattern and removed a false alert. Three targets remained undetected. |
| **Zero changes to the shared engine during M6** | [NYC reuse](docs/REUSE_AUDIT.md) required a new JSON adapter, operational rules, verification and report content. M7 later added the common CLI. |

**Stack** · Python 3.12, Pandas, DuckDB SQL, OpenPyXL, Parquet, Plotly and Pytest. Codex contributed to implementation and interactive investigation. The executable workflow makes no model calls.

## Two decisions from real data

| | Online Retail II · UK retailer | NYC 311 · municipal services |
| --- | --- | --- |
| Decision | Which five codes warrant review in Q3 2011? | Where might a review of January 2025 service handling start? |
| Evidence | The five selected codes account for **£80,566.65** of **£131,157.38** in eligible cancellation-marked activity, or **61.43%**. The largest represents fees. | **7,076 of 10,000** HPD unsanitary-condition requests lacked a valid recorded closure within seven days. Of those, 7,048 closed later and 28 lacked a date. |
| What could change the decision? | Prioritizing activity across days replaces 71477 with POST. Missing customer IDs affect 243,007 source lines. Excluding unidentified Q3 activity would remove the leading fee review. | Door/window had a higher rate but fewer flags. For plumbing, weighting phone and online requests to a common case mix reduced the gap from 8.58 to 2.18 percentage points. |
| Decision boundary | The owner retained the provisional five-code rule. Recorded cancellation activity cannot establish financial loss or savings. | The owner accepted a recommendation for future review only. Closure records do not establish cause, compliance or time to actual service. |
| Evidence | [Findings](docs/BUSINESS_FINDINGS.md) · [Executive brief](reports/executive.html) · [Technical report](reports/technical.html) | [Findings](docs/NYC311_FINDINGS.md) · [Executive brief](reports/nyc311/executive.html) · [Technical report](reports/nyc311/technical.html) |

### Explore the reports

Open [the dashboard](reports/dashboard.html) locally with JavaScript enabled. All five HTML files work offline with the repository layout intact. On GitHub, select a screenshot to enlarge it.

| [Priorities and ranking sensitivity](docs/figures/dashboard.png) | [Completeness and source lineage](docs/figures/quality.png) |
| --- | --- |
| [![Quarterly cancellation activity and alternative review priorities](docs/figures/dashboard.png)](docs/figures/dashboard.png) | [![Field completeness and before-and-after checks for preserved source records](docs/figures/quality.png)](docs/figures/quality.png) |

[Merchandise view](docs/figures/products.png) · [Hypothetical exclusions](docs/figures/sensitivity.png) · [Report design](docs/REPORTING.md)

## Architecture and analytical workflow

```mermaid
flowchart TD
    R[Retail workbook and Parquet] --> A[Retail adapter]
    N[NYC 311 JSON pages] --> B[NYC adapter]
    A --> C[Shared CLI and source verification]
    B --> C
    C --> D[Profile and quality checks]
    D --> E[Aggregate handoff for interactive Codex review]
    E --> F{Owner decision recorded?}
    F -->|Pending| G[Save checkpoint and pause]
    G -->|Resume| F
    F -->|Approved| H[Retail reversible views or NYC read-only inputs]
    H --> I[Case-specific SQL]
    H --> J[Independent Python replay from source inputs]
    I --> K{Results agree?}
    J --> K
    K -->|No| L[Withhold reports and record error]
    K -->|Yes| M[Offline reports and audit record]
```

The [shared runner](engine/workflow.py) owns checkpoints, artifact hashes and report comparisons. [Retail](cases/retail_workflow.py) and [NYC](cases/nyc311/workflow.py) supply business logic. Independent calculations use a second implementation by the same author. A match verifies calculation consistency, while real-world accuracy requires further evidence. [Architecture](docs/ARCHITECTURE.md) · [Execution contract](docs/EXECUTION.md)

## Quick start without source data

From the repository root in PowerShell, use Python 3.12. Installation requires access to the pinned packages. The synthetic demo runs locally without a dataset download, API key or AI service.

```powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
& $py -m pip check
& $py -m cases list
& $py -m benchmark.evaluate
& $py -m pytest -q tests/test_benchmark.py tests/test_trial.py
```

Expect two registered cases, a successful safety check and 13 passing tests. Inspect `artifacts/benchmark/evaluation.json` for newly computed baseline and advanced results. The demo leaves the interactive arm pending. [Published evaluation evidence](docs/evaluation.json) includes the historical assisted trial.

- [Full retail reproduction](docs/EXECUTION.md#retail-reproduction) uses a pinned UCI workbook and checks the preparation preview.
- [NYC acquisition and reproduction](docs/EXECUTION.md#nyc-311-reproduction) requires the exact local snapshot. The live source changes and may no longer reproduce the captured bytes.
- [Automated tests](docs/EXECUTION.md#automated-tests) distinguish the data-free checks from the full suite.
- [Interactive Codex review](docs/EXECUTION.md#codex-assisted-investigation) explains the manual handoff and approval boundary.

## What did AI-assisted review add?

A synthetic dispatch benchmark compared basic profiling (A), configured diagnostics (B) and a separate Codex session reviewing B (C). The review identified a depot pattern among already flagged missing contacts and rejected a false shift alert. It also dismissed a real shift and two timing errors. No new defect or root cause was confirmed.

![Detection F1 across 15 benchmark categories, comparing basic, advanced and assisted checks](docs/figures/discovery.svg)

This was a single trial. The benchmark designer also scored the results. Participant isolation was unverified, and there was no matched human-only comparison. The differences cannot isolate the effect of AI or establish productivity savings. [Scoring method](docs/EVALUATION_METHOD.md) · [Trial audit](docs/TRIAL_EVALUATION.md) · [Full results](docs/EVALUATION.md)

## Responsibility and limits

The **project owner** chose and approved scope, sources, KPIs, preparation policy and recommendations. **Codex** wrote implementation code, tests and documentation, proposed hypotheses and alternatives, and interpreted verified outcomes. [Owner decisions](docs/DECISION_LOG.md) · [AI audit](docs/AI_AUDIT_LOG.md) · [Commit history mapping](docs/HISTORY.md)

This feature-complete portfolio version assumes a trusted local checkout. Approval references do not authenticate a person. New datasets require reviewed adapters. Future work could test a matched human comparison, independent adjudication and authenticated approvals. Production deployment and autonomous investigation are outside this release.

## Sources and licensing

- Daqing Chen, [Online Retail II](https://doi.org/10.24432/C5CG6D), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reports aggregate, classify and visualize source lines. [Dictionary and provenance](docs/DATA_DICTIONARY.md)
- City of New York, [311 Service Requests](https://data.cityofnewyork.us/d/erm2-nwe9), NYC Open Data. The reports summarize a limited January projection. [Terms, attribution and capture](docs/NYC311_INTAKE.md)
- Original project code is available under the [MIT License](LICENSE). The dashboard retains [Plotly's MIT notice](engine/plotly-license.txt) and bundled third-party notices. Dataset and third-party rights remain subject to their own terms. No raw datasets are distributed.
