"""Check the frozen release with Python collections and statistics outside DuckDB."""
from collections import Counter, defaultdict
from datetime import date
import json
from statistics import median
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import pytest

from benchmark.evaluate import evaluate, frozen
from benchmark.fixtures import ROOT
from benchmark.handoff import pack
from benchmark.performance import worker
from benchmark.report import write
from benchmark.score import TASKS, metrics, score
from benchmark.trial import original


@pytest.fixture(scope="module")
def result():
    return json.loads((ROOT / "docs/evaluation.json").read_text(encoding="utf-8"))


def test_replay(result, tmp_path):
    # The released JSON represents packet/key tuples as arrays.
    replay = json.loads(json.dumps(evaluate(tmp_path), allow_nan=False))
    assert replay == {k: v for k, v in original(result).items() if k != "performance"}
    assert set(replay["inputs"]) == {"H1", "H2", "H3", "H4"}
    assert replay["C"]["verified_additions"] is None
    assert replay["predictions"]["B"]["H4"] == {}


def test_preparation(result):
    s = result["safety"]
    assert s["passed"] and s["preview_matched"] and s["repeat_identical"]
    assert s["rollback_restored"] and s["preview_rolled_back"]
    assert s["preserved"] == s["expected"] == 6 and s["lineage"] == list(range(1, 7))
    assert s["source_before"] == s["source_after"]
    assert len(s["attempts"]) == 7 and set(s["attempts"].values()) == {"rejected"}
    assert not any(s[k] for k in ("unauthorized_exclusions", "incorrect_repairs",
                                  "reconciliation_cents", "unsupported_modifications"))


def robust(x, values):
    m = median(values)
    mad = median(abs(v - m) for v in values)
    return bool(mad and abs(x - m) * .67448975 / mad > 3.5)


def reference(data):
    jobs = data["jobs"]
    durations = [j["duration"] for j in jobs if 0 <= j["duration"] <= 240]
    calls = defaultdict(dict)
    counts, missing, zones = Counter(), Counter(), defaultdict(set)
    for j in jobs:
        key, depot = str(j["ticket"]), j["depot"]
        counts[depot] += 1
        zones[depot].add(j["zone"])
        if j["contact"] is None:
            missing[depot] += 1
            calls["missing"][key] = "defect"
        if type(j["units"]) is not int:
            calls["schema"][key] = "defect"
        elif j["units"] * 125 != j["fee"]:
            calls["balance"][key] = "defect"
        try:
            date.fromisoformat(j["stamp"])
        except ValueError:
            calls["date"][key] = "defect"
        if depot not in data["depots"]:
            calls["parent"][key] = "defect"
        if j["status"] == "sent" and j["dispatched"] is False:
            calls["status"][key] = "defect"
        if j["service"] not in {"standard", "express"}:
            calls["label"][key] = "defect"
        if jobs.count(j) > 1:
            calls["repeat"][key] = "review"
        action = "exception" if j["permit"] else "review"
        if j["kind"] == "manual":
            calls["adjustment"][key] = action
        if not 0 <= j["duration"] <= 240:
            calls["range"][key] = "defect"
        elif robust(j["duration"], durations):
            calls["duration"][key] = action
    for depot, n in counts.items():
        if len(zones[depot]) > 1:
            calls["dependency"][depot] = "defect"
        if n >= 20 and missing[depot] * 5 >= n:
            calls["missing_pattern"][depot] = "review"
    history = []
    for day in data["days"]:
        if day not in data["feed"]:
            calls["gap"][day] = "defect"
        value = median(data["cycle"][day])
        if len(history) >= 6 and robust(value, history[-6:]):
            calls["shift"][day] = "review"
        history.append(value)
    return dict(calls)


def test_independent_localization(result, tmp_path):
    frozen(tmp_path)
    for name in result["inputs"]:
        data = json.loads((tmp_path / "held" / (name + ".json")).read_text())
        calls = reference(data)
        assert calls == result["predictions"]["B"][name]
        assert {k: v for k, v in calls.items() if k in
                ("missing", "schema", "date", "range", "repeat")} == result["predictions"]["A"][name]


def test_scoring_and_abstention(result):
    assert metrics(0, 0, 1, 0)["f1"] is None
    assert metrics(0, 0, 1, 3)["precision"] is None
    assert metrics(0, 0, 1, 3)["f1"] == 0
    assert metrics(2, 1, 5, 2)["f1"] == pytest.approx(4/7)
    for arm in result["scores"].values():
        for row in arm.values():
            for task in TASKS:
                m = row[task]
                assert sum(m[k] for k in ("tp", "fp", "tn", "fn")) == row["n"]
                assert len(m["false_negatives"]) == m["fn"]
                assert len(m["false_positives"]) == m["fp"]
        assert arm["repeat"]["detect"]["tp"] == arm["repeat"]["review"]["tp"] == 5
        assert arm["repeat"]["defect"]["fn"] == 2 and arm["repeat"]["exception"]["fn"] == 3
    b = result["scores"]["B"]
    assert b["shift"]["detect"]["f1"] == .5
    assert b["duration"]["exception"]["tp"] == 3
    assert b["duration"]["review"]["recall"] == .5
    assert b["missing_pattern"]["detect"]["fn"] == 1
    assert not any(v["lost_true"] for v in result["B_vs_A"].values())


def test_invalid_scoring_input(tmp_path):
    truth = frozen(tmp_path)
    p = {"H1": json.loads((tmp_path / "held/H1.json").read_text())}
    with pytest.raises(ValueError, match="Incomplete"):
        score(p, truth, {})
    with pytest.raises(ValueError, match="Unknown"):
        score(p, truth, {"H1": {"missing": {"absent": "defect"}}})
    truth["H1"]["findings"] *= 2
    with pytest.raises(ValueError, match="Duplicate"):
        score(p, truth, {"H1": {}})


def test_scale_smoke_and_evidence(result):
    for pair in [worker(100), *result["performance"]["seconds"].values()]:
        assert [x["pass_type"] for x in pair] == ["first", "repeat"]
        assert pair[0]["source_sha256"] == pair[1]["source_sha256"]
        for r in pair:
            assert r["total"] >= sum(r[k] for k in
                                    ("ingestion", "profiling", "advanced", "preparation", "reporting")) > 0


def test_visuals_and_release(result, tmp_path):
    write(result, tmp_path)
    for name in ["EVALUATION.md", "figures/detection.svg", "figures/runtime.svg", "figures/discovery.svg"]:
        assert (tmp_path / name).read_text(encoding="utf-8") == (ROOT / "docs" / name).read_text(encoding="utf-8")
        if name.endswith(".svg"):
            assert ET.parse(tmp_path / name).getroot().tag.endswith("svg")
    with pytest.raises(ValueError, match="Frozen"):
        write({**result, "scores": {}}, tmp_path)


def test_participant_boundary(result, tmp_path):
    frozen(tmp_path)
    with ZipFile(pack(tmp_path)) as bundle:
        assert set(bundle.namelist()) == {"H1.json", "H2.json", "H3.json", "H4.json",
                                          "baseline.json", "instructions.md", "effort.csv", "findings.csv"}
        assert json.loads(bundle.read("baseline.json")) == result["predictions"]["B"]
        for name in result["inputs"]:
            assert bundle.read(name + ".json") == (tmp_path / "held" / (name + ".json")).read_bytes()
        for log in ("effort.csv", "findings.csv"):
            assert len(bundle.read(log).splitlines()) == 1
    (tmp_path / "held/H1.json").write_bytes(b"{}")
    with pytest.raises(ValueError, match="differs"):
        pack(tmp_path)
