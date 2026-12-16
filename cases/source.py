"""Acquire and verify the fixed UCI Online Retail II snapshot."""

import json
from datetime import datetime, timezone
from pathlib import Path
from shutil import copyfileobj
from urllib.request import urlopen
from zipfile import ZipFile

from engine.ingest import ingest, sha256

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
ZIP_HASH = "572e36277c2390fbfde10664750731e0a86f55e33470d91919085f0408e67bfb"
BOOK_HASH = "bcbe73b35f5b7babf197fb0cb983a11f5d9ff929078d4aa53d171b1f2df2e980"
RAW = Path("data/raw")
ARCHIVE = RAW / "retail.zip"
BOOK = RAW / "online_retail_II.xlsx"
TABLE = Path("data/derived/retail.parquet")
MANIFEST = TABLE.with_suffix(".json")
PUBLISHED = 1_067_371


def acquire():
    RAW.mkdir(parents=True, exist_ok=True)
    if not ARCHIVE.exists():
        with urlopen(URL, timeout=180) as response, ARCHIVE.open("xb") as target:
            copyfileobj(response, target)
    if sha256(ARCHIVE) != ZIP_HASH:
        raise ValueError("Unexpected archive hash. Preserve and review before proceeding.")
    with ZipFile(ARCHIVE) as archive:
        if not BOOK.exists():
            with archive.open(BOOK.name) as source, BOOK.open("xb") as target:
                copyfileobj(source, target)
    if sha256(BOOK) != BOOK_HASH:
        raise ValueError("Unexpected workbook hash")
    return {"source": URL, "attribution": "Chen, D. (2012). Online Retail II. UCI. "
            "https://doi.org/10.24432/C5CG6D", "license": "https://creativecommons.org/licenses/by/4.0/",
            "archive_modified_utc": datetime.fromtimestamp(
                ARCHIVE.stat().st_mtime, timezone.utc).isoformat(),
            "archive_bytes": ARCHIVE.stat().st_size, "archive_sha256": ZIP_HASH,
            "workbook_bytes": BOOK.stat().st_size, "published_rows": PUBLISHED}


def prepare():
    metadata = acquire()
    metadata.update(ingest(BOOK, TABLE))
    if sum(metadata["sheets"].values()) != PUBLISHED:
        raise ValueError("Row count differs from UCI")
    metadata["parquet_sha256"] = sha256(TABLE)
    MANIFEST.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    prepare()
