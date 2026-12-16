"""Check evidence without building a cleaned dataset."""

import json
from datetime import datetime

import duckdb
import pytest
from openpyxl import Workbook

from cases.investigate import OUTPUT, compare, investigate
from cases.retail import EXPECTED
from cases.source import TABLE
from engine.ingest import ingest


def test_partial_overlap_and_asymmetric_multiplicity(tmp_path):
    book = Workbook()
    book.remove(book.active)
    row = [1, 2, None, -1, datetime(2010, 12, 1), 2, None, "demo"]
    for title, variants in [("A", [1, 1, 2]), ("B", [1, "2"])]:
        sheet = book.create_sheet(title)
        sheet.append(list(EXPECTED))
        for invoice in variants:
            sheet.append([invoice, *row[1:]])
    source, table = tmp_path / "example.xlsx", tmp_path / "example.parquet"
    book.save(source)
    metadata = ingest(source, table)
    with duckdb.connect() as db:
        db.read_parquet(str(table)).create_view("records")
        data = compare(db, metadata["sheets"])
        assert db.sql("SELECT count(*) FROM records").fetchall() == [(5,)]
    assert data["whole_workbook"]["shared_groups"] == 1
    assert data["whole_workbook"]["paired_occurrences"] == 1
    window = data["window"]
    assert window["unequal_groups"] == 3
    assert window["one_sided_groups"] == 2
    assert window["unmatched_lines"] == 3
    assert window["unequal_invoices"] == 3
    assert window["paired_signed_gbp"] == -2


@pytest.mark.skipif(not TABLE.exists(), reason="Local snapshot required")
def test_aggregate_evidence():
    data = investigate()
    assert json.loads(json.dumps(data, default=str)) == json.loads(OUTPUT.read_text(encoding="utf-8"))
    totals = data["whole_workbook"]
    window = data["window"]
    assert totals["shared_lines"] == 2 * totals["paired_occurrences"] == 45046
    assert totals["shared_q3_groups"] == window["unmatched_lines"] == 0
    assert sum(day["shared_groups"] for day in window["by_day"]) == totals["shared_groups"]
    assert sum(g["first"] * g["groups"] for g in window["frequencies"]) == 22523
    assert totals["all_excess_occurrences"] == (
        totals["paired_occurrences"] + totals["excess_beyond_pairing"])
    signals = data["signals"]
    assert signals["q3_repeat_sensitivity"]["lines"] == signals["q3_eligible"]["lines"] == 2158
    assert signals["negative_other"]["zero_price"] == signals["negative_other"]["lines"]
    assert signals["q3_above_p99"]["invoices"] == signals["q3_above_p99"]["lines"] == 22
