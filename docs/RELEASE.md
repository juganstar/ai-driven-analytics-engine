# Initial portfolio release · proposed

## Repository description

Human-supervised analytics with Python, DuckDB and Plotly. Reproducible retail and NYC 311 case studies, independent validation and a benchmark of AI-assisted investigation.

## Suggested topics

`data-analytics` · `data-quality` · `python` · `duckdb` · `sql` · `pandas` · `plotly` · `reproducible-research` · `human-in-the-loop` · `ai-assisted-development` · `open-data` · `portfolio-project`

## Release notes

**v1.0.0 · Supervised analytics across retail and city services**

Explore two operational decisions across 1,415,612 public source records. Follow each recommendation from data quality checks through owner approval, independently verified calculations and offline reports. Run the synthetic dispatch demo without downloading either dataset.

One assisted review improved detection in two of fifteen categories. Three targets remained undetected and no new cause was confirmed. The [trial audit](TRIAL_EVALUATION.md) explains the limitations. This local portfolio release includes no raw data, authenticated approval service or autonomous AI execution. Exact NYC replay depends on the preserved snapshot.

[Start here](../README.md) · [Verification](TEST_RESULTS.md) · [Publication commit map](HISTORY.md)

## Distribution boundaries

This is proposed release copy. No release or tag has been created. The owner has not chosen a project code license. Do not describe the repository as open source or assume that a data license covers the implementation. See [GitHub licensing guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository).

- Daqing Chen, [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep attribution and the description of aggregation and classification with derived materials.
- City of New York, [NYC 311](https://data.cityofnewyork.us/d/erm2-nwe9). The [NYC Open Data FAQ](https://www.nyc.gov/opendata/get-started/FAQs) permits reuse. Retain the [capture notes and terms](NYC311_INTAKE.md), avoid implying City endorsement and check any provider-specific updates before publication.
- Preserve the [Plotly license](../engine/plotly-license.txt) and bundled upstream notices in the offline dashboard. Distribute the reports with their relative evidence links and source credits intact.
