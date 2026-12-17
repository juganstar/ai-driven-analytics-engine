# AI audit log

Record task, inputs, human and AI roles, verification, disposition and limitations. Omit confidential content and credentials.

## 2026-12-16 · M0.1

- **Human contribution** — The project owner supplied the mission, constraints, required documents, operating rules and authorization for an initial local commit.
- **AI contribution** — Codex inspected the empty Git working tree, drafted the documentation and ignore rules, proposed milestone estimates and architecture options, and performed local validation.
- **Evidence** — See [test results](TEST_RESULTS.md) and [decision log](DECISION_LOG.md). No dataset was analyzed. No analytical claims or measured time savings were produced.
- **Disposition** — Human review of the proposed roadmap and design is pending. No human effort measurement was supplied.

## 2026-12-16 · M0.2

- **Human contribution** — The owner specified the business objective, ten comparison criteria, three-candidate limit, required retail candidate and research-only scope.
- **AI contribution** — Codex compared publisher documentation, identified metadata uncertainties, proposed a retail review scenario and defined the KPI, sensitivity analysis and validation targets. The quarter, five-code capacity and anomaly threshold are AI proposals.
- **Evidence and limits** — The [source review](DATASET_SELECTION.md) separates publisher claims from judgments. No dataset was retrieved, no records were shared and no analysis or human time measurement was performed.
- **Human review** — The owner approved D006 and conditionally approved D007 with methodological safeguards. The owner also mandated separation of engine and case and selected the initial stack in D008.

## 2026-12-16 · M1

**Human contribution** — The owner approved the case and stack, specified the controls and authorized M1 only. Human review time and a manual comparison baseline were not measured. No AI effectiveness or time-saving estimate is available.

**Codex contribution** — Implemented acquisition, ingestion, checks, reports and tests, corrected DuckDB result handling and reviewed [verified aggregates](quality.md). Python and SQL calculated the figures. No raw records were sent to an AI service or included in public reports.

### Questions for review before M2

| Observed evidence | AI hypothesis and alternative | Proposed check if authorized |
| --- | --- | --- |
| 22,202 identical groups span sheets with overlapping timestamps in December 2010 | Exports may cover the same activity. Legitimate repeated line entries may also occur | Compare within-sheet and cross-sheet multiplicities by date and invoice locally. Keep all occurrences until the owner decides. The overlap dates lie outside Q3 2011 |
| One positive C line and 3,457 negative non-C lines | Reversals or stock adjustments could explain sign exceptions. Entry errors remain possible | Compare price, timing, description patterns and other lines on each invoice before proposing a rule |
| 243,007 missing customer IDs and 4,382 missing descriptions | Anonymous sales or internal entries could explain some gaps. Extraction issues could also contribute | Compare missingness by sheet, period and transaction category. Avoid imputing identities |
| 6,202 zero prices, five negative prices and 5,579 digit-free code lines | Administrative adjustments or promotions may be present alongside genuine goods | Review price and code combinations against descriptions and request a code reference if needed |
| 22 eligible Q3 lines exceed the continuous P99 | Wholesale activity or an isolated recording issue may drive extremes | Compare invoice concentration and sign context before interpreting any ranking |

These are untested possibilities. The owner has not authorized M2 or any intervention.

## 2026-12-16 · M2.1

**Human contribution** — The owner approved M1, prioritized cross-sheet repeats and restricted M2.1 to investigation and proposals. No time measurement or independent human hypothesis was supplied.

**Codex contribution** — Tested the M1 hypotheses using aggregate DuckDB comparisons and a direct Python workbook check. Identical counts for every key support a shared export interval. The extremes span 22 invoices, ruling out a single invoice as the explanation for all 22. Manual and service labels warrant code review. The exploratory word list was chosen after reviewing aggregates. Transaction intent remains unverified.

**Disposition** — [Proposals P1–P4](INVESTIGATION.md) are awaiting review. No labels were applied to the snapshot, no records were suppressed and no individual identifiers appear in the evidence reports.

**Subsequent human review** — The owner approved P1–P3 and investigation only for P4. See [D012 resolution](DECISION_LOG.md). Implementation of permanent cleaning remains out of scope.

## 2026-12-16 · M2.2

**Human inputs** — The owner supplied five candidate dependencies, required scenario comparisons and controls, accepted P1–P3 and authorized P4 investigation only. These are review questions and decisions. No additional human prediction, manual baseline or human minutes were supplied.

**Codex work** — Audited reusable components, designed the diagnostic screens, implemented and ran the checks and proposed P5–P6. Deterministic Python and SQL produced [aggregate evidence](extended.json). See the [anomaly register](EXTENDED_REVIEW.md) for confidence, alternatives and limitations.

| Iteration and priority | AI prediction tested | Check and disposition |
| --- | --- | --- |
| 1 · High value code interpretation | Digit-free format captures all fee and service labels | Replayed M1 and compared Q3 code and description combinations. Rejected by two digit-bearing charges. Broad keyword screening also matches product labels |
| 2 · Baseline risk and conflicting fields | Dropping missing IDs is immaterial because the line share is small. Invoice timestamps are unique | Segmented exposures, dependency tests, time and outlier profiles. Rejected both. Missing IDs carry 41.88% of Q3 value. 83 invoices have multiple timestamps |
| 3 · Challenge the scenarios | Overlap alone explains December missingness. Doubling support changes the product shortlist. Extreme and unknown-customer screens identify disjoint activity | Rejected all three. Counting the interval once still gives 36.80% missing. Five versus ten invoices retains the same top five. Ten lines worth £50,012.05 meet both flags. Direct Excel replay independently validated monetary calculations |

**UNVERIFIED HYPOTHESIS** — Account relocation, entry timing, trading closures and inventory adjustment workflows could explain specific flags. The snapshot cannot confirm them. Classification support cutoffs and words are exploratory. Policy approval, AI effectiveness and time savings remain unmeasured or pending. No autonomous agent was invoked. Stop at three iterations. See the [evaluation contract](QUALITY_METHOD.md).

**Human review** — P5 and P6 approved for controlled preparation with all activity as the primary KPI and provisional labels kept separate. See D015.

## 2026-12-16 · M2.3

- **Human owner** — Approved P5 and P6, specified four layers, the six populations, classification overrides and preservation requirements. Supplied acceptance totals from prior verification. No human minutes or productivity baseline supplied.
- **AI proposals** — Earlier Codex investigations proposed the sensitivity comparisons and supported product threshold. Codex implemented SQL projections, evidence classes, matching, tests and documentation. The weak-support split is an interpretation, not a verified master-data correction.
- **ChatGPT-assisted architecture** — No independently documented ChatGPT design contribution was supplied. The architecture requirements are attributed to the owner and implementation choices to Codex. No standalone agent or paid integration was introduced.
- **Deterministic checks** — DuckDB applies the reviewed plan. Separate Python and Decimal logic examines original Excel values, positions and memberships. These separate implementations are technical checks, not independent human sign-off. [Evidence](PREPARATION.md) and [timings](TEST_RESULTS.md) are recorded. No new discovery iteration or M3 analysis.

## 2026-12-16 · M3

**Owner contribution** — Accepted M2.3, set capacity to five codes, authorized three iterations and requested aggregate challenges and evidence-based recommendations. No independent human hypothesis, time measurement or baseline was supplied. The D007 prediction originated in the earlier AI-authored brief. Approval does not transfer authorship.

**AI plan and tests** — Codex wrote the [plan](ANALYSIS_PLAN.md) before M3 queries. D007 and prior quality evidence were known. The thresholds are management assumptions proposed for discussion.

| Pass | Prediction, alternative and outcome | Evidence |
| --- | --- | --- |
| 1 · Magnitude | The monetary leader would survive removal of its largest invoice. Supported. The five monetary leaders would all remain recurrent priorities. Rejected, three overlap | F01, F02, F08 |
| 2 · Segments | The gross peak would coincide with peak invoice count. Rejected. A common ratio of marked to positive GBP would describe both selected merchandise codes. Rejected descriptively. 22423 has more positive activity but much lower intensity than 71477. One known ID represents a majority of identified value for 22423. This is absent for M, D and 71477 and unassessable for AMAZONFEE | F02–F08 |
| 3 · Robustness | Tightening recurrence would preserve the shortlist. Supported within tested limits. Two same-day extreme lines prompted a date challenge. The list did not survive it intact. Classification and extreme sensitivity are also material | F05, F09 |

**Scope of evidence** — Verified counts and relationships are observed patterns. Candidate settlement, discount, batch and correction explanations are UNVERIFIED HYPOTHESIS entries. Causal interpretation has INSUFFICIENT EVIDENCE. [Tests](TEST_RESULTS.md) and [results](business.json) distinguish deterministic calculations from AI interpretation. D019 is pending. Stop after three passes. No executed business actions, autonomous integration, measured savings or M4 work.

## 2026-12-16 | M3 human review

The owner approved the AI-proposed D019 rule provisionally, specifically keeping 71477 and the POST alternative. M4 authorized. No separately authored human hypothesis supplied.

## 2026-12-16 | M4

**Human direction** — The owner approved D019 provisionally, retained 71477, specified POST as the alternative and authorized M4 reporting. No independently authored human hypothesis or time baseline was supplied.

**Codex contribution** — Planned decision-focused charts, implemented reusable presentation components, selected the evidence shown, drafted the operational and technical interpretations, wrote tests and inspected desktop and narrow browser captures. Early inspection identified potential ambiguity in sensitivity labels. The final table states the denominator and displays all relative changes. The test selector was corrected to distinguish ranking and sensitivity rows sharing a label.

**Boundary** — Python and SQL supplied the reviewed results. Codex proposed checks against account statements, order links and posting reasons. These explanations remain unverified. No autonomous inference at runtime, business intervention, data correction, external publication or productivity claim. M4 awaits human review.

## 2026-12-16 | M5

**Human contribution** — The owner approved D021, authorized M5 and required a held split, a separate manifest, evidence-based scoring and prospective effort measurement. No manual time trial, separate human hypothesis or model telemetry was supplied.

**Codex contribution** — Authored synthetic fixtures, answer key, detectors, safety checks, timing worker, documentation and visualizations. The same agent ran the evaluation and authored the Python reference checks. Agreement with a separate implementation strengthens numerical evidence. It does not provide independent participant blinding. The advanced checks are deterministic application code, including the benchmark-specific fee and parent rules.

**Disposition** — C has not run. Counts for verified AI-only additions, false or unsupported claims, rejections, redundant findings, unresolved observations and proposed or validated reusable checks remain unavailable. Neither the shift false alert nor the deterministic recall gains are AI discovery outcomes. The isolated participant archive is prepared locally. No handoff, external message or API call occurred. Productivity improvement NOT YET MEASURED. Approval, correction, time, token and cost logs for a future trial remain blank.

## 2026-12-16 | M5.2

**Owner and participant** — The owner authorized the separate Codex-assisted trial and this evaluation. The participant session logged three passes using Node and PowerShell, submitted negative predictions and reported 260.4456982 seconds through output verification. No owner intervention was reported within the trial. Actual human time, cost and token counts are unavailable.

**Evaluator** — The original Codex benchmark designer acted as evaluator with prior knowledge of the answers. Verified the participant's recorded inputs against the original handoff and freeze, replayed reviewed scripts on temporary copies, independently checked key evidence in Python and applied the original scoring functions. A separate conversation is reported by the owner. Enforced isolation, exact model identity, masked judging and independent timestamps cannot be established.

**Outcome** — 56 baseline confirmations, one additional group, one correctly rejected alert and no dropped true B alerts. The participant dismissed three actual targets missed by B. Six other negative screens were correct. Two broader zone hypotheses were rejected and two summaries repeated existing evidence. No new credited cause, defect classification or reusable check validation. The [trial audit](TRIAL_EVALUATION.md) records limitations. This updates the earlier pending C status. Productivity remains NOT YET MEASURED.

## 2026-12-16 | D024 approved and M6 intake

The owner accepted M5.2 and specified the NYC source, creation month, privacy boundary and acquisition-only scope. Codex selected twelve operational fields, borough-only geography, ordered API pages, integrity checks and a minimal JSON adapter. Source request references remain local. No request rows were sent to an AI service, printed in the handoff or committed. No operational conclusions, KPI, transformation, profiling result or investigation budget were inferred.

## 2026-12-16 | D027 assisted operational review

Owner supplied objective and budget then approved the diagnostic gate. Codex authored the [predictions](NYC311_PLAN.md), support and display thresholds, implementation, separate Python check and [interpretation](NYC311_FINDINGS.md). Pass 1 and 2 supported predictions. Pass 3 rejected a five-point residual. No independent investigator or human-authored prediction. Three review items pending, no owner adjudication of findings, acceptance fraction undefined. D028 pending. No row exports or policy changes. Machine timings only. No human intervals, attributable billing, model waits, matched baseline or productivity estimate available.

## 2026-12-16 | M6 closure

The owner accepted the recommendation only. Codex replayed the frozen checks, added release guards, generated both reports and inspected layout. No fourth investigation, new prediction, independent human validation, causal conclusion or measured labor saving.

## 2026-12-16 | M7 supervised implementation

The project owner set the execution requirements, accepted D028 as a recommendation only and authorized local tests. Codex designed and implemented the CLI, configuration checks, handoff generator, replay adapters, tests and documentation. CLI tests cited existing approvals. They created no owner decisions. Both handoffs report exhausted budgets. No additional discovery pass, API call, human effort measurement, productivity claim or external release. Final acceptance remains with the owner.

## 2026-12-17 | M8 privacy stop

The owner approved D030 and authorized local publication preparation. Codex inspected local Git metadata and screened repository content without printing the personal email. The owner’s stop instruction applies. No identity settings, history, source datasets or analytical functionality were changed. The owner retains the choice of remediation and publication authority.

## 2026-12-17 | M8 resumed under D031

The owner selected the separate-copy method and supplied the GitHub no-reply identity. Codex checked it against the connected account, reconstructed and verified the historical commits only in the publication copy, documented the mapping and tested the existing system in an isolated workspace. Codex prepared the recruiter guide and proposed release text, checked source terms and reviewed publication risks. The historical benchmark and analytical outputs are unchanged. No model was run by the CLI. No additional discovery, code license, deployment or publication decision was made.

## 2026-12-17 | D032 release preparation

The project owner approved MIT licensing of original code and public release of the sanitized history. Codex prepared the license using the owner-approved GitHub account name and retained third-party notices and data attribution. The connected account matched the intended owner. The connector lacks repository creation and release operations. Local CLI authentication requires owner intervention. No analytical changes or external writes.

## 2026-12-17 | D032 publication resumed

The owner authenticated GitHub CLI. Codex verified the intended account, created the public repository, pushed only the sanitized main branch and applied the approved metadata. The publication checks used a signed-out browser and an anonymous GitHub source download. The release uses the reviewed notes with version-specific links. No analytical changes, additional investigation or access to the private development archive.

## 2026-12-17 | Public documentation revision

The creator requested a first-person account of project direction and professional use of AI. Codex drafted the wording from the instructions and recorded decisions, including D008, D016, D019 and D028. The revision distinguishes human review from AI-authored code, analytical hypotheses and both verification paths. No new analysis, participant claim or productivity measurement.
