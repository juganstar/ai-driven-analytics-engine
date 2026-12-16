"""Evaluator-only synthetic dispatch generator. No detector imports."""
import json
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "benchmark"
SETS = {"dev": (73, "mixed"), "H1": (281, "mixed"), "H2": (907, "subtle"),
        "H3": (413, "exceptions"), "H4": (619, "clean")}
UNITS = {"missing": "cell", "schema": "cell", "date": "cell", "range": "cell",
         "repeat": "group", "missing_pattern": "group", "status": "record",
         "dependency": "entity", "parent": "relationship", "balance": "record",
         "gap": "calendar day", "shift": "temporal pattern", "duration": "record",
         "label": "cell", "adjustment": "record"}


def encode(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def generate(seed, mode):
    rng = Random(seed)
    mixed = mode in ("mixed", "subtle")
    # Keys are synthetic tickets. A repeat has the same business fields and a new position.
    tickets = list(range(1001, 1241))
    rng.shuffle(tickets)
    sites = list("ABCDEFGH")
    start = date(2025, 1, 1) + timedelta(days=rng.randrange(200))
    days = [(start + timedelta(days=i)).isoformat() for i in range(30)]
    jobs = []
    for j, ticket in enumerate(tickets):
        site = sites[j % 8]
        units = rng.randint(1, 8)
        jobs.append(dict(ticket=ticket, depot=site, zone="WE"[j % 2],
                         stamp=days[j // 8], contact="present", units=units,
                         duration=rng.randint(35, 65), fee=units * 125, status="sent",
                         dispatched=True, service="standard", kind="delivery", permit=False))
    cadence = days.copy()
    # Independent shift monitor. Each date has seven measured cycle times.
    cycle = {day: list(range(47 + (j % 5), 54 + (j % 5))) for j, day in enumerate(days)}
    labels = []

    def mark(category, key, disposition, reason):
        labels.append([category, str(key), disposition, reason])

    def change(j, category, reason, disposition="defect", **fields):
        jobs[j].update(fields)
        mark(category, jobs[j]["ticket"], disposition, reason)

    if mixed:
        target = rng.choice(sites)
        n = 5 if mode == "subtle" else 14
        for j in [j for j in range(48, 240) if jobs[j]["depot"] == target][:n]:
            change(j, "missing", "required contact absent", contact=None)
        mark("missing_pattern", target, "review", "contact capture disabled for one depot window")
        change(1, "missing", "isolated omission", contact=None)
        change(2, "schema", "units arrived as text", units="four")
        change(3, "date", "nonexistent date", stamp="2025-02-29")
        change(4, "range", "negative duration", duration=-4)
        change(5, "status", "sent without dispatch", dispatched=False)
        jobs[6]["zone"] = "E"
        mark("dependency", jobs[6]["depot"], "defect", "depot has conflicting zones")
        change(7, "parent", "depot absent from master", depot="Z")
        change(8, "balance", "one cent overcharge", fee=jobs[8]["fee"] + 1)
        change(9, "label", "noncanonical label", service="Standard ")
        change(10, "duration", "confirmed timer error", duration=175)
        # A plausible in-range timing error. Truth comes from the simulated log.
        change(11, "duration", "clock offset on one job", duration=78)
        change(12, "adjustment", "manual adjustment lacks context", "review", kind="manual")
        jobs.append(jobs[13].copy())
        mark("repeat", jobs[13]["ticket"], "defect", "second copy from a replayed message")
        gap = rng.choice(days[3:24])
        cadence.remove(gap)
        mark("gap", gap, "defect", "required daily feed absent")
        jump = rng.choice(days[10:22])
        cycle[jump] = [v + (4 if mode == "subtle" else 24) for v in cycle[jump]]
        mark("shift", jump, "review", "shift in the cycle time distribution")
    if mode != "clean":
        jobs.append(jobs[20].copy())
        mark("repeat", jobs[20]["ticket"], "exception", "two equivalent dispatched loads")
        change(21, "duration", "approved extended route", "exception", duration=195, permit=True)
        change(22, "adjustment", "documented adjustment", "exception", kind="manual", permit=True)
    rng.shuffle(jobs)
    data = dict(jobs=jobs, depots=sites, days=days, feed=cadence, cycle=cycle)
    return data, sorted(labels)


def materialize(folder=OUT):
    manifest = {"units": UNITS, "sets": {}}
    for name, (seed, mode) in SETS.items():
        data, labels = generate(seed, mode)
        content = encode(data)
        path = folder / ("development" if name == "dev" else "held") / (name + ".json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        manifest["sets"][name] = dict(seed=seed, mode=mode, rows=len(data["jobs"]),
                                      sha256=sha256(content).hexdigest(), findings=labels)
    return json.dumps(manifest, indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    if materialize() != Path(__file__).with_name("truth.json").read_text(encoding="utf-8"):
        raise ValueError("Frozen manifest differs. Withhold scores.")
    print("Recreated development and held inputs. Frozen manifest matches.")
