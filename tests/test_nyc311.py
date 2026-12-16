"""Intake contract only. All payloads here are synthetic."""
from hashlib import sha256
import json

import duckdb
import pytest

from cases.nyc311 import source


def fixture(folder, records):
    receipt = json.loads(source.PIN.read_text(encoding="utf-8"))["receipt"]
    receipt["count_before"] = receipt["count_after"] = len(records)
    receipt["pages"] = receipt["pages"][:1]
    page = receipt["pages"][0]
    content = json.dumps(records).encode()
    page.update(bytes=len(content), sha256=sha256(content).hexdigest())
    (folder / page["file"]).write_bytes(content)
    (folder / "receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
    return receipt


def test_transport_and_adapter(tmp_path):
    stamp = "2025-01-31T23:59:59.999"
    row = {"unique_key": "0001", "created_date": stamp, "descriptor": ""}
    receipt = fixture(tmp_path, [row, row, {"created_date": stamp}])
    transfer = source.inspect_transfer(tmp_path)
    assert transfer["records"] == 3
    with duckdb.connect() as db:
        source.register_pages(db, tmp_path, receipt)
        result = db.execute("""SELECT __id, __row, unique_key, created_date, descriptor,
                               __type_0, __type_6 FROM records ORDER BY __row""")
        rows = result.fetchall()
        assert len({r[0] for r in rows}) == 3
        assert rows[0][1:] == (1, "0001", stamp, "", "str", "str")
        assert rows[1][1:] == (2, "0001", stamp, "", "str", "str")
        assert rows[2][1:] == (3, None, stamp, None, "null", "null")
    with pytest.raises(ValueError, match="owner review"):
        source.verify(tmp_path)


@pytest.mark.parametrize("record, message", [
    ({"created_date": "2025-02-01T00:00:00.000"}, "Outside"),
    ({"created_date": "2025-01-01T00:00:00.000", "incident_address": "test"}, "Unexpected field"),
])
def test_reject_out_of_scope(tmp_path, record, message):
    fixture(tmp_path, [record])
    with pytest.raises(ValueError, match=message):
        source.inspect_transfer(tmp_path)


def test_tampering(tmp_path):
    receipt = fixture(tmp_path, [{"created_date": "2025-01-01T00:00:00.000"}])
    (tmp_path / receipt["pages"][0]["file"]).write_bytes(b"[]")
    with pytest.raises(ValueError, match="Transfer mismatch"):
        source.inspect_transfer(tmp_path)
