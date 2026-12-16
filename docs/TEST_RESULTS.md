# Test results

Record the task, date, scope, commands or method, actual outcomes and limitations. Preserve failures and subsequent corrections.

## 2026-12-16 · M0.1

Git inspection confirmed the expected repository root, an unborn master branch and no configured remotes. Both Git identity checks returned exit code 0.

- PASS — PowerShell checked the ten required Markdown paths for top-level headings and resolved all 20 relative links. The roadmap estimates totaled 25 hours.
- PASS — Git check-ignore matched seven representative private, data, environment and output paths and left .env.example eligible for tracking.
- Initial staging was blocked by sandbox permissions on .git/index.lock. The documentation checks above completed before staging.
- PASS — The authorized retry staged exactly the 11 expected paths. The repeated checks passed and `git diff --cached --check` reported no whitespace errors.
- Scope was limited to repository setup. No analytics, dataset or runtime tests were applicable.

## 2026-12-16 · M0.2

- Reviewed UCI metadata for Online Retail II and Bike Sharing, Creative Commons attribution terms and indexed original hotel article text. Direct article access was restricted. Hotel supplement terms remain unconfirmed. UCI retail missingness metadata is inconsistent.
- PASS — PowerShell checked top-level headings in 11 Markdown documents, resolved all 32 local links and checked consistent column counts within tables.
- PASS — Confirmed three candidate columns and ten criteria rows, PROPOSED status for D006 and D007, and a 25-hour roadmap total.
- PASS — `git diff --check` found no whitespace errors in tracked changes. A separate trailing-whitespace check passed for the new selection document.
- No source file, data quality, KPI, pipeline or reproducibility tests ran. Proposed acceptance tests remain pending authorization and implementation.

## 2026-12-16 · M1

- **Setup** — The default Windows Python alias was unavailable. Created a project virtual environment with the installed runtime's Python 3.12.16 and recorded versions in [requirements.txt](../requirements.txt). Sandbox DNS and package lookup required authorized network access. UCI download and PyPI installation succeeded. `python -m pip check` reported no broken requirements.
- **Source and count** — Both SHA-256 checks matched on reuse. A direct count of worksheet XML row elements and a separate streaming XML parser check gave 525,462 and 541,911 rows including headers. Subtracting two headers gives 1,067,371 lines, equal to UCI metadata, OpenPyXL ingestion and DuckDB Parquet counts. Contiguous Excel positions, recomputed IDs and 1,067,371 distinct IDs all passed.
- **Initial fixtures** — Six passed and three failed in 2.85 s. DuckDB had an unconsumed aggregate result and two tests used a removed relation method. Fully consumed result sets and switched the test count to the connection API. Rerun passed all nine fixtures in 2.06 s.
- **Final suite** — `python -m pytest -q` passed 10 tests in 8.65 s, including the XML and snapshot regression check. Fixtures cover a non-retail workbook, blank rows, stable IDs, mixed types, typed repeats, formula and error storage, numeric fences, nulls, invalid headers, sign and price flags, period bounds, percentile ties and empty populations.
- **Execution** — First ingestion 38.755 s and profile 2.527 s. Rerun from the unchanged archive via `python -m cases.source` and `python -m cases.report` took 42.998 s wall time including startup and report output, excluding network, installation and tests. Internal timers measured 38.856 s ingestion and 2.526 s verification and profiling. Both runs produced identical Parquet SHA-256 and matching JSON profile and retail sections.
- **Limits** — The regression check recomputes the same logic. Only the XML count is an independent source count. No production KPI, human effort, data correction or defect classification was tested.
- **Publication checks** — Verified 12 Markdown documents, 46 local links, exact Markdown regeneration from aggregate JSON and both documented source hashes. Git excludes the archive, workbook, Parquet, local manifest and environment.

## 2026-12-16 · M2.1

- **Source verification** — The case checks the original archive, workbook and local Parquet hashes, verifies source IDs and worksheet positions and reconciles the M1 cross-sheet group count and retail checks before publishing aggregates.
- **Independent check** — The direct OpenPyXL scan compared typed Python tuples from both December 2010 blocks without SQL or Parquet. One test passed in 29.75 s. Each copy had 22,523 lines and the same 22,202 groups and frequencies across 1,088 invoices. Comparing in sheet order showed 3,551 differing positions.
- **Replay** — Repeating `python -m cases.investigate` took 3.808 s wall time and yielded identical SHA-256 for [aggregate evidence](investigation.json).
- **Suite** — `python -m pytest -q --tb=short` passed all 13 tests in 43.27 s. New checks cover unequal counts, unmatched keys, nulls, numeric versus text identifiers, reconciliation, independent workbook evidence and snapshot regression. No cleaning or post-cleaning tests were run.

## 2026-12-16 · M2.2

- Replayed M1 from the verified snapshot and matched the published generic profile and retail checks. Two final `python -m cases.extended` runs took 8.159 s and 8.289 s wall time including startup and output. SHA-256 of aggregate JSON matched between runs.
- `python -m pytest -q --tb=short` passed all 19 tests in 63.34 s including all 13 existing tests. Additional fixtures cover missingness, invalid types, cross-field rules, partial dependencies, temporal gaps, flat and small groups, calibration spikes, known copies, intentional repeats, ambiguous events and exact service labels.
- [Independent financial replay](../tests/test_financial.py) streamed the original workbook with OpenPyXL, calculated values with Python Decimal and computed inclusive P99 separately. Verified full-history signed and absolute controls by customer presence, Q3 eligibility, all eight scenario counts, totals, ordered ranks, code amounts, support counts and baseline invoice maxima. The isolated run passed in 24.33 s. This verifies arithmetic under the proposed definitions, not their business truth.
- A separate Python pass over Parquet using dictionaries and sets matched all five assessable and conflict key counts, 3,458 sign exceptions, 604 observed days and 135 missing calendar days. No third-party data or cleaning was used.
