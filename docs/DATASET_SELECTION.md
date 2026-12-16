# M0.2 | Dataset selection

**APPROVED by the owner, 2026-12-16** — Online Retail II for a quarterly review of cancellation-marked invoice lines. The [business brief](BUSINESS_REQUIREMENTS.md) defines the decision and verification criteria. This is the pre-download research record.

## What the sources establish

1. **Retail** — Daqing Chen, [Online Retail II, UCI](https://archive.ics.uci.edu/dataset/502/online+retail+ii), [DOI](https://doi.org/10.24432/C5CG6D). UCI lists 1,067,371 records in a 43.5 MB Excel workbook for a UK online gift retailer, 1 December 2009 through 9 December 2011. Many customers are wholesalers. Its notes identify invoices starting with C as cancellations and prices as sterling. The dataset summary reports missing values, while the unlabeled variable rows show no missing values. Neither the affected fields nor the extent is established.
2. **Hotels** — Nuno Antonio, Ana de Almeida and Luis Nunes, [Hotel booking demand datasets](https://doi.org/10.1016/j.dib.2018.11.126), [original article and tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC6297060/). The authors describe 40,060 resort and 79,330 city bookings with 31 variables each, scheduled arrivals from July 2015 through August 2017. Agent and company NULL categories can mean inapplicable. The resort summary reports 11,122 flagged cancellations versus 10,831 canceled statuses plus 291 no-shows. The totals agree, but a row-level mapping needs verification.
3. **Bikes** — Hadi Fanaee-T, [Bike Sharing, UCI](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset), [DOI](https://doi.org/10.24432/C5W894). UCI lists 17,389 instances, hourly and daily CSV files (1.1 MB and 56.2 KB), and no missing values. These are Capital Bikeshare rental counts for 2011–2012 with weather and calendar attributes. The catalog count is unverified and does not establish a continuous hourly series.

Both UCI records specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the creator and repository, link the source and license, and describe changes. The hotel paper carries the same license and says the data accompany it. Separate attachment terms and file size remain unverified. Article evidence came from indexed publisher and PubMed Central text, as direct page access was restricted.

## Comparison

The judgments below estimate project fit. All checks, analyses and KPIs are possibilities. No anomalies or business outcomes have been observed.

| Criterion | Retail | Hotels | Bikes |
| --- | --- | --- | --- |
| Business relevance | A small trading team can prioritize product investigations | A reservations manager can review booking segments | An operator can plan service hours, with no station breakdown in the listed fields |
| Quality challenges | Conflicting missingness metadata, invoice signs and possible repeated lines need review | Preserve meaningful NULL categories and distinguish no-shows from cancellations | Check hour coverage and reconcile two time grains. Less evidence for cleaning work |
| Financial or operational scope | Quantify recorded cancellation activity in GBP by code | Compare booking outcomes by lead time and segment | Compare observed rental volumes by hour and weather |
| Meaningful KPIs | Cancellation-marked line value, distinct cancellation invoices | Canceled-status share and separate no-show share of bookings | Mean rentals per observed hour, registered share of rentals |
| Anomaly detection | Large single invoices, quantity or price extremes | Unusual stay lengths or lead times, contradictory statuses | Unusual volume against matched weekday and hour |
| AI investigation | Challenge bulk-order, volume and recording explanations | Challenge segment mix and timing explanations, check outcome leakage | Propose seasonal and weather comparisons for spikes |
| Accessibility and license | Public UCI workbook, clear attribution terms | Public article with supplements, confirm file terms first | Public UCI CSVs, clear attribution terms |
| Reproducibility | DOI and workbook checksum, map every sheet and source row | DOI and two file hashes, retain property labels and parsing rules | DOI and small files, fix time grain and reconcile totals |
| Technical complexity | Moderate. Excel import and line interpretation dominate | Moderate. More fields and status semantics, fewer rows | Low. Small aggregated tables |
| Portfolio value | Connects human cleaning decisions to a monetary ranking and its stability | Strong demonstration of domain definitions and leakage control | Strong time-series checks with fewer line-level decisions |

## Why retail leads

The priority is to show how a reviewer can change or defend a business decision after challenging the evidence. A single high-value invoice could change a product ranking. That makes the effect of a review visible and testable without training a model. Hotels are the strongest alternative for a reservations workflow. Bikes are the easiest to ingest. Retail combines explicit dataset reuse terms, a compact field list and a direct monetary measure, at a higher import cost than bikes.

**Unverified across candidates** — Download availability in this environment, exact headers, row counts, file integrity, key uniqueness, missingness patterns and anomalies. No file contents were sampled. Avoid publishing identifiers or sending rows to AI. Use reviewed aggregates, particularly for customer, agent or company fields. If retail import or code interpretation prevents reliable ranking within M1, bring the evidence back for review before changing scope.
