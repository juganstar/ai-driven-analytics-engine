# Data dictionary

The [NYC 311 field dictionary and lineage](NYC311_INTAKE.md) describe the separate January 2025 source. The [D027 plan](NYC311_PLAN.md) defines the time windows and exceptional dates.

## Online Retail II

**APPROVED source** — Daqing Chen, [Online Retail II, UCI](https://archive.ics.uci.edu/dataset/502/online+retail+ii), [DOI](https://doi.org/10.24432/C5CG6D). Observed headers differ from some publisher labels. See the [profile](quality.md) for counts, ranges and decoded source types.

| Publisher label | Meaning and proposed checks |
| --- | --- |
| InvoiceNo | Workbook `Invoice`. Integer or string. C prefix after trimming and ignoring case marks cancellation activity |
| StockCode | Item identifier. Preserve as text, inspect code formats and possible service entries |
| Description | Item name. Check blanks and conflicting names per code |
| Quantity | Units per item in a transaction. Cross-tabulate sign and zero values by invoice prefix |
| InvoiceDate | Transaction creation date and time. Validate parsing and quarter coverage. Time zone unverified |
| UnitPrice | Workbook `Price`. Integer or floating point in GBP per unit. Profile zero and negative values separately |
| CustomerID | Workbook `Customer ID`. Integer or missing in this snapshot. No individual identifiers in reports or AI inputs |
| Country | Customer residence. Check labels and blanks. No geographic filter proposed |

The remaining five publisher labels match the workbook. The grain is one recorded workbook line, which may represent an adjustment. No business key establishing unique transactions at line level has been verified.

## Frozen source

Downloaded from the [official ZIP](https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip) on 2026-12-16 at 11:59:34 UTC (archive write completion). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) requires attribution, license reference and disclosure of changes. Keep raw and derived line data out of Git. The local snapshot hashes identify the retrieved version. No independent publisher checksum was verified.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| retail.zip | 45,622,418 | `572e36277c2390fbfde10664750731e0a86f55e33470d91919085f0408e67bfb` |
| online_retail_II.xlsx | 45,622,278 | `bcbe73b35f5b7babf197fb0cb983a11f5d9ff929078d4aa53d171b1f2df2e980` |

## Lineage and profiling conventions

- `__sheet` records the sheet title. `__row` counts Excel rows from one, with the first data line on row two. `__id` joins workbook SHA-256, title and row with colons. A changed workbook has a different identity.
- Each source field is serialized as text or null with a zero-based `__type_N` tag from OpenPyXL. Date and time values use ISO notation. Formulas and errors keep separate tags. No string is parsed as a number to repair its type. Missing means a decoded null. Blank-like strings are not imputed or normalized in storage.
- The inferred family is the most common non-null type, grouping integers and floats. Unexpected types use the [case schema](../cases/retail.py). Distinct counts exclude nulls and retain type distinctions. Exact repeats require all eight decoded values and tags to match, treating nulls in the same position as equal and ignoring lineage.
- Numeric summaries use continuous quartiles, sample standard deviation and strict 1.5 IQR fences. No numeric distribution is reported for identifiers. All dates use workbook time with no inferred time zone.
- A nonempty trimmed stock code without any ASCII digit is a possible non-merchandise entry. The heuristic can miss service codes with digits and flag legitimate products. Quantity sign screens compare C and non-C lines. Neither screen establishes intent.
- Full-history magnitudes use `abs(Quantity × Price)` for all calculable lines. The separate [D007](BUSINESS_REQUIREMENTS.md) screen uses Q3 2011 eligible C lines, including both quantity signs. Price is explicitly projected to six decimal places with a round-trip guard. Continuous P99 uses linear interpolation on double magnitudes, with strict greater-than comparisons and no displayed-value rounding in the test. This is diagnostic only.
- Month screening checks the first and last calendar date of each month between the observed endpoints. It also flags months with no lines. It cannot certify daily completeness or identify business closures.

## M2.3 analytical fields

- `facts` adds typed `qty`, `price_gbp`, `stamp`, trimmed `code`, prefix flag `marked`, absolute line `magnitude` and D007 `eligible`. Original columns remain accessible. Monetary calculations use decimal arithmetic.
- `profiled` adds the nonexclusive [quality flags](preparation.json), `investigation_refs` and `flag_approvals`. A4 indicates a missing timestamp or the final partial December. The period-level gap investigation remains in M2.2. A6 and A7 identify the eligible review population.
- `curated` retains both members of every pair. `paired_id` points to the other source ID, `pair_ordinal` is one-based within the exact key, and `historical_copy` marks the later sheet only. A null paired ID means no verified counterpart.
- Eligible lines carry `classification`, `reason`, `positive_invoices`, `descriptions`, `policy_version` and `policy_approval`. No matching positive activity gives a null support count, treated as zero for the support test only. See [policy and view definitions](PREPARATION.md).
