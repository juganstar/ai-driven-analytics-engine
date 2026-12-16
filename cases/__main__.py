"""Run a registered case from the project root."""
import argparse
from pathlib import Path
import sys

from engine.workflow import (Case, Blocked, STAGES, check, execute, load, preflight,
                             read, request, validate)
from . import retail_workflow
from .nyc311 import workflow as nyc_workflow

CASES = {
    "retail": Case("retail", "uci-502", "data/raw/online_retail_II.xlsx",
                   "Prioritize five Q3 cancellation activity reviews without inferring loss.",
                   ("2011-07-01", "2011-10-01"),
                   ("D007 all eligible marked lines in GBP", "D016 reversible views",
                    "D019 provisional five-code ranking"),
                   ("D006", "D007", "D016", "D018", "D019", "D021"), 3, 3, "docs/ANALYSIS_PLAN.md",
                   retail_workflow, Path("reports")),
    "nyc311": Case("nyc311", "erm2-nwe9", "data/nyc311/2025-01",
                   "Identify service request handling bottlenecks and recommend improvements",
                   ("2025-01-01", "2025-02-01"),
                   ("All January creations in NYC wall time", "D027 inclusive 168-hour screen",
                    "D028 future review only, no intervention"),
                   ("D025", "D027", "D028"), 3, 3, "docs/NYC311_PLAN.md",
                   nyc_workflow, Path("reports/nyc311")),
}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List supported cases")
    for cmd in ("validate", "start", "status", "request", "resume", "reports"):
        sub = commands.add_parser(cmd)
        sub.add_argument("config", type=Path, help="Local execution JSON")
        if cmd == "resume":
            sub.add_argument("--approval", help="Existing project owner decision for replay only")
    args = parser.parse_args(argv)
    if args.command == "list":
        for name, case in CASES.items():
            print(f"{name}  configs/{name}.json  {case.objective}")
        return 0
    try:
        cfg = read(args.config)
        case = validate(cfg, CASES)
        root = Path(cfg["output"])
        if args.command == "validate":
            print(f"Valid {case.name} contract. Intake will verify the local snapshot.")
            return 0
        if args.command == "request":
            print(request(cfg, case))
            return 0
        if args.command in ("start", "resume"):
            state = execute(cfg, case, args.command == "resume", getattr(args, "approval", None))
        else:
            state = load(root, cfg)
        steps = state["completed"]
        if args.command == "reports":
            check(len(steps) == len(STAGES), "Reports withheld until audited")
            preflight(case, state, root)
            for path in sorted((root / "reports").glob("*.html")):
                print(path.resolve())
            return 0
        print(f"{case.name}  {len(steps)}/{len(STAGES)}  {root / 'state.json'}")
        for step in steps:
            print(f"  {step['stage']:<14} {step['seconds']:8.4f}s  " + ", ".join(step["artifacts"]))
        for error in state["errors"]:
            print("Recorded error", error["time"], error["stage"], error["kind"])
        if state["pending"]:
            print("Awaiting recorded owner decision", state["pending"], "for local replay only")
        elif len(steps) < len(STAGES):
            print("Next stage", STAGES[len(steps)])
        return 0
    except Blocked as error:
        print(error, file=sys.stderr)
    except (OSError, KeyError, TypeError, ValueError) as error:
        print("Check configuration, paths and state.", type(error).__name__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
