# Pattern Candidate

> Documents a solution approach observed during delivery that may be generalizable into a reusable registry asset. Pattern candidates are evaluated for abstraction quality, validation evidence, and cross-engagement applicability before promotion to the pattern library.

---

## Candidate Header

| Field | Value |
|---|---|
| Candidate ID | Unique identifier following the pattern `PC-YYYY-NNN`, e.g., `PC-2026-007` |
| Source Request | The request or incident where this pattern was first observed, e.g., `REQ-2026-0042` |
| Source Capability | The skill or workflow that produced this pattern, e.g., `notebook-builder` or `pipeline-builder` |
| Submitted By | Name of the person proposing this as a pattern candidate |
| Submission Date | ISO 8601 date of submission |
| Status | Submitted / Under Review / Approved / Rejected / Promoted |

---

## Problem Description

Describe the problem this pattern solves in general terms, abstracted from the specific customer context where it was first observed. The description should resonate with anyone who has encountered the same class of problem.

Example: "When ingesting data from source systems into the bronze layer, source schemas can change without notice (columns added, renamed, or removed). Standard `SELECT *` ingestion captures these changes silently, which then causes downstream silver-layer notebooks to fail when they reference columns by name. The problem is detecting and handling schema drift at the bronze-to-silver boundary before it causes pipeline failures."

**Problem Frequency**: How often this problem is expected to occur across engagements. Rare (seen once) / Occasional (seen in 2-3 engagements) / Common (expected in most engagements) / Universal (affects every engagement).

---

## Solution Summary

Describe the solution approach in concrete but generalizable terms. Include enough technical detail for an engineer to understand the mechanism without referencing customer-specific implementation.

Example: "Before each silver-layer notebook executes its transformation logic, it runs a schema comparison step that: (1) reads the current bronze table schema using Spark metadata, (2) loads the contracted column list from the data contract for the target silver entity, (3) compares the two schemas to detect additions, removals, and type changes, (4) logs the comparison result to the control metadata lakehouse, and (5) proceeds with transformation using only contracted columns (ignoring additions) or halts with an actionable error if contracted columns are missing or have type changes."

---

## Quality Evidence

Demonstrate that this solution has been validated in at least one real engagement.

| # | Evidence Type | Description | Result |
|---|---|---|---|
| 1 | Unit Test | Tested with 5 schema drift scenarios: column addition, column removal, column rename, type change, no change | All 5 scenarios handled correctly: additions ignored, removals and renames caught with actionable error, type changes flagged, no-change runs proceeded normally |
| 2 | Integration Test | Full pipeline run with a simulated source schema change (added column) on a 50,000-row bronze table | Schema drift detected and logged; silver notebook proceeded with contracted columns only; gold layer unaffected |
| 3 | Production Validation | Deployed on `nb_silver_sales_orders` for Contoso; ran for 30 days including 2 actual source schema additions | Both schema additions detected, logged, and handled without pipeline failure. Zero manual intervention required. |

---

## Abstraction Assessment

Evaluate how well this solution can be generalized beyond the specific context where it was first implemented.

| Dimension | Rating (Low/Med/High) | Justification |
|---|---|---|
| Customer Independence | High / Medium / Low -- can this pattern be applied to any customer without customer-specific modifications? | Explain what is customer-specific vs. generic. Example: "High -- the pattern is fully parameterized; customer-specific values (table names, contracted columns) are passed as parameters." |
| Domain Independence | High / Medium / Low -- does this pattern work across data domains (sales, finance, HR, etc.)? | Explain any domain-specific assumptions. Example: "High -- the pattern operates on schema metadata, not on domain-specific business logic." |
| Technology Independence | High / Medium / Low -- does this pattern depend on specific Fabric features or versions? | Explain technology dependencies. Example: "Medium -- depends on Delta Lake table metadata and PySpark DataFrame schema inspection. Would not work with non-Delta table formats." |
| Complexity | Low / Medium / High -- how complex is the pattern to implement and maintain? | Example: "Low -- single function (30 lines of PySpark) added to the notebook before the main transformation logic." |
| Overall Abstraction Quality | High / Medium / Low -- aggregate assessment | If any dimension is Low, overall should be Medium or Low unless the Low dimension has a clear mitigation path. |

---

## Proposed Category

Recommend which registry category this pattern should be filed under if promoted.

| Field | Value |
|---|---|
| Category | Notebook Pattern / Pipeline Pattern / DAX Pattern / DQ Pattern / Integration Pattern / Transformation Pattern / Governance Pattern |
| Subcategory | More specific classification, e.g., "Schema Management" or "Change Detection" |
| Suggested Registry ID | Proposed ID if promoted, e.g., `REG-NB-016` (next available in the notebook pattern series) |
| Related Registry Assets | Existing assets this pattern complements or extends, e.g., "Extends `REG-NB-001` (Bronze-to-Silver Column Selection Pattern) by adding pre-execution drift detection" |

---

## Customization Points

Identify the parameters that would need to be configured when applying this pattern to a new engagement.

| # | Parameter | Type | Required | Description |
|---|---|---|---|---|
| 1 | `source_table` | str | Yes | Fully qualified name of the bronze table to inspect, e.g., `lh_contoso_bronze.sap_vbak` |
| 2 | `contracted_columns` | List[dict] | Yes | List of column definitions from the data contract, each with `name` and `type` fields |
| 3 | `drift_action_on_addition` | str | No (default: "log_and_continue") | What to do when new columns are found: `log_and_continue` or `log_and_halt` |
| 4 | `drift_action_on_removal` | str | No (default: "log_and_halt") | What to do when contracted columns are missing: `log_and_halt` (recommended) or `log_and_continue_with_nulls` |
| 5 | `drift_action_on_type_change` | str | No (default: "log_and_halt") | What to do when a column type changes: `log_and_halt` (recommended) or `log_and_cast` |
| 6 | `control_table` | str | No (default: `lh_{customer}_control.schema_drift_log`) | Where to log drift events |

---

## Recommendation

| Field | Value |
|---|---|
| Recommendation | Promote / Defer / Reject |
| Rationale | Explain why this candidate should or should not be promoted. Reference the abstraction assessment, quality evidence, and problem frequency. Example: "Promote -- the pattern addresses a universal problem (schema drift), has been validated in production, is fully parameterized with no customer-specific logic, and can be applied to all silver-layer notebooks across all engagements." |
| Conditions | Any conditions that must be met before promotion, e.g., "Must add support for nested/struct column comparison before promotion" or "No conditions -- ready for immediate promotion" |
| Reviewer | Name of the reviewer who evaluated this candidate |
| Review Date | ISO 8601 date of review |
