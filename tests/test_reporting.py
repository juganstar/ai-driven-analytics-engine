"""Presentation tests against released evidence, independent of an installed local snapshot."""
from decimal import Decimal
from html import unescape
import json
import re

import pytest

from cases.publish import CLASSES, METHODS, ROOT, SCENARIOS, load, publish, render
from engine.reporting import bar, cards, money, percent


def gbp(value):
    return f"£{Decimal(value):,.2f}".replace("£-", "−£")


def markup(report):
    return report.split("<script>")[0]


def test_generic_formatting():
    assert "Wind &amp; rain" in cards([("Wind & rain", "12", "stations")])
    assert money(None) == percent(None) == bar(None) == "Unavailable"
    assert money(0, "$") == "$0.00"
    assert bar(2, 0) == "Unavailable"
    with pytest.raises(ValueError):
        bar(3, 2)


def test_bytes_and_local_links(tmp_path):
    publish(tmp_path)
    for name, result in render(load()).items():
        assert (tmp_path / name).read_bytes() == result.encode()
        committed = ROOT / "reports" / name
        assert committed.read_text(encoding="utf-8") == result.replace("\r\n", "\n")
        assert "<script src=" not in markup(result)
        for link in re.findall(r'href="([^"]+)"', markup(result)):
            if not link.startswith("https://"):
                assert (committed.parent / link).is_file()


def test_amounts_from_evidence():
    d = load()
    b = d["business"]
    amounts = [r["gross"] for k in ("quarter", "classes", "months", "mix", "candidates") for r in b[k]]
    amounts += [r["residual"] for r in b["candidates"]]
    amounts += [r["top_five_gbp_in_scope"] for r in b["rankings"].values()]
    amounts += [s[k] for s in d["scenarios"].values() for k in ("total", "delta")]
    amounts += [d["window"]["paired_absolute_gbp"], b["quarter"][0]["tail_gross"],
                b["quarter"][0]["unknown_gross"]]
    allowed = set(map(gbp, amounts))
    for report in render(d).values():
        content = markup(report)
        shown = re.findall(r"−?£[\d,]+\.\d{2}(?!\d)", content)
        assert len(shown) == content.count("£") > 0
        assert set(shown) <= allowed
        assert gbp(b["quarter"][0]["gross"]) in shown


def test_chart_scope_and_measure():
    d = load()
    b = d["business"]
    html = markup(render(d)["dashboard.html"])
    plots = re.findall(r'data-series="([^"]+)"', html)
    assert len(plots) == 10
    for i, category in enumerate([None, *CLASSES]):
        rows = [r for r in b["mix"] if r["category"] == category] if category else b["months"]
        for offset, field in enumerate(["gross", "events"]):
            chart = json.loads(unescape(plots[2 * i + offset]))
            assert [r["label"] for r in chart] == ["July", "August", "September"]
            for point, row in zip(chart, rows, strict=True):
                assert Decimal(str(point["value"])) == Decimal(row[field])
                assert point["text"] == (gbp(row[field]) if not offset else f'{row[field]} invoices')


def test_rankings_and_concentration():
    d = load()
    b = d["business"]
    html = markup(render(d)["dashboard.html"])
    candidates = {r["item"]: r for r in b["candidates"]}
    for method, name in METHODS.items():
        rank = b["rankings"][method]
        row = unescape(html).split(f"<td>{name}</td>")[1].split("</tr>")[0]
        codes = re.findall(r"<td>(.*?)</td>", row)
        assert [re.sub("<[^>]+>", "", x) for x in codes[:5]] == rank["top_five"]
        assert f'{rank["common_with_proposed"]} / 5' in codes[5]
        if method in ("proposed", "merchandise"):
            for n, code in enumerate(rank["top_five"], 1):
                r = candidates[code]
                section = html.split(f'data-group="mandate" data-key="{method}"')[1]
                display = section.split(f"{n} &nbsp; {code}</b>")[1].split("</tr>")[0]
                assert gbp(r["gross"]) in display and gbp(r["residual"]) in display
                for key in ("event_share", "day_share"):
                    assert f"{r[key]:.2%}" in display


def test_hypothetical_treatments_and_quality():
    d = load()
    dashboard = markup(render(d)["dashboard.html"])
    assert "11,812 additional exclusions" in dashboard
    assert "97.103%" in dashboard and "77.233%" in dashboard
    sensitivity = dashboard.split('data-group="section" data-key="sensitivity"')[1]
    for key, label in SCENARIOS.items():
        r = d["scenarios"][key]
        row = sensitivity.split(f"<td>{label}</td>")[1].split("</tr>")[0]
        assert gbp(r["total"]) in row and gbp(r["delta"]) in row
        if key != "baseline":
            ratio = Decimal(r["total"]) / Decimal(d["business"]["quarter"][0]["gross"]) - 1
            assert f"{ratio:.2%}".replace("-", "−") in row


@pytest.mark.parametrize("target", ["validation", "empty", "classes", "control", "delta", "ranking"])
def test_withhold_on_drift(target):
    d = load()
    b = d["business"]
    if target == "validation":
        b["validation"] = None
    elif target == "empty":
        b["quarter"][0]["lines"] = 0
    elif target == "classes":
        b["classes"][0]["gross"] = "0"
    elif target == "control":
        d["controls"]["after"]["lines"] -= 1
    elif target == "delta":
        d["scenarios"]["known_customer"]["delta"] = "0"
    else:
        b["rankings"]["proposed"]["top_five"].reverse()
    with pytest.raises(ValueError):
        render(d)
