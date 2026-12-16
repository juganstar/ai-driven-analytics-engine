"""Provisional evidence labels for sensitivity only. No classification is written to records."""

from engine.quality import rows, scenarios

SERVICE = ("AMAZON FEE", "DISCOUNT", "BANK CHARGES", "CRUK COMMISSION", "POSTAGE",
           "NEXT DAY CARRIAGE", "PACKING CHARGE")
TREATMENTS = {
    "baseline": "true",
    "without_service": "proposal <> 'service'",
    "supported_products": "proposal = 'merchandise'",
    "without_extremes": "NOT extreme",
    "known_customer": "NOT missing_customer",
    "global_distinct": "occurrence = 1",
    "overlap_once": "NOT historical_copy",
    "support_ten": "proposal = 'merchandise' AND support >= 10",
}


def label_query(threshold="$1"):
    """Reusable case evidence for the frozen Q3 population."""
    return f"""
        WITH labels AS (
            SELECT code, list(DISTINCT description ORDER BY description) AS descriptions,
                   count(DISTINCT upper(trim(description))) AS variants,
                   min(upper(trim(description))) AS label,
                   countif(magnitude::DOUBLE>{threshold}) AS extremes, countif(missing_customer) AS unknown
            FROM facts WHERE eligible GROUP BY code
        ), support AS (
            SELECT l.code, count(DISTINCT f.invoice) AS positive_invoices
            FROM labels l JOIN facts f ON l.code=f.code AND l.label=upper(trim(f.description))
            WHERE NOT marked AND qty>0 AND price_gbp>0
                AND stamp >= '2011-01-01' AND stamp < '2011-10-01' GROUP BY l.code
        )
        SELECT * FROM labels LEFT JOIN support USING(code)
    """


def sensitivity(db, p99):
    # Candidate labels are at code level. D007's eligibility is unchanged.
    db.execute(f"""
        CREATE TEMP TABLE evidence AS
        SELECT *, CASE WHEN variants<>1 THEN 'ambiguous'
                       WHEN label IN (SELECT unnest($2)) THEN 'service'
                       WHEN NOT regexp_matches(code,'[0-9]') OR label IN ('SAMPLES','MANUAL')
                         OR coalesce(positive_invoices,0)<5 OR NOT regexp_matches(label,'[A-Z]')
                         THEN 'ambiguous'
                       ELSE 'merchandise' END AS proposal
        FROM ({label_query()})
    """, [p99, list(SERVICE)])
    db.execute("""
        CREATE TEMP TABLE population AS
        WITH ranked AS (
            SELECT r.* EXCLUDE (__id, __sheet, __row), r.__id,
                   row_number() OVER (PARTITION BY r.Invoice, r.StockCode, r.Description,
                     r.Quantity, r.InvoiceDate, r.Price, r."Customer ID", r.Country,
                     __type_0, __type_1, __type_2, __type_3, __type_4, __type_5, __type_6, __type_7
                     ORDER BY r.__sheet, r.__row) AS occurrence
            FROM records r WHERE r.__id IN (SELECT __id FROM facts WHERE eligible)
        )
        SELECT f.code, f.invoice, f.magnitude, f.missing_customer, e.proposal, r.occurrence,
               coalesce(e.positive_invoices,0) AS support,
               f.magnitude::DOUBLE > ? AS extreme,
               f.__sheet='Year 2010-2011' AND f.stamp BETWEEN '2010-12-01 08:26:00'
                    AND '2010-12-09 20:01:00' AS historical_copy
        FROM facts f JOIN ranked r USING (__id) JOIN evidence e ON e.code=f.code
    """, [p99])
    results = scenarios(db, "population", "code", "invoice", "magnitude", TREATMENTS)
    by_code = {g["code"]: g for g in rows(db, """
        SELECT code, descriptions, proposal, coalesce(positive_invoices,0) AS support,
               extremes, unknown FROM evidence ORDER BY code
    """)}
    for label, result in results.items():
        groups = result.pop("groups")
        result["top_five"] = [g["item"] for g in groups[:5]]
        result["delta"] = result["total"] - results["baseline"]["total"]
        for g in groups:
            entry = by_code[g["item"]]
            entry.setdefault("ranks", {})[label] = g["rank"]
            if label in ("known_customer", "without_extremes", "global_distinct"):
                entry.setdefault("amounts", {})[label] = g["amount"]
            if label == "baseline":
                entry.update(g)
    return {
        "intersections": rows(db, """
            SELECT proposal, missing_customer, extreme, count(*) AS lines,
                   sum(magnitude) AS gbp FROM population GROUP BY ALL ORDER BY 1,2,3
        """),
        "scenarios": results,
        "classes": rows(db, """SELECT proposal,count(*) AS lines,count(DISTINCT code) AS codes,
            sum(magnitude) AS gbp,countif(extreme) AS extremes FROM population GROUP BY 1 ORDER BY 1"""),
        "codes": sorted(by_code.values(), key=lambda entry: entry["rank"]),
    }
