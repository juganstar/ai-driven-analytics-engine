"""Deterministic aggregate checks over an engine snapshot. Raw columns stay untouched."""

from collections import Counter


def quote(name):
    return '"' + name.replace('"', '""') + '"'


def summary(db, sql, params=()):
    result = db.execute(sql, params)
    return dict(zip([c[0] for c in result.description], result.fetchall()[0]))


def distribution(db, expression):
    """Continuous quartiles, sample standard deviation and strict Tukey fences."""
    stats = summary(db, f"""
        SELECT count(x) AS observations, min(x) AS minimum,
               quantile_cont(x, 0.25) AS q1, median(x) AS median,
               quantile_cont(x, 0.75) AS q3, max(x) AS maximum,
               avg(x) AS mean, stddev_samp(x) AS sample_sd
        FROM (SELECT {expression} AS x FROM records)
    """)
    if stats["observations"]:
        margin = 1.5 * (stats["q3"] - stats["q1"])
        low, high = stats["q1"] - margin, stats["q3"] + margin
        stats.update(lower_fence=low, upper_fence=high)
        stats["outside_fences"] = db.execute(
            f"SELECT count(*) FROM (SELECT {expression} AS x FROM records) "
            "WHERE x < ? OR x > ?", [low, high]).fetchall()[0][0]
    return stats


def profile(db, expected=None, identifiers=()):
    """Read the records view. Expected maps column names to allowed non-null type tags."""
    expected = expected or {}
    fields = [c[0] for c in db.execute("SELECT * FROM records LIMIT 0").description
              if not c[0].startswith("__")]
    if (set(expected) | set(identifiers)) - set(fields):
        raise ValueError("Configured field absent")
    report = summary(db, """
        SELECT count(*) AS rows, count(DISTINCT __id) AS unique_source_ids FROM records
    """)
    report.update(column_count=len(fields), columns={})
    keys = []
    for i, name in enumerate(fields):
        col, tag = quote(name), f"__type_{i}"
        keys.extend([col, tag])
        counts = dict(db.execute(f"SELECT {tag}, count(*) FROM records GROUP BY 1 ORDER BY 1").fetchall())
        missing = counts.pop("null", 0)
        # Without a supplied schema use the most frequent source type as a baseline.
        families = Counter()
        for kind, n in counts.items():
            families["number" if kind in ("int", "float") else kind] += n
        inferred = families.most_common(1)[0][0] if families else "unknown"
        allowed = expected.get(name, ("int", "float") if inferred == "number" else (inferred,))
        item = {"inferred": inferred, "source_types": counts, "missing": missing,
                "allowed_types": list(allowed),
                "unexpected": sum(v for t, v in counts.items() if t not in allowed)}
        item["distinct_non_null"] = db.execute(
            f"SELECT count(DISTINCT ({tag}, {col})) FROM records WHERE {col} IS NOT NULL"
        ).fetchall()[0][0]
        if name not in identifiers:
            if counts.keys() & set(allowed) & {"int", "float"}:
                item["numeric"] = distribution(
                    db, f"CASE WHEN {tag} IN ('int','float') THEN CAST({col} AS DOUBLE) END")
            if counts.keys() & set(allowed) & {"date", "datetime"}:
                item["dates"] = summary(db, f"""
                    SELECT min({col}) AS minimum, max({col}) AS maximum
                    FROM records WHERE {tag} IN ('date','datetime')
                """)
        report["columns"][name] = item
    report["exact_repeats"] = summary(db, f"""
        WITH groups AS (
          SELECT count(*) AS n, count(DISTINCT __sheet) AS sheets
          FROM records GROUP BY {', '.join(keys)} HAVING count(*) > 1
        )
        SELECT count(*) AS repeated_groups, coalesce(sum(n), 0) AS rows_in_groups,
               coalesce(sum(n-1), 0) AS beyond_first,
               count(*) FILTER (WHERE sheets > 1) AS groups_across_sheets
        FROM groups
    """)
    return report
