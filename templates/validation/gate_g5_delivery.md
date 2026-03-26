# G5 — Delivery Readiness Gate

## Gate Name
G5 - Delivery Readiness Gate

## Purpose
Perform final validation that all artifacts, evidence, and plans are complete and consistent before customer delivery. This gate is the last checkpoint ensuring that nothing has been missed, all quality evidence is on file, and the delivery can proceed safely with a documented rollback path.

## Trigger Conditions
- All applicable prior gates (G0 through G4) have passed for the request.
- All artifacts are in their final state with no pending changes.
- The delivery package is assembled and ready for final review.

## Checklist

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 1  | Release manifest completeness | The release manifest lists every artifact to be delivered. Each entry is a 6-field tuple: name, type (notebook/pipeline/table/document/config), path, checksum (SHA-256), version, and rollback_class (recreate/revert/manual). No artifact is omitted. | Any delivered artifact is missing from the manifest, or any manifest entry has fewer than 6 fields or contains blank values. |
| 2  | Artifact existence and checksum | Every artifact listed in the manifest exists at its specified path. The computed checksum of each artifact matches the checksum recorded in the manifest. No file-not-found or checksum mismatch errors occur. | Any artifact is missing from its specified path, or any checksum does not match. |
| 3  | Rollback plan | A rollback plan is documented for each artifact based on its rollback class. Recreate-class artifacts have DDL or recreation scripts. Revert-class artifacts have prior version references. Manual-class artifacts have step-by-step rollback procedures. The rollback plan has been reviewed for feasibility. | Any artifact lacks a rollback procedure, or the procedure is incomplete or references non-existent resources. |
| 4  | Prior gate evidence | All gates applicable to this request have PASS results on file. Gate results are complete (not partial), signed by the QA analyst, and timestamped. No gate was skipped without documented justification and operator approval. | Any applicable gate result is missing, shows FAIL status, or was skipped without documented operator approval. |
| 5  | Assumptions register | All assumptions made during the request lifecycle are documented in the assumptions register. Each assumption has: description, owner, status (open/validated/invalidated), and validation method. No assumptions remain in open status at delivery. | Any assumption is missing from the register, or open assumptions remain unresolved at delivery time. |
| 6  | Decision log | All decisions made during the request lifecycle are logged. Each entry has: date, decision, rationale, decision-maker, and affected artifacts. Decisions are traceable to ADRs where applicable. | Any significant decision is missing from the log, or entries lack required fields. |
| 7  | Deployment sequence | The deployment sequence specifies the order in which artifacts must be deployed. Dependencies between artifacts are respected in the sequence. Each step includes: artifact name, action (create/update/execute), and pre-conditions. | Deployment sequence is missing, out of order relative to dependencies, or lacks pre-conditions for dependent steps. |
| 8  | Pre-deployment checks | Pre-deployment checks are specified for the target environment: required permissions are documented, prerequisite objects exist, sufficient capacity is available, and no conflicting operations are scheduled. | Pre-deployment checks are absent, or known prerequisites are not listed. |
| 9  | Post-deployment verification | Post-deployment verification steps are specified: expected outcomes for each deployed artifact, validation queries to confirm success, and criteria for declaring deployment complete. Steps map to G3 validation checks where applicable. | Post-deployment verification is absent, or steps do not cover all deployed artifacts. |
| 10 | Customer handoff package | For Tier 3 requests and full implementations: a handoff package is prepared containing user guide, data dictionary, operational runbook, known limitations, and support contact information. Package is formatted for customer consumption. | Handoff package is required but missing, or any required component within the package is absent. Not applicable to Tier 1 and most Tier 2 requests. |
| 11 | Execution journal completeness | The execution journal covers the full request lifecycle. All steps, gate results, rework cycles, escalations, and decisions are logged chronologically. No open errors or unresolved escalations remain. The journal ends with a completion entry. | The journal has gaps, contains open errors, has unresolved escalations, or lacks a completion entry. |
| 12 | Request summary | A request summary is prepared containing: original request description, work performed, artifacts delivered, assumptions made, decisions taken, and any outstanding items or follow-up recommendations. | Request summary is missing or lacks any of the required sections. |
| 13 | Definition of Done | The Definition of Done for the specific workload type (as defined in the workflow) is fully satisfied. Each DoD criterion is checked and evidenced. No criterion is marked as partial or deferred without operator approval. | Any DoD criterion is not satisfied, or a deferral lacks operator approval. |

## Failure Handling
1. On any checklist failure, record the failing item numbers and identify the responsible capability (e.g., fabric-engineer for missing artifacts, documentation-engineer for incomplete docs, qa-analyst for missing gate evidence).
2. Return the failing items to the appropriate capability with specific remediation instructions.
3. The responsible capability must address all failures and confirm completion for G5 re-evaluation.
4. Maximum of 3 rework cycles is permitted. If the delivery still fails after 3 cycles, escalate to the operator with the full failure history, a risk assessment, and a recommendation (proceed with known gaps, delay delivery, or restructure the request).
5. Each rework cycle must be logged in the execution journal with timestamps and actions taken.

## Approval Requirements
- **Tier 1, dev environment**: G5 passes automatically when all checklist items are satisfied.
- **Tier 2, non-production**: G5 passes automatically unless risk triggers are active, in which case operator approval is required.
- **Tier 3 delivery**: Operator approval is always required. The operator must review the full delivery package and authorize release.
- **All production deployments**: Operator approval is always required regardless of tier.
- **Risk-triggered test deployments**: Operator approval is required when risk flags (schema change, security change, production-adjacent data, breaking change) are active.

## Output Format
```yaml
gate: G5
gate_name: Delivery Readiness Gate
request_id: REQ-YYYY-NNNN
environment: dev | test | prod
tier: 1 | 2 | 3
evaluated_by: qa-analyst
evaluated_at: ISO-8601 timestamp
result: PASS | FAIL
rework_cycle: 0-3
checklist:
  - item: 1
    description: Release manifest completeness
    result: PASS | FAIL
    evidence: "Artifact count and verification summary"
    notes: "Optional additional context"
  # ... items 2-13 follow same structure
failures:
  - item: <number>
    responsible_capability: "capability that must remediate"
    reason: "Specific reason for failure"
    rework_instruction: "What must be fixed"
approval:
  required: true | false
  trigger: "tier rule, environment rule, or risk flag"
  approver: operator | auto
  status: approved | pending | not_required
```

### v3.3 Extension Checks

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 14 | Access bootstrap evidence | Access bootstrap evidence file exists at the expected path per `/policies/access-bootstrap-identity.md`. All identity registrations, RBAC role assignments, and conditional access bindings are recorded with timestamps. Evidence is current (refreshed within the last 90 days). | Access evidence file is missing, any identity lacks a recorded role assignment, or evidence is stale (older than 90 days). |
| 15 | Data classification completeness | Every table in the release manifest has a data classification assigned per `/policies/data-classification.md`. Classifications are recorded in `lh_control_{project_id}.classification_registers` and match the SDD. | Any table in the manifest lacks a classification, or classification in the control lakehouse does not match the SDD. |
| 16 | Data provenance check | All delivered tables contain the required provenance metadata columns (`_source_system`, `_source_file`, `_loaded_at`, `_loaded_by`). A sample query confirms provenance columns are populated with non-null values for the most recent load. | Any delivered table lacks provenance columns, or provenance columns contain null values for the most recent load. |
| 17 | Decision-audit verification | The decision log in `lh_control_{project_id}.decision_logs` contains entries for every significant decision across the full request lifecycle (triage, design, implementation, data quality, documentation, delivery). Log entry count is consistent with the execution journal step count. | Decision log is incomplete relative to the execution journal, or any lifecycle phase has zero decision entries. |
| 18 | Capacity impact assessment | For production deployments: a capacity impact assessment documents the expected compute and storage impact on the Fabric capacity. Assessment covers peak CU consumption, storage delta, and refresh schedule impact. Assessment is reviewed against capacity thresholds. | Capacity impact assessment is missing for a production deployment, or assessment shows threshold breach without documented mitigation. Not applicable to dev-only deployments. |
| 19 | Regression report clean | The regression comparison report (from G3 v3.3 extension) shows zero unintended deviations. All intentional deviations have documented justification. The report is attached to the delivery package. | Regression report is missing, contains unresolved unintended deviations, or intentional deviations lack justification. |
