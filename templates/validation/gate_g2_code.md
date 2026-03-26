# G2 — Code Review Gate

## Gate Name
G2 - Code Review Gate

## Purpose
Validate that all code artifacts meet quality, security, and correctness standards before they are executed against data in the target environment. This gate catches defects, security risks, and anti-patterns before they produce incorrect data or operational failures.

## Trigger Conditions
- The fabric-engineer has completed all notebooks, pipelines, and supporting code artifacts.
- Code is committed and ready for review (not work-in-progress).
- The code is submitted for QA review before execution in the target environment.

## Checklist

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 1  | Notebook naming conventions | All notebooks follow the pattern `nb_{layer}_{entity}_{pattern}` where layer is `bronze`, `silver`, or `gold`, entity is the target table or domain, and pattern is the load pattern (e.g., `full`, `incremental`, `scd2`). | Any notebook has a name that does not follow the convention, uses abbreviations not in the standard, or omits a required segment. |
| 2  | Pipeline naming conventions | All pipelines follow the pattern `pl_{purpose}_{scope}` where purpose describes the action (e.g., `load`, `transform`, `orchestrate`) and scope identifies the target domain or entity. | Any pipeline name deviates from the convention. |
| 3  | Parameterization | Connection strings, file paths, table names, schema names, and environment-specific values are parameterized using pipeline parameters, notebook widgets, or configuration tables. No values are hardcoded. | Any hardcoded connection string, absolute path, specific table name, or environment-specific value is found in notebook cells or pipeline definitions. |
| 4  | Error handling | All data operation blocks are wrapped in try/except (or equivalent). Exceptions are caught, logged with context (step name, input parameters, error message), and re-raised or returned as structured error output. | Any data operation block lacks error handling, catches exceptions silently, or logs only generic messages without context. |
| 5  | Logging | Each major processing step (read, transform, write, merge) emits a log entry with step name, record counts (input and output), and execution timestamp. Logging uses a consistent format across all notebooks. | Any major step lacks logging, or logging format is inconsistent across notebooks. |
| 6  | No secrets in code | No passwords, API keys, tokens, connection strings with credentials, or other secrets appear in code, comments, or configuration cells. Secrets are retrieved from Key Vault or secure configuration only. | Any secret, credential, or sensitive value is found in code, comments, markdown cells, or committed configuration files. |
| 7  | PySpark best practices | No `collect()` on DataFrames that could be large (use `limit()` or aggregations instead). Small dimension tables used in joins are broadcast. Partitioning is applied on write for large tables. No Python UDFs where native Spark functions exist. | `collect()` is called without a preceding filter or size guarantee, broadcast hints are missing for small lookups, or Python UDFs replace available native Spark functions. |
| 8  | Incremental load logic | Watermark columns are identified and tracked. Merge conditions use the correct business key. New, updated, and unchanged records are handled distinctly. Watermark is updated only after successful write. | Watermark tracking is missing, merge key does not match the business key, or the watermark updates before the write completes. |
| 9  | SCD implementation correctness | SCD implementation matches the type specified in the design (G1). SCD2: surrogate keys are generated, valid_from/valid_to are set correctly, is_current flag is maintained. SCD1: overwrites occur on the correct columns only. | SCD type in code does not match design specification, surrogate key generation is missing for SCD2, or temporal columns are incorrectly managed. |
| 10 | Delta Lake operations | Merge conditions are correct and match the business key. Schema evolution settings (`mergeSchema`, `overwriteSchema`) are explicitly set and appropriate for the use case. Table properties (partitioning, optimization) match design. | Merge conditions are incorrect, schema evolution is set to auto-merge without justification, or table properties contradict the design specification. |
| 11 | Pipeline dependency configuration | Pipeline activities execute in the correct order. Dependencies between activities use success/failure/completion conditions appropriately. Parallel activities are only parallel when they have no data dependency. | Activities execute out of order, dependencies are missing between dependent steps, or parallel activities have unmanaged data dependencies. |
| 12 | Idempotency | Notebooks can be safely re-run without creating duplicate records, corrupting data, or causing side effects. Merge operations use proper key matching. Full loads use overwrite mode. Append operations have deduplication logic. | Re-running a notebook would produce duplicate records, double-count measures, or leave data in an inconsistent state. |
| 13 | Cross-customer isolation | No code references tables, schemas, or paths belonging to a different customer. Parameterization ensures customer scope is enforced. No cross-customer joins or lookups exist. | Any reference to another customer's data assets is found, or parameterization does not enforce customer boundaries. |

## Failure Handling
1. On any checklist failure, record the failing item numbers, the specific file and line (where applicable), and corrective guidance.
2. Return the code to the fabric-engineer with rework instructions for each failing item.
3. The fabric-engineer must address all failures and resubmit for G2 re-evaluation.
4. Maximum of 3 rework cycles is permitted. If the code still fails after 3 cycles, escalate to the operator with the full failure history.
5. Each rework cycle must be logged in the execution journal with timestamps and a summary of changes made.

## Approval Requirements
- **Standard (no risk triggers)**: G2 passes automatically when all checklist items are satisfied.
- **Risk-triggered approval**: Operator review is required when any of the following risk flags were set at G0: schema change, security change, or production-adjacent data. The operator must review the flagged items and confirm acceptance.

## Output Format
```yaml
gate: G2
gate_name: Code Review Gate
request_id: REQ-YYYY-NNNN
evaluated_by: qa-analyst
evaluated_at: ISO-8601 timestamp
result: PASS | FAIL
rework_cycle: 0-3
risk_triggers_active:
  - schema_change: true | false
  - security_change: true | false
  - production_adjacent_data: true | false
checklist:
  - item: 1
    description: Notebook naming conventions
    result: PASS | FAIL
    evidence: "Files reviewed and findings"
    notes: "Optional additional context"
  # ... items 2-13 follow same structure
failures:
  - item: <number>
    file: "path/to/file"
    location: "line number or cell reference"
    reason: "Specific reason for failure"
    rework_instruction: "What the fabric-engineer must fix"
approval:
  required: true | false
  trigger: "risk flag that triggered approval requirement"
  approver: operator | auto
  status: approved | pending | not_required
```

### v3.3 Extension Checks

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 14 | Pattern compliance | All notebooks and pipelines conform to the approved patterns catalogue. Deviations from standard patterns are documented in an ADR and approved by the operator. No undocumented custom patterns exist. | Any artifact uses a non-standard pattern without an approved ADR, or custom patterns are undocumented. |
| 15 | Data provenance check | Every write operation in every notebook includes provenance metadata columns (`_source_system`, `_source_file`, `_loaded_at`, `_loaded_by`) as required by `/policies/control-metadata-lakehouse.md`. Provenance values are populated from parameters, not hardcoded. | Any write operation omits required provenance columns, or provenance values are hardcoded instead of parameterised. |
| 16 | Decision-audit verification | All implementation decisions (library choices, workarounds, deviations from design) are recorded in `lh_control_{project_id}.decision_logs` with timestamp, decision, rationale, and decision-maker. | Any implementation decision is missing from the audit trail, or entries lack required fields. |
| 17 | Schema drift pre-check | Before merge operations, code includes a schema comparison step that detects and logs column additions, removals, or type changes between the incoming data and the target table. Drift is handled per the documented strategy (fail, warn, or auto-evolve). | Merge operations proceed without schema comparison, or drift handling strategy is not implemented as documented. |
