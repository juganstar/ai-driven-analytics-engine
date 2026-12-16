"""Measure bounded deterministic stages in a new worker per size."""
import ctypes
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from time import perf_counter

import duckdb
from openpyxl import Workbook

from engine.clean import Rule, apply
from engine.ingest import ingest
from engine.profile import profile
from engine.quality import dependency, outliers, rule, segment
from engine.reporting import cards, page

SIZES = (10_000, 100_000, 1_000_000)
PREP = Rule("prepared", "1", "M5 synthetic only",
            "SELECT *, minutes > 60 AS late FROM events", "events")


def peak_mib():
    if os.name == "nt":
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("size", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
                (name, ctypes.c_size_t) for name in
                ("peak", "current", "pp", "p", "npp", "np", "file", "peak_file")]

        data = Counters()
        data.size = ctypes.sizeof(data)
        handle = ctypes.windll.kernel32.GetCurrentProcess
        handle.restype = wintypes.HANDLE
        if ctypes.windll.psapi.GetProcessMemoryInfo(
                wintypes.HANDLE(handle()), ctypes.byref(data), data.size):
            return round(data.peak / 2**20, 2)
        return None
    import resource
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss /
                 (2**20 if sys.platform == "darwin" else 1024), 2)


def environment():
    from importlib.metadata import version
    env = dict(platform=platform.platform(), cpu=platform.processor(), logical_cpus=os.cpu_count(),
               python=platform.python_version(), dependencies={k: version(k) for k in
               ("duckdb", "openpyxl", "pandas", "plotly")}, inspection_threads=1)
    if os.name == "nt":
        memory = (ctypes.c_ulonglong * 8)()
        memory[0] = ctypes.sizeof(memory)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)):
            env["physical_gib"] = round(memory[1] / 2**30, 2)
    return env


def workbook(path, n):
    book = Workbook(write_only=True)
    sheet = book.create_sheet("Dispatch")
    sheet.append(["ticket", "depot", "zone", "duration"])
    for j in range(n):
        sheet.append([j, j % 32, j % 4, 30 + j % 37])
    book.save(path)


def measure(folder, n, label):
    start = perf_counter()
    target = folder / (label + ".parquet")
    meta = ingest(folder / "jobs.xlsx", target)
    read = perf_counter()
    with duckdb.connect() as db:
        db.execute("SET threads=1")
        db.read_parquet(str(target)).create_view("records")
        base = profile(db, {k: ("int",) for k in meta["fields"]}, identifiers=["ticket", "depot", "zone"])
        basic = perf_counter()
        db.execute("CREATE VIEW events AS SELECT *, duration::INT AS minutes FROM records")
        groups = segment(db, "events", "depot", ["duration"])
        relation = dependency(db, "events", "depot", "zone", "zone")
        stats = outliers(db, "events", "minutes", "depot")
        invalid = rule(db, "events", "minutes < 0 OR minutes > 240")
        advanced = perf_counter()

        def verify(con, report):
            if con.sql("SELECT count(DISTINCT __id) FROM prepared").fetchall()[0][0] != n:
                raise ValueError("Unexpected lineage count")
            return {}

        result = apply(db, [PREP], [PREP], protected=["records", "events"], amount="minutes", check=verify)
        counts = result["rules"]["prepared"]
        if not (base["rows"] == base["unique_source_ids"] == stats["observations"] == n
                and counts["before"] == counts["after"] and sum(r["n"] for r in groups) == n):
            raise ValueError("Scale controls failed")
        prep = perf_counter()
        body = cards([("Rows", f"{n:,}", "Source positions"),
                      ("Depots", str(len(groups)), "Observed"),
                      ("Zone conflicts", str(relation["conflicts"]), "Dependency"),
                      ("Invalid durations", str(invalid["flagged"]), "Range")])
        (folder / "summary.html").write_text(page("Dispatch checks", "Synthetic", body,
                                                  "Benchmark only"), encoding="utf-8")
        end = perf_counter()
    return dict(pass_type=label, ingestion=read-start, profiling=basic-read, advanced=advanced-basic,
                preparation=prep-advanced, reporting=end-prep, total=perf_counter()-start,
                process_peak_mib=peak_mib(), source_sha256=meta["sha256"])


def worker(n):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        workbook(folder / "jobs.xlsx", n)
        return [measure(folder, n, label) for label in ("first", "repeat")]


def run():
    report = {"environment": environment(), "seconds": {}}
    for size in SIZES:
        completed = subprocess.run([sys.executable, "-m", "benchmark.performance", str(size)],
                                   check=True, capture_output=True, text=True)
        pair = json.loads(completed.stdout)
        if pair[0]["source_sha256"] != pair[1]["source_sha256"]:
            raise ValueError("Scale input drift")
        report["seconds"][str(size)] = pair
        print(size, [round(r["total"], 4) for r in pair], flush=True)
    return report


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(json.dumps(worker(int(sys.argv[1]))))
    else:
        folder = Path("artifacts/benchmark")
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "performance.json").write_text(json.dumps(run(), indent=2), encoding="utf-8")
