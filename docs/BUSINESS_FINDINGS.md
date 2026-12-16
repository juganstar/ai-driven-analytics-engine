# Q3 2011 | Five investigations for the operations manager

**Owner-approved provisional priority order (D019).** Review **AMAZONFEE, M, D, 71477 and 22423**. Ask finance to reconcile the first three and operations to trace the last two. They represent **£80,566.65 (61.43%)** of eligible cancellation-marked activity. This is the amount covered by the proposed reviews. There is no estimate of loss or recoverable savings.

**Evidence status for F01–F09** — DuckDB results matched a separate Python Decimal calculation. All findings use the approved Q3 population A unless a subset is named. Classifications remain provisional. Explanations are hypotheses. The [calculation definitions](BUSINESS_METHOD.md), [pre-analysis plan](ANALYSIS_PLAN.md) and [aggregate data](business.json) document scope, denominators and comparisons.

## F01 · Where should five reviews go?

Rank codes with at least three cancellation invoices across two or more months by **GBP remaining after subtracting their own largest invoice subtotal**. This challenges each code's reliance on a single posting. It leaves 214 qualifying codes out of 897. No record is removed from the primary KPI. Use the rule to prioritize follow-up, not to infer the cost of a recurring problem.

| Priority · finding | Code and description | Gross GBP (rank) | Invoices · active days | Largest invoice | Remaining GBP |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 · F02 | AMAZONFEE · Amazon fee | 46,318.37 (1) | 8 · 4 | 16.04% | 38,890.40 |
| 2 · F03 | M · Manual | 28,096.44 (2) | 64 · 35 | 15.26% | 23,808.81 |
| 3 · F04 | D · Discount | 1,503.94 (7) | 21 · 15 | 28.89% | 1,069.43 |
| 4 · F05 | 71477 · Colour glass star T-light holder | 2,006.10 (6) | 8 · 7 | 49.35% | 1,016.10 |
| 5 · F06 | 22423 · Regency cakestand, 3 tier | 2,641.80 (4) | 32 · 24 | 62.17% | 999.30 |

All five appear in all three months. The rule keeps three of the gross top five and gives up £3,727.87 of gross coverage for two more recurrent cases. The owner accepted this trade for the current review. This rule can underweight new or isolated high-value cases.

### F02 · Do the fee entries match marketplace statements?

**Provisional administrative/service.** Eight lines on eight invoices across four dates, all without customer IDs and all above £971.703. The largest invoice is £7,427.97. Removing it across the quarter leaves AMAZONFEE first at £38,890.40. There is no qualifying positive activity for this code, so intensity is undefined.

**Check** all eight entries against marketplace statements and journal references. Scheduled fee postings and corrections of earlier settlements could both explain the clustering. Request statement dates, account mappings and reversal references before treating any entry as a posting problem. Keep this review separate from product returns.

### F03 · What activity is combined under Manual?

**Ambiguous.** 67 lines on 64 invoices, with 44 known customer IDs. Thirteen lines worth £6,554.34 lack an ID. The largest known account accounts for 19.90% of identified value. Positive activity was £20,505.03 on 66 invoices. The ratio of marked to positive GBP is **137.02%**. The numerator and denominator may represent different kinds of entries.

**Check** the eight extreme lines (£18,741.37) alongside ordinary examples from each month. Ask for posting notes, original invoice links and reason codes. Manual credits for goods and non-product adjustments are both plausible. Quantify their split before proposing new posting categories.

### F04 · Are discount entries consistent with promotion terms?

**Provisional administrative/service.** 26 lines on 21 invoices, 11 known customer IDs, no missing IDs and no extreme lines. August accounts for £1,013.04 on nine invoices. The largest single invoice is £434.51. No qualifying positive D activity exists, so a discount cancellation ratio would be misleading.

**Check** the August invoices against promotion authorizations and original order terms. Routine retrospective rebates and pricing corrections could generate the same pattern. Ask for discount schedules and approval records before recommending a control change.

### F05 · Do two same-day invoices represent one operational event?

**Supported merchandise, fragile priority.** Two £990 extreme lines on distinct invoices and distinct known customer IDs on one July date contribute £1,980 of £2,006.10 (98.70%). The other six invoices contribute £26.10. Across the quarter, seven customer IDs are present. Positive GBP is £4,828.62 on 85 invoices, giving 41.55% value intensity.

**Check** the two documents first. Ask for quantities, linked orders, dispatch batches and credit reasons. A common batch correction could resemble two separate customer issues. The recurrence screen counts invoices and cannot distinguish those explanations. If management prioritizes activity spread across dates, substitute POST **instead of** adding a sixth investigation.

### F06 · Is the cakestand pattern broader than its largest invoice?

**Supported merchandise.** Thirty-two invoices across 24 dates and 26 known customer IDs. A single invoice contributes £1,642.50, yet £999.30 remains. Positive activity is £34,140.69 on 428 invoices, giving 7.74% value intensity. Substantial trading activity could contribute to frequent reversals.

**Check** the large invoice separately and compare reason codes for smaller credits across the three months. Ask for fulfillment records, order links and any inspection notes. Routine volume or one buyer correction could mimic a recurring fulfillment issue. The records do not establish product damage.

## F07 · Does the quarter tell one consistent story?

**No.** The 2,158 eligible lines on 881 invoices total **£131,157.38**. The 878 provisionally supported merchandise codes contribute **£50,707.97**. Provisional service contributes **£50,900.83**, ambiguous activity **£29,533.34** and insufficient evidence **£15.24**. Maintain the four-way reconciliation before interpreting aggregate changes.

| 2011 | All GBP | Invoices | Service GBP | Supported merchandise GBP | Ambiguous + insufficient GBP |
| --- | ---: | ---: | ---: | ---: | ---: |
| July | 37,921.08 | 270 | 11,277.41 | 11,322.36 | 15,321.31 |
| August | 54,333.75 | 278 | 24,506.83 | 22,456.67 | 7,370.25 |
| September | 38,902.55 | 333 | 15,116.59 | 16,928.94 | 6,857.02 |

August leads by GBP, September by invoice count. August's AMAZONFEE entries alone contribute £22,487.17, while merchandise also rises. Check both settlement timing and order mix. Three months cannot establish seasonality.

The UK contributes £118,366.18 (90.25%) across 772 invoices. All AMAZONFEE and 71477 activity is UK-coded. This is a distribution by recorded customer country, not geographic risk. Check posting geography and comparable positive exposure before any country-specific intervention. The 557 known customer IDs do not cover the 42 lines with absent IDs.

## F08 · Which high-value cases would the rule defer?

Gross value alone selects AMAZONFEE, M, 23113, 22423 and 22191 (£84,294.52, 64.27%). **23113** has three September invoices totaling £4,788.21. One known account contributes £4,783.26. **22191** has three invoices totaling £2,449.70, of which one contributes £2,432.70. Only £17 remains. Defer these under the recurring-work brief. Management could prefer the gross list if its remit is individual credit authorization. Neither concentration pattern establishes misconduct.

## F09 · Which assumptions change the choice?

| Alternative | Ordered top five | Shared with proposal |
| --- | --- | ---: |
| Invoice frequency | M, 22423, D, POST, 22699 | 3 |
| Two invoices and one month, five invoices and two months, or three invoices and all three months | AMAZONFEE, M, D, 71477, 22423 | 5 each |
| Set aside largest day per code | AMAZONFEE, M, D, 22423, POST | 4 |
| Exclude service | M, 71477, 22423, 20725, 85099B | 3 |
| Supported merchandise only | 71477, 22423, 20725, 85099B, 22655 | 2 |
| Omit 22 extreme lines | M, D, 22423, POST, BANK CHARGES | 3 |
| Known IDs only | M, D, 71477, 22423, CRUK | 4 |

The largest-day test moves 71477 to 95th. POST has 21 invoices on 20 days and £554.90 after its largest invoice. Two merchandise choices survive the product-only restriction. The investigation mandate matters more than tightening the tested recurrence thresholds. Keep the approved all-activity KPI and retain the targeted same-day trace. POST remains the alternative for a date-dispersed review.

Derived analysis of Chen, D. (2012), [Online Retail II](https://doi.org/10.24432/C5CG6D), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
