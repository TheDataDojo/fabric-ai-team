# Workflow: Phase Implementation

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Workload Type:** `phase-implementation`
**Typical Tier:** Tier 2-3
**Quality Gates:** G0, G1, G2, G3, G4, G5

---

## 1. Purpose

This workflow governs the implementation of a single phase within a larger project. A phase is a scoped subset of the full implementation, such as bronze layer only, silver and gold layers, or semantic model build. It applies when an existing project has already completed prior phases or when delivery is intentionally staged.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Request type | Existing project with a specific phase requested (e.g., "build bronze layer", "create silver+gold") |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/` |
| Project context | Project context exists with prior phase artifacts documented |
| Workspace access | Target Fabric workspace is accessible at Delivery permission tier |
| Prior phases | Any prerequisite phases are completed (e.g., bronze must exist before silver) |

---

## 3. Required Inputs

- Customer request specifying the target phase(s)
- Target workspace identifier
- Source data or upstream layer artifacts (depending on phase)
- Existing project documentation (SDD, data dictionary from prior phases)
- Scope boundaries: which entities and layers are in scope

---

## 4. Step Table

| Step | Capability | Activity | Quality Gate |
|------|-----------|----------|-------------|
| 1 | `request-analyst` | Classify request, determine phase scope, assign tier, generate routing manifest | G0 |
| 2 | `environment-scout` | Discover workspace topology, verify prior-phase artifacts exist, validate permissions | -- |
| 3 | `source-data-analyst` | Profile source data scoped to this phase; validate upstream dependencies | -- |
| 4 | `dimensional-modeler` | Design or validate model for the target phase (if phase involves modeling) | G1 |
| 5 | `fabric-engineer` | Build target layer artifact(s): lakehouse, tables, notebooks for the scoped phase | G2, G3 |
| 6 | `documentation-engineer` | Update SDD, data dictionary, runbook, change log for the new phase | G4 |
| 7 | `quality-assurance-analyst` | Validate phase outputs: row counts, schema, nulls, business rules, referential integrity | G3 |
| 8 | `orchestrator` | Assemble release manifest, rollback plan, delivery package | G5 |

---

## 5. State Progression

```
received -> triaged -> planned -> [awaiting_approval] -> executing -> ready_for_delivery -> [awaiting_approval] -> delivered -> closed
```

Typical state flow:

1. **received -> triaged**: G0 passes; request classified as `phase-implementation`.
2. **triaged -> planned**: Scoped execution plan created; model validated against prior phases.
3. **planned -> awaiting_approval**: G1 design review requires operator approval.
4. **awaiting_approval -> executing**: Operator approves design.
5. **executing**: Steps 5-7 execute. Dev auto-progresses; test/prod may pause on risk triggers.
6. **executing -> ready_for_delivery**: G4 and G5 pass.
7. **ready_for_delivery -> delivered**: Tier 2: auto-approved in dev, notification in test. Tier 3: always approval.
8. **delivered -> closed**: Handoff confirmed.

---

## 6. Approval Points

| Point | Gate | Environment Behavior |
|-------|------|---------------------|
| Design review | G1 | All environments: operator approval required |
| Code review | G2 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Data validation failure | G3 | Failure transitions to `qa_failed`; agent remediates |
| Documentation review | G4 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Delivery readiness | G5 | Tier 3: always approval. Tier 2 dev: auto. Tier 2 test (no risk): notify. Prod: always approval |

---

## 7. Expected Outputs

| Output | Description |
|--------|-------------|
| Phase lakehouse | Lakehouse for the target layer (bronze, silver, or gold) |
| Phase notebooks | Notebooks for the target layer's data processing |
| Updated SDD | Solution Design Document updated with new phase details |
| Updated data dictionary | Column-level documentation for the new phase |
| Updated runbook | Operational guide updated with new phase procedures |
| Change log | Versioned record of phase changes |
| ADR | Architecture Decision Records (conditional: Tier 3) |
| Handoff package | Delivery package (conditional: Tier 3) |
| Release manifest | Artifact inventory with checksums and rollback classes |
| Rollback plan | Per-artifact rollback procedures |

---

## 8. Definition of Done Reference

All mandatory DoD items for `phase-implementation` must be satisfied per `/policies/definition-of-done.md` Section 3. Key mandatory items:

- Code committed to version control
- Naming standards compliant
- Idempotent execution verified
- All data validations passed (row counts, schema, nulls, business rules, referential integrity)
- All quality gates passed (G0-G5)
- All documentation updated (SDD, data dictionary, runbook, change log)
- Release manifest and rollback plan created
- Post-deployment verification completed

---

## 9. Phase Scoping Rules

| Phase | Upstream Dependency | Typical Artifacts |
|-------|-------------------|-------------------|
| Bronze only | Source data available | Bronze lakehouse, ingestion notebooks |
| Silver only | Bronze layer complete | Silver lakehouse, cleansing notebooks |
| Gold only | Silver layer complete | Gold lakehouse, star schema notebooks |
| Silver + Gold | Bronze layer complete | Silver and gold lakehouses, transformation notebooks |
| Semantic model only | Gold layer complete | Semantic model with measures and relationships |
| Bronze + Silver | Source data available | Bronze and silver lakehouses, ingestion and cleansing notebooks |

---

## 10. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Missing upstream artifacts | `triaged` | `waiting_for_context` | Request clarification on prerequisite phase status |
| G1 design denied | `awaiting_approval` | `planned` | Revise scoped design based on feedback |
| G3 validation fails | `executing` | `qa_failed` | Agent diagnoses and remediates |
| 3x G3 failures | `qa_failed` | `blocked` | Escalate to operator |
| Prior phase incompatible | `executing` | `blocked` | Log incompatibility, notify operator |

---

## 11. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition rules |
| `/policies/quality-gates.md` | Gate criteria and evidence format |
| `/policies/approval-matrix.md` | Approval requirements by environment and tier |
| `/policies/definition-of-done.md` | DoD checklist for `phase-implementation` |
| `/policies/naming-standards.md` | Naming conventions for all artifacts |
| `/policies/release-and-rollback.md` | Release manifest and rollback procedures |
| `/workflows/full-implementation.md` | Parent workflow for full end-to-end builds |
| `/skills/orchestrator.md` | Workflow execution and coordination |
| `/skills/request-analyst.md` | Request classification and routing |
| `/skills/environment-scout.md` | Workspace discovery and validation |
| `/skills/source-data-analyst.md` | Source data profiling |
| `/skills/dimensional-modeler.md` | Dimensional model design |
| `/skills/fabric-engineer.md` | Artifact build and deployment |
| `/skills/documentation-engineer.md` | Documentation generation |
| `/skills/quality-assurance-analyst.md` | Quality validation |

---

## 12. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
