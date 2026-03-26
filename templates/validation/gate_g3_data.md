# G3 — Data Validation Gate

## Gate Name
G3 - Data Validation Gate

## Purpose
Validate that data produced by pipeline execution is correct, complete, and consistent across all layers. This gate runs after code has been executed in the target environment and verifies the actual output data against design specifications and source expectations.

## Trigger Conditions
- Pipeline execution has completed successfully in the target environment (dev, test, or prod).
- The fabric-engineer confirms that all notebooks and pipelines ran without runtime errors.
- Data is available in the target tables for validation queries.

## Checklist

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 1  | Row count reconciliation | Row counts are compared across layers: source, bronze, silver, and gold. Variances are within expected tolerances. Bronze equals source (for full load) or source delta (for incremental). Silver-to-bronze variance is explained by documented filtering rules. Gold aggregations are mathematically consistent with silver detail. | Row counts are missing for any layer, variance exceeds tolerance without explanation, or gold aggregations do not reconcile with silver detail. |
| 2  | Schema conformance | Actual table schemas (column names, data types, nullability constraints) match the design specification in the SDD. Column order matches the documented order. No unexpected columns are present. | Any column is missing, has a different data type than specified, has incorrect nullability, or an undocumented column exists. |
| 3  | Required column completeness | Columns marked as NOT NULL in the design contain no null values. Columns with business-rule-required values (e.g., status must always be populated) have zero nulls. Null rates for optional columns are within documented expectations. | Any required column contains null values, or optional column null rates exceed documented thresholds. |
| 4  | Primary/business key uniqueness | Each table's declared primary key or business key is unique across all rows. No duplicate key values exist. Surrogate keys (where used) are unique and sequential or UUID-based with no collisions. | Any duplicate key value is found, or surrogate key generation has produced collisions. |
| 5  | Referential integrity | Every foreign key value in fact tables resolves to an existing row in the corresponding dimension table. The only exception is the designated unknown member row (key = -1 or equivalent), which must exist in every dimension. | Any foreign key value does not resolve to a dimension row, or the unknown member row is missing from a dimension. |
| 6  | Orphaned fact records | Fact records with unresolved dimension keys are mapped to the unknown member row only when this is the intended design behavior (documented in the SDD). No fact records reference dimension keys that simply do not exist. | Fact records reference non-existent dimension keys without mapping to the unknown member, or unknown member mapping occurs when the design specifies strict referential integrity. |
| 7  | SCD2 integrity | For SCD2 dimensions: each business key has exactly one record with `is_current = true`. Closed records have `valid_from < valid_to`. Open records have `valid_to` set to the far-future sentinel date. No gaps or overlaps exist in the valid_from/valid_to timeline for a given business key. | Multiple active records exist for the same business key, closed records have `valid_from >= valid_to`, the sentinel date is inconsistent, or timeline gaps/overlaps are detected. |
| 8  | Business rule validation | Derived columns and calculated measures produce correct results when spot-checked against source data. At least 3 sample records are manually verified for each derived measure. Aggregated facts match manual calculations from detail records. | Any derived measure produces an incorrect result on spot check, or aggregations do not match manual recalculation. |
| 9  | Date dimension coverage | Every date value appearing in fact table date columns has a corresponding entry in `dim_date`. The date range in `dim_date` covers the full span of fact data plus a reasonable future buffer. | Any fact table date has no corresponding `dim_date` entry, or `dim_date` range does not cover the fact data span. |
| 10 | Grain validation | Each fact table is checked for unexpected duplicates at its defined grain. The grain columns are queried with a GROUP BY and HAVING COUNT > 1 check. Zero duplicate groups should exist unless the design explicitly allows them. | Duplicate rows exist at the defined grain level without design justification. |
| 11 | Data freshness | Load timestamps in metadata columns (`_loaded_at`, `_updated_at`, or equivalent) reflect the current pipeline execution window. No stale timestamps from prior runs appear on newly loaded or updated records. | Metadata timestamps do not reflect the current execution window, or stale timestamps appear on records that should have been refreshed. |
| 12 | Cross-layer consistency | Silver layer record counts, after accounting for documented filtering and deduplication rules, reconcile with bronze layer counts. The delta between layers is explainable by the documented transformation logic. | Silver counts diverge from bronze by more than the documented filtering rules explain, or unexplained records appear or disappear between layers. |

## Failure Handling
1. On any checklist failure, record the failing item numbers, the specific tables affected, sample failing records (up to 5 per issue), and the validation queries used.
2. Return the results to the fabric-engineer with rework instructions for each failing item.
3. The fabric-engineer must diagnose the root cause, fix the code or data, re-execute the pipeline, and resubmit for G3 re-evaluation.
4. Maximum of 3 rework cycles is permitted. If data still fails after 3 cycles, escalate to the operator.
5. If a fix requires rolling back data in a layer that other consumers depend on, a new controlled request must be created to manage the rollback safely. Direct rollbacks are not permitted without a tracked request.
6. Each rework cycle must be logged in the execution journal with timestamps, root cause, and corrective action taken.

## Approval Requirements
- **Dev environment**: G3 passes automatically when all checklist items are satisfied.
- **Test environment**: Operator review is required when any risk trigger is active (schema change, security change, production-adjacent data, breaking change).
- **Prod environment**: Operator approval is always required regardless of risk triggers. The operator must review the validation evidence and confirm data correctness.

## Output Format
```yaml
gate: G3
gate_name: Data Validation Gate
request_id: REQ-YYYY-NNNN
environment: dev | test | prod
evaluated_by: qa-analyst
evaluated_at: ISO-8601 timestamp
result: PASS | FAIL
rework_cycle: 0-3
checklist:
  - item: 1
    description: Row count reconciliation
    result: PASS | FAIL
    evidence: "Source: N, Bronze: N, Silver: N, Gold: N"
    notes: "Variance explanation if applicable"
  # ... items 2-12 follow same structure
failures:
  - item: <number>
    table: "affected table name"
    sample_records: "up to 5 sample failing records"
    validation_query: "SQL used to detect the failure"
    reason: "Specific reason for failure"
    rework_instruction: "What the fabric-engineer must fix"
approval:
  required: true | false
  trigger: "environment rule or risk flag"
  approver: operator | auto
  status: approved | pending | not_required
```

### v3.3 Extension Checks

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 13 | Data contract compliance | All tables with published data contracts have their output validated against the contract specification (column names, types, nullability, value ranges). Contract validation results are recorded in `lh_control_{project_id}.quality_reports`. | Any table with a data contract fails contract validation, or validation results are not recorded in the control lakehouse. |
| 14 | Performance validation | Pipeline execution duration is within the documented SLO for the target environment. If no SLO exists, execution duration is recorded as a new baseline. Duration exceeding 150% of the baseline triggers a performance investigation flag. | Execution duration exceeds the SLO without documented justification, or duration is not recorded when no prior baseline exists. |
| 15 | Regression comparison | Post-execution metrics (row counts, schema fingerprints, key measures) are compared against the pre-change regression baseline per `/policies/regression-benchmark-harness.md`. All unintended deviations are flagged. The regression report is attached as gate evidence. | Regression comparison is not performed, regression report is missing, or unintended deviations are present without investigation and resolution. |
| 16 | Decision-audit verification | All data quality decisions (accepted variances, filter rule changes, tolerance adjustments) are recorded in `lh_control_{project_id}.decision_logs` with timestamp, decision, rationale, and decision-maker. | Any data quality decision is missing from the audit trail, or entries lack required fields. |
