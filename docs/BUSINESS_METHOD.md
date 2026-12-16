# Reusable business investigation method

1. **Define the decision first.** Identify the owner, time horizon, capacity, unit of review, primary KPI, available actions and consequences of prioritizing the wrong case. Freeze approved populations and approvals. Do not repeat quality work without a new discrepancy.
2. **Record the plan before querying.** Distinguish prior observations from new predictions and human questions from AI proposals. Explain why each comparison could change a decision. Fix tie rules, support thresholds and stopping conditions. Follow the [supervised discovery loop](QUALITY_METHOD.md).
3. **Challenge every decision-driving aggregate.** Reconcile components to the whole. Compare value with frequency and exposure. Segment by relevant time, entity, geography and business type. Examine missingness and influential events. Recalculate distinct counts within each segment. A composition effect, repeat posting or small denominator can reverse the aggregate interpretation.
4. **Stress the decision rule.** Compare against a simple baseline. Test credible alternate constraints, thresholds and exclusions one at a time. Record list membership, order, concentration and who would be displaced. State the cost of the proposed trade and ask for approval. Keep the primary KPI fixed.
5. **Validate independently.** Use a second implementation, preferably from an upstream representation. Validate membership, amounts, denominators, segmentation, ordering, ties, extreme cases and null handling. Block release on unexplained mismatches. Reproduce the output. A matching calculation cannot verify a business explanation.
6. **Release aggregate evidence.** For each finding identify the question, source, calculation, magnitude, alternatives, uncertainty, specific follow-up, evidence needed and status. Exclude individual customer and invoice IDs. Never infer savings, intent or causation from a descriptive comparison.

## M3 metric contract

The [plan](ANALYSIS_PLAN.md) specifies the proposed queue. Source A is the approved Q3 view covering 1 July through 30 September 2011 in source time. Values are decimal GBP. A scenario applies only to its stated subset. No approved record or class is changed. All ratios use unrounded inputs. Missing or zero denominators yield null. A count or amount without a divisor is a total over the specified scope.

| Metric / evidence fields | Numerator or calculation | Denominator, population and interpretation |
| --- | --- | --- |
| Gross value, lines, sign | Sum absolute quantity × positive unit price, count lines by recorded quantity sign | No divisor. Eligible A or named segment. All 2,158 Q3 lines have negative quantity |
| Frequency and recurrence | Distinct invoices, dates and calendar months containing eligible lines | No divisor. Per scope, with three possible months. Multiple lines on one invoice count once |
| Breadth | Distinct codes, known customer IDs or country labels | No divisor. Per scope. No imputed ID and no aggregation of unknowns as one buyer |
| Code share and shortlist coverage | Gross for one code or sum for five selected codes in their tested scope | Full A gross, including for comparison lists. Coverage is descriptive, not an expected benefit |
| Invoice or day concentration | Maximum subtotal by invoice or date within scope | Scope gross. Same-day postings can be related even across invoices |
| Residual GBP | Gross less one maximum invoice subtotal, or maximum date subtotal for the date test | No divisor. Per code. This is a ranking statistic, not a deduction from A |
| Customer concentration | Largest known-ID subtotal | Gross with known IDs in the same scope. Unknown line count and GBP are reported separately |
| Geographic concentration | Highest country subtotal, ascending label on ties | Divide by segment gross for share. Country is customer residence as recorded, not necessarily delivery location |
| Extreme exposure | Lines, GBP, distinct dates and observed customer IDs for lines strictly above £971.703 | No divisor. Fixed A P99 within each scope. Counts can overlap other flags |
| Positive activity | Lines, distinct invoices and sum of quantity × price for valid non-C invoices, positive quantity and price, nonblank code | No divisor. Same Q3 period, same code and all countries, from curated data. Zero means no qualifying activity observed |
| Value intensity | Eligible marked gross per code | Same-code positive GBP in Q3. The two populations are not matched, so values above 100% are possible. No probability or reversal rate is estimated |
| Temporal changes | Current minus prior month for a consistent metric, or show levels side by side | No divisor for differences. Calendar months only, no seasonal or working-day adjustment |
| Scenario metrics | Distinct qualifying codes, sums of retained lines and GBP, gross covered by top five, ordinal position, shared codes | Counts and amounts have no divisor. Shared membership out of five proposed slots. No rank for unqualified codes |

## Ranking and evidence conventions

Order gross descending with code ascending on ties. Order frequency by distinct invoice count then gross descending and code ascending. Use the same tie rules after ordering by residual. The leader challenge removes the monetary winner's largest invoice across every code. Tied invoice subtotals use the lowest invoice ID. Other residuals are computed separately per code. No customer or event is actually deleted.

[Business JSON](business.json) has quarter, sign, classification, monthly, month-by-class and country segments. Groups show observed combinations, and distinct counts are not additive. Candidate rows cover the union of all twelve top-five lists. Only observed code-month combinations are emitted. Decimal GBP values are serialized as strings and shares as fractions. The ranking criteria array contains population, minimum invoices, minimum active months and ordering. The event and day orders use the corresponding residual. The known-only test keeps identified lines, ordinary omits fixed P99 lines, and the product and non-service tests reuse M2.3 classes.

**Validation boundary.** SQL reads the frozen DuckDB views. A separate Python replay uses the Parquet mirror as its decoder input, recomputes Q3 and positive eligibility and draws the approved classification split from prior evidence. Both paths share the source and agreed policy. A source change or an unexplained difference blocks the release. The Excel tests independently check the upstream mirror and approved view memberships. No external catalog, credit reasons, original-order links or accounting statements are available.
