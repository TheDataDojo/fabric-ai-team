# G4 — Documentation Review Gate

## Gate Name
G4 - Documentation Review Gate

## Purpose
Validate that all documentation is complete, accurate, and reflects the implemented solution rather than outdated design assumptions. This gate ensures that deliverables include the documentation necessary for operational support, knowledge transfer, and future maintenance.

## Trigger Conditions
- The documentation-engineer has completed all required documents for the request tier.
- Implementation is finalized (G2 and G3 have passed), so documentation can be verified against actual artifacts.
- Documentation is submitted for QA review before inclusion in the delivery package.

## Checklist

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 1  | Required documents present | All documents mandated by the request tier (per `/policies/documentation-standards.md`) are present. Tier 1: data dictionary and change log. Tier 2: adds SDD and runbook. Tier 3: adds ERD, data flow diagram, ADRs, and handoff package. | Any required document for the request tier is missing. |
| 2  | SDD accuracy | The SDD reflects the implemented solution, not just the initial design. Table names, column lists, data types, SCD types, and grain statements match the actual deployed artifacts. Any design changes made during implementation are incorporated. | The SDD describes tables, columns, or logic that differ from the implemented solution, or implementation changes are not reflected. |
| 3  | Data dictionary completeness | The data dictionary covers every delivered table and every column within those tables. Each entry includes: column name, data type, nullability, description, source mapping, and business definition. | Any table or column is missing from the data dictionary, or entries lack required fields. |
| 4  | Runbook content | The runbook contains operational procedures for each pipeline: execution schedule, parameters, dependency chain, expected duration, monitoring approach, common failure scenarios with resolution steps, and escalation contacts. | The runbook is missing for any pipeline, or any required section within a runbook is absent or contains only placeholder text. |
| 5  | Diagrams present | Required diagrams are present: ERD showing all tables and relationships, data flow diagram showing source-to-target movement across layers, and pipeline orchestration diagram. Diagram types match the request tier requirements. | Any required diagram type is missing for the request tier. |
| 6  | Diagram accuracy | Diagrams match the implemented solution. ERD table names, relationships, and cardinalities match deployed tables. Data flow shows actual source systems and transformations. Pipeline diagrams reflect actual activity sequence and dependencies. | Any diagram depicts tables, relationships, flows, or pipeline structures that do not exist in the implementation, or omits implemented artifacts. |
| 7  | Mermaid diagram rendering | All Mermaid diagrams use valid syntax and render correctly without errors. Diagrams are legible at standard viewing size. Node labels are descriptive and not truncated. | Any Mermaid diagram contains syntax errors, fails to render, or is illegible. |
| 8  | No stale references | All document references to table names, column names, notebook names, pipeline names, and file paths resolve to artifacts that exist in the current implementation. No references point to renamed or removed artifacts. | Any reference points to an artifact that has been renamed, removed, or never existed. |
| 9  | ADR completeness | Each significant design decision has a corresponding ADR. Each ADR contains: title, date, status (proposed/accepted/deprecated/superseded), context, decision, and consequences. ADRs are numbered sequentially. | A significant decision lacks an ADR, or any ADR is missing required sections. |
| 10 | Change log current | The change log includes an entry for the current delivery. The entry lists: date, request ID, summary of changes, affected artifacts, and author. Prior entries are unmodified. | The change log has no entry for the current delivery, or the entry is incomplete. |
| 11 | Template compliance | All documents follow the structure defined in their respective templates under `/templates/docs/`. Section headings, ordering, and required content blocks match the template. No required sections are omitted or reordered. | Any document deviates from its template structure without documented justification. |
| 12 | No sensitive information | Documents contain no credentials, API keys, internal-only URLs, IP addresses of production systems, or other information that should not appear in customer-facing documentation. Connection references use parameter names, not actual values. | Any sensitive information is found in document content, diagrams, code samples, or configuration examples. |

## Failure Handling
1. On any checklist failure, record the failing item numbers, the specific documents affected, and precise guidance on what must be corrected.
2. Return the documentation to the documentation-engineer with rework instructions for each failing item.
3. The documentation-engineer must address all failures and resubmit for G4 re-evaluation.
4. Maximum of 3 rework cycles is permitted. If documentation still fails after 3 cycles, escalate to the operator.
5. Each rework cycle must be logged in the execution journal with timestamps and a summary of changes made.

## Approval Requirements
- **Standard (no risk triggers)**: G4 passes automatically when all checklist items are satisfied.
- **Risk-triggered approval**: Operator review is required when any risk trigger is active (schema change, security change, production-adjacent data, breaking change). The operator reviews documentation to confirm that risk-related changes are properly documented and communicated.

## Output Format
```yaml
gate: G4
gate_name: Documentation Review Gate
request_id: REQ-YYYY-NNNN
evaluated_by: qa-analyst
evaluated_at: ISO-8601 timestamp
result: PASS | FAIL
rework_cycle: 0-3
checklist:
  - item: 1
    description: Required documents present
    result: PASS | FAIL
    evidence: "List of documents verified"
    notes: "Optional additional context"
  # ... items 2-12 follow same structure
failures:
  - item: <number>
    document: "affected document name or path"
    reason: "Specific reason for failure"
    rework_instruction: "What the documentation-engineer must fix"
approval:
  required: true | false
  trigger: "risk flag that triggered approval requirement"
  approver: operator | auto
  status: approved | pending | not_required
```

### v3.3 Extension Checks

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 13 | Documentation provenance check | All documentation files include a metadata header with author, last-updated date, request ID, and version number. Metadata is consistent with the execution journal and release manifest. | Any document lacks the metadata header, or metadata values are inconsistent with the journal or manifest. |
| 14 | Decision-audit verification | All documentation decisions (scope inclusions/exclusions, template deviations, diagram choices) are recorded in `lh_control_{project_id}.decision_logs` with timestamp, decision, rationale, and decision-maker. | Any documentation decision is missing from the audit trail, or entries lack required fields. |
| 15 | Workbook completeness | The delivery workbook (if required by tier) is complete with all mandatory tabs populated and cross-referenced with the SDD, data dictionary, and runbook. No tab contains only placeholder content. | Workbook is required but incomplete, tabs contain placeholders, or cross-references to other documents are broken. |
| 16 | Exit-readiness documentation | Documentation includes all artifacts required for the customer exit-pack per `/policies/customer-portability-exit.md`. Each exit-pack package has its documentation component present and current. | Any exit-pack documentation component is missing or stale (last-updated date older than the current release). |
