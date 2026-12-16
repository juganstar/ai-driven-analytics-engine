"""Cross-check M2.1 using workbook cells directly, independent of Parquet and SQL."""

from collections import Counter
from datetime import datetime

import pytest
from openpyxl import load_workbook

from cases.source import BOOK, BOOK_HASH
from engine.ingest import sha256


@pytest.mark.skipif(not BOOK.exists(), reason="Local workbook required")
def test_original_workbook_overlap():
    assert sha256(BOOK) == BOOK_HASH
    book = load_workbook(BOOK, read_only=True)
    try:
        blocks = []
        for sheet in book.worksheets:
            block = []
            for row in sheet.iter_rows(min_row=2, values_only=True):
                if datetime(2010, 12, 1) <= row[4] < datetime(2010, 12, 10):
                    block.append(tuple((type(v).__name__, v) for v in row))
            blocks.append(block)
    finally:
        book.close()

    left, right = blocks
    counts = Counter(left)
    # Boolean checks avoid printing source rows in failure messages.
    assert len(left) == len(right) == 22523
    assert len(counts) == 22202
    assert sum((counts - Counter(right)).values()) == 0
    assert Counter(counts.values()) == {1: 21906, 2: 273, 3: 22, 5: 1}
    assert len({row[0] for row in left}) == 1088
    assert sum(a != b for a, b in zip(left, right)) == 3551
