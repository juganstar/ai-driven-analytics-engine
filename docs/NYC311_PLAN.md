# NYC 311 | Read-only diagnostic plan v1

D027 owner authorization on 16 December 2026 covers the objective, three iterations and seven-day diagnostic. Decision for the project owner after review is where to request workflow evidence for January 2025 service handling. Capacity and intervention costs unknown. A false priority can divert staff from urgent work. No staffing, policy, cleaning, preview or release approved.

Use all [pinned January creations](NYC311_INTAKE.md), one published row per request subject to key checks, including later updates as captured. No curated population. Compute wall-clock differences in queries only. Count rows without a valid closure in [0,168] hours by agency and problem, divided by all rows there for rates. Split into later recorded, absent and inconsistent (unparseable, negative or beyond capture). Status is separate. Neither an SLA nor a measure of field resolution. Null for empty denominators. No due date inference. No financial unit.

Codex design choices for diagnostics only, frozen before querying

1. Predict the leading count differs from volume alone and remains first using only observed late timestamps as numerator. Alternative is exposure or missing data. Compare all groups by descending count then ascending agency and problem, display first three for brevity, no operational cutoff. Compare 24 and 720 hours independently. Audit all 12 fields, ID preservation, typed repeats, key support, four timestamp parses, status and closure consistency, calendar coverage and duration distribution. Stop on key or reconciliation failure. Independent raw Python replay before interpretation.
2. If material, challenge the result by time, largest creation day, borough and channel. Freeze specific prediction after pass one.
3. If a distinct actionable uncertainty remains, test a competing explanation within groups. Record prediction before execution. Stop early for no material gain, owner boundary, two failures on one problem or budget. Verification adds no hypotheses.

Keep local aggregates only, show named strata with at least 100 requests. No row exports. Compare independent JSON and DuckDB counts, group membership and order. Real accuracy, foreign keys, process stages and seasonality require additional evidence. No human prediction supplied. Track new case and test lines including blanks separately from existing uncommitted intake, changed engine lines and machine seconds. No matched productivity experiment.

### Iteration 2 preregistration

Pass 1 supported both predictions. HPD unsanitary leads at seven and thirty days, heat leads at one. Codex predicts the seven-day leader survives removal of its largest contributing creation day across all groups (earliest tie), and exceeds 50% in every supported borough, channel and creation week (days 1-7, 8-14, 15-21, 22-28, 29-31). Alternative is a localized spike or intake mix. Compare all three leaders. Count date-order exceptions separately. Use the fixed seven-day numerator. Compare top three ranks and share before and after the hypothetical exclusion.

### Iteration 3 preregistration

Pass 2 supported both predictions. Plumbing showed an 8.58 percentage point phone excess, unlike the other two leaders. Codex predicts at least a 5 point gap remains after matching on borough and nonblank descriptor. Alternative is different case mix. Use pooled request weights in cells with at least 20 per channel, require 70% coverage per channel for interpretation. Compare with the same supported rows unweighted by mix. Test 50 per channel separately. These thresholds guide evidence review only. No raw detail output. Stop after this check.
