"""Frozen retail v1 policy. All source columns pass through unmodified."""

import hashlib
import json
from pathlib import Path

from engine.clean import Rule, pair_query
from engine.profile import quote
from .retail import EXPECTED, activity_query
from .sensitivity import label_query

VERSION = "1.0.0"
POLICY = Path(__file__).with_name("retail_policy.json")
APPROVED_DIGEST = "d91f14097911b3950262a203c499fd5c72717b125362f5f9cb8e3ecf382edab3"
KEYS = [*EXPECTED, *(f"__type_{i}" for i in range(len(EXPECTED)))]
TYPED_KEY = ", ".join(map(quote, KEYS))
SCOPE = "stamp BETWEEN '2010-12-01 08:26:00' AND '2010-12-09 20:01:00'"
MERCH = "SUPPORTED_MERCHANDISE"
ADMIN = "PROVISIONAL_ADMINISTRATIVE_SERVICE"
AMBIG = "AMBIGUOUS"
LOW = "INSUFFICIENT_EVIDENCE"


def approved_policy(path=POLICY):
    config = json.loads(path.read_text(encoding="utf-8"))
    digest = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    if digest != APPROVED_DIGEST:
        raise PermissionError("Classification policy needs new approval")
    return config


def classification(config):
    """Only policy literals from the approved configuration enter this SQL."""
    def options(key):
        return "(" + ",".join("'" + s.replace("'", "''") + "'" for s in config[key]) + ")"

    return f"""
        WITH support AS ({label_query("971.703")}),
        decisions AS (
            SELECT *, CASE
                WHEN code IN {options("ambiguous_codes")} THEN 'owner_ambiguous'
                WHEN variants>1 THEN 'multiple_descriptions'
                WHEN label IS NULL THEN 'absent_label'
                WHEN label IN {options("service_descriptions")} THEN 'exact_service_label'
                WHEN label IN {options("ambiguous_descriptions")} THEN 'uncertain_label'
                WHEN coalesce(positive_invoices,0)<{config["minimum_positive_invoices"]}
                  OR NOT regexp_matches(label,'[A-Z]') OR NOT regexp_matches(code,'[0-9]')
                  THEN 'limited_support'
                ELSE 'recurring_positive_activity' END AS reason
            FROM support
        )
        SELECT *, CASE
            WHEN reason='exact_service_label' THEN '{ADMIN}'
            WHEN reason='recurring_positive_activity' THEN '{MERCH}'
            WHEN reason IN ('absent_label','limited_support') THEN '{LOW}'
            ELSE '{AMBIG}' END AS classification,
            '{config["version"]}' AS policy_version, '{config["approval"]}' AS policy_approval
        FROM decisions
    """


def plan(config):
    def step(name, approval, query, parent="", lookup=False):
        return Rule(name, VERSION, approval, query, parent, lookup)

    # Tables hold only compact keys, pair links or code evidence.
    return (
        step("facts", "D007/P3", activity_query(include_source=True)),
        step("repeat_ids", "P2/P3", f"""
            SELECT __id FROM records QUALIFY count(*) OVER (PARTITION BY {TYPED_KEY})>1
        """, lookup=True),
        step("label_conflicts", "P3/P6", """
            SELECT StockCode FROM records GROUP BY StockCode HAVING count(DISTINCT Description)>1
        """, lookup=True),
        step("time_conflicts", "P3/P6", """
            SELECT Invoice FROM records GROUP BY Invoice HAVING count(DISTINCT InvoiceDate)>1
        """, lookup=True),
        step("country_conflicts", "P3/P6", """
            SELECT "Customer ID" AS account FROM records WHERE "Customer ID" IS NOT NULL
            GROUP BY "Customer ID" HAVING count(DISTINCT Country)>1
        """, lookup=True),
        step("overlap_pairs", "P1/P2", pair_query(
            "facts", KEYS, "__sheet", "__row", "__id", "Year 2009-2010", "Year 2010-2011",
            SCOPE), lookup=True),
        step("profiled", "P2/P3/P6", """
            WITH flags AS (SELECT f.*, r.__id IS NOT NULL AS repeat_candidate,
                   l.StockCode IS NOT NULL AS conflicting_description,
                   t.Invoice IS NOT NULL AS multiple_invoice_times,
                   h.account IS NOT NULL AS multiple_customer_countries,
                   Description IS NULL AS missing_description,
                   __type_2 NOT IN ('str','null') AS unusual_description_type,
                   (marked AND qty>=0) OR (NOT marked AND qty<=0) AS sign_exception,
                   price_gbp=0 AS zero_price, price_gbp<0 AS negative_price,
                   qty NOT BETWEEN -12.5 AND 23.5 AS quantity_iqr,
                   price_gbp NOT BETWEEN -3.1 AND 8.5 AS price_iqr,
                   magnitude>high_fence OR magnitude<low_fence AS magnitude_iqr,
                   eligible AND magnitude>971.703 AS extreme_q3,
                   stamp IS NULL AS invalid_time,
                   stamp<'2011-07-01' OR stamp>='2011-10-01' AS outside_q3,
                   marked IS NOT TRUE AS not_c, code IS NULL OR code='' AS invalid_code,
                   qty IS NULL OR qty=0 AS invalid_units,
                   price_gbp IS NULL OR price_gbp<=0 AS invalid_price,
                   'P2/P3/P6' AS flag_approvals
            FROM facts f LEFT JOIN repeat_ids r USING (__id)
            LEFT JOIN label_conflicts l ON f.StockCode=l.StockCode
            LEFT JOIN time_conflicts t ON f.Invoice=t.Invoice
            LEFT JOIN country_conflicts h ON f."Customer ID"=h.account
            CROSS JOIN (
                SELECT q1-1.5*(q3-q1) AS low_fence, q3+1.5*(q3-q1) AS high_fence
                FROM (SELECT quantile_cont(magnitude::DOUBLE,0.25) AS q1,
                             quantile_cont(magnitude::DOUBLE,0.75) AS q3 FROM facts)
            ) bounds)
            SELECT *, concat_ws(',',
                CASE WHEN missing_customer OR missing_description THEN 'A1' END,
                CASE WHEN multiple_invoice_times OR multiple_customer_countries THEN 'A2' END,
                CASE WHEN conflicting_description OR unusual_description_type OR sign_exception
                          OR invalid_price THEN 'A3' END,
                CASE WHEN stamp>='2011-12-01' OR invalid_time THEN 'A4' END,
                CASE WHEN quantity_iqr OR price_iqr OR magnitude_iqr OR extreme_q3 THEN 'A5' END,
                CASE WHEN eligible THEN 'A6,A7' END,
                CASE WHEN repeat_candidate THEN 'P1,P2' END
            ) AS investigation_refs FROM flags
        """, "facts"),
        step("classification_evidence", config["approval"], classification(config), lookup=True),
        step("curated", "P1/P2/P3/P5/P6/D016", """
            SELECT p.*, c.classification, c.reason, c.positive_invoices, c.descriptions,
                   c.policy_version, c.policy_approval,
                   b.copy_id IS NOT NULL AS historical_copy,
                   coalesce(b.retained_id,a.copy_id) AS paired_id,
                   coalesce(b.occurrence,a.occurrence) AS pair_ordinal,
                   CASE WHEN b.copy_id IS NOT NULL OR a.retained_id IS NOT NULL
                        THEN 'P1' END AS overlap_approval
            FROM profiled p LEFT JOIN classification_evidence c ON p.eligible AND p.code=c.code
            LEFT JOIN overlap_pairs a ON p.__id=a.retained_id
            LEFT JOIN overlap_pairs b ON p.__id=b.copy_id
        """, "profiled"),
        step("q3_all", "D007/P5/P6", "SELECT * FROM curated WHERE eligible", "curated"),
        step("q3_non_service", "P5/D016",
             f"SELECT * FROM q3_all WHERE classification<>'{ADMIN}'", "q3_all"),
        step("q3_merchandise", "P5/D016",
             f"SELECT * FROM q3_all WHERE classification='{MERCH}'", "q3_all"),
        step("q3_uncertain", "P5/D016",
             f"SELECT * FROM q3_all WHERE classification IN ('{AMBIG}','{LOW}')", "q3_all"),
        step("q3_service", "P5/D016",
             f"SELECT * FROM q3_all WHERE classification='{ADMIN}'", "q3_all"),
        step("historical", "P1/P2",
             "SELECT * FROM curated WHERE NOT historical_copy", "curated"),
    )
