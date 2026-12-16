"""Rebuild local governed views or preview the identical plan in memory."""

import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path
from time import perf_counter

import duckdb

from engine.clean import ReviewRequired, apply, authorize, fingerprint, verify_pairs
from engine.ingest import sha256
from engine.profile import profile, quote, summary
from engine.quality import rate, rows
from .layers import (ADMIN, AMBIG, APPROVED_DIGEST, LOW, MERCH, SCOPE, TYPED_KEY,
                     approved_policy, plan)
from .report import REPORT, verify
from .retail import EXPECTED, IDENTIFIERS, retail_checks
from .source import ARCHIVE, BOOK, BOOK_HASH, MANIFEST, TABLE, ZIP_HASH

DATABASE = TABLE.with_name("analytics.duckdb")
OUTPUT = Path("docs/preparation.json")
APPROVED = plan(approved_policy())
APPROVED_PLAN_HASH = "b3336ae4bdedbfb18b49bc690dcb30627105fa6fe3da7ac2d17712758a7873de"


def require(condition, message):
    if not condition:
        raise ReviewRequired(message)


def verify_inputs(meta):
    require(sha256(BOOK) == BOOK_HASH and sha256(ARCHIVE) == ZIP_HASH and
            sha256(TABLE) == meta["parquet_sha256"], "Source changed. Review before preparation.")


def quality(db, name):
    """Same full population on both sides. Retain the original anomaly thresholds."""
    cols = list(EXPECTED)
    populated = ", ".join(f"count({quote(c)})" for c in cols)
    invalid = " + ".join(f"countif(__type_{i} NOT IN {tuple(['null', *tags])})"
                         for i, tags in enumerate(EXPECTED.values()))
    counts = db.execute(f"""
        SELECT count(*), count(DISTINCT __id), {invalid}, countif(repeat_candidate),
               countif(sign_exception), countif(magnitude_iqr), countif(extreme_q3),
               countif(eligible), sum(magnitude) FILTER (WHERE eligible), {populated}
        FROM {quote(name)}
    """).fetchall()[0]
    n, ids, errors, repeat, sign, anomalous, extreme, eligible, value, *present = counts
    cells = sum(present)
    return {
        "lines": n, "unique_ids": ids, "missing_cells": n*len(cols)-cells,
        "completeness": rate(cells, n*len(cols)),
        "column_completeness": {c: rate(k, n) for c, k in zip(cols, present)},
        "type_validity": rate(cells-errors, cells), "repeat_candidates": rate(repeat, n),
        "sign_exceptions": rate(sign, n), "magnitude_iqr": rate(anomalous, n),
        "extreme_q3": rate(extreme, eligible), "q3_lines": eligible, "q3_gbp": value,
        "quarantined": rate(0, n), "corrected_cells": rate(0, n*len(cols)),
        "preservation": rate(ids, 1067371), "open_register_ids": [f"A{i}" for i in range(1,8)],
    }


def controls(db, rules, baseline, meta, config):
    verify_pairs(db, "overlap_pairs", 22523)
    verify(db, meta)
    pair_control = summary(db, f"""
        SELECT count(*) AS scoped, countif(paired_id IS NULL) AS unmatched,
               countif(historical_copy) AS suppressed,
               sum(qty*price_gbp) FILTER (WHERE historical_copy) AS signed_gbp,
               sum(magnitude) FILTER (WHERE historical_copy) AS absolute_gbp,
               countif(eligible) AS q3_intersection
        FROM curated WHERE {SCOPE}
    """)
    require(tuple(pair_control.values()) == (45046, 0, 22523, Decimal("377488.45"),
                                             Decimal("500216.85"), 0), "Overlap controls differ")
    # Prove equality of the full typed source tuple at every ID, including nulls.
    original = ", ".join("r."+v for v in TYPED_KEY.split(", "))
    derived = ", ".join("c."+v for v in TYPED_KEY.split(", "))
    mismatches = db.execute(f"""
        SELECT count(*) FROM records r FULL JOIN curated c USING (__id)
        WHERE r.__id IS NULL OR c.__id IS NULL OR
              row(r.__sheet,r.__row,{original}) IS DISTINCT FROM row(c.__sheet,c.__row,{derived})
    """).fetchall()[0][0]
    require(mismatches == 0, "Original values or lineage changed")
    before, after = quality(db, "profiled"), quality(db, "curated")
    require(before == after and before["lines"] == before["unique_ids"] == 1067371,
            "Full population changed")
    for field, info in baseline["profile"]["columns"].items():
        require(before["column_completeness"][field]["numerator"] == 1067371-info["missing"],
                "Column counts differ from M1")
    reference = json.loads(Path("docs/extended.json").read_text(encoding="utf-8"))
    for metric in ("completeness", "type_validity", "repeat_candidates", "sign_exceptions",
                   "magnitude_iqr", "preservation"):
        require(after[metric] == reference["indicators"][metric], "M2.2 indicator mismatch: "+metric)
    expected = reference["sensitivity"]["scenarios"]
    for view, scenario in [("q3_all","baseline"), ("q3_merchandise","supported_products"),
                           ("q3_non_service","without_service")]:
        result, target = rules[view]["after"], expected[scenario]
        require((result["rows"], result["value"]) == (target["lines"], Decimal(target["total"])),
                "Q3 regression mismatch: "+view)
    require((after["q3_lines"], after["q3_gbp"]) == (2158, Decimal("131157.38"))
            and rules["q3_merchandise"]["after"] == {"rows": 1977, "value": Decimal("50707.97")}
            and rules["historical"]["after"]["rows"] == 1044848, "Approved controls differ")
    classes = rows(db, """
        SELECT classification, count(*) AS lines, count(DISTINCT code) AS codes,
               sum(magnitude) AS gbp FROM q3_all GROUP BY 1 ORDER BY 1
    """)
    require({c["classification"] for c in classes} == {MERCH, ADMIN, AMBIG, LOW},
            "Unexpected or absent class")
    for label, amount in [("q3_service", "50900.83"), ("q3_uncertain", "29548.58")]:
        require(rules[label]["after"]["value"] == Decimal(amount), "Class amount differs")
    for name in ("rows", "value"):
        require(sum(rules[v]["after"][name] for v in
                    ("q3_merchandise","q3_uncertain","q3_service")) == rules["q3_all"]["after"][name],
                "Q3 partition mismatch")
    for code, label in config["required_fee_label"].items():
        require(db.execute("""SELECT count(*) FROM classification_evidence
                   WHERE code=? AND label=? AND classification=?""",
                           [code,label,ADMIN]).fetchall() == [(1,)], "Fee label needs review")
    for code in config["ambiguous_codes"]:
        require(db.execute("""SELECT count(*) FROM classification_evidence
                   WHERE code=? AND classification=?""", [code,AMBIG]).fetchall() == [(1,)],
                "Ambiguous code needs review")
    require(rules["historical"]["excluded_rows"] == 22523 and
            rules["historical"]["excluded_value"] == pair_control["absolute_gbp"],
            "Historical exclusion differs")
    sensitivity = summary(db, """
        SELECT countif(missing_customer) AS missing_lines,
               sum(magnitude) FILTER (WHERE missing_customer) AS missing_gbp,
               sum(magnitude) FILTER (WHERE extreme_q3) AS extreme_gbp,
               sum(magnitude) FILTER (WHERE classification<> 'SUPPORTED_MERCHANDISE') AS other_gbp,
               countif(repeat_candidate) AS repeated_lines
        FROM q3_all
    """)
    for key, scenario in [("missing_gbp", "known_customer"), ("extreme_gbp", "without_extremes"),
                          ("other_gbp", "supported_products")]:
        require(sensitivity[key] == -Decimal(expected[scenario]["delta"]), "Sensitivity mismatch")
        sensitivity[scenario] = rate(-sensitivity[key], after["q3_gbp"])
    sensitivity["curated_vs_profiled"] = rate(after["q3_gbp"]-before["q3_gbp"], before["q3_gbp"])
    flags = summary(db, """
        SELECT countif(missing_customer) AS missing_customer, countif(missing_description) AS missing_description,
               countif(zero_price) AS zero_price, countif(negative_price) AS negative_price,
               countif(unusual_description_type) AS unusual_description_type,
               countif(multiple_invoice_times) AS multiple_invoice_times,
               countif(multiple_customer_countries) AS multiple_customer_countries,
               countif(conflicting_description) AS conflicting_description,
               countif(quantity_iqr) AS quantity_iqr, countif(price_iqr) AS price_iqr,
               countif(invalid_time) AS invalid_time, countif(outside_q3) AS outside_q3,
               countif(not_c) AS not_c, countif(invalid_code) AS invalid_code,
               countif(invalid_units) AS invalid_units, countif(invalid_price) AS invalid_price,
               countif(eligible AND qty>0) AS eligible_positive, countif(eligible AND qty<0) AS eligible_negative
        FROM profiled
    """)
    verify_inputs(meta)
    return {"before": before, "after": after, "overlap": pair_control,
            "nonexclusive_flags": flags,
            "source_mismatches": mismatches, "classes": classes, "sensitivity": sensitivity,
            "unsupported_global_exclusions": baseline["profile"]["exact_repeats"]["beyond_first"]
                                             - pair_control["suppressed"]}


def build(dry_run=False, *, database=DATABASE):
    config = approved_policy()
    steps = plan(config)
    if fingerprint(steps) != APPROVED_PLAN_HASH:
        raise PermissionError("Changed rule plan requires review")
    authorize(steps, APPROVED, ["records"])
    baseline = json.loads(REPORT.with_suffix(".json").read_text(encoding="utf-8"))
    meta = json.loads(MANIFEST.read_text())
    verify_inputs(meta)
    with duckdb.connect(":memory:" if dry_run else str(database)) as db:
        db.execute("SET threads=1")
        db.read_parquet(str(TABLE.resolve())).create_view("records", replace=True)
        verify(db, meta)
        require(profile(db, EXPECTED, IDENTIFIERS) == baseline["profile"]
                and retail_checks(db, meta["fields"]) == baseline["retail"], "M1 profile differs")
        report = apply(db, steps, APPROVED, protected=["records"], amount="magnitude",
                       dry_run=dry_run, check=lambda con, rules: controls(
                           con, rules, baseline, meta, config))
    report.update(workbook_sha256=BOOK_HASH, parquet_sha256=meta["parquet_sha256"],
                  policy_sha256=APPROVED_DIGEST, plan_sha256=APPROVED_PLAN_HASH,
                  measure="absolute line magnitude GBP")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    report = build(args.dry_run)
    content = json.dumps(report, default=str, indent=2, allow_nan=False) + "\n"
    if args.dry_run:
        print(content)
    else:
        OUTPUT.write_text(content, encoding="utf-8")
    print(f"Validated {'preview' if args.dry_run else 'views'} in {perf_counter()-start:.3f}s",
          file=sys.stderr)
