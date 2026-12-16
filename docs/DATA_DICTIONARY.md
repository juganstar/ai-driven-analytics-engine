# Data dictionary

**APPROVED source** — [Online Retail II, UCI](https://archive.ics.uci.edu/dataset/502/online+retail+ii). These are publisher labels and proposed analytical roles. Workbook headers, types, sheets, grain and values await verification.

| Publisher label | Meaning and proposed checks |
| --- | --- |
| InvoiceNo | Transaction identifier. Preserve as text and inspect the cancellation prefix, blank values and consistency across lines |
| StockCode | Item identifier. Preserve as text, inspect code formats and possible service entries |
| Description | Item name. Check blanks and conflicting names per code |
| Quantity | Units per item in a transaction. Cross-tabulate sign and zero values by invoice prefix |
| InvoiceDate | Transaction creation date and time. Validate parsing and quarter coverage. Time zone unverified |
| UnitPrice | Sterling per unit. Check precision, sign and extreme values before aggregation |
| CustomerID | Customer identifier. Profile missingness locally and omit identifiers from reports and AI inputs |
| Country | Customer residence. Check labels and blanks. No geographic filter proposed |

Assume one item line per source row only for planning. No unique line key has been established. Preserve sheet and row position for traceability. The [business brief](BUSINESS_REQUIREMENTS.md) defines proposed metrics and [source review](DATASET_SELECTION.md) records uncertainties.

## Source record to complete after approval

Record publisher, dataset title, URL, license and redistribution terms, release or version, retrieval timestamp, checksum, format, row grain, coverage, keys and sensitivity. Distinguish publisher definitions from observations during profiling.

## Field record

For each source field, capture its original name, meaning, declared and observed types, units, valid values, null conventions, key role and quality checks. Document uncertainties explicitly.

For each derived field or metric, list source fields, grain, formula, filters, time basis, missing-value handling, approval reference and verification method. Preserve the mapping to the original fields.
