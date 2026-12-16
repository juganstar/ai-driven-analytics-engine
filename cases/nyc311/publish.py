"""Release only the frozen, independently recalculated D027 aggregates."""
from pathlib import Path

from engine.reporting import cards, comparison, page, percent, table
from . import screen, source

REPORTS = Path("reports/nyc311")
CITY = (348241, 150636, 51784, 30041, 2639, 99, 49046, 1319)
LEADERS = {
    "UNSANITARY CONDITION": (10000, 9771, 7076, 3866, 28, 0, 7048, 0),
    "PLUMBING": (7409, 6953, 4315, 2218, 25, 0, 4290, 0),
    "DOOR/WINDOW": (4925, 4812, 3530, 1862, 23, 0, 3507, 0),
}
MIX = {20: (24, 3952, 2466, 3303, 1769, .5922775953, .5705204919, 12),
       50: (17, 3577, 2294, 3076, 1678, .6050404752, .5846394652, 9)}
DIGEST = "47cd9baed5e3cbe31b8414ab806f91913dcf789f41baace614e39e54b9b55e0a"


def validate(results, adjustments):
    groups = results[screen.GROUP]
    city = tuple(map(sum, zip(*groups.values())))
    leaders = screen.ranked(groups, 2)[:3]
    channels = results[screen.DIMS[-1]]
    raw = [channels["HPD", "PLUMBING", k] for k in ("PHONE", "ONLINE")]
    source.require(city == CITY and len(groups) == 174 and adjustments == MIX
                   and [(v[0], v[2]) for v in raw] == [(4041, 2511), (3368, 1804)]
                   and leaders == [("HPD", k) for k in LEADERS]
                   and all(groups[k] == LEADERS[k[1]] for k in leaders)
                   and all(screen.ranked(groups, i)[:3] == leaders for i in (3, 6)),
                   "Changed D027 evidence. Withhold reports for review.")
    return {"city": city, "leaders": {k[1]: groups[k] for k in leaders}, "mix": adjustments}


def replay():
    mix = {}
    results = screen.run((*screen.DIMS, screen.MATCH), adjustments=mix)
    source.require(source.verify()["snapshot_sha256"] == DIGEST, "Snapshot drift")
    return validate(results, mix)


def render(data):
    source.require(data == dict(city=CITY, leaders=LEADERS, mix=MIX), "Unverified aggregates")
    groups = data["leaders"]
    bars = comparison([(k.capitalize(), f"{v[2]:,} of {v[0]:,} · {percent(v[2]/v[0])}",
                        v[2], 10000, "teal" if i == 0 else "blue")
                       for i, (k, v) in enumerate(groups.items())])
    stats = cards([("January requests", "348,241", "All agencies · 174 groups"),
                   ("Seven-day flags", "51,784", "14.87% of requests"),
                   ("Top three groups", "14,921", "28.81% of flags")])
    executive = f"""
    <small>Executive brief · January 2025 creations</small>
    <h1>Where should a closure review begin?</h1>
    <p class="lede">Start with unsanitary conditions at Housing Preservation and Development
    (HPD). Of 10,000 requests, 7,048 closed after seven days and 28 had no closure date.</p>
    {stats}
    <h2>HPD has the three largest flag counts</h2>
    <p>Bars show requests without valid closure within seven days on a common 0–10,000 scale.
    Rates use all requests in each group.</p>{bars}
    <p>Door/window has the highest rate of the three. Unsanitary conditions lead by volume of
    flags even at thirty days and when counting only recorded late closures at seven days.</p>
    <h2>Which step takes time?</h2>
    <p>The timestamps cannot distinguish inspection waits from administrative delays.
    A future review would need authorized evidence on assignment, inspection and closure.
    The seven-day window measures recorded handling. It establishes neither service failure nor cause.</p>
    <p class="callout">D028 · The project owner approved this recommendation for future
    investigation only. No new access, intervention or routing change is authorized.</p>"""
    totals = table(["Scope", "Requests", "Late", "Missing", "Invalid", "Flags"],
                   [[k, *(f"{v[i]:,}" for i in (0, 6, 4, 5, 2))]
                    for k, v in [("City", data["city"]), *((k.capitalize(), v) for k, v in groups.items())]])
    support = table(["Min per channel", "Cells", "Phone flags / n", "Online flags / n",
                     "Adj. phone", "Adj. online"],
                    [[m, n, f"{hp:,} / {p:,}", f"{ho:,} / {o:,}", percent(a), percent(b)]
                     for m, (n, p, hp, o, ho, a, b, _) in sorted(data["mix"].items())])
    technical = f"""
    <small>Technical record · January 2025 creations</small><h1>Reproducing the seven-day screen</h1>
    <p>Count one request per source key. Include closures from creation through 168 hours
    inclusive in NYC wall time. Flags combine later valid dates, absent dates and invalid
    dates (unparseable, reversed or after capture). All 99 invalid dates were reversed.
    Status is separate. Rank 174 agency and problem groups by flags, breaking ties alphabetically.</p>
    {totals}
    <p>The HPD rows are subsets of the city. Status and closure presence disagree on 1,319
    requests, which may overlap flags. This screen establishes neither compliance nor historical backlog.</p>
    <h2>Why exactly 10,000?</h2>
    <p>Both source counts were 348,241. Eight pages of 40,000 and one of 28,241
    contained individual requests. No problem filter, grouped query or top-10,000 limit
    applied. DuckDB and direct Python replay matched every source position, all distinct
    keys and group counts. The total is local to this snapshot.</p>
    <h2>HPD plumbing · channel comparison</h2>
    <p>Phone (2,511/4,041) exceeded online (1,804/3,368) by 8.58 percentage points.
    Within each supported borough and nonblank detail cell, weight both channel rates
    by the cell's share of pooled supported requests. Raw counts below use that subset.</p>
    {support}
    <p>At 20 per channel the adjusted gap is 2.18 points across 7,255 requests.
    The five-point prediction failed. Phone was higher in 12 of 24 cells. Selection and coding
    differences remain possible. No causal effect can be inferred.</p>
    <h2>Offline verification</h2><p>Run <code>python -m cases.nyc311.publish</code>
    with the preserved pages. Ordered response SHA-256 <code>{DIGEST}</code>.
    Same author, independent SQL and Python calculations. Three of three iterations used.</p>"""
    footer = ("City of New York · NYC Open Data · erm2-nwe9 · Captured 16 December 2026. "
              "Codex-assisted interpretation · Internal review only.")
    return {f"{name}.html": page(f"NYC 311 | {name.title()}", f'NYC 311 <span>Service requests</span>'
            f'<div><a href="{other}.html">{other.title()} report</a></div>', body, footer)
            for name, other, body in (("executive", "technical", executive),
                                      ("technical", "executive", technical))}


if __name__ == "__main__":
    pages = render(replay())
    REPORTS.mkdir(parents=True, exist_ok=True)
    for name, html in pages.items():
        (REPORTS / name).write_bytes(html.encode())
