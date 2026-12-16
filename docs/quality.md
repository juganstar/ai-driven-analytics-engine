# Online Retail II | Quality profile

Chen, D. (2012). Online Retail II. UCI. https://doi.org/10.24432/C5CG6D · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Derived aggregates.

**1,067,371 lines**, 8 fields and 1,067,371 verified source IDs. No rows changed or excluded.

| Worksheet | Lines | Earliest | Latest |
| --- | ---: | --- | --- |
| Year 2009-2010 | 525,461 | 2009-12-01 07:45:00 | 2010-12-09 20:01:00 |
| Year 2010-2011 | 541,910 | 2010-12-01 08:26:00 | 2011-12-09 12:50:00 |

## Field checks

| Field | Source types and counts | Missing | Distinct typed values | Unexpected |
| --- | --- | ---: | ---: | ---: |
| Invoice | int 1,047,871, str 19,500 | 0 | 53,628 | 0 |
| StockCode | int 932,385, str 134,986 | 0 | 5,305 | 0 |
| Description | int 4, str 1,062,985 | 4,382 | 5,698 | 4 |
| Quantity | int 1,067,371 | 0 | 1,057 | 0 |
| InvoiceDate | datetime 1,067,371 | 0 | 47,635 | 0 |
| Price | float 1,057,347, int 10,024 | 0 | 2,807 | 0 |
| Customer ID | int 824,364 | 243,007 | 5,942 | 0 |
| Country | str 1,067,371 | 0 | 43 | 0 |

## Numeric checks

| Field | Minimum | Q1 | Median | Q3 | Maximum | Mean | Sample SD | Outside fences |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Quantity | -80,995.0 | 1.0 | 3.0 | 10.0 | 80,995.0 | 9.9389 | 172.7058 | 116,489 |
| Price | -53,594.36 | 1.25 | 2.1 | 4.15 | 38,970.0 | 4.6494 | 123.5531 | 68,105 |

Fences extend 1.5 interquartile ranges below Q1 and above Q3. Identifier fields have no published ranges.

## Repeated lines

67,242 lines belong to 32,907 groups with identical decoded values and types across all eight fields. 34,335 occurrences follow the first in each group. 22,202 groups span worksheets. All occurrences remain.

## Retail checks

| Observation | Count |
| --- | ---: |
| c prefix | 19,494 |
| other prefix | 1,047,877 |
| unknown prefix | 0 |
| c negative | 19,493 |
| c positive | 1 |
| other negative | 3,457 |
| other positive | 1,044,420 |
| zero quantity | 0 |
| zero price | 6,202 |
| negative price | 5 |
| missing customer | 243,007 |
| no digit lines | 5,579 |
| no digit codes | 17 |

C means a cancellation prefix. Other means a known non-C prefix. Signs refer to quantities. Codes without digits are review candidates only.

### Absolute line values in GBP

| Population | Lines | Continuous P99 | Strictly above P99 | Maximum |
| --- | ---: | ---: | ---: | ---: |
| All calculable | 1,067,371 | 195.600000 | 10,666 | 168469.6 |
| Q3 2011 eligible C lines | 2,158 | 971.703000 | 22 | 7427.97 |

These are screening measures of absolute quantity times price. Ties at P99 are unflagged. No inference of loss or confirmed defects.

## Calendar months missing a boundary date

| Month | First observed | Last observed | Lines |
| --- | --- | --- | ---: |
| 2009-12 | 2009-12-01 | 2009-12-23 | 45,228 |
| 2010-01 | 2010-01-04 | 2010-01-31 | 31,555 |
| 2010-05 | 2010-05-02 | 2010-05-30 | 35,323 |
| 2010-07 | 2010-07-01 | 2010-07-30 | 33,383 |
| 2010-12 | 2010-12-01 | 2010-12-23 | 65,004 |
| 2011-01 | 2011-01-04 | 2011-01-31 | 35,147 |
| 2011-04 | 2011-04-01 | 2011-04-28 | 29,916 |
| 2011-10 | 2011-10-02 | 2011-10-31 | 60,742 |
| 2011-12 | 2011-12-01 | 2011-12-09 | 25,526 |

A non-trading day may explain a missing boundary. See the [dictionary](DATA_DICTIONARY.md) for definitions and [JSON](quality.json) for provenance.
