# M6 | NYC 311 intake and session handoff

**Historical intake scope, superseded for analysis by [D027](NYC311_PLAN.md)** — D025 authorizes acquisition and preparation only. The January 2025 snapshot is locally available. At intake there was no profiling or analysis. The subsequent [diagnostic](NYC311_FINDINGS.md) used all three passes. D028 approves the recommendation only. Do not copy the retail policies, thresholds, catalog or business objective into this case.

## Start a fresh session

1. Read [AGENTS.md](../AGENTS.md), [PROJECT_STATE.md](../PROJECT_STATE.md) and [TASKS.md](../TASKS.md) in order. Check the latest owner instruction. Read this page, the [configuration](../cases/nyc311/config.json) and [pinned manifest](../cases/nyc311/snapshot.json).
2. Work from the repository root using the existing Python 3.12 environment. The command below performs only an offline transfer check. It requires the nine original local pages and their receipt. Never print rows or individual request keys.
3. Stop after verification unless the owner has authorized a further phase. The D027 objective and KPIs are frozen. No further exploration is authorized. The owner retains authority over transformations and release.

```powershell
.\.venv\Scripts\python.exe -m cases.nyc311.source
```

The expected result is 348,241 records and 130,734,254 response bytes. Ordered SHA-256 is `47cd9baed5e3cbe31b8414ab806f91913dcf789f41baace614e39e54b9b55e0a`. Stop on any discrepancy. No data downloads or retail rebuilds are part of offline verification.

## Provenance and use

- **Source** — City of New York, NYC 311 via [NYC Open Data, 311 Service Requests from 2020 to Present](https://data.cityofnewyork.us/d/erm2-nwe9), dataset `erm2-nwe9`. The [publisher catalog](https://data.nyc.gov/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9) documents service requests routed to agencies. This is not a census of all 311 communications.
- **Documentation** — [Official schema and attachment metadata](https://data.cityofnewyork.us/api/views/erm2-nwe9.json), [API reference](https://dev.socrata.com/foundry/data.cityofnewyork.us/erm2-nwe9), [NYC field and dataset changes](https://www.nyc.gov/opendata/news/all-news/311-Service-Requests-Updates). The catalog lists `311_ServiceRequest_2020-present_DataDictionary_Updated_2025.xlsx` under Attachments, asset `c5cc6926-45bb-4af3-8aab-0ee6a29bcf4d`. Field definitions here use the live schema. The separate workbook was not required for intake.
- **Terms checked 16 December 2026** — The [NYC Open Data FAQ](https://www.nyc.gov/opendata/get-started/FAQs) states that Open Data use is unrestricted. The City's [technical standards manual, section 2.3.2](https://www.nyc.gov/content/dam/nycgov/opendata/downloads/open-data-coordinators/NYC_OpenData_TechnicalStandardsManual.pdf#page=6) describes public use without a licensing requirement. The API metadata supplied no named license. Do not assign a Creative Commons license. Follow [NYC.gov terms](https://www.nyc.gov/main/terms-of-use) and [privacy policy](https://www.nyc.gov/main/nyc-gov-privacy-policy). City materials carry no guarantee of accuracy, completeness or continued availability. Retain attribution, check for provider-specific changes before release and do not imply City endorsement. Local-only handling and owner review are project controls.
- **Capture** — 2026-12-16 22:58:09–22:59:21 UTC. Publisher rows-updated timestamp was 02:32:02 UTC on 16 December at both boundaries. Each response reported Last-Modified at 02:32:12 UTC. The City updates this dataset daily. The snapshot represents January creations as returned at retrieval time. Later status and closure information may be present. It cannot reconstruct an end-of-January historical state without further evidence.

## Extraction contract

The [acquisition script](../cases/nyc311/acquire.ps1) uses HTTPS GET requests to the official JSON resource. Only the creation timestamp filters inclusion. Interpret the supplied calendar timestamps as New York wall time without conversion. Use a half-open interval to include the whole of January 31. No status, agency, closure, borough or completeness restrictions apply.

```text
GET https://data.cityofnewyork.us/resource/erm2-nwe9.json
$where  created_date >= '2025-01-01T00:00:00.000' AND created_date < '2025-02-01T00:00:00.000'
$select unique_key,created_date,closed_date,agency,agency_name,complaint_type,descriptor,status,due_date,resolution_action_updated_date,borough,open_data_channel_type
$order  created_date ASC,unique_key ASC,:id ASC
$limit  40000
$offset 0, 40000, 80000, 120000, 160000, 200000, 240000, 280000, 320000
```

One offset per request. The system row ID breaks ordering ties and is excluded from returned fields. See [Socrata limits](https://dev.socrata.com/docs/queries/limit.html). Before and after download, the same filter with `$select=count(*) as total` returned 348,241. Eight full responses and a final 28,241 records matched that count. Capture checks were limited to transport integrity, permitted keys, time scope and ordering. These controls do not establish transactional isolation across the live API, real-world completeness or the validity of any individual request.

## Operational field selection

| API fields | Role and boundary |
| --- | --- |
| unique_key | Publisher's request reference. Local linkage only. Never expose as a public identifier |
| created_date, closed_date | Creation and responding-agency closure timestamps. Selection uses creation only |
| agency, agency_name | Responding agency code and name |
| complaint_type, descriptor | Problem and Problem Detail. NYC retained the earlier API field names. Detail can be optional |
| status | Published request state at extraction |
| due_date | Agency update expectation. Do not assume a final resolution deadline |
| resolution_action_updated_date | Most recent agency update as defined by the publisher |
| borough | Coarse geography only |
| open_data_channel_type | Source channel |

The query excludes personal contact data, street and incident addresses, intersections, ZIP codes, building and parcel references, fine geographic subdivisions, coordinates, spatial objects, additional details and resolution narratives. Request keys and combinations of fields can still enable linkage. Keep raw pages in ignored `data/nyc311/2025-01/`. Never submit rows to an AI service or commit them.

## Framework interface

The [adapter](../cases/nyc311/source.py) exposes `register(db)` for a fresh in-memory DuckDB connection. It first verifies the snapshot, then defines a temporary `records` view over the pinned pages. D027 and the [unified CLI](EXECUTION.md) exercised the real cohort. No analytical task starts automatically.

- The original JSON pages are authoritative. Page filename maps to `__sheet`, one-based array position to `__row` and page SHA-256 plus position to `__id`. This lineage is independent of request key uniqueness.
- Field ordering follows config. Timestamps remain source strings. `EXPECTED` covers transport tags and `IDENTIFIERS` identifies the request key. Missing properties and JSON null both project to SQL NULL with the null tag. Empty strings remain distinct. The original pages preserve any distinction absent from the projection.
- Future date parsing or case-specific rules need a separately documented design. Follow the [quality method](QUALITY_METHOD.md) only after authorization. Keep outputs and temporary connections isolated from retail.

## Recovery on a different workstation

Prefer restoring the exact ignored folder including `receipt.json` from the preserved local snapshot. Git contains only configuration, code and aggregate provenance. The ordered digest covers the original JSON response bytes concatenated in numeric offset order, without separators or receipt metadata. The manifest also records each URL, response size, SHA-256 and retrieval time.

If a fresh acquisition is necessary and the target is absent, use PowerShell 7.5 or later with normal HTTPS verification. The downloader creates a separate staging folder and refuses to replace an existing snapshot.

```powershell
.\cases\nyc311\acquire.ps1
# Supply the exact staging directory printed by the successful download.
$stage = Read-Host 'Staging directory'
.\.venv\Scripts\python.exe -m cases.nyc311.source --accept-stage $stage
```

The second command accepts only identical page bytes in the original order. Receipt timestamps may differ. If the live data has changed, preserve the staged copy separately and request a new version decision. Never replace a digest to force a match.
