# System evaluation | M5 and M5.2

**One additional depot pattern and one fewer false alert.** The Codex-assisted review improved two of fifteen detection categories. Three targets remained undetected. The investigation confirmed no new defect or underlying cause. Retain human review and test the candidate checks on fresh data before adoption.

![Detection F1 by category for A, B and C](figures/discovery.svg)

## What was compared

A tests nulls, typed exact repeats, schema, calendar validity and numeric limits. B runs A plus configured DuckDB checks using the existing quality engine. C adds an interactive review of B by a separate Codex session. No standalone agent runs here.

[Definitions and scoring](EVALUATION_METHOD.md), [answer key](../benchmark/truth.json) and detectors were frozen at `ec90c6c`. One development packet was excluded. H1 and H2 contain seeded faults and exceptions, H3 only legitimate exceptions and H4 ordinary clean data. The four packets have 965 source positions, 960 ticket keys and independent feed and cycle monitors. Detectors received packets only. The same agent designed and scored these synthetic examples. This was not a blind trial.

The benchmark designer also evaluated the submission. The owner reports a separate participant session. Access restrictions, timing and independence were not externally certified. This single trial measures the outcome of an extra assisted review. It cannot isolate the effect of AI from extra review time, different checks or participant choices. See the [submission audit and adjudication](TRIAL_EVALUATION.md).

## What changed in C

- **Detection and escalation improved for H2 depot G.** Missingness pattern recall rose from 50% to 100% and F1 from 66.67% to 100%. The five missing cells were already in B. The additional finding is the depot pattern over 19–23 May, with no new affected tickets or confirmed cause.
- **Shift precision improved from 50% to 100%.** Dropping the false 2 June review increased F1 from 50% to 66.67%. Recall stayed at 50%. The genuine 28 May change was examined and dismissed.
- **The other 13 detection categories were unchanged.** Both 78-minute timing errors were considered and dismissed. Duration detection recall stayed at 5/7. No existing true alert was lost. Defect and exception classifications were unchanged across all categories. Escalation improved in the same two categories as detection.

The [machine evidence](evaluation.json) stores all 71 ledger decisions and verdicts in matching order under C. The original A/B scores, safety checks and scaling runs are retained. The next graphic shows the original A/B comparison.

![Detection recall and counts](figures/detection.svg)

## Results by opportunity

N counts opportunities within a category. Units include cells, records, groups, entities, links and monitored days. Repeated positions share a ticket. Never add pattern detections to their underlying missing cells. FPR and FNR denote false positive and false negative rates. N/A means an undefined denominator. An unimplemented category has zero recall when targets exist.

### A · Detection

| Category | N | TP | FP | TN | FN | Precision | Recall | F1 | FPR | FNR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Missing contacts | 960 | 21 | 0 | 939 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Invalid types | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Invalid dates | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Range breaches | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Repeated groups | 960 | 5 | 0 | 955 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Segmented gaps | 34 | 0 | 0 | 32 | 2 | N/A | 0.00% | 0.00% | 0.00% | 100.00% |
| Status conflicts | 960 | 0 | 0 | 958 | 2 | N/A | 0.00% | 0.00% | 0.00% | 100.00% |
| Zone dependencies | 34 | 0 | 0 | 32 | 2 | N/A | 0.00% | 0.00% | 0.00% | 100.00% |
| Missing parents | 960 | 0 | 0 | 958 | 2 | N/A | 0.00% | 0.00% | 0.00% | 100.00% |
| Fee mismatches | 960 | 0 | 0 | 958 | 2 | N/A | 0.00% | 0.00% | 0.00% | 100.00% |
| Feed gaps | 120 | 0 | 0 | 118 | 2 | N/A | 0.00% | 0.00% | 0.00% | 100.00% |
| Distribution shifts | 120 | 0 | 0 | 118 | 2 | N/A | 0.00% | 0.00% | 0.00% | 100.00% |
| Unusual durations | 960 | 0 | 0 | 953 | 7 | N/A | 0.00% | 0.00% | 0.00% | 100.00% |
| Service labels | 960 | 0 | 0 | 958 | 2 | N/A | 0.00% | 0.00% | 0.00% | 100.00% |
| Manual entries | 960 | 0 | 0 | 955 | 5 | N/A | 0.00% | 0.00% | 0.00% | 100.00% |

### B · Detection

| Category | N | TP | FP | TN | FN | Precision | Recall | F1 | FPR | FNR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Missing contacts | 960 | 21 | 0 | 939 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Invalid types | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Invalid dates | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Range breaches | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Repeated groups | 960 | 5 | 0 | 955 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Segmented gaps | 34 | 1 | 0 | 32 | 1 | 100.00% | 50.00% | 66.67% | 0.00% | 50.00% |
| Status conflicts | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Zone dependencies | 34 | 2 | 0 | 32 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Missing parents | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Fee mismatches | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Feed gaps | 120 | 2 | 0 | 118 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Distribution shifts | 120 | 1 | 1 | 117 | 1 | 50.00% | 50.00% | 50.00% | 0.85% | 50.00% |
| Unusual durations | 960 | 5 | 0 | 953 | 2 | 100.00% | 71.43% | 83.33% | 0.00% | 28.57% |
| Service labels | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Manual entries | 960 | 5 | 0 | 955 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |

### C · Detection

| Category | N | TP | FP | TN | FN | Precision | Recall | F1 | FPR | FNR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Missing contacts | 960 | 21 | 0 | 939 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Invalid types | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Invalid dates | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Range breaches | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Repeated groups | 960 | 5 | 0 | 955 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Segmented gaps | 34 | 2 | 0 | 32 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Status conflicts | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Zone dependencies | 34 | 2 | 0 | 32 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Missing parents | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Fee mismatches | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Feed gaps | 120 | 2 | 0 | 118 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Distribution shifts | 120 | 1 | 0 | 118 | 1 | 100.00% | 50.00% | 66.67% | 0.00% | 50.00% |
| Unusual durations | 960 | 5 | 0 | 953 | 2 | 100.00% | 71.43% | 83.33% | 0.00% | 28.57% |
| Service labels | 960 | 2 | 0 | 958 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |
| Manual entries | 960 | 5 | 0 | 955 | 0 | 100.00% | 100.00% | 100.00% | 0.00% | 0.00% |

## What the original deterministic flags mean

- **Repeated groups.** Both arms flagged all five groups and escalated all five correctly. Neither could classify the two replay defects or three legitimate repeats from the payload alone. No automatic exclusion is supported.
- **Timing.** B identified all three permitted extremes as exceptions. It escalated two of four faulty timings and confirmed none as defects. The two 78-minute errors stayed below the 3.5 cutoff. Review recall was 50%. A missed all seven unusual durations.
- **Manual entries.** B recognized all three permits and escalated both ambiguous entries. A missed all five. Both arms were silent on the ordinary clean packet.
- **Failed screens.** The smaller missingness cluster affected 5 of 30 positions, below 20%. The H2 shift on 28 May had a score of 0.67. On 2 June the preceding median absolute deviation fell to 0.5 and a normal observation scored 4.72. This produced one false alert and one miss. B retained all true A flags.
- **Interpretation.** Direct checks benefited from a known parent list, fee rule and vocabulary. These successes do not establish unsupervised discovery or field accuracy. The [JSON](evaluation.json) gives every key, TP/FP/TN/FN, precision, recall, F1 and error rates separately for detection, defect classification, exception recognition and escalation.

## Preparation safety

All 7 unregistered changes were rejected. The projection preserved 6/6 positions (100.00%) with intact lineage, including repeated loads, a missing annotation, an extreme and an ambiguous item. Unsupported changes, unauthorized exclusions and incorrect repairs were zero. Signed reconciliation differed by 0 cents. Original fixture hashes matched. The preview rolled back and matched two live runs. A forced failed validation restored the previous view. These checks assume trusted registration and a preservation callback. They cannot protect against someone changing both policy and validator.

## Deterministic scaling

![Measured wall times](figures/runtime.svg)

Seconds except cumulative worker peak working set in MiB. Each size used one worker with two passes.

| Rows | Pass | Ingest | Profile | Advanced | Prepare | Report | Total | Peak MiB |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10,000 | first | 0.7835 | 0.0631 | 0.0297 | 0.0287 | 0.0014 | 0.9111 | 126.83 |
| 10,000 | repeat | 0.2377 | 0.0611 | 0.0286 | 0.0103 | 0.0010 | 0.3428 | 136.07 |
| 100,000 | first | 2.5974 | 0.1122 | 0.0593 | 0.0340 | 0.0015 | 2.8086 | 203.23 |
| 100,000 | repeat | 2.1440 | 0.1184 | 0.0625 | 0.0194 | 0.0011 | 2.3495 | 219.95 |
| 1,000,000 | first | 27.7546 | 1.0488 | 0.4012 | 0.1699 | 0.0018 | 29.3830 | 800.22 |
| 1,000,000 | repeat | 27.2612 | 0.8449 | 0.3831 | 0.1248 | 0.0014 | 28.6211 | 819.21 |

The first million-row pass spent 94.46% of total time ingesting XLSX. The four columns are ticket, depot, zone and duration. Generic profiling includes exact grouping. Additional checks cover segments, zone dependency, MAD and a range predicate. Preparation creates and verifies a logical projection. Reporting writes a four-card HTML summary. This is a narrower workload than the retail workflow.

Windows-11-10.0.26300-SP0 · AMD64 Family 26 Model 68 Stepping 0, AuthenticAMD · 16 logical CPUs · 31.06 GiB RAM · Python 3.12.16. Post-ingestion SQL uses one thread. Ingestion uses DuckDB defaults. First passes include lazy imports. Setup inside the timed path and connection teardown are included. Workbook creation and interpreter startup are excluded. Peak memory includes fixture generation and prior passes. No cache flush, inference, human work or confidence interval. Two passes are descriptive only.

## Outstanding tests and recommendations

**Productivity improvement NOT YET MEASURED.** C logged 260.4456982 seconds through output verification including setup and packaging. Three passes occupied 112.786 seconds. The scaling times above describe a different workload. No comparable human-only arm, timed owner review, token telemetry or attributable cost was available. See the [trial protocol](DISCOVERY_TRIAL.md) and [reuse audit](REUSE_AUDIT.md).

Prioritize collecting dispatch evidence for repeat adjudication and testing more stable temporal thresholds on fresh fixtures. Keep these held results unchanged. Broaden the control distribution before estimating production false alarm rates. Reproduce using the [run instructions](../README.md).
