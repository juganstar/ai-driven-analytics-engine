"""Read rectangular XLSX sheets without inferring or replacing mixed cell values."""

import hashlib
from pathlib import Path
from time import perf_counter

import duckdb
from openpyxl import load_workbook


def sha256(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encode(cell):
    """Keep the decoded value and its type separately, including formulas and errors."""
    value = cell.value
    if value is None:
        return None, "null"
    if cell.data_type in ("e", "f"):
        return str(value), {"e": "error", "f": "formula"}[cell.data_type]
    if hasattr(value, "isoformat"):
        return value.isoformat(), type(value).__name__
    return str(value), type(value).__name__


def ingest(path, destination, batch_size=25000):
    """Write a derived Parquet snapshot. Require a common, unique header on row one."""
    import pandas as pd

    start = perf_counter()
    path, destination = Path(path), Path(destination)
    digest = sha256(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if path.resolve() == destination.resolve():
        raise ValueError("Source cannot be the destination")
    book = load_workbook(path, read_only=True, data_only=False)
    sheets = {}
    fields = None
    try:
        with duckdb.connect() as db:
            for sheet in book.worksheets:
                rows = sheet.iter_rows()
                header = [cell.value for cell in next(rows, [])]
                if not header or any(not isinstance(h, str) or not h or h.startswith("__")
                                     for h in header):
                    raise ValueError("Missing or reserved header")
                if len({h.casefold() for h in header}) != len(header):
                    raise ValueError("Ambiguous header")
                if fields is None:
                    fields = header
                    names = ["__sheet", "__row", "__id", *fields,
                             *(f"__type_{i}" for i in range(len(fields)))]
                    # Explicit storage types prevent inference from an all-null first batch.
                    schema = ", ".join('"' + n.replace('"', '""') + '" ' +
                                       ("BIGINT" if n == "__row" else "VARCHAR") for n in names)
                    db.execute(f"CREATE TABLE snapshot ({schema})")
                elif header != fields:
                    raise ValueError("Worksheet headers differ")

                batch = []
                count = 0
                for number, row in enumerate(rows, start=2):
                    values, types = zip(*(encode(cell) for cell in row))
                    batch.append((sheet.title, number, f"{digest}:{sheet.title}:{number}",
                                  *values, *types))
                    count += 1
                    if len(batch) == batch_size:
                        db.append("snapshot", pd.DataFrame(batch, columns=names, dtype=object))
                        batch.clear()
                if batch:
                    db.append("snapshot", pd.DataFrame(batch, columns=names, dtype=object))
                sheets[sheet.title] = count
            if sha256(path) != digest:
                raise ValueError("Workbook changed during ingestion")
            db.table("snapshot").order("__sheet, __row").write_parquet(str(destination))
    finally:
        book.close()
    return {"sha256": digest, "fields": fields, "sheets": sheets,
            "ingest_seconds": round(perf_counter() - start, 3)}
