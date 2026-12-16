"""M3 reads the approved catalog. It never writes to the database or source files."""

import json
from decimal import Decimal
from pathlib import Path
from time import perf_counter

import duckdb

from engine.analysis import rank_items, segments
from engine.quality import rows
from .curate import APPROVED_PLAN_HASH, DATABASE, OUTPUT as PREPARATION, require, verify_inputs
from .layers import ADMIN, MERCH
from .source import BOOK_HASH
from .validate_business import validate, verify_release

OUTPUT = Path("docs/business.json")
# (input, minimum invoices, minimum active months, order)
POLICIES = {
    "monetary": ("activity", 1, 1, "gross"),
    "proposed": ("activity", 3, 2, "event"),
    "frequency": ("activity", 1, 1, "frequency"),
    "relaxed": ("activity", 2, 1, "event"),
    "five_invoices": ("activity", 5, 2, "event"),
    "three_months": ("activity", 3, 3, "event"),
    "largest_day": ("activity", 3, 2, "day"),
    "non_service": ("non_service", 3, 2, "event"),
    "merchandise": ("products", 3, 2, "event"),
    "no_extremes": ("ordinary", 3, 2, "event"),
    "known_only": ("known", 3, 2, "event"),
    "leader_invoice_removed": ("challenge", 1, 1, "gross"),
}


def inputs(db):
    db.execute("""
        CREATE TEMP TABLE activity AS
        SELECT code AS item, Invoice AS event_id, "Customer ID" AS account,
               stamp::DATE AS day, month(stamp) AS period, Country AS region,
               magnitude AS amount, extreme_q3 AS tail, classification AS category,
               Description AS label, qty
        FROM q3_all
    """)
    db.execute("""
        CREATE TEMP TABLE positive AS
        SELECT code AS item, Invoice AS event_id, month(stamp) AS period,
               magnitude AS amount FROM curated
        WHERE NOT outside_q3 AND NOT invalid_time AND NOT marked
          AND NOT invalid_code AND price_gbp>0 AND qty>0
    """)
    for name, condition in {"non_service": f"category<>'{ADMIN}'",
                            "products": f"category='{MERCH}'",
                            "ordinary": "NOT tail", "known": "account IS NOT NULL"}.items():
        db.execute(f"CREATE TEMP VIEW {name} AS SELECT * FROM activity WHERE {condition}")
    # D007 removes the winning code's largest contributing invoice across all codes.
    db.execute("""
        CREATE TEMP VIEW challenge AS
        WITH leader AS (
            SELECT item FROM activity GROUP BY item ORDER BY sum(amount) DESC,item LIMIT 1
        ), biggest AS (
            SELECT event_id FROM activity JOIN leader USING(item)
            GROUP BY event_id ORDER BY sum(amount) DESC,event_id LIMIT 1
        )
        SELECT * FROM activity WHERE event_id NOT IN (SELECT event_id FROM biggest)
    """)


def calculate(db):
    inputs(db)
    metrics = {group: segments(db, "activity", dims) for group, dims in {
        "quarter": (), "codes": ("item",), "months": ("period",),
        "classes": ("category",), "mix": ("period", "category"),
        "geography": ("region",), "code_months": ("item", "period"),
    }.items()}
    metrics["positive"] = rows(db, """
        SELECT item, sum(amount) AS gross, count(*) AS lines,
               count(DISTINCT event_id) AS events FROM positive GROUP BY 1 ORDER BY 1
    """)
    metrics["labels"] = rows(db, """
        SELECT item, category, list(DISTINCT label ORDER BY label) AS descriptions
        FROM activity GROUP BY item,category ORDER BY item
    """)
    metrics["signs"] = rows(db, """
        SELECT sign(qty) AS direction, count(*) AS lines, sum(amount) AS gross
        FROM activity GROUP BY 1 ORDER BY 1
    """)
    metrics["ranks"] = {key: rank_items(db, *args) for key, args in POLICIES.items()}
    return metrics


def ratio(a, b):
    return round(float(a / b), 9) if a is not None and b else None


def publish(data, controls):
    ranks = data["ranks"]
    panels = {}
    total = data["quarter"][0]["gross"]
    selected = {v["item"] for v in ranks["proposed"][:5]}
    focus = set()
    for name, ranking in ranks.items():
        first = [v["item"] for v in ranking[:5]]
        focus.update(first)
        value = sum(v["gross"] for v in ranking[:5])
        panels[name] = {"criteria": POLICIES[name], "qualifying_codes": len(ranking),
                        "top_five": first, "common_with_proposed": len(selected.intersection(first)),
                        "qualifying_lines": sum(v["lines"] for v in ranking),
                        "qualifying_gbp": sum(v["gross"] for v in ranking),
                        "top_five_gbp_in_scope": value,
                        "top_five_share_of_baseline": ratio(value, total)}
    positions = {key: {r["item"]: i for i, r in enumerate(rank, 1)} for key, rank in ranks.items()}
    positive = {r["item"]: r for r in data["positive"]}
    labels = {r["item"]: r for r in data["labels"]}
    items = []
    for r in data["codes"]:
        code = r["item"]
        if code not in focus:
            continue
        p = positive.get(code, {"lines": 0, "events": 0, "gross": Decimal(0)})
        items.append({**r, **labels[code], "positive": p, "share": ratio(r["gross"], total),
                      "intensity": ratio(r["gross"], p["gross"]),
                      "event_share": ratio(r["largest_event"], r["gross"]),
                      "day_share": ratio(r["largest_day"], r["gross"]),
                      "known_share": ratio(r["largest_known"], r["gross"]-r["unknown_gross"]),
                      "ranks": {k: pos.get(code) for k, pos in positions.items()}})
    return {"period": "2011-Q3", "currency": "GBP", "source_sha256": BOOK_HASH,
            "policy": controls["policy_sha256"], "validation": "SQL and Python matched",
            "rankings": panels, "candidates": items,
            "code_months": [v for v in data["code_months"] if v["item"] in focus],
            **{k: data[k] for k in ("quarter", "classes", "months", "mix", "geography", "signs")}}


def run(*, database=DATABASE):
    controls = json.loads(PREPARATION.read_text(encoding="utf-8"))
    require(controls["plan_sha256"] == APPROVED_PLAN_HASH, "Unrecognized M2.3 plan")
    verify_inputs(controls)
    with duckdb.connect(str(database), read_only=True) as db:
        db.execute("SET threads=1")
        data = calculate(db)
    validate(data, controls)
    evidence = publish(data, controls)
    verify_release(data, evidence)
    verify_inputs(controls)
    return evidence


if __name__ == "__main__":
    start = perf_counter()
    evidence = run()
    OUTPUT.write_text(json.dumps(evidence, default=str, indent=2, allow_nan=False) + "\n",
                      encoding="utf-8")
    print(f"Validated Q3 business evidence in {perf_counter()-start:.3f}s")
