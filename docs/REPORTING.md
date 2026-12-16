# M4 | Reporting plan for Q3 2011

The manager can assign five reviews. The analyst must explain which choices depend on classification, coverage or a large posting. Use the approved D007 population and provisional D019 rule. No new business calculations or changes to D016.

| Decision or challenge | Display and rationale | Validated evidence |
| --- | --- | --- |
| How much activity is in scope? | Cards show GBP, distinct invoices, lines and codes for one selected population. Select only released aggregates to avoid summing non-additive counts. | [Business](business.json) quarter and classes |
| Did the busiest month also have the highest value? | Three zero-based monthly columns with a value or invoice selector. Separate scales avoid a misleading dual axis. No forecast or seasonality claim. | months or matching mix rows |
| Is the whole KPI a product measure? | Four directly labelled bars on one scale keep tiny categories readable and the full comparison visible while the selection changes. | classes reconciled to [preparation](preparation.json) |
| Which cases merit the five slots? | Ordered rows with common-scale concentration bars show how much depends on one invoice or day. Keep invoice-adjusted ordering separate from full gross. | candidates, proposed and merchandise rankings |
| Would another mandate change that list? | An ordered code matrix highlights entrants and membership shared with D019. It preserves ties and avoids comparing amounts across different samples. | all twelve rankings |
| Did preparation improve the input? | Same-grain controls, field completeness bars, sheet gaps, overlap evidence and open issues reveal missingness and wider risks that one percentage conceals. | preparation, [profile](quality.json), [overlap](investigation.json), [extended checks](extended.json) |
| What if the analyst discarded flagged lines? | Baseline-scaled bars paired with exact deltas preserve small differences. The full-history exclusion count is separate from the Q3 effect. Scenarios overlap. | extended sensitivity scenarios and preparation controls |

**Delivery** — One offline dashboard with separate decision, quality and sensitivity views. Pair a short management brief with a technical record of evidence and limitations. The report release requires reconciliation, reproducible rendering, visual checks where possible and human review before business use. Reject drift from the reviewed inputs and withhold the ranking until reviewed. Do not generate alternative decisions in the browser.

## Reviewing the release

Open [dashboard.html](../reports/dashboard.html) locally. Its scripts and styles are embedded. The [executive brief](../reports/executive.html) and [technical record](../reports/technical.html) are adjacent files. Keep the docs and cases folders for citations. The following browser captures are static previews.

- [Business and ranking stability](figures/dashboard.png) — Compare operational gross and value after one invoice. Switch the mandate for the product ranking.
- [Supported merchandise](figures/products.png) — The selector updates only cards and monthly measures. The full class comparison and separately labelled mandate remain visible.
- [Quality](figures/quality.png) — Inspect completeness and compare identical source populations.
- [Sensitivity](figures/sensitivity.png) — The relative changes use each validated GBP delta divided by complete Q3 gross. Three are also cross-checked against the preparation fractions. The 11,812 additional exclusions apply to the entire workbook.

Run `python -m cases.publish` after installing [pinned dependencies](../requirements.txt). The case adapter checks the input digest, totals and validation status. It formats existing comparisons, without reranking codes or selecting new exclusions. Reproduce captures by opening the local dashboard in Chrome at 1360 × 1000 CSS pixels and capturing full pages with default controls. The product preview uses the visible viewport with Supported merchandise selected. Captures are review evidence, separate from deterministic HTML generation.

**Owner review pending** — Confirm that five assignments are clear, the scopes and scenarios cannot be confused and the recommended document checks are appropriate. Record approval or requested revisions before proceeding.

## M6 | NYC 311 local release

[Executive](../reports/nyc311/executive.html) uses a common zero-based count scale for three HPD groups and separate denominator labels. [Technical](../reports/nyc311/technical.html) separates late, absent and invalid dates, records page controls and gives raw support for both standardized comparisons. Fixed January population, no filters or financial measures. D028 concerns the recommendation only. Reproduce with `python -m cases.nyc311.publish` from the repository root using the pinned [snapshot](NYC311_INTAKE.md).
