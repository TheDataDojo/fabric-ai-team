# Workflow: Environment Promotion

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team

---

## 1. Purpose

This workflow governs the artifact promotion process across environments (dev to test to prod). It ensures that all quality gates are passed, approvals are obtained, environment-specific configurations are applied, deployments are validated, and full promotion traceability is maintained.

---

## 2. Scope

Covers the artifact promotion process for all promotable Fabric assets including lakehouses, tables, notebooks, pipelines, and semantic models. Applies to both standard promotion paths (dev to test, test to prod) and enforces the prohibition on direct dev to prod promotion.

---

## 3. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Quality gates | All applicable quality gates have passed for the source environment |
| Release manifest | Release manifest has been assembled per `/workflows/release-deployment.md` |
| Customer context | Customer context file exists with workspace mappings for source and target environments |
| Source environment | Artifacts are deployed and validated in the source environment |

---

## 4. Promotion Paths

| Path | Gate Requirement | Approval Requirement |
|------|-----------------|---------------------|
| **Dev to Test** | G2 (code review) passed | Auto-progress unless risk trigger fires; notification sent to operator |
| **Test to Prod** | G5 (delivery readiness) passed | Explicit human approval always required per `/policies/approval-matrix.md` |
| **Dev to Prod** | Prohibited | Direct promotion from dev to prod is never permitted; artifacts must pass through test |

### Risk Triggers Requiring Approval on Dev to Test

- Schema-breaking change to existing tables
- Security-scoped change (permissions, access controls)
- Data deletion or destructive operation
- Cross-customer impact potential

---

## 5. Step Table

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 1 | `release-packager` | **Promotion readiness check** — Verify all required quality gates have passed for the source environment. Confirm release manifest is complete and all artifacts are listed. Verify approval has been obtained per `/policies/approval-matrix.md` for the target promotion path. Check for risk triggers that require additional approval. | G5 |
| 2 | `release-packager` | **Artifact packaging** — Package all artifacts listed in the release manifest. Compute checksums for each packaged artifact. Verify checksums match the release manifest entries. Confirm artifact versions match the manifest versions. | G2 |
| 3 | `orchestrator` | **Environment-specific configuration** — Substitute environment-specific values for the target environment: connection strings, workspace references, lakehouse references, and capacity settings. Apply target environment naming patterns per `/policies/naming-standards.md`. Validate all substitutions are complete with no unresolved placeholders. | -- |
| 4 | `data-validator` | **Pre-deployment validation** — Run dry-run validation in the target environment per `/policies/secure-execution-modes.md`. Verify target environment has sufficient capacity and permissions. Confirm no naming conflicts with existing items in the target workspace. Validate dependency order is correct. | G3 |
| 5 | `pipeline-builder` / `notebook-builder` | **Deployment execution** — Deploy artifacts in dependency order: lakehouses first, then tables, then notebooks, then pipelines, then semantic models. Record deployment timestamp, deployer identity, and artifact versions for each item. Handle deployment failures with rollback per `/policies/release-and-rollback.md`. | -- |
| 6 | `data-validator` | **Post-deployment verification** — Validate each deployed artifact exists in the target workspace. Verify deployed artifact versions match the release manifest. Run smoke tests to confirm basic functionality of deployed items. Confirm all connections and references resolve correctly in the target environment. | G3 |
| 7 | `data-validator` | **Data contract validation** — Verify that all data contracts are met in the target environment per `/policies/data-contracts-and-drift.md`. Check schema compatibility between source and target environments. Validate row counts and data freshness thresholds where applicable. | G3 |
| 8 | `data-validator` | **Regression testing** — Run regression tests against target environment baselines per `/policies/regression-benchmark-harness.md`. Compare output data against known-good baselines from the source environment. Flag any deviations exceeding acceptable thresholds. | G3 |
| 9 | `orchestrator` | **Promotion traceability** — Record promotion metadata per `/policies/release-and-rollback.md` Section 10: source environment identifier, source release manifest reference, artifact checksums, approver identity, promotion timestamp, and target environment identifier. Store traceability record in the Control Metadata Lakehouse. | -- |
| 10 | `orchestrator` | **Notification** — Notify operator of successful promotion with summary: artifacts promoted, source and target environments, and any warnings. Notify customer stakeholders if configured in customer context. Update release manifest status to reflect completed promotion. | -- |

---

## 6. State Progression

```
received -> triaged -> planned -> awaiting_approval -> executing -> ready_for_delivery -> delivered -> closed
```

1. **received -> triaged**: Promotion request validated; source environment gates verified.
2. **triaged -> planned**: Promotion plan prepared with artifact list, target environment, and configuration substitutions.
3. **planned -> awaiting_approval**: Approval requested per promotion path requirements.
4. **awaiting_approval -> executing**: Approval obtained; deployment begins (Steps 2-8).
5. **executing -> ready_for_delivery**: All deployment and validation steps complete; traceability recorded.
6. **ready_for_delivery -> delivered**: Stakeholders notified of successful promotion (Step 10).
7. **delivered -> closed**: Operator confirms promotion is complete and operational.

---

## 7. Deployment Order

Artifacts are deployed in strict dependency order to prevent reference failures:

| Order | Asset Type | Dependency |
|-------|-----------|-----------|
| 1 | Lakehouses | No dependencies; must exist before tables |
| 2 | Tables | Depend on lakehouses |
| 3 | Notebooks | Depend on lakehouses and tables |
| 4 | Pipelines | Depend on notebooks, lakehouses, and tables |
| 5 | Semantic Models | Depend on lakehouses, tables, and warehouses |

If a deployment step fails, all previously deployed items in the current promotion are rolled back per `/policies/release-and-rollback.md`.

---

## 8. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Quality gate not passed | `triaged` | `qa_failed` | Return to source environment for gate remediation |
| Approval denied | `awaiting_approval` | `planned` | Revise promotion plan based on approver feedback |
| Pre-deployment validation fails | `executing` | `qa_failed` | Resolve target environment issues; re-validate |
| Deployment failure | `executing` | `qa_failed` | Roll back deployed artifacts per `/policies/release-and-rollback.md`; diagnose and fix |
| Regression test failure | `executing` | `qa_failed` | Roll back promotion; investigate regression in source environment |
| Data contract violation | `executing` | `qa_failed` | Identify contract breach; remediate in source environment and re-promote |
| Checksum mismatch | `executing` | `qa_failed` | Re-package artifacts; verify source artifact integrity |

---

## 9. Integration Points

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition guards |
| `/policies/approval-matrix.md` | Promotion approval requirements by environment |
| `/policies/naming-standards.md` | Environment-specific naming pattern validation |
| `/policies/secure-execution-modes.md` | Dry-run validation mode for pre-deployment checks |
| `/policies/release-and-rollback.md` | Rollback procedures and promotion traceability requirements |
| `/policies/data-contracts-and-drift.md` | Data contract validation rules |
| `/policies/regression-benchmark-harness.md` | Regression test baselines and thresholds |
| `/policies/quality-gates.md` | Gate definitions (G2, G3, G5) |
| `/workflows/release-deployment.md` | Release manifest assembly workflow |
| `/skills/release-packager.md` | Artifact packaging and manifest management |
| `/skills/data-validator.md` | Validation, regression, and contract checks |
| `/skills/pipeline-builder.md` | Pipeline deployment |
| `/skills/notebook-builder.md` | Notebook deployment |

---

## 10. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-25 | Initial release |
