"""M2.2 read-only investigation. Only aggregate outputs are persisted."""

import json
from pathlib import Path

import duckdb

from engine.ingest import sha256
from engine.profile import profile, summary
from engine.quality import discover, gaps, outliers, rate, rolling, rows, rule, segment
from .report import REPORT, verify
from .retail import EXPECTED, IDENTIFIERS, retail_checks
from .sensitivity import sensitivity
from .source import ARCHIVE, BOOK, BOOK_HASH, MANIFEST, TABLE, ZIP_HASH

OUTPUT = Path("docs/extended.json")
DEPENDENCIES = [("invoice", "customer"), ("invoice", "country"), ("invoice", "stamp"),
                ("stock", "description"), ("customer", "country")]


def prepare(db):
    meta = json.loads(MANIFEST.read_text())
    baseline = json.loads(REPORT.with_suffix(".json").read_text(encoding="utf-8"))
    if (sha256(BOOK) != BOOK_HASH or sha256(ARCHIVE) != ZIP_HASH
            or sha256(TABLE) != meta["parquet_sha256"]):
        raise ValueError("Frozen snapshot changed")
    db.execute("SET threads=1")
    db.read_parquet(str(TABLE)).create_view("records")
    verify(db, meta)
    if (profile(db, EXPECTED, IDENTIFIERS) != baseline["profile"]
            or retail_checks(db, meta["fields"]) != baseline["retail"]):
        raise ValueError("M1 profile changed")
    db.execute("""
        CREATE TEMP TABLE facts AS
        SELECT a.*, r.__row, r.__type_0, r.Invoice, r.StockCode AS stock, r.Description,
               r."Customer ID" AS customer, r.Country, r.__type_2,
               strftime(stamp,'%Y-%m') AS period,
               CASE WHEN marked THEN 'C' ELSE 'other' END AS kind,
               CASE WHEN qty<0 THEN 'negative' WHEN qty<=10 THEN '0-10'
                    WHEN qty<=100 THEN '11-100' ELSE '>100' END AS units,
               CASE WHEN price_gbp<0 THEN 'negative' WHEN price_gbp=0 THEN 'zero'
                    WHEN price_gbp<=5 THEN '(0,5]' ELSE '>5' END AS prices,
               CASE WHEN magnitude=0 THEN 'zero' WHEN magnitude<=20 THEN '(0,20]'
                    WHEN magnitude<=100 THEN '(20,100]' ELSE '>100' END AS amounts
        FROM activity a JOIN records r USING (__id)
    """)
    return baseline


def history(db):
    db.execute("""
        CREATE TEMP TABLE months AS SELECT period, count(*) AS volume,
            countif(marked) AS cancellations, avg(marked::INT) AS cancel_rate,
            avg(missing_customer::INT) AS missing_rate,
            median(price_gbp) AS median_price, median(qty) AS median_qty,
            quantile_cont(price_gbp::DOUBLE,.95) AS p95_price,
            quantile_cont(qty::DOUBLE,.95) AS p95_qty
        FROM facts GROUP BY period
    """)
    return {
        "months": rows(db, "SELECT * FROM months ORDER BY period"),
        "sheets": rows(db, """SELECT __sheet, count(*) AS n, countif(marked) AS cancellations,
            median(price_gbp) AS median_price, median(qty) AS median_qty,
            avg(missing_customer::INT) AS missing_rate, avg(marked::INT) AS cancel_rate
            FROM facts GROUP BY 1 ORDER BY 1"""),
        "gaps": gaps(db, "facts", "stamp"),
        "rolling": {m: rolling(db, "months", "period", m) for m in
                    ("volume", "cancel_rate", "missing_rate", "p95_price", "p95_qty")},
        "backward_timestamps": summary(db, """
            SELECT countif(stamp < prior) AS reversals FROM (
                SELECT stamp, lag(stamp) OVER (PARTITION BY __sheet ORDER BY __row) AS prior
                FROM facts)
        """),
    }


def semantics(db):
    return {
        "date_conflicts": summary(db, """
            WITH spans AS (
                SELECT invoice, datediff('second',min(stamp),max(stamp)) AS seconds,
                       count(DISTINCT stamp::DATE) AS days FROM facts GROUP BY invoice)
            SELECT countif(days>1) AS multiple_days, max(seconds) AS max_seconds,
                   countif(seconds BETWEEN 1 AND 60) AS within_minute FROM spans
        """),
        "december_2010": rows(db, """
            SELECT (__sheet='Year 2010-2011' AND stamp<='2010-12-09 20:01:00') AS copy,
                   count(*) AS n, countif(missing_customer) AS missing,
                   avg(missing_customer::INT) AS rate
            FROM facts WHERE period='2010-12' GROUP BY 1 ORDER BY 1"""),
        "extremes": summary(db, """
            SELECT countif(abs(qty)=80995) AS largest_units,
                   countif(abs(qty)=80995 AND marked) AS largest_units_marked,
                   countif(abs(qty)=80995 AND magnitude=168469.60) AS also_max_value,
                   countif(price_gbp IN (-53594.36,38970) AND NOT regexp_matches(code,'[0-9]'))
                     AS price_endpoints_digit_free,
                   countif(price_gbp IN (-53594.36,38970)) AS price_endpoints
            FROM facts"""),
        "sign": rule(db, "facts", "(marked AND qty>=0) OR (NOT marked AND qty<=0)"),
        "invoice_mix": summary(db, """
            WITH baskets AS (
                SELECT invoice, count(*) AS n, countif(qty<0) AS neg,
                       countif(price_gbp=0) AS zeros, countif(missing_customer) AS unknowns,
                       countif(eligible) AS q3, countif(eligible AND
                          NOT regexp_matches(code,'[0-9]')) AS letters
                FROM facts GROUP BY invoice)
            SELECT count(*) AS invoices, countif(neg>0 AND neg<n) AS mixed_sign,
                   countif(zeros>0 AND zeros<n) AS mixed_zero_price,
                   countif(unknowns>0 AND unknowns<n) AS mixed_customer_presence,
                   countif(letters>0 AND letters<q3) AS mixed_q3_code_formats
            FROM baskets"""),
        "descriptions": summary(db, """
            WITH labels AS (
                SELECT stock, count(DISTINCT description) AS raw_n,
                    count(DISTINCT upper(trim(description))) AS norm_n,
                    count(DISTINCT upper(trim(description))) FILTER (WHERE price_gbp>0) AS paid_n,
                    count(DISTINCT upper(trim(description))) FILTER (WHERE eligible) AS q3_n
                FROM facts GROUP BY stock)
            SELECT countif(raw_n>1) AS multiple_raw, countif(norm_n>1) AS multiple_normalized,
                   countif(paid_n>1) AS multiple_positive_price, countif(q3_n>1) AS multiple_q3
            FROM labels"""),
        "adjustment_screen": summary(db, """
            SELECT count(*) AS negative_other, countif(price_gbp=0 AND missing_customer) AS joint,
                   countif(description IS NULL) AS missing_description,
                   countif(regexp_matches(lower(description),'damage|lost|check|adjust|stock|fault'))
                      AS adjustment_words FROM facts WHERE NOT marked AND qty<0"""),
        "digit_code_screen": summary(db, """
            SELECT count(*) AS lines, count(DISTINCT code) AS codes, countif(eligible) AS q3
            FROM facts WHERE regexp_matches(code,'[0-9]') AND
            regexp_matches(lower(trim(description)),
               '^(next day carriage|packing charge|carriage|this is a test product[.]|dotcomgiftshop gift voucher.*)$')
        """),
    }


def diagnostics(db):
    missing = {d: segment(db, "facts", d, ["customer", "description"])
               for d in ("__sheet", "period", "country", "kind", "stock", "units", "prices", "amounts")}
    # Publish a bounded stock summary instead of a large long-tail table.
    stock = missing.pop("stock")
    missing["stock_summary"] = {
        "codes": len(stock), "always_unknown": sum(g["customer"] == g["n"] for g in stock),
        "never_unknown": sum(g["customer"] == 0 for g in stock),
        "top_by_missing": sorted(stock, key=lambda g: -g["customer"])[:10],
        "top_by_absent_description": sorted(stock, key=lambda g: -g["description"])[:10],
    }
    missing["impact"] = rows(db, """
        SELECT missing_customer, count(*) AS lines, countif(marked) AS cancellations,
               sum(magnitude) AS absolute_gbp, sum(qty*price_gbp) AS signed_gbp,
               countif(eligible) AS q3, sum(magnitude) FILTER (WHERE eligible) AS q3_gbp
        FROM facts GROUP BY 1 ORDER BY 1""")
    return {"missingness": missing, "dependencies": discover(db, "facts", DEPENDENCIES, "period"),
            "history": history(db), "semantics": semantics(db),
            "outliers": {m: outliers(db, "facts", m, "stock")
                         for m in ("qty", "price_gbp", "magnitude")}}


def indicators(baseline, result):
    data = baseline["profile"]
    cells = data["rows"] * data["column_count"]
    present = cells - sum(c["missing"] for c in data["columns"].values())
    valid = present - sum(c["unexpected"] for c in data["columns"].values())
    sign = result["semantics"]["sign"]
    value = result["outliers"]["magnitude"]
    cases = result["sensitivity"]["scenarios"]
    return {
        "completeness": rate(present, cells),
        "type_validity": rate(valid, present),
        "repeat_candidates": rate(data["exact_repeats"]["rows_in_groups"], data["rows"]),
        "sign_exceptions": rate(sign["flagged"], sign["assessed"]),
        "magnitude_iqr": rate(value["iqr_flags"], value["iqr_assessed"]),
        "preservation": rate(data["unique_source_ids"], baseline["source"]["published_rows"]),
        "dependency_coverage": rate(len(result["dependencies"]), len(DEPENDENCIES)),
        "kpi_sensitivity": {name: rate(item["delta"], cases["baseline"]["total"])
                            for name, item in cases.items()},
        "flagged_gbp": {name: -cases[name]["delta"] for name in
                        ("known_customer", "without_extremes", "without_service", "global_distinct")},
    }


def save(result):
    OUTPUT.write_text(json.dumps(result, indent=2, default=str, allow_nan=False) + "\n",
                      encoding="utf-8")


def run():
    with duckdb.connect() as connection:
        baseline = prepare(connection)
        result = diagnostics(connection)
        result["sensitivity"] = sensitivity(connection, baseline["retail"]["eligible_q3_magnitude"]["p99_gbp"])
        result["workbook_sha256"] = BOOK_HASH
        result["indicators"] = indicators(baseline, result)
        return result


if __name__ == "__main__":
    save(run())
