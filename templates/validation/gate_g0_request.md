# G0 — Request Intake Gate

## Gate Name
G0 - Request Intake Gate

## Purpose
Validate that an incoming request is complete, correctly classified, and properly routed before any analytical or engineering work begins. This gate prevents incomplete or misclassified requests from consuming downstream capacity.

## Trigger Conditions
- A new request has been submitted by the operator or ingested from an intake channel.
- The request-analyst has completed initial triage and produced a routing manifest.
- The request is ready for QA validation before work assignment.

## Checklist

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 1  | Request ID and linkage | `request_id` follows the format `REQ-YYYY-NNNN`, and both `project_id` and `customer_id` fields are populated and resolve to existing context files. | Missing request ID, malformed ID, or unresolvable project/customer reference. |
| 2  | Request type validity | Request type is one of the 8 valid types: `new_model`, `model_extension`, `pipeline_build`, `pipeline_change`, `data_fix`, `report_build`, `report_change`, `investigation`. | Request type is missing, blank, or not in the valid set. |
| 3  | Tier classification | Tier is assigned as 1, 2, or 3. Justification text explains why the selected tier is appropriate based on scope, complexity, and risk. | Tier is missing, or justification is absent or generic (e.g., "seems right"). |
| 4  | Priority assignment | Priority is one of `critical`, `high`, `medium`, `low`. Priority aligns with the stated business impact and timeline. | Priority is missing or contradicts the described urgency. |
| 5  | Description sufficiency | Description contains at least 2 complete sentences that convey what is being asked and why. A reader unfamiliar with the project can understand the intent. | Description is a single phrase, a copy-pasted subject line, or unintelligible without additional context. |
| 6  | Customer context file | File at `/context/customers/{customer_id}.md` exists, is non-empty, and has a last-reviewed date within 90 days. | File is missing, empty, or stale (last-reviewed date older than 90 days). |
| 7  | Project context file | File at `/context/projects/{project_id}.md` exists, is non-empty, and has a last-reviewed date within 90 days. | File is missing, empty, or stale (last-reviewed date older than 90 days). |
| 8  | Environment target | Target environment is explicitly stated as `dev`, `test`, or `prod`. | Environment field is blank or contains a non-standard value. |
| 9  | Risk flag assessment | Each of the four risk flags is assessed with a yes/no value: schema change, security change, production-adjacent data, breaking change. Any "yes" includes a one-line rationale. | One or more risk flags are unassessed, or a "yes" flag lacks rationale. |
| 10 | Routing manifest | Manifest is generated and includes: workflow reference (e.g., `wf_new_model`), ordered capability sequence, and estimated gate applicability. | Manifest is missing, references an invalid workflow, or has an empty capability sequence. |
| 11 | Tier 2+ approval requirements | For Tier 2 and Tier 3 requests: the routing manifest documents which steps require operator approval, and the approval type (review, sign-off, or gate hold). | Tier 2+ request has no approval requirements documented in the manifest. Not applicable to Tier 1. |

## Failure Handling
1. On any checklist failure, record the failing item numbers and reasons in the gate result.
2. Return the request to the request-analyst with specific rework instructions for each failing item.
3. The request-analyst must address all failures and resubmit for G0 re-evaluation.
4. Maximum of 3 rework cycles is permitted. If the request still fails after 3 cycles, escalate to the operator with the full failure history.
5. Each rework cycle must be logged in the execution journal with timestamps and failure details.

## Approval Requirements
- **Tier 1 requests**: G0 passes automatically when all checklist items are satisfied. No operator review required.
- **Tier 2 and Tier 3 requests**: Operator review is required to approve the routing manifest, including the capability sequence and approval checkpoints. The operator must confirm the manifest before work proceeds.

## Output Format
```yaml
gate: G0
gate_name: Request Intake Gate
request_id: REQ-YYYY-NNNN
evaluated_by: qa-analyst
evaluated_at: ISO-8601 timestamp
result: PASS | FAIL
rework_cycle: 0-3
checklist:
  - item: 1
    description: Request ID and linkage
    result: PASS | FAIL
    evidence: "Description of what was verified"
    notes: "Optional additional context"
  # ... items 2-11 follow same structure
failures:
  - item: <number>
    reason: "Specific reason for failure"
    rework_instruction: "What the request-analyst must fix"
approval:
  required: true | false
  approver: operator | auto
  status: approved | pending | not_required
```

### v3.3 Extension Checks

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 12 | Control metadata lakehouse existence | `lh_control_{project_id}` exists in the project workspace, all 14 domain tables are present and queryable, and the lakehouse is registered in the project context file. | Lakehouse is missing, any domain table is absent, or lakehouse is not registered in the project context. |
| 13 | Impact analysis for Tier 2+ requests | For Tier 2 and Tier 3 requests: a structured impact analysis is attached covering schema changes, downstream consumers, refresh impact, breaking changes, and data lineage. | Tier 2+ request lacks an impact analysis, or the analysis is missing any of the five required sections. Not applicable to Tier 1. |
| 14 | Decision-audit verification | The decision-audit trail in `lh_control_{project_id}.decision_logs` contains an entry for every classification and routing decision made during triage. Each entry has timestamp, decision, rationale, and decision-maker. | Any triage decision is missing from the audit trail, or entries lack required fields. |
| 15 | Size classification | The request includes a size classification (S/M/L/XL) based on estimated artifact count, complexity, and downstream impact. Classification aligns with tier assignment. | Size classification is missing, or classification contradicts the tier assignment without documented justification. |
| 16 | Change window compliance | For production-targeted requests: the requested deployment window falls within the approved change windows defined in the customer context. Emergency changes must reference an approved exception. | Deployment window falls outside approved change windows without an approved exception reference. Not applicable to dev-only requests. |
