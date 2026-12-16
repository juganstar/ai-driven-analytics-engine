"""Replay D016 in a run-local catalog. Never replace the reviewed retail outputs."""
import json
from pathlib import Path

import duckdb

from engine.profile import profile as summarize
from engine.workflow import check, encode, read
from . import business, curate, extended, investigate, publish, report, retail, source

INPUTS = [*Path("cases").glob("*.py"), Path("cases/retail_policy.json"),
          *[Path(f"docs/{name}.json") for name in
            ("quality", "extended", "investigation", "preparation", "business")]]


def intake():
    meta = read(source.MANIFEST)
    controls = read(curate.OUTPUT)
    curate.verify_inputs(controls)
    check(meta["sha256"] == source.BOOK_HASH and meta["parquet_sha256"] == controls["parquet_sha256"]
          and meta["archive_sha256"] == source.ZIP_HASH, "Retail manifest differs")
    return dict(source=source.URL, records=source.PUBLISHED, sha256=source.BOOK_HASH,
                archive_sha256=source.ZIP_HASH, parquet_sha256=meta["parquet_sha256"])


def profile(root, target):
    with duckdb.connect() as db:
        db.execute("SET threads=1")
        db.read_parquet(str(source.TABLE)).create_view("records")
        report.verify(db, read(source.MANIFEST))
        result = summarize(db, retail.EXPECTED, retail.IDENTIFIERS)
        baseline = read(report.REPORT.with_suffix(".json"))
        check(result == baseline["profile"] and retail.retail_checks(db, result["columns"])
              == baseline["retail"], "Retail profile drift")
        return {"profile": result, "retail": baseline["retail"]}


def quality(root, target):
    repeats = investigate.investigate()
    extra = extended.run()
    check(json.loads(encode(repeats)) == read(investigate.OUTPUT)
          and json.loads(encode(extra)) == read(extended.OUTPUT), "Quality replay drift")
    return {"overlap": repeats["whole_workbook"], "indicators": extra["indicators"],
            "full_evidence": ["docs/investigation.json", "docs/extended.json"]}


def preparation(root, target):
    preview = encode(curate.build(dry_run=True))
    check(json.loads(preview) == read(curate.OUTPUT), "Preview differs from D016")
    actual = curate.build(database=target / "views.duckdb")
    check(encode(actual) == preview, "Views differ from preview")
    (target / "preview.json").write_bytes(preview)
    return actual


def analysis(root, target):
    # The existing analysis already requires independent Decimal and membership verification.
    return business.run(database=root / "preparation/views.duckdb")


def validation(root, target):
    result = read(root / "analysis/result.json")
    check(result == read(business.OUTPUT), "Business replay differs from release")
    publish.validate(publish.load())
    return {"method": "Independent Python Decimal replay and M4 aggregate reconciliation",
            "quarter": result["quarter"], "release": publish.RELEASE}


def reports(root):
    data = publish.load()
    data["business"] = read(root / "analysis/result.json")
    return publish.render(data)
