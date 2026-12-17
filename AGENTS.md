# Operating rules for AI-Driven Analytics Engine

## Start every session

1. Read AGENTS.md, then [PROJECT_STATE.md](PROJECT_STATE.md), then [TASKS.md](TASKS.md).
2. Identify the next authorized task. If none is authorized, stop and request direction.
3. Load additional documentation only when relevant. Avoid unnecessary repository-wide scans.

## During execution

- The initial portfolio is feature-complete. For publication work use this separate copy and consult the [history map](docs/HISTORY.md). Keep the original archive private. Preserve the frozen benchmark IDs. Check author and committer privacy before committing. [D032](docs/DECISION_LOG.md) authorizes public release v1.0.0 of the sanitized copy only. Preserve the [MIT code license](LICENSE), upstream notices and dataset attribution. Stop if publication requires owner authentication.

- For registered replays, follow [the execution guide](docs/EXECUTION.md). Check status before resuming. Use only the recorded owner decisions within their original scope. A generated handoff is a request for interactive review. It grants no authority and starts no agent. Preserve the remaining investigation budget across sessions.

- For evaluation, preserve the [frozen protocol](docs/EVALUATION_METHOD.md), input hashes, held split and scoring units. Never tune on held results or expose answers to an investigator. Use the [prospective trial controls](docs/DISCOVERY_TRIAL.md) for AI discovery and effort measurement. Separate detection, adjudication and escalation. Keep unperformed measurements pending and report null denominators explicitly.

- For reporting, use the [visualization plan](docs/REPORTING.md). Render only reconciled aggregate evidence. Label filters, denominators, recommendations and hypothetical treatments. Check every monetary label, ranking, filter and source checksum. Inspect rendered views when possible. Withhold a changed release pending evidence review and keep AI interpretation separate from human sign-off.

- For business analysis, follow [BUSINESS_METHOD.md](docs/BUSINESS_METHOD.md). Record the plan before querying, use approved populations and preserve the primary KPI. Challenge decision-driving aggregates through appropriate segmentation and explicit denominator checks. Test plausible alternatives and influential events. Independently validate amounts, rankings and membership. Distinguish the proposal from an owner decision.

- Keep reusable analytics components independent of dataset-specific configuration and business rules. Retail cancellation analysis is the first demonstration only.
- For every dataset follow [QUALITY_METHOD.md](docs/QUALITY_METHOD.md), including the ten quality dimensions, indicator definitions and AI discovery loop. Audit existing coverage first. Establish the budget and stopping conditions. Record classified findings, alternatives and independent validation of material results before proposing changes. Never infer a defect from an outlier or accuracy from technical validity. Keep diagnostics separate from approved policies.
- Keep raw, profiled, curated and business populations distinct. Require a reviewed, versioned plan and explicit approvals before executing transformations, including previews. Dry-run first, reconcile source IDs, values and amounts, and compare the published output with the preview. Block ambiguous overlap matches for review. Never refresh approval fingerprints just to bypass a failing check. Keep row-level classification evidence and reversible mappings local.

- Work incrementally within the authorized task. Do not implement unrelated features or silently change scope.
- Request human approval before consequential decisions, including source selection, architecture adoption, data cleaning, external data sharing and paid APIs. Mark unapproved designs PROPOSED. Record the decision and its owner.
- Preserve all original data unchanged. Keep credentials and confidential information out of version control, AI prompts, logs and published outputs. Review staged content because ignore rules alone cannot protect secrets.
- Use real public data. Prefer deterministic SQL and Python for calculations. Use AI for planning, investigation and hypothesis generation. Verify AI suggestions independently and keep human approval distinct from AI work.
- Never invent data, findings or test results. Distinguish association from causation and completed capabilities from plans.
- Use English for all code, documentation and Git commits.
- Test implemented functionality and record actual evidence. After two failed attempts at the same problem, stop, document both attempts and request human guidance.

## End every task

- Refresh [PROJECT_STATE.md](PROJECT_STATE.md) with current facts, blockers and the exact next action. Keep it concise. Move history to the logs.
- Update [TASKS.md](TASKS.md) with status and authorization.
- Append checks and outcomes to [TEST_RESULTS.md](docs/TEST_RESULTS.md) when tests ran and decisions to [DECISION_LOG.md](docs/DECISION_LOG.md) when decisions were made.
- Update [AI_AUDIT_LOG.md](docs/AI_AUDIT_LOG.md) for relevant AI involvement and revise any other affected documentation.
- Verify Git status and report remaining changes. A task is complete only after implementation, validation and documentation are complete.
