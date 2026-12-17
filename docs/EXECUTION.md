# Unified local execution

Run `python -m cases` from the repository root in the pinned Python 3.12 environment. The interface replays two supervised decisions. For a five-minute review without data, open the [portfolio guide](../README.md) and local HTML reports. No service, API key or remote repository is needed.

## Setup and inspection

PowerShell on Windows, from a trusted checkout. If the environment already exists, use its interpreter.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$py = '.\.venv\Scripts\python.exe'
& $py -m cases list
& $py -m cases validate configs/retail.json
& $py -m cases validate configs/nyc311.json
& $py -m cases request configs/nyc311.json
```

These commands work without source data. Validation checks the configuration against the registry. Intake checks the actual data.

## Codex-assisted investigation

```powershell
& $py -m cases request configs/nyc311.json
```

The command prints a handoff. A run saves it under `handoff/request.md`. A person can give the text to a fresh Codex session with access to this checkout. It directs the reviewer to the permanent instructions, [quality method](QUALITY_METHOD.md), [business method](BUSINESS_METHOD.md) and case plan. Share only aggregate evidence. No model is called and no new consent is recorded. Both cases have exhausted their three investigation passes. Only authorized verification remains in scope.

## Retail reproduction

Start from the setup above. For an existing run, use status first. On a fresh machine, acquire the [UCI source](DATA_DICTIONARY.md) and create local Parquet once. If you have the preserved ZIP, workbook and matching derivatives, skip acquisition. The source command rebuilds derivatives. A different digest blocks replay even if workbook bytes match. Do not refresh pins to bypass a mismatch.

```powershell
# Fresh installation only
& $py -m cases.source
```

Retail uses the [registered configuration](../configs/retail.json), a pinned ZIP and workbook in `data/raw`, and `retail.parquet` and `retail.json` in `data/derived`. The CLI previews and reconciles the approved policy before building isolated views.

```powershell
$cfg = 'configs/retail.json'
& $py -m cases start $cfg
& $py -m cases status $cfg
& $py -m cases request $cfg
```

At 4/10 review the profile, quality summary, handoff and [owner decisions](DECISION_LOG.md). Stop if the scope has changed. Only an authorized replay may cite its recorded decision. For the original retail mandate the owner accepted D016 preparation, D019 provisional priorities and D021 reporting.

```powershell
& $py -m cases resume $cfg --approval D021
& $py -m cases reports $cfg
```

## NYC 311 reproduction

Use the [NYC configuration](../configs/nyc311.json). Restore the nine unchanged JSON pages and receipt under `data/nyc311/2025-01`. If they are unavailable and acquisition is authorized, follow the [PowerShell 7.5+ acquisition and staging steps](NYC311_INTAKE.md#recovery-on-a-different-workstation). The live feed may never return the identical snapshot again. A changed capture requires a new owner decision. Never replace the reviewed hashes.

This case uses temporary views over original requests. No retail cleaning rules apply.

```powershell
$cfg = 'configs/nyc311.json'
& $py -m cases start $cfg
& $py -m cases status $cfg
& $py -m cases request $cfg
# Pause here. Check D025, D027 and D028 before proceeding.
& $py -m cases resume $cfg --approval D028
& $py -m cases reports $cfg
```

The last command prints absolute paths after a successful audit. Open the files locally. The CLI checks references to existing recorded approvals. It does not authenticate a person or create a decision. D028 covers a recommendation for future review only. The M7 owner instruction authorized local validation of both cases. [D032](DECISION_LOG.md) authorizes publication of the sanitized repository only. Local inputs and run outputs remain private. No new operational investigation or real-world action is authorized.

## Execution contract

| JSON field | Behavior |
| --- | --- |
| case | Exact [registry](../cases/__main__.py) name, retail or nyc311 |
| dataset | Registered ID `uci-502` or `erm2-nwe9`, or corresponding canonical path `data/raw/online_retail_II.xlsx` or `data/nyc311/2025-01`. Both forms resolve to the same pinned source and related files |
| objective, period, rules | Reviewed objective, inclusive start, exclusive end and known rules. The adapters implement these exact boundaries. Arbitrary SQL and changed analytical mandates are rejected |
| iteration_budget | Integer 3 for each historical investigation. The registry tracks consumption separately. No reset on resume or fresh output |
| approval_required, decisions | Boolean true and ordered owner references. Removing a decision, substituting the other case or disabling approval fails |
| output | One direct child of outputs, 1–63 lowercase letters, digits, underscores or hyphens starting with an alphanumeric. Use a fresh name in a copy of the JSON to repeat a run |

An unknown case requires a reviewed adapter, source and scope, thresholds, validation strategy, disclosure rules and report reference. Register those outside the engine. A new JSON file alone cannot invent the business logic.

## What runs

| Stage | Retail | NYC 311 |
| --- | --- | --- |
| Intake | Verify original archive, workbook, manifest and Parquet identities | Verify extraction parameters, page inventory, counts and hashes |
| Profile | Tagged fields, lineage, repeats and retail screens | Tagged fields, identity and repeat checks |
| Quality | Recompute overlap and extended checks, match reviewed evidence | Recheck parse failures, date order, status consistency and calendar |
| Handoff | Generate a local aggregate-only request | Same, with the frozen NYC plan |
| Approval | Require recorded D021 and prerequisite decisions | Require D028 and prerequisite decisions |
| Preparation | Preview approved D016 in memory, compare with reviewed evidence, build isolated DuckDB views and reconcile with preview | Record read-only mode. Temporary views over unchanged JSON only |
| Analysis | Calculate D007 and rankings, with independent Decimal and set checks | Replay D027 SQL with independent raw Python counts, ranks and pooled rates |
| Validation | Match M3 results and reconcile M4 release inputs | Match prior counts, support and standardized rates |
| Reports | Render dashboard and two reports, compare with the existing release | Render two reports and compare with M6 |
| Audit | Recheck source, environment, approvals and artifacts. Record hashes | Same |

The independent checks run inside the original analytical functions before their results are saved. The next stage checks release agreement. Some underlying functions recheck earlier invariants by design. Only retail evidence links are rebased after HTML reconciliation so local citations still resolve. CRLF and LF are treated alike for text comparisons.

## Checkpoints and failures

`state.json` contains the exact config, environment, stage sequence, UTC timestamps, seconds, artifact hashes, pending decision and error history. Each stage has a result JSON. The audit references prior artifacts. The state records the audit hash. Treat the whole output tree as private.

- A pause is a successful command with a pending decision. Resume without a reference stays paused there. A wrong reference or invalid input exits with code 2. A completed resume checks integrity and leaves stage results intact.
- A failed stage records its name and exception type without raw exception text. Fix the verified cause, then use `resume` without repeating an already recorded approval. Earlier checkpoints are checked before reuse. Stop after two failures on one problem and request human guidance.
- Changed configuration, environment, evidence or missing artifacts can block reuse. Preserve the failed run. After review use a fresh output name. Never edit a checkpoint to bypass verification. A hard interruption may leave a writer lock or an unrecorded stage. Confirm the writer stopped and preserve that directory for review.
- The lock, local digests and decision log assume a trusted single-user checkout. They provide no authenticated approvals, immutable ledger or defense against a malicious local editor. Schema errors before startup and damaged checkpoints are reported on the terminal without rewriting state.

## Automated tests

```powershell
& $py -m pytest -q --tb=short --durations=9
```

With no local source data, nine integration tests skip. For all 86 tests, both exact snapshots and the original retail catalog contract are required. The CLI uses a separate run-local catalog. To create the legacy test catalog in a disposable verification copy with the retail inputs, follow the existing D016 policy. Only run this for an authorized replay.

```powershell
& $py -m cases.curate --dry-run
# Compare the preview with docs/preparation.json and stop on any difference.
& $py -m cases.curate
& $py -m pytest -q --tb=short --durations=9
```

The second command regenerates `docs/preparation.json` and a private DuckDB catalog. Verify the result against the preview and do not commit regenerated data. [Actual test results](TEST_RESULTS.md) separate synthetic checks from full local runs.

## Reproducing report files

The CLI writes to ignored run directories and checks against all committed pages. For a renderer-only retail check in a disposable copy, `& $py -m cases.publish` reads aggregate evidence without the workbook. The NYC equivalent `& $py -m cases.nyc311.publish` verifies the raw snapshot and independently replays the calculations first. Both standalone commands overwrite their respective HTML files. Keep originals and run outputs local.

## Historical benchmark

`& $py -m benchmark.evaluate` recreates A and B from synthetic fixtures. Use [the frozen evaluation protocol](EVALUATION_METHOD.md) and [trial audit](TRIAL_EVALUATION.md) for interpretation. The assisted arm uses archived decisions. No original participant workspace or new model run is needed for the synthetic tests. The [commit map](HISTORY.md) explains the retained freeze ID.
