import json
from decimal import Decimal

import duckdb
import pytest

from cases.business import DATABASE, OUTPUT, calculate, ratio, run
from cases.validate_business import verify_rankings, Event
from engine.analysis import rank_items, segments


@pytest.fixture
def stream():
    with duckdb.connect() as db:
        db.execute("""CREATE TABLE observations AS SELECT * FROM (VALUES
            ('A','e1',NULL,1,1,'west',2.50,false),
            ('A','e1',NULL,1,1,'west',2.50,false),
            ('A','e2','u',1,1,'east',3.00,false),
            ('A','e3','u',2,2,'east',2.00,false),
            ('B','e4',NULL,1,1,'west',10.00,true)
        ) t(item,event_id,account,day,period,region,amount,tail)""")
        yield db


def test_concentration_counts_whole_events_and_keeps_unknowns_separate(stream):
    a, b = segments(stream, "observations", ["item"])
    assert (a["lines"], a["events"], a["days"], a["periods"]) == (4,3,2,2)
    assert a["largest_event"] == a["residual"] == 5
    assert a["largest_day"] == 8
    assert a["known_accounts"] == 1 and a["unknown_lines"] == 2
    assert a["largest_known"] == 5 and a["leading_region"] == "east"
    assert b["largest_known"] is None and b["known_accounts"] == 0
    assert b["residual"] == 0 and b["extremes"] == 1


def test_ties_small_groups_and_empty_shortlists(stream):
    ranked = rank_items(stream, "observations")
    assert [r["item"] for r in ranked] == ["A", "B"]
    assert [r["item"] for r in rank_items(stream, "observations", 3, 2, "event")] == ["A"]
    assert rank_items(stream, "observations", 4, 2) == []
    with pytest.raises(ValueError):
        rank_items(stream, "observations", 0, 1)


def test_undefined_ratio_is_not_zero():
    assert ratio(Decimal("7"), 0) is None
    assert ratio(1, None) is None
    assert ratio(None, 1) is None
    assert ratio(0, 3) == 0
    assert ratio(Decimal("3"), Decimal("2")) == 1.5


def test_leader_invoice_tie_is_removed_across_codes():
    with duckdb.connect() as db:
        db.execute("""CREATE TABLE q3_all AS SELECT * FROM (VALUES
            ('A','e2','a',5),('A','e1','a',5),('B','e1','b',3),('C','e3','c',2)
        ) x(code,Invoice,Description,magnitude)
        CROSS JOIN (SELECT NULL AS "Customer ID",'X' AS Country,DATE '2011-07-01' AS stamp,
                   'AMBIGUOUS' AS classification,false AS extreme_q3, -1 AS qty)""")
        db.execute("""CREATE TABLE curated AS SELECT *,false AS outside_q3,
                    false AS invalid_time,true AS marked,false AS invalid_code,1 AS price_gbp
                    FROM q3_all""")
        actual = calculate(db)["ranks"]["leader_invoice_removed"]
        assert [(r["item"], r["gross"]) for r in actual] == [("A",5),("C",2)]
        events = [Event(code, inv, None, 1, 7, "X", value, False, "AMBIGUOUS", code, -1)
                  for code,inv,value in [("A","e2",5),("A","e1",5),("B","e1",3),("C","e3",2)]]
        verify_rankings(events, {"leader_invoice_removed": actual})
        with pytest.raises(ValueError, match="mismatch"):
            verify_rankings(events, {"leader_invoice_removed": actual[::-1]})


@pytest.mark.skipif(not DATABASE.exists(), reason="Run cases.curate to verify real business results")
def test_published_analysis():
    report = run()
    assert json.loads(json.dumps(report, default=str)) == json.loads(OUTPUT.read_text(encoding="utf-8"))
    assert report["quarter"][0]["gross"] == Decimal("131157.38")
    assert report["rankings"]["proposed"]["top_five"] == ["AMAZONFEE", "M", "D", "71477", "22423"]
