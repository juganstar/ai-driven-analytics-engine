# M3 | Business investigation plan

Recorded by Codex on 16 December 2026 before running M3 analysis. M2.3 approval D018 fixes a five-code limit, the D007 metric and the [analytical populations](PREPARATION.md). Prior evidence already identifies large fee and manual entries, missing-ID sensitivity and possible single-invoice effects. The following are proposed tests and prioritization assumptions, not owner predictions.

## Decision and sequence

1. **Magnitude versus recurrence.** Use the frozen Q3 views and published controls. Reconcile all activity to service, uncertain and supported merchandise. Test the original D007 prediction that the leader stays in the monetary top five after removing its largest invoice across all codes. Test whether all five monetary leaders also recur with substantial value beyond one invoice. A large isolated invoice may warrant document review without indicating a recurring process issue.
2. **Challenge the aggregate.** For decision-relevant candidates, compare monthly and country patterns, customers, invoice frequency and positive activity. Test whether apparent recurrence is attributable mainly to one known account, and whether large gross activity simply tracks large positive activity. A missing ID cannot identify a customer. Investigate mix changes when the total and its segments disagree. Do not equate the same quarter's transactions with matched sales and reversals.
3. **Challenge the shortlist.** If the first two passes reveal material differences, vary recurrence requirements, classification scope and extremes. Compare against both value and frequency. Identify fragile selections, substitutes and records management would need. Stop at three iterations or earlier if additional checks cannot affect a decision. Verification replays are not new discoveries.

## Proposed allocation of five investigations

Use all eligible codes. Require at least three distinct cancellation invoices across at least two active months. Three leaves two events after challenging one invoice. Two months filters one-month clusters without requiring an entire quarter. Rank qualifying codes by value remaining after subtracting their own largest invoice subtotal. Break ties by higher full value then ascending code. Take at most five. No weighted score. This prioritizes repeated exposure that can be investigated in accounting or operations. It can miss isolated high-value events and frequent low-value cases.

Preserve gross value ranking separately. Compare against invoice count, relaxed recurrence, five invoices, all three months, removal of fixed M2.2 P99 lines, exclusion of provisional service and merchandise-only scope. Recompute recurrence and subtotals after each change. Diagnose customer and positive activity separately because missing IDs and unsupported denominators could distort a selection rule.

## Validation and release

Only read frozen data. Use DuckDB for primary calculations and Python Decimal over the original Parquet mirror as a separate path. Reconstruct D007 and positive eligibility, use the approved M2.3 classifications and independently check their prior evidence. Compare all released counts, monetary amounts, entity counts, ratios, segment sums, scenario ordering and shortlist membership. Match the M2.3 totals and rerun for identical output. Withhold recommendations on unexplained differences.

Release only aggregates, a KPI dictionary, machine-readable evidence and a short decision brief. Keep customer and invoice identifiers local. No new cleaning, dashboard, API agent or M4. Human approval is required for subsequent action.
