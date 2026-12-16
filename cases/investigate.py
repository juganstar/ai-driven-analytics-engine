"""Read-only M2.1 diagnostics on the approved two-sheet snapshot."""

import json
from pathlib import Path

import duckdb

from engine.ingest import sha256
from engine.profile import summary
from .report import REPORT, verify
from .retail import retail_checks
from .source import ARCHIVE, BOOK, BOOK_HASH, MANIFEST, TABLE, ZIP_HASH

OUTPUT = Path("docs/investigation.json")


def compare(db, sheets):
    """Count occurrences per sheet, keeping every decoded field and type in the key."""
    left, right = sheets
    db.execute("""
        CREATE TEMP TABLE frequency AS
        SELECT * EXCLUDE (__id, __sheet, __row),
               count(*) FILTER (WHERE __sheet = ?) AS a,
               count(*) FILTER (WHERE __sheet = ?) AS b
        FROM records GROUP BY ALL
    """, [left, right])
    start, end = db.execute("""
        SELECT max(start_at), min(end_at) FROM (
            SELECT min(InvoiceDate) start_at, max(InvoiceDate) end_at
            FROM records GROUP BY __sheet
        )
    """).fetchall()[0]
    db.execute("""
        CREATE TEMP TABLE shared_window AS
        SELECT * FROM frequency WHERE InvoiceDate BETWEEN ? AND ?
    """, [start, end])
    totals = summary(db, """
        SELECT sum(a+b) AS source_lines, count(*) FILTER (WHERE a*b > 0) AS shared_groups,
               sum(least(a,b)) AS paired_occurrences,
               sum(a+b-1) AS all_excess_occurrences,
               sum(greatest(a,b)-1) AS excess_beyond_pairing,
               count(*) FILTER (WHERE a+b > 1 AND a*b = 0) AS single_sheet_repeat_groups,
               sum(a+b) FILTER (WHERE a*b > 0) AS shared_lines,
               count(*) FILTER (WHERE a*b > 0 AND
                   InvoiceDate >= '2011-07-01' AND InvoiceDate < '2011-10-01') AS shared_q3_groups
        FROM frequency
    """)
    window = summary(db, """
        SELECT sum(a) AS first_lines, sum(b) AS second_lines,
               count(*) FILTER (WHERE a <> b) AS unequal_groups,
               count(*) FILTER (WHERE a*b = 0) AS one_sided_groups,
               sum(abs(a-b)) AS unmatched_lines,
               count(DISTINCT (__type_0, Invoice)) AS invoices,
               count(DISTINCT (__type_0, Invoice)) FILTER (WHERE a <> b) AS unequal_invoices,
               sum(least(a,b) * Quantity::BIGINT * Price::DECIMAL(18,6)) AS paired_signed_gbp,
               sum(least(a,b) * abs(Quantity::BIGINT * Price::DECIMAL(18,6))) AS paired_absolute_gbp
        FROM shared_window
    """)
    window.update(start=start, end=end)
    window["frequencies"] = [
        {"first": a, "second": b, "groups": n}
        for a, b, n in db.execute("""
            SELECT a,b,count(*) FROM shared_window GROUP BY a,b ORDER BY a,b
        """).fetchall()
    ]
    window["by_day"] = [
        {"day": day, "first": a, "second": b, "shared_groups": n, "unmatched": diff}
        for day, a, b, n, diff in db.execute("""
            SELECT left(InvoiceDate,10), sum(a), sum(b), count(*) FILTER (WHERE a*b>0),
                   sum(abs(a-b)) FROM shared_window GROUP BY 1 ORDER BY 1
        """).fetchall()
    ]
    return {"whole_workbook": totals, "window": window}


def context(db, p99):
    """Measure co-occurrence of M1 signals without changing eligibility or input rows."""
    db.execute("""
        CREATE TEMP VIEW review AS
        SELECT a.*, r.Description IS NULL AS missing_description,
               regexp_full_match(code, '[^0-9]+') AS digit_free,
               r.Invoice, r.__type_0, r.__type_2 <> 'str' AND r.Description IS NOT NULL AS nontext,
               lower(trim(r.Description)) = 'manual' AS manual_label,
               regexp_matches(lower(r.Description),
                   '(^|[^a-z])(postage|carriage|fees?|commission|discount|charges?|adjustments?)([^a-z]|$)')
                   AS service_term
        FROM activity a JOIN records r USING (__id)
    """)
    signals = {
        "positive_c": "marked AND qty > 0",
        "negative_other": "NOT marked AND qty < 0",
        "zero_price": "price_gbp = 0",
        "negative_price": "price_gbp < 0",
        "missing_customer": "missing_customer",
        "missing_description": "missing_description",
        "nontext_description": "nontext",
        "digit_free": "digit_free",
        "q3_eligible": "eligible",
        "q3_above_p99": "eligible AND magnitude::DOUBLE > ?",
    }
    result = {}
    for name, condition in signals.items():
        result[name] = summary(db, f"""
            SELECT count(*) AS lines, count(DISTINCT (__type_0, Invoice)) AS invoices,
                   count(*) FILTER (WHERE missing_customer) AS missing_customer,
                   count(*) FILTER (WHERE missing_description) AS missing_description,
                   count(*) FILTER (WHERE price_gbp = 0) AS zero_price,
                   count(*) FILTER (WHERE digit_free) AS digit_free,
                   count(*) FILTER (WHERE digit_free AND manual_label) AS digit_free_manual,
                   count(*) FILTER (WHERE digit_free AND service_term) AS digit_free_service_term,
                   count(*) FILTER (WHERE digit_free AND missing_customer) AS digit_free_no_customer,
                   count(*) FILTER (WHERE eligible) AS q3_eligible
            FROM review WHERE {condition}
        """, [p99] if "?" in condition else [])
    result["q3_repeat_sensitivity"] = summary(db, """
        WITH eligible_counts AS (
            SELECT r.* EXCLUDE (__id, __sheet, __row), v.magnitude, count(*) AS n
            FROM records r JOIN review v USING (__id) WHERE v.eligible GROUP BY ALL
        )
        SELECT sum(n) AS lines, count(*) FILTER (WHERE n>1) AS repeated_groups,
               sum(n-1) AS beyond_first, sum((n-1)*magnitude) AS beyond_first_gbp
        FROM eligible_counts
    """)
    return result


def investigate():
    baseline = json.loads(REPORT.with_suffix(".json").read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    digest = sha256(TABLE)
    if (sha256(BOOK) != BOOK_HASH or sha256(ARCHIVE) != ZIP_HASH
            or digest != manifest["parquet_sha256"]):
        raise ValueError("Source or snapshot mismatch")
    with duckdb.connect() as db:
        db.execute("SET threads = 1")
        db.read_parquet(str(TABLE)).create_view("records")
        verify(db, manifest)
        evidence = compare(db, manifest["sheets"])
        totals = evidence["whole_workbook"]
        if totals["shared_groups"] != baseline["profile"]["exact_repeats"]["groups_across_sheets"]:
            raise ValueError("Repeat count differs from M1")
        checks = retail_checks(db, manifest["fields"])
        if checks != baseline["retail"]:
            raise ValueError("Retail checks differ from M1")
        evidence["signals"] = context(db, checks["eligible_q3_magnitude"]["p99_gbp"])
        evidence["workbook_sha256"] = BOOK_HASH
    return evidence


if __name__ == "__main__":
    OUTPUT.write_text(json.dumps(investigate(), default=str, indent=2) + "\n", encoding="utf-8")
