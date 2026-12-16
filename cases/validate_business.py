"""Independent Decimal and set-based replay. DuckDB only decodes Parquet here."""

from collections import Counter, defaultdict, namedtuple
from decimal import Decimal
import json
from pathlib import Path

import duckdb

from .source import TABLE

Event = namedtuple("Event", "item invoice account day period region amount tail category label direction")


def check(ok, section):
    if not ok:
        raise ValueError(f"Business evidence mismatch in {section}")


def source_events():
    prior = json.loads(Path("docs/extended.json").read_text(encoding="utf-8"))["sensitivity"]["codes"]
    categories = {}
    for c in prior:
        if c["proposal"] == "service":
            kind = "PROVISIONAL_ADMINISTRATIVE_SERVICE"
        elif c["proposal"] == "merchandise":
            kind = "SUPPORTED_MERCHANDISE"
        elif c["code"] in ("M", "S") or len({v.strip().upper() for v in c["descriptions"]}) > 1:
            kind = "AMBIGUOUS"
        else:
            kind = "INSUFFICIENT_EVIDENCE"
        categories[c["code"]] = kind

    events, positives = [], defaultdict(list)
    with duckdb.connect() as db:
        cursor = db.execute("""
            SELECT Invoice,StockCode,Description,Quantity,InvoiceDate,Price,"Customer ID",Country
            FROM read_parquet(?)
        """, [str(TABLE)])
        while batch := cursor.fetchmany(20000):
            for invoice, code, label, qty, stamp, price, account, country in batch:
                if not stamp or not "2011-07-01" <= stamp < "2011-10-01":
                    continue
                item = (code or "").strip()
                if not item or not (invoice or "").strip():
                    continue
                units, unit_price = int(qty), Decimal(price)
                if not units or unit_price <= 0:
                    continue
                value = abs(units) * unit_price
                if invoice.strip().upper().startswith("C"):
                    events.append(Event(item, invoice, account, stamp[:10], int(stamp[5:7]),
                                        country, value, value > Decimal("971.703"), categories[item],
                                        label, 1 if units>0 else -1))
                elif units > 0:
                    positives[item].append((invoice, value))
    return events, positives


def subtotals(events, field):
    totals = Counter()
    for e in events:
        totals[getattr(e, field)] += e.amount
    return totals


def split(events, *keys):
    buckets = defaultdict(list)
    for e in events:
        buckets[tuple(getattr(e, k) for k in keys)].append(e)
    return buckets


def stats(group):
    invoices = subtotals(group, "invoice")
    days = subtotals(group, "day")
    regions = subtotals(group, "region")
    accounts = subtotals(group, "account")
    unknown = accounts.pop(None, 0)
    tail = [e for e in group if e.tail]
    largest = max(invoices.values())
    return dict(lines=len(group), items=len({e.item for e in group}), events=len(invoices),
                days=len(days), periods=len({e.period for e in group}), known_accounts=len(accounts),
                regions=len(regions), extremes=len(tail), tail_days=len({e.day for e in tail}),
                tail_accounts=len({e.account for e in tail if e.account is not None}),
                gross=invoices.total(), largest_event=largest, largest_day=max(days.values()),
                residual=invoices.total()-largest, unknown_lines=sum(e.account is None for e in group),
                unknown_gross=unknown, largest_known=max(accounts.values(), default=None),
                leading_region=min(regions, key=lambda x: (-regions[x], x)),
                region_gross=max(regions.values()), tail_gross=sum(e.amount for e in tail))


def verify_rankings(events, ranks):
    winner = min(subtotals(events, "item").items(), key=lambda p: (-p[1], p[0]))[0]
    amounts = subtotals([e for e in events if e.item == winner], "invoice")
    omit = min(amounts, key=lambda inv: (-amounts[inv], inv))
    scopes = {
        "leader_invoice_removed": [e for e in events if e.invoice != omit],
        "merchandise": [e for e in events if e.category == "SUPPORTED_MERCHANDISE"],
        "non_service": [e for e in events if e.category != "PROVISIONAL_ADMINISTRATIVE_SERVICE"],
        "no_extremes": [e for e in events if not e.tail],
        "known_only": [e for e in events if e.account is not None],
    }
    for name, result in ranks.items():
        minimum, months = {"monetary": (1,1), "frequency": (1,1), "leader_invoice_removed": (1,1),
                           "relaxed": (2,1), "five_invoices": (5,2),
                           "three_months": (3,3)}.get(name, (3,2))
        ordered = []
        for (code,), group in split(scopes.get(name, events), "item").items():
            invoices = subtotals(group, "invoice")
            periods = len({e.period for e in group})
            if len(invoices) < minimum or periods < months:
                continue
            gross, largest = invoices.total(), max(invoices.values())
            day = max(subtotals(group, "day").values())
            value = {"monetary": gross, "leader_invoice_removed": gross, "frequency": len(invoices),
                     "largest_day": gross-day}.get(name, gross-largest)
            ordered.append(((-value, -gross, code), dict(
                item=code, lines=len(group), events=len(invoices), periods=periods, gross=gross,
                largest_event=largest, largest_day=day)))
        check([v for _, v in sorted(ordered)] == result, name)


def validate(data, controls):
    events, positives = source_events()
    check(len(events) == 2158 and sum(e.amount for e in events) == Decimal("131157.38"), "D007")
    for section, keys in {"quarter": (), "codes": ("item",), "months": ("period",),
                          "classes": ("category",), "mix": ("period", "category"),
                          "geography": ("region",), "code_months": ("item", "period")}.items():
        grouped = split(events, *keys)
        expected = [dict(**dict(zip(keys, k)), **stats(grouped[k])) for k in sorted(grouped)]
        check(data[section] == expected, section)
    check(data["positive"] == [
        dict(item=k, gross=sum(v for _, v in g), lines=len(g), events=len({i for i, _ in g}))
        for k, g in sorted(positives.items())], "positive denominators")
    check(data["labels"] == [
        dict(item=k, category=c, descriptions=sorted({e.label for e in group}))
        for (k,c), group in sorted(split(events, "item", "category").items())], "labels")
    check(data["signs"] == [dict(direction=k, lines=len(g), gross=sum(e.amount for e in g))
                             for (k,),g in sorted(split(events, "direction").items())], "signs")
    for c in controls["controls"]["classes"]:
        group = [e for e in events if e.category == c["classification"]]
        check((len(group), len({e.item for e in group}), sum(e.amount for e in group)) ==
              (c["lines"], c["codes"], Decimal(c["gbp"])), "M2.3 populations")
    verify_rankings(events, data["ranks"])


def verify_release(data, evidence):
    """Reconcile the compact release to the independently validated components."""
    def fraction(observed, num, den):
        if num is None or not den:
            check(observed is None, "undefined ratio")
        else:
            check(abs(Decimal(str(observed))*den-num) <= Decimal("0.000000001")*den,
                  "rounded ratio")

    total = sum(v["gross"] for v in data["classes"])
    check(total == sum(v["gross"] for v in data["months"]) == data["quarter"][0]["gross"],
          "additive segments")
    positive = {v["item"]: v["gross"] for v in data["positive"]}
    candidates = {c["item"]: c for c in evidence["candidates"]}
    for code, c in candidates.items():
        fraction(c["share"], c["gross"], total)
        fraction(c["intensity"], c["gross"], positive.get(code))
        fraction(c["event_share"], c["largest_event"], c["gross"])
        fraction(c["day_share"], c["largest_day"], c["gross"])
        fraction(c["known_share"], c["largest_known"], c["gross"]-c["unknown_gross"])
    for name, result in evidence["rankings"].items():
        ranked = data["ranks"][name]
        top = [r["item"] for r in ranked[:5]]
        check(result["top_five"] == top and set(top) <= candidates.keys(), "shortlist")
        fraction(result["top_five_share_of_baseline"], sum(v["gross"] for v in ranked[:5]), total)
        check(result["common_with_proposed"] == sum(
            (candidates[k]["ranks"]["proposed"] or 6) <= 5 for k in top), "stability")
        ordered = [v["item"] for v in ranked]
        for code, c in candidates.items():
            check(c["ranks"][name] == (ordered.index(code)+1 if code in ordered else None),
                  "position")
