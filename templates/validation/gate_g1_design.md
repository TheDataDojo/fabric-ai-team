# G1 — Design Review Gate

## Gate Name
G1 - Design Review Gate

## Purpose
Validate that the solution design is technically sound, follows Kimball methodology, and is complete before any implementation work begins. This gate prevents flawed designs from propagating into code and data, where corrections are significantly more expensive.

## Trigger Conditions
- The dimensional-modeler has completed the solution design document (SDD).
- All design artifacts (ERD, source-to-target mappings, SCD specifications) are drafted.
- The design is submitted for QA review before implementation handoff to the fabric-engineer.

## Checklist

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 1  | Kimball methodology compliance | Dimensional model uses proper grain definition, fact tables are one of the valid types (transaction, periodic snapshot, accumulating snapshot, factless), and dimensions are structured correctly (no parent-child hierarchies without bridge tables). | Model uses normalized patterns without justification, fact types are unspecified, or grain is ambiguous. |
| 2  | Star schema validity | Schema follows star schema structure. Any snowflaking is explicitly justified with a documented rationale (e.g., very large outrigger dimension). Justification is recorded in an ADR. | Snowflaked dimensions exist without documented justification, or the model is fully normalized. |
| 3  | SCD type specification | Each dimension table has its SCD type specified (Type 0, 1, 2, 3, or 6). The chosen type is justified based on business requirements for historical tracking. | Any dimension lacks an SCD type assignment, or the type contradicts the stated tracking requirements. |
| 4  | Grain definition | Every fact table has an explicit grain statement in the format: "One row represents one {business event} per {granularity}." The grain is at the lowest useful level. | Grain statement is missing, vague (e.g., "transaction level"), or inconsistent with the columns present. |
| 5  | Naming conventions | All table names, column names, and schema names comply with `/policies/naming-standards.md`. Prefixes are correct (dim_, fact_, bridge_). Column suffixes are correct (_key, _id, _date, _flag, _amount, _count). | Any artifact name violates the naming standard. |
| 6  | Conformed dimensions | Dimensions that exist in other models within the same project or customer are identified. Reuse is planned where the grain and attributes align. New dimensions are only created when no conformable candidate exists. | A new dimension is created that duplicates an existing conformed dimension without justification. |
| 7  | Source-to-target mapping | Mapping document covers every target column. Each mapping entry specifies: source system, source table, source column, transformation logic, and data type. | Any target column lacks a mapping, or transformation logic is described as "TBD" or left blank. |
| 8  | Data type appropriateness | Data types are specified for all columns. Types are appropriate for content (e.g., dates use DATE/TIMESTAMP not STRING, monetary values use DECIMAL not FLOAT). Types are consistent across related columns in different tables. | Data types are missing, inappropriate for the data content, or inconsistent across joins. |
| 9  | Volume estimation | Estimated row counts are provided for each table at initial load and steady-state. Growth rate is estimated (rows per day/week/month). | Volume estimates are absent for any table. |
| 10 | Performance considerations | Partitioning strategy is specified for large fact tables (partition column and justification). Indexing or Z-ordering strategy is documented. Known query patterns are considered. | No partitioning or indexing strategy is documented for tables expected to exceed 10 million rows. |
| 11 | SDD completeness | The SDD document contains all required sections per the SDD template: overview, scope, dimensional model, source-to-target mappings, SCD specifications, volume estimates, performance strategy, and assumptions. | Any required section is missing or contains only placeholder text. |
| 12 | Architecture decision records | Significant design decisions are recorded in ADR format. At minimum: technology choices, pattern deviations, and trade-off decisions each have an ADR. Each ADR includes context, decision, and consequences. | A significant decision is made without a corresponding ADR, or an ADR lacks the required sections. |

## Failure Handling
1. On any checklist failure, record the failing item numbers, reasons, and specific guidance for correction.
2. Return the design to the dimensional-modeler with rework instructions targeting each failing item.
3. The dimensional-modeler must address all failures and resubmit the updated design for G1 re-evaluation.
4. Maximum of 3 rework cycles is permitted. If the design still fails after 3 cycles, escalate to the operator with the full failure history and a recommendation (redesign from scratch or bring in additional expertise).
5. Each rework cycle must be logged in the execution journal with timestamps and change summaries.

## Approval Requirements
- **All tiers**: Operator review and sign-off is always required for design approval. The operator must confirm they have reviewed the dimensional model, agree with the approach, and authorize implementation to proceed.
- The operator may approve with conditions (e.g., "approved pending volume test in dev").

## Output Format
```yaml
gate: G1
gate_name: Design Review Gate
request_id: REQ-YYYY-NNNN
evaluated_by: qa-analyst
evaluated_at: ISO-8601 timestamp
result: PASS | FAIL
rework_cycle: 0-3
checklist:
  - item: 1
    description: Kimball methodology compliance
    result: PASS | FAIL
    evidence: "Description of what was verified"
    notes: "Optional additional context"
  # ... items 2-12 follow same structure
failures:
  - item: <number>
    reason: "Specific reason for failure"
    rework_instruction: "What the dimensional-modeler must fix"
approval:
  required: true
  approver: operator
  status: approved | pending | approved_with_conditions
  conditions: "Any conditional approval terms"
```

### v3.3 Extension Checks

| #  | Check Item | Pass Criteria | Fail Criteria |
|----|-----------|---------------|---------------|
| 13 | Governance review — data classification | Every table in the design has a data classification assigned per `/policies/data-classification.md` (Public, Internal, Confidential, Restricted). Classification is recorded in the SDD and in `lh_control_{project_id}.classification_registers`. | Any table lacks a data classification, or classification is not recorded in both the SDD and the control lakehouse. |
| 14 | Governance review — data stewardship | Each domain in the design has a named data steward assigned. Steward assignments are recorded in the project context and referenced in the SDD. | Any domain lacks a steward assignment, or steward is not recorded in the project context. |
| 15 | Decision-audit verification | All design decisions (pattern selection, technology choices, trade-offs) are recorded in `lh_control_{project_id}.decision_logs` with timestamp, decision, rationale, and decision-maker. ADRs cross-reference decision log entries. | Any design decision is missing from the audit trail, or ADRs do not reference corresponding decision log entries. |
| 16 | Workbook readiness | The design workbook (if required by tier) is complete with all tabs populated: entity inventory, source-to-target mappings, SCD specifications, volume estimates, and naming validation results. | Workbook is required but missing, or any mandatory tab is empty or contains only placeholder content. |
