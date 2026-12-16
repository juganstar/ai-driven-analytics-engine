# NYC 311 | Where to investigate closure delays

Internal evidence for owner review under D027. [Frozen plan and prediction log](NYC311_PLAN.md) | [City of New York source and capture](NYC311_INTAKE.md). January 2025 creations as returned on 16 December 2026. A later closure can be recorded after January. This cannot establish the historical month-end backlog, the time to first service, the duration of a physical problem or compliance.

## Recommendation approved under D028

**Future investigation only.** Ask HPD operations to review unsanitary conditions first. Compare cases closed within seven days, between seven and thirty days, and beyond thirty days across boroughs. Obtain authorization before accessing any further records. Request stage timestamps for assignment, inspection, follow-up and administrative closure plus urgency and access exceptions. Identify the stage with the largest recurring wait within comparable cases. A long scheduling wait would justify testing an appointment review. A long post-service interval would justify testing closure documentation reminders. Preserve urgent handling and monitor repeat reports alongside the seven-day measure before expanding any pilot. No pilot, new data access or staffing change is authorized.

## N1 | Observed anomaly, high confidence in counts

Of 348,241 requests, 51,784 (14.87%) lacked a valid recorded closure within seven days. Of those, 49,046 closed later, 2,639 had no date and 99 had reversed dates. Three HPD groups account for 14,921/51,784 (28.81%). Ranking by count measures review volume. Door/window has the highest rate among these three.

| HPD problem | All | >1 day or unknown | >7 days or unknown | Seven-day rate | Recorded later than seven | Missing | Reversed | >30 days or unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Unsanitary condition | 10,000 | 9,771 | 7,076 | 70.76% | 7,048 | 28 | 0 | 3,866 |
| Plumbing | 7,409 | 6,953 | 4,315 | 58.24% | 4,290 | 25 | 0 | 2,218 |
| Door/window | 4,925 | 4,812 | 3,530 | 71.68% | 3,507 | 23 | 0 | 1,862 |

Iteration 1 supported both predictions across 174 groups. The same three lead in order at thirty days (30,041 citywide) and on observed late closures alone. At one day (150,636 citywide) HPD heat/hot water moves ahead of unsanitary and plumbing, displacing door/window. Heat falls from 51,645/67,229 at one day to 64/67,229 at seven. Volume alone selects NYPD residential noise (70,837), HPD heat and NYPD illegal parking (43,139). Both NYPD groups have zero seven-day flags. Service obligations can differ substantially.

Iteration 2 supported persistence. Hypothetically omitting 22 January, the leader's peak day (347/477), leaves the same three in order with 6,729/9,523, 4,068/6,985 and 3,363/4,689. Leader share barely moves from 7,076/51,784 to 6,729/49,262 (both 13.66%). Five creation periods range from 70.22% (1,563/2,226) to 71.29% (1,674/2,348). Phone accounts for 3,996/5,690 and online 3,080/4,310. Every borough exceeds half, from Staten Island (114/208) to Manhattan (1,432/1,853). Bronx has the largest count (2,334/3,536). This supports a cross-borough review. Severity, case complexity and administrative practice remain plausible explanations.

## N2 | Potential business exception, cause unverified

Iteration 3 rejected the predicted five-point residual phone gap for plumbing. Phone 2,511/4,041 versus online 1,804/3,368 gives 8.58 points. The 24 comparable borough and detail combinations cover 3,952/4,041 phone and 3,303/3,368 online. Raw supported rates are 2,466/3,952 and 1,769/3,303. Giving each channel the pooled mix of 7,255 requests yields 59.23% versus 57.05%, a 2.18 point gap. Phone is higher in 12/24 cells. Raising support from 20 to 50 each leaves 17 cells (3,577 phone and 3,076 online) and 60.50% versus 58.46%. The descriptive gap narrows after weighting for observed case mix. Compare like cases before redirecting calls. Selection into channels and differences in coding remain unresolved.

## N3 | Observed anomaly, meaning pending data steward review

Ask the steward to explain timestamp order and whether status and closure fields update together. Reversed dates affect 99/345,602 assessable pairs. Closed status without a date affects 1,051/346,385 closed requests. Another 268 non-Closed requests have dates. The combined mismatch is 1,319/348,241 and can overlap other flags. No defect adjudicated. Due dates are update expectations and absent on 346,928 rows.

## Quality and limits

- Completeness and validity passed the planned measurement checks. 3,827,038/4,178,892 cells present, all present values strings. Remaining missing counts are closure 2,639, detail 1,539 and action update 748. All four timestamp fields parse where present. No imputation.
- Uniqueness, relational integrity and traceability show 348,241 distinct nonblank keys, zero typed exact duplicate occurrences, all 348,241 expected source positions reconciled and zero quarantined. No parent register for foreign-key coverage. Accuracy beyond agreement with the pinned pages is unknown.
- Timeliness and stability show 31/31 creation dates, no internal gap. Among 345,503 valid durations the median is 15 hours 6 minutes. Continuous quartiles of 6,900 and 246,859 seconds give 48,920/345,503 strict 1.5 IQR flags. Mixed workflows limit interpretation. No seasonal reference or receipt history.
- Consistency and relevance appear in N3 and N1-N2. Four of four planned timestamp parse checks executed. Three open review items N1-N3. Financial exposure, external accuracy and owner acceptance rates unavailable. No approved cleaning, external releases or causal claims. See the [executive](../reports/nyc311/executive.html) and [technical](../reports/nyc311/technical.html) reports.

Reproduce from repository root with the existing environment using `python -m cases.nyc311.screen`. All results stay local. The JSON replay shares the pinned source and definitions with SQL. It is an independent calculation by the same author. No independent human adjudication.
