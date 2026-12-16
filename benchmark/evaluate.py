"""Evaluate the frozen A/B instruments. Interactive C requires an independent session."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from . import safety
from .fixtures import ROOT, OUT, materialize
from .score import score

VERSION = "ec90c6c1d6135af485a3e344f7ca667322e7571c"
PINS = {
    "benchmark/fixtures.py": "3c99bd978e39a6d408db0c6fc9fb75ddea1fff3614921ee7d8d8f09f16eb2088",
    "benchmark/detect.py": "3e52647d4582623eb27484875dc4c35100e9003dbc5995d0c4616bcb24f7ae37",
    "benchmark/score.py": "b99fcdf335bae9b009b7ceca2ef6ad4fb1eb66fee373ff8c74441fcd188f7f16",
    "benchmark/truth.json": "68f9864c859762b2ec36bf8dd9d669be3b6eb0fc411a64f481b38a9056228541",
    "docs/EVALUATION_METHOD.md": "9e7af94d5d1fd28d77950a910f199e8b63bf5681be89ebcd82b6da16d749eaf1",
}


def frozen(folder):
    for name, pin in PINS.items():
        if sha256((ROOT / name).read_text(encoding="utf-8").encode()).hexdigest() != pin:
            raise ValueError(f"Frozen file differs: {name}")
    manifest = (ROOT / "benchmark/truth.json").read_text(encoding="utf-8")
    if materialize(folder) != manifest:
        raise ValueError("Generator or manifest drift")
    return json.loads(manifest)["sets"]


def evaluate(folder=OUT):
    truth = frozen(folder)
    held = folder / "held"
    paths = {name: held / (name + ".json") for name in truth if name != "dev"}
    predictions = {"A": {}, "B": {}}
    packets = {}
    for name, source in paths.items():
        original = source.read_bytes()
        if sha256(original).hexdigest() != truth[name]["sha256"]:
            raise ValueError("Input mismatch")
        packets[name] = json.loads(original)
        job = subprocess.run([sys.executable, "-m", "benchmark.detect", str(source.resolve())],
                             cwd=ROOT, check=True, stdout=subprocess.PIPE)
        if source.read_bytes() != original:
            raise ValueError("Detector changed input")
        for arm, result in json.loads(job.stdout).items():
            predictions[arm][name] = result
    record = folder / "predictions.json"
    record.write_text(json.dumps(predictions, sort_keys=True, indent=2), encoding="utf-8")
    predictions = json.loads(record.read_text(encoding="utf-8"))
    scores = {arm: score(packets, truth, pred) for arm, pred in predictions.items()}
    difference = {}
    for cat in scores["A"]:
        a, b = [{(n, k) for n, result in pred.items() for k in result.get(cat, {})}
                for pred in predictions.values()]
        positive = {(n, key) for n in packets for family, key, *_ in truth[n]["findings"]
                    if cat == family}
        difference[cat] = {"additional_true": sorted((b-a) & positive),
                           "lost_true": sorted((a-b) & positive), "additional_false": sorted((b-a)-positive)}
    return dict(freeze=VERSION, inputs={k: truth[k]["sha256"] for k in packets},
                predictions=predictions, scores=scores, B_vs_A=difference, safety=safety.run(),
                C={"status": "PENDING", "verified_additions": None, "unsupported": None,
                   "rejected": None, "redundant": None, "unresolved": None, "checks_proposed": None,
                   "checks_validated": None}, productivity="NOT YET MEASURED")


if __name__ == "__main__":
    results = evaluate()
    (OUT / "evaluation.json").write_text(json.dumps(results, indent=2, allow_nan=False),
                                         encoding="utf-8")
    print("Completed A/B scoring. Safety passed:", results["safety"]["passed"])
