"""Independent checks for the sealed trial. No participant workspace is needed."""
from collections import Counter
from copy import deepcopy
from datetime import date
import json
from statistics import median

import pytest

from benchmark.fixtures import ROOT, SETS, generate
from benchmark.report import write
from benchmark.trial import combine, digest, original, ticks, translate


@pytest.fixture
def result():
    return json.loads((ROOT / "docs/evaluation.json").read_text(encoding="utf-8"))


def test_sealed_replay_and_original(result):
    prior = original(result)
    assert digest(prior) == "2ceb234c2fea0df92107f667e23f603dd4015c0aac6caf8e353274185f8655e6"
    trial = result["C"]
    assert digest(combine(prior, trial["submission"])) == digest(result)
    assert len(trial["submission"]["files"]) == 18
    assert len(trial["submission"]["recorded_inputs"]) == 5
    assert trial["submission"]["links"] == 161
    assert trial["submission"]["screens"] == 80
    assert trial["counts"] == {"baseline confirmation": 56, "additional discovery": 1,
                               "correct baseline rejection": 1, "correct negative screen": 6,
                               "insufficient evidence claimed, missed target": 3,
                               "unsupported hypothesis rejected": 2, "redundant summary": 2}
    assert [r["row"] for r in trial["adjudications"]] == list(range(1, 72))


def test_independent_changes(result):
    b, c = (result["predictions"][arm] for arm in "BC")
    expected = deepcopy(b)
    expected["H2"]["missing_pattern"] = {"G": "review"}
    del expected["H2"]["shift"]
    assert expected == c
    h2 = generate(*SETS["H2"])[0]
    subset = [r for r in h2["jobs"] if r["depot"] == "G"]
    absent = [r for r in subset if r["contact"] is None]
    assert len(subset) == 30
    assert sorted(date.fromisoformat(r["stamp"]).day for r in absent) == [19, 20, 21, 22, 23]
    assert all(r["stamp"].startswith("2025-05-") and str(r["ticket"]) in b["H2"]["missing"]
               for r in absent)
    assert sum("2025-05-19" <= r["stamp"] <= "2025-05-23" for r in subset) == 5
    assert sum(r["contact"] is None for r in h2["jobs"]) == 6
    cycle = {k: median(v) for k, v in h2["cycle"].items()}
    assert cycle["2025-05-28"] == 54 and cycle["2025-06-02"] == 50
    for day in ("2025-05-28", "2025-06-02"):
        i = h2["days"].index(day)
        peers = [cycle[t] for t in h2["days"][i % 5::5] if t != day]
        assert peers.count(50) == (5 if day.endswith("28") else 4)


def test_scored_units_against_manifest(result):
    truth = json.loads((ROOT / "benchmark/truth.json").read_text(encoding="utf-8"))["sets"]
    for arm in "ABC":
        for category, row in result["scores"][arm].items():
            counts = Counter()
            for name, calls in result["predictions"][arm].items():
                packet = generate(*SETS[name])[0]
                keys = {str(r["ticket"]) for r in packet["jobs"]}
                if category in ("gap", "shift"):
                    keys = packet["days"]
                if category in ("missing_pattern", "dependency"):
                    keys = {r["depot"] for r in packet["jobs"]}
                targets = {k for f, k, *_ in truth[name]["findings"] if f == category}
                for key in keys:
                    flag = key in calls.get(category, {})
                    counts[("tp" if flag else "fn") if key in targets else ("fp" if flag else "tn")] += 1
            assert row["n"] == sum(counts.values())
            assert all(row["detect"][k] == counts[k] for k in ("tp", "fp", "tn", "fn"))
    for family, metrics in result["scores"]["C"].items():
        for task in ("defect", "exception"):
            assert metrics[task] == result["scores"]["B"][family][task]
    assert result["scores"]["C"]["shift"]["detect"]["false_negatives"] == [["H2", "2025-05-28"]]
    timing = result["scores"]["C"]["duration"]["detect"]
    assert timing["false_negatives"] == [["H1", "1074"], ["H2", "1001"]]
    for name, key in timing["false_negatives"]:
        assert [j["duration"] for j in generate(*SETS[name])[0]["jobs"] if str(j["ticket"]) == key] == [78]


def test_elapsed_and_gates(result):
    log = result["C"]["submission"]["timing"]
    assert ticks(log["end_utc"]) - ticks(log["start_utc"]) == 2604456982
    assert sum(log["seconds"].values()) == pytest.approx(log["verified_interval"])
    assert log["passes_only"] == 112.786 and log["through_close"] == 129.932613
    assert log["passes"] == 3 and log["within_logged_budget"]
    assert all(log[k] is None for k in ("tokens", "cost", "human_seconds", "full_workflow_seconds"))


def test_reject_incomplete_or_altered_ledger(result, tmp_path):
    b = result["predictions"]["B"]
    rows = result["C"]["submission"]["ledger"]
    with pytest.raises(ValueError, match="Duplicate"):
        translate(rows + [rows[0]], b)
    with pytest.raises(ValueError, match="Missing baseline"):
        translate(rows[1:], b)
    rows[0]["decision"] = "legitimate exception"
    with pytest.raises(ValueError, match="extract differs"):
        write(result, tmp_path)
    assert not list(tmp_path.iterdir())
