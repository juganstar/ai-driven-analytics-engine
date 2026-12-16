# Business requirements

The intended user is an analyst at a small or medium-sized company. The analyst needs to answer a recurring business question and explain the evidence to a decision-maker. The [candidate comparison](DATASET_SELECTION.md) supports the proposal below.

## Initial portfolio acceptance criteria

M1 delivered the source manifest and [quality report](quality.md). M2.3 delivered [approved analytical populations](PREPARATION.md). M3 delivered [findings](BUSINESS_FINDINGS.md) with [KPI definitions](BUSINESS_METHOD.md). All eligible cancellation activity remains primary. Merchandise is a provisional subset. The owner approved the five-slot rule provisionally under D019.

The owner approved M4 under D021, including the [offline dashboard](../reports/dashboard.html), [management brief](../reports/executive.html) and [technical record](../reports/technical.html). See [visualization choices](REPORTING.md) and [validation](TEST_RESULTS.md). [M5](EVALUATION.md) measures deterministic checks and cleaning safety on synthetic inputs. [M5.2](TRIAL_EVALUATION.md) evaluates one authorized assisted review. An independently human-authored prediction and a matched effort baseline remain outstanding.

| Requirement | Evidence for human review |
| --- | --- |
| Reproduce the analysis | Retrieve a documented public source, preserve the original and rerun calculations from the same input and recorded settings |
| Assess quality | Show profiling results, inconsistent records and potential anomalies with explicit detection rules |
| Control changes | Trace each cleaning operation to a human approval and account for changed or excluded records |
| Investigate collaboratively | Distinguish AI proposals from human hypotheses, record challenges and test explanations against observable data |
| Validate findings | Independently recompute the primary metric, reconcile discrepancies and disclose unresolved limitations |
| Communicate responsibly | Link a visualization and recommendation to the calculation, state uncertainty and distinguish association from causation |
| Evaluate assistance | Track manual and assisted effort for comparable work, AI proposals accepted, revised or rejected, and human corrections |
| Protect information | Review license terms and data sensitivity before use. Exclude credentials and confidential information from shared material |

## M0.2 decision brief | APPROVED with conditions

The owner approved D007 subject to preserving all records and lineage. Flags do not establish defects or authorize changes. M1 profiles the full workbook. The Q3 ranking, interventions and business recommendations belong to later milestones.

**Scenario assumptions** — A small UK online gift retailer serves consumers and wholesale buyers. Its operations manager can investigate up to five stock codes each quarter. Company size, review capacity and process are simulated. The source establishes the sector and wholesale context.

**Primary problem** — Which stock codes should the manager investigate first based on the value of cancellation-marked activity recorded in Q3 2011? The review should distinguish recurring activity from an isolated large invoice before suggesting an operational follow-up.

### One primary KPI

**Gross value of cancellation-marked lines (GBP) per stock code** = sum of `abs(Quantity) × UnitPrice` for eligible lines grouped by stock code. Rank descending on unrounded decimal totals, then ascending by code for ties. Display to pennies. Show up to five codes, with a reason for investigating or deferring each.

- Use invoice timestamps from 1 July 2011 inclusive to 1 October 2011 exclusive, as recorded. This historical quarter avoids December's partial coverage. Verify actual coverage before reporting. Include all countries.
- Require a trimmed invoice identifier beginning with C, case-insensitive, a nonblank stock code, a valid timestamp, a finite nonzero quantity and a finite positive price. Preserve raw identifiers. Separate positive and negative quantities in the review so the gross measure cannot hide opposing signs.
- Missing customer IDs or descriptions alone do not disqualify an eligible line. Flag suspected repeats and potential non-product codes for review. Keep them in the provisional calculation until a human authorizes changes. Never label an unverified code as merchandise.
- Record every eligibility failure, including unassignable dates. Keep out-of-period and ordinary invoices separate from invalid records. These rules and any change to the analytical population require approval.

### Secondary KPIs and questions

| Measure | Calculation and investigation |
| --- | --- |
| Distinct cancellation invoices per code | Count distinct eligible invoice IDs per code. Is the value spread across recurring invoices? |
| Largest invoice share | Divide the largest eligible invoice subtotal for a code by its primary KPI. Does removing that invoice in a sensitivity check change the shortlist? |
| Positive invoice line value | Sum quantity times price for Q3 non-C invoices with valid IDs, codes, dates and positive finite quantities and prices per code. Do high-ranking codes also have high positive activity? |

Use the same code and date conventions throughout. Report undefined shares as unavailable. Distinct invoices can span codes. Do not sum those counts across codes.

**Initial hypothesis and result** — The leading code remains in the top five after removing its largest contributing invoice across all codes. Ties use the lowest invoice ID. M3 confirmed the prediction for AMAZONFEE. The value ranking retains all five codes. All eligible quantities have the same negative sign. The [prior repeat sensitivity](EXTENDED_REVIEW.md) already showed unchanged gross membership. No production records were altered. The [plan](ANALYSIS_PLAN.md) challenges recurrence and the operational usefulness of monetary ordering separately.

### Expected deliverables and measurable acceptance criteria

| Deliverable | Proposed completion test |
| --- | --- |
| Source manifest and quality report | Record source, license, checksum, sheet mapping and period coverage. Reconcile every source row to one disposition. Report counts for nulls, parsing failures, sign patterns, possible repeats and unusual line values |
| Anomaly and approval register | Flag line values above the eligible population's 99th percentile for review, documenting the percentile method and ties. Link every changed or excluded record to an approved rule and reconcile before/after counts and GBP totals |
| Investigation record | Record at least one human and one AI hypothesis, an alternative explanation, a deterministic test and disposition for each. Compare the base and sensitivity shortlists |
| Reproducible analysis | On the same approved rows, independent SQL and Python calculations must agree on every code total to the penny and on the ordered shortlist. Reproduce both on a second run from the unchanged snapshot |
| Generated chart and decision brief | Trace every plotted total to the validated table. Explain concentration and review priority for each listed code, disclose limitations and obtain human sign-off. If no eligible lines exist or reconciliation fails, withhold ranking and report the blocker |
| AI evaluation | Record review time and suggestion outcomes. Claim time savings only with a comparable measured manual baseline |

**Limits** — The KPI measures recorded activity. It cannot establish refunds, lost revenue, margin, cancellation probability, reasons or linkage to original purchases. A large value may reflect bulk transactions, high prices or high volume. The historical records cover one retailer. No causal inference or extrapolation to current performance is justified.

**Complexity estimate** — Moderate. The [roadmap](../TASKS.md) allocates 22 human hours to M1–M5 after three planned setup and selection hours. M4 extends the original single-chart proposal to linked views of the same historical quarter and supporting source controls. Forecasting, refund matching and automated corrective actions remain outside scope.

## M6 and M7 | Supervised reuse

The owner selected [NYC 311](NYC311_INTAKE.md) to test whether a second operational decision can use the engine. Prioritize a future workflow review using counts of requests lacking a valid closure within seven days. Preserve all January creations, distinguish missing and inconsistent dates, and report supported comparisons as descriptive. D028 accepts the recommendation only.

Both registered cases must use the same [local execution contract](EXECUTION.md), preserve sources, pause for existing approvals, reconcile the published aggregates and expose an auditable status. New policies, exploratory work and external release require separate decisions.
