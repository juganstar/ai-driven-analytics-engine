"""Aggregate a normalized event stream without releasing individual identities."""

from .profile import quote
from .quality import rows


def segments(db, stream, dimensions=()):
    """Input columns: item, event_id, account, day, period, region, amount, tail.

    The caller supplies nonnegative decimal amounts and safe grouping columns.
    Aggregate lines to each entity before measuring maximum exposure.
    """
    dims = ", ".join(map(quote, dimensions))
    prefix = dims + ", " if dims else ""
    grouping = "GROUP BY " + dims if dims else ""
    ordering = "ORDER BY " + dims if dims else ""
    return rows(db, f"""
        WITH enriched AS (
            SELECT *,
                sum(amount) OVER (PARTITION BY {prefix}event_id) AS event_total,
                sum(amount) OVER (PARTITION BY {prefix}day) AS day_total,
                sum(amount) OVER (PARTITION BY {prefix}account) AS account_total,
                sum(amount) OVER (PARTITION BY {prefix}region) AS region_total
            FROM {quote(stream)}
        )
        SELECT {prefix}count(*) AS lines, count(DISTINCT item) AS items,
               count(DISTINCT event_id) AS events, count(DISTINCT day) AS days,
               count(DISTINCT period) AS periods, count(DISTINCT account) AS known_accounts,
               count(DISTINCT region) AS regions, countif(tail) AS extremes,
               count(DISTINCT account) FILTER (WHERE tail) AS tail_accounts,
               count(DISTINCT day) FILTER (WHERE tail) AS tail_days,
               sum(amount) AS gross, max(event_total) AS largest_event,
               max(day_total) AS largest_day, sum(amount)-max(event_total) AS residual,
               countif(account IS NULL) AS unknown_lines,
               coalesce(sum(amount) FILTER (WHERE account IS NULL),0) AS unknown_gross,
               max(account_total) FILTER (WHERE account IS NOT NULL) AS largest_known,
               first(region ORDER BY region_total DESC, region) AS leading_region,
               max(region_total) AS region_gross,
               coalesce(sum(amount) FILTER (WHERE tail),0) AS tail_gross
        FROM enriched {grouping} {ordering}
    """)


def rank_items(db, stream, min_events=1, min_periods=1, method="gross"):
    """Return all qualifying items, with deterministic tie breaks and no weights."""
    ordering = {"gross": "gross DESC, item", "frequency": "events DESC, gross DESC, item",
                "event": "gross-largest_event DESC, gross DESC, item",
                "day": "gross-largest_day DESC, gross DESC, item"}
    if min_events < 1 or min_periods < 1:
        raise ValueError("Support thresholds must be positive")
    return rows(db, f"""
        WITH grouped AS (
            SELECT item, event_id, period, day, amount,
                   sum(amount) OVER (PARTITION BY item,event_id) AS event_sum,
                   sum(amount) OVER (PARTITION BY item,day) AS day_sum
            FROM {quote(stream)}
        ), stats AS (
            SELECT item, count(*) AS lines, count(DISTINCT event_id) AS events,
                   count(DISTINCT period) AS periods, sum(amount) AS gross,
                   max(event_sum) AS largest_event, max(day_sum) AS largest_day
            FROM grouped GROUP BY item
        )
        SELECT * FROM stats WHERE events >= {int(min_events)} AND periods >= {int(min_periods)}
        ORDER BY {ordering[method]}
    """)
