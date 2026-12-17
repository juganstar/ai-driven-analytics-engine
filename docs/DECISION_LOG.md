# Decision log

Use dated entries with status, owner, rationale and consequences. Preserve earlier proposals when recording approval, rejection or replacement.

## 2026-12-16 · M0.1

| ID | Status and owner | Decision or proposal | Rationale and consequence |
| --- | --- | --- | --- |
| D001 | APPROVED by human project owner in initial brief | Limit M0.1 to local project setup and documentation | Establish traceability before acquiring data or implementing software. No downloads, installs, pipeline or remote creation |
| D002 | APPROVED by human project owner in initial brief | Target one public-data case and roughly 25 human hours | Prioritize a functional vertical slice with preserved originals, deterministic calculations and accountable review |
| D003 | PROPOSED by AI | Evaluate local files, embedded SQL and Python | Minimize setup. Source size, formats and reproducibility needs will guide selection |
| D004 | PROPOSED by AI | Review AI suggestions manually and record cleaning approvals | Keep accountability visible. Interface and approval format remain open |
| D005 | PROPOSED by AI | Use a repeatable local run, independent metric check and static report | Simplify review. Runner, validation tolerances and presentation format remain open |

## 2026-12-16 · M0.2

The project owner authorized research and a proposal only. The owner will decide both entries below.

| ID | Status and owner | Proposal | Rationale and consequence |
| --- | --- | --- | --- |
| D006 | PROPOSED by AI | Select [UCI Online Retail II](DATASET_SELECTION.md) | Explicit attribution terms and scope for measurable review decisions outweigh workbook complexity. Confirm source structure and missingness in M1 if authorized |
| D007 | PROPOSED by AI | Adopt the [Q3 2011 operations brief, KPI and acceptance tests](BUSINESS_REQUIREMENTS.md) | Prioritize up to five stock codes by gross cancellation-marked line value. Test sensitivity to individual invoices before recommending follow-up. No inference of losses |

Neither entry authorizes download, implementation, cleaning or technology adoption.

### Human review · 2026-12-16

- **D006 APPROVED** by the project owner. Use the official UCI Online Retail II source.
- **D007 APPROVED with conditions** by the project owner. Keep cancellation activity distinct from financial loss. Preserve originals, types and lineage. Treat statistical flags and repeated lines as observations pending review. No cleaning, imputation or removals in M1.
- **D008 APPROVED** by the project owner. Separate reusable engine code from case logic permanently. Python, Pandas, DuckDB, OpenPyXL, Pytest, Parquet and Codex are approved for the initial stack, resolving D003. Defer Plotly and Streamlit to reporting. M1 ingestion and profiling are authorized after the M0.2 commit. M2 requires a new decision.

## 2026-12-16 · M1 implementation

- **D009 Implemented by Codex under D008** — Use an untouched local ZIP and workbook, with a tagged text representation in Parquet for mixed Excel types. Include source hash, worksheet and row in each local ID. Compare repeated records using all decoded source values and types without lineage. This avoids merging numbers with similar text.
- **D010 Implemented as diagnostics only** — Use strict 1.5 IQR fences, continuous P99 screens, digit-free code flags and calendar boundary checks. Report their definitions and limitations in the dictionary. No flag changes the source population or establishes a cleaning rule.

## 2026-12-16 · M2.1

- **D011 APPROVED by project owner** — M1 accepted. M2.1 evidence gathering and cleaning proposals authorized, starting with cross-sheet repeats. Stop for another human decision before any cleaning.
- **D012 PROPOSED by Codex** — [P1–P4](INVESTIGATION.md) cover a historical overlap view, preservation of within-sheet repeats, exception flags and Q3 code review. Each is pending owner review. No transformation, exclusion or altered KPI definition has been approved.

### D012 owner resolution · 2026-12-16

The owner APPROVED P1 (historical overlap treatment), P2 (retain within-sheet repeats) and P3 (flag only). P4 is APPROVED FOR INVESTIGATION ONLY. No permanent classification or exclusion policy is approved. M2.2 is limited to the extended investigation and reusable quality framework after the M2.1 commit. Do not apply permanent cleaning or start M3.

## 2026-12-16 · M2.2

- **D013 APPROVED by owner** — Make the reusable quality methodology and supervised investigation loop permanent. Limit this investigation to three discovery iterations. Preserve the existing stack and source snapshot.
- **D014 Diagnostic assumptions by Codex** — Use six prior observed months, a 20-line minimum for robust group checks, a 3.5 modified z threshold and strict tails. Compare descriptions and invoice recurrence at five and ten supporting invoices. The screens have no policy authority.
- **D015 PROPOSED by Codex** — [P5 and P6](EXTENDED_REVIEW.md) separate overall activity from the provisional product scenario and retain flagged lines. Owner disposition pending. No new exclusions or permanent classifications.

### D015 owner resolution · 2026-12-16

The owner APPROVED P5 and P6. Preserve every eligible cancellation line for the primary KPI. Label the merchandise analysis provisional, reconcile uncertain activity independently, and retain missing customers, outliers and other exceptions. Inferences are not authoritative. M2.3 controlled preparation is authorized after this commit. Stop before M3.

## 2026-12-16 · M2.3

- **D016 APPROVED by project owner** — Four logical layers, reversible approved rules and six scopes. Count paired overlap once only in F. Keep AMAZONFEE provisional administrative and M and S ambiguous. Maintain four evidence classes, the full D007 KPI and the earlier merchandise regression totals. Preserve all original values. No additional exclusions or M3.
- **D017 Implementation by Codex under D016** — Use DuckDB views with compact local lookups, an exact registered plan and pinned [policy v1.0.0](../cases/retail_policy.json). Reuse M2.2 support at five invoices. Treat conflicting labels and owner overrides as ambiguous and weak support as insufficient evidence. This subdivision preserves D as a whole. It remains an analytical interpretation for owner review.

## 2026-12-16 · M3

- **D018 APPROVED by project owner** — M2.3 accepted. Authorize M3 investigation of Q3 2011 using the approved views, with at most five recommendations and three discovery iterations. Preserve the primary KPI and cleaning policy. Recommendations require human review. M4 remains unauthorized.
- **D019 PROPOSED by Codex** — Prioritize AMAZONFEE, M, D, 71477 and 22423. Use at least three invoices over two months and order by GBP beyond each code's largest invoice. A same-day sensitivity challenge displaces 71477 with POST. Decide whether to investigate the pair of July postings or prioritize a more dispersed pattern. See [F01–F09](BUSINESS_FINDINGS.md). These are proposed actions with no approved operational change, altered eligibility or savings claim.

## 2026-12-16 | M3 human review

**D019 APPROVED provisionally by the owner** for this investigation. Preserve the complete D007 KPI. Retain AMAZONFEE, M, D, 71477 and 22423, including the targeted same-day check. Substitute POST only for a date-dispersed mandate. Keep merchandise priorities separate. No universal optimum or business process change is implied. M4 reporting authorized.

## 2026-12-16 | M4

- **D020 Implemented by Codex under the M4 brief** — Generate an offline Plotly dashboard and two HTML reports from [reviewed evidence](REPORTING.md). The browser switches among validated populations. Rendered labels and presentation ratios retain the agreed denominator. Preserve the D019 operational ranking and a separate product comparison. No policy changes, API service or remote publication.
- **D021 PROPOSED for owner review** — Accept the M4 package for the portfolio. Confirm whether the operational and product distinction, uncertainty and investigative checks are sufficiently clear. Approval of the provisional priority method does not constitute report sign-off.

## 2026-12-16 | M4 review and M5 authorization

**D021 APPROVED by the project owner.** Accept the M4 reporting package. Preserve the retail release, analytical policies and sources. Authorize M5 evaluation using separate controlled fixtures. No M6 work or publication.

## 2026-12-16 | M5

- **D022 Implemented by Codex under the M5 request** — Freeze benchmark v1 at `ec90c6c` before held evaluation. Keep A, B and future C distinct. Score finite category-specific universes, separate detection from classification and review, preserve all original results and publish observed failures. Use synthetic-only tests for preparation and scaling.
- **D023 PROPOSED for owner review** — Accept the deterministic M5 results and limitations. Decide separately whether to authorize a fresh supervised discovery trial and a matched manual comparison. Confirm the evaluator, participants, isolation, resource limits and scoring process first. The current agent has seen the answers. No approval assumed for M6, paid services or publication.

## 2026-12-16 | M5.2

- **D023 scope clarification from the owner** — The owner confirmed authorization and completion of the separate assisted trial and requested evaluation. No sign-off on a matched manual comparison or all M5 results is inferred.
- **D024 PROPOSED for owner review** — Accept the [single-trial adjudication](TRIAL_EVALUATION.md). Count one additional depot pattern and one removed false alert. Preserve three misses, zero new confirmed causes and unmeasured productivity. Decide separately whether to authorize a fresh, preregistered replication with masked adjudication and matched manual work. No threshold change, new detector, M6 or publication.

## 2026-12-16 | M5.2 approval and M6 intake

- **D024 APPROVED by the project owner.** M5.2 is complete. Retain the single-trial limitations. No replication, matched manual run or change to the detectors was requested.
- **D025 APPROVED scope from the owner** — Prepare a separate January 2025 NYC 311 case from official dataset erm2-nwe9. Acquire all requests by creation date with a limited operational projection, record provenance and prepare the framework handoff. No profiling, investigation, cleaning or analysis.

- **D026 Implemented by Codex under D025** — Use the [twelve-field projection](NYC311_INTAKE.md), source calendar timestamps, borough-only geography and ordered raw response pages. Preserve the request key locally for linkage and generate positional lineage independently. Keep the analytical objective and KPIs unset pending owner direction.

## 2026-12-16 | D027 approved by project owner

Investigate NYC 311 handling bottlenecks and recommend opportunities within three iterations. Owner explicitly approved the [read-only screen](NYC311_PLAN.md) across January creations by agency and problem, seven days primary with one and thirty day comparisons and separate date exceptions. No approval for interventions or publication.

- **D028 PROPOSED by Codex, project owner decision pending** Review [N1-N3](NYC311_FINDINGS.md). Decide whether to scope an HPD unsanitary condition workflow review and request steward clarification on status and dates. No changes to channel routing proposed. Additional data access, sharing, interventions and publication require separate authorization.

## 2026-12-16 | D028 APPROVED by project owner

Accept the HPD unsanitary condition workflow review and steward questions as recommendations for future investigation only. The three iterations are exhausted. Owner authorized final verification and local reports. No further inquiry, operational intervention, access, cleaning or external release.

## 2026-12-16 | M7 execution

- **D029 APPROVED scope from the project owner.** Implement and locally validate a unified CLI across the two supervised cases, document the portfolio and stop for review. Preserve existing source data, findings and budgets. No API invocation or GitHub publication.
- **D030 PROPOSED by Codex for owner acceptance.** Adopt the implemented [registered replay interface](EXECUTION.md) with local JSON checkpoints, recorded decision references, case-specific adapters and a manual handoff. No new business rule, identity service or deployment decision.

## 2026-12-17 | D030 APPROVED by the project owner

The owner accepted the unified execution interface, supervised workflow and documentation. The initial portfolio implementation is feature-complete. M8 authorizes a local publication audit and preparation only. Preserve validated behavior, evidence, approval boundaries and Git history. No new license, remote or push authorized.

## 2026-12-17 | D031 APPROVED by the project owner

Option B with safeguards. Retain the original development archive in place. Create an independent publication copy and replace the personal email in author and committer fields with the owner-confirmed GitHub no-reply address. Preserve attribution, individual commit contents, timestamps and order. The [commit map](HISTORY.md) links archive identifiers to the publication history. Keep benchmark evidence frozen. Resume M8 validation and stop for final review.

**D032 PROPOSED by Codex.** Review the [portfolio](../README.md), [release copy](RELEASE.md), [audit](TEST_RESULTS.md) and distribution boundaries. Decide separately whether to select a project code license and whether to publish this copy. No remote, push or release authorized.

## 2026-12-17 | D032 APPROVED by the project owner

Publish the sanitized copy only as the public GitHub repository `juganstar/ai-driven-analytics-engine` on `main`, with release `v1.0.0`. Apply the [MIT license](../LICENSE) to original project code. Retain the Plotly and other upstream notices, dataset attribution and usage terms. Keep the original development archive private and unchanged. No new analytical functionality or operational action is authorized. Stop for owner intervention if creation or authentication requires it.

## 2026-12-17 | D033 creator-directed portfolio revision

The creator requested first-person public documentation describing the motivation, architectural decisions, supervision, validation and use of AI. Revise the README, repository description and release text. Preserve the v1.0.0 tag, analytical implementation, evidence, benchmark limitations and contribution records.
