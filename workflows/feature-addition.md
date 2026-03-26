# Workflow: Feature Addition

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Workload Type:** `feature-addition`
**Typical Tier:** Tier 2
**Quality Gates:** G0, G1, G2, G3, G4, G5

---

## 1. Purpose

This workflow governs adding new entities, facts, dimensions, or measures to an existing working implementation. Unlike `enhancement` (which improves existing artifacts), feature addition introduces net-new artifacts that extend the scope of the solution. The existing implementation must be functional before new features are layered on.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Request type | Request to add new entities, facts, dimensions, or measures to an existing project |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/` |
| Project context | Project context exists with a working implementation |
| Existing artifacts | At least one working layer (bronze, silver, gold, or semantic model) is deployed |
| Workspace access | Target Fabric workspace is accessible at Delivery permission tier |

---

## 3. Required Inputs

- Customer request describing the new feature(s) to add
- Target workspace identifier
- Source data for the new entities (connection details or sample data)
- Existing project documentation for integration context
- Business requirements for the new feature(s)

---

## 4. Step Table

| Step | Capability | Activity | Quality Gate | Metadata Writes |
|------|-----------|----------|-------------|-----------------|
| 1 | `request-analyst` | Classify request as `feature-addition`, assign tier, identify scope of new entities, generate routing manifest | G0 | `journal_` (request log), impact classification |
| 2 | `environment-scout` | Discover workspace topology, inventory existing artifacts, validate permissions and capacity | -- | `env_` (environment snapshot update) |
| 3 | `source-data-analyst` | Profile source data for new entities only; assess data quality, identify keys, map relationships to existing model | -- | `src_` (source catalog entries), `rule_dq_` (profiling stats) |
| 3a | `orchestrator` | Define data contracts for new entity interfaces | -- | `tgt_` (contract records) |
| 4 | `dimensional-modeler` | Augment existing dimensional model: design new facts/dimensions, define relationships to existing entities, assign SCD types (bigint SK per policy) | G1 | `tgt_` (target catalog), `ai_` (decisions), `lineage_` (new edges) |
| 5 | `fabric-engineer` | Build new bronze artifacts: tables and ingestion notebooks for new source entities | G2, G3 | `artifact_`, `journal_`, `map_` |
| 5a | `fabric-engineer` | Execute contract validation for new bronze entities | -- | `journal_` (contract validation results) |
| 6 | `fabric-engineer` | Build new silver artifacts: cleansing and conforming notebooks for new entities | G2, G3 | `artifact_`, `journal_`, `rule_transform_` |
| 7 | `fabric-engineer` | Build new gold artifacts: star schema tables and transformation notebooks for new facts/dimensions | G2, G3 | `artifact_`, `journal_`, `lineage_` |
| 8 | `semantic-model-builder` | Extend semantic model: add new tables, relationships, hierarchies, measures, and DAX calculations | G2 | `artifact_`, `lineage_` |
| 9 | `fabric-engineer` | Integration: verify new artifacts integrate with existing pipelines and downstream consumers | -- | `lineage_` (verify completeness) |
| 10 | `documentation-engineer` | Update SDD, data dictionary, runbook, change log with new entity documentation | G4 | `artifact_` |
| 11 | `quality-assurance-analyst` | Validate new artifacts and integration: row counts, schema, nulls, business rules, referential integrity across old and new | G3 | `rule_dq_`, `journal_` |
| 12 | `orchestrator` | Assemble release manifest, rollback plan, delivery package. Verify metadata completeness. | G5 | `approval_`, `artifact_` |

---

## 5. State Progression

```
received -> triaged -> planned -> [awaiting_approval] -> executing -> ready_for_delivery -> [awaiting_approval] -> delivered -> closed
```

Typical state flow:

1. **received -> triaged**: G0 passes; request classified as `feature-addition`.
2. **triaged -> planned**: Augmented model design created; integration points identified.
3. **planned -> awaiting_approval**: G1 design review requires operator approval.
4. **awaiting_approval -> executing**: Operator approves augmented design.
5. **executing**: Steps 5-11 execute. Dev auto-progresses; test/prod may pause on risk triggers.
6. **executing -> ready_for_delivery**: G4 and G5 pass.
7. **ready_for_delivery -> delivered**: Tier 2 dev: auto. Tier 2 test (no risk): notify. Prod: always approval.
8. **delivered -> closed**: Handoff confirmed.

---

## 6. Approval Points

| Point | Gate | Environment Behavior |
|-------|------|---------------------|
| Design review | G1 | All environments: operator approval required |
| Code review | G2 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Data validation failure | G3 | Failure transitions to `qa_failed`; agent remediates |
| Documentation review | G4 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Delivery readiness | G5 | Tier 2 dev: auto. Tier 2 test (no risk): notify. Prod: always approval |

---

## 7. Expected Outputs

| Output | Description |
|--------|-------------|
| New bronze tables | Bronze layer tables for new source entities |
| New silver tables | Cleansed, conformed tables for new entities |
| New gold tables | Star schema fact and dimension tables for new entities |
| New notebooks | Ingestion and transformation notebooks for new entities |
| Extended semantic model | Semantic model updated with new tables, relationships, and measures |
| Updated SDD | Solution Design Document updated with new entity details |
| Updated data dictionary | Column-level documentation for new entities |
| Updated runbook | Operational guide updated with new refresh and monitoring procedures |
| Change log | Versioned record of feature additions |
| Release manifest | Artifact inventory with checksums and rollback classes |
| Rollback plan | Per-artifact rollback procedures |

---

## 8. Definition of Done Reference

All mandatory DoD items for `feature-addition` must be satisfied per `/policies/definition-of-done.md` Section 3. Key mandatory items:

- Code committed to version control
- Naming standards compliant
- Idempotent execution verified
- All data validations passed (row counts, schema, nulls)
- Business rule validation (conditional: when new business logic introduced)
- Referential integrity check (conditional: when new relationships introduced)
- All quality gates passed (G0-G5)
- Documentation updated (SDD conditional, data dictionary conditional, runbook conditional, change log mandatory)
- Release manifest and rollback plan created
- Post-deployment verification completed

---

## 9. Integration Considerations

| Consideration | Description |
|---------------|-------------|
| Existing pipeline impact | Verify new artifacts do not break existing refresh schedules or pipeline dependencies |
| Semantic model compatibility | Confirm new tables and relationships do not conflict with existing model structure |
| Naming consistency | New artifacts must follow the same naming conventions as existing artifacts in the project |
| Incremental refresh | New bronze tables must support incremental refresh if existing tables use this pattern |
| Consumer notification | Downstream report or dashboard consumers should be notified of new available data |

---

## 10. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Source data unavailable | `triaged` | `waiting_for_context` | Request source data access from operator |
| G1 design denied | `awaiting_approval` | `planned` | Revise augmented model based on feedback |
| Integration conflict | `executing` | `blocked` | Log conflict details, notify operator |
| G3 validation fails | `executing` | `qa_failed` | Agent diagnoses and remediates |
| 3x G3 failures | `qa_failed` | `blocked` | Escalate to operator |
| Existing artifact regression | `executing` | `qa_failed` | Investigate regression, fix, re-validate |

---

## 11. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition rules |
| `/policies/quality-gates.md` | Gate criteria and evidence format |
| `/policies/approval-matrix.md` | Approval requirements by environment and tier |
| `/policies/definition-of-done.md` | DoD checklist for `feature-addition` |
| `/policies/naming-standards.md` | Naming conventions for all artifacts |
| `/policies/release-and-rollback.md` | Release manifest and rollback procedures |
| `/workflows/full-implementation.md` | Reference for full build patterns |
| `/workflows/enhancement.md` | Alternative if scope is modification rather than addition |
| `/skills/orchestrator.md` | Workflow execution and coordination |
| `/skills/request-analyst.md` | Request classification and routing |
| `/skills/environment-scout.md` | Workspace discovery and artifact inventory |
| `/skills/source-data-analyst.md` | Source data profiling |
| `/skills/dimensional-modeler.md` | Model augmentation |
| `/skills/fabric-engineer.md` | Artifact build and deployment |
| `/skills/semantic-model-builder.md` | Semantic model extension |
| `/skills/documentation-engineer.md` | Documentation updates |
| `/skills/quality-assurance-analyst.md` | Quality validation including integration testing |

---

## 12. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
