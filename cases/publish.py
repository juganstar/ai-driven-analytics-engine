"""Build the Q3 retail decision pack from previously verified aggregates only."""
import json
from decimal import Decimal
from hashlib import sha256
from html import escape
from pathlib import Path
from time import perf_counter

from engine.reporting import bar, cards, choice, columns, comparison, money, page, percent, table, views

ROOT = Path(__file__).resolve().parents[1]
# Narrative and decisions apply only to this reviewed snapshot. Never auto-refresh.
RELEASE = "c183f65bf4117ba02ef7fbc22aff09ad6f9b3c3a94e335b97669059ecc6c430b"
PRODUCT = "SUPPORTED_MERCHANDISE"
SERVICE = "PROVISIONAL_ADMINISTRATIVE_SERVICE"
CLASSES = {SERVICE: "Admin & service", PRODUCT: "Supported merchandise",
           "AMBIGUOUS": "Ambiguous", "INSUFFICIENT_EVIDENCE": "Insufficient evidence"}
SCENARIOS = {"baseline": "All eligible activity", "overlap_once": "Count overlap once",
             "global_distinct": "Global exact deduplication", "known_customer": "Known customers only",
             "without_extremes": "Exclude extremes", "supported_products": "Supported merchandise only"}
METHODS = {"proposed": "D019 · operational", "monetary": "Gross value",
           "frequency": "Invoice count", "largest_day": "Set aside largest day",
           "merchandise": "Merchandise only", "non_service": "Exclude admin & service",
           "known_only": "Known customers only", "no_extremes": "Exclude extremes",
           "relaxed": "2 invoices · 1 month", "five_invoices": "5 invoices · 2 months",
           "three_months": "3 invoices · 3 months",
           "leader_invoice_removed": "Gross without leader’s largest invoice"}
MONTHS = {7: "July", 8: "August", 9: "September"}
BRAND = 'Analytics Engine <span>Online Retail II</span>'
FOOT = """Derived from Chen, D. (2012), <a href="https://doi.org/10.24432/C5CG6D">Online Retail II</a>,
UCI · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · Historical simulation
· Aggregate evidence only · M4 for human review"""
KPI = """All countries, 1 July – 30 September 2011. Sum absolute quantity × unit price in GBP on
lines with an invoice starting with C (trimmed, case-insensitive), a stock code, valid timestamp,
nonzero quantity and positive price. Missing customer IDs stay in scope. This measures recorded
activity. It cannot establish refunds, financial loss or savings."""


def inputs(b, p, q, e, i):
    return dict(business=b, controls=p["controls"], rules=p["rules"],
                source={k: q["source"][k] for k in ("sha256", "archive_sha256", "sheets")},
                profile=q["profile"], repeats=i["whole_workbook"], window=i["window"],
                gaps=sorted(e["missingness"]["__sheet"], key=lambda r: r["stratum"]),
                scenarios=e["sensitivity"]["scenarios"])


def load(docs=ROOT / "docs"):
    b, p, q, e, i = (json.loads((docs / f"{name}.json").read_text(encoding="utf-8"))
                     for name in ("business", "preparation", "quality", "extended", "investigation"))
    if not (b["source_sha256"] == p["workbook_sha256"] == q["source"]["sha256"]
            == e["workbook_sha256"] == i["workbook_sha256"]
            and b["policy"] == p["policy_sha256"]
            and q["source"]["parquet_sha256"] == p["parquet_sha256"]):
        raise ValueError("Mixed source or policy versions")
    return inputs(b, p, q, e, i)


def validate(data):
    b, c = data["business"], data["controls"]
    total, = b["quarter"]
    if not total["lines"] or b["validation"] != "SQL and Python matched":
        raise ValueError("No verified population")
    for group in ("classes", "months", "mix"):
        if (sum(Decimal(r["gross"]) for r in b[group]) != Decimal(total["gross"])
                or sum(r["lines"] for r in b[group]) != total["lines"]):
            raise ValueError(f"{group} does not reconcile")
    if (c["before"] != c["after"] or c["after"]["q3_gbp"] != total["gross"]
            or c["after"]["q3_lines"] != total["lines"] or c["source_mismatches"]):
        raise ValueError("Preparation mismatch")
    for s in data["scenarios"].values():
        if Decimal(s["total"]) - Decimal(s["delta"]) != Decimal(total["gross"]):
            raise ValueError("Scenario baseline mismatch")
    if sha256(json.dumps(data, sort_keys=True).encode()).hexdigest() != RELEASE:
        raise ValueError("Evidence changed. Withhold the report and review the narrative and approvals.")


def trend(rows):
    panels = {}
    for key, label in (("gross", "GBP"), ("events", "invoices")):
        series = [{"label": MONTHS[r["period"]], "value": float(r[key]),
                   "text": money(r[key]) if key == "gross" else f'{r[key]:,} invoices'}
                  for r in rows]
        panels[key] = columns(series, label)
    return views("metric", panels)


def overview(b):
    summary = {"all": b["quarter"][0], **{r["category"]: r for r in b["classes"]}}
    labels = {"all": "All eligible activity", **CLASSES}
    kpis, charts = {}, {}
    for group, label in labels.items():
        row = summary[group]
        months = b["months"] if group == "all" else [r for r in b["mix"] if r["category"] == group]
        kpis[group] = cards([
            ("Marked value", money(row["gross"]), label),
            ("Invoices", f'{row["events"]:,}', "Distinct in scope"),
            ("Eligible lines", f'{row["lines"]:,}', f'{row["unknown_lines"]:,} without customer ID'),
            ("Stock codes", f'{row["items"]:,}', "Distinct in scope")])
        charts[group] = f'<p class="note">{escape(label)} · Q3 2011</p>' + trend(months)
    mix = comparison((CLASSES[k], money(summary[k]["gross"]), summary[k]["gross"],
                      summary["all"]["gross"], color)
                     for k, color in zip(CLASSES, ["blue", "teal", "gold", "plum"], strict=True))
    return f"""
<div class="split"><div><small>Q3 2011 &nbsp; / &nbsp; All countries</small>
<h1>Cancellation activity</h1></div>
<div><small>Cards &amp; monthly chart &nbsp;</small>
{choice('population', labels, 'Population for cards and monthly chart', True)}</div></div>
<div aria-live="polite">{views('population', kpis)}</div>
<div class="grid"><article>
<div class="split"><h2>Monthly activity</h2>
{choice('metric', {'gross': 'Value', 'events': 'Invoices'}, 'Monthly measure')}</div>
{views('population', charts)}
<p class="note">Three months cannot establish seasonality. Each chart starts at zero and adapts to the selected scope.</p>
</article><article>
<h2>What makes up {money(summary['all']['gross'])}?</h2>
<p class="note">All eligible activity · Provisional classification</p>{mix}
<p class="note">Each bar uses the complete quarter as its base. Invoices may span classes, so use the all-activity count for the quarter.</p>
</article></div>
<details><summary>How is cancellation-marked value defined?</summary><p>{KPI}</p></details>
<p class="callout">For all activity, August leads by value and September by invoice count.
Check fee timing and product mix separately. Marked value does not measure losses or savings.</p>"""


def priority(b, method):
    rank = b["rankings"][method]
    candidates = {c["item"]: c for c in b["candidates"]}
    rows = []
    for pos, code in enumerate(rank["top_five"], 1):
        r = candidates[code]
        rows.append([f'<b>{pos} &nbsp; {escape(code)}</b><span class="detail">'
                     f'{escape(r["descriptions"][0].strip().capitalize())}</span>',
                     money(r["gross"]), r["events"], r["days"],
                     percent(r["event_share"]) + bar(r["event_share"], color="blue"),
                     percent(r["day_share"]) + bar(r["day_share"], color="gold"),
                     f'<b>{money(r["residual"])}</b>'])
    label = "Operational" if method == "proposed" else "Merchandise only"
    return f"""<p><b>{label} · {money(rank['top_five_gbp_in_scope'])}</b> across these five codes,
{percent(rank['top_five_share_of_baseline'])} of all Q3 marked value.
{rank['qualifying_codes']} codes met the screen.</p>""" + table(
        ["Rank / code", "Marked value", "Invoices", "Dates", "Largest invoice", "Largest day",
         "After largest invoice"], rows)


def decisions(b):
    comparisons = []
    base = b["rankings"]["proposed"]["top_five"]
    for key, label in METHODS.items():
        r = b["rankings"][key]
        cells = [escape(code) if code in base else f"<mark>{escape(code)}</mark>"
                 for code in r["top_five"]]
        n = r["common_with_proposed"]
        comparisons.append([escape(label), *cells, f'{n} / 5' + bar(n, 5)])
    return f"""
<article style="margin-top:16px"><div class="split"><h2>Five investigation priorities</h2>
{choice('mandate', {'proposed': 'Operational', 'merchandise': 'Merchandise'}, 'Review mandate')}</div>
<p class="note">Separate Q3 ranking · At least three invoices over two or more months.
Order by value remaining after each code’s largest invoice. Both shares use that code’s total.</p>
{views('mandate', {k: priority(b, k) for k in ('proposed', 'merchandise')})}
<p class="callout caution"><b>Trace 71477 first within merchandise.</b> Two July invoices on one day dominate this code.
Ask for order and batch links. If spread across dates matters more, replace 71477 with POST in the operational list.</p>
</article>
<article><h2>When do the five change?</h2>
<p>Q3 · Highlighted codes enter from outside D019. Shared counts measure membership, regardless of position.</p>
{table(['Decision rule', '1', '2', '3', '4', '5', 'Shared'], comparisons)}
<p class="note">Gross and invoice count start with all eligible codes. Thresholds state minimum support.
The leader challenge changes the gross ranking input. The remaining comparisons vary the operational rule.
Ties use higher gross then ascending code. The owner approved D019 provisionally for this assignment.</p>
</article>"""


def quality(d):
    c, rep = d["controls"], d["repeats"]
    before, after = c["before"], c["after"]
    flags, overlap = c["nonexclusive_flags"], c["overlap"]
    fields = comparison((k, f'{percent(r["fraction"], 3)} · {d["profile"]["columns"][k]["missing"]:,} missing',
                         r["numerator"], r["denominator"], "teal" if r["fraction"] == 1 else "gold")
                        for k, r in after["column_completeness"].items())
    gaps = table(["Worksheet", "Lines", "Missing ID", "No description"],
                 [[escape(r["stratum"]), f'{r["n"]:,}', f'{r["customer"]:,}', f'{r["description"]:,}']
                  for r in d["gaps"]])
    top = cards([("Preserved lines", f'{after["lines"]:,}', "All source positions"),
                 ("Cell completeness", percent(after["completeness"]["fraction"], 3), "Eight source fields"),
                 ("Customer ID present", percent(after["column_completeness"]["Customer ID"]["fraction"], 3),
                  f'{flags["missing_customer"]:,} missing'),
                 ("Open issues", str(len(after["open_register_ids"])), "A1–A7 · review required")])
    metrics = [("Unique source IDs", "unique_ids"), ("Missing cells", "missing_cells"),
               ("Corrected cells", "corrected_cells"), ("Quarantined lines", "quarantined"),
               ("Sign exceptions", "sign_exceptions"), ("Repeat candidates", "repeat_candidates"),
               ("Absolute value IQR flags", "magnitude_iqr"), ("Q3 eligible lines", "q3_lines"),
               ("Above Q3 P99", "extreme_q3"), ("Q3 marked value", "q3_gbp")]
    def show(obj, key):
        value = obj[key]
        if isinstance(value, dict):
            return f'{value["numerator"]:,}'
        return money(value) if key == "q3_gbp" else f"{value:,}"

    checks = table(["Indicator", "Profiled", "Curated"],
                   [[name, show(before, key), show(after, key)] for name, key in metrics])
    history = d["rules"]["historical"]
    return f"""<small>Workbook · December 2009 – December 2011</small>
<h1>Data quality &amp; lineage</h1>
<p>Full source grain on both sides. Q3 measures use the same eligible lines before and after preparation.</p>{top}
<div class="grid"><article><h2>Completeness by source field</h2>
<p class="note">Present cells per field · Same before and after</p>{fields}
<p>Six fully populated fields lift the average. A missing customer ID still prevents account attribution on
{flags['missing_customer']:,} lines. Blank-like strings count as present.</p></article>
<article><h2>Did any records change?</h2>
<p class="note">Full workbook unless marked Q3 · Flags may overlap</p>{checks}
<p class="callout">D016 · Policy v1.0.0. Workbook, worksheet and row identify each source position.
{c['source_mismatches']} field or lineage mismatches. Reversible views keep every original available.</p>
</article></div>
<div class="grid"><article><h2>Where are the gaps?</h2>{gaps}
<p>All missing descriptions coincide with missing IDs and zero prices. The Q3 measure still includes
{c['sensitivity']['missing_lines']} eligible lines without an ID worth {money(c['sensitivity']['missing_gbp'])}.</p>
<h3>Statistical flags</h3><p>Global interquartile fences flag {after['magnitude_iqr']['numerator']:,} absolute line values.
Within Q3, {after['extreme_q3']['numerator']} above the fixed 99th percentile contribute
{money(c['sensitivity']['extreme_gbp'])}. Both screens retain flagged lines.</p></article>
<article><h2>What repeats across sheets?</h2>
<p>{after['repeat_candidates']['numerator']:,} lines belong to
{d['profile']['exact_repeats']['repeated_groups']:,} exact groups.
{rep['shared_groups']:,} groups span both sheets. Multiplicities match on 1–9 December 2010,
with {overlap['unmatched']} unmatched lines.</p>
<p>Only the historical view counts each pair once. It sets aside {overlap['suppressed']:,} later copies
({money(overlap['absolute_gbp'])} in absolute line value), leaving {history['after']['rows']:,} lines.
No pair intersects Q3.</p><p class="callout">Confirmed overlap in the extract. Identical lines within a sheet
can be legitimate. No transaction error is established.</p></article></div>
<article><h2>Which issues remain open?</h2>
<p><b>Observed anomalies · A1, A2, A5, A7</b> — Concentrated gaps, inconsistent timestamps or countries,
extremes and changing shortlists need source or business review. Four numeric descriptions also need checking.</p>
<p><b>Possible business exceptions · A3, A6</b> — Label changes, mixed prices and administrative entries
may be legitimate. Obtain the catalog, posting rules and adjustment records.</p>
<p><b>Insufficient evidence · A4</b> — Compare calendar gaps with trading dates and extract logs.
No confirmed defect required correction. Eligibility filters cannot improve source completeness.</p></article>"""


def sensitivity(d):
    c, rep = d["controls"], d["repeats"]
    base = d["scenarios"]["baseline"]
    rows = []
    for key, label in SCENARIOS.items():
        s = d["scenarios"][key]
        ratio = c["sensitivity"].get(key)
        # Express validated deltas on the same baseline for both repeat scenarios.
        fraction = Decimal(s["delta"]) / Decimal(base["total"])
        if ratio and percent(ratio["fraction"]) != percent(fraction):
            raise ValueError("Inconsistent relative change")
        change = "Reference" if key == "baseline" else percent(fraction)
        rows.append([label, f'{s["lines"]:,}', money(s["total"]) +
                     bar(s["total"], base["total"], "teal" if key in ("baseline", "overlap_once") else "blue"),
                     money(s["delta"]), f"<b>{change}</b>"])
    return f"""<small>Q3 2011 · Hypothetical analytical scenarios</small>
<h1>What changes with exclusions?</h1>
<p>All comparisons start from the complete {money(base['total'])} KPI. Each row changes one condition.
The differences cannot be added or interpreted as losses or savings.</p>
<article style="margin-top:20px"><h2>Cancellation-marked value retained</h2>
<p>Bars use the complete Q3 value as their scale. Relative change divides each GBP difference by that same value.</p>
{table(['Treatment', 'Lines', 'Retained GBP', 'Change', 'Relative change'], rows)}
<p class="note">The extremes screen sets aside eligible line values strictly above the Q3 99th percentile.
The merchandise comparison changes the business population. Neither changes source quality.</p></article>
<div class="grid"><article><h2>Why keep unidentified activity?</h2>
<p>Every AMAZONFEE entry lacks a customer ID and crosses the extreme threshold.
Both exclusions would remove this fee review. Unknown customers are never counted as a single buyer.</p>
<p class="callout">Request settlement records before interpreting the fee entries.
Use the separate merchandise view for product decisions.</p></article>
<article><small>Full workbook · outside the Q3 comparison</small>
<h2>{c['unsupported_global_exclusions']:,} additional exclusions</h2>
<p>Keeping one line per exact group would suppress {rep['all_excess_occurrences']:,} positions.
The verified overlap accounts for {rep['paired_occurrences']:,}. The additional exclusions lack equivalent evidence.</p>
<p class="callout caution">The approved historical view counts paired copies once.
It changes no Q3 amount. Within-sheet repeats stay available for review.</p></article></div>"""


def dashboard(d):
    b = d["business"]
    tabs = choice("section", {"business": "Business", "quality": "Data quality",
                              "sensitivity": "Sensitivity"}, "Dashboard section")
    body = tabs + views("section", {"business": overview(b) + decisions(b),
                                   "quality": quality(d), "sensitivity": sensitivity(d)})
    return page("Q3 2011 | Retail activity", BRAND + """
<div><a href="executive.html">Executive brief ↗</a><a href="technical.html">Technical report ↗</a></div>""",
                body, FOOT, interactive=True)


BRIEF_BRAND = BRAND + '<div><a href="dashboard.html">Open dashboard ↗</a></div>'


def executive(d):
    b = d["business"]
    quarter = b["quarter"][0]
    ranks = b["rankings"]
    selected = ranks["proposed"]
    codes = {r["item"]: r for r in b["candidates"]}
    amounts = {r["category"]: money(r["gross"]) for r in b["classes"]}
    actions = {
        "AMAZONFEE": "Finance · Match all eight entries to fee statements and reversal journals. None has a customer ID.",
        "M": "Finance · Request original orders and posting notes. Separate goods credits from other adjustments.",
        "D": "Finance · Compare August discounts with promotion terms and approval records.",
        "71477": "Operations · Trace two July invoices on one day to orders and dispatch batches.",
        "22423": "Operations · Inspect the largest credit separately. Compare smaller credits against fulfilment notes."
    }
    queue = []
    for key in selected["top_five"]:
        r = codes[key]
        queue.append([f'<b>{key}</b><span class="detail">{escape(r["descriptions"][0].capitalize())}</span>',
                      money(r["gross"]), r["events"], percent(r["event_share"]),
                      f'<span class="wraptext">{actions[key]}</span>'])
    top = cards([("All marked activity", money(quarter["gross"]), f'{quarter["events"]} invoices'),
                 ("Merchandise", amounts[PRODUCT], "Provisional subset"),
                 ("Five reviews", money(selected["top_five_gbp_in_scope"]),
                  percent(selected["top_five_share_of_baseline"]) + " of complete value")])
    body = f"""<small>Operations brief &nbsp; / &nbsp; Q3 2011 · UK online gift retail scenario</small>
<h1>Assign three finance reviews and two product checks</h1>
<p class="lede">With five review slots, start with marketplace fees and manual postings.
The largest entries may reflect accounting activity. Treating every marked line as a product return would misdirect the review.</p>
{top}
<p>Of {quarter['lines']:,} eligible lines, administration and services account for {amounts[SERVICE]}
in marked value. A further {amounts['AMBIGUOUS']} is ambiguous and {amounts['INSUFFICIENT_EVIDENCE']}
has too little evidence to classify. August led by value, September by invoice count.
Check fee timing and product mix before drawing conclusions from three months.</p>
<h2>Where to start</h2>
<p>The owner provisionally chose codes with at least three invoices over two or more months.
We ranked them by the amount left after setting aside each code’s largest invoice.
The table shows full values and the share attributable to that invoice.</p>
{table(['Code', 'Value', 'Invoices', 'Largest share', 'First check'], queue)}
<p class="callout"><b>Decision point.</b> One day accounts for {percent(codes['71477']['day_share'])} of 71477.
A single batch adjustment and separate customer issues are both plausible. Keep the targeted check.
If spread across dates matters more, replace 71477 with POST ({codes['POST']['days']} dates) within the same five slots.</p>
<h2>If the review mandate changes</h2>
<p><b>Products only.</b> Use {', '.join(ranks['merchandise']['top_five'])}, in that order.
Only two overlap the operational list. Confirm labels against the product catalog before assigning causes.</p>
<p><b>Largest amounts first.</b> For authorization checks, the gross ranking is
{', '.join(ranks['monetary']['top_five'])}. It covers {money(ranks['monetary']['top_five_gbp_in_scope'])}.
It includes 23113, active in just one month, and 22191, dominated by one invoice.</p>
<h2>Before changing any process</h2>
<p>Ask finance and operations to return the linked documents, reason codes and unresolved cases for joint review.
The source cannot establish whether a refund occurred or why. Removing entries with missing customer IDs would
also hide every AMAZONFEE entry.</p>
<p class="note">{KPI}</p>
<p><a href="dashboard.html">Compare scopes and assumptions</a> ·
<a href="../docs/BUSINESS_FINDINGS.md">Evidence F01–F09</a> · <a href="technical.html">Technical record</a></p>"""
    return page("Operations brief | Q3 2011", BRIEF_BRAND, body, FOOT)


def technical(d):
    b, c = d["business"], d["controls"]
    before, after = c["before"], c["after"]
    source = d["source"]
    summary = table(["Provisional class", "Codes", "Lines", "Q3 GBP"],
                    [[escape(CLASSES[r["category"]]), r["items"], f'{r["lines"]:,}', money(r["gross"])]
                     for r in b["classes"]] + [["All eligible", b["quarter"][0]["items"],
                                                f'{after["q3_lines"]:,}', money(after["q3_gbp"])]])
    evidence = table(["Stage", "Machine-readable input", "Calculation"],
                     [[label, f'<a href="../docs/{e}.json">{e}.json</a>',
                       f'<a href="../cases/{mod}.py">{mod}.py</a>']
                      for label, e, mod in [("M1", "quality", "report"), ("M2.1", "investigation", "investigate"),
                                            ("M2.2", "extended", "extended"), ("M2.3", "preparation", "curate"),
                                            ("M3", "business", "business")]])
    body = f"""<small>Technical record &nbsp; / &nbsp; M4 · Q3 2011</small>
<h1>From worksheet to review decision</h1>
<p class="lede">The complete KPI survives preparation unchanged. The operational order depends on the review mandate.
The dashboard consumes released aggregates and cannot alter eligibility or issue corrections.</p>
<h2>01 &nbsp; Provenance and lineage</h2>
<p>Chen’s <a href="https://archive.ics.uci.edu/dataset/502/online+retail+ii">UCI Online Retail II</a>,
CC BY 4.0. Two sheets contain {source['sheets']['Year 2009-2010']:,} and {source['sheets']['Year 2010-2011']:,}
records. The original workbook stays local. OpenPyXL and Pandas stream tagged values to Parquet via DuckDB.
Each of {before['unique_ids']:,} positions retains a workbook-scoped ID, sheet and Excel row.</p>
<p>Workbook SHA-256<br><code>{source['sha256']}</code><br>
Archive SHA-256<br><code>{source['archive_sha256']}</code></p>
<h2>02 &nbsp; Quality controls and preparation</h2>
<p>Raw → profiled → curated → business views. Check nulls, decoded types, sign consistency, timestamp continuity,
exact equality across the eight original fields, global and within-code outliers and missingness by segment.
Statistical flags and possible business exceptions do not prove errors. See the
<a href="../docs/EXTENDED_REVIEW.md">seven unresolved issues</a>.</p>
<p>Under D016 the reviewed plan runs first as a rollback preview. Versioned rules preserve all source positions.
Matching occurrence counts on both sheets justify counting {c['overlap']['suppressed']:,} paired copies once in
the historical view only. Global deduplication would set aside {c['unsupported_global_exclusions']:,} more positions.
No imputation, correction or automatic outlier removal. The original and curated cell completeness rates
are both {percent(after['completeness']['fraction'], 3)}.</p>
<p>Version 1.0.0 uses reviewed descriptions for services, overrides for Manual and Samples, and stable labels,
digit-bearing codes and at least five supporting invoices for merchandise. Ambiguity and weak evidence stay separate.
See <a href="../docs/PREPARATION.md">classification and rollback policy</a>.</p>
<h2>03 &nbsp; Scope and reconciliation</h2><p>{KPI}</p>{summary}
<p>All eligible quantities are negative. Distinct invoices are recomputed by scope. Largest invoice and date shares
divide their maximum subtotal by the same code’s gross. Known IDs are counted distinctly, without imputing a buyer.
A missing or zero denominator means unavailable. Coverage always divides by complete Q3 gross.</p>
<p>Hypothetical exclusions overlap. Customer ID and extreme-value screens reduce the measure by
{percent(abs(Decimal(c['sensitivity']['known_customer']['fraction'])))} and
{percent(abs(Decimal(c['sensitivity']['without_extremes']['fraction'])))}, respectively.
The extreme screen flags values strictly above the full Q3 99th percentile. See the dashboard sensitivity view.</p>
<h2>04 &nbsp; Investigation and challenges</h2>
<p>Codex proposed the <a href="../docs/ANALYSIS_PLAN.md">three-pass investigation</a>.
Compare magnitudes with recurrence, challenge the mix by date, geography, customer and positive activity,
then vary eligibility and ranking assumptions one at a time.</p>
<ul><li><b>Supported.</b> AMAZONFEE stays first by gross after removing its largest invoice across all codes.
The same five codes remain in the monetary list.</li>
<li><b>Rejected.</b> All five monetary leaders would also lead under the recurrence rule.
Only {b['rankings']['monetary']['common_with_proposed']} remain. A largest-day challenge replaces 71477 with POST.</li>
<li><b>Unresolved.</b> Batch corrections, settlement schedules and product faults require external records.
High marked-to-positive value can reflect unmatched populations. It is not a return probability.</li></ul>
<p>The owner approved D019 provisionally. Require three invoices over at least two months and sort by gross
less the largest invoice, then higher gross, then ascending code. Gross ties use ascending code. The leader challenge
uses the lowest invoice ID on a tie. No losses, causes, seasonal pattern or measured time savings are established.
An independently human-authored prediction remains pending.</p>
<h2>05 &nbsp; Independent validation and replay</h2>
<p>DuckDB calculations were challenged with Python Decimal and sets over the Parquet mirror.
The replay checked all {b['quarter'][0]['items']} code totals and twelve orderings.
Upstream Excel tests check membership and monetary controls. The paths share the source and approved definitions.
They cannot independently verify business meaning.</p>
{evidence}
<p>See <a href="../cases/validate_business.py">independent replay</a>,
<a href="../docs/TEST_RESULTS.md">test results</a>, <a href="../docs/DECISION_LOG.md">decisions</a> and
<a href="../docs/AI_AUDIT_LOG.md">AI contributions</a>. Run <code>python -m cases.publish</code>
from the repository root with pinned dependencies to rebuild the three HTML files.
Run <code>python -m pytest -q</code> for automated tests. Full snapshot checks require the
<a href="../README.md">local source workflow</a>.</p>
<p>The generic renderer formats cards, plots, comparisons and reports. The adapter verifies reconciliations
and pins the reviewed evidence used by the narrative. It reads no row data. A mismatch blocks regeneration.
Previously exported files remain snapshots. No external API or autonomous agent is involved.</p>
<p>Reviewed input digest<br><code>{RELEASE}</code></p>"""
    return page("Technical record | Q3 2011", BRIEF_BRAND, body, FOOT)


def render(data):
    validate(data)
    return {"dashboard.html": dashboard(data), "executive.html": executive(data),
            "technical.html": technical(data)}


def publish(output=ROOT / "reports"):
    reports = render(load())
    output.mkdir(parents=True, exist_ok=True)
    for name, content in reports.items():
        (output / name).write_bytes(content.encode("utf-8"))


if __name__ == "__main__":
    start = perf_counter()
    publish()
    print(f"Published three offline reports in {perf_counter() - start:.3f}s")
