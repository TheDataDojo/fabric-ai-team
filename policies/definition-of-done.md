# Definition of Done

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All workload types across all tiers

---

## 1. Purpose

This policy defines the Definition of Done (DoD) for each of the eight workload types. A request may only transition to `ready_for_delivery` when all mandatory DoD items for its workload type are satisfied. Conditional items are required when the specified condition applies.

---

## 2. Workload Types

| Workload Type | Description |
|--------------|-------------|
| `full-implementation` | Complete end-to-end solution build (bronze through gold, semantic model, reports) |
| `phase-implementation` | A defined phase of a larger implementation (e.g., bronze layer only) |
| `feature-addition` | Adding new functionality to an existing solution |
| `enhancement` | Improving existing functionality without changing scope |
| `bug-fix` | Correcting a defect in an existing solution |
| `troubleshooting` | Investigating and diagnosing an issue (fix may be separate) |
| `documentation-only` | Creating or updating documentation without code changes |
| `model-design-only` | Designing a semantic model or data model without implementation |

---

## 3. DoD Matrix

Legend:
- **M** = Mandatory (always required)
- **C** = Conditional (required when the stated condition applies)
- **--** = Not required

### 3.1 Code and Artifacts

| DoD Item | full-impl | phase-impl | feature-add | enhancement | bug-fix | troubleshoot | doc-only | model-design |
|----------|:---------:|:----------:|:-----------:|:-----------:|:-------:|:------------:|:--------:|:------------:|
| Code committed to version control | M | M | M | M | M | C | -- | -- |
| Naming standards compliant | M | M | M | M | M | -- | -- | M |
| Idempotent execution verified | M | M | M | M | C | -- | -- | -- |
| Error handling implemented | M | M | M | M | M | -- | -- | -- |
| No hardcoded credentials | M | M | M | M | M | -- | -- | -- |

**Conditions:**
- `bug-fix` idempotent execution: required when the fix modifies data processing logic.
- `troubleshooting` code committed: required when the investigation produces diagnostic scripts that should be preserved.

### 3.2 Data Validation

| DoD Item | full-impl | phase-impl | feature-add | enhancement | bug-fix | troubleshoot | doc-only | model-design |
|----------|:---------:|:----------:|:-----------:|:-----------:|:-------:|:------------:|:--------:|:------------:|
| Row count validation | M | M | M | C | C | -- | -- | -- |
| Schema match validation | M | M | M | C | C | -- | -- | -- |
| Null check validation | M | M | M | C | C | -- | -- | -- |
| Business rule validation | M | M | C | C | M | -- | -- | -- |
| Referential integrity check | M | M | C | C | C | -- | -- | -- |
| G3 gate passed | M | M | M | C | M | -- | -- | -- |

**Conditions:**
- `enhancement` / `bug-fix` row count/schema/null: required when the change affects data output.
- `feature-addition` business rule/referential integrity: required when the feature introduces new business logic or relationships.
- `bug-fix` referential integrity: required when the bug involved data relationships.
- `enhancement` G3: required when the change affects data output.

### 3.3 Quality Gates

| DoD Item | full-impl | phase-impl | feature-add | enhancement | bug-fix | troubleshoot | doc-only | model-design |
|----------|:---------:|:----------:|:-----------:|:-----------:|:-------:|:------------:|:--------:|:------------:|
| G0 Request Intake passed | M | M | M | M | M | M | M | M |
| G1 Design Review passed | M | M | M | C | C | -- | -- | M |
| G2 Code Review passed | M | M | M | M | M | -- | -- | -- |
| G3 Data Validation passed | M | M | M | C | M | -- | -- | -- |
| G4 Documentation Review passed | M | M | M | M | C | C | M | M |
| G5 Delivery Readiness passed | M | M | M | M | M | C | M | M |

**Conditions:**
- `enhancement` G1: required when the enhancement changes architecture or data model.
- `bug-fix` G1: required when the fix requires a design change.
- `bug-fix` G4: required when the fix changes documented behavior.
- `troubleshooting` G4: required when the investigation produces findings that should be documented.
- `troubleshooting` G5: required when deliverables are produced (diagnostic report, recommendations).
- `enhancement` G3: required when the change affects data output.

### 3.4 Documentation

| DoD Item | full-impl | phase-impl | feature-add | enhancement | bug-fix | troubleshoot | doc-only | model-design |
|----------|:---------:|:----------:|:-----------:|:-----------:|:-------:|:------------:|:--------:|:------------:|
| Request summary | M | M | M | M | M | M | M | M |
| Change log | M | M | M | M | M | C | M | M |
| SDD | M | M | C | C | -- | -- | -- | M |
| Data dictionary | M | M | C | C | -- | -- | -- | M |
| Runbook | M | M | C | C | -- | -- | -- | -- |
| ADR | C | C | C | -- | -- | -- | -- | C |
| Handoff package | C | C | C | -- | -- | -- | -- | C |

**Conditions:**
- `feature-addition` SDD/data dictionary/runbook: required when the feature introduces new artifacts or significant logic.
- `enhancement` SDD/data dictionary/runbook: required when the enhancement changes documented architecture.
- ADR: required for Tier 3 requests of any workload type.
- Handoff package: required for Tier 3 requests of any workload type.
- `troubleshooting` change log: required when diagnostic actions modified any artifact.
- `model-design` ADR/handoff: required for Tier 3 requests.

### 3.5 Release and Deployment

| DoD Item | full-impl | phase-impl | feature-add | enhancement | bug-fix | troubleshoot | doc-only | model-design |
|----------|:---------:|:----------:|:-----------:|:-----------:|:-------:|:------------:|:--------:|:------------:|
| Release manifest created | M | M | M | M | M | -- | -- | -- |
| Rollback plan documented | M | M | M | M | M | -- | -- | -- |
| Post-deployment verification | M | M | M | M | M | -- | -- | -- |
| Approval obtained (if required) | M | M | M | M | M | C | C | C |

**Conditions:**
- `troubleshooting` approval: required when deliverables include actionable recommendations requiring operator sign-off.
- `documentation-only` approval: required for Tier 2+ documentation changes.
- `model-design` approval: required when the design will proceed to implementation.

---

## 4. Validation Procedure

### 4.1 Automated Validation

The agent validates each DoD item programmatically where possible:

| DoD Item | Validation Method |
|----------|------------------|
| Code committed | Verify artifact exists in version control with expected version |
| Naming standards | Pattern-match all artifact names against `/policies/naming-standards.md` |
| Idempotent execution | Re-run the process and verify output matches (no duplicates, no errors) |
| No hardcoded credentials | Scan code for credential patterns (API keys, passwords, connection strings) |
| Row count validation | Compare output row counts against expected counts |
| Schema match | Compare output schema against target definition |
| Null checks | Query for null values in required columns |
| Quality gates | Verify gate evidence records exist with `pass` decision |
| Release manifest | Validate manifest structure and checksum integrity |

### 4.2 Manual Validation

Some DoD items require human judgment:

| DoD Item | Validation Method |
|----------|------------------|
| Business rule validation | Operator reviews sample output against business expectations |
| Documentation accuracy | Operator reviews documentation against implemented solution |
| Rollback plan completeness | Operator confirms rollback procedures are actionable |
| Handoff package quality | Operator confirms handoff is sufficient for support team |

### 4.3 Validation Sequence

1. Run all automated validations.
2. Compile validation results.
3. If any mandatory item fails, return to `executing` state for remediation.
4. If all automated validations pass, submit manual validation items for operator review.
5. If operator confirms all manual items, the request passes the DoD check.

---

## 5. DoD and Quality Gate Cross-Reference

| DoD Category | Primary Quality Gate |
|-------------|---------------------|
| Code and Artifacts | G2 (Code Review) |
| Data Validation | G3 (Data Validation) |
| Documentation | G4 (Documentation Review) |
| Release and Deployment | G5 (Delivery Readiness) |

The DoD check at G5 is the final comprehensive validation. Individual gate evaluations validate their respective DoD categories incrementally.

---

## 6. DoD Exceptions

No DoD item may be waived without explicit operator approval. If a mandatory item cannot be satisfied:

1. The agent documents why the item cannot be satisfied.
2. The agent proposes a mitigation (alternative validation, deferred item, risk acceptance).
3. The operator must explicitly approve the exception.
4. The exception is recorded in the execution journal as a `gate_result` event with details.
5. The exception is noted in the request summary and delivery documentation.

---

## 7. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/quality-gates.md` | Gate-specific validation criteria map to DoD categories |
| `/policies/documentation-standards.md` | Documentation requirements by tier |
| `/policies/naming-standards.md` | Naming compliance validation |
| `/policies/release-and-rollback.md` | Release manifest and rollback plan requirements |
| `/policies/observability-and-metrics.md` | Validation results recorded in execution journal |

---

## 8. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
