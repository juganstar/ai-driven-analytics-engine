from datetime import datetime

import duckdb
import pytest
from openpyxl import Workbook

from cases.retail import EXPECTED, IDENTIFIERS, retail_checks
from engine.ingest import ingest
from engine.profile import profile


def run_case(tmp_path, rows):
    book = Workbook()
    book.active.append(list(EXPECTED))
    for row in rows:
        book.active.append(row)
    source, table = tmp_path / "sample.xlsx", tmp_path / "sample.parquet"
    book.save(source)
    ingest(source, table)
    with duckdb.connect() as db:
        db.read_parquet(str(table)).create_view("records")
        base = profile(db, EXPECTED, IDENTIFIERS)
        case = retail_checks(db, base["columns"])
        assert db.execute("SELECT count(*) FROM activity").fetchall() == [(len(rows),)]
        return base, case


def test_review_signals_and_boundaries(tmp_path):
    start, end = datetime(2011, 7, 1), datetime(2011, 10, 1)
    base, case = run_case(tmp_path, [
        [" c1", "TEST", None, -1, start, 10, None, "demo"],
        ["C2", 2, 123, 2, start, 10, 123, "demo"],
        ["C3", 3, "x", -2, end, 100, 123, "demo"],
        [4, 4, "x", -1, end, 0, 123, "demo"],
        [5, 5, "x", 0, end, -1, 123, "demo"],
        [None, 6, "x", "2", "unknown", "5", 123, "demo"],
    ])
    assert case["c_prefix"] == 3
    assert case["c_positive"] == case["other_negative"] == case["unknown_prefix"] == 1
    assert case["zero_quantity"] == case["negative_price"] == case["zero_price"] == 1
    assert case["missing_customer"] == case["no_digit_codes"] == case["no_digit_lines"] == 1
    assert case["all_line_magnitude"]["n"] == 5
    assert case["eligible_q3_magnitude"]["n"] == 2
    assert case["eligible_q3_magnitude"]["p99_gbp"] == pytest.approx(19.9)
    assert case["eligible_q3_magnitude"]["above_p99"] == 1
    assert [m["lines"] for m in case["months_to_review"]] == [2, 0, 0, 3]
    for field in ("Description", "Quantity", "InvoiceDate", "Price"):
        assert base["columns"][field]["unexpected"] == 1
    for field in IDENTIFIERS:
        assert "numeric" not in base["columns"][field]


def test_equal_threshold_and_empty_scope(tmp_path):
    row = [1, 2, "demo", 1, datetime(2010, 1, 1), 1.25, 3, "demo"]
    _, case = run_case(tmp_path, [row, row])
    assert case["all_line_magnitude"]["above_p99"] == 0
    assert case["eligible_q3_magnitude"]["p99_gbp"] is None


def test_guard_price_precision(tmp_path):
    with pytest.raises(ValueError, match="precision"):
        run_case(tmp_path, [[1, 2, "demo", 1, datetime(2011, 8, 1), 1.1234567, 3, "demo"]])
