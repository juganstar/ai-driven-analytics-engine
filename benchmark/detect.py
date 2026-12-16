"""Deterministic detectors. Input is a dispatch packet only, never the evaluator key."""
import json
import sys
from pathlib import Path

import duckdb

from engine.profile import profile, quote
from engine.quality import dependency, gaps, outliers, rolling, rule, segment

COMMON = {"missing": "contact IS NULL", "schema": "__type_units <> 'int'",
          "date": "try_cast(stamp AS DATE) IS NULL", "range": "duration NOT BETWEEN 0 AND 240"}
EXTRA = {"status": "status='sent' AND NOT dispatched",
         "parent": "depot NOT IN (SELECT code FROM master)",
         "balance": "qty IS NOT NULL AND fee <> 125 * qty",
         "label": "service NOT IN ('standard','express')", "adjustment": "kind='manual'"}


def check(condition):
    if not condition:
        raise ValueError("Unit localization disagrees with engine summary")


def prepare(db, packet):
    fields = sorted(packet["jobs"][0])
    columns = ", ".join(quote(k) + " VARCHAR" for k in fields)
    tags = ", ".join(f"__type_{i} VARCHAR" for i in range(len(fields)))
    db.execute(f"CREATE TABLE records(__id INT, __sheet VARCHAR, {columns}, {tags})")
    values = []
    for pos, job in enumerate(packet["jobs"], 1):
        raw = [job[k] for k in fields]
        values.append([pos, "dispatch", *[str(v) if v is not None else None for v in raw],
                       *["null" if v is None else type(v).__name__ for v in raw]])
    db.executemany("INSERT INTO records VALUES (" + ",".join("?" for _ in values[0]) + ")", values)
    tag = fields.index("units")
    db.execute(f"""CREATE VIEW jobs AS SELECT * REPLACE (
        duration::INT AS duration, fee::INT AS fee, dispatched::BOOLEAN AS dispatched,
        permit::BOOLEAN AS permit), try_cast(units AS INT) AS qty, __type_{tag} AS __type_units
        FROM records""")
    db.execute("CREATE TABLE master(code VARCHAR)")
    db.executemany("INSERT INTO master VALUES (?)", [(s,) for s in packet["depots"]])
    db.execute("CREATE TABLE feed(d DATE)")
    db.executemany("INSERT INTO feed VALUES (?)", [(s,) for s in packet["feed"]])
    db.execute("CREATE TABLE times(d DATE, seconds INT)")
    db.executemany("INSERT INTO times VALUES (?,?)",
                   [(s, x) for s, values in packet["cycle"].items() for x in values])
    db.execute("CREATE VIEW daily AS SELECT d, median(seconds) AS typical FROM times GROUP BY d")


def detect(packet, advanced):
    findings = {}

    def add(category, key, decision="defect"):
        findings.setdefault(category, {})[str(key)] = decision

    with duckdb.connect() as db:
        db.execute("SET threads=1")
        prepare(db, packet)
        base = profile(db, {"units": ("int",)})
        # Localize engine counts to ticket keys without using lineage as business identity.
        grouped = db.sql("SELECT * EXCLUDE(__id), count(*) AS n FROM records GROUP BY ALL")
        repeats = grouped.filter("n>1").project("ticket").fetchall()
        check(len(repeats) == base["exact_repeats"]["repeated_groups"])
        for ticket, in repeats:
            add("repeat", ticket, "review")
        for cat, expression in (COMMON | EXTRA if advanced else COMMON).items():
            hits = db.sql(f"SELECT ticket, permit FROM jobs WHERE {expression}").fetchall()
            check(len(hits) == rule(db, "jobs", expression)["flagged"])
            if cat == "missing":
                check(len(hits) == base["columns"]["contact"]["missing"])
            if cat == "schema":
                check(len(hits) == base["columns"]["units"]["unexpected"])
            for ticket, permit in hits:
                add(cat, ticket, ("exception" if permit else "review") if cat == "adjustment" else "defect")
        if not advanced:
            return findings
        for row in segment(db, "jobs", "depot", ["contact"]):
            if row["n"] >= 20 and row["contact"] / row["n"] >= .20:
                add("missing_pattern", row["stratum"], "review")
        dep = dependency(db, "jobs", "depot", "zone", "stamp")
        conflicts = db.sql("SELECT depot FROM jobs GROUP BY depot HAVING count(DISTINCT zone)>1").fetchall()
        check(len(conflicts) == dep["conflicts"])
        for depot, in conflicts:
            add("dependency", depot)
        for g in gaps(db, "feed", "d"):
            for day in packet["days"]:
                if str(g["first_absent"]) <= day <= str(g["last_absent"]):
                    add("gap", day)
        check([str(r[0]) for r in db.sql("SELECT d FROM daily ORDER BY d").fetchall()] == packet["days"])
        for row in rolling(db, "daily", "d", "typical"):
            if row["score"] is not None and row["score"] > 3.5:
                add("shift", row["period"], "review")
        db.execute("CREATE VIEW valid AS SELECT * FROM jobs WHERE duration BETWEEN 0 AND 240")
        stats = outliers(db, "valid", "duration", "depot")
        if stats["mad_assessed"]:
            flagged = db.execute("""SELECT ticket, permit FROM valid
                WHERE abs(duration-?)*0.67448975/? > 3.5""", [stats["median"], stats["mad"]]).fetchall()
            check(len(flagged) == stats["mad_flags"])
            for ticket, permit in flagged:
                add("duration", ticket, "exception" if permit else "review")
    return findings


if __name__ == "__main__":
    # Standalone evaluator input boundary. One packet per invocation.
    packet = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps({arm: detect(packet, arm == "B") for arm in ("A", "B")}, sort_keys=True))
