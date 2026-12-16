"""Exercise the CLI with isolated fixtures and, when available, the frozen snapshots."""
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import pytest

from cases.__main__ import CASES, main
from engine.workflow import Blocked, STAGES, encode, load, read, request, validate


@pytest.fixture
def run_config(tmp_path):
    parent = Path("outputs")
    parent.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="test-", dir=parent) as sandbox:
        def make(case):
            cfg = read(Path(f"configs/{case}.json"))
            # Keep each CLI output directly beneath outputs/ as required by report links.
            cfg["output"] = "outputs/" + Path(sandbox).name
            path = tmp_path / "case.json"
            path.write_bytes(encode(cfg))
            return cfg, path
        Path(sandbox).rmdir()
        yield make


@pytest.mark.parametrize("name", CASES)
def test_contract_and_handoff(name, capsys):
    case = CASES[name]
    path = Path(f"configs/{name}.json")
    cfg = read(path)
    assert case.config() == cfg and validate(cfg, CASES) is case
    assert validate({**cfg, "dataset": case.path}, CASES) is case
    assert main(["list"]) == main(["validate", str(path)]) == main(["request", str(path)]) == 0
    text = request(cfg, case)
    assert text in capsys.readouterr().out
    assert case.plan in text and "Budget exhausted" in text and cfg["objective"] in text


@pytest.mark.parametrize("change", [
    {"case": "other"}, {"dataset": "erm2-nwe9"}, {"objective": ""}, {"rules": []},
    {"period": {"start_inclusive": "2011-07-01"}}, {"iteration_budget": 4},
    {"iteration_budget": 3.0}, {"approval_required": 1}, {"decisions": ["D028"]},
    {"approval_required": False}, {"extra": True}, {"output": "outputs/../data"},
    {"output": "outputs/test/nested"}, {"output": "data/raw"},
])
def test_invalid_contract(change):
    with pytest.raises(Blocked):
        validate({**CASES["retail"].config(), **change}, CASES)


def test_malformed_contract(tmp_path):
    cfg = tmp_path / "bad.json"
    for content in ('{"case":', '{"case":"a","case":"b"}', '{}'):
        cfg.write_text(content, encoding="utf-8")
        assert main(["start", str(cfg)]) == 2


def test_recovery_and_drift(run_config, monkeypatch, capsys):
    cfg, path = run_config("nyc311")
    root = Path(cfg["output"])
    adapter = CASES["nyc311"].adapter
    monkeypatch.setattr(adapter, "intake", lambda: {"records": 1})
    monkeypatch.setattr(adapter, "profile", lambda *_: {"rows": 1})

    def fail(*_):
        raise RuntimeError("sensitive exception detail")

    monkeypatch.setattr(adapter, "quality", fail)
    assert main(["start", str(path)]) == 2
    state = load(root, cfg)
    assert state["errors"][0]["stage"] == "quality" and not (root / "quality").exists()
    assert "sensitive" not in str(state) + capsys.readouterr().err
    monkeypatch.setattr(adapter, "profile", fail)
    monkeypatch.setattr(adapter, "quality", lambda *_: {})
    assert main(["resume", str(path)]) == 0
    assert load(root, cfg)["completed"][:2] == state["completed"]
    assert main(["resume", str(path), "--approval", "D021"]) == 2
    assert not (root / "preparation").exists()
    monkeypatch.setattr(adapter, "intake", lambda: {"records": 2})
    assert main(["resume", str(path), "--approval", "D028"]) == 2
    assert not (root / "approval").exists()
    (root / "quality/result.json").write_bytes(b"{}")
    assert main(["status", str(path)]) == 2


@pytest.mark.parametrize("name", CASES)
def test_real_cli(name, run_config, capsys):
    case = CASES[name]
    if not Path(case.path).exists() or (name == "retail" and not Path("data/derived/retail.parquet").exists()):
        pytest.skip("Preserved local inputs required")
    before = case.adapter.intake()
    cfg, path = run_config(name)
    root = Path(cfg["output"])
    arg = str(path)
    assert main(["start", arg]) == 0
    paused = load(root, cfg)
    assert paused["pending"] == case.approvals[-1] and len(paused["completed"]) == 4
    assert main(["start", arg]) == 2 and main(["reports", arg]) == 2
    assert main(["resume", arg]) == 0 and not (root / "preparation").exists()
    assert main(["resume", arg, "--approval", paused["pending"]]) == 0
    finished = load(root, cfg)
    assert len(finished["completed"]) == len(STAGES) and not finished["errors"]
    assert finished["completed"][:4] == paused["completed"]
    assert main(["status", arg]) == main(["reports", arg]) == main(["resume", arg]) == 0
    assert finished == load(root, cfg) and case.adapter.intake() == before
    assert (root / "preparation/views.duckdb").exists() == (name == "retail")
    log = capsys.readouterr().out
    for page in case.release.glob("*.html"):
        result = root / "reports" / page.name
        assert str(result.resolve()) in log
        html = result.read_text(encoding="utf-8")
        assert html.replace('href="../../../', 'href="../') == page.read_text(encoding="utf-8")
        for link in re.findall(r'href="([^"]+)"', html.split("<script>")[0]):
            if not link.startswith("https://"):
                assert (result.parent / link).is_file()
    (root / "reports/executive.html").write_bytes(b"changed")
    assert main(["reports", arg]) == 2
