"""Check the published analytical populations directly against Excel."""

from collections import defaultdict
from datetime import datetime
from decimal import Decimal
import json

import duckdb
import pytest
from openpyxl import load_workbook

from cases.curate import APPROVED, DATABASE, OUTPUT
from cases.source import ARCHIVE, BOOK, BOOK_HASH, TABLE, ZIP_HASH
from engine.ingest import sha256

pytestmark = pytest.mark.skipif(not DATABASE.exists(), reason="Run cases.curate for view tests")


def test_prior_evidence_replay():
    from cases.extended import OUTPUT as evidence, run

    rebuilt = json.loads(json.dumps(run(), default=str))
    assert rebuilt == json.loads(evidence.read_text(encoding="utf-8"))


def test_view_membership_from_source():
    report = json.loads(OUTPUT.read_text(encoding="utf-8"))
    assert sha256(ARCHIVE) == ZIP_HASH and sha256(BOOK) == BOOK_HASH
    assert sha256(TABLE) == report["parquet_sha256"]
    assert {s.name: s.approval for s in APPROVED} == {
        name: item["approval"] for name, item in report["rules"].items()}
    book = load_workbook(BOOK, read_only=True)
    by_sheet = []
    support = defaultdict(set)
    eligible = {}
    labels = defaultdict(set)
    total = 0
    try:
        for sheet in book.worksheets:
            block = defaultdict(list)
            for position, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), 2):
                total += 1
                inv, stock, desc, qty, stamp, price, customer, _ = row
                if datetime(2010, 12, 1) <= stamp < datetime(2010, 12, 10):
                    key = tuple((type(x), x) for x in row)
                    block[key].append(f"{BOOK_HASH}:{sheet.title}:{position}")
                if not datetime(2011, 1, 1) <= stamp < datetime(2011, 10, 1):
                    continue
                code = str(stock).strip() if stock is not None else ""
                label = str(desc).strip().upper()
                if not str(inv).strip().upper().startswith("C"):
                    if qty > 0 and price > 0:
                        support[code, label].add(inv)
                elif stamp.month >= 7 and code and qty and price > 0:
                    uid = f"{BOOK_HASH}:{sheet.title}:{position}"
                    labels[code].add(label)
                    eligible[uid] = (code, abs(qty)*Decimal(str(price)), customer is None)
            by_sheet.append(block)
    finally:
        book.close()

    left, right = by_sheet
    assert total == 1067371
    assert len(left) == len(right) == 22202
    pairs = {(uid, other, n) for key in left
             for n, (uid, other) in enumerate(zip(left[key], right[key], strict=True), 1)}
    assert len(pairs) == 22523
    services = {"AMAZONFEE", "BANK CHARGES", "CRUK", "D", "POST", "23444", "23574"}
    populations = defaultdict(dict)
    for uid, (code, value, unknown) in eligible.items():
        if code in services:
            label = "PROVISIONAL_ADMINISTRATIVE_SERVICE"
        elif code in {"M", "S"} or len(labels[code]) > 1:
            label = "AMBIGUOUS"
        elif len(support[code, min(labels[code])]) < 5:
            label = "INSUFFICIENT_EVIDENCE"
        else:
            label = "SUPPORTED_MERCHANDISE"
        populations[label][uid] = value
    items = populations["SUPPORTED_MERCHANDISE"]
    uncertain = populations["AMBIGUOUS"] | populations["INSUFFICIENT_EVIDENCE"]
    admin = populations["PROVISIONAL_ADMINISTRATIVE_SERVICE"]
    with duckdb.connect(str(DATABASE), read_only=True) as db:
        db.execute("SET threads=1")
        actual = set(db.sql("SELECT retained_id,copy_id,occurrence FROM overlap_pairs").fetchall())
        assert len(pairs.symmetric_difference(actual)) == 0
        # The full set difference must be exactly the later copy, including repeated keys.
        absent = db.sql("SELECT __id FROM records EXCEPT ALL SELECT __id FROM historical").fetchall()
        assert len(absent) == 22523
        assert len({k[0] for k in absent} ^ {p[1] for p in pairs}) == 0
        assert db.sql("SELECT count(*),count(DISTINCT __id) FROM historical").fetchall() == [
            (1044848, 1044848)]
        assert db.sql("SELECT count(*),count(DISTINCT __id) FROM curated").fetchall() == [
            (1067371, 1067371)]
        for view, expected in {
            "q3_all": items | uncertain | admin, "q3_service": admin, "q3_merchandise": items,
            "q3_non_service": items | uncertain, "q3_uncertain": uncertain,
        }.items():
            values = db.sql(f"SELECT __id, magnitude FROM {view}").fetchall()
            assert len(values) == len(expected)
            assert len(set(values) ^ set(expected.items())) == 0
            assert sum(expected.values()) == Decimal(report["rules"][view]["after"]["value"])
        details = db.sql("""SELECT __id,classification,missing_customer,extreme_q3,
                             policy_version,policy_approval,reason FROM q3_all""").fetchall()
        assert all(uid in populations[category] and eligible[uid][2] == missing
                   and extreme == (eligible[uid][1] > Decimal("971.703"))
                   and version == "1.0.0" and approval and reason
                   for uid, category, missing, extreme, version, approval, reason in details)
        assert len(details) == 2158
        assert sum(items.values()) == Decimal("50707.97")
        assert sum(item[1] for item in eligible.values()) == Decimal("131157.38")
