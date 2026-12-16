from datetime import datetime

import duckdb
import pytest
from openpyxl import Workbook

from engine.ingest import ingest, sha256
from engine.profile import profile


def workbook(path, sheets):
    book = Workbook()
    book.remove(book.active)
    for name, rows in sheets.items():
        sheet = book.create_sheet(name)
        for row in rows:
            sheet.append(row)
    book.save(path)


def test_non_retail_lineage_and_typed_repeats(tmp_path):
    source, table = tmp_path / "weather.xlsx", tmp_path / "derived.parquet"
    header = ["Station", "Reading", "Time"]
    row = ["demo", 1, datetime(2020, 3, 5)]
    workbook(source, {"East": [header, row, [None, None, None], row],
                      "West": [header, row, ["demo", "1", row[2]]]})
    digest = sha256(source)
    for run in range(2):
        metadata = ingest(source, table, batch_size=1)
        assert metadata["sheets"] == {"East": 3, "West": 2}
        assert sha256(source) == digest
        with duckdb.connect() as db:
            db.read_parquet(str(table)).create_view("records")
            ids = db.sql("SELECT __id FROM records ORDER BY __sheet, __row").fetchall()
            assert ids == [(f"{digest}:{s}:{n}",) for s, n in
                           [("East", 2), ("East", 3), ("East", 4), ("West", 2), ("West", 3)]]
            report = profile(db)
            assert report["rows"] == report["unique_source_ids"] == 5
            assert report["column_count"] == 3
            assert report["exact_repeats"] == {
                "repeated_groups": 1, "rows_in_groups": 3, "beyond_first": 2,
                "groups_across_sheets": 1}
            reading = report["columns"]["Reading"]
            assert reading["unexpected"] == reading["missing"] == 1
            assert reading["distinct_non_null"] == 2
            assert reading["numeric"]["observations"] == 3
            assert report["columns"]["Time"]["dates"]["minimum"] == row[2].isoformat()


def test_numeric_outliers_and_nulls(tmp_path):
    source, table = tmp_path / "lab.xlsx", tmp_path / "lab.parquet"
    workbook(source, {"Lab": [["x", "flag"], *[[i, None] for i in [1, 2, 3, 4, 100]]]})
    # Ensure Excel stores the trailing column via its header.
    ingest(source, table)
    with duckdb.connect() as db:
        db.read_parquet(str(table)).create_view("records")
        columns = profile(db)["columns"]
        assert columns["flag"]["missing"] == 5
        assert columns["flag"]["distinct_non_null"] == 0
        stats = columns["x"]["numeric"]
        assert [stats[k] for k in ("minimum", "q1", "median", "q3", "maximum")] == [1, 2, 3, 4, 100]
        assert stats["outside_fences"] == 1
        assert stats["mean"] == 22


def test_formula_and_error_preserved(tmp_path):
    source, table = tmp_path / "types.xlsx", tmp_path / "types.parquet"
    workbook(source, {"Lab": [["value"], ["=2+2"], ["#DIV/0!"]]})
    ingest(source, table)
    with duckdb.connect() as db:
        db.read_parquet(str(table)).create_view("records")
        assert profile(db, {"value": ("int",)})["columns"]["value"]["unexpected"] == 2
        assert db.sql("SELECT value, __type_0 FROM records ORDER BY __row").fetchall() == [
            ("=2+2", "formula"), ("#DIV/0!", "error")]


@pytest.mark.parametrize("sheets", [{"A": [["x", "X"]]}, {"A": [["x"]], "B": [["y"]]},
                                     {"A": [["__id"]]}])
def test_bad_headers_fail_closed(tmp_path, sheets):
    source, table = tmp_path / "ambiguous.xlsx", tmp_path / "out.parquet"
    workbook(source, sheets)
    with pytest.raises(ValueError):
        ingest(source, table)
    assert not table.exists()
