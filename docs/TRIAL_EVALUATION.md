# M5.2 | Audit of the assisted dispatch review

**One additional correctly localized pattern, one false alarm removed, no new confirmed cause.** The extra review merits a replication on new packets. It provides no basis to change the frozen detector, automate removals or estimate productivity. Read the [A/B/C results](EVALUATION.md) and [comparison chart](figures/discovery.svg).

## Roles and evidence limits

| Role | Contribution | Limitation |
| --- | --- | --- |
| Benchmark designer | Codex created the fixtures, manifest, detectors and scoring contract before the held run at ec90c6c | Shared generator and assumptions |
| Participant | The owner reports a separate Codex session. It received dispatch packets and B calls and submitted three investigation passes | Prior knowledge, filesystem restrictions, exact model build and access history cannot be certified |
| Evaluator | The original project Codex session verified the submission, reproduced results and applied the frozen scorer | Separate from the participant, but also the designer. The evaluator knew the answer key and arm identity. No independent masked human adjudication |
| Project owner | Authorized the trial and evaluation, identified the sealed directory and retains release authority | No owner effort log or matched manual arm |

This is one controlled, supervised investigation. The evidence supports a comparison of final decisions. It cannot attribute the difference solely to AI or establish experimental blinding. The controls below concern the submitted evidence and observable chronology.

## Integrity and protocol

- Read the 19 files in the authorized trial directory without writing there. The manifest covers all 18 other files. All SHA-256 entries matched. The evaluator recorded the manifest digest `757a106bfccb9e86ff362443a73857bf5af8613b04efc3c659b439cdade92a3c`. This is a consistency check without a separately signed or externally timestamped seal.
- Recomputed the four held packet digests from the frozen generator and the baseline digest from the original B predictions. All five matched the input log and the original local handoff ZIP. The submission directory contains input hashes. The participant workspace's parent files were outside read authorization. No independent observation of those files during the trial was possible. Instructions and blank templates were absent from the participant input hash list. Both submitted CSV headers matched the supplied templates.
- All 57 B keys had explicit decisions. There were 71 ledger entries, 161 linked evidence rows, 80 screen entries, five contiguous effort intervals, three logged passes and a close event. The submission included alternatives, rejected checks, supporting tables, decisions, code and unresolved requests. Reviewer fields were blank as expected. Ledger decisions were finalized after the passes. The log describes predictions and tests by pass. File times support that sequence but cannot establish immutable preregistration of each hypothesis. Pass 3's five-day comparison followed inspection and is exploratory.
- Static review found Node and PowerShell scripts for the checks, plus a separate logging script. The participant recorded Python as unavailable. The original protocol proposed Python and SQL for comparable manual work. No matched tool environment, participant experience record or independent evidence of prior tool approval was available. No contamination is demonstrated. Technical isolation is unverified.
- Replayed the reviewed analysis scripts on temporary copies using the original handoff. Node 26.15.0 and PowerShell 7.7.0 reproduced the PowerShell JSON semantically and the participant package check verified the tables byte for byte. No logging or creation mode was invoked. Python independently checked the linked records, timing, decision keys and frozen answers. The [release](evaluation.json) stores hashes, compact decisions and verdicts only for evaluation. Participant source files remain external.

## Adjudication

The [participant protocol](DISCOVERY_TRIAL.md) and [frozen method](EVALUATION_METHOD.md) govern the comparison. The [adapter](../benchmark/trial.py) maps final decisions before joining labels. Supported breaches map to defect, documented permits to exception and unresolved positive screens to review. Explicit rejections produce no positive call. The same [scorer](../benchmark/score.py) handles all four tasks. The mapping changes no detection threshold. The entire result can be replayed from the released decision extract.

| Ledger disposition | Rows | Treatment |
| --- | ---: | --- |
| Correct baseline confirmation | 56 | Includes 39 direct breach calls, six permits and eleven justified reviews. A review does not resolve a hidden defect |
| Correct additional discovery | 1 | H2 depot G as a missingness pattern, with five members already in B |
| Correct baseline false positive rejection | 1 | H2 2 June shift |
| Incorrect rejection of a true baseline alert | 0 | All true B calls retained |
| New false positive | 0 | No new unsupported positive within the registered universe |
| Rejected candidates that were true targets | 3 | Two 78-minute records and one shift. All were already missed by B |
| Correct negative screens | 6 | Ordinary 65-minute maxima outside B. No discovery credit |
| Unsupported broad hypotheses rejected | 2 | Zone effects under the corresponding depot roots. No registered zone unit |
| Redundant descriptive summaries | 2 | First-day clusters reuse known field breaches. No registered date-cluster target or causal evidence |

These 71 rows account for the ledger, including negative decisions. They do not form a pooled statistical denominator. For an individual decision, join `C.adjudications[].row` to the one-based data-row position in `C.submission.ledger` in [evaluation.json](evaluation.json). The original M5 C placeholder is retained as `C.pretrial`. Unregistered hypotheses are excluded from confusion matrices. No new classification credit is awarded for restating B.

### Where review changed the outcome

**H2 depot G.** All five of five positions on 19–23 May lacked contacts. Outside that interval zero of 25 did. Other depots showed zero of 35 in the interval. Across the packet G had 5/30 missing versus 1/212 elsewhere. The pattern persists on distinct tickets. The participant's minimum of three and excess of ten percentage points identified the concentration. B's 20% depot cutoff missed it. The manifest independently marks this depot pattern for review. The underlying cells were known, so count one additional group key, zero new affected contacts and zero newly verified root causes. H1 depot F was already in B. The additional timeline evidence is useful context.

**H2 2 June.** The median was 50 seconds. Four of five comparison days at five-day intervals also had a median of 50. The manifest labels no shift on this date. B's short prior window had a scale of 0.5. Removing this alert is correct. The phase comparison is exploratory and does not prove a schedule.

### Where review failed or added no classification value

- On H2 28 May, the median of 54 seconds was within the ordinary overall range. All five phase peers had medians of 50. The participant dismissed the difference. The manifest confirms a four-second injection. Shift recall stayed at 1/2.
- H1 ticket 1074 and H2 ticket 1001 lasted 78 minutes. Both exceeded the same-depot peer maximum but passed the participant's fences. Both were simulated clock errors. Logging a rejected candidate earns no detection credit. Two 175-minute errors remained escalations. Thus five unusual durations were detected out of seven, but zero of four hidden timing defects were explicitly classified. All three permitted extremes were accepted.
- Both B and C escalated the same five pairs. The hidden log distinguishes two replays from three legitimate loads. Operators would need message history or load identifiers. Two undocumented manual adjustments still require authorization evidence. The two calendar clusters use known alerts and cannot establish a shared batch failure. No confirmed improvement occurred in defect or exception classification, and all 13 other detection categories were unchanged.

## Time and cost

Registration records a 900-second limit and three passes. Both are met on the logged evidence. The general protocol suggested 30 minutes per arm. The participant recorded the stricter 15-minute budget. Independent authorization timestamps were not supplied.

| UTC on 16 December 2026 | Seconds | Boundary |
| --- | ---: | --- |
| Setup | 17.146613 | Start at 22:39:13.2933870 to pass 1 |
| Pass 1 | 26.007 | Direct checks |
| Pass 2 | 27.610 | Segment and monitor comparisons |
| Pass 3 | 59.169 | Reconciliation and challenges |
| Packaging and verification | 130.5130852 | Close at 22:41:23.226 to 22:43:33.7390852 |

The three passes occupied **112.786 seconds**. Setup through investigation close took **129.932613 seconds**. The five non-overlapping intervals reconcile to **260.4456982 seconds**, or **4 minutes 20.45 seconds**, through output verification. The last observed manifest write was about 0.07 seconds later. This corroborates the order only. The reported interval omits final sealing and chat delivery. Actual packet opening and the full owner workflow were not independently timed.

The participant reported approximately 5.0 seconds across four tool calls including overhead. Those times overlap the logged intervals. The evaluator separately timed five verification commands at 2.36575 seconds in total including child startup. That replay did different work. Neither figure measures model-only execution. The original M5 scale measurements use a different input and workload. Owner time, model waits, comparable manual effort, tokens and cost are unavailable. Productivity improvement remains **NOT YET MEASURED**.

## Recommended next experiment

1. Test a localized missingness screen using counts, comparison rates, runs and distinct-ticket checks on new positive and benign fixtures. Control for small groups and multiple comparisons.
2. Test phase-aware monitoring on known calendar cycles with separate controls for unstable short-window scales. Include subtle real shifts and ordinary periodic changes. Avoid suppressing a flagged day solely because its value lies in the global range.
3. Evaluate independent timing and dispatch references for label adjudication before proposing more aggressive thresholds.

No proposed detector was installed or validated for reuse. The small number of positive examples and single assisted session justify further investigation only. Preserve v1 for audit and preregister new data, an independent evaluator and matched human-only work before estimating any productivity effect.
