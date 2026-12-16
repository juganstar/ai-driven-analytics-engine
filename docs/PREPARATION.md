# M2.3 | Controlled analytical preparation

**Primary measure** — £131,157.38 of eligible Q3 2011 cancellation-marked activity across 2,158 lines. The provisional merchandise view accounts for £50,707.97. The difference is a change in analytical scope. Neither amount measures financial loss, refunds or profitability.

See [machine-readable rules and controls](preparation.json), [source dictionary](DATA_DICTIONARY.md), [owner approvals](DECISION_LOG.md) and [validation evidence](TEST_RESULTS.md). The reference implementation is [cases.curate](../cases/curate.py).

## Before and after

The two measurements use the profiled input and curated output at identical source grain. Both include every source position. The original workbook and Parquet hashes, every field value and type tag, sheet, row and ID were checked. No measured improvement is claimed from narrowing a business view.

| Check | Denominator | Before | After |
| --- | ---: | ---: | ---: |
| Lines with distinct source IDs | 1,067,371 expected | 1,067,371 | 1,067,371 |
| Missing cells | 8,538,968 source cells | 247,389 | 247,389 |
| Complete cells | 8,538,968 source cells | 8,291,579 | 8,291,579 |
| Valid decoded types | 8,291,579 present cells | 8,291,575 | 8,291,575 |
| Sign exceptions | 1,067,371 lines | 3,458 | 3,458 |
| All members of exact repeat groups | 1,067,371 lines | 67,242 | 67,242 |
| Global absolute line IQR flags | 1,067,371 lines | 88,228 | 88,228 |
| Above Q3 P99 | 2,158 eligible lines | 22 | 22 |
| Quarantined lines | 1,067,371 lines | 0 | 0 |
| Corrected source cells | 8,538,968 cells | 0 | 0 |
| Open review issues | Seven registered A1–A7 issues | 7 | 7 |
| Eligible gross value | 2,158 lines | £131,157.38 | £131,157.38 |

**Completeness review.** Each field uses 1,067,371 lines as its denominator before and after. The reported 97.103% is a cell-weighted rate over the eight source columns. It excludes lineage and added flags. A blank-like string counts as present. This aggregate masks the customer gap.

| Source field | Present before | Present after | Completeness both |
| --- | ---: | ---: | ---: |
| Invoice | 1,067,371 | 1,067,371 | 100% |
| StockCode | 1,067,371 | 1,067,371 | 100% |
| Description | 1,062,989 | 1,062,989 | 99.589% |
| Quantity | 1,067,371 | 1,067,371 | 100% |
| InvoiceDate | 1,067,371 | 1,067,371 | 100% |
| Price | 1,067,371 | 1,067,371 | 100% |
| Customer ID | 824,364 | 824,364 | 77.233% |
| Country | 1,067,371 | 1,067,371 | 100% |

**Interpretation.** A corrected defect would require an authorized source-value change with evidence. None occurred. An anomaly is an observation such as the four integer descriptions. An analytical exclusion limits a named view, retaining its parent and lineage. A business exception such as Manual remains unresolved even when assigned an analytical label. The code-level description conflict flag covers 425,126 lines, comprising 424,169 known descriptions in the M2.2 comparison and 957 null descriptions on affected codes.

## Business views

A–E use the source clock from 1 July 2011 inclusive to 1 October 2011 exclusive, all countries. A requires a trimmed, case-insensitive C invoice prefix, nonblank trimmed stock code, usable timestamp, nonzero integer quantity and positive numeric price. Gross GBP equals absolute quantity times price in decimal arithmetic. All 2,158 eligible quantities are negative. Missing customers, missing descriptions, repeats and extremes do not disqualify an eligible line. Flags for ineligibility may overlap.

| View | Rule and population | Lines | GBP |
| --- | --- | ---: | ---: |
| A · `q3_all` | D007, P5, P6. All eligible lines | 2,158 | 131,157.38 |
| B · `q3_non_service` | A except provisional administrative or service | 2,089 | 80,256.55 |
| C · `q3_merchandise` | A with supported merchandise evidence | 1,977 | 50,707.97 |
| D · `q3_uncertain` | A with ambiguous or insufficient evidence | 112 | 29,548.58 |
| E · `q3_service` | A with provisional administrative or service labels | 69 | 50,900.83 |
| F · `historical` | P1–P2. Full history, 1 December 2009 through 9 December 2011, except verified later copies | 1,044,848 | See below |

**Reconciliation** — C + D + E = A. C + D = B. D splits into 107 ambiguous lines (£29,533.34) and five insufficiently supported lines (£15.24). Do not add B to its components. A and F have different scopes. The JSON uses absolute line magnitudes for generic parent totals. Across noneligible rows this is a reconciliation measure only.

### Historical overlap

The interval starts at 08:26 on 1 December 2010 and ends at 20:01 on 9 December inclusive. Partition by all eight source fields and all eight decoded types within each worksheet. Sort each exact group by original row and pair equal ordinals across sheets. Preserve both IDs in `overlap_pairs`. Each copy has 22,523 occurrences in 22,202 groups. Only F suppresses the later worksheet occurrence per pair. All 321 additional within-copy occurrences remain in the retained block. No pair intersects Q3.

| Full-history control | Input | Later copies | F |
| --- | ---: | ---: | ---: |
| Lines | 1,067,371 | 22,523 | 1,044,848 |
| Signed quantity × price GBP | 19,287,250.568 | 377,488.450 | 18,909,762.118 |
| Absolute magnitudes GBP | 22,658,685.708 | 500,216.850 | 22,158,468.858 |

Hash, scope, pairing, position and value failures block publication for review. The case is tied to these two sheets and interval. No general assumption about future overlapping sources is authorized.

## Provisional evidence policy v1.0.0

Approved scope D015 and D016. [Configuration](../cases/retail_policy.json) and [case SQL](../cases/layers.py) implement analytical interpretations. Only Q3 eligible lines receive these labels. All other rows are outside this classification scope. Evidence retains the observed description list, variants, matching positive invoice count, reason, policy version and approval. The control file is pinned by canonical digest. Changes require review and a new version.

| Interpretation | Evidence | Codes |
| --- | --- | ---: |
| SUPPORTED_MERCHANDISE | One stable normalized description containing letters, a digit-bearing code, no service or ambiguous override and at least five supporting invoices | 878 |
| PROVISIONAL_ADMINISTRATIVE_SERVICE | One normalized label matching an exact approved fee, delivery, discount or commission description. AMAZONFEE must match AMAZON FEE | 7 |
| AMBIGUOUS | Owner overrides M and S, uncertain manual or sample labels, or multiple normalized descriptions | 7 |
| INSUFFICIENT_EVIDENCE | Remaining unsupported cases including fewer than five corroborating invoices | 5 |

Support counts distinct positive-quantity, positive-price, non-C invoices in January–September 2011 with matching code and trimmed uppercase description. For multiple labels only the lexically first is counted and never qualifies the code. Splitting the previous uncertain group by conflicting versus weak evidence is an implementation interpretation. No master catalog has confirmed a classification. The five-invoice threshold is a screening convention.

## Portfolio evidence

| Counterfactual | Verified effect | Why retain the baseline |
| --- | --- | --- |
| Blanket exact deduplication | 34,335 occurrences suppressed instead of 22,523, or **11,812 unsupported additional exclusions** | An equal line can legitimately recur |
| Require a customer ID | 42 lines and £54,930.94 omitted, **−41.88%** | Customer presence is not a D007 eligibility criterion |
| Remove lines above £971.703 | 22 lines and £76,266.30 omitted, **−58.15%** | Large values alone do not prove an error |
| Limit to supported merchandise | 181 lines and £80,449.41 outside C, **−61.34%** | The provisional subset answers a narrower question |

Each percentage uses the same £131,157.38 baseline. The populations overlap and the changes must not be added. Preparation itself changes the primary KPI by £0.00. The [investigation](EXTENDED_REVIEW.md) documents alternatives and business uncertainty.

Derived controls from Chen, D. (2012), [Online Retail II](https://doi.org/10.24432/C5CG6D), UCI, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
