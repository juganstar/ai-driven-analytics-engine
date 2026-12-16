"""Publish the frozen evaluation as Markdown, JSON and accessible SVG figures."""
from hashlib import sha256
from html import escape
import json

from .fixtures import ROOT, OUT
from .performance import SIZES
from .trial import combine, digest, original

LABELS = {"missing": "Missing contacts", "schema": "Invalid types", "date": "Invalid dates",
          "range": "Range breaches", "repeat": "Repeated groups", "missing_pattern": "Segmented gaps",
          "status": "Status conflicts", "dependency": "Zone dependencies", "parent": "Missing parents",
          "balance": "Fee mismatches", "gap": "Feed gaps", "shift": "Distribution shifts",
          "duration": "Unusual durations", "label": "Service labels", "adjustment": "Manual entries"}


def pct(value):
    return "N/A" if value is None else f"{value:.2%}"


def figure(title, subtitle, items, names, scale):
    height = 145 + 35 * len(items)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" '
             f'viewBox="0 0 960 {height}" role="img"><title>{escape(title)}</title>',
             '<rect width="100%" height="100%" rx="14" fill="#f3f7f8"/>',
             '<g font-family="Segoe UI,Arial,sans-serif" fill="#16364b">',
             f'<text x="24" y="36" font-size="24" font-weight="700">{escape(title)}</text>',
             f'<text x="24" y="64" font-size="15">{escape(subtitle)}</text>']
    for col, name in enumerate(names):
        parts.append(f'<text x="{235+350*col}" y="98" font-weight="600">{escape(name)}</text>')
    for i, (label, a, b) in enumerate(items):
        y = 131 + 35 * i
        parts.append(f'<text x="24" y="{y}" font-size="15">{escape(label)}</text>')
        for col, (value, text) in enumerate((a, b)):
            x = 235 + 350 * col
            color = ["#446da6", "#007669"][col]
            parts.extend([f'<rect x="{x}" y="{y-13}" width="205" height="13" rx="3" fill="#dce6e9"/>',
                          f'<rect x="{x}" y="{y-13}" width="{205*value/scale:.3f}" height="13" rx="3" fill="{color}"/>',
                          f'<text x="{x+216}" y="{y}" font-size="15">{escape(text)}</text>'])
    return "\n".join(parts + ["</g></svg>"]) + "\n"


def comparison(result):
    """Keep distinct opportunity types on separate rows with one scale per arm."""
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="776" viewBox="0 0 1020 776" role="img">',
             '<title>Detection F1 by category for the three trial arms</title>',
             '<rect width="1020" height="776" rx="16" fill="#f3f7f8"/>',
             '<g font-family="Segoe UI,Arial,sans-serif" fill="#16364b">',
             '<text x="26" y="40" font-weight="700" font-size="26">Where did the assisted review change detection?</text>',
             '<text x="26" y="69" font-size="16">Detection F1 by category · 0–100% · Four synthetic packets · Highlights show changes from B to C</text>']
    names = ("A   Basic", "B   Advanced", "C   Assisted review")
    for i, label in enumerate(names):
        parts.append(f'<text x="{253+246*i}" y="113" font-weight="700">{label}</text>')
    for index, (key, label) in enumerate(LABELS.items()):
        vals = [result["scores"][arm][key]["detect"]["f1"] for arm in "ABC"]
        y = 149 + 37 * index
        if vals[1] != vals[2]:
            parts.append(f'<rect x="14" y="{y-23}" width="990" height="34" rx="6" fill="#cdece5"/>')
        parts.append(f'<text x="26" y="{y}" font-size="16">{escape(label)}</text>')
        for i, (color, value) in enumerate(zip(("#7b90a3", "#426eab", "#007669"), vals)):
            x = 253 + 246*i
            parts.append(f'<rect x="{x}" y="{y-13}" width="141" height="14" rx="3" fill="#dee6eb"/>')
            if value is not None:
                parts.append(f'<rect x="{x}" y="{y-13}" width="{141*value:.3f}" height="14" rx="3" fill="{color}"/>')
            parts.append(f'<text x="{x+151}" y="{y}" font-size="15">{pct(value)}</text>')
    parts += ['<text x="26" y="718" font-size="16" font-weight="600">One more depot pattern found. One false shift alert removed. Three targets still missed.</text>',
              '<text x="26" y="746" font-size="15">A zero score can reflect an absent check. A detected repeat still needs evidence to establish a defect.</text>',
              '</g></svg>']
    return "\n".join(parts) + "\n"


def plots(result):
    recall = []
    for key, label in LABELS.items():
        pairs = []
        for arm in "AB":
            m = result["scores"][arm][key]["detect"]
            pairs.append((m["recall"], f'{m["tp"]} / {m["tp"] + m["fn"]}'))
        recall.append((label, *pairs))
    rows = result["performance"]["seconds"]
    times = [(f"{int(size):,} rows", *[(r["total"], f'{r["total"]:.3f} s') for r in pair])
             for size, pair in rows.items()]
    return {"discovery": comparison(result),
            "detection": figure("Detection recall by category",
                                "Each bar spans 0–100%. Labels show located targets / planted targets in four held packets.",
                                recall, ["A   Basic", "B   Configured advanced"], 1),
            "runtime": figure("Deterministic time by workbook size",
                              "Seconds from ingestion through summary and teardown. Common scale from zero to the slowest run.",
                              times, ["First pass", "Repeat pass"], max(r["total"] for v in rows.values() for r in v))}


def metrics_table(result, arm):
    lines = [f"### {arm} · Detection", "",
             "| Category | N | TP | FP | TN | FN | Precision | Recall | F1 | FPR | FNR |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for k, label in LABELS.items():
        row = result["scores"][arm][k]
        m = row["detect"]
        values = [str(m[x]) for x in ("tp", "fp", "tn", "fn")]
        values.extend(pct(m[x]) for x in ("precision", "recall", "f1", "fpr", "fnr"))
        lines.append(f"| {label} | {row['n']} | " + " | ".join(values) + " |")
    return "\n".join(lines)


def report(d):
    perf = d["performance"]
    env = perf["environment"]
    rows = []
    for size, pair in perf["seconds"].items():
        for r in pair:
            values = [f'{r[key]:.4f}' for key in ("ingestion", "profiling", "advanced", "preparation",
                                                 "reporting", "total")]
            rows.append(f"| {int(size):,} | {r['pass_type']} | " + " | ".join(values) +
                        f" | {r['process_peak_mib']} |")
    big = perf["seconds"]["1000000"][0]
    safety = d["safety"]
    if not safety["passed"]:
        raise ValueError("Safety failure requires a new narrative")
    return f"""# System evaluation | M5 and M5.2

**One additional depot pattern and one fewer false alert.** The Codex-assisted review improved two of fifteen detection categories. Three targets remained undetected. The investigation confirmed no new defect or underlying cause. Retain human review and test the candidate checks on fresh data before adoption.

![Detection F1 by category for A, B and C](figures/discovery.svg)

## What was compared

A tests nulls, typed exact repeats, schema, calendar validity and numeric limits. B runs A plus configured DuckDB checks using the existing quality engine. C adds an interactive review of B by a separate Codex session. No standalone agent runs here.

[Definitions and scoring](EVALUATION_METHOD.md), [answer key](../benchmark/truth.json) and detectors were frozen at `{d['freeze'][:7]}`. One development packet was excluded. H1 and H2 contain seeded faults and exceptions, H3 only legitimate exceptions and H4 ordinary clean data. The four packets have 965 source positions, 960 ticket keys and independent feed and cycle monitors. Detectors received packets only. The same agent designed and scored these synthetic examples. This was not a blind trial.

The benchmark designer also evaluated the submission. The owner reports a separate participant session. Access restrictions, timing and independence were not externally certified. This single trial measures the outcome of an extra assisted review. It cannot isolate the effect of AI from extra review time, different checks or participant choices. See the [submission audit and adjudication](TRIAL_EVALUATION.md).

## What changed in C

- **Detection and escalation improved for H2 depot G.** Missingness pattern recall rose from 50% to 100% and F1 from 66.67% to 100%. The five missing cells were already in B. The additional finding is the depot pattern over 19–23 May, with no new affected tickets or confirmed cause.
- **Shift precision improved from 50% to 100%.** Dropping the false 2 June review increased F1 from 50% to 66.67%. Recall stayed at 50%. The genuine 28 May change was examined and dismissed.
- **The other 13 detection categories were unchanged.** Both 78-minute timing errors were considered and dismissed. Duration detection recall stayed at 5/7. No existing true alert was lost. Defect and exception classifications were unchanged across all categories. Escalation improved in the same two categories as detection.

The [machine evidence](evaluation.json) stores all 71 ledger decisions and verdicts in matching order under C. The original A/B scores, safety checks and scaling runs are retained. The next graphic shows the original A/B comparison.

![Detection recall and counts](figures/detection.svg)

## Results by opportunity

N counts opportunities within a category. Units include cells, records, groups, entities, links and monitored days. Repeated positions share a ticket. Never add pattern detections to their underlying missing cells. FPR and FNR denote false positive and false negative rates. N/A means an undefined denominator. An unimplemented category has zero recall when targets exist.

{metrics_table(d, 'A')}

{metrics_table(d, 'B')}

{metrics_table(d, 'C')}

## What the original deterministic flags mean

- **Repeated groups.** Both arms flagged all five groups and escalated all five correctly. Neither could classify the two replay defects or three legitimate repeats from the payload alone. No automatic exclusion is supported.
- **Timing.** B identified all three permitted extremes as exceptions. It escalated two of four faulty timings and confirmed none as defects. The two 78-minute errors stayed below the 3.5 cutoff. Review recall was 50%. A missed all seven unusual durations.
- **Manual entries.** B recognized all three permits and escalated both ambiguous entries. A missed all five. Both arms were silent on the ordinary clean packet.
- **Failed screens.** The smaller missingness cluster affected 5 of 30 positions, below 20%. The H2 shift on 28 May had a score of 0.67. On 2 June the preceding median absolute deviation fell to 0.5 and a normal observation scored 4.72. This produced one false alert and one miss. B retained all true A flags.
- **Interpretation.** Direct checks benefited from a known parent list, fee rule and vocabulary. These successes do not establish unsupervised discovery or field accuracy. The [JSON](evaluation.json) gives every key, TP/FP/TN/FN, precision, recall, F1 and error rates separately for detection, defect classification, exception recognition and escalation.

## Preparation safety

All {len(safety['attempts'])} unregistered changes were rejected. The projection preserved {safety['preserved']}/{safety['expected']} positions ({pct(safety['preservation_rate'])}) with intact lineage, including repeated loads, a missing annotation, an extreme and an ambiguous item. Unsupported changes, unauthorized exclusions and incorrect repairs were zero. Signed reconciliation differed by {safety['reconciliation_cents']} cents. Original fixture hashes matched. The preview rolled back and matched two live runs. A forced failed validation restored the previous view. These checks assume trusted registration and a preservation callback. They cannot protect against someone changing both policy and validator.

## Deterministic scaling

![Measured wall times](figures/runtime.svg)

Seconds except cumulative worker peak working set in MiB. Each size used one worker with two passes.

| Rows | Pass | Ingest | Profile | Advanced | Prepare | Report | Total | Peak MiB |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

The first million-row pass spent {pct(big['ingestion']/big['total'])} of total time ingesting XLSX. The four columns are ticket, depot, zone and duration. Generic profiling includes exact grouping. Additional checks cover segments, zone dependency, MAD and a range predicate. Preparation creates and verifies a logical projection. Reporting writes a four-card HTML summary. This is a narrower workload than the retail workflow.

{env['platform']} · {env['cpu']} · {env['logical_cpus']} logical CPUs · {env.get('physical_gib', 'unavailable')} GiB RAM · Python {env['python']}. Post-ingestion SQL uses one thread. Ingestion uses DuckDB defaults. First passes include lazy imports. Setup inside the timed path and connection teardown are included. Workbook creation and interpreter startup are excluded. Peak memory includes fixture generation and prior passes. No cache flush, inference, human work or confidence interval. Two passes are descriptive only.

## Outstanding tests and recommendations

**Productivity improvement NOT YET MEASURED.** C logged 260.4456982 seconds through output verification including setup and packaging. Three passes occupied 112.786 seconds. The scaling times above describe a different workload. No comparable human-only arm, timed owner review, token telemetry or attributable cost was available. See the [trial protocol](DISCOVERY_TRIAL.md) and [reuse audit](REUSE_AUDIT.md).

Prioritize collecting dispatch evidence for repeat adjudication and testing more stable temporal thresholds on fresh fixtures. Keep these held results unchanged. Broaden the control distribution before estimating production false alarm rates. Reproduce using the [run instructions](../README.md)."""


def write(d, folder):
    evidence = {k: v for k, v in original(d).items() if k != "performance"}
    if sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest() != (
            "3907bc606019d08f28c967a463edff33daea973f86fdbda2a3d11e76e62e04dc"):
        raise ValueError("Frozen observations differ. Review narrative before release.")
    if digest(combine(d, d["C"]["submission"])) != digest(d):
        raise ValueError("Trial score or ledger drift")
    if list(d["performance"]["seconds"]) != list(map(str, SIZES)):
        raise ValueError("Missing or reordered sizes")
    folder.mkdir(exist_ok=True, parents=True)
    (folder / "figures").mkdir(exist_ok=True)
    for name, result in plots(d).items():
        (folder / "figures" / (name + ".svg")).write_text(result, encoding="utf-8")
    (folder / "evaluation.json").write_text(json.dumps(d, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (folder / "EVALUATION.md").write_text(report(d) + "\n", encoding="utf-8")


if __name__ == "__main__":
    data = json.loads((OUT / "evaluation.json").read_text(encoding="utf-8"))
    data["performance"] = json.loads((OUT / "performance.json").read_text(encoding="utf-8"))
    current = json.loads((ROOT / "docs/evaluation.json").read_text(encoding="utf-8"))
    write(combine(data, current["C"]["submission"]), ROOT / "docs")
