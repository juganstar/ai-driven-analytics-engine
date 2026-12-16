"""Online Retail II configuration. All flags are for review only."""

from engine.profile import summary

EXPECTED = {
    "Invoice": ("int", "str"),
    "StockCode": ("int", "str"),
    "Description": ("str",),
    "Quantity": ("int",),
    "InvoiceDate": ("datetime",),
    "Price": ("int", "float"),
    "Customer ID": ("int", "str"),
    "Country": ("str",),
}
IDENTIFIERS = ("Invoice", "StockCode", "Customer ID")


def activity_query(include_source=False):
    # Keep original values and create a typed projection only for supported tags.
    columns = "*" if include_source else "__id, __sheet"
    return f"""
        WITH typed AS (
            SELECT {columns}, "Customer ID" IS NULL AS missing_customer,
                   CASE WHEN __type_0 IN ('int','str') AND trim(Invoice) <> ''
                        THEN starts_with(upper(trim(Invoice)), 'C') END AS marked,
                   CASE WHEN __type_1 IN ('int','str') THEN trim(StockCode) END AS code,
                   CASE WHEN __type_3 = 'int' THEN Quantity::BIGINT END AS qty,
                   CASE WHEN __type_4 = 'datetime' THEN InvoiceDate::TIMESTAMP END AS stamp,
                   CASE WHEN __type_5 IN ('int','float') THEN Price::DECIMAL(18,6) END AS price_gbp
            FROM records
        )
        SELECT *, abs(qty * price_gbp) AS magnitude,
               marked AND stamp >= '2011-07-01' AND stamp < '2011-10-01'
               AND code <> '' AND qty <> 0 AND price_gbp > 0 AS eligible
        FROM typed
    """


def retail_checks(db, fields):
    if list(fields) != list(EXPECTED):
        raise ValueError("Check workbook column order before applying retail rules")
    db.execute("CREATE OR REPLACE TEMP VIEW activity AS " + activity_query())
    # Abort instead of silently rounding an unseen price precision.
    if db.execute("""
        SELECT count(*) FROM records WHERE __type_5 IN ('int','float')
        AND Price::DECIMAL(18,6)::DOUBLE <> Price::DOUBLE
    """).fetchall()[0][0]:
        raise ValueError("Unrepresented price precision")
    result = summary(db, """
        SELECT count(*) FILTER (WHERE marked) AS c_prefix,
               count(*) FILTER (WHERE NOT marked) AS other_prefix,
               count(*) FILTER (WHERE marked IS NULL) AS unknown_prefix,
               count(*) FILTER (WHERE marked AND qty < 0) AS c_negative,
               count(*) FILTER (WHERE marked AND qty > 0) AS c_positive,
               count(*) FILTER (WHERE NOT marked AND qty < 0) AS other_negative,
               count(*) FILTER (WHERE NOT marked AND qty > 0) AS other_positive,
               count(*) FILTER (WHERE qty = 0) AS zero_quantity,
               count(*) FILTER (WHERE price_gbp = 0) AS zero_price,
               count(*) FILTER (WHERE price_gbp < 0) AS negative_price,
               count(*) FILTER (WHERE missing_customer) AS missing_customer,
               count(*) FILTER (WHERE regexp_full_match(code, '[^0-9]+')) AS no_digit_lines,
               count(DISTINCT code) FILTER (WHERE regexp_full_match(code, '[^0-9]+'))
                  AS no_digit_codes
        FROM activity
    """)
    for label, scope in [("all_line_magnitude", "true"), ("eligible_q3_magnitude", "eligible")]:
        result[label] = summary(db, f"""
            WITH population AS (SELECT magnitude FROM activity WHERE {scope}),
            threshold AS (SELECT quantile_cont(magnitude::DOUBLE, 0.99) AS p99 FROM population)
            SELECT count(magnitude) AS n, max(magnitude)::DOUBLE AS max_gbp,
                   (SELECT p99 FROM threshold) AS p99_gbp,
                   count(*) FILTER (WHERE magnitude::DOUBLE > (SELECT p99 FROM threshold))
                     AS above_p99
            FROM population
        """)
    result["sheet_dates"] = {
        sheet: [lo, hi] for sheet, lo, hi in db.execute("""
            SELECT __sheet, min(stamp)::VARCHAR, max(stamp)::VARCHAR
            FROM activity GROUP BY 1 ORDER BY 1
        """).fetchall()
    }
    # Calendar boundaries only. Absence of business on a date does not prove a gap.
    result["months_to_review"] = [
        {"month": month, "first": lo, "last": hi, "lines": count}
        for month, lo, hi, count in db.execute("""
            WITH months AS (
                SELECT unnest(generate_series(date_trunc('month', min(stamp)),
                    date_trunc('month', max(stamp)), INTERVAL 1 MONTH)) AS m FROM activity
            )
            SELECT strftime(m, '%Y-%m'), min(stamp)::DATE::VARCHAR,
                   max(stamp)::DATE::VARCHAR, count(stamp)
            FROM months LEFT JOIN activity ON date_trunc('month', stamp) = m
            GROUP BY m HAVING count(stamp) = 0 OR min(stamp)::DATE > m::DATE
                         OR max(stamp)::DATE < last_day(m) ORDER BY m
        """).fetchall()
    ]
    return result
