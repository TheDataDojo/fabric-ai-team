# Provenance Validation Checklist

> Verifies that all artifacts in a delivery package carry complete provenance metadata, ensuring full traceability from request through delivery. This checklist is executed as part of the G5 (Delivery Readiness) gate. Failure on any item halts the gate and triggers escalation to the engagement lead.

---

## Checklist Header

| Field | Value |
|---|---|
| Request ID | The request being validated, e.g., `REQ-2026-0042` |
| Customer | Customer name, e.g., "Contoso" |
| Validator | Name of the person or agent executing this checklist |
| Validation Date | ISO 8601 date of validation |
| Gate Reference | G5 -- Delivery Readiness |

---

## Provenance Checks

Each check verifies a specific aspect of provenance metadata across all artifacts in the delivery package. Every artifact must carry this metadata; a single artifact missing any required provenance field fails the check.

| # | Check | Description | Result | Evidence |
|---|---|---|---|---|
| 1 | **Request Linkage** | Every artifact (notebook, pipeline, semantic model, data contract, documentation) includes a reference to the originating request ID (e.g., `REQ-2026-0042`) in its metadata header or inline comments. This establishes why the artifact exists. | Pass / Fail | List each artifact and confirm the request ID is present. Example: "`nb_silver_sales_orders` -- request ID in cell 1 header comment: confirmed." |
| 2 | **Author Attribution** | Every artifact records who created or last modified it. For code artifacts, this is captured in the header comment block. For documents, this is in the Document Control section. Anonymous or unattributed artifacts fail this check. | Pass / Fail | List each artifact and the attributed author. Example: "`nb_silver_sales_orders` -- author: K. Lee, 2026-03-15: confirmed." |
| 3 | **Version Tracking** | Every artifact has a version identifier that can be traced to a specific point in time. For code, this is a commit hash or version tag. For documents, this is a version number in Document Control. Artifacts without version identifiers fail. | Pass / Fail | List each artifact and its version. Example: "SDD v2.0, mapping workbook v1.1, `nb_silver_sales_orders` commit abc123." |
| 4 | **Timestamp Integrity** | Every artifact has a creation date and last-modified date recorded in ISO 8601 format. Timestamps must be internally consistent (last-modified >= created). Artifacts with missing or inconsistent timestamps fail. | Pass / Fail | List each artifact with its creation and modification timestamps. Flag any inconsistencies. |
| 5 | **State Transition Trail** | The request's state transition history is complete and recorded in the control metadata. Every transition from `received` through `ready_for_delivery` must be logged with timestamp, actor, and reason. Missing transitions fail this check. | Pass / Fail | List all state transitions for the request. Example: "received (2026-03-10) -> triaged (2026-03-10) -> planned (2026-03-12) -> executing (2026-03-13) -> ready_for_delivery (2026-03-20): complete chain confirmed." |
| 6 | **Quality Gate Evidence** | Every quality gate (G0 through G4) that was executed has a corresponding quality report artifact with a pass/fail result, timestamp, and validator identity. Gates that were executed but have no report artifact fail this check. | Pass / Fail | List each gate result. Example: "G0: Pass (2026-03-10), G1: Pass (2026-03-12), G2: Pass (2026-03-15), G3: Pass (2026-03-18), G4: Pass (2026-03-19)." |
| 7 | **Customer Signoff References** | Every artifact that required customer signoff (per the signoff tracker) has a recorded signoff status. Artifacts listed in the signoff tracker with status "Pending" or "Rejected" fail this check. All signoffs must be "Approved" or "Approved with Conditions" (with conditions resolved). | Pass / Fail | Cross-reference the signoff tracker. List each artifact requiring signoff and its current status. |
| 8 | **Dependency Declaration** | Every artifact declares its upstream and downstream dependencies. Notebooks declare which lakehouses they read from and write to. Pipelines declare which notebooks and activities they orchestrate. Semantic models declare which tables they consume. Undeclared dependencies fail. | Pass / Fail | List each artifact and verify dependency declarations are present and match the actual dependency graph from environment scout. |
| 9 | **Data Contract Alignment** | Every data entity produced by the delivery has a corresponding data contract, and the contract version matches the schema of the actually deployed entity. Contracts that do not match the deployed schema (missing columns, type mismatches) fail. | Pass / Fail | Compare each data contract against the actual table schema in the target environment. List any mismatches. |
| 10 | **Clarification and Assumption Traceability** | Every assumption made during delivery (logged in the clarification log) has been either validated by the customer or explicitly accepted as a documented assumption. Unresolved clarifications with blocking severity fail this check. | Pass / Fail | Review the clarification log for this request. List all assumptions and their resolution status. Flag any unresolved blocking clarifications. |

---

## Overall Result

| Field | Value |
|---|---|
| Total Checks | 10 |
| Passed | Count of checks with Pass result |
| Failed | Count of checks with Fail result |
| Overall Result | Pass (all 10 checks pass) / Fail (any check fails) |

---

## Failure Action

If any check fails:

1. **Halt the G5 gate** -- the delivery cannot proceed to `ready_for_delivery` state.
2. **Log the failure** in the control metadata lakehouse with the specific check(s) that failed and the artifacts affected.
3. **Escalate to the engagement lead** with this completed checklist, highlighting the failed checks and the specific remediation needed.
4. **Remediate** the provenance gaps on the affected artifacts.
5. **Re-run this checklist** after remediation. All 10 checks must pass before the G5 gate can be re-attempted.

---

## Notes

Record any observations, edge cases, or context relevant to this validation run that may be useful for future reference.
