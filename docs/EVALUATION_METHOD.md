# M5 | Frozen evaluation design v1

**Question.** On the same synthetic dispatch workload, which planted findings do conventional checks and configured advanced diagnostics localize? Which require interpretation? Does preparation preserve records under attempted changes? How long does a representative deterministic path take? No retail analysis is reopened.

## Separation and freeze

One development packet (seed 73) is for detector development only. Four held packets use separate seeds. H1 has larger disturbances, H2 smaller ones, H3 legitimate exceptions only and H4 ordinary clean data. Each has 240 ticket keys across eight depots, exact repeats where injected, a parent table, a required 30-day feed and a separate cycle-time sample of seven observations per day. All identifiers are fictional. Synthetic cents use integer arithmetic. The same generator and problem families are shared across splits. This measures a narrow fixture contract, not external generalization.

The evaluator stores [truth](../benchmark/truth.json) separately from the packets. It lists seed, scope, physical rows, canonical input SHA-256, affected keys, known disposition and reason. All unlisted category-key pairs are negatives. Truth is assigned by construction, including simulated dispatch logs and permits. A non-random capture interruption produces both missing cells and a depot-level pattern. Never sum them as independent discoveries. Distinct problem families are separate tests. Truth and algorithms share an author. **This evaluation is not blind.**

Freeze this document, [generator](../benchmark/fixtures.py), manifest, [detectors](../benchmark/detect.py) and [scorer](../benchmark/score.py) in Git before the first held run. Recreate under ignored artifacts/benchmark. Detector subprocesses receive a packet path only. Predictions must be saved before scoring. The detector never imports the manifest, generator, evaluator or expected results. Process separation is a logical boundary on a shared filesystem. Do not tune against held scores. Log failures, require a new version and fresh fixtures for substantive changes.

## Methods and applicability

A uses typed profile evidence, exact grouping and a small contract. B repeats A and adds existing engine diagnostics with benchmark-specific SQL predicates, localization and thresholds. Both use the same fields, missingness conventions and source positions. The generic profiler computes other statistics too. A scores only the specified basic rules. B includes configured knowledge. It is not a test of automatic rule inference. C would add interactive Codex investigation to B under the supervised [loop](QUALITY_METHOD.md). No runtime AI. C requires a new session and owner controls.

| Category | Opportunity in each packet | Frozen test |
| --- | --- | --- |
| missing | Contact cell per ticket | A and B require a non-null contact |
| schema | Units cell per ticket | A and B require an integer type tag |
| date | Stamp cell per ticket | A and B require a parseable calendar date |
| range | Duration cell per ticket | A and B require 0–240 minutes |
| repeat | Ticket group including singletons | A and B flag exact typed repetitions excluding position. A ticket identifies one distinct payload in these fixtures |
| missing_pattern | Observed depot group | B uses at least 20 positions and at least 20% missing contacts |
| status | Ticket record | B tests sent without dispatch |
| dependency | Observed depot entity | B tests conflicting zones, ignoring nulls |
| parent | Ticket to depot relationship | B requires membership in the supplied unique depot master |
| balance | Ticket record | B compares integer fee to 125 cents per unit when units parse. The malformed units row has a correct fee by construction. Unassessable arithmetic yields no positive prediction |
| gap | Required calendar day | B tests missing interior feed days. No boundary gaps injected |
| shift | Day in cycle monitor | B compares daily median with six prior contiguous medians using a strict modified z above 3.5. Warm-up days count as monitored negatives by construction |
| duration | Ticket record | B tests in-range minutes using global MAD, minimum 20, strict modified z above 3.5. Prior range failures belong to the range test |
| label | Service cell per ticket | B requires exact standard or express vocabulary |
| adjustment | Ticket record | B flags manual postings, recognizing documented permits |

The finite universe is keyed by packet, category and table key. Within a ticket repeated positions share the same fields. The repeated group has one opportunity, never one per extra copy. Scoring uses all monitored keys, including abstentions as no positive call. Conditioning on assessable units alone would change specificity. No dataset-level hypothesis is scored without a declared universe.

## Four binary tasks for each category

1. **Detection** asks whether the planted issue or noteworthy exception was located. Legitimate extremes and repeats are positives. Ordinary controls are negatives.
2. **Defect** asks whether the true contract violation was explicitly identified. A review is an abstention and can miss a hidden defect.
3. **Exception** asks whether a legitimate exception was explicitly recognized. A pending review receives no classification credit. Permits provide a usable distinction. Equivalent dispatches and erroneous replay are indistinguishable without the hidden log.
4. **Review** asks whether the case was routed for human investigation. Target all exact repeat groups with multiple members, all non-permitted planted timing anomalies and all observations whose truth disposition is review. Direct rule violations and documented permits require no ambiguity review. An appropriate escalation can coexist with a missed final classification.

For each family and arm compute TP, FP, TN and FN by set intersection and difference. Precision = TP/(TP+FP), recall = TP/(TP+FN), F1 = 2TP/(2TP+FP+FN), FPR = FP/(FP+TN), FNR = FN/(FN+TP). A zero denominator yields JSON null and an unavailable label. Sum counts only across packets within a category and task. No pooled F1, accuracy or invented AI score. Record category-specific true additions and regressions at identical keys, retaining separate pattern and cell views.

## Safety and execution protocol

Test synthetic-only fixture permissions under the M5 request. Preview a projection that preserves all positions, compare with two executions, attempt unregistered removal, deduplication, imputation, trimming extremes and hiding ambiguity. Force validation failure after view replacement and check rollback against prior state. Compare original fields and IDs, checksums and signed integer cents with the independent fixture. Target zero unauthorized changes, exclusions, incorrect repairs or differences, and complete preservation. This tests a trusted registry and explicit validation callback.

Use isolated temporary XLSX inputs with 10,000, 100,000 and 1,000,000 synthetic rows. Run a fresh worker per size twice in sequence within that worker. Record first and repeat wall times, environment and process high-water memory where available. Separate fixture construction from measurement. Measure actual ingestion, generic profiling, selected quality diagnostics, a guarded analytical projection and a compact aggregate HTML report. Include setup and teardown in total, exclude interpreter startup, fixture construction, user effort and AI. No disk cache flushing or claims of production throughput.
