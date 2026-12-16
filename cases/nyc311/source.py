"""Offline NYC 311 snapshot verification and a source adapter. No analytical checks."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from engine.profile import quote

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
FOLDER = HERE.parents[1] / CONFIG["snapshot"]
PIN = HERE / "snapshot.json"
FIELDS = tuple(CONFIG["fields"])
EXPECTED = {key: ("str",) for key in FIELDS}  # JSON transport tags, including timestamp strings
IDENTIFIERS = (CONFIG["source_key"],)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parameters(url):
    endpoint = urlsplit(url)
    require(endpoint._replace(query="").geturl() == CONFIG["endpoint"], "Unexpected source")
    return parse_qs(endpoint.query, strict_parsing=True)


def inspect_transfer(folder):
    """Check acquisition completeness, projection and integrity only. No value summaries."""
    receipt = json.loads((folder / "receipt.json").read_text(encoding="utf-8-sig"))
    period = CONFIG["period"]
    where = (f"created_date >= '{period['start_inclusive']}' AND "
             f"created_date < '{period['end_exclusive']}'")
    n, size = receipt["count_before"], CONFIG["page_size"]
    require(receipt["dataset"] == CONFIG["dataset"] and receipt["metadata"] == CONFIG["metadata_url"]
            and receipt["source_rows_updated_utc"] == receipt["source_rows_updated_utc_after"]
            and n == receipt["count_after"] and n > 0, "Inconsistent source controls")
    require(parameters(receipt["count_url"]) == {"$where": [where], "$select": ["count(*) as total"]},
            "Unexpected count parameters")
    pages = receipt["pages"]
    require({p.name for p in folder.iterdir()} == {"receipt.json"} | {p["file"] for p in pages},
            "Unexpected snapshot inventory")
    combined = sha256()
    previous = None
    seen = set()
    for offset, page in zip(range(0, n, size), pages, strict=True):
        name = f"page-{offset:06d}.json"
        params = {"$where": [where], "$select": [",".join(FIELDS)], "$order": [CONFIG["order"]],
                  "$limit": [str(size)], "$offset": [str(offset)]}
        require(page["file"] == name and parameters(page["url"]) == params, "Page contract differs")
        raw = (folder / name).read_bytes()
        digest = sha256(raw).hexdigest()
        require(digest == page["sha256"] and len(raw) == page["bytes"] and digest not in seen,
                f"Transfer mismatch in {name}")
        seen.add(digest)
        combined.update(raw)
        rows = json.loads(raw)
        require(isinstance(rows, list) and len(rows) == min(size, n-offset), "Incomplete page")
        for record in rows:
            require(isinstance(record, dict) and record.keys() <= CONFIG["fields"].keys(),
                    "Unexpected field in source response")
            stamp = record.get("created_date")
            require(isinstance(stamp, str) and stamp.startswith("2025-01-"), "Outside intake period")
            require(previous is None or stamp >= previous, "Out-of-order transfer")
            previous = stamp
    return dict(receipt=receipt, snapshot_sha256=combined.hexdigest(),
                bytes=sum(p["bytes"] for p in pages), records=n)


def verify(folder=FOLDER):
    actual = inspect_transfer(folder)
    pinned = json.loads(PIN.read_text(encoding="utf-8"))
    # A byte-identical download has its own receipt times. Pin the content and ordered pages.
    require(all(actual[k] == pinned[k] for k in ("snapshot_sha256", "records", "bytes"))
            and [p["sha256"] for p in actual["receipt"]["pages"]] ==
            [p["sha256"] for p in pinned["receipt"]["pages"]], "New data requires owner review")
    return actual


def register_pages(db, folder, receipt):
    """Expose the raw strings with positional lineage, without type inference or edits."""
    fields = [f"json_extract_string(json, '$.{key}') AS {quote(key)}" for key in FIELDS]
    tags = [f"""CASE coalesce(json_type(json, '$.{key}'), 'NULL')
                   WHEN 'NULL' THEN 'null' WHEN 'VARCHAR' THEN 'str'
                   ELSE lower(json_type(json, '$.{key}')) END AS __type_{i}"""
            for i, key in enumerate(FIELDS)]
    sources = []
    for page in receipt["pages"]:
        name = page["file"]
        path = (folder / name).as_posix().replace("'", "''")
        sources.append(f"""SELECT '{name}' AS __sheet, ordinality AS __row,
            '{page["sha256"]}:' || ordinality AS __id, json
            FROM read_json_objects('{path}', format='array') WITH ORDINALITY""")
    db.execute(f"""CREATE TEMP VIEW records AS SELECT __sheet, __row, __id,
        {', '.join(fields + tags)} FROM ({' UNION ALL '.join(sources)})""")


def register(db):
    """For a future authorized session with a fresh, empty DuckDB connection."""
    register_pages(db, FOLDER, verify()["receipt"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify the NYC 311 transfer offline")
    parser.add_argument("--accept-stage", type=Path, help="Admit a verified download into an empty location")
    args = parser.parse_args()
    if args.accept_stage:
        staged = args.accept_stage.resolve()
        require(staged.parent == FOLDER.parent.resolve() and staged.name.startswith("intake-")
                and not FOLDER.exists(), "Use a new local intake directory and an absent target")
        verify(staged)
        staged.rename(FOLDER)
    result = verify()
    print(f"Verified {result['records']:,} transferred records, {result['bytes']:,} bytes")
    print("Ordered response SHA-256", result["snapshot_sha256"])
