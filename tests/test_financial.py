"""Validate published sensitivity totals from original Excel cells without DuckDB."""

import json
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from statistics import quantiles

import pytest
from openpyxl import load_workbook

from cases.extended import OUTPUT
from cases.source import BOOK, BOOK_HASH
from engine.ingest import sha256


@pytest.mark.skipif(not BOOK.exists(), reason="Original workbook required")
def test_decimal_replay():
    report = json.loads(OUTPUT.read_text(encoding="utf-8"))
    assert sha256(BOOK) == BOOK_HASH == report["workbook_sha256"]
    book = load_workbook(BOOK, read_only=True)
    support = defaultdict(set)
    labels = defaultdict(set)
    seen = set()
    eligible = []
    signed, absolute = Counter(), Counter()
    try:
        for sheet in book.worksheets:
            for row in sheet.iter_rows(min_row=2, values_only=True):
                inv, stock, desc, qty, stamp, price, customer, _ = row
                value = Decimal(str(price)) * qty
                signed[customer is None] += value
                absolute[customer is None] += abs(value)
                if not datetime(2011, 1, 1) <= stamp < datetime(2011, 10, 1):
                    continue
                code = str(stock).strip() if stock is not None else ""
                label = str(desc).strip().upper()
                if not str(inv).strip().upper().startswith("C"):
                    if qty > 0 and price > 0:
                        support[code, label].add(inv)
                elif stamp.month >= 7 and code and qty and price > 0:
                    key = tuple((type(x), x) for x in row)
                    eligible.append((code, inv, abs(value), customer is not None, key not in seen))
                    labels[code].add(label)
                    seen.add(key)
    finally:
        book.close()

    for item in report["missingness"]["impact"]:
        assert signed[item["missing_customer"]] == Decimal(item["signed_gbp"])
        assert absolute[item["missing_customer"]] == Decimal(item["absolute_gbp"])
    cut = quantiles([v[2] for v in eligible], n=100, method="inclusive")[-1]
    assert cut == Decimal("971.703")
    data = report["sensitivity"]
    codes = {entry["code"]: entry for entry in data["codes"]}
    assert codes.keys() == labels.keys()
    for code, names in labels.items():
        assert codes[code]["support"] == len(support[code, min(names)])
    # Independent mapping from the reviewed labels for this frozen quarter.
    services = {"AMAZONFEE", "BANK CHARGES", "CRUK", "D", "POST", "23444", "23574"}
    for scenario, published in data["scenarios"].items():
        totals = Counter()
        invoices = defaultdict(Counter)
        n = 0
        for code, inv, amount, known, first in eligible:
            merchandise = (code not in services and code not in {"M", "S"}
                           and len(labels[code]) == 1 and len(support[code, min(labels[code])]) >= 5)
            include = {
                "baseline": True, "overlap_once": True, "without_service": code not in services,
                "supported_products": merchandise, "without_extremes": amount <= cut,
                "known_customer": known, "global_distinct": first,
                "support_ten": merchandise and len(support[code, min(labels[code])]) >= 10,
            }
            if include[scenario]:
                n += 1
                totals[code] += amount
                invoices[code][inv] += amount
        order = sorted(totals, key=lambda k: (-totals[k], k))
        assert n == published["lines"]
        assert sum(totals.values()) == Decimal(published["total"])
        assert order[:5] == published["top_five"]
        assert set(order) == {k for k, v in codes.items() if scenario in v["ranks"]}
        for rank, code in enumerate(order, 1):
            entry = codes[code]
            expected = entry.get("amounts", {}).get(scenario, entry["amount"])
            assert totals[code] == Decimal(expected)
            assert rank == entry["ranks"][scenario]
            if scenario == "baseline":
                assert len(invoices[code]) == entry["events"]
                assert max(invoices[code].values()) == Decimal(entry["largest_event"])
