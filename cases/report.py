"""Check the frozen retail snapshot and write aggregate-only evidence."""

import json
from pathlib import Path
from time import perf_counter

import duckdb

from engine.ingest import sha256
from engine.profile import profile
from .retail import EXPECTED, IDENTIFIERS, retail_checks
from .source import ARCHIVE, BOOK, BOOK_HASH, MANIFEST, PUBLISHED, TABLE, ZIP_HASH

REPORT = Path("docs/quality")


def verify(db, manifest):
    if manifest["sha256"] != BOOK_HASH:
        raise ValueError("Unexpected manifest source")
    checks = db.execute("""
        SELECT __sheet, count(*), count(DISTINCT __row), min(__row), max(__row),
               count(*) FILTER (WHERE __id IS DISTINCT FROM
                   concat(?, ':', __sheet, ':', __row))
        FROM records GROUP BY __sheet
    """, [BOOK_HASH]).fetchall()
    if {s: n for s, n, *_ in checks} != manifest["sheets"]:
        raise ValueError("Sheet counts differ from ingestion")
    if sum(row[1] for row in checks) != PUBLISHED:
        raise ValueError("Publisher count mismatch")
    for _, n, distinct, first, last, incorrect in checks:
        if (distinct, first, last, incorrect) != (n, 2, n + 1, 0):
            raise ValueError("Lineage mismatch")


def markdown(data):
    base, case, source = data["profile"], data["retail"], data["source"]
    lines = [
        "# Online Retail II | Quality profile",
        "",
        f"{source['attribution']} · [CC BY 4.0]({source['license']}) · Derived aggregates.",
        "",
        f"**{base['rows']:,} lines**, {base['column_count']} fields and "
        f"{base['unique_source_ids']:,} verified source IDs. No rows changed or excluded.",
        "",
        "| Worksheet | Lines | Earliest | Latest |",
        "| --- | ---: | --- | --- |",
    ]
    for name, count in source["sheets"].items():
        lo, hi = case["sheet_dates"][name]
        lines.append(f"| {name} | {count:,} | {lo} | {hi} |")
    lines += ["", "## Field checks", "",
              "| Field | Source types and counts | Missing | Distinct typed values | Unexpected |",
              "| --- | --- | ---: | ---: | ---: |"]
    for field, info in base["columns"].items():
        types = ", ".join(f"{key} {n:,}" for key, n in info["source_types"].items())
        lines.append(f"| {field} | {types} | {info['missing']:,} | "
                     f"{info['distinct_non_null']:,} | {info['unexpected']:,} |")
    lines += ["", "## Numeric checks", "",
              "| Field | Minimum | Q1 | Median | Q3 | Maximum | Mean | Sample SD | Outside fences |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for field, info in base["columns"].items():
        if "numeric" in info:
            n = info["numeric"]
            lines.append(f"| {field} | {n['minimum']:,} | {n['q1']} | {n['median']} | "
                         f"{n['q3']} | {n['maximum']:,} | {n['mean']:.4f} | "
                         f"{n['sample_sd']:.4f} | {n['outside_fences']:,} |")
    d = base["exact_repeats"]
    lines += ["", "Fences extend 1.5 interquartile ranges below Q1 and above Q3. "
              "Identifier fields have no published ranges.",
              "", "## Repeated lines", "",
              f"{d['rows_in_groups']:,} lines belong to {d['repeated_groups']:,} groups "
              f"with identical decoded values and types across all eight fields. "
              f"{d['beyond_first']:,} occurrences follow the first in each group. "
              f"{d['groups_across_sheets']:,} groups span worksheets. All occurrences remain.",
              "", "## Retail checks", "",
              "| Observation | Count |", "| --- | ---: |"]
    for name, count in case.items():
        if isinstance(count, int):
            lines.append(f"| {name.replace('_', ' ')} | {count:,} |")
    lines += ["", "C means a cancellation prefix. Other means a known non-C prefix. "
              "Signs refer to quantities. Codes without digits are review candidates only.",
              "", "### Absolute line values in GBP", "",
              "| Population | Lines | Continuous P99 | Strictly above P99 | Maximum |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for label, key in [("All calculable", "all_line_magnitude"),
                       ("Q3 2011 eligible C lines", "eligible_q3_magnitude")]:
        group = case[key]
        threshold = group["p99_gbp"]
        p99 = "N/A" if threshold is None else f"{threshold:,.6f}"
        lines.append(f"| {label} | {group['n']:,} | {p99} | "
                     f"{group['above_p99']:,} | {group['max_gbp']} |")
    lines += ["", "These are screening measures of absolute quantity times price. "
              "Ties at P99 are unflagged. No inference of loss or confirmed defects.",
              "", "## Calendar months missing a boundary date", "",
              "| Month | First observed | Last observed | Lines |", "| --- | --- | --- | ---: |"]
    for month in case["months_to_review"]:
        lines.append(f"| {month['month']} | {month['first']} | {month['last']} | {month['lines']:,} |")
    lines += ["", "A non-trading day may explain a missing boundary. See the "
              "[dictionary](DATA_DICTIONARY.md) for definitions and [JSON](quality.json) for provenance."]
    return "\n".join(lines) + "\n"


def main():
    source = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if sha256(ARCHIVE) != ZIP_HASH or sha256(BOOK) != BOOK_HASH:
        raise ValueError("Source provenance changed")
    if sha256(TABLE) != source["parquet_sha256"]:
        raise ValueError("Parquet snapshot changed")
    start = perf_counter()
    with duckdb.connect() as db:
        db.execute("SET threads = 1")
        db.read_parquet(str(TABLE)).create_view("records")
        verify(db, source)
        base = profile(db, EXPECTED, IDENTIFIERS)
        case = retail_checks(db, base["columns"])
    data = {"source": source, "profile": base, "retail": case,
            "profile_seconds": round(perf_counter() - start, 3)}
    REPORT.with_suffix(".json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n",
                                           encoding="utf-8")
    REPORT.with_suffix(".md").write_text(markdown(data), encoding="utf-8")
    print(f"Verified {base['rows']:,} rows in {data['profile_seconds']} profile seconds.")


if __name__ == "__main__":
    main()
