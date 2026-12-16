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

These commands work without source data. Validation checks the configuration against the registry. Intake checks the actual data. A request prints Markdown. Starting a run also saves it under `handoff/request.md`. A person may supply it to a fresh Codex session with access to this checkout. It directs that session to read permanent instructions, methodology, decision scope and aggregate files. Both budgets are spent. Only authorized verification is allowed. Generating text never starts an investigation, contacts a model or grants consent.

## Local inputs for full replay

- **[Retail](../configs/retail.json)** requires the pinned ZIP and Excel workbook under `data/raw` and matching `retail.parquet` and `retail.json` in `data/derived`. Restore the preserved copy or, on a fresh machine with no local derivatives, run `& $py -m cases.source` once for acquisition and ingestion. See [source details](DATA_DICTIONARY.md). A different Parquet digest stops the frozen replay even if workbook bytes match. Do not refresh evidence to force a match.
- **[NYC 311](../configs/nyc311.json)** requires the nine original JSON pages and receipt under `data/nyc311/2025-01`. Restore the preserved snapshot using [intake and recovery](NYC311_INTAKE.md). The City's live data can change. A new download may be unable to reproduce the pinned bytes. Stop on mismatch and retain the current version.
- Inputs, run catalogs and checkpoints stay out of Git. The CLI operates offline on these local sources. It never replaces original files, the existing retail catalog or checked-in releases.

## Run one case

Select a configuration. Start once in a new output directory. For an existing run, use status first.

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

For the NYC case use the same commands with its own review boundary.

```powershell
$cfg = 'configs/nyc311.json'
& $py -m cases start $cfg
& $py -m cases status $cfg
& $py -m cases request $cfg
# Pause here. Check D025, D027 and D028 before proceeding.
& $py -m cases resume $cfg --approval D028
& $py -m cases reports $cfg
```

The last command prints absolute paths after a successful audit. Open the files locally. The CLI checks references to existing recorded approvals. It does not authenticate a person or create a decision. D028 covers a recommendation for future review only. The M7 owner instruction authorized local validation of both cases. No external publication, new operational investigation or real-world action is authorized.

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

Run `& $py -m pytest -q --tb=short --durations=9` for regression tests. Snapshot tests require local inputs, and some legacy checks need the original retail catalog. See [actual test results](TEST_RESULTS.md) for what ran on the development machine.
