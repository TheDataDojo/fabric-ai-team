# Schema Drift Classification Checklist

> Decision tree for classifying detected schema drift into one of four severity levels, each with a defined response action, approval requirement, and timeline. Used by the environment-scout and data-validator skills when schema differences are detected between a source or bronze table and its corresponding data contract.

---

## Checklist Header

| Field | Value |
|---|---|
| Request ID | The request context in which drift was detected, e.g., `REQ-2026-0042` |
| Customer | Customer name, e.g., "Contoso" |
| Entity | The entity where drift was detected, e.g., `lh_contoso_bronze.sap_vbak` |
| Contract Reference | The data contract being compared against, e.g., `data_contract_silver_orders_v1.1` |
| Detected By | Person or system that detected the drift, e.g., "environment-scout during pre-execution schema check" |
| Detection Date | ISO 8601 date of detection |

---

## Decision Tree

Work through the following questions in order. The first matching condition determines the drift classification level.

### Question 1: Are any contracted columns missing from the source?

Contracted columns are columns listed in the data contract as required for downstream processing. If a contracted column is absent from the source schema, downstream transformations will fail.

- **Yes** -- proceed to Question 1a.
- **No** -- proceed to Question 2.

#### Question 1a: Is the missing column a key column (primary key, business key, or foreign key)?

- **Yes** -- **Classification: Level 4 -- Critical Drift**. A key column is missing, which means joins, deduplication, and merge logic will fail. No workaround is possible without the column.
- **No** -- **Classification: Level 3 -- Breaking Drift**. A non-key contracted column is missing. Downstream logic that references this column will fail, but the entity's identity and relationships remain intact.

### Question 2: Have any contracted column data types changed?

Compare the data type of each contracted column in the source against the type specified in the data contract.

- **Yes** -- proceed to Question 2a.
- **No** -- proceed to Question 3.

#### Question 2a: Is the type change narrowing (reduces precision or range)?

Examples of narrowing changes: DOUBLE to INT (loses decimals), STRING(100) to STRING(50) (may truncate), TIMESTAMP to DATE (loses time component).

- **Yes** -- **Classification: Level 3 -- Breaking Drift**. Data loss or truncation is possible. Downstream calculations may produce incorrect results.
- **No (widening change)** -- **Classification: Level 2 -- Non-Breaking Drift**. Widening changes (INT to LONG, STRING(50) to STRING(100)) preserve existing data. Downstream logic is unlikely to break but the contract is out of date.

### Question 3: Are there new columns in the source that are not in the contract?

Columns present in the source schema but absent from the data contract.

- **Yes** -- proceed to Question 3a.
- **No** -- proceed to Question 4.

#### Question 3a: Does the pipeline use `SELECT *` or explicit column selection?

- **`SELECT *`** -- **Classification: Level 2 -- Non-Breaking Drift**. The new columns will be ingested silently and may cause unexpected behavior in downstream processing if schema validation is strict.
- **Explicit column selection** -- **Classification: Level 1 -- Informational Drift**. The new columns exist in the source but are not selected by the pipeline. No impact on current processing. Log for awareness.

### Question 4: No drift detected.

If none of the above conditions are met, the source schema matches the data contract exactly.

- **Classification: No Drift** -- schema is aligned. No action required.

---

## Classification Summary

| Level | Name | Definition | Response Action | Timeline | Approval Required |
|---|---|---|---|---|---|
| Level 1 | Informational Drift | New columns detected in source that are not consumed by the pipeline. No impact on current processing. | Log the drift event in the control metadata lakehouse. Update the data contract to acknowledge the new columns as "available but not consumed." Notify the domain steward for awareness. | Address within the current sprint or next scheduled contract review. No urgency. | No approval required. Steward notification only. |
| Level 2 | Non-Breaking Drift | Schema difference exists (widening type change or additive columns with `SELECT *`) that does not break current processing but indicates the contract is out of date. | Log the drift event. Update the data contract to reflect the actual schema. If `SELECT *` is in use, evaluate switching to explicit column selection per `REG-NB-001`. Run DQ validation to confirm no data quality impact. | Address within 5 business days. Monitor for downstream anomalies. | Steward approval for contract update. No engineering escalation required. |
| Level 3 | Breaking Drift | Schema difference (missing non-key column or narrowing type change) that will cause downstream processing failures or data quality issues. | Halt the pipeline before the affected transformation step executes. Log the drift event with severity "High." Create an incident report if the pipeline has already failed. Investigate root cause (source system change, configuration error, etc.). Implement a fix (contract update, transformation logic change, or source correction). | Mitigate within 24 hours. Root cause resolution within 5 business days. | Engineering lead approval for the fix. Steward signoff on updated contract. Customer notification required. |
| Level 4 | Critical Drift | A key column is missing from the source. Entity identity, joins, and merge logic cannot function. | Halt all pipelines that depend on the affected entity. Log the drift event with severity "Critical." Create an incident report immediately. Escalate to the engagement lead and customer IT simultaneously. Do not attempt automated remediation -- key column loss requires human investigation of the source system. | Acknowledge within 1 hour. Mitigate within 4 hours. | Engagement lead and customer IT must jointly approve the remediation path. Change management process applies per `/policies/change-management.md`. |

---

## Classification Result

Complete this section after working through the decision tree.

| Field | Value |
|---|---|
| Classification Level | Level 1 / Level 2 / Level 3 / Level 4 / No Drift |
| Classification Name | Informational / Non-Breaking / Breaking / Critical / No Drift |
| Drift Details | Describe exactly what changed: list the affected columns, their expected type/presence vs. actual type/presence |
| Response Action | The specific action to take, per the classification summary above |
| Timeline | When the response action must be completed |
| Approval Reference | If approval is required, reference the approval request ID or signoff record. If no approval required, state "N/A -- informational only" |

---

## Drift Event Log Entry

This section provides the structured data to log in the control metadata lakehouse (`schema_drift_log` table).

| Field | Value |
|---|---|
| event_id | Auto-generated unique ID for this drift event |
| request_id | Request ID from the checklist header |
| entity | Entity name where drift was detected |
| contract_version | Version of the data contract used for comparison |
| classification_level | 1 / 2 / 3 / 4 |
| drift_type | column_missing / column_added / type_narrowing / type_widening / key_missing |
| affected_columns | Comma-separated list of affected column names |
| detected_at | ISO 8601 timestamp |
| detected_by | Detector identity |
| response_action | Action taken or planned |
| resolved_at | ISO 8601 timestamp of resolution (null if unresolved) |
