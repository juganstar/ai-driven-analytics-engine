# Initial portfolio release · v1.0.0

[Public repository](https://github.com/juganstar/ai-driven-analytics-engine) · [GitHub release](https://github.com/juganstar/ai-driven-analytics-engine/releases/tag/v1.0.0)

## Repository description

Human-supervised analytics with Python, DuckDB and Plotly. Reproducible retail and NYC 311 case studies, independent validation and a benchmark of AI-assisted investigation.

## Repository topics

`data-analytics` · `data-quality` · `python` · `duckdb` · `sql` · `pandas` · `plotly` · `reproducible-research` · `human-in-the-loop` · `ai-assisted-development` · `open-data` · `portfolio-project`

## Release notes

**v1.0.0 · Supervised analytics across retail and city services**

Explore two operational decisions across 1,415,612 public source records. Follow each recommendation from data quality checks through owner approval, independently verified calculations and offline reports. Run the synthetic dispatch demo without downloading either dataset.

One assisted review improved detection in two of fifteen categories. Three targets remained undetected and no new cause was confirmed. The [trial audit](TRIAL_EVALUATION.md) explains the limitations. This portfolio release includes no raw data, authenticated approval service or autonomous AI execution. Exact NYC replay depends on the preserved snapshot.

[Start here](../README.md) · [Verification](TEST_RESULTS.md) · [Publication commit map](HISTORY.md)

## Distribution boundaries

The owner approved publication under [D032](DECISION_LOG.md). The [MIT License](../LICENSE) covers original project code. Dataset terms and third-party licenses remain separate.

- Daqing Chen, [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep attribution and the description of aggregation and classification with derived materials.
- City of New York, [NYC 311](https://data.cityofnewyork.us/d/erm2-nwe9). The [NYC Open Data FAQ](https://www.nyc.gov/opendata/get-started/FAQs) permits reuse. Retain the [capture notes and terms](NYC311_INTAKE.md), avoid implying City endorsement and check any provider-specific updates before publication.
- Preserve the [Plotly license](../engine/plotly-license.txt) and bundled upstream notices in the offline dashboard. Distribute the reports with their relative evidence links and source credits intact.
