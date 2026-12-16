"""Aggregate diagnostics over a case-supplied relation. No updates or row exports."""

from .profile import quote, summary


def rate(numerator, denominator):
    """Keep the population explicit. An empty denominator never implies perfect quality."""
    return {"numerator": numerator, "denominator": denominator,
            "fraction": numerator / denominator if denominator else None}


def scenarios(db, table, category, event, amount, treatments):
    """Compare trusted SQL predicates against one population, without persisting subsets."""
    c, e, v = map(quote, (category, event, amount))
    result = {}
    for name, condition in treatments.items():
        groups = rows(db, f"""
            WITH events AS (
                SELECT {c} AS item, {e} AS event_key, count(*) AS n, sum({v}) AS subtotal
                FROM {quote(table)} WHERE {condition} GROUP BY 1,2
            )
            SELECT item, sum(n) AS lines, count(*) AS events, sum(subtotal) AS amount,
                   max(subtotal) AS largest_event
            FROM events GROUP BY item ORDER BY amount DESC, item
        """)
        total = sum(g["amount"] for g in groups)
        for rank, g in enumerate(groups, 1):
            g["rank"] = rank
            g["share"] = float(g["amount"]/total) if total else None
        result[name] = dict(lines=sum(g["lines"] for g in groups), total=total,
                            top_five_share=sum(g["share"] for g in groups[:5]) if total else None,
                            groups=groups)
    return result


def rows(db, sql):
    cur = db.execute(sql)
    names = [c[0] for c in cur.description]
    return [dict(zip(names, row)) for row in cur.fetchall()]


def segment(db, table, dimension, targets):
    """Call only with publishable strata. Counts retain null dimension groups."""
    metrics = ", ".join(f"count(*) FILTER (WHERE {quote(c)} IS NULL) AS {quote(c)}"
                        for c in targets)
    return rows(db, f"""SELECT {quote(dimension)} AS stratum, count(*) AS n, {metrics}
                        FROM {quote(table)} GROUP BY 1 ORDER BY n DESC, stratum""")


def rule(db, table, predicate):
    """Trusted SQL predicate denoting a candidate violation. Null means not assessable."""
    return summary(db, f"""
        SELECT count(*) AS population, count(flag) AS assessed,
               count(*) FILTER (WHERE flag) AS flagged
        FROM (SELECT ({predicate}) AS flag FROM {quote(table)})
    """)


def dependency(db, table, determinant, dependent, period):
    """Test one candidate. Do not equate missing values with observed alternatives."""
    x, y, t = map(quote, (determinant, dependent, period))
    source = f"SELECT {x} AS k, {y} AS v, {t} AS t FROM {quote(table)}"
    base = f"""
        WITH pairs AS ({source}), per_key AS (
            SELECT k, count(*) AS n, count(v) AS known, count(DISTINCT v) AS variants
            FROM pairs WHERE k IS NOT NULL GROUP BY k
        )
    """
    result = summary(db, base + """
        SELECT count(*) AS keys, count(*) FILTER (WHERE known>0) AS assessable,
               count(*) FILTER (WHERE known>0 AND known<n) AS mixed_missing,
               count(*) FILTER (WHERE variants>1) AS conflicts,
               coalesce(sum(known) FILTER (WHERE variants>1),0) AS conflicting_population,
               (SELECT count(*) FROM pairs WHERE k IS NULL OR v IS NULL) AS incomplete_rows
        FROM per_key
    """)
    result["monthly"] = rows(db, base + """
        , local_counts AS (
            SELECT t, k, count(DISTINCT v) AS local_variants, max(variants) AS across
            FROM pairs JOIN per_key USING (k) WHERE v IS NOT NULL GROUP BY t,k
        )
        SELECT t AS period, count(*) AS keys,
               count(*) FILTER (WHERE across>1) AS affected,
               count(*) FILTER (WHERE local_variants>1) AS within_period
        FROM local_counts GROUP BY 1 ORDER BY 1
    """)
    return result


def discover(db, table, candidates, period):
    """Rank explicitly scoped candidate dependencies by conflict fraction."""
    results = {f"{x} -> {y}": dependency(db, table, x, y, period) for x, y in candidates}
    return dict(sorted(results.items(), key=lambda pair:
                       pair[1]["conflicts"] / pair[1]["assessable"]
                       if pair[1]["assessable"] else float("inf")))


def gaps(db, table, stamp):
    """Observed calendar days missing between observations, without a trading calendar."""
    return rows(db, f"""
        WITH days AS (SELECT DISTINCT {quote(stamp)}::DATE AS d FROM {quote(table)}),
        spans AS (SELECT lag(d) OVER (ORDER BY d) AS previous_day, d FROM days)
        SELECT previous_day+1 AS first_absent, d-1 AS last_absent, d-previous_day-1 AS days
        FROM spans WHERE d-previous_day>1 ORDER BY days DESC, d
    """)


def rolling(db, table, period, metric, history=6):
    """Compare with prior observed periods only. Caller verifies period continuity."""
    if history < 3:
        raise ValueError("Insufficient history")
    return rows(db, f"""
        WITH points AS (SELECT {quote(period)} AS t, {quote(metric)}::DOUBLE AS x
                        FROM {quote(table)}),
        prior AS (
            SELECT t, x, count(x) OVER w AS n, median(x) OVER w AS center,
                   mad(x) OVER w AS spread, lag(x) OVER (ORDER BY t) AS previous
            FROM points WINDOW w AS (ORDER BY t ROWS BETWEEN {int(history)} PRECEDING AND 1 PRECEDING)
        )
        SELECT t AS period, x, previous, x-previous AS delta, center, spread,
               CASE WHEN n={int(history)} AND spread>0 THEN
                    abs(x-center)*0.67448975/spread END AS score
        FROM prior ORDER BY t
    """)


def outliers(db, table, metric, group, minimum=20):
    """Compare global and conditional screens. Small samples and flat scales abstain."""
    if minimum < 3:
        raise ValueError("Minimum group size must be at least three")
    return summary(db, f"""
        WITH obs AS (
            SELECT {quote(metric)}::DOUBLE AS x, {quote(group)} AS g FROM {quote(table)}
        ), full_stats AS (
            SELECT count(x) AS n, median(x) AS m, mad(x) AS s,
                   quantile_cont(x, .25) AS q1, quantile_cont(x,.75) AS q3,
                   quantile_cont(x,.01) AS p01, quantile_cont(x,.99) AS p99 FROM obs
        ), by_group AS (
            SELECT g, count(x) AS gn, median(x) AS gm, mad(x) AS gs,
                   quantile_cont(x,.25) AS l, quantile_cont(x,.75) AS h
            FROM obs WHERE g IS NOT NULL GROUP BY g
        ), flags AS (
            SELECT *, CASE WHEN q3>q1 AND n>={minimum}
                     THEN x<q1-1.5*(q3-q1) OR x>q3+1.5*(q3-q1) END AS i,
                CASE WHEN s>0 AND n>={minimum} THEN abs(x-m)*0.67448975/s>3.5 END AS z,
                CASE WHEN gn>={minimum} AND h>l THEN x<l-1.5*(h-l) OR x>h+1.5*(h-l) END AS gi,
                CASE WHEN gn>={minimum} AND gs>0 THEN abs(x-gm)*0.67448975/gs>3.5 END AS gz
            FROM obs LEFT JOIN by_group USING(g) CROSS JOIN full_stats
        )
        SELECT count(x) AS observations, count(*)-count(x) AS missing,
               max(m) AS median, max(s) AS mad, max(p01) AS p01, max(p99) AS p99,
               count(i) AS iqr_assessed, countif(i) AS iqr_flags, count(z) AS mad_assessed,
               countif(z) AS mad_flags, countif(n>=100 AND (x<p01 OR x>p99)) AS tail_flags,
               countif(n>=100 AND x IS NOT NULL) AS tail_assessed,
               countif(x IS NOT NULL AND (gn IS NULL OR gn<{minimum})) AS small_or_unknown,
               countif(x IS NOT NULL AND gn>={minimum} AND gs=0) AS zero_group_mad,
               count(gi) AS group_iqr_assessed, countif(gi) AS group_iqr_flags,
               count(gz) AS group_mad_assessed, countif(gz) AS group_mad_flags,
               countif(i AND gi) AS both_iqr, countif(NOT i AND gi) AS group_only_iqr,
               countif(i AND NOT gi) AS global_only_iqr
        FROM flags
    """)
