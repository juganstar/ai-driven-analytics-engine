"""Local, single-writer, checkpointed execution of registered case contracts."""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import platform
import re
from tempfile import TemporaryDirectory
from time import perf_counter

STAGES = ("intake", "profile", "quality", "handoff", "approval", "preparation",
          "analysis", "validation", "reports", "audit")


class Blocked(ValueError):
    """Messages are safe for the operator. Never log underlying source values."""


def check(ok, message):
    if not ok:
        raise Blocked(message)


def encode(value):
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False, default=str).encode() + b"\n"


def read(path):
    def unique(items):
        check(len(dict(items)) == len(items), "Duplicate JSON key")
        return dict(items)
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def digest(value):
    return sha256(encode(value)).hexdigest()


def hashes(folder):
    files = {}
    for path in folder.iterdir():
        check(path.is_file() and not path.is_symlink(), "Unexpected artifact")
        files[path.name] = sha256(path.read_bytes()).hexdigest()
    return files


@dataclass(frozen=True)
class Case:
    name: str
    source: str
    path: str
    objective: str
    period: tuple[str, str]
    rules: tuple[str, ...]
    approvals: tuple[str, ...]
    budget: int
    used: int
    plan: str
    adapter: object
    release: Path

    def config(self):
        return dict(case=self.name, dataset=self.source, objective=self.objective,
                    period=dict(start_inclusive=self.period[0], end_exclusive=self.period[1]),
                    rules=list(self.rules), approval_required=True, decisions=list(self.approvals),
                    iteration_budget=self.budget, output=f"outputs/{self.name}-v1")


def validate(cfg, registry):
    check(type(cfg) is dict and isinstance(cfg.get("case"), str) and cfg["case"] in registry,
          "Unknown case. Use list.")
    case = registry[cfg["case"]]
    check(0 <= case.used <= case.budget, "Invalid registry budget")
    expected = case.config()
    check(cfg.keys() == expected.keys(), "Missing or unknown configuration fields")
    check(cfg["dataset"] in (case.source, case.path), "Dataset differs from registered source or path")
    for key in expected.keys() - {"dataset", "output"}:
        check(encode(cfg[key]) == encode(expected[key]), f"Unapproved {key} for this case")
    out = cfg["output"]
    check(isinstance(out, str) and re.fullmatch(r"outputs/[a-z0-9][a-z0-9_-]{0,62}", out)
          and not Path(out).is_reserved(), "Choose outputs/<lowercase-run-name>")
    for p in (Path("outputs"), Path(out)):
        check(p.resolve() == p.absolute() and not p.is_symlink(), "Redirected output path")
    return case


def request(cfg, case):
    period = cfg["period"]
    remaining = cfg["iteration_budget"] - case.used
    limit = ("Budget exhausted. Verify existing aggregates only. Do not start another investigation."
             if not remaining else "Record a prediction and alternative before each authorized check.")
    return f"""# Interactive Codex handoff | {case.name}

Read AGENTS.md, PROJECT_STATE.md and TASKS.md in order. Check current authorization.
Use docs/QUALITY_METHOD.md, docs/BUSINESS_METHOD.md and {case.plan}.
Objective - {cfg['objective']}
Source - {cfg['dataset']} from {period['start_inclusive']} inclusive to {period['end_exclusive']} exclusive.
Rules - {', '.join(cfg['rules'])}. Decisions - {', '.join(cfg['decisions'])}.
Review {cfg['output']}/profile/result.json and {cfg['output']}/quality/result.json if available.
{case.used}/{cfg['iteration_budget']} iterations used. {limit}
Separate evidence, uncertainty and recommendations. Verify denominators independently.
Keep identifiers local. No edits to data, external sharing or operational action.
Record evidence and limitations for the owner. Stop for human review.
"""


def now():
    return datetime.now(timezone.utc).isoformat()


def environment(case):
    files = [Path("requirements.txt"), Path(case.plan), *Path("engine").glob("*.py"),
             Path("engine/report.css"), Path("engine/report.js"), *case.adapter.INPUTS]
    return {"python": platform.python_version(),
            "packages": {k: version(k) for k in ("duckdb", "pandas", "openpyxl", "plotly")},
            "files": {p.as_posix(): sha256(p.read_bytes()).hexdigest() for p in files}}


def save(root, state):
    path = root / "state.json"
    with TemporaryDirectory(dir=root) as temp:
        draft = Path(temp) / "state.json"
        draft.write_bytes(encode({"state": state, "sha256": digest(state)}))
        draft.replace(path)


def load(root, cfg):
    path = root / "state.json"
    check(path.is_file() and not path.is_symlink(), "Missing state. Start a new run.")
    record = read(path)
    state = record["state"]
    check(record["sha256"] == digest(state) and state["config"] == cfg,
          "Checkpoint or configuration changed. Review before starting a new run.")
    steps = state["completed"]
    check([s["stage"] for s in steps] == list(STAGES[:len(steps)]), "Invalid stage sequence")
    for step in steps:
        folder = root / step["stage"]
        check(folder.resolve() == folder.absolute() and folder.is_dir()
              and hashes(folder) == step["artifacts"], "Artifact drift. Withhold reports.")
        if step["stage"] == "approval":
            check(read(folder / "result.json")["decisions"] == cfg["decisions"], "Approval mismatch")
    return state


def approval(case, reference):
    check(reference == case.approvals[-1], "Supply the recorded owner decision for this replay")
    log = Path("docs/DECISION_LOG.md").read_text(encoding="utf-8")
    for decision in case.approvals:
        check(re.search(rf"\b{decision} APPROVED\b", log, re.I), "Owner decision missing")
    return {"decisions": list(case.approvals), "reference": reference,
            "scope": "Replay only. Owner decisions in docs/DECISION_LOG.md"}


def preflight(case, state, root):
    check(state["environment"] == environment(case), "Execution environment changed. Review first.")
    if state["completed"]:
        check(case.adapter.intake() == read(root / "intake/result.json"), "Source changed")
    if len(state["completed"]) > STAGES.index("approval"):
        recorded = read(root / "approval/result.json")
        check(approval(case, recorded["reference"]) == recorded, "Approval changed")


def reconcile(case, pages, target):
    check(set(pages) == {p.name for p in case.release.glob("*.html")}, "Report inventory differs")
    for name, html in pages.items():
        check(html.replace("\r\n", "\n") == (case.release / name).read_text(encoding="utf-8"),
              "Release discrepancy. Withhold reports.")
        # Run reports are always in outputs/<run>/reports, three levels below root.
        local = html.replace('href="../', 'href="../../../')
        (target / name).write_bytes(local.encode())


def perform(stage, case, cfg, root, target, state, reference):
    adapter = case.adapter
    if stage == "intake":
        return adapter.intake()
    if stage == "handoff":
        (target / "request.md").write_bytes(request(cfg, case).encode())
        return {"manual": True, "agent_invoked": False, "iterations_used": case.used}
    if stage == "approval":
        return approval(case, reference)
    if stage == "reports":
        pages = adapter.reports(root)
        reconcile(case, pages, target)
        return {"reconciled": sorted(pages)}
    if stage == "audit":
        preflight(case, load(root, cfg), root)
        return {"config_sha256": digest(cfg), "environment": state["environment"], "sources_verified": True,
                "artifacts": {s["stage"]: s["artifacts"] for s in state["completed"]}}
    return getattr(adapter, stage)(root, target)


def execute(cfg, case, resume=False, reference=None):
    validate(cfg, {case.name: case})
    root = Path(cfg["output"])
    if not resume:
        check(not root.exists(), "Run already exists. Use status or resume.")
        root.mkdir(parents=True)
    lock = root / ".running"
    check(root.is_dir() and not lock.exists(), "Missing run or active writer")
    lock.touch(exist_ok=False)
    try:
        if resume:
            state = load(root, cfg)
        else:
            state = dict(config=cfg, started=now(), completed=[], errors=[], pending=None,
                         environment=environment(case))
            save(root, state)
        remaining = STAGES[len(state["completed"]):]
        stage = "preflight"
        try:
            if resume:
                preflight(case, state, root)
            if not remaining:
                return state
            if reference is not None:
                check(remaining[0] == "approval", "No pending approval at this boundary")
            for stage in remaining:
                if stage == "approval" and reference is None:
                    state["pending"] = case.approvals[-1]
                    save(root, state)
                    return state
                started = perf_counter()
                check(not (root / stage).exists(), "Unrecorded output. Review before recovery.")
                with TemporaryDirectory(dir=root) as temp:
                    target = Path(temp) / stage
                    target.mkdir()
                    result = perform(stage, case, cfg, root, target, state, reference)
                    (target / "result.json").write_bytes(encode(result))
                    files = hashes(target)
                    target.rename(root / stage)
                state["completed"].append(dict(stage=stage, artifacts=files, finished=now(),
                                               seconds=round(perf_counter()-started, 4)))
                state["pending"] = None
                save(root, state)
            return state
        except Exception as error:
            state["errors"].append(dict(stage=stage, time=now(), kind=type(error).__name__))
            save(root, state)
            if isinstance(error, Blocked):
                raise
            raise Blocked(f"{stage} failed ({type(error).__name__}). Check local inputs and evidence.") from error
    finally:
        lock.unlink()
