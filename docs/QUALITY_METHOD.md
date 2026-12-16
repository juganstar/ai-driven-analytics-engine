# Reusable quality methodology and discovery protocol

Apply this protocol to every case. The [engine](../engine/quality.py) measures patterns. A case supplies trusted rules, units, exposure definitions and disclosure controls. The human owner decides what is acceptable. Use one stated population, time window and grain for each comparison. Never assign a composite quality score.

## Dimensions and evidence boundaries

| Dimension | Measure or test | Evidence still needed |
| --- | --- | --- |
| Completeness | Null counts, joint patterns and segmented rates with denominators. Compare expected periods | Required fields, expected business days and population register |
| Uniqueness | Typed exact groups, repeated key frequencies and paired occurrences across sources | A business key and rules for repeated events |
| Consistency | Directional dependencies, cross-field predicates, reconciliation by source, period and key | Approved constraints and exception definitions |
| Validity | Required headers, decoded types, domains, ranges, parse failures and unknown predicate outcomes | Domain contract, units, code lists |
| Accuracy | Independently recalculate values, compare against authoritative reference or sampled originals | Agreement with a workbook establishes fidelity only. Real-world accuracy requires independent evidence |
| Timeliness | Event range, gaps, reporting boundaries, lag where event and receipt times exist | Calendar, expected cadence, receipt history and SLA |
| Referential and relational integrity | Test key nulls, parent uniqueness, unmatched foreign keys and join expansion. Compare repeated sources as multisets | Parent tables and approved cardinality. A dependency is not a foreign key |
| Statistical stability | Global and contextual fences, empirical tails and prior-window scores with exposure counts | Comparable periods, mix and seasonality controls for interpretation |
| Business relevance | Compare eligibility, monetary exposure, rank and concentration across plausible treatments | Decision owner, impact threshold, confidence in labels |
| Traceability | Hash inputs, reconcile source positions, retain rules, outputs, tests and decision references | Review sign-off and versioned provenance for every intervention |

## AI discovery loop

1. Verify hashes, shape, types and lineage. Run the deterministic baseline. Retain nulls and all candidate exceptions.
2. Review de-identified patterns. Identify affected populations, overlaps and evidence gaps.
3. Record the hypothesis author, a falsifiable prediction and a credible alternative. Keep untested ideas distinct from results.
4. Prioritize potentially decision-changing issues using exposure, reversibility and uncertainty. Use the approved time and iteration budget.
5. Write and execute reproducible SQL or Python checks against read-only inputs. Test fixtures first where possible. Record denominators and unknowns.
6. Recalculate material results with an independent implementation, preferably from the original source. Resolve mismatches before release.
7. Test competing explanations, including coverage, subgroup composition, overlap and measurement artifacts.
8. Compare baseline and hypothetical treatments using the same grain, fixed thresholds, exact monetary arithmetic, tie order and reconciliation. Retain the baseline.
9. Record evidence, classification, limitations, confidence, elapsed times and unresolved questions. Tag material findings in the anomaly register.
10. Submit reversible proposals with row-level lineage requirements and acceptance tests. Require human disposition before any cleaning.

Only repeat when a finding changes the next question. Stop at no material gain, the approved boundary, two failed attempts at one problem or the iteration limit. M2.2 permits at most three discovery iterations. Verification reruns do not add hypotheses.

### Finding taxonomy

| Classification | Use |
| --- | --- |
| CONFIRMED DATA QUALITY DEFECT | Verified breach of an approved contract or authoritative evidence, with exception handling resolved |
| OBSERVED ANOMALY | Measurable departure warranting review, including statistical flags |
| POTENTIAL BUSINESS EXCEPTION | A plausible operational explanation still needs confirmation |
| UNVERIFIED HYPOTHESIS | A testable explanation without adequate supporting tests |
| EXPECTED BEHAVIOR | Consistent with a stated check or known definition, limited to its population |
| INSUFFICIENT EVIDENCE | Necessary reference, history, sample size or meaning unavailable |

## Check design

- Compare decoded source values with explicit types for exact repeats. Never join on row offset. For independent sources compare key frequencies and totals, then inspect one-sided keys and differing multiplicities before proposing a match. Keep null keys separate.
- Screen plausible ordered field pairs, rank by conflicting fraction and inspect support and missingness. A conflict is a determinant with multiple distinct observed dependents. Count the affected known rows separately. Report partial and wholly unknown groups. Check both local and full-period conflicts. A unique determinant can satisfy a dependency trivially.
- Use only reviewed fields in summaries. Never expose raw identities, tiny identifiable combinations or sensitive free text. Use stable local lineage for authorized follow-up.
- For finite measurements use continuous quartiles and strict Q1 minus or Q3 plus 1.5 IQR, absolute modified z above 3.5 using 0.67448975 times deviation from the median divided by MAD, and strict empirical P01/P99 tails. The M2.2 screens require 20 observations for fences and MAD, 100 for global tails. Count omitted nulls, unsupported groups and zero scales separately. A zero scale abstains. Ties are unflagged. Use contextual distributions for skew or mixed populations. Signed quantities and prices have structural tails. Absolute value magnitudes are right-skewed. No normality or false-positive rate is assumed.
- Validate continuity before a rolling check. Use only preceding periods, require the full history and abstain on zero MAD. Report changes in original units alongside scores. Investigate small scales, seasonality and truncated periods before interpreting a large score.

## Indicator contract

The [M2.2 JSON](extended.json) records computed fractions and exposures. Governance counts come from the [review register](EXTENDED_REVIEW.md). For empty denominators report unavailable. Proportions can be multiplied by 100. Count and currency measures have no population divisor.

| Indicator | Numerator or calculation | Denominator and population | Limits |
| --- | --- | --- | --- |
| Completeness | Present source cells | Rows × source fields | Blank-like text may be present |
| Type validity | Present cells with allowed decoded type | Present source cells | Only type validity, not accuracy |
| Duplicate candidate rate | All occurrences in exact groups of size >1 | All source lines | Not the number to remove |
| Consistency violation rate | True results of a named candidate violation predicate | Assessable rows for that predicate | Null results are unknown. Retail uses sign exceptions, not proven defects |
| Statistical anomaly rate | Strict flags for the specified method and metric | Rows with usable values and scale | Report method and coverage. Do not sum overlapping rules |
| Quarantine rate | Unique source IDs quarantined | All source IDs | Zero when no intervention, not proof of quality |
| Record preservation | Unique verified IDs retained with original positions | Expected source records, independently reconciled | Verify content hashes separately |
| Unresolved issue count | Distinct open register IDs at review | No divisor, named current register | Not an affected-row count |
| Quality rule coverage | Planned checks executed with results | Frozen applicable inventory for the stated family | M2.2 measures the five requested dependency tests only |
| KPI sensitivity | Scenario total minus baseline total | Baseline GBP on approved Q3 scope | Compare ranks and absolute changes too. Undefined if baseline zero |
| Monetary exposure | Sum baseline line magnitudes once per flagged ID | No divisor, eligible population for the flag | Non-additive across flags. No inference of loss |

## AI evaluation and accountability

For each cycle record human questions and approvals separately from Codex proposals, executed checks, supported or rejected hypotheses, pending interventions and independent checks. Deterministic calculations supply numbers. Codex interprets evidence under supervision. No persistent autonomous agent exists.

For future measurement, time a comparable manual task and the assisted task including human review, corrections and setup. Record human minutes separately from machine elapsed time. Report suggestion dispositions (accepted, revised, rejected, pending), verified errors and overrides. Divide accepted suggestions by adjudicated suggestions only and report pending coverage separately. Estimate savings only with a matched baseline and equal acceptance standards. Missing observations remain unavailable.

## Controlled preparation after review

1. Retain the immutable raw snapshot. Freeze the population definition, rule IDs, versions, human approvals and independent regression expectations. Keep case-specific mappings outside the generic executor.
2. Attach quality flags at source grain. Neither flagged anomalies nor unresolved business exceptions authorize corrections or quarantine. Treat a projection's exclusion as a reversible scope decision.
3. Before any preview, verify the approved rules and inputs. Build in an isolated transaction. Compare full-grain denominators, per-field completeness, type validity, consistency, repeats, statistical flags, unresolved issues and preservation. Count each changed or excluded occurrence against its own parent. Distinguish exposure magnitude from signed value.
4. Require exact pairing with equal multiplicity, deterministic order and lineage on both sides for an approved copy treatment. An asymmetric group or changed snapshot must stop the release for review. Do not apply a generic DISTINCT.
5. Reconcile disjoint population partitions by IDs, counts and amounts. Independently validate against original inputs. Compare dry run and repeat builds. Publish aggregate evidence only. Roll back failures and preserve the input, flags, rationale and recovery path.

See the [M2.3 assessment](PREPARATION.md) for a worked example. Its before and after comparisons deliberately use every original line.
