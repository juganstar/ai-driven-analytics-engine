# AI-Driven Analytics Engine

A portfolio project exploring how a data analyst at a small or medium-sized company can automate repetitive analysis while retaining responsibility for data quality, interpretation and business recommendations.

**Current scope** — The owner approved [UCI Online Retail II](docs/DATASET_SELECTION.md) and a review of cancellation-marked lines by stock code, subject to [methodological safeguards](docs/DECISION_LOG.md). M1 ingestion and profiling are next.

## Planned demonstration

Follow one business question from a real public source to a report a reviewer can reproduce. Preserve the original records, flag quality issues and let AI propose explanations. A human reviews proposed changes before cleaning. Deterministic calculations produce the metrics. A separate check tests the findings before the analyst signs off.

The portfolio will show which work the analyst performed, which suggestions AI contributed, what reviewers rejected and how much effort the process took. Claims about time savings require a measured baseline.

## Portfolio constraints

Target approximately 25 hours of human involvement. Prioritize a working end-to-end example and defer extra infrastructure. Protect credentials and confidential information. Paid API dependencies require prior approval. Report uncertainty and avoid causal claims from correlations.

## Project guide

- Start with [current state](PROJECT_STATE.md), [roadmap](TASKS.md) and [operating rules](AGENTS.md).
- Review [business requirements](docs/BUSINESS_REQUIREMENTS.md), [data dictionary](docs/DATA_DICTIONARY.md) and [proposed architecture](docs/ARCHITECTURE.md).
- Inspect [decisions](docs/DECISION_LOG.md), [validation evidence](docs/TEST_RESULTS.md) and [AI contributions](docs/AI_AUDIT_LOG.md).
