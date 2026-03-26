# Workflow: Enhancement

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Workload Type:** `enhancement`
**Typical Tier:** Tier 1-2
**Quality Gates:** G0, G1 (conditional), G2, G3 (conditional), G4, G5

---

## 1. Purpose

This workflow governs improvements to existing artifacts without changing the solution scope. Enhancements include performance tuning, adding columns to existing tables, modifying transformation logic, updating DAX measures, adjusting incremental refresh windows, or refining data quality rules. The existing artifact must be functional before enhancement work begins.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Request type | Request to improve an existing working artifact (not add new entities or fix a defect) |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/` |
| Project context | Project context exists with deployed artifacts |
| Target artifact | The artifact to enhance is identified and currently operational |
| Workspace access | Target Fabric workspace is accessible at Delivery permission tier |

---

## 3. Required Inputs

- Customer request describing the desired enhancement
- Target artifact identifier (lakehouse, table, notebook, semantic model, or measure)
- Current behavior description (what exists today)
- Desired behavior description (what should change)
- Business justification or performance baseline (if performance-related)

---

## 4. Step Table

| Step | Capability | Activity | Quality Gate |
|------|-----------|----------|-------------|
| 1 | `request-analyst` | Classify request as `enhancement`, assign tier, identify target artifact(s), generate routing manifest | G0 |
| 2 | `environment-scout` | Discover workspace topology, locate target artifact(s), inventory downstream consumers | -- |
| 3 | `request-analyst` | Impact analysis: identify all artifacts and consumers affected by the proposed change | -- |
| 4 | `dimensional-modeler` | Plan changes: define modification approach, assess schema impact, document before/after states | G1 (conditional) |
| 5 | `fabric-engineer` | Execute changes: modify target artifact(s) per the approved plan | G2 |
| 6 | `quality-assurance-analyst` | Regression test: validate that existing functionality is preserved and enhancement works correctly | G3 (conditional) |
| 7 | `documentation-engineer` | Update documentation: SDD, data dictionary, runbook, change log as applicable | G4 |
| 8 | `orchestrator` | Assemble release manifest, rollback plan, delivery package | G5 |

---

## 5. State Progression

```
received -> triaged -> planned -> [awaiting_approval] -> executing -> ready_for_delivery -> [awaiting_approval] -> delivered -> closed
```

Typical state flow:

1. **received -> triaged**: G0 passes; request classified as `enhancement`.
2. **triaged -> planned**: Impact analysis completed; change plan defined.
3. **planned -> executing**: G1 auto-approved in dev (conditional gate). If G1 required and not dev: `planned -> awaiting_approval -> executing`.
4. **executing**: Steps 5-7 execute. Dev auto-progresses; test/prod may pause on risk triggers.
5. **executing -> ready_for_delivery**: G4 and G5 pass.
6. **ready_for_delivery -> delivered**: Tier 1 dev: auto. Tier 1/2 test (no risk): notify. Prod: always approval.
7. **delivered -> closed**: Handoff confirmed.

---

## 6. Approval Points

| Point | Gate | Environment Behavior |
|-------|------|---------------------|
| Design review | G1 | Conditional: required when enhancement changes architecture or data model. Dev: auto-progress. Test/Prod: operator approval |
| Code review | G2 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Data validation | G3 | Conditional: required when enhancement affects data output. Failure transitions to `qa_failed` |
| Documentation review | G4 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Delivery readiness | G5 | Tier 1/2 dev: auto. Test (no risk): notify. Prod: always approval |

---

## 7. Expected Outputs

| Output | Description |
|--------|-------------|
| Modified artifact(s) | Enhanced version of the target artifact(s) |
| Updated notebooks | Modified transformation or ingestion notebooks (if applicable) |
| Updated semantic model | Modified measures, columns, or relationships (if applicable) |
| Updated SDD | Solution Design Document updated (conditional: when architecture changes) |
| Updated data dictionary | Column-level documentation updated (conditional: when schema changes) |
| Updated runbook | Operational guide updated (conditional: when operational procedures change) |
| Change log | Versioned record of enhancement changes |
| Release manifest | Artifact inventory with checksums and rollback classes |
| Rollback plan | Per-artifact rollback procedures |

---

## 8. Definition of Done Reference

All mandatory DoD items for `enhancement` must be satisfied per `/policies/definition-of-done.md` Section 3. Key items:

- Code committed to version control (mandatory)
- Naming standards compliant (mandatory)
- Idempotent execution verified (mandatory)
- Error handling implemented (mandatory)
- Row count, schema, null validation (conditional: when data output affected)
- G0 passed (mandatory), G1 (conditional), G2 passed (mandatory), G3 (conditional), G4 passed (mandatory), G5 passed (mandatory)
- Change log updated (mandatory)
- Release manifest and rollback plan created (mandatory)
- Post-deployment verification completed (mandatory)

---

## 9. Impact Analysis Requirements

Before executing any enhancement, the agent must document:

| Impact Area | Assessment |
|-------------|-----------|
| Schema changes | Columns added, removed, or type-changed in any layer |
| Downstream consumers | Reports, dashboards, or other artifacts consuming the modified artifact |
| Refresh impact | Changes to refresh duration, frequency, or resource consumption |
| Breaking changes | Any modification that alters existing interfaces or consumer behavior |
| Data lineage | Upstream and downstream data flow changes |

If any risk trigger fires (schema change, breaking change, security change, data deletion, permission elevation, production-adjacent data), the approval requirements elevate per `/policies/approval-matrix.md`.

---

## 10. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Unclear enhancement scope | `received` | `waiting_for_context` | Issue clarification request |
| G1 design denied | `awaiting_approval` | `planned` | Revise change plan based on feedback |
| Regression detected | `executing` | `qa_failed` | Agent diagnoses regression root cause, remediates |
| 3x regression failures | `qa_failed` | `blocked` | Escalate to operator |
| Breaking change identified | `executing` | `awaiting_approval` | Risk trigger fires; pause for approval |

---

## 11. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition rules |
| `/policies/quality-gates.md` | Gate criteria and evidence format |
| `/policies/approval-matrix.md` | Approval requirements and risk triggers |
| `/policies/definition-of-done.md` | DoD checklist for `enhancement` |
| `/policies/naming-standards.md` | Naming conventions |
| `/policies/release-and-rollback.md` | Release manifest and rollback procedures |
| `/workflows/feature-addition.md` | Alternative if scope is new entities rather than improvement |
| `/workflows/bug-fix.md` | Alternative if the change corrects a defect |
| `/skills/orchestrator.md` | Workflow execution and coordination |
| `/skills/request-analyst.md` | Request classification and impact analysis |
| `/skills/environment-scout.md` | Workspace discovery and consumer inventory |
| `/skills/fabric-engineer.md` | Artifact modification |
| `/skills/semantic-model-builder.md` | Semantic model modification |
| `/skills/documentation-engineer.md` | Documentation updates |
| `/skills/quality-assurance-analyst.md` | Regression testing and validation |

---

## 12. Regression Run Steps (v3.3)

Per `/policies/regression-benchmark-harness.md`, every enhancement must execute regression benchmarks before and after the change to detect unintended side effects.

### 12.1 Pre-Enhancement Regression Baseline

1. **Capture current metric snapshot** — execute the regression harness against all artifacts in the enhancement scope and their downstream consumers. Record row counts, schema fingerprints, and key measure values in `lh_control_{project_id}.regression_baselines`.
2. **Capture performance baseline** — record execution duration, Spark stage counts, and peak memory for each notebook in scope.
3. **Tag baseline** — assign a baseline tag in the format `baseline_{request_id}_pre` and lock the baseline record to prevent overwrite.

### 12.2 Post-Enhancement Regression Comparison

1. **Execute post-change harness** — re-run the identical regression harness after the enhancement is applied. Record results with tag `baseline_{request_id}_post`.
2. **Compare row counts** — delta between pre and post must be within documented tolerance (default +/- 0.1% for unchanged tables, unlimited for intentionally modified tables).
3. **Compare schema fingerprints** — any schema change in an artifact not explicitly listed in the enhancement scope is flagged as a regression failure.
4. **Compare key measures** — derived measures and aggregations must match pre-enhancement values within tolerance unless the enhancement intentionally changes them. Deviations require documented justification.
5. **Generate regression report** — produce a comparison report and attach it to the G3 gate evidence. If any unintended deviation is detected, transition the request to `qa_failed` and route to the fabric-engineer for investigation.

---

## 13. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
