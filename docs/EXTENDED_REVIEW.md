# M2.2 | Extended quality review and cleaning policy

**Human review required.** Keep all 2,158 eligible Q3 2011 lines as the reference. Resolve fee and manual entries before interpreting the list as merchandise. The quarter contains £131,157.38 of gross cancellation-marked activity. This is a screening measure, with no inference about actual losses, refunds or returns.

[Aggregate evidence](extended.json) contains the calculations, including all 897 stock codes under `sensitivity.codes`. [Methods](QUALITY_METHOD.md) define the screens. The [M2.1 register](INVESTIGATION.md) remains the authority for P1–P4. No cleaned file, operational label or revised KPI has been created.

## Anomaly register

Each section below inherits its register classification. Measured counts have high confidence for the frozen inputs. Confidence in meaning is lower without external records. Seven open issues require context or policy decisions. E1 is closed. No confirmed quality defect was established.

| ID | Classification | Evidence and outstanding question |
| --- | --- | --- |
| A1 | OBSERVED ANOMALY | Missingness is concentrated. Would requiring known customers distort the decision? |
| A2 | OBSERVED ANOMALY | Multiple timestamps and countries. Are changes allowed within the account or invoice lifecycle? |
| A3 | POTENTIAL BUSINESS EXCEPTION | Multiple descriptions and mixed price baskets. Are these revisions, services or adjustment lines? |
| A4 | INSUFFICIENT EVIDENCE | Gaps and distribution shifts require a trading calendar and extract history |
| A5 | OBSERVED ANOMALY | Extreme values and group disagreement require contextual review |
| A6 | POTENTIAL BUSINESS EXCEPTION | Fee, manual, sample and charge entries lack approved product definitions |
| A7 | OBSERVED ANOMALY | The shortlist changes across scenarios. Which population should the owner use? |
| E1 | EXPECTED BEHAVIOR | The verified 2010 overlap cannot affect Q3 2011. Both calculations agree |

## A1 · Completeness and exposure

Full-history counts include both worksheets unchanged. Customer IDs are absent on 243,007 lines. Those lines represent £3,820,119.740 in absolute line magnitudes and £2,638,958.180 signed. Those are raw controls, including the overlap and all signs. Do not combine them with Q3 cancellation values.

| Stratum | Customer ID missing / lines | Contrast |
| --- | ---: | --- |
| Earlier sheet | 107,927 / 525,461 | 20.54% versus 135,080 / 541,910 (24.93%) later |
| Month | 21.18% in November 2010 | 35.92% in December and 37.66% in January 2011 |
| Country | UK 240,029 / 981,330 | Germany 0 / 17,624. All 4,382 absent descriptions occur on UK lines |
| Invoice type | C 750 / 19,494 | Other 242,257 / 1,047,877 |
| Stock code | DOT 1,430 / 1,446 | 659 codes always missing customer, 128 never missing. Some have very few observations |
| Quantity | 0–10 units 228,370 / 783,516 | Above 100 units 602 / 10,561 |
| Unit price | Zero 6,131 / 6,202 | All five negative price lines lack customer IDs |
| Absolute line magnitude | Over £0 through £20, 210,326 / 857,480 | Above £100, 3,547 / 28,203 |

Both missing fields are segmented in the JSON. Stock output retains concentrations and top ten counts for each missing field. Missing ID is uniform within each invoice. All 4,382 absent descriptions occur with absent customers and zero prices. There is no basis for filling customer identities.

Only 42 eligible Q3 lines lack a customer ID (1.95%), yet they account for £54,930.94 (41.88%). Ten of those lines also exceed P99 and account for £50,012.05. All eight AMAZONFEE lines fall in that intersection. These screens overlap materially.

## A2–A3 · Candidate relationships and business consistency

One observed dependent value per non-null determinant is the candidate rule. The denominator excludes keys with no known dependent. Affected lines count all complete pairs belonging to conflicting keys. No row is identified as the wrong one.

| Candidate | Conflicting / assessable keys | Affected lines | Months with a within-month conflict |
| --- | ---: | ---: | ---: |
| Invoice → Customer ID | 0 / 44,876 | 0 | 0 |
| Invoice → Country | 0 / 53,628 | 0 | 0 |
| Invoice → InvoiceDate timestamp | 83 / 53,628 | 5,796 | 23 |
| StockCode → Description | 1,232 / 4,950 | 424,169 | 25 |
| Customer ID → Country | 13 / 5,942 | 2,190 | 7 |

- **EXPECTED BEHAVIOR** under the two candidate rules with zero conflicts. Customer identity remains unknown for 8,752 entire invoices. All 83 timestamp conflicts stay on one calendar day, 80 span at most a minute and the maximum is nine minutes. Entry timing is plausible. Country changes could reflect relocation, account sharing or erroneous assignment. No account history is available.
- Of 5,305 codes, 355 have no description and 2,096 mix present and missing labels. Case and edge-space normalization for comparison reduces 1,232 conflicts to 1,212. Restricting that comparison to positive prices leaves 622. November 2011 has 169 within-month conflicts. Five eligible Q3 codes have multiple labels, including spelling and word-order changes. No descriptions were rewritten.
- Across 53,628 invoices, 125 mix zero and nonzero prices, none mix quantity signs and 20 mix digit-free and digit-bearing eligible Q3 codes. Dropping whole invoices would conflate line types.
- All 3,457 negative non-C lines have zero price and no customer ID. Only 380 descriptions contain the exploratory substrings damage, lost, check, adjust, stock or fault. The one positive C line is labeled Manual. These patterns support investigating adjustments. They do not prove a stock movement or justify flipping signs.

## A4 · Temporal coverage

All 25 calendar months appear. There are 604 observed days, 135 absent days in 108 runs and no backward timestamp steps within sheets. Nine months lack at least one boundary date per [M1](quality.md). The last extract ends 9 December 2011. The 11-day gaps from 24 December through 3 January recur twice. Closures and missing extracts cannot be distinguished without records of expected trading.

The six-month rolling volume screen flags September–November in both 2010 and 2011. Volume rises from 35,284 to 50,226 lines in August–September 2011. C lines rise from 668 to 805 while their share falls from 1.89% to 1.60%. September is the only cancellation-rate flag. The last month's 25,526 lines after November's 84,711 do not establish a demand collapse.

Missingness flags occur in December 2010 and January 2011. Counting the shared December block once hypothetically gives 15,631 absent IDs in 42,481 lines (36.80%). The extra copy alone cannot explain the jump. The later sheet's median price is £2.08 versus £2.10 earlier, median quantity is three in both and C shares are 1.71% versus 1.94%. Price P95 falls from £9.95 to £8.95 in September 2011. Quantity P95 falls from 36 to 25 in October. Rolling P95 screens flag five price months and two quantity months. Flat history leaves five price and two quantity windows unscored beyond the initial six. Small nonzero MADs can amplify small changes. No seasonal model was fitted.

## A5 · Robust screens

Global counts use 1,067,371 lines. Groups are stock codes. The last two columns compare only observations with both IQR tests available.

| Metric | Global IQR | Global MAD | Outside P01–P99 | Group IQR flags / assessed | Group MAD flags / assessed | Global only | Group only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Quantity | 116,489 | 143,321 | 20,229 | 84,898 / 1,025,165 | 99,627 / 945,658 | 46,963 | 31,127 |
| Unit price | 68,105 | 68,100 | 21,213 | 33,589 / 420,208 | 30,461 / 172,636 | 17,045 | 27,046 |
| Absolute line GBP | 88,228 | 74,704 | 19,267 | 91,813 / 1,036,908 | 105,074 / 1,001,302 | 24,644 | 30,201 |

There are 9,194 lines in groups smaller than 20. Group price MAD is zero on 885,541 further lines. Lack of a score does not establish normality. The two lines at absolute quantity 80,995 both have magnitude £168,469.60. One carries the C prefix. The symmetry merits review without inferring an original-purchase link. Both price endpoints (−£53,594.36 and £38,970) have digit-free codes.

## A6 · Proposed interpretation of Q3 codes

All labels below are provisional. The 139 digit-free lines total £79,773.97 (60.82%). Of 22 extreme lines across 22 invoices, eight are AMAZONFEE and eight are Manual. Six others have merchandise support. An additional targeted full-history description screen finds 470 digit-bearing lines across 13 codes, including two eligible charges. It is a limited screen, not an exhaustive catalog.

| Code and observed description | Lines / invoices | GBP | Share | Largest invoice GBP | Proposed interpretation and uncertainty |
| --- | ---: | ---: | ---: | ---: | --- |
| AMAZONFEE · AMAZON FEE | 8 / 8 | 46,318.37 | 35.315% | 7,427.97 | Service. All eight extreme, possible platform settlement or fee reversal |
| M · Manual | 67 / 64 | 28,096.44 | 21.422% | 4,287.63 | Ambiguous. Manual entries can cover goods or corrections |
| D · Discount | 26 / 21 | 1,503.94 | 1.147% | 434.51 | Administrative. Possible discount adjustment linked to goods |
| BANK CHARGES · Bank Charges | 5 / 5 | 1,162.09 | 0.886% | 612.46 | Service. Allocation or reimbursement unknown |
| CRUK · CRUK Commission | 6 / 6 | 1,139.03 | 0.868% | 608.66 | Service. Commission basis unknown |
| S · SAMPLES | 5 / 2 | 799.20 | 0.609% | 525.23 | Ambiguous. Could represent physical samples or an adjustment |
| POST · POSTAGE | 22 / 21 | 754.90 | 0.576% | 200.00 | Service. Delivery charge or associated correction |
| 23444 · Next Day Carriage | 1 / 1 | 15.00 | 0.011% | 15.00 | Service. Exact delivery wording, unlike a carriage lantern |
| 23574 · PACKING CHARGE | 1 / 1 | 7.50 | 0.006% | 7.50 | Service. May cover packaging supplied with goods |

Scenario definitions use trimmed code and uppercased, edge-trimmed descriptions. One of the seven exact fee, discount, commission or delivery labels above proposes service or administrative activity. For provisional merchandise require a single alphabetic-bearing normalized description, a code with a digit, no screened service, manual or sample label, and at least five distinct positive-quantity, positive-price non-C invoices with that code and label in January–September 2011. The support period includes Q3 and is descriptive. Support establishes recurrence, not product identity. Otherwise mark ambiguous. The five-invoice cutoff is an AI assumption tested against ten.

| Proposal | Codes | Lines | GBP | Above P99 |
| --- | ---: | ---: | ---: | ---: |
| Administrative or service | 7 | 69 | 50,900.83 | 8 |
| Merchandise | 878 | 1,977 | 50,707.97 | 6 |
| Ambiguous | 12 | 112 | 29,548.58 | 8 |

Ambiguous includes Manual, Samples, five changing descriptions and five weakly supported product-like descriptions. Legitimate new items could have few invoices. Recurring service charges can look like merchandise. Confirm against a catalog and posting definitions before approval. In the JSON, support for multiple labels refers to the lexically first normalized label only and never qualifies those codes. Missing scenario ranks mean no retained lines. Share is a fraction of baseline, events are distinct invoices and largest event is the maximum invoice subtotal for that code.

## A7 · Independent hypothetical comparisons

Each scenario starts from D007. No treatments are stacked except the stricter support test. Sort exact decimal code totals descending then code ascending. Concentration is the top five share of each scenario's total. The threshold £971.703 is fixed from baseline, with ties retained.

| Scenario | Lines | GBP | Change | Top five in rank order | Concentration |
| --- | ---: | ---: | ---: | --- | ---: |
| All eligible | 2,158 | 131,157.38 | — | AMAZONFEE, M, 23113, 22423, 22191 | 64.27% |
| Without proposed service | 2,089 | 80,256.55 | −38.81% | M, 23113, 22423, 22191, 71477 | 49.82% |
| Supported merchandise | 1,977 | 50,707.97 | −61.34% | 23113, 22423, 22191, 71477, 22835 | 26.05% |
| Without the 22 extremes | 2,136 | 54,891.08 | −58.15% | M, D, BANK CHARGES, CRUK, 22423 | 25.80% |
| Known customers only | 2,116 | 76,226.44 | −41.88% | M, 23113, 22423, 22191, 71477 | 43.85% |
| Global exact deduplication | 2,152 | 131,088.44 | −0.053% | AMAZONFEE, M, 23113, 22423, 22191 | 64.30% |
| P1 overlap counted once | 2,158 | 131,157.38 | 0% | AMAZONFEE, M, 23113, 22423, 22191 | 64.27% |
| Support threshold ten | 1,960 | 50,140.78 | −61.77% | 23113, 22423, 22191, 71477, 22835 | 26.35% |

Only 22423 (Regency cakestand) stays in all eight shortlists. Its 32 lines on 32 invoices total £2,641.80, including £1,642.50 on one invoice. It moves between ranks two and five. Without extremes, 22191 falls from fifth to 395th and 23113 falls from third to sixth. The supported list survives the threshold change, but 22835 rests on one cancellation invoice. Removing customers with missing IDs produces the same top five as excluding services for different reasons. Neither list validates the other.

## Quality indicators

These are separate diagnostics under the [indicator contract](QUALITY_METHOD.md). Their rates use different populations. A count of flagged occurrences does not imply any should be removed.

| Indicator | Measured result |
| --- | --- |
| Completeness | 8,291,579 / 8,538,968 source cells, 97.103% |
| Type validity | 8,291,575 / 8,291,579 present cells, 99.99995% |
| Exact repeat candidates | 67,242 / 1,067,371 lines, 6.300% |
| Sign exceptions | 3,458 / 1,067,371 lines, 0.324% |
| Absolute line IQR flags | 88,228 / 1,067,371 lines, 8.266% |
| Quarantined | 0 / 1,067,371 lines, 0% |
| Preserved | 1,067,371 / 1,067,371 source positions, 100% |
| Unresolved issues | Seven open register entries A1–A7 |
| Candidate rule coverage | 5 / 5 requested dependencies tested |
| Sensitivity | From unchanged to −61.77% across the eight scenarios |
| Flagged activity | £76,266.30 above Q3 P99, £54,930.94 missing customer, £50,900.83 proposed service, £68.94 within-sheet excess. Categories overlap |

## Cleaning policy and decisions

**Subsequent review** — The owner approved the following P5 and P6 proposals under [D015](DECISION_LOG.md). The diagnostics above remain the pre-treatment baseline.

- **Approved P1–P3** remain as documented. Keep all raw rows and lineage, retain within-sheet repeats and flag exceptions only. The overlap comparison is hypothetical. No historical view was deployed.
- **P4 investigation only** is complete. **P5 PROPOSED** — retain D007 as the labeled all-activity baseline and present a separate provisional product scenario only after owner review. Keep manual and sample activity visible in a separate uncertain category. Ask for a codebook and posting examples. Do not silently reinterpret D007.
- **P6 PROPOSED** — retain missing customers and extremes in scope with explicit flags and invoice concentration. Do not force a single description, country or timestamp. If a treatment is later authorized, version the predicate, record approver, reason, source IDs, old and new values, control totals and rollback, then test against the preserved baseline. No quarantine is active.

Derived aggregate analysis of Chen, D. (2012), [Online Retail II](https://doi.org/10.24432/C5CG6D), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
