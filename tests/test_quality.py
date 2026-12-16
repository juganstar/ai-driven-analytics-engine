"""Non-retail fixtures and explicit counterexamples to automatic cleaning."""

import duckdb
from openpyxl import Workbook

from engine.ingest import ingest
from engine.profile import profile
from engine.quality import discover, gaps, outliers, rate, rolling, rule, scenarios, segment


def test_sensor_contracts_and_missingness(tmp_path):
    book = Workbook()
    for row in [["unit", "site", "reading", "day"],
                ["A", "north", 1, "2024-01-01"], ["A", "south", None, "2024-01-01"],
                ["A", "north", "bad", "2024-01-04"], ["B", None, 4, "2024-01-04"]]:
        book.active.append(row)
    path, table = tmp_path / "input.xlsx", tmp_path / "snapshot.parquet"
    book.save(path)
    ingest(path, table)
    with duckdb.connect() as db:
        db.read_parquet(str(table)).create_view("records")
        data = profile(db, {"reading": ["int"]})
        assert data["columns"]["reading"]["unexpected"] == 1
        assert segment(db, "records", "unit", ["reading"])[0]["reading"] == 1
        assert gaps(db, "records", "day")[0]["days"] == 2
        test = rule(db, "records", "unit='A' AND site='south'")
        assert test == {"population": 4, "assessed": 4, "flagged": 1}
        fd = discover(db, "records", [("unit", "site")], "day")["unit -> site"]
        assert fd["conflicts"] == fd["assessable"] == fd["incomplete_rows"] == 1
        assert fd["monthly"][0]["within_period"] == 1
        assert db.sql("SELECT count(*) FROM records").fetchall() == [(4,)]


def test_extreme_is_a_candidate_not_an_error():
    with duckdb.connect() as db:
        db.execute("CREATE TABLE lab (site VARCHAR, reading INTEGER)")
        # Valid calibration spike, flat instrument, a small group and a missing value.
        db.executemany("INSERT INTO lab VALUES (?,?)",
                       [("A", i % 5) for i in range(100)] + [("A", 500), ("A", None)] +
                       [("B", 3)] * 20 + [("C", 1000)])
        r = outliers(db, "lab", "reading", "site")
        assert r["missing"] == r["small_or_unknown"] == 1
        assert r["zero_group_mad"] == 20
        assert r["group_mad_assessed"] == 101
        assert r["group_mad_flags"] == r["group_iqr_flags"] == 1
        assert r["iqr_flags"] == 2
        assert db.sql("SELECT count(*) FROM lab").fetchall() == [(123,)]
        assert rate(0, 0)["fraction"] is None


def test_rolling_no_lookahead_and_flat_baseline():
    with duckdb.connect() as db:
        db.execute("CREATE TABLE points AS SELECT * FROM (VALUES (1,1),(2,1),(3,1),"
                   "(4,2),(5,3),(6,100)) t(t,x)")
        result = rolling(db, "points", "t", "x", 3)
        assert result[3]["score"] is None
        assert result[-1]["center"] == 2
        assert result[-1]["score"] > 3.5


def test_known_copy_vs_intentional_repeat_and_uncertain_event():
    with duckdb.connect() as db:
        db.execute("""CREATE TABLE events AS SELECT * FROM (VALUES
            ('A',1,5,false), ('A',1,5,false), ('A',1,5,true), ('B',2,1,NULL)
        ) t(item,event_id,amount,is_copy)""")
        r = scenarios(db, "events", "item", "event_id", "amount",
                      {"all": "true", "confirmed_only": "is_copy IS NOT TRUE", "empty": "false"})
        assert r["all"]["lines"] == 4
        assert r["confirmed_only"]["total"] == 11
        assert r["confirmed_only"]["groups"][0]["largest_event"] == 10
        assert r["empty"]["top_five_share"] is None
        assert db.sql("SELECT sum(amount) FROM events").fetchall() == [(16,)]


def test_service_word_alone_cannot_decide():
    from cases.sensitivity import SERVICE
    assert "NEXT DAY CARRIAGE" in SERVICE
    assert "FRENCH CARRIAGE LANTERN" not in SERVICE
    assert "MANUAL" not in SERVICE
