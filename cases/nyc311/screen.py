"""Local aggregate investigation. No persistent tables or row output."""
from collections import Counter, defaultdict
from datetime import datetime
import json
from time import perf_counter
from statistics import quantiles

import duckdb

from engine import profile, quality
from . import source

CUTOFF = "2026-12-16 17:58:09"  # capture start in New York
GROUP = ("agency", "complaint_type")
LABELS = ("n", "d1", "d7", "d30", "missing", "invalid", "late", "discord")
DATES = [k for k, v in source.CONFIG["fields"].items() if v == "calendar_date"]


def measure(db, dims):
    columns = ", ".join("substr(created_date,9,2)" if d == "day" else d for d in dims)
    result = db.execute(f"""
        WITH times AS (
          SELECT *, try_cast(created_date AS TIMESTAMP) AS start_at,
                 try_cast(closed_date AS TIMESTAMP) AS finish
          FROM records
        ), flags AS (
          SELECT *, CASE WHEN finish <= timestamp '{CUTOFF}' AND finish >= start_at
                    THEN epoch(finish - start_at) END AS seconds
          FROM times
        )
        SELECT {columns}, count(*), count(*)-count(*) FILTER (seconds <= 86400),
               count(*)-count(*) FILTER (seconds <= 604800), count(*)-count(*) FILTER (seconds <= 2592000),
               countif(closed_date IS NULL),
               countif(seconds IS NULL AND closed_date IS NOT NULL),
               count(*) FILTER (seconds > 604800),
               count(*) FILTER ((status = 'Closed') <> (closed_date IS NOT NULL))
        FROM flags GROUP BY ALL
    """).fetchall()
    return {r[:len(dims)]: r[len(dims):] for r in result}


def replay(dimensions):
    totals = {d: defaultdict(Counter) for d in dimensions}
    keys, positions, days = set(), set(), set()
    absent, bad = Counter(), Counter()
    durations = []
    limit = datetime.fromisoformat(CUTOFF)
    for page in json.loads(source.PIN.read_text())["receipt"]["pages"]:
        for i, row in enumerate(json.loads((source.FOLDER / page["file"]).read_bytes()), 1):
            positions.add(f"{page['sha256']}:{i}")
            keys.add(row["unique_key"])
            absent.update(k for k in source.FIELDS if row.get(k) is None)
            parsed = {}
            for k in DATES:
                if row.get(k) is not None:
                    try:
                        parsed[k] = datetime.fromisoformat(row[k])
                    except ValueError:
                        bad[k] += 1
            start = parsed["created_date"]
            days.add(start.date())
            end = parsed.get("closed_date")
            missing = row.get("closed_date") is None
            valid = end is not None and start <= end <= limit
            seconds = (end - start).total_seconds() if valid else float("inf")
            if valid:
                durations.append(seconds)
            discord = row.get("status") is not None and (row["status"] == "Closed") == missing
            counts = dict(zip(LABELS, (1, seconds > 86400, seconds > 604800,
                          seconds > 2592000, missing, not valid and not missing,
                          valid and seconds > 604800, discord)))
            for dims in dimensions:
                totals[dims][tuple(row["created_date"][8:10] if k == "day" else row.get(k) for k in dims)].update(counts)
    return totals, keys, positions, days, absent, bad, durations


def ranked(data, index):
    return sorted(data, key=lambda k: (-data[k][index], k))


def report(results):
    data = results[GROUP]
    print(LABELS, tuple(map(sum, zip(*data.values()))), len(data))
    for index in (2, 0, 1, 3, 6):
        order = ranked(data, index)
        print(LABELS[index], [(k, data[k]) for k in order[:3] if data[k][0] >= 100])
    print("status", {k: v for k, v in results[("status",)].items() if v[0] >= 100})


def run(dimensions=(GROUP, ("status",)), *, adjustments=None):
    t = perf_counter()
    with duckdb.connect() as db:
        source.register(db)
        db.execute("CREATE TEMP TABLE mirror AS SELECT * FROM records")
        db.execute("CREATE OR REPLACE TEMP VIEW records AS SELECT * FROM mirror")
        p = profile.profile(db, source.EXPECTED, source.IDENTIFIERS)
        n = p["rows"]
        source.require(n == p["unique_source_ids"] == p["columns"]["unique_key"]["distinct_non_null"]
                       and not p["exact_repeats"]["rows_in_groups"], "Identity check")
        for field in (*GROUP, "unique_key"):
            source.require(not db.execute(f"SELECT count(*) FROM records WHERE "
                           f"{field} IS NULL OR trim({field})=''").fetchone()[0], "Missing key")
        parses = {k: quality.rule(db, "records", f"{k} IS NOT NULL AND "
                  f"try_cast({k} AS TIMESTAMP) IS NULL")["flagged"] for k in DATES}
        source.require(not parses["created_date"] and not quality.gaps(db, "records", "created_date"),
                       "Creation calendar")
        print("negative dates", quality.rule(db, "records", "closed_date::timestamp < created_date::timestamp"))
        results = {d: measure(db, d) for d in dimensions}
        stats = profile.distribution(db, """CASE WHEN closed_date::timestamp >= created_date::timestamp
                    THEN epoch(closed_date::timestamp - created_date::timestamp) END""")
        mid = perf_counter()
        raw, keys, positions, days, absent, bad, durations = replay(dimensions)
        source.require(len(keys) == len(positions) == n and len(days) == 31 and
                       all((day.year, day.month) == (2025, 1) for day in days), "Raw coverage")
        quartiles = quantiles(durations, method="inclusive")
        source.require(len(durations) == stats["observations"] and
                       all(abs(stats[k]-v) < 1e-6 for k,v in zip(("q1","median","q3"), quartiles))
                       and sum(x < stats["lower_fence"] or x > stats["upper_fence"] for x in durations)
                       == stats["outside_fences"], "Duration replay")
        print("duration", stats)
        for (pos,) in db.execute("SELECT __id FROM records").fetchall():
            positions.remove(pos)
        for k, item in p["columns"].items():
            source.require(not item["unexpected"] and item["missing"] == absent[k], "Field coverage")
        source.require(all(parses[k] == bad[k] for k in DATES), "Date parsing")
        for d, data in results.items():
            expected = {k: tuple(c[m] for m in LABELS) for k, c in raw[d].items()}
            source.require(data == expected and sum(x[0] for x in data.values()) == n
                           and all(x[2] == sum(x[4:7]) for x in data.values()), "Replay discrepancy")
            if d == GROUP:
                for j, label in enumerate(LABELS):
                    source.require(ranked(data, j) == sorted(sorted(raw[d]),
                                   key=lambda k: raw[d][k][label], reverse=True), "Rank discrepancy")
        checked = verify_challenges(db, results)
        if adjustments is not None:
            adjustments.update(checked)
        print("missing", absent, "parse failures", parses, "seconds through SQL and remaining validation",
              round(mid-t, 2), round(perf_counter()-mid, 2))
        report(results)
        return results


DIMS = (GROUP, ("status",), GROUP + ("day",), GROUP + ("borough",),
        GROUP + ("open_data_channel_type",))


def challenge(results):
    base = results[GROUP]
    leaders = ranked(base, 2)[:3]
    days = results[GROUP + ("day",)]
    peak = min((k for k in days if k[:2] == leaders[0]), key=lambda k: (-days[k][2], k))
    rest = {k: tuple(a-b for a, b in zip(v, days.get(k+(peak[2],), (0,)*8)))
            for k, v in base.items()}
    print("peak", peak, days[peak], "rest", sum(v[2] for v in rest.values()),
          [(k, rest[k][:3]) for k in ranked(rest, 2)[:3]])
    for leader in leaders:
        for dims in DIMS[2:]:
            strata = defaultdict(Counter)
            for k, v in results[dims].items():
                if k[:2] == leader:
                    label = (int(k[2])-1)//7+1 if dims[-1] == "day" else k[2]
                    strata[label].update(dict(zip(LABELS, v)))
            source.require(sum(s["d7"] for s in strata.values()) == base[leader][2], "Strata")
            print(leader[1], dims[-1], sorted((k, s["n"], s["d7"], round(100*s["d7"]/s["n"], 2))
                                           for k, s in strata.items() if s["n"] >= 100))


MATCH = GROUP + ("borough", "descriptor", "open_data_channel_type")


def verify_challenges(db, results):
    if MATCH not in results:
        return {}
    db.execute("""CREATE TEMP VIEW counts AS SELECT *,
        CASE WHEN closed_date::timestamp BETWEEN created_date::timestamp
        AND created_date::timestamp + INTERVAL 7 DAY THEN 0 ELSE 1 END AS hit FROM records""")
    peak = db.execute("""SELECT day(created_date::timestamp) d, sum(hit) FROM counts
        WHERE agency='HPD' AND complaint_type='UNSANITARY CONDITION'
        GROUP BY d ORDER BY 2 DESC, d LIMIT 1""").fetchone()
    rest = db.execute("""SELECT agency, complaint_type, count(*), sum(hit),
        sum(sum(hit)) OVER () FROM counts WHERE day(created_date::timestamp) <> ?
        GROUP BY 1,2 ORDER BY 4 DESC,1,2 LIMIT 3""", [peak[0]]).fetchall()
    print("peak SQL", peak, rest)
    remaining = ranked(results[GROUP], 2)[0]
    days = results[GROUP + ("day",)]
    best = min((k for k in days if k[:2] == remaining), key=lambda k: (-days[k][2], k))
    omitted = {k: (v[0]-days.get(k+best[2:], (0,)*8)[0], v[2]-days.get(k+best[2:], (0,)*8)[2])
               for k, v in results[GROUP].items()}
    total = sum(v[1] for v in omitted.values())
    source.require(peak == (int(best[2]), days[best][2]) and
                   rest == [(*k, *omitted[k], total) for k in ranked(omitted, 1)[:3]], "Peak replay")
    adjustments = {}
    pairs = {}
    for k, v in results[MATCH].items():
        if k[:2] == ("HPD", "PLUMBING") and k[2] and k[3] and k[3].strip():
            pairs.setdefault(k[2:4], {})[k[4]] = (v[0], v[2])
    for minimum in (20, 50):
        cells = [(c["PHONE"], c["ONLINE"]) for c in pairs.values()
                 if all(c.get(ch, (0,))[0] >= minimum for ch in ("PHONE", "ONLINE"))]
        sql = db.execute("""WITH cells AS (
            SELECT borough, descriptor,
                count(*) FILTER (open_data_channel_type='PHONE') p,
                count(*) FILTER (open_data_channel_type='ONLINE') o,
                sum(hit) FILTER (open_data_channel_type='PHONE') hp,
                sum(hit) FILTER (open_data_channel_type='ONLINE') ho
            FROM counts WHERE agency='HPD' AND complaint_type='PLUMBING'
                AND borough <> '' AND trim(descriptor) <> ''
            GROUP BY 1,2 HAVING least(p,o) >= ?)
            SELECT count(*), sum(p), sum(hp), sum(o), sum(ho),
                   sum((p+o)*hp/p)/sum(p+o), sum((p+o)*ho/o)/sum(p+o),
                   countif(hp*o>ho*p) FROM cells""", [minimum]).fetchone()
        if not cells:
            source.require(sql[0] == 0, "Empty support")
            print("pass3", minimum, "no support")
            continue
        totals = tuple(sum(c[j][i] for c in cells) for j in range(2) for i in range(2))
        rates = [sum((x[0][0]+x[1][0])*x[j][1]/x[j][0] for x in cells)
                 / (totals[0]+totals[2]) for j in range(2)]
        source.require(sql[:5] == (len(cells), *totals) and
                       all(abs(x-y) < 1e-10 for x,y in zip(rates, sql[5:7])) and
                       sql[7] == sum(a[1]*b[0] > b[1]*a[0] for a,b in cells), "Mix replay")
        print("pass3", minimum, sql)
        adjustments[minimum] = (*sql[:5], *(round(rate, 10) for rate in rates), sql[7])
    return adjustments


if __name__ == "__main__":
    challenge(run((*DIMS, MATCH)))
