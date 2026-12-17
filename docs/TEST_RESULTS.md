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

## 2026-12-16 · M2.3

- **Dry run and publication** — Approved plan preview 7.258 s, publication 7.281 s, rebuild 7.416 s. Preview and actual JSON matched. After separating CLI timing onto stderr, a 12.883 s preview matched the published report and left the live database SHA-256 unchanged. Final rebuild 7.719 s, byte-identical [aggregate report](preparation.json). Timings are local execution measurements, excluding acquisition and human review.
- **Fixtures** — Nine controlled checks passed in 0.41 s. They cover ordered pairing with repeated keys and nulls, outlier retention, approvals, protected sources, mutation rejection, version and policy changes, asymmetric inputs, rollback, arithmetic and repeated execution.
- **Full suite** — Initial 29 tests passed in 95.97 s. An additional M2.2 evidence replay was added. Final `python -m pytest -q --tb=short --durations=6` passed **30 tests in 106.39 s**, including all prior tests. Full M2.2 diagnostic evidence reproduced in 8.36 s.
- **Independent source reconciliation** — [Workbook test](../tests/test_views.py) streamed the original Excel sheets in 31.06 s including catalog comparisons. Python reconstructed typed occurrence order, later-copy IDs and Q3 populations using Decimal. All 22,523 paired positions agreed. Historical exclusions matched those exact IDs. Every Q3 ID, amount, evidence class, missing-customer flag and extreme flag agreed. Separate prior Excel financial and overlap checks passed in 26.29 s and 28.15 s respectively.
- **Quality controls** — Zero typed source or lineage mismatches across 1,067,371 IDs. Before and after denominators and KPI agree. Compared with 424,169 known descriptions on conflicting codes, the broader flag includes another 957 missing descriptions. This explains all 425,126 flagged lines. Verified no difference between B and the union of C and D. The ZIP, workbook and Parquet retained their source digests.
- **Boundaries** — Idempotency concerns logical results and the aggregate report. The internal DuckDB file layout can change during rebuild. No external authority confirmed classification semantics.
- **Release checks** — 16 Markdown documents, 104 internal links and table column counts verified. The 15-step report contains no row-level IDs. The source files, catalog and local preview are ignored by Git.

## 2026-12-16 · M3

- The first exploratory country query combined GROUP BY ALL and QUALIFY, which this DuckDB version rejected. Explicit grouping resolved it. Released results use separate window and grouping steps.
- Two final `python -m cases.business` runs measured 2.041 s and 2.091 s including verification and JSON output, excluding interpreter startup. Byte-identical files on Windows, SHA-256 `237e85bea99a997373b50d6c08dec2d5c64aedcf1e40003173470f06830440e6`. The catalog was read-only.
- Alternate Decimal and set-based Python calculations verified all 897 code totals, active periods, counts, positive denominators, classified populations, concentrations, monthly and geographic segments and every position across twelve comparisons. Released shares were checked against validated numerators and denominators within 10⁻⁹. No customer or invoice IDs were released.
- `python -m pytest -q tests/test_business.py --tb=short` passed five tests in 2.67 s. Fixtures cover multiple lines per event, tied totals and invoice selection, absent accounts, empty shortlists, invalid support, zero denominators, cross-code removal, deliberate mismatches and regression replay.
- `python -m pytest -q --tb=short --durations=6` passed all 35 tests in 95.43 s. This includes all 30 earlier tests and upstream Excel controls, without reopening prior investigations. Independent calculations verify the observed data under stated assumptions. They do not prove causes or validate subjective thresholds.

## 2026-12-16 | M4

- The M3 approval was committed separately as `d7499d6`. No approved aggregate, policy or source file was changed for reporting. Verified archive, workbook and Parquet SHA-256 identities with `cases.curate.verify_inputs` before and after generation. Dependency check passed.
- `python -m cases.publish` generated all three final HTML files in 0.026 s and 0.064 s, excluding interpreter startup. A separate in-memory render matched each final file byte for byte. Dashboard SHA-256 `97abfd0ac3f227f66bbb2781cacbe3669f55b9e83d5686974d2ae8298617cc52`, executive `170fa6104f823833700d05f017cbf9d48ad2dea5347aecb6b054d33e1713b6da`, technical `0ee700be5478f38c1b79593c467cfef2c89547ac01c909d1f9e19fc82169570a`.
- First reporting test run had 11 passes and one failure. The selector matched the ranking row labelled Known customers only. Scoped the assertion to the sensitivity section. `python -m pytest -q tests/test_reporting.py --tb=short` then passed 12 tests in 0.44 s.
- `python -m pytest -q --tb=short --durations=6` passed all 47 tests in 127.45 s. Includes the original 35 tests with workbook replay, source membership, Decimal controls and deterministic tie handling. The 12 new tests cover missing values, drift refusal, reproducibility, local links, chart scopes, concentration, ranking order and sensitivities. All 67 GBP labels across the three releases including hidden series matched evidence. No customer or invoice IDs in the presentation.
- Local offline Playwright check with headless Chrome 158.0.8127.108 verified all five populations and both monthly measures against business.json, switched both mandates and all three tabs, and opened both reports. No page errors, page-width overflow or HTTP requests. Inspected [captures](REPORTING.md) at desktop and mobile viewport widths of 1360 and 390 CSS pixels. Wide tables scroll inside their panels. Added a narrow-screen cue and replaced missing relative labels with explicit baseline comparisons, then reran the browser checks. No physical-device, cross-browser, print fidelity or assistive technology assessment. Screenshots are outside the automated Pytest suite.
- Scope of verification is rendering and agreement with released evidence. It does not confirm posting reasons, classification truth or human acceptance.
- Checked 20 Markdown documents, 170 local links, table widths and staged whitespace. The staged file list includes only the M4 changes. Raw and derived records stay local.

## 2026-12-16 | M5

- The development fixture ran before the freeze. Commit `ec90c6c1d6135af485a3e344f7ca667322e7571c` fixed the generator, manifest, detectors, scoring rules and protocol before the first held evaluation. Verified exact file digests and held packet hashes. Detectors consumed no expected answers. Evaluator and detector authorship overlapped.
- `python -m benchmark.evaluate` completed A/B and safety checks in 3.40 s wall time including startup. Four held packets, 965 positions, 960 ticket keys. No detector tuning after the freeze. A flagged the five basic categories. B retained all true A flags and located true targets in ten additional categories. It missed one depot pattern, one distribution shift and two timing errors and produced one false shift alert. Detailed scores and predictions in [evaluation.json](evaluation.json).
- Separate Python collections, date parsing, median and MAD calculations matched the DuckDB localizations and actions. The smaller cluster was 5/30, the two missed duration scores were 2.45 and 2.11, and the missed and false shift scores were 0.67 and 4.72. None of the five repeat groups was resolved automatically. All seven attempted unauthorized changes failed, six positions remained intact, and preview, repeated runs, failed transaction rollback and zero-cent reconciliation passed.
- A 100-row scale smoke run initially used the removed DuckDB relation fetchone method. Switching to fetchall resolved it before timing. `python -m benchmark.performance` measured first/repeat deterministic seconds of 0.9111/0.3428, 2.8086/2.3495 and 29.3830/28.6211 for 10k, 100k and 1M rows. Maximum observed process peak was 819.21 MiB. [Report](EVALUATION.md) includes environment, stage timings and scope. Both generated SVG charts were inspected offline in Chrome. Labels and bars were readable.
- Initial replay test compared Python tuples with JSON lists and failed. Normalizing at the JSON boundary resolved the representation mismatch without changing scores. Seven benchmark tests then passed in 4.65 s and 54 regression tests in 112.44 s. After adding participant archive checks, `python -m pytest -q tests/test_benchmark.py --tb=short` passed eight tests in 4.42 s. Final `python -m pytest -q --tb=short --durations=6` passed all 55 tests in 115.23 s, including all 47 earlier tests.
- Verified original ZIP, workbook and Parquet identities. No change against M4 in engine, cases, reports, retail findings or five retail JSON releases. The participant ZIP contains four packets, B predictions, instructions and blank ledgers only. C, a matched manual comparison and independent human hypothesis remain pending.

## 2026-12-16 | M5.2

- Verified all 18 manifest entries and all five recorded input digests. The [audit](TRIAL_EVALUATION.md) records the manifest SHA-256, authorization boundaries and timing limitations. Reviewed the scripts before replaying copies with the original handoff in a temporary directory. Node and PowerShell verification commands took 0.06768, 0.08323, 2.04701, 0.07700 and 0.09083 seconds for rules, segments, independent checks, reconciliation and packaging respectively. The PowerShell JSON matched and the package check reproduced the four evidence outputs.
- The submitted UTC intervals reconciled at 100 ns precision. Three passes took 112.786 s. Setup through close took 129.932613 s. Through output verification took 260.4456982 s. The independent replay is a separate measurement. The owner workflow and model-only time are unavailable.
- The [trial adapter](../benchmark/trial.py) checked all linked evidence, covered 57 B keys and evaluated 71 ledger decisions. Independent Python counts agreed with all A/B/C detection matrices. Tests check known negatives, abstentions, missed targets, duplicate or omitted decisions, digest drift and recovery of the original M5 data. The original canonical JSON digest is `2ceb234c2fea0df92107f667e23f603dd4015c0aac6caf8e353274185f8655e6`.
- `python -m pytest -q tests/test_trial.py tests/test_benchmark.py --tb=short` passed 13 tests in 5.82 s. Full `python -m pytest -q --tb=short --durations=6` passed all 60 tests in 126.82 s. The [comparison](figures/discovery.svg) was inspected in offline Chrome. All 15 rows and three labels per row fit. Only the two changed categories were highlighted.

- Final verification rechecked the external seal and found no changes. All five generated files reproduced byte for byte. Original M5 evidence matched commit `cefbf6e` after removing the C extension. Verified 26 Markdown files and 237 local links. Retail code, policies, five JSON releases, reports, original archive, workbook and Parquet identities were unchanged.

## 2026-12-16 | M6 intake only

- Python urllib could not validate the NYC endpoint certificate on this machine. PowerShell 7.7 with normal Windows HTTPS validation succeeded. No certificate bypass was used.
- [Official API receipt](../cases/nyc311/snapshot.json) covers 22:58:09–22:59:21 UTC. Before and after counts were both 348,241. The publisher update timestamp remained unchanged. Nine ordered raw pages totaled 130,734,254 bytes. The field allowlist, creation month, order, response lengths and checksum controls passed.
- Python and PowerShell independently produced ordered SHA-256 `47cd9baed5e3cbe31b8414ab806f91913dcf789f41baace614e39e54b9b55e0a`. Raw files and the local receipt are ignored by Git.
- `python -m pytest -q tests/test_nyc311.py --tb=short` passed four tests in 0.17 s. Synthetic input exercised lineage, source strings and empty versus omitted properties, scope and projection rejection, digest mismatch and pin enforcement. No live request records were used in adapter tests. No profiling, investigation, cleaning or analytical commands were run.

## 2026-12-16 | D027 NYC 311 diagnostics

- Offline source verification matched the D025 digest, nine pages, 348,241 records and 130,734,254 bytes. Final python -m pytest -q tests/test_nyc311.py tests/test_nyc311_screen.py passed 5 tests in 0.15 s including inclusive windows, nulls, invalid, reversed and future dates and ties.
- python -m cases.nyc311.screen reproduced [the results](NYC311_FINDINGS.md) after config update. Final machine timing 4.01 s through SQL including verification and 4.46 s remaining validation before summary printing. Prior full run 5.77 and 5.81 s. Incremental runs used 5.41+2.85, 5.13+5.88 and 5.36+5.51 seconds through the initial replay only. No human time inferred.
- Raw Python and DuckDB matched source position sets, field missing counts, date parse failures, all group count vectors, rank order, calendar coverage and duration quartiles. Independent SQL peak-day comparison matched Python. Matched cell totals agreed exactly and standardized rates within 1e-10. No source accuracy claim. Only NYC tests run.
- SHA-256 screen.py C2CD6CEB62ACA9D4C02CF824F3C3F598A42240F15348D79B3F35E14E47E20C80 and test_nyc311_screen.py 2FD352CF7D2F3E346AC420076F1FA2FE3FD1ED3E642ED49B24D21762E6A43615.

## 2026-12-16 | D028 final verification

- `python -m cases.nyc311.publish` took 14.06 s including interpreter startup, independent replay and rehash. Nine original page hashes and ordered SHA-256 matched [the pin](../cases/nyc311/snapshot.json). Retail ZIP, workbook and Parquet also matched via verify_inputs.
- Rechecked actual receipt parameters, ordered offsets 0 through 320,000 by 40,000, page sizes eight times 40,000 plus 28,241, both counts 348,241, unchanged update stamp, 348,241 unique keys and equal position sets. Only creation month filtered the individual rows. A direct ungrouped Python count and independent SQL returned 10,000 HPD unsanitary requests. No API group or page cap explains that value. No claim about omissions upstream.
- 51,784 flags equal 49,046 late plus 2,639 absent plus 99 invalid, all reversed. Leader 7,076 equals 7,048 late plus 28 absent. Exactly 168 hours is within. SQL and Python rates matched within 1e-10 at both minimum supports. Pooled 24-cell phone 59.23% vs online 57.05%, 17-cell sensitivity 60.50% vs 58.46%. Descriptive only.
- `python -m pytest -q --tb=short --durations=5` passed 66 tests in 121.58 s. Offline Chrome inspected both reports at 1,200 px and checked 375 px widths without page overflow. Executive SHA-256 971d90e7d31b57fc61de844d2f42b65ba1708c728670c69985ce1b9107d159f4 and technical f22e36932916ea0ad011766c45b795ee727885cd20351d9a6084147c4ce0b182.

## 2026-12-16 | M7 unified execution

PowerShell Stopwatch elapsed seconds for the checked-in configurations, including interpreter startup and local I/O. Both runs started with existing inputs. Start and resume exclude human review, status and report lookup. Some work overlapped other processes. These are individual machine observations.

| Case | Start to pause | Status | Authorized resume | Start + resume | Locate reports |
| --- | ---: | ---: | ---: | ---: | ---: |
| Retail | 14.45 | 0.56 | 19.47 | 33.92 | 0.56 |
| NYC 311 | 5.65 | 0.54 | 22.67 | 28.32 | 1.97 |

- Ran `python -m cases` with [the documented commands](EXECUTION.md). Both stopped at 4/10, then completed 10/10 with D021 and D028 respectively. No errors in completed run states. Rechecked approval references, source hashes and artifact inventories at completion. Existing retail and NYC evidence remained in place.
- Compared earlier development runs with final v1 outputs. Both profile, quality and analysis JSON sets and all five run HTML files were byte-identical across those runs. Each rendered report reconciled to its checked-in counterpart before local link rebasing. All 27 local report links resolved. No guarantee that DuckDB file bytes, timestamps or timings repeat.
- `python -m pytest -q --tb=short --durations=9` passed **86 tests in 181.80 s** with no skips. Real CLI tests took 32.61 s retail and 27.33 s NYC including source checks, gate exercises, completed resume and tampering checks. Fixtures exercised invalid contracts, wrong references, changed sources, redacted failure history, recovery without repeating the profile, artifact drift and withholding. Both cases rechecked original inputs.
- A temporary copy of engine, cases and configs without data or reports passed list, both validate and both request commands with the existing interpreter and created no output tree. No remote publish, model invocation or productivity estimate.

## 2026-12-17 | M8 partial security audit

At 17f5bb1, the initial local inventory covered 115 tracked paths, 13 commits, 239 reachable and 46 unreachable blobs and 11,172 ignored paths. Pattern screening and metadata checks found a personal email address in all 13 author and all 13 committer fields. The configured author for a new commit would repeat it. No remote was configured. No address is reproduced here.

Stopped under the owner’s sensitive-information rule. Initial checks are incomplete and do not clear the repository or reports for publication. The 86-test result above belongs to M7. No M8 regression suite, clean installation or quick-start validation was performed.

## 2026-12-17 | M8 publication copy verification

### Privacy and history

- D031 authorizes a separate publication copy. The owner supplied a GitHub [no-reply address](https://docs.github.com/en/account-and-profile/reference/email-addresses-reference) matching the authenticated account ID and login. Only reachable trees and blobs were transferred from the development branch. Rebuilt 13 commits with both email fields replaced. Compared each message byte for byte, names, times, offsets, parent order and tree IDs. Verified the [history map](HISTORY.md), original archive integrity and five frozen benchmark input digests. The publication repository has no remote.
- The development repository stayed in place with its pending five documentation changes. Baseline checks covered 115 tracked working files, 16 local data files and four Git control files. All 135 digests matched after verification. No source copy was staged. The ignored development inventory includes environments, caches, data, outputs and artifacts. The certificate bundle in the environment contained no private key.
- Screened Git objects and publication files for the former email, token formats, private keys, embedded authentication, machine paths, direct identifiers, precise locations and prohibited file types. Checked the full current history and worktree, Git integrity and 13 ignore probes. No original email, exposed credential, raw dataset, personal customer reference, precise address, coordinates from case records or database identified in the publication material. The owner's name remains as authorized attribution. Pattern checks and review cannot guarantee detection of every possible secret.
- Reviewed matches. Retail customer fields in the missingness evidence are aggregate counts. NYC key and address examples are synthetic rejection tests. The authorization match is a benchmark label. The dashboard script matched the installed Plotly bundle, including an upstream MIT author contact. Retained the original public attribution. Reviewed four PNGs and their metadata chunks, three SVGs and the report links. Verified [source and distribution terms](RELEASE.md) against UCI, Creative Commons and NYC sources. No project code license selected.

### Reproduction

The verification workspace was separate from the publication copy. All executable files, dependencies, tests, configurations, report files and analytical evidence matched the publication working files. The final editorial changes affect Markdown only.

| Check | Observed result |
| --- | --- |
| Clean setup | Python 3.12.16 on Windows, new venv, pinned requirements installed, pip check passed |
| Data-free quick start | List and both config validations passed. Request reported 3/3 used. Synthetic A/B and safety run succeeded in 3.18 s. Benchmark and trial tests passed 13/13 in 4.85 s |
| Without snapshots | 77 passed, nine integration tests skipped in 6.10 s |
| Retail | Rebuilt Parquet from preserved UCI input in 33.41 s. Exact digest matched. CLI start 13.26 s, resume 20.20 s. Separate legacy catalog preview 9.15 s and build 9.91 s matched reviewed preparation |
| NYC | Used original JSON pages and receipt. CLI start 5.15 s, resume 15.73 s. No fresh retrieval or new investigation |
| Both workflows | Start, status, request, approved resume and report lookup succeeded. Both paused at 4/10 and completed 10/10. All five HTML results matched after relative citation rebasing |
| Full regression | `python -m pytest -q --tb=short --durations=6` passed **86 tests in 172.79 s** with no skips. Includes failure recovery, approval boundaries, source preservation and tamper rejection |
| Offline browser | Headless Chrome at 1,360 and 375 px. Five HTML pages at each width, all three dashboard tabs exercised, no page overflow, script errors or external requests |
| Documentation | 331 local Markdown links including anchors, table widths, code fences and 27 relative HTML links checked. External source checks were selective |

Reconciled the README with the source manifests, case aggregates and category scores. 1,067,371 + 348,241 = 1,415,612 original records. Ten method dimensions. Two of fifteen detection F1 scores increased from B to C. One shift and two duration targets were missed. Zero engine changes in the M6 diff. Times measure local machine work only.

Fresh network acquisition, remote GitHub rendering and publication were not tested. No time savings, independent human validation, comprehensive legal review, production readiness or guarantee of recovering the original live snapshot is implied.

## 2026-12-17 | D032 local publication checks

The authenticated connector profile matched the requested GitHub login and the numeric ID of the approved no-reply address. Verified both local Git identities, all 14 pre-release commits, 316 reachable objects, Git integrity and 13 ignore probes. All 338 local Markdown references and 27 HTML links resolved. The original code license uses the standard MIT grant with the publishing account as the copyright holder. Existing third-party notices, runtime, analytical evidence and reports were unchanged. The prior 86-test result belongs to M8. No new analytical tests were needed for this documentation and licensing update.

The connector did not expose a repository at the requested name and cannot create repositories or releases. No authenticated GitHub CLI or Git Credential Manager account was available. Public rendering, commit attribution on GitHub, remote privacy checks and release verification remain pending authentication.

## 2026-12-17 | D032 public repository checks

- The initial public main at `290d7eb` matched all 15 sanitized commits. GitHub associated author and committer with the approved account for each. The sole branch was main. GitHub reported public visibility, MIT, the approved description and all 12 topics.
- Before pushing, Git integrity and ignore checks passed. All 338 local Markdown targets and 27 local report links resolved. The anonymous main archive matched all 118 tracked files byte for byte. The approved no-reply address is the only commit address. The unchanged dashboard retains third-party attribution as documented in M8.
- GitHub returned HTTP 200 without sign-in. The rendered README exposed 42 repository file links with 32 distinct targets. All three embedded image downloads matched their Git blobs. A signed-out Chrome check initially encountered a replaced page element. After GitHub completed rendering, all three images decoded, the quick-start anchor resolved and the architecture diagram rendered with 15 nodes.
- Publication affects licensing and documentation only. The original 86-test result and frozen benchmark remain unchanged.

## 2026-12-17 | D033 public documentation

Checked the revised README against the published version. All prior numerical values and link destinations remain present. The additional 98.70% figure matches F05 in the retail findings. The quick start is unchanged. The earlier decision and contribution records remain intact. Local checks covered the Markdown and HTML links, heading anchors, table widths and code fences. No analytical code, report, benchmark, fixture or configuration changed. The 86-test result remains the original M8 run.
