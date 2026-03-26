# Workflow: Full Implementation

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Workload Type:** `full-implementation`
**Typical Tier:** Tier 3
**Quality Gates:** G0, G1, G2, G3, G4, G5

---

## 1. Purpose

This workflow governs end-to-end Fabric implementation projects from initial request through delivery. It covers the complete medallion architecture build (bronze, silver, gold), semantic model creation, and all supporting documentation. This is the most comprehensive workflow and applies to new customer engagements or greenfield projects.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Request type | New customer engagement or greenfield project with no existing implementation |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/` or will be created via `customer-onboarding` workflow |
| Project context | Project context exists or will be created via `project-setup` workflow |
| Workspace access | Target Fabric workspace is accessible at Delivery permission tier |
| Source data | At least one source system or dataset is identified |

---

## 3. Required Inputs

- Customer request (free-form or structured)
- Target workspace identifier
- Source system connection details or sample data
- Business requirements or domain context
- Naming override preferences (if any)

---

## 4. Step Table

| Step | Capability | Activity | Quality Gate | Metadata Writes |
|------|-----------|----------|-------------|-----------------|
| 1 | `request-analyst` | Classify request, assign Tier 3, generate routing manifest | G0 | `journal_` (request log), impact classification |
| 2 | `environment-scout` | Discover workspace topology, existing lakehouses, permissions, capacity | -- | `env_` (environment snapshot) |
| 3 | `source-data-analyst` | Profile all source tables, infer schemas, assess data quality, identify keys and relationships | -- | `src_` (source catalog), `rule_dq_` (profiling stats) |
| 3a | `orchestrator` | Define data contracts for all source-to-silver interfaces | -- | `tgt_` (contract records), `artifact_` (contract files) |
| 4 | `dimensional-modeler` | Design dimensional model: identify facts, dimensions, grain, relationships, SCD types | G1 | `tgt_` (target catalog), `ai_` (SCD strategy decisions), `lineage_` (dependency graph) |
| 5 | `fabric-engineer` | Build bronze layer: create lakehouse, define bronze tables, implement ingestion notebooks | G2, G3 | `artifact_` (notebook registry), `journal_` (execution logs), `map_` (bronze mappings) |
| 5a | `fabric-engineer` | Execute contract validation for all bronze entities | -- | `journal_` (contract validation results) |
| 6 | `fabric-engineer` | Build silver layer: create silver lakehouse, implement cleansing/conforming notebooks | G2, G3 | `artifact_` (notebook registry), `journal_` (execution logs), `rule_transform_` (transform rules) |
| 7 | `fabric-engineer` | Build gold layer: create gold lakehouse, implement star schema notebooks (bigint SK per policy) | G2, G3 | `artifact_` (notebook registry), `journal_` (execution logs), `lineage_` (gold edges) |
| 8 | `semantic-model-builder` | Build semantic model: tables, relationships, hierarchies, measures, DAX calculations | G2 | `artifact_` (model registry), `lineage_` (model-to-table edges) |
| 9 | `documentation-engineer` | Create SDD, data dictionary, runbook, change log, ADR (Tier 3), handoff package | G4 | `artifact_` (doc registry) |
| 10 | `quality-assurance-analyst` | Execute full validation suite: row counts, schema match, nulls, business rules, referential integrity | G3 | `rule_dq_` (validation results), `journal_` (run records) |
| 11 | `orchestrator` | Assemble release manifest, rollback plan, delivery package. Verify metadata completeness (Section 8.5 of control-metadata policy). | G5 | `approval_` (release evidence), `artifact_` (manifest) |

---

## 5. State Progression

```
received -> triaged -> planned -> [awaiting_approval] -> [OMG Stage -1 if enabled -> awaiting_approval (OMG)] -> executing -> ready_for_delivery -> [awaiting_approval] -> delivered -> closed
```

Typical state flow with decision points:

1. **received -> triaged**: G0 passes; request classified as `full-implementation`, Tier 3.
2. **triaged -> planned**: Execution plan and dimensional model design created.
3. **planned -> awaiting_approval**: G1 design review always requires operator approval.
4. **awaiting_approval -> executing**: Operator approves design.
4a. **[OMG Stage -1]**: If `onboarding_modeling_gate.enabled == true`, generate customer review package (mapping document, dimensional model, KPI catalog, star schema, approval package) and transition to `awaiting_approval` with reason `omg_review_pending`. Implementation blocked until OMG approval token exists. If OMG disabled (default), this step is skipped entirely. See `/workflows/onboarding-modeling-gate.md`.
5. **executing**: Steps 5-10 execute. Dev environment auto-progresses; test/prod may pause at `awaiting_approval` on risk triggers.
6. **executing -> ready_for_delivery**: G4 and G5 pass.
7. **ready_for_delivery -> awaiting_approval**: Tier 3 delivery always requires operator approval.
8. **awaiting_approval -> delivered**: Operator approves delivery.
9. **delivered -> closed**: Handoff confirmed.

---

## 6. Approval Points

| Point | Gate | Environment Behavior |
|-------|------|---------------------|
| Design review | G1 | All environments: operator approval required |
| Code review | G2 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Data validation failure | G3 | Failure transitions to `qa_failed`; agent remediates; after 3 failures -> `blocked` |
| Documentation review | G4 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Delivery readiness | G5 | Tier 3: always operator approval. Prod: always operator approval |

---

## 7. Expected Outputs

| Output | Description |
|--------|-------------|
| Bronze lakehouse | Lakehouse with raw ingestion tables following naming standards |
| Silver lakehouse | Lakehouse with cleansed, conformed tables |
| Gold lakehouse | Lakehouse with star schema fact and dimension tables |
| Ingestion notebooks | Notebooks for bronze layer data loading |
| Transformation notebooks | Notebooks for silver and gold layer processing |
| Semantic model | Power BI semantic model with tables, relationships, measures |
| SDD | Solution Design Document per `/templates/docs/` |
| Data dictionary | Column-level documentation for all layers |
| Runbook | Operational guide for refresh, monitoring, troubleshooting |
| Change log | Versioned record of all changes |
| ADR | Architecture Decision Records (Tier 3 mandatory) |
| Handoff package | Complete delivery package (Tier 3 mandatory) |
| Release manifest | Artifact inventory with checksums and rollback classes |
| Rollback plan | Per-artifact rollback procedures per `/policies/release-and-rollback.md` |

---

## 8. Definition of Done Reference

All mandatory DoD items for `full-implementation` must be satisfied per `/policies/definition-of-done.md` Section 3. Key mandatory items:

- Code committed to version control
- Naming standards compliant (`/policies/naming-standards.md`)
- Idempotent execution verified
- All data validations passed (row counts, schema, nulls, business rules, referential integrity)
- All quality gates passed (G0-G5)
- All documentation complete (SDD, data dictionary, runbook, change log)
- Release manifest and rollback plan created
- Post-deployment verification completed

---

## 9. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| G0 intake fails | `received` | `waiting_for_context` | Issue clarification request per `/policies/clarification-and-assumptions.md` |
| G1 design denied | `awaiting_approval` | `planned` | Revise design based on feedback |
| G3 validation fails | `executing` | `qa_failed` | Agent diagnoses and remediates; re-validates |
| 3x G3 failures | `qa_failed` | `blocked` | Escalate to operator |
| External dependency | `executing` | `blocked` | Log dependency, notify operator |
| Approval timeout | `awaiting_approval` | `blocked` | Escalate per `/policies/approval-matrix.md` |

---

## 10. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition rules |
| `/policies/quality-gates.md` | Gate criteria and evidence format |
| `/policies/approval-matrix.md` | Approval requirements by environment and tier |
| `/policies/definition-of-done.md` | DoD checklist for `full-implementation` |
| `/policies/naming-standards.md` | Naming conventions for all artifacts |
| `/policies/release-and-rollback.md` | Release manifest and rollback procedures |
| `/policies/documentation-standards.md` | Documentation requirements by tier |
| `/skills/orchestrator.md` | Workflow execution and coordination |
| `/skills/request-analyst.md` | Request classification and routing |
| `/skills/environment-scout.md` | Workspace discovery |
| `/skills/source-data-analyst.md` | Source data profiling |
| `/skills/dimensional-modeler.md` | Dimensional model design |
| `/skills/fabric-engineer.md` | Artifact build and deployment |
| `/skills/semantic-model-builder.md` | Semantic model creation |
| `/skills/documentation-engineer.md` | Documentation generation |
| `/skills/quality-assurance-analyst.md` | Quality validation |
| `/workflows/customer-onboarding.md` | Prerequisite if new customer |
| `/workflows/project-setup.md` | Prerequisite if new project |
| `/workflows/onboarding-modeling-gate.md` | Optional Stage -1 OMG workflow |
| `/policies/onboarding-modeling-gate.md` | OMG policy — configuration, artifacts, governance |

---

## 11. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.1.0 | 2026-03-26 | v3.3.3: Added optional Stage -1 Onboarding & Modeling Gate (OMG) |
| 1.0.0 | 2026-03-24 | Initial release |
