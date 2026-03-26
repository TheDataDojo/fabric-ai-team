# Workflow: Bug Fix

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Workload Type:** `bug-fix`
**Typical Tier:** Tier 1
**Quality Gates:** G0, G1 (conditional), G2, G3, G4 (conditional), G5

---

## 1. Purpose

This workflow governs the diagnosis and correction of defects in existing artifacts. A bug fix corrects behavior that deviates from documented or expected specifications. This workflow includes an expedited path for critical production defects that bypasses non-essential gates while preserving quality evidence. If the root cause is unclear, the `troubleshooting` workflow should be used first.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Request type | Reported defect in an existing artifact with a defined expected behavior |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/` |
| Project context | Project context exists with deployed artifacts |
| Defect evidence | Defect is reproducible or has clear evidence (error logs, incorrect output, data mismatch) |
| Workspace access | Target Fabric workspace is accessible at Delivery permission tier |

---

## 3. Required Inputs

- Defect report: observed behavior vs. expected behavior
- Target artifact identifier (which lakehouse, table, notebook, measure, or report)
- Reproduction steps or evidence of the defect
- Severity classification (critical, high, medium, low)
- Environment where the defect was observed (dev, test, prod)

---

## 4. Step Table — Standard Path

| Step | Capability | Activity | Quality Gate |
|------|-----------|----------|-------------|
| 1 | `request-analyst` | Classify request as `bug-fix`, assign Tier 1, assess severity, generate routing manifest | G0 |
| 2 | `environment-scout` | Discover workspace topology, locate defective artifact, assess environment state | -- |
| 3 | `source-data-analyst` | Root cause analysis: examine data lineage, trace the defect through bronze/silver/gold layers | -- |
| 4 | `dimensional-modeler` | Plan fix: define corrective action, assess if design change is required | G1 (conditional) |
| 5 | `fabric-engineer` | Implement fix: modify the defective artifact(s) to correct the behavior | G2 |
| 6 | `quality-assurance-analyst` | Verification: confirm the defect is resolved with the specific test case | G3 |
| 7 | `quality-assurance-analyst` | Regression check: validate that the fix does not introduce new defects in related artifacts | G3 |
| 8 | `documentation-engineer` | Update documentation if the fix changes documented behavior | G4 (conditional) |
| 9 | `orchestrator` | Assemble release manifest, rollback plan, delivery package | G5 |

---

## 5. Step Table — Expedited Path (Critical Production Defects)

The expedited path is available when severity is `critical` and the defect is in a production environment. It compresses the timeline but does not skip quality evidence.

| Step | Capability | Activity | Quality Gate |
|------|-----------|----------|-------------|
| 1 | `request-analyst` | Classify as `bug-fix`, severity `critical`, Tier 1, generate routing manifest | G0 |
| 2 | `environment-scout` | Quick environment assessment, locate defective artifact | -- |
| 3 | `fabric-engineer` | Root cause analysis and fix implementation combined | G2 |
| 4 | `quality-assurance-analyst` | Verification and regression check combined | G3 |
| 5 | `orchestrator` | Assemble release manifest with expedited rollback plan | G5 |
| 6 | `documentation-engineer` | Post-fix documentation update (may follow delivery) | G4 (deferred) |

On the expedited path, G1 is skipped unless the fix requires a design change. G4 documentation may be completed after delivery but must be finalized before the request transitions to `closed`.

---

## 6. State Progression

```
received -> triaged -> planned -> executing -> ready_for_delivery -> [awaiting_approval] -> delivered -> closed
```

Typical state flow (standard path):

1. **received -> triaged**: G0 passes; request classified as `bug-fix`, Tier 1.
2. **triaged -> planned**: Root cause identified; fix plan defined.
3. **planned -> executing**: G1 auto-approved in dev (or skipped if no design change needed).
4. **executing**: Steps 5-8 execute. Dev auto-progresses.
5. **executing -> ready_for_delivery**: G4 (conditional) and G5 pass.
6. **ready_for_delivery -> delivered**: Tier 1 dev: auto. Test (no risk): notify. Prod: always approval.
7. **delivered -> closed**: Fix confirmed, documentation finalized.

---

## 7. Approval Points

| Point | Gate | Environment Behavior |
|-------|------|---------------------|
| Design review | G1 | Conditional: only when fix requires design change. Dev: auto-progress. Test/Prod: operator approval |
| Code review | G2 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Data validation failure | G3 | Failure transitions to `qa_failed`; agent remediates |
| Documentation review | G4 | Conditional: only when fix changes documented behavior. Dev: auto-progress |
| Delivery readiness | G5 | Tier 1 dev: auto. Test (no risk): notify. Prod: always approval |

---

## 8. Expected Outputs

| Output | Description |
|--------|-------------|
| Fixed artifact(s) | Corrected version of the defective artifact(s) |
| Verification evidence | Test case proving the defect is resolved |
| Regression evidence | Test results proving no new defects introduced |
| Updated documentation | Documentation updated if fix changes documented behavior (conditional) |
| Change log | Versioned record of the bug fix |
| Release manifest | Artifact inventory with checksums and rollback classes |
| Rollback plan | Per-artifact rollback procedures |

---

## 9. Definition of Done Reference

All mandatory DoD items for `bug-fix` must be satisfied per `/policies/definition-of-done.md` Section 3. Key items:

- Code committed to version control (mandatory)
- Naming standards compliant (mandatory)
- Idempotent execution verified (conditional: when fix modifies data processing logic)
- Error handling implemented (mandatory)
- Business rule validation passed (mandatory)
- G0 passed (mandatory), G1 (conditional), G2 passed (mandatory), G3 passed (mandatory), G4 (conditional), G5 (conditional for troubleshooting transition, mandatory for standalone)
- Change log updated (mandatory)
- Release manifest and rollback plan created (mandatory)
- Post-deployment verification completed (mandatory)

---

## 10. Severity Classification

| Severity | Definition | SLO Target | Expedited Path |
|----------|-----------|-----------|----------------|
| Critical | Production data corruption, system outage, or security breach | 2 business hours | Available |
| High | Incorrect production output affecting business decisions | 4 business hours | Not available |
| Medium | Incorrect output in non-critical path or test environment | 1 business day | Not available |
| Low | Cosmetic or minor logic issue with workaround available | 2 business days | Not available |

---

## 11. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Root cause unclear | `triaged` | `waiting_for_context` | Transition to `troubleshooting` workflow or request more evidence |
| G1 fix design denied | `awaiting_approval` | `planned` | Revise fix approach based on feedback |
| Fix verification fails | `executing` | `qa_failed` | Agent re-diagnoses root cause, applies revised fix |
| Fix introduces regression | `executing` | `qa_failed` | Agent investigates regression, remediates |
| 3x fix/verification failures | `qa_failed` | `blocked` | Escalate to operator |

---

## 12. Transition to Troubleshooting

If root cause analysis at Step 3 cannot identify the defect source, this workflow may be paused and a `troubleshooting` workflow initiated. The bug-fix request transitions to `waiting_for_context` until the troubleshooting workflow produces findings. Once root cause is established, the bug-fix workflow resumes from Step 4.

---

## 13. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition rules |
| `/policies/quality-gates.md` | Gate criteria and evidence format |
| `/policies/approval-matrix.md` | Approval requirements and risk triggers |
| `/policies/definition-of-done.md` | DoD checklist for `bug-fix` |
| `/policies/release-and-rollback.md` | Release manifest and rollback procedures |
| `/workflows/troubleshooting.md` | Prerequisite workflow if root cause is unclear |
| `/workflows/enhancement.md` | Alternative if the change is an improvement, not a defect correction |
| `/skills/orchestrator.md` | Workflow execution and coordination |
| `/skills/request-analyst.md` | Request classification and severity assessment |
| `/skills/environment-scout.md` | Workspace discovery |
| `/skills/source-data-analyst.md` | Data lineage and root cause analysis |
| `/skills/fabric-engineer.md` | Fix implementation |
| `/skills/quality-assurance-analyst.md` | Verification and regression testing |
| `/skills/documentation-engineer.md` | Documentation updates |

---

## 14. Regression Run Steps (v3.3)

Per `/policies/regression-benchmark-harness.md`, every bug fix must execute regression benchmarks before and after the fix to ensure the correction does not introduce new defects.

### 14.1 Pre-Fix Regression Baseline

1. **Capture current metric snapshot** — execute the regression harness against all artifacts in the fix scope and their downstream consumers. Record row counts, schema fingerprints, and key measure values in `lh_control_{project_id}.regression_baselines`.
2. **Capture performance baseline** — record execution duration, Spark stage counts, and peak memory for each notebook in scope.
3. **Tag baseline** — assign a baseline tag in the format `baseline_{request_id}_pre` and lock the baseline record to prevent overwrite.

### 14.2 Post-Fix Regression Comparison

1. **Execute post-fix harness** — re-run the identical regression harness after the fix is applied. Record results with tag `baseline_{request_id}_post`.
2. **Compare row counts** — delta between pre and post must be within documented tolerance (default +/- 0.1% for unchanged tables, unlimited for intentionally modified tables).
3. **Compare schema fingerprints** — any schema change in an artifact not explicitly listed in the fix scope is flagged as a regression failure.
4. **Compare key measures** — derived measures and aggregations must match pre-fix values within tolerance unless the fix intentionally changes them. Deviations require documented justification.
5. **Generate regression report** — produce a comparison report and attach it to the G3 gate evidence. If any unintended deviation is detected, transition the request to `qa_failed` and route to the fabric-engineer for investigation.

---

## 15. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
