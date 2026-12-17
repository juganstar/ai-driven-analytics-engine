# Initial portfolio release · v1.0.0

[Public repository](https://github.com/juganstar/ai-driven-analytics-engine) · [GitHub release](https://github.com/juganstar/ai-driven-analytics-engine/releases/tag/v1.0.0)

## Repository description

I created this Python and DuckDB framework to help small teams decide what to investigate first. Retail and NYC 311 cases show how I use AI, validate results and challenge recommendations.

## Repository topics

`data-analytics` · `data-quality` · `python` · `duckdb` · `sql` · `pandas` · `plotly` · `reproducible-research` · `human-in-the-loop` · `ai-assisted-development` · `open-data` · `portfolio-project`

## Release notes

**v1.0.0 · Supervised analytics across retail and city services**

I created this project to explore how an analyst on a small team can automate routine checks and still explain which problems deserve attention. The two case studies draw on 1,415,612 source records across UK retail and NYC 311.

I set the business objectives, chose the technology stack and required separate checks in SQL and Python. I used Codex to implement the framework and propose explanations, then reviewed the evidence and decided which recommendations to accept. In retail, I kept a code on the shortlist specifically to investigate two unusually large invoices on the same day. For NYC 311, I limited the recommendation to a future review of the closure process.

I also wanted to know where AI assistance fell short. In one synthetic trial, assisted review improved detection in two of fifteen categories. Three targets remained undetected and no new cause was confirmed. The [trial audit](TRIAL_EVALUATION.md) explains why this comparison cannot isolate the effect of AI or establish time savings.

Run the synthetic dispatch demo without downloading either dataset. The release includes no raw data, authenticated approval service or autonomous AI execution. Exact NYC replay depends on the preserved snapshot.

[Start here](../README.md) · [Verification](TEST_RESULTS.md) · [Publication commit map](HISTORY.md)

## Distribution boundaries

I approved publication under [D032](DECISION_LOG.md). The [MIT License](../LICENSE) covers original project code. Dataset terms and third-party licenses remain separate.

- Daqing Chen, [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep attribution and the description of aggregation and classification with derived materials.
- City of New York, [NYC 311](https://data.cityofnewyork.us/d/erm2-nwe9). The [NYC Open Data FAQ](https://www.nyc.gov/opendata/get-started/FAQs) permits reuse. Retain the [capture notes and terms](NYC311_INTAKE.md), avoid implying City endorsement and check any provider-specific updates before publication.
- Preserve the [Plotly license](../engine/plotly-license.txt) and bundled upstream notices in the offline dashboard. Distribute the reports with their relative evidence links and source credits intact.
