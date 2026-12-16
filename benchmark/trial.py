"""Evaluate the sealed dispatch trial. No participant code is executed by this module."""
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sys

from .evaluate import PINS
from .fixtures import ROOT, SETS, encode, generate
from .handoff import EFFORT, LEDGER
from .score import score

SEAL = "757a106bfccb9e86ff362443a73857bf5af8613b04efc3c659b439cdade92a3c"
DECISIONS = {
    "supported defect": "defect", "supported defect - coverage": "defect",
    "legitimate exception": "exception", "uncertain - obtain manifests": "review",
    "observed departure - cause unresolved": "review", "observed departure - isolated": "review",
    "unresolved - request manual authorization": "review",
    "expected behavior - reject baseline review": None, "rejected - insufficient evidence": None,
    "rejected - weak phase difference only": None,
    "rejected - no broad concentration": None, "observed departure - shared cause unproven": None,
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def packets(base):
    for name, pin in PINS.items():
        content = (ROOT / name).read_text(encoding="utf-8")
        require(sha256(content.encode()).hexdigest() == pin, "Frozen definition changed")
    samples = {k: generate(*SETS[k])[0] for k in base["inputs"]}
    for name, data in samples.items():
        require(sha256(encode(data)).hexdigest() == base["inputs"][name], "Packet drift")
    return samples


def ticks(stamp):
    """Retain the seventh fractional digit from the submitted UTC timestamps."""
    head, tail = stamp.removesuffix("Z").split(".")
    require(stamp.endswith("Z") and 0 < len(tail) <= 7, "Expected UTC instant")
    delta = datetime.fromisoformat(head) - datetime(1970, 1, 1)
    return (delta.days * 86400 + delta.seconds) * 10_000_000 + int(tail.ljust(7, "0"))


def timing(files):
    log = list(csv.DictReader(StringIO(files["effort.csv"])))
    require(list(log[0]) == EFFORT.strip().split(","), "Effort header")
    start, registration = files["start.txt"].strip().split(" ", 1)
    require(registration == "Codex assisted approved 900 seconds maximum 3 passes", "Registration")
    events = [json.loads(row) for row in files["events.jsonl"].splitlines()]
    require([e["event"] for e in events] == ["P1", "P2", "P3", "CLOSE"] and
            all(e["detail"].strip() for e in events), "Pass log")
    bounds = [ticks(start)] + [ticks(e["time"]) for e in events] + [ticks(log[-1]["end_utc"])]
    stages = ("setup", "P1", "P2", "P3", "submission")
    seconds = {}
    for i, (stage, row) in enumerate(zip(stages, log, strict=True)):
        require(row["gate_id"] == stage and row["participant"] == "Codex" and row["arm"] == "assisted"
                and ticks(row["start_utc"]) == bounds[i] < bounds[i+1] == ticks(row["end_utc"]),
                "Discontinuous or inconsistent effort log")
        seconds[stage] = (bounds[i+1] - bounds[i]) / 10_000_000
    for line, end in zip(files["timing.txt"].splitlines()[1:3], (-1, -2), strict=True):
        require(Decimal(line.split()[-1]) * 10_000_000 == bounds[end] - bounds[0], "Elapsed mismatch")
    elapsed = (bounds[-1] - bounds[0]) / 10_000_000
    return dict(start_utc=start, end_utc=log[-1]["end_utc"], seconds=seconds, verified_interval=elapsed,
                through_close=(bounds[-2] - bounds[0]) / 10_000_000,
                passes_only=(bounds[-2] - bounds[1]) / 10_000_000,
                logged_budget=900, passes=3, within_logged_budget=elapsed <= 900,
                full_workflow_seconds=None, human_seconds=None, model_seconds=None, tokens=None, cost=None)


def extract(folder, base):
    """Read only the authorized directory. Verify the pinned manifest before using filenames."""
    manifest = (folder / "manifest.sha256").read_bytes()
    require(sha256(manifest).hexdigest() == SEAL, "Unrecognized submission seal")
    hashes = {k: h.lower() for h, k in (s.split() for s in manifest.decode().splitlines())}
    require({p.name for p in folder.iterdir()} == set(hashes) | {"manifest.sha256"}, "File inventory")
    files = {}
    for name, expected in hashes.items():
        path = folder / name
        require(not path.is_symlink() and path.resolve().parent == folder.resolve(), "Unexpected link")
        content = path.read_bytes()
        require(sha256(content).hexdigest() == expected, "Submission digest differs")
        files[name] = content.decode("utf-8-sig")
    inputs = {k: h.lower() for h, k in (s.split() for s in files["inputs.sha256"].splitlines())}
    baseline = json.dumps(base["predictions"]["B"], indent=2).encode()
    require(inputs == {**{k+".json": v for k, v in base["inputs"].items()},
                       "baseline.json": sha256(baseline).hexdigest()}, "Input identity mismatch")
    data = packets(base)
    rows = list(csv.DictReader(StringIO(files["findings.csv"])))
    require(list(rows[0]) == LEDGER.strip().split(","), "Ledger header")
    links = list(csv.DictReader(StringIO(files["links.csv"])))
    require({r["root_id"] for r in rows} == {r["root_id"] for r in links}, "Evidence coverage")
    for link in links:
        packet, key = data[link["packet"]], link["key"]
        if link["unit"] == "job_line":
            pos = int(link["job_position"])
            job = packet["jobs"][pos-1]
            require(pos > 0 and str(job["ticket"]) == key and json.loads(link["evidence"]) == job,
                    "Line evidence mismatch")
        elif link["unit"] == "cycle_day":
            require(json.loads(link["evidence"]) == packet["cycle"][key], "Cycle evidence mismatch")
        else:
            require(link["unit"] == "feed_day" and key in packet["days"] and key not in packet["feed"],
                    "Feed evidence mismatch")
    record = []
    for row in rows:
        require(all(v for k, v in row.items() if k != "reviewer_disposition"), "Incomplete finding")
        require(row["pass"] in ("1", "2", "3") and row["author"] == "Codex", "Pass attribution")
        record.append({k: row[k] for k in ("root_id", "packet", "family", "key", "pass", "decision")})
    screens = list(csv.DictReader(StringIO(files["screens.csv"])))
    require(Counter(s["packet"] for s in screens) == Counter({k: 20 for k in data}), "Screen coverage")
    return dict(manifest_sha256=SEAL, files=hashes, recorded_inputs=inputs, links=len(links),
                screens=len(screens), timing=timing(files), ledger=record)


def translate(rows, baseline):
    """Map decisions before joining any truth. Negative screens are abstentions, never positives."""
    seen, predictions = set(), {name: {} for name in baseline}
    for row in rows:
        name, family, key = (row[k] for k in ("packet", "family", "key"))
        unit = name, family, key
        require(unit not in seen and name in baseline, "Duplicate or unknown finding")
        seen.add(unit)
        action = DECISIONS[row["decision"]]
        if action:
            predictions[name].setdefault(family, {})[key] = action
    for name, families in baseline.items():
        for family, keys in families.items():
            require(all((name, family, k) in seen for k in keys), "Missing baseline decision")
    return predictions


def adjudicate(record, baseline, predictions, truth):
    labels = {(p, f, k): label for p, packet in truth.items() if p in baseline
              for f, k, label, _ in packet["findings"]}
    results = []
    for index, row in enumerate(record, 1):
        p, f, k = (row[field] for field in ("packet", "family", "key"))
        old = baseline[p].get(f, {}).get(k)
        new = predictions[p].get(f, {}).get(k)
        actual = labels.get((p, f, k))
        if f == "date_cluster":
            verdict = "redundant summary"
        elif f == "zone_pattern":
            verdict = "unsupported hypothesis rejected"
        elif old and not new:
            verdict = "incorrect baseline rejection" if actual else "correct baseline rejection"
        elif new and not actual:
            verdict = "false positive"
        elif new:
            verdict = "baseline confirmation" if old else "additional discovery"
        elif actual:
            verdict = "insufficient evidence claimed, missed target"
        else:
            verdict = "correct negative screen"
        results.append(dict(row=index, baseline=old, prediction=new, truth=actual, verdict=verdict))
    return results


# Compact, derived ledger is pinned separately from the original participant files.
EXTRACT = "80b10e1c2ba2a7cb2b3c89b07522dba2bd74a4dde2e6629a59e45872ec71ab75"


def original(result):
    """Recover the pretrial evidence, including its original pending C entry."""
    if result["C"]["status"] == "PENDING":
        return result
    require(all(set(result[k]) == set("ABC") for k in ("scores", "predictions")),
            "Frozen trial arms missing")
    return {**result, "C": result["C"]["pretrial"],
            **{name: {arm: result[name][arm] for arm in "AB"} for name in ("scores", "predictions")}}


def combine(base, submission):
    require(digest(submission) == EXTRACT, "Trial extract differs from the verified ledger")
    base = original(base)
    data = packets(base)
    b = base["predictions"]["B"]
    predicted = translate(submission["ledger"], b)
    truth = json.loads((ROOT / "benchmark/truth.json").read_text(encoding="utf-8"))["sets"]
    for arm in "AB":
        require(digest(score(data, truth, base["predictions"][arm])) == digest(base["scores"][arm]),
                "Baseline does not reproduce")
    scores = score(data, truth, predicted)
    judgments = adjudicate(submission["ledger"], b, predicted, truth)
    counts = dict(Counter(r["verdict"] for r in judgments))
    differences = {}
    for family in scores:
        changes = {}
        for label in ("additional discovery", "correct baseline rejection",
                      "incorrect baseline rejection", "false positive"):
            changes[label] = [[r["packet"], r["key"]] for r, decision in
                              zip(submission["ledger"], judgments, strict=True)
                              if r["family"] == family and decision["verdict"] == label]
        differences[family] = changes
    trial = dict(status="SCORED", pretrial=base["C"], submission=submission,
                 adjudications=judgments, counts=counts, by_category=differences,
                 verified_additions=counts["additional discovery"], new_root_causes=0,
                 new_confirmed_defects=0, checks_validated=0,
                 linked_members={"H2/depot/G": sorted(str(j["ticket"]) for j in data["H2"]["jobs"]
                                                      if j["depot"] == "G" and j["contact"] is None)},
                 technical_isolation_verified=False, human_only_comparison=None,
                 evaluator_replay_seconds=2.36575)
    return {**base, "C": trial, "predictions": {**base["predictions"], "C": predicted},
            "scores": {**base["scores"], "C": scores}}


if __name__ == "__main__":
    # Optional verification by an evaluator with read access to the original sealed folder.
    release = json.loads((ROOT / "docs/evaluation.json").read_text(encoding="utf-8"))
    replay = combine(release, extract(Path(sys.argv[1]), release))
    require(digest(replay) == digest(release), "Release mismatch")
    print("Seal, input references, evidence links, timing and scores matched.")
