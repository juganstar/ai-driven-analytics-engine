from dataclasses import replace
import json

import duckdb
import pytest

from cases.layers import POLICY, approved_policy
from engine.clean import ReviewRequired, Rule, apply, pair_query, verify_pairs


@pytest.fixture
def db():
    with duckdb.connect() as con:
        con.execute("""CREATE TABLE observations AS SELECT * FROM (VALUES
            ('A',1,1,'X',NULL,10), ('A',2,2,'X',NULL,10), ('A',3,3,'Y','?',90000),
            ('B',1,4,'Y','?',90000), ('B',2,5,'X',NULL,10), ('B',3,6,'X',NULL,10)
        ) t(origin,position,id,kind,note,amount)""")
        yield con


PAIRS = Rule("pairs", "1", "fixture-approved", pair_query(
    "observations", ["kind", "note", "amount"], "origin", "position", "id", "A", "B", "true"),
    lookup=True)
HISTORY = Rule("once_only", "1", "fixture-approved",
               "SELECT * FROM observations WHERE id NOT IN (SELECT copy_id FROM pairs)", "observations")


def execute(db, steps=(PAIRS, HISTORY), preview=False):
    return apply(db, steps, (PAIRS, HISTORY), protected=["observations"], amount="amount",
                 dry_run=preview, check=lambda con, report: verify_pairs(con, "pairs", 3))


def test_preview_preserves_lineage_and_repeats(db):
    expected = db.sql("SELECT * FROM observations ORDER BY id").fetchall()
    preview = execute(db, preview=True)
    assert db.sql("SHOW TABLES").fetchall() == [("observations",)]
    assert execute(db) == preview == execute(db)
    assert preview["rules"]["once_only"]["after"] == {"rows": 3, "value": 90020}
    assert db.sql("SELECT retained_id,copy_id,occurrence FROM pairs ORDER BY 1").fetchall() == [
        (1, 5, 1), (2, 6, 2), (3, 4, 1)]
    assert db.sql("SELECT id,note,amount FROM once_only ORDER BY id").fetchall() == [
        (1, None, 10), (2, None, 10), (3, "?", 90000)]
    assert db.sql("SELECT * FROM observations ORDER BY id").fetchall() == expected


@pytest.mark.parametrize("change", [{"version": "2"}, {"approval": ""}, {"name": "observations"},
                                    {"query": "SELECT * FROM observations WHERE false"}])
def test_unapproved_rejected_before_first_step(db, change):
    with pytest.raises(PermissionError):
        execute(db, (PAIRS, replace(HISTORY, **change)))
    assert db.sql("SHOW TABLES").fetchall() == [("observations",)]


@pytest.mark.parametrize("query", ["DELETE FROM observations", "SELECT 1; DELETE FROM observations"])
def test_mutation_rejected_even_in_registry(db, query):
    bad = replace(HISTORY, query=query)
    with pytest.raises(PermissionError):
        apply(db, [bad], [bad], protected=["observations"])
    assert db.sql("SELECT count(*) FROM observations").fetchall() == [(6,)]


def test_asymmetric_overlap_never_published(db):
    db.execute("INSERT INTO observations VALUES ('B',4,7,'X',NULL,10)")
    with pytest.raises(ReviewRequired, match="Overlap"):
        execute(db)
    assert db.sql("SHOW TABLES").fetchall() == [("observations",)]
    assert db.sql("SELECT count(*) FROM observations").fetchall() == [(7,)]


def test_unreviewed_configuration_rejected(tmp_path):
    changed = json.loads(POLICY.read_text())
    changed["minimum_positive_invoices"] = 1
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(changed))
    with pytest.raises(PermissionError):
        approved_policy(path)
