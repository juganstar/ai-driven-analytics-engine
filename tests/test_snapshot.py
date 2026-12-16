"""Offline integration check when the approved local workbook is available."""

import json
from xml.parsers.expat import ParserCreate
from zipfile import ZipFile

import duckdb
import pytest

from cases.report import REPORT, verify
from cases.retail import EXPECTED, IDENTIFIERS, retail_checks
from cases.source import BOOK, BOOK_HASH, MANIFEST, TABLE
from engine.ingest import sha256
from engine.profile import profile


def xml_count(stream):
    """Count actual row elements without OpenPyXL, ignoring dimension metadata."""
    rows = 0

    def start(name, attrs):
        nonlocal rows
        if name == "row":
            rows += 1
            assert int(attrs["r"]) == rows

    parser = ParserCreate()
    parser.StartElementHandler = start
    parser.ParseFile(stream)
    return rows - 1


@pytest.mark.skipif(not TABLE.exists(), reason="Run cases.source to enable the real snapshot test")
def test_snapshot_against_xml_and_report():
    assert sha256(BOOK) == BOOK_HASH
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert sha256(TABLE) == manifest["parquet_sha256"]
    with ZipFile(BOOK) as book:
        names = sorted(n for n in book.namelist() if n.startswith("xl/worksheets/sheet")
                       and n.endswith(".xml"))
        counts = []
        for name in names:
            with book.open(name) as stream:
                counts.append(xml_count(stream))
    assert counts == list(manifest["sheets"].values()) == [525461, 541910]
    published = json.loads(REPORT.with_suffix(".json").read_text(encoding="utf-8"))
    with duckdb.connect() as db:
        db.execute("SET threads = 1")
        db.read_parquet(str(TABLE)).create_view("records")
        verify(db, manifest)
        base = profile(db, EXPECTED, IDENTIFIERS)
        case = retail_checks(db, base["columns"])
        assert base["unique_source_ids"] == base["rows"] == sum(counts)
        assert base == published["profile"]
        assert case == published["retail"]
