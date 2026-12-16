"""Approval-gated analytical projections. The registry is trusted project code."""

import json
from dataclasses import asdict, dataclass
from hashlib import sha256

import duckdb

from .profile import quote, summary


class ReviewRequired(ValueError):
    """Inputs or controls no longer support an approved treatment."""


@dataclass(frozen=True)
class Rule:
    name: str
    version: str
    approval: str
    query: str
    parent: str = ""
    lookup: bool = False


def fingerprint(plan):
    payload = json.dumps([asdict(rule) for rule in plan], sort_keys=True)
    return sha256(payload.encode()).hexdigest()


def authorize(plan, approved, protected):
    """Approve exact definitions, including version, query, target and parent."""
    names = {name.casefold() for name in protected}
    for step in plan:
        if (step not in approved or not step.approval.strip() or not step.version.strip()
                or not step.name.strip() or step.name.casefold() in names):
            raise PermissionError("Unapproved or protected transformation")
        statements = duckdb.extract_statements(step.query)
        if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
            raise PermissionError("Only a single registered SELECT is permitted")
        names.add(step.name.casefold())


def pair_query(table, keys, source, position, identity, first, second, scope):
    """Return one pair per exact typed key and deterministic ordinal, including mismatches.

    Scope is a developer-authored predicate. Input IDs and positions must be unique
    within their source. A third source in scope invalidates the block.
    """
    fields = ", ".join(map(quote, keys))
    src, pos, uid = map(quote, (source, position, identity))
    a, b = (s.replace("'", "''") for s in (first, second))
    return f"""
        WITH numbered AS (
            SELECT {fields}, {src}, {uid},
                   row_number() OVER (PARTITION BY {fields}, {src}
                                      ORDER BY {pos}, {uid}) AS occurrence
            FROM {quote(table)} WHERE {scope}
        )
        SELECT occurrence,
               max({uid}) FILTER (WHERE {src}='{a}') AS retained_id,
               max({uid}) FILTER (WHERE {src}='{b}') AS copy_id,
               count(*) AS members
        FROM numbered GROUP BY {fields}, occurrence
    """


def verify_pairs(db, table, expected):
    counts = summary(db, f"""
        SELECT count(*) AS n, count(DISTINCT retained_id) AS a,
               count(DISTINCT copy_id) AS b,
               countif(members<>2 OR retained_id=copy_id) AS invalid
        FROM {quote(table)}
    """)
    if (expected <= 0 or counts["invalid"] or
            any(counts[key] != expected for key in ("n", "a", "b"))):
        raise ReviewRequired("Overlap requires review. No pairing will be published.")


def measure(db, name, amount=None):
    money = f", sum({quote(amount)}) AS value" if amount else ""
    return summary(db, f"SELECT count(*) AS rows {money} FROM {quote(name)}")


def apply(db, plan, approved, *, protected, amount=None, dry_run=False, check=None):
    """Apply a complete plan atomically. Roll back previews and any failed checks."""
    plan = tuple(plan)
    authorize(plan, approved, protected)
    report = {}
    totals = {}
    db.execute("BEGIN")
    try:
        for step in plan:
            kind = "TABLE" if step.lookup else "VIEW"
            db.execute(f"CREATE OR REPLACE {kind} {quote(step.name)} AS {step.query}")
            entry = {"version": step.version, "approval": step.approval,
                     "select_sha256": sha256(step.query.encode()).hexdigest(),
                     "storage": kind}
            if step.parent:
                if step.parent not in totals:
                    totals[step.parent] = measure(db, step.parent, amount)
                before = totals[step.parent]
                after = totals[step.name] = measure(db, step.name, amount)
                entry.update(parent=step.parent, before=before, after=after,
                             excluded_rows=before["rows"] - after["rows"])
                if amount:
                    entry["excluded_value"] = (before["value"] or 0) - (after["value"] or 0)
            else:
                entry["output_rows"] = measure(db, step.name)["rows"]
            report[step.name] = entry
        evidence = check(db, report) if check else {}
        db.execute("ROLLBACK" if dry_run else "COMMIT")
        return {"rules": report, "controls": evidence}
    except Exception:
        db.execute("ROLLBACK")
        raise
