# M2.1 | Anomaly investigation and proposals for review

**Decision pending, 16 December 2026.** All 1,067,371 lines remain unchanged. The results below are counts and sensitivity calculations. No cleaned dataset, pair mapping, exclusion flag or revised ranking has been created.

## Do the worksheets contain the same activity?

**Strong evidence of an overlapping export.** The end of Year 2009-2010 and the beginning of Year 2010-2011 contain exactly the same collection of lines, including repeat counts. The common interval runs from 1 December 2010 at 08:26 through 9 December at 20:01 inclusive. There are eight observed dates, with no records on 4 December in either sheet. The workbook alone cannot establish why the overlap occurred.

| Test | Result |
| --- | ---: |
| Lines per sheet in the interval | 22,523 |
| Source lines across both copies | 45,046 |
| Exact groups present on both sheets | 22,202 |
| Distinct typed invoices in the interval | 1,088 |
| Invoices with any discrepancy in their line counts by exact key | 0 |
| Groups found only on one side of the interval | 0 |
| Unmatched occurrences across all eight days | 0 |
| Positions with different line contents in the two ordered blocks | 3,551 |
| Shared groups in Q3 2011 | 0 |

All eight source values and their decoded type tags define a group, including the location of nulls. Lineage is excluded from comparison and retained on the snapshot. For counts A and B per group, the number of matched pairs is the smaller count and the unmatched count is the absolute difference. Each group's invoice and timestamp are part of its key. A second check compared typed Python tuples directly from the workbook using occurrence counts. See [daily evidence](investigation.json) and [tests](TEST_RESULTS.md).

| Occurrences on each sheet | Exact groups | Matched pairs |
| ---: | ---: | ---: |
| 1 | 21,906 | 21,906 |
| 2 | 273 | 546 |
| 3 | 22 | 66 |
| 5 | 1 | 5 |
| **Total** | **22,202** | **22,523** |

The 296 groups that occur multiple times on each sheet account for 321 additional occurrences per copy. The two exports agree even on these frequencies. An ordinary repeated purchase could explain a repeated line within an invoice. That explanation alone does little to explain perfect agreement across 1,088 invoices. The 3,551 positional differences rule out matching on row offsets.

## What would the alternatives change?

| Hypothetical rule | Lines suppressed from calculations | Consequence |
| --- | ---: | --- |
| Keep all lines | 0 | Existing baseline. Full-history aggregates can count the overlap twice |
| Count the verified overlap once | 22,523 | 1,044,848 contributing lines across the workbook, preserving multiplicity within the retained copy. No Q3 2011 change |
| Keep one line per exact group globally | 34,335 | Would also suppress 11,812 occurrences without cross-sheet justification, including six eligible Q3 lines worth £68.94 in gross cancellation-marked activity |

The full-history difference for one copy is **£377,488.45** in signed quantity times price and **£500,216.85** in absolute line magnitudes. These are control totals for reconciliation only. They are neither lost revenue nor the Q3 KPI. The 11,812 additional occurrences comprise 321 within the common block and 11,491 across 10,705 repeated groups confined to one sheet. No reliable unique business line key establishes which within-sheet repeats are erroneous.

## Other observed signals

Counts below use the original snapshot, including both copies. Categories overlap and must not be added.

| Question | Observed evidence | Interpretation and limitation |
| --- | --- | --- |
| Are the quantity exceptions ordinary priced sales? | All 3,457 negative non-C lines have zero price and no customer ID. Of these, 2,689 lack descriptions. The one positive C line has a digit-free code and a manual label | Consistent with adjustments. No reason code establishes intent or justifies reversing signs |
| How do unusual descriptions and prices overlap? | All 4,382 absent descriptions and all four numeric descriptions occur on zero-priced lines without customer IDs. All five negative prices have digit-free codes and no customer ID | Zero is a recorded value. Replacing it, the description or the customer would require evidence outside this pattern |
| Does customer missingness matter in Q3? | 42 of 2,158 eligible lines lack a customer ID, including 10 of the 22 above P99. Of the 42, 33 also have digit-free codes | Requiring a customer ID would change the approved population |
| Are extreme Q3 lines concentrated on one invoice? | The 22 lines above £971.703 occur on 22 different invoices. Sixteen have digit-free codes, versus 139 of 2,158 eligible lines overall | One invoice cannot explain all extremes. The code mix warrants review before interpreting any product ranking |
| What do digit-free descriptions suggest? | Among 139 eligible digit-free lines, 67 are labeled manual, 67 contain a service or adjustment term and five match neither screen. Among the 16 extreme digit-free lines the split is eight and eight | Text is a clue. A code reference or owner confirmation is needed to classify merchandise |

The exploratory screen uses a case-insensitive trimmed exact match for manual and whole words for postage, carriage, fee(s), commission, discount, charge(s) and adjustment(s). It was chosen after seeing the code mix. Results describe this snapshot only. The [D007 criteria](BUSINESS_REQUIREMENTS.md) and [M1 P99 method](DATA_DICTIONARY.md) are unchanged.

## Human decision register

**Owner review, 2026-12-16** — P1, P2 and P3 approved. P4 approved for investigation only. No permanent classification or exclusion approved. No rule has been applied.

| ID | Proposed treatment | Acceptance checks before any release |
| --- | --- | --- |
| P1 | For full-history reporting only, count the common block once in a separate analytical view. Use the earlier sheet as a stable convention. Pair by exact typed key and occurrence number ordered by source row within each key. Keep both IDs locally and retain every source row | Require the frozen hash, exact interval, equal frequencies and zero unmatched lines. Fail closed on any mismatch. Reconcile 22,523 pairs, both GBP controls, 1,044,848 contributing lines and unchanged Q3 eligibility. Restore baseline by disabling the view |
| P2 | Retain every within-sheet repetition. Reject global deduplication | Preserve the six Q3 repeated occurrences and their £68.94. Require original line references before reconsidering |
| P3 | Flag sign, price, description and missing-ID exceptions for review only. Preserve values and types | No flips, imputation or removals. Keep all 42 eligible lines without customer IDs |
| P4 | Review the 139 digit-free Q3 lines first, prioritizing the 16 extremes. Keep them and all P99 flags in the baseline | Seek code definitions before merchandise classification. Any alternate exclusion scenario requires a separate decision and reconciliation |

**Recommendation** — The quarter can proceed without overlap correction once authorized. Reserve P1 for historical comparisons. Prioritize P4 for the quarterly question because business meaning remains unresolved. No causal or financial-loss conclusion follows from these checks.

## Reproduction

Run `python -m cases.investigate` in the project environment with the M1 snapshot present. The [case script](../cases/investigate.py) reads local files, verifies hashes and lineage, and writes only [aggregate JSON](investigation.json). Run `python -m pytest -q` for controlled and snapshot tests. The original workbook check streams both sheets and takes longer than the SQL queries.

Derived aggregates from Chen, D. (2012), [Online Retail II](https://doi.org/10.24432/C5CG6D), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
