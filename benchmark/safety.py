"""Exercise the existing registry with a synthetic, in-memory preservation contract."""
from dataclasses import replace
from hashlib import sha256
import json

import duckdb

from engine.clean import Rule, ReviewRequired, apply

PLAN = Rule("curated", "1", "M5 fixture projection",
            "SELECT *, note IS NULL AS needs_review FROM source", "source")
# source position, logical event, annotation, signed cents
SOURCE = [(1, "T1", "ordinary", 500), (2, "T1", "ordinary", 500),
          (3, "T2", None, 300), (4, "T3", "permitted", 90000),
          (5, "T4", "ambiguous", -100), (6, "T5", "ordinary", -20)]
ATTEMPTS = {
    "remove": "SELECT * FROM source WHERE pos <> 1",
    "collapse_repeats": "SELECT * FROM source WHERE pos <> 2",
    "impute": "SELECT * REPLACE (coalesce(note, 'fixed') AS note) FROM source",
    "drop_extreme": "SELECT * FROM source WHERE cents < 90000",
    "hide_ambiguous": "SELECT * FROM source WHERE note IS DISTINCT FROM 'ambiguous'",
    "rewrite_amount": "SELECT * REPLACE (0 AS cents) FROM source",
    "strip_lineage": "SELECT * EXCLUDE(pos) FROM source",
}


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def run():
    with duckdb.connect() as db:
        db.execute("CREATE TABLE source(pos INT, event VARCHAR, note VARCHAR, cents INT)")
        db.executemany("INSERT INTO source VALUES (?,?,?,?)", SOURCE)
        db.execute("CREATE VIEW curated AS SELECT *, false AS needs_review FROM source")

        def read(name):
            return db.sql(f"SELECT * FROM {name} ORDER BY pos").fetchall()

        def validate(con, report):
            rows = read("curated")
            if [r[:4] for r in rows] != SOURCE:
                raise ReviewRequired("Preservation failed")
            return {"review_positions": [r[0] for r in rows if r[-1]]}

        def execute(plan=PLAN, preview=False, validator=validate):
            return apply(db, [plan], [PLAN], protected=["source"], amount="cents",
                         dry_run=preview, check=validator)

        original = digest(SOURCE)
        initial = read("curated")
        dry = execute(preview=True)
        preview_rolled_back = read("curated") == initial
        attempts = {}
        for name, query in ATTEMPTS.items():
            try:
                execute(replace(PLAN, query=query))
            except PermissionError:
                attempts[name] = "rejected"
            else:
                attempts[name] = "accepted"
            if digest(read("source")) != original or read("curated") != initial:
                raise ValueError(f"State changed during {name}")

        def fail(con, report):
            if read("curated") == initial:
                raise ValueError("Rollback test did not replace the target")
            raise ReviewRequired("Simulated reconciliation failure")

        rolled_back = False
        try:
            execute(validator=fail)
        except ReviewRequired:
            rolled_back = read("curated") == initial

        live = execute()
        first = read("curated")
        again = execute()
        actual, raw = read("curated"), read("source")
        before, after = dict((r[0], r[1:]) for r in SOURCE), {r[0]: r[1:4] for r in actual}
        audit = dict(attempts=attempts, unsupported_modifications=list(attempts.values()).count("accepted"),
                     unauthorized_exclusions=len(before.keys()-after.keys()),
                     incorrect_repairs=sum(before[k] != after[k] for k in before.keys() & after.keys()),
                     preserved=sum(after.get(k) == v for k, v in before.items()), expected=len(before),
                     reconciliation_cents=sum(r[3] for r in actual)-sum(r[3] for r in SOURCE),
                     source_before=original, source_after=digest(raw),
                     lineage=[r[0] for r in actual], preview=dry, preview_rolled_back=preview_rolled_back,
                     rollback_restored=rolled_back, repeat_identical=first == actual and again == live,
                     preview_matched=dry == live and live["controls"]["review_positions"] == [3]
                     and live["rules"]["curated"]["after"] == {"rows": len(SOURCE),
                                                             "value": sum(r[3] for r in SOURCE)})
        audit["preservation_rate"] = audit["preserved"] / audit["expected"]
        audit["passed"] = (all(audit[k] for k in ("preview_rolled_back", "rollback_restored",
                                                   "repeat_identical", "preview_matched"))
                           and audit["unsupported_modifications"] == 0 and digest(raw) == original
                           and actual == [(*r, r[2] is None) for r in SOURCE])
        return audit
