# Control Metadata Lakehouse — Data Dictionary

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the document author    |
| Date         | Date of last revision (YYYY-MM-DD) |
| Status       | Draft / In Review / Approved        |
| Customer     | Customer or project name            |

---

## Lakehouse Overview

| Field          | Value                              |
|----------------|-------------------------------------|
| Lakehouse Name | The Control Metadata Lakehouse name following naming standards, e.g., `lh_contoso_control` |
| Project        | The project or engagement this lakehouse supports |
| Creation Date  | Date the lakehouse was provisioned (YYYY-MM-DD) |
| Purpose        | Central store for all operational metadata, execution logs, quality results, and governance records produced during delivery and ongoing operations |

---

## Domain Table Inventory

The Control Metadata Lakehouse is organized into 14 logical domains. Each domain groups related operational metadata tables.

| # | Domain | Table Name(s) | Purpose | Approximate Row Count |
|---|--------|---------------|---------|----------------------|
| 1 | Pipeline Execution | `pipeline_execution_log` | Records every pipeline run with status, duration, and error details | e.g., ~500 rows/month |
| 2 | Notebook Execution | `notebook_execution_log` | Records every notebook run with parameters, status, and output metrics | e.g., ~1,200 rows/month |
| 3 | Quality Gate Results | `quality_gate_results` | Stores G0–G5 gate evaluation outcomes per request | e.g., ~200 rows/month |
| 4 | Data Quality Rules | `dq_rule_definitions`, `dq_rule_results` | Rule definitions and per-execution validation results | e.g., ~5,000 rules, ~50,000 results/month |
| 5 | Schema Registry | `schema_snapshots`, `schema_drift_events` | Point-in-time table schema snapshots and detected drift events | e.g., ~300 snapshots, ~20 drift events/month |
| 6 | State Transitions | `state_transition_log` | Every state change for every request, with actor and timestamp | e.g., ~2,000 rows/month |
| 7 | Clarifications | `clarification_log` | Assumptions made and clarifications requested during delivery | e.g., ~100 rows/month |
| 8 | Approvals | `approval_requests`, `approval_decisions` | Approval requests raised and decisions recorded | e.g., ~50 rows/month |
| 9 | Incidents | `incident_log` | Incident records with severity, timeline, and resolution | e.g., ~10 rows/month |
| 10 | Release Manifests | `release_manifest_log` | Deployment manifest records with artifact inventories | e.g., ~30 rows/month |
| 11 | Data Contracts | `data_contract_registry` | Active data contracts per entity with schema, volume, and quality expectations | e.g., ~200 rows total |
| 12 | Regression | `regression_run_log`, `regression_comparison_results` | Regression test executions and entity-level comparison outcomes | e.g., ~100 runs/month, ~1,000 comparison rows/month |
| 13 | Learning Records | `learning_records` | Post-delivery observations including near-misses, defects, and pattern candidates | e.g., ~30 rows/month |
| 14 | Capacity | `capacity_snapshots`, `capacity_impact_assessments` | Point-in-time capacity metrics and per-release impact assessments | e.g., ~30 snapshots/month, ~10 assessments/month |

---

## Per-Domain Table Definitions

### Domain 1: Pipeline Execution

**Table: `pipeline_execution_log`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| execution_id | STRING | No | Unique identifier for this pipeline run (UUID) | `a1b2c3d4-e5f6-7890-abcd-ef1234567890` |
| pipeline_name | STRING | No | Name of the pipeline following naming standards | `pl_sales_ingest_orders` |
| request_id | STRING | Yes | Parent request ID if triggered by a request | `REQ-2026-0042` |
| customer_id | STRING | No | Customer identifier for isolation | `contoso` |
| project_id | STRING | No | Project identifier | `PRJ-2026-001` |
| environment | STRING | No | Target environment: dev, test, or prod | `dev` |
| status | STRING | No | Execution outcome: succeeded, failed, cancelled, in_progress | `succeeded` |
| started_at | TIMESTAMP | No | Execution start time in UTC | `2026-03-25T02:00:00Z` |
| completed_at | TIMESTAMP | Yes | Execution end time in UTC; null if still running | `2026-03-25T02:15:30Z` |
| duration_seconds | INT | Yes | Elapsed wall-clock seconds | `930` |
| error_message | STRING | Yes | Error message if status is failed; null otherwise | `AnalysisException: Table not found` |
| parameters | STRING | Yes | JSON-serialized pipeline parameters | `{"source": "erp", "mode": "full"}` |
| triggered_by | STRING | No | What initiated the run: schedule, manual, upstream_pipeline, request | `schedule` |

**Primary Key**: `execution_id`
**Foreign Keys**: `request_id` references `state_transition_log.request_id`
**Update Frequency**: One row inserted per pipeline execution; rows are append-only and never updated.

---

### Domain 2: Notebook Execution

**Table: `notebook_execution_log`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| execution_id | STRING | No | Unique identifier for this notebook run (UUID) | `b2c3d4e5-f6a7-8901-bcde-f12345678901` |
| notebook_name | STRING | No | Name of the notebook following naming standards | `nb_silver_sales_orders` |
| request_id | STRING | Yes | Parent request ID if triggered by a request | `REQ-2026-0042` |
| customer_id | STRING | No | Customer identifier for isolation | `contoso` |
| project_id | STRING | No | Project identifier | `PRJ-2026-001` |
| environment | STRING | No | Target environment | `dev` |
| status | STRING | No | Execution outcome: succeeded, failed, cancelled | `succeeded` |
| started_at | TIMESTAMP | No | Execution start time in UTC | `2026-03-25T02:05:00Z` |
| completed_at | TIMESTAMP | Yes | Execution end time in UTC | `2026-03-25T02:12:45Z` |
| duration_seconds | INT | Yes | Elapsed wall-clock seconds | `465` |
| rows_read | LONG | Yes | Total rows read across all input tables | `1500000` |
| rows_written | LONG | Yes | Total rows written to output tables | `1487230` |
| error_message | STRING | Yes | Error message if failed | `null` |
| parameters | STRING | Yes | JSON-serialized notebook parameters | `{"entity": "orders", "mode": "incremental"}` |

**Primary Key**: `execution_id`
**Foreign Keys**: `request_id` references `state_transition_log.request_id`
**Update Frequency**: Append-only; one row per notebook execution.

---

### Domain 3: Quality Gate Results

**Table: `quality_gate_results`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| result_id | STRING | No | Unique identifier for this gate evaluation | `g3-REQ-2026-0042-001` |
| gate | STRING | No | Gate identifier: G0, G1, G2, G3, G4, G5 | `G3` |
| request_id | STRING | No | Request being evaluated | `REQ-2026-0042` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| environment | STRING | No | Environment where gate was evaluated | `dev` |
| result | STRING | No | Overall gate result: PASS or FAIL | `PASS` |
| evaluated_by | STRING | No | Who or what evaluated the gate | `qa-analyst` |
| evaluated_at | TIMESTAMP | No | Evaluation timestamp in UTC | `2026-03-25T10:30:00Z` |
| rework_cycle | INT | No | Rework iteration number; 0 = first attempt | `0` |
| checklist_json | STRING | No | JSON array of individual check items with per-item pass/fail and evidence | See quality gate output schema |
| failures_json | STRING | Yes | JSON array of failure details; null when result is PASS | `null` |

**Primary Key**: `result_id`
**Foreign Keys**: `request_id` references `state_transition_log.request_id`
**Update Frequency**: Append-only; one row per gate evaluation attempt.

---

### Domain 4: Data Quality Rules

**Table: `dq_rule_definitions`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| rule_id | STRING | No | Unique rule identifier | `DQ-contoso-orders-001` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| entity | STRING | No | Target table or entity name | `silver.orders` |
| column_name | STRING | Yes | Target column; null for table-level rules | `order_date` |
| check_type | STRING | No | Rule type: not_null, unique, range, referential, format, custom | `not_null` |
| threshold | DOUBLE | No | Acceptable pass rate as a decimal (1.0 = 100% must pass) | `1.0` |
| severity | STRING | No | Rule severity: warning, error, critical | `error` |
| logic_expression | STRING | Yes | Custom logic for custom-type rules; SQL or PySpark expression | `null` |
| is_active | BOOLEAN | No | Whether this rule is currently enforced | `true` |
| created_at | TIMESTAMP | No | Rule creation timestamp | `2026-01-15T09:00:00Z` |

**Primary Key**: `rule_id`
**Update Frequency**: Modified when rules are added, updated, or deactivated.

**Table: `dq_rule_results`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| result_id | STRING | No | Unique result identifier (UUID) | `c3d4e5f6-a7b8-9012-cdef-123456789012` |
| rule_id | STRING | No | Reference to the rule that was evaluated | `DQ-contoso-orders-001` |
| execution_id | STRING | No | Pipeline or notebook execution that triggered this check | `a1b2c3d4-e5f6-7890-abcd-ef1234567890` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| evaluated_at | TIMESTAMP | No | Evaluation timestamp | `2026-03-25T02:20:00Z` |
| total_records | LONG | No | Total records evaluated | `1500000` |
| passing_records | LONG | No | Records that passed the rule | `1500000` |
| failing_records | LONG | No | Records that failed the rule | `0` |
| pass_rate | DOUBLE | No | Passing percentage as decimal | `1.0` |
| result | STRING | No | PASS or FAIL (compared against threshold) | `PASS` |
| sample_failures | STRING | Yes | JSON array of up to 5 sample failing records | `null` |

**Primary Key**: `result_id`
**Foreign Keys**: `rule_id` references `dq_rule_definitions.rule_id`
**Update Frequency**: Append-only; one row per rule per execution.

---

### Domain 5: Schema Registry

**Table: `schema_snapshots`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| snapshot_id | STRING | No | Unique snapshot identifier | `SNAP-contoso-orders-20260325` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| entity_name | STRING | No | Fully qualified table name | `lh_contoso_silver.orders` |
| captured_at | TIMESTAMP | No | When the snapshot was taken | `2026-03-25T02:00:00Z` |
| column_count | INT | No | Number of columns in the schema | `24` |
| schema_json | STRING | No | JSON representation of the full column schema (name, type, nullable) | `[{"name":"order_id","type":"STRING","nullable":false}, ...]` |
| checksum | STRING | No | SHA-256 hash of the schema_json for quick comparison | `a1b2c3...` |

**Primary Key**: `snapshot_id`
**Update Frequency**: One snapshot per entity per scout execution; append-only.

**Table: `schema_drift_events`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| event_id | STRING | No | Unique drift event identifier | `DRIFT-contoso-orders-20260325-001` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| entity_name | STRING | No | Affected entity | `lh_contoso_silver.orders` |
| detected_at | TIMESTAMP | No | Detection timestamp | `2026-03-25T02:05:00Z` |
| drift_type | STRING | No | Classification: additive_non_breaking, modification_non_breaking, modification_breaking, destructive_breaking | `additive_non_breaking` |
| change_description | STRING | No | Human-readable description of the change | `New column 'loyalty_tier' (STRING, nullable) added` |
| baseline_snapshot_id | STRING | No | Reference to the prior schema snapshot | `SNAP-contoso-orders-20260324` |
| current_snapshot_id | STRING | No | Reference to the new schema snapshot | `SNAP-contoso-orders-20260325` |
| response_action | STRING | No | Action taken: auto_accept, review_required, block_execution | `auto_accept` |
| contract_ref | STRING | Yes | Reference to the data contract for this entity | `DC-contoso-orders-v2` |

**Primary Key**: `event_id`
**Foreign Keys**: `baseline_snapshot_id` and `current_snapshot_id` reference `schema_snapshots.snapshot_id`
**Update Frequency**: Append-only; one row per detected drift event.

---

### Domain 6: State Transitions

**Table: `state_transition_log`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| transition_id | STRING | No | Unique transition identifier (UUID) | `d4e5f6a7-b8c9-0123-def0-1234567890ab` |
| request_id | STRING | No | Request whose state changed | `REQ-2026-0042` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| from_state | STRING | Yes | Previous state; null for the initial `received` transition | `triaged` |
| to_state | STRING | No | New state (one of the 12 canonical states) | `planned` |
| transitioned_at | TIMESTAMP | No | Transition timestamp in UTC | `2026-03-25T09:15:00Z` |
| actor | STRING | No | Who or what triggered the transition | `request-analyst` |
| reason | STRING | Yes | Justification for the transition, especially for non-standard paths | `Design review complete; all naming checks passed` |
| guard_checks_json | STRING | Yes | JSON record of guard conditions evaluated and their results | `{"naming_valid": true, "schema_conflict": false}` |

**Primary Key**: `transition_id`
**Update Frequency**: Append-only; one row per state transition.

---

### Domain 7: Clarifications

**Table: `clarification_log`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| clarification_id | STRING | No | Unique identifier | `CLR-2026-0042-001` |
| request_id | STRING | No | Parent request | `REQ-2026-0042` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| type | STRING | No | clarification (blocking) or assumption (non-blocking) | `assumption` |
| tier | STRING | No | Impact tier: tier_1, tier_2, tier_3 | `tier_1` |
| question | STRING | No | What information was needed | `Should invoice dates use the source timezone or UTC?` |
| assumption_made | STRING | Yes | The assumption registered if non-blocking; null if blocking clarification | `Assume UTC for all timestamp normalization` |
| response | STRING | Yes | Customer response if clarification was raised; null if assumption | `null` |
| raised_at | TIMESTAMP | No | When the clarification/assumption was created | `2026-03-25T10:00:00Z` |
| resolved_at | TIMESTAMP | Yes | When a response was received; null if pending or if assumption | `null` |
| status | STRING | No | open, resolved, superseded | `resolved` |

**Primary Key**: `clarification_id`
**Update Frequency**: Insert on creation; update on resolution.

---

### Domain 8: Approvals

**Table: `approval_requests`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| approval_id | STRING | No | Unique approval request identifier | `APR-2026-0042-001` |
| request_id | STRING | No | Parent request | `REQ-2026-0042` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| environment | STRING | No | Target environment: dev, test, prod | `prod` |
| trigger | STRING | No | What triggered the approval requirement | `Production deployment — mandatory approval` |
| artifact_summary | STRING | No | Description of what is being approved | `Release manifest RM-2026-0042 containing 3 notebooks and 1 pipeline` |
| requested_at | TIMESTAMP | No | When approval was requested | `2026-03-25T14:00:00Z` |
| status | STRING | No | pending, approved, rejected | `pending` |

**Primary Key**: `approval_id`
**Update Frequency**: Insert on creation; updated when decision is recorded.

**Table: `approval_decisions`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| decision_id | STRING | No | Unique decision identifier | `APD-2026-0042-001` |
| approval_id | STRING | No | Reference to the approval request | `APR-2026-0042-001` |
| decision | STRING | No | approved or rejected | `approved` |
| decided_by | STRING | No | Name or identity of the approver | `J. Smith (Operator)` |
| decided_at | TIMESTAMP | No | Decision timestamp | `2026-03-25T15:30:00Z` |
| conditions | STRING | Yes | Any conditions attached to approval; null if unconditional | `Deploy during off-peak window (after 22:00 UTC)` |
| notes | STRING | Yes | Additional approver comments | `Reviewed manifest and DQ results. Approved for production.` |

**Primary Key**: `decision_id`
**Foreign Keys**: `approval_id` references `approval_requests.approval_id`
**Update Frequency**: Append-only; one row per decision.

---

### Domain 9: Incidents

**Table: `incident_log`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| incident_id | STRING | No | Unique incident identifier | `IR-2026-012` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| severity | STRING | No | Severity level: sev1, sev2, sev3 | `sev2` |
| title | STRING | No | Short incident description | `Silver pipeline failure — orders table schema mismatch` |
| status | STRING | No | open, investigating, mitigated, resolved, closed | `resolved` |
| detected_at | TIMESTAMP | No | When the incident was detected | `2026-03-20T03:15:00Z` |
| resolved_at | TIMESTAMP | Yes | When the incident was resolved; null if open | `2026-03-20T06:45:00Z` |
| root_cause | STRING | Yes | Root cause description; populated after investigation | `Source system added new column not in data contract` |
| affected_assets | STRING | No | JSON array of affected asset names | `["nb_silver_sales_orders", "pl_sales_ingest_orders"]` |
| timeline_json | STRING | Yes | JSON array of timeline events | `[{"timestamp":"2026-03-20T03:15:00Z","action":"Alert triggered","actor":"monitoring"}]` |
| linked_request_id | STRING | Yes | Request created to remediate | `REQ-2026-0045` |

**Primary Key**: `incident_id`
**Update Frequency**: Insert on creation; updated as investigation and resolution proceed.

---

### Domain 10: Release Manifests

**Table: `release_manifest_log`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| manifest_id | STRING | No | Unique manifest identifier | `RM-2026-0042` |
| request_id | STRING | No | Parent request | `REQ-2026-0042` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| version | STRING | No | Manifest version | `1.0.0` |
| created_at | TIMESTAMP | No | Creation timestamp | `2026-03-25T16:00:00Z` |
| artifact_count | INT | No | Total number of artifacts in the manifest | `5` |
| artifacts_json | STRING | No | JSON array of artifact entries with name, type, version, and checksum | `[{"name":"nb_silver_sales_orders","type":"notebook","version":"1.2.0","checksum":"abc123"}]` |
| gate_results_json | STRING | No | JSON summary of all gate results for this release | `{"G0":"PASS","G1":"PASS","G2":"PASS","G3":"PASS","G4":"PASS","G5":"PASS"}` |
| status | STRING | No | assembled, delivered, rolled_back | `delivered` |

**Primary Key**: `manifest_id`
**Foreign Keys**: `request_id` references `state_transition_log.request_id`
**Update Frequency**: Insert on assembly; status updated on delivery or rollback.

---

### Domain 11: Data Contracts

**Table: `data_contract_registry`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| contract_id | STRING | No | Unique contract identifier | `DC-contoso-orders-v2` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| entity_name | STRING | No | Fully qualified entity name | `lh_contoso_silver.orders` |
| layer | STRING | No | Medallion layer: bronze, silver, gold | `silver` |
| version | STRING | No | Contract version | `2.0` |
| status | STRING | No | active, superseded, retired | `active` |
| schema_json | STRING | No | JSON schema definition (columns, types, constraints) | `[{"name":"order_id","type":"STRING","nullable":false,"constraints":"unique"}]` |
| volume_expectations_json | STRING | No | JSON with expected row count, growth rate, freshness SLA | `{"expected_rows":1500000,"growth_rate_pct":2.5,"freshness_sla_hours":4}` |
| quality_expectations_json | STRING | No | JSON with null rate thresholds, uniqueness keys, referential checks | `{"null_thresholds":{"order_id":0.0,"ship_date":0.05},"unique_keys":["order_id"]}` |
| signed_by | STRING | No | Who approved this contract | `Data Steward — M. Johnson` |
| signed_at | TIMESTAMP | No | Approval timestamp | `2026-02-01T10:00:00Z` |
| valid_until | TIMESTAMP | Yes | Expiry date; null if indefinite | `null` |

**Primary Key**: `contract_id`
**Update Frequency**: New version inserted when contract changes; prior version status set to superseded.

---

### Domain 12: Regression

**Table: `regression_run_log`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| run_id | STRING | No | Unique regression run identifier | `REG-2026-0042-001` |
| request_id | STRING | No | Parent request | `REQ-2026-0042` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| baseline_ref | STRING | No | Path or table reference to the baseline dataset | `lh_contoso_control.regression_baseline_20260320` |
| executed_at | TIMESTAMP | No | Execution timestamp | `2026-03-25T11:00:00Z` |
| entities_compared | INT | No | Number of entities compared | `8` |
| overall_result | STRING | No | pass, pass_with_deviations, fail | `pass_with_deviations` |
| duration_seconds | INT | No | Total regression run duration | `245` |

**Primary Key**: `run_id`
**Update Frequency**: Append-only.

**Table: `regression_comparison_results`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| comparison_id | STRING | No | Unique comparison row identifier | `REG-2026-0042-001-orders-row_count` |
| run_id | STRING | No | Parent regression run | `REG-2026-0042-001` |
| entity | STRING | No | Entity being compared | `silver.orders` |
| metric | STRING | No | Metric name: row_count, column_count, null_rate_order_date, checksum | `row_count` |
| baseline_value | DOUBLE | No | Baseline metric value | `1500000.0` |
| current_value | DOUBLE | No | Current metric value | `1512000.0` |
| deviation_percent | DOUBLE | No | Percentage deviation from baseline | `0.8` |
| classification | STRING | No | match, acceptable_deviation, regression, improvement | `acceptable_deviation` |

**Primary Key**: `comparison_id`
**Foreign Keys**: `run_id` references `regression_run_log.run_id`
**Update Frequency**: Append-only; multiple rows per run (one per entity-metric combination).

---

### Domain 13: Learning Records

**Table: `learning_records`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| record_id | STRING | No | Unique learning record identifier | `LR-2026-042` |
| request_id | STRING | Yes | Parent request if applicable | `REQ-2026-0042` |
| customer_id | STRING | No | Customer identifier (anonymized in shared context) | `contoso` |
| record_type | STRING | No | Type: near_miss, defect, pattern_candidate, calibration, efficiency | `near_miss` |
| description | STRING | No | What was observed | `SCD2 merge produced duplicate active records due to trailing whitespace in source key` |
| capability | STRING | No | Capability involved | `notebook-builder` |
| gate_observed | STRING | Yes | Gate where the observation was made | `G3` |
| evidence | STRING | Yes | Supporting data or references | `DQ rule result DQ-contoso-dim_customer-003 showed 12 duplicate active keys` |
| promotion_status | STRING | No | captured, submitted, validated, promoted, rejected | `promoted` |
| captured_at | TIMESTAMP | No | When the learning was captured | `2026-03-21T14:00:00Z` |
| promoted_at | TIMESTAMP | Yes | When promoted to shared system; null if not promoted | `2026-03-22T10:00:00Z` |

**Primary Key**: `record_id`
**Update Frequency**: Insert on capture; updated on promotion status changes.

---

### Domain 14: Capacity

**Table: `capacity_snapshots`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| snapshot_id | STRING | No | Unique snapshot identifier | `CAP-contoso-20260325` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| captured_at | TIMESTAMP | No | Snapshot timestamp | `2026-03-25T00:00:00Z` |
| sku | STRING | No | Fabric capacity SKU | `F64` |
| cu_utilization_pct | DOUBLE | No | Compute unit utilization percentage | `42.5` |
| storage_gb | DOUBLE | No | Total storage consumed in GB | `128.7` |
| peak_cu_pct | DOUBLE | No | Peak CU utilization in the snapshot period | `78.3` |

**Primary Key**: `snapshot_id`
**Update Frequency**: Append-only; one snapshot per scheduled capture.

**Table: `capacity_impact_assessments`**

| Column Name | Data Type | Nullable | Description | Example |
|-------------|-----------|----------|-------------|---------|
| assessment_id | STRING | No | Unique assessment identifier | `CIA-2026-0042` |
| release_id | STRING | No | Release manifest being assessed | `RM-2026-0042` |
| customer_id | STRING | No | Customer identifier | `contoso` |
| assessed_at | TIMESTAMP | No | Assessment timestamp | `2026-03-25T12:00:00Z` |
| baseline_sku | STRING | No | Current SKU | `F64` |
| baseline_cu_pct | DOUBLE | No | Current average CU utilization | `42.5` |
| projected_cu_increase_pct | DOUBLE | No | Estimated CU increase from this release | `5.2` |
| storage_delta_gb | DOUBLE | No | Estimated additional storage in GB | `12.3` |
| risk_level | STRING | No | Capacity risk: low, medium, high, critical | `low` |
| recommendation | STRING | No | Action recommendation | `Current F64 capacity has sufficient headroom. No scaling required.` |

**Primary Key**: `assessment_id`
**Foreign Keys**: `release_id` references `release_manifest_log.manifest_id`
**Update Frequency**: One row per release assessment; append-only.
