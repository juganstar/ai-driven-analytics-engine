"""Offline HTML components. Labels are text, bodies and table cells are trusted markup."""
import json
from decimal import Decimal
from html import escape
from pathlib import Path

from plotly.offline import get_plotlyjs

HERE = Path(__file__).parent


def money(amount, symbol="£"):
    if amount is None:
        return "Unavailable"
    value = Decimal(str(amount))
    return f"{'−' if value < 0 else ''}{symbol}{abs(value):,.2f}"


def percent(value, digits=2):
    if value is None:
        return "Unavailable"
    return f"{Decimal(str(value)):.{digits}%}".replace("-", "−")


def bar(value, total=1, color="teal"):
    if value is None or not total:
        return "Unavailable"
    width = 100 * Decimal(str(value)) / Decimal(str(total))
    if not 0 <= width <= 100:
        raise ValueError("Bar outside its stated range")
    return (f'<span class="track" aria-hidden="true"><i class="{color}" '
            f'style="width:{width:.6f}%"></i></span>')


def comparison(rows):
    """Common-scale rows with direct labels, including small and zero values."""
    return "".join(f'<div class="compare"><span>{escape(label)}</span><b>{text}</b>'
                   f'{bar(value, total, color)}</div>'
                   for label, text, value, total, color in rows)


def cards(rows):
    return '<div class="cards">' + "".join(
        f'<div><small>{escape(label)}</small><strong>{escape(value)}</strong>'
        f'<span>{escape(note)}</span></div>' for label, value, note in rows) + '</div>'


def table(head, rows):
    headers = "".join(f'<th scope="col">{escape(h)}</th>' for h in head)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
                   for row in rows)
    return (f'<div class="scroll" tabindex="0"><table><thead><tr>{headers}</tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def choice(key, options, label, dropdown=False):
    if dropdown:
        markup = "".join(f'<option value="{k}">{escape(v)}</option>' for k, v in options.items())
        return f'<select aria-label="{label}" data-select="{key}">{markup}</select>'
    buttons = "".join(f'<button type="button" data-value="{k}" '
                      f'aria-pressed="{str(i == 0).lower()}">{escape(v)}</button>'
                      for i, (k, v) in enumerate(options.items()))
    return f'<div role="group" aria-label="{label}" data-select="{key}">{buttons}</div>'


def views(group, content):
    return "".join(f'<section data-group="{group}" data-key="{k}"'
                   f'{" hidden" if index else ""}>{v}</section>'
                   for index, (k, v) in enumerate(content.items()))


def columns(series, title):
    """Use supplied values for geometry and supplied formatted labels for text."""
    payload = escape(json.dumps(series, allow_nan=False), quote=True)
    return f'<div class="plot" role="img" aria-label="{escape(title)}" data-series="{payload}"></div>'


def page(title, brand, body, footer, interactive=False):
    css = (HERE / "report.css").read_text(encoding="utf-8")
    scripts = ""
    if interactive:
        client = (HERE / "report.js").read_text(encoding="utf-8")
        license_text = (HERE / "plotly-license.txt").read_text(encoding="utf-8")
        scripts = (f"<!-- {license_text} -->\n<script>{get_plotlyjs()}</script>\n"
                   f"<script>{client}</script>")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><style>{css}</style></head>
<body class="{'dashboard' if interactive else 'paper'}">
<header><div class="wrap split"><div class="brand"><svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true">
<path fill="#66e5c4" d="M1 13h6v12H1zM10 6h6v19h-6zM19 1h6v24h-6z"/></svg>
{brand}</div></div></header>
<main class="wrap">{body}</main>
<footer class="wrap">{footer}</footer>{scripts}
</body></html>
"""
