"""Evaluator only. Use separate binary tasks on each category's finite universe."""
from .fixtures import UNITS

TASKS = ("detect", "defect", "exception", "review")


def metrics(tp, fp, tn, fn):
    def div(x, n):
        return x / n if n else None

    return dict(tp=tp, fp=fp, tn=tn, fn=fn, precision=div(tp, tp + fp),
                recall=div(tp, tp + fn), f1=div(2 * tp, 2 * tp + fp + fn),
                fpr=div(fp, fp + tn), fnr=div(fn, tp + fn))


def universe(packet, category):
    if category in ("gap", "shift"):
        return set(packet["days"])
    if category in ("missing_pattern", "dependency"):
        return {r["depot"] for r in packet["jobs"]}
    return {str(r["ticket"]) for r in packet["jobs"]}


def target(category, disposition, task):
    if task == "detect":
        return True
    if task == "review":
        # Hidden external evidence separates confirmed errors from warranted escalation.
        return disposition == "review" or category == "repeat" or (
            category == "duration" and disposition != "exception")
    return disposition == task


def score(packets, truth, predictions):
    if set(packets) != set(predictions):
        raise ValueError("Incomplete prediction batch")
    results = {}
    for cat, unit in UNITS.items():
        domain, expected, actual = set(), {}, {}
        for name, packet in packets.items():
            domain.update((name, k) for k in universe(packet, cat))
            for family, key, label, _ in truth[name]["findings"]:
                if family == cat:
                    if (name, key) in expected:
                        raise ValueError("Duplicate truth")
                    expected[name, key] = label
            if set(predictions[name]) - UNITS.keys():
                raise ValueError("Unregistered category")
            for key, label in predictions[name].get(cat, {}).items():
                actual[name, key] = label
        if not (expected.keys() | actual.keys()) <= domain or (
                set(actual.values()) | set(expected.values())) - set(TASKS[1:]):
            raise ValueError("Unknown decision or key")
        result = {"unit": unit, "n": len(domain)}
        for task in TASKS:
            yes = {k for k, v in expected.items() if target(cat, v, task)}
            found = {k for k, v in actual.items() if task == "detect" or v == task}
            result[task] = metrics(len(yes & found), len(found - yes), len(domain - yes - found),
                                   len(yes - found))
            result[task].update(false_positives=sorted(found-yes), false_negatives=sorted(yes-found))
        results[cat] = result
    return results
