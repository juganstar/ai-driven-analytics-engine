"""Read-only replay of D027. No new discoveries, transformations or source access."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path

import duckdb

from engine import profile as profiling, quality as checks
from engine.workflow import check, encode, read
from . import publish, screen, source

INPUTS = [Path("cases/__main__.py"), *Path("cases/nyc311").glob("*.py"),
          Path("cases/nyc311/config.json"), Path("cases/nyc311/snapshot.json")]


def intake():
    receipt = source.verify()
    check(receipt["snapshot_sha256"] == publish.DIGEST, "NYC snapshot differs")
    return dict(source=source.CONFIG["landing_page"], records=receipt["records"],
                sha256=publish.DIGEST, manifest="cases/nyc311/snapshot.json")


def profile(root, target):
    with duckdb.connect() as db:
        source.register_pages(db, source.FOLDER, read(source.PIN)["receipt"])
        db.execute("CREATE TEMP TABLE mirror AS FROM records")
        db.execute("CREATE OR REPLACE TEMP VIEW records AS FROM mirror")
        result = profiling.profile(db, source.EXPECTED, source.IDENTIFIERS)
        check(result["rows"] == result["unique_source_ids"] == publish.CITY[0]
              == result["columns"]["unique_key"]["distinct_non_null"], "NYC lineage drift")
        return result


def quality(root, target):
    with duckdb.connect() as db:
        source.register_pages(db, source.FOLDER, read(source.PIN)["receipt"])
        db.execute("CREATE TEMP TABLE dates AS SELECT created_date, closed_date, status, "
                   "due_date, resolution_action_updated_date FROM records")
        failures = {k: checks.rule(db, "dates", f"{k} IS NOT NULL AND "
                    f"try_cast({k} AS TIMESTAMP) IS NULL")["flagged"] for k in screen.DATES}
        negative = checks.rule(db, "dates", "closed_date::timestamp < created_date::timestamp")
        mismatch = checks.rule(db, "dates", "(status = 'Closed') <> (closed_date IS NOT NULL)")
        check(not any(failures.values()) and not checks.gaps(db, "dates", "created_date")
              and negative["flagged"] == 99 and mismatch["flagged"] == 1319, "NYC quality drift")
        return {"parse_failures": failures, "reversed": negative, "status_disagreement": mismatch}


def preparation(root, target):
    return {"mode": "Original JSON through temporary views only", "records": publish.CITY[0]}


def analysis(root, target):
    # The screen compares every group and standardized rate with a second implementation.
    with redirect_stdout(StringIO()):
        return publish.replay()


def evidence(root):
    data = read(root / "analysis/result.json")
    return {"city": tuple(data["city"]), "leaders": {k: tuple(data["leaders"][k]) for k in publish.LEADERS},
            "mix": {int(k): tuple(v) for k, v in data["mix"].items()}}


def validation(root, target):
    data = evidence(root)
    check(data == dict(city=publish.CITY, leaders=publish.LEADERS, mix=publish.MIX)
          and json.loads(encode(data)) == read(root / "analysis/result.json"), "NYC release drift")
    return {"method": "DuckDB vs Python JSON replay and D027 aggregate reconciliation",
            "labels": screen.LABELS, "city": data["city"]}


def reports(root):
    return publish.render(evidence(root))
