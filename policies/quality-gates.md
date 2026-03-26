# Quality Gates

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All requests across all tiers and environments

---

## 1. Purpose

This policy defines six quality gates (G0-G5) that govern request progression through the delivery lifecycle. Each gate specifies validation criteria, approval requirements, and evidence outputs. Gates enforce quality incrementally and prevent defects from propagating downstream.

---

## 2. Gate Overview

| Gate | Name | When | Purpose |
|------|------|------|---------|
| G0 | Request Intake | `received` -> `triaged` | Validate request completeness and classify correctly |
| G1 | Design Review | `planned` -> `executing` | Validate design decisions and impact assessment |
| G2 | Code Review | During `executing` | Validate code quality, security, and performance |
| G3 | Data Validation | During `executing` | Validate data correctness and integrity |
| G4 | Documentation Review | `executing` -> `ready_for_delivery` | Validate documentation completeness and accuracy |
| G5 | Delivery Readiness | `ready_for_delivery` -> `delivered` | Validate release package and rollback plan |

---

## 3. G0 — Request Intake

### 3.1 Validation Criteria

| Check | Description | Pass Condition |
|-------|-------------|---------------|
| Completeness | All required fields present in request | No missing required fields |
| Classification | Tier (1/2/3) and workload type assigned | Valid tier and workload type from defined enums |
| Routing | Request assigned to correct project and customer context | Customer context file exists and is loaded |
| Duplicate check | No existing open request with identical scope | No duplicate found, or duplicate acknowledged |
| Scope clarity | Request scope is unambiguous | For Tier 2+: scope statement reviewed; for Tier 1: basic check |

### 3.2 Approval

- Tier 1: Auto-approved if all checks pass.
- Tier 2+: Operator approves the request manifest (scope, tier, workload type classification).

### 3.3 Evidence Output

```json
{
  "gate": "G0",
  "request_id": "REQ-xxx",
  "checks": [
    {"name": "completeness", "result": "pass", "details": "..."},
    {"name": "classification", "result": "pass", "details": "Tier 2, full-implementation"},
    {"name": "routing", "result": "pass", "details": "Customer: acme, Project: sales-analytics"},
    {"name": "duplicate_check", "result": "pass", "details": "No duplicates found"},
    {"name": "scope_clarity", "result": "pass", "details": "..."}
  ],
  "decision": "pass",
  "approved_by": "operator",
  "timestamp": "2026-03-24T10:00:00Z"
}
```

### 3.4 Failure Handling

If G0 fails, the request remains in `received` state. The agent issues a clarification request per `/policies/clarification-and-assumptions.md` and the request transitions to `waiting_for_context`.

---

## 4. G1 — Design Review

### 4.1 Validation Criteria

| Check | Description | Pass Condition |
|-------|-------------|---------------|
| Model review | Semantic model design follows naming standards and best practices | Compliant with `/policies/naming-standards.md` |
| Architecture validation | Solution architecture is appropriate for the workload type | Architecture aligns with Fabric capabilities and patterns |
| Impact assessment | Downstream impact of changes is documented | All affected consumers identified and impact classified |
| Naming compliance | All proposed artifact names follow naming standards | Full compliance with `/policies/naming-standards.md` |
| Assumption review | All active assumptions reviewed | High-impact assumptions confirmed or clarified |

### 4.2 Approval

- Operator approval is always required at G1 for all tiers and environments.
- The design review includes the proposed approach, artifact list, and impact assessment.

### 4.3 Evidence Output

Same structure as G0 with gate-specific checks. Includes the approved design document or summary.

### 4.4 Failure Handling

If G1 fails, the request returns to `planned` state. The agent revises the design based on feedback and re-submits for review.

---

## 5. G2 — Code Review

### 5.1 Validation Criteria

| Check | Description | Pass Condition |
|-------|-------------|---------------|
| Code standards | Code follows established patterns and style guidelines | No style violations; consistent with project conventions |
| Security scan | No secrets, no SQL injection vectors, no unsafe patterns | Zero security findings |
| Performance check | No obvious performance anti-patterns | No full-table scans without filters, no unnecessary data movement |
| Error handling | Appropriate error handling and logging | All failure paths handled; errors logged with context |
| Idempotency | Code is safely re-runnable | Merge/upsert patterns used; no destructive overwrite without guard |
| Naming compliance | All code artifacts follow naming standards | Full compliance with `/policies/naming-standards.md` |
| Contract validation | Pre-transformation contract validation is implemented | All Silver/Gold notebooks include contract validation step per `/policies/data-contracts-and-drift.md` Section 5.0 |
| Surrogate key compliance | Surrogate keys use bigint, not hash | Per `/policies/surrogate-key-strategy.md` — hash columns used only for change detection |

### 5.2 Approval

- Dev environment: Auto-approved if all checks pass.
- Test/Prod: Operator approval required only when a risk trigger fires per `/policies/approval-matrix.md` (schema change, security change, production-adjacent data, breaking change, data deletion, permission elevation).
- If no risk trigger fires in test: notification only, auto-approved.

### 5.3 Evidence Output

Same structure as G0 with gate-specific checks. Includes code review summary and any findings.

### 5.4 Failure Handling

If G2 fails, the agent fixes the identified issues and re-submits. The request remains in `executing` state.

---

## 6. G3 — Data Validation

### 6.1 Validation Criteria

| Check | Description | Pass Condition |
|-------|-------------|---------------|
| Row counts | Output row counts match expected counts or documented variance | Counts within acceptable tolerance (defined per request) |
| Schema match | Output schema matches target schema definition | All columns present with correct data types |
| Null checks | Required fields have no unexpected nulls | Null rate within defined threshold per column |
| Business rules | Business logic produces correct results | Sample validation against known-good values |
| Referential integrity | Foreign key relationships are valid | Zero orphan records in dimension references |
| Uniqueness | Primary keys and natural keys are unique | Zero duplicate keys |
| Range validation | Numeric and date values within expected ranges | Zero out-of-range values or documented exceptions |
| Contract compliance | Data conforms to active data contract | Contract validation result is `pass` or `pass_with_warnings` per `/schemas/contract-validation-result.schema.yaml` |
| Surrogate key integrity | Dimension surrogate keys are unique bigint; unknown member present | Per `/policies/surrogate-key-strategy.md` R1, R5 |

### 6.2 Approval

- G3 does not require operator approval by default.
- Results are recorded and available for review at subsequent gates.
- If data validation fails, the agent must fix and re-validate before proceeding.

### 6.3 Evidence Output

Same structure as G0 with gate-specific checks. Includes row counts, sample data comparisons, and validation statistics.

### 6.4 Failure Handling

If G3 fails, the request transitions to `qa_failed` state. The agent diagnoses the root cause, fixes the issue, and re-validates. After 3 consecutive G3 failures, the request transitions to `blocked` with operator escalation.

---

## 7. G4 — Documentation Review

### 7.1 Validation Criteria

| Check | Description | Pass Condition |
|-------|-------------|---------------|
| Completeness | All required documents per tier are present | Document checklist fully satisfied per `/policies/documentation-standards.md` |
| Accuracy | Documentation matches implemented solution | No discrepancies between docs and code/config |
| Diagram validation | All required diagrams present and accurate | Diagrams render correctly and reflect current state |
| Template compliance | Documents follow standard templates | All documents use templates from `/templates/docs/` |
| Version alignment | Document versions match artifact versions | No version mismatches |

### 7.2 Approval

- Dev environment: Auto-approved if all checks pass.
- Test/Prod: Operator approval required only when a risk trigger fires per `/policies/approval-matrix.md`.
- If no risk trigger fires in test: notification only, auto-approved.

### 7.3 Evidence Output

Same structure as G0 with gate-specific checks. Includes documentation inventory and compliance status.

### 7.4 Failure Handling

If G4 fails, the agent updates documentation and re-submits. The request remains in `executing` state.

---

## 8. G5 — Delivery Readiness

### 8.1 Validation Criteria

| Check | Description | Pass Condition |
|-------|-------------|---------------|
| Release manifest | Complete manifest with all artifacts listed | All artifacts have name, type, path, checksum, version, rollback_class |
| Rollback plan | Rollback plan exists for every artifact | Per-class rollback procedures defined per `/policies/release-and-rollback.md` |
| Handoff documentation | Handoff docs complete for the tier level | Tier-appropriate documentation package assembled |
| Definition of done | All DoD items satisfied for the workload type | Full compliance with `/policies/definition-of-done.md` |
| Open assumptions | No active high-impact assumptions remain | All high-impact assumptions resolved |
| Open clarifications | No pending clarification requests | All clarifications answered or withdrawn |
| Quality evidence | Evidence from all prior gates is complete | G0-G4 evidence records present and passing |
| Metadata completeness | All 14 control metadata domains written to | Per `/policies/control-metadata-lakehouse.md` Section 8.5 |
| Execution logs complete | Every notebook/pipeline run has a journal entry | `journal_` records match artifact count |
| Decision audit trail | All AI/operator decisions logged | `ai_` records for all non-trivial decisions |
| Lineage graph complete | Full dependency graph validated | Per `/policies/control-metadata-lakehouse.md` Section 8.4 |
| Contract validations logged | All pre-Silver/Gold validations recorded | `journal_contract_validations` records exist |

### 8.2 Approval

- Tier 3 delivery: Operator approval always required.
- All prod deployments: Operator approval always required.
- Test with risk trigger: Operator approval required.
- Tier 1/2 to test without risk trigger: Notification only.
- Dev: Auto-approved.

### 8.3 Evidence Output

Same structure as G0 with gate-specific checks. Includes the complete release manifest and rollback plan summary.

### 8.4 Failure Handling

If G5 fails, the request returns to `executing` state. The agent addresses the gaps and re-submits.

---

## 9. Rework Limits

### 9.1 Maximum Rework Cycles

Each quality gate permits a maximum of **3 rework cycles** before mandatory escalation.

| Rework Cycle | Action |
|-------------|--------|
| 1st failure | Agent fixes issues, re-submits to same gate |
| 2nd failure | Agent fixes issues, re-submits; operator notified of repeated failure |
| 3rd failure | Request transitions to `blocked`; operator must intervene |

### 9.2 Rework Tracking

Each rework cycle is recorded in the execution journal with:
- Gate identifier
- Cycle number (1, 2, or 3)
- Failure reason
- Remediation actions taken
- Re-submission timestamp

---

## 10. Quality Evidence Standard Format

All gate evidence follows this structure:

```json
{
  "gate": "G0-G5",
  "request_id": "REQ-xxx",
  "environment": "dev|test|prod",
  "attempt": 1,
  "checks": [
    {
      "name": "check_name",
      "result": "pass|fail|skip",
      "details": "Human-readable explanation",
      "evidence": "Specific data supporting the result"
    }
  ],
  "decision": "pass|fail",
  "approval_required": true,
  "approved_by": "operator|auto",
  "timestamp": "ISO 8601"
}
```

---

## 11. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/control-plane.md` | State transitions gated by quality gates |
| `/policies/approval-matrix.md` | Approval requirements per gate, environment, and tier |
| `/policies/documentation-standards.md` | G4 documentation requirements by tier |
| `/policies/definition-of-done.md` | G5 DoD validation |
| `/policies/release-and-rollback.md` | G5 release manifest and rollback plan |
| `/policies/naming-standards.md` | G1 and G2 naming compliance |
| `/policies/observability-and-metrics.md` | `gate_start` and `gate_result` journal events |

---

## 12. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.1.0 | 2026-03-25 | v3.3.2: Added contract validation and SK compliance to G2; contract compliance and SK integrity to G3; metadata completeness, execution logs, decision audit, lineage, and contract validation checks to G5 |
| 1.0.0 | 2026-03-24 | Initial release |
