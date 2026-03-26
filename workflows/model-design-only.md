# Workflow: Model Design Only

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Workload Type:** `model-design-only`
**Typical Tier:** Tier 2
**Quality Gates:** G0, G1, G4, G5

---

## 1. Purpose

This workflow governs the design of a dimensional model or semantic model without proceeding to implementation. The deliverable is a validated model design with supporting documentation that can later be used as input to a `full-implementation`, `phase-implementation`, or `feature-addition` workflow. This workflow is appropriate when the operator wants to review and approve a design before committing to a build, or when design and implementation are handled by different teams.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Request type | Request for a dimensional model or semantic model design without implementation |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/` |
| Project context | Project context exists or will be created alongside the design |
| Source data | Source system information is available (connection details, sample data, or documentation) |
| Business requirements | Business domain context and analytical requirements are provided or discoverable |

---

## 3. Required Inputs

- Customer request specifying the design scope
- Source system details (tables, schemas, or documentation)
- Business domain context (entities, processes, KPIs)
- Analytical requirements (what questions the model should answer)
- Naming override preferences (if any)

---

## 4. Step Table

| Step | Capability | Activity | Quality Gate |
|------|-----------|----------|-------------|
| 1 | `request-analyst` | Classify request as `model-design-only`, assign Tier 2, identify design scope, generate routing manifest | G0 |
| 2 | `source-data-analyst` | Profile source data: inventory tables, infer schemas, assess data quality, identify keys and relationships | -- |
| 3 | `dimensional-modeler` | Design dimensional model: identify facts, dimensions, grain, relationships, SCD types, hierarchies, degenerate dimensions | -- |
| 4 | `documentation-engineer` | Create model documentation: SDD, data dictionary, entity-relationship diagrams, model rationale | -- |
| 5 | `dimensional-modeler` | Design review: validate model against source data, naming standards, business requirements, and best practices | G1 |
| 6 | `documentation-engineer` | Finalize documentation: incorporate review feedback, produce final design package | G4 |
| 7 | `orchestrator` | Assemble design delivery package | G5 |

---

## 5. State Progression

```
received -> triaged -> planned -> awaiting_approval -> executing -> ready_for_delivery -> [awaiting_approval] -> delivered -> closed
```

Typical state flow:

1. **received -> triaged**: G0 passes; request classified as `model-design-only`, Tier 2.
2. **triaged -> planned**: Source analysis completed; design approach defined.
3. **planned -> awaiting_approval**: G1 design review requires operator approval.
4. **awaiting_approval -> executing**: Operator approves the model design.
5. **executing**: Steps 4-6 execute. Documentation created and reviewed.
6. **executing -> ready_for_delivery**: G4 and G5 pass.
7. **ready_for_delivery -> delivered**: Tier 2 dev: auto. Tier 2 test (no risk): notify. Prod: always approval.
8. **delivered -> closed**: Operator accepts design package.

---

## 6. Approval Points

| Point | Gate | Environment Behavior |
|-------|------|---------------------|
| Design review | G1 | All environments: operator approval required (this is the primary gate for model-design-only) |
| Documentation review | G4 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Delivery readiness | G5 | Tier 2 dev: auto. Tier 2 test (no risk): notify. Prod: always approval |

Model design workflows skip G2 (no code) and G3 (no data to validate). The G1 design review is the most critical gate, as the model design is the primary deliverable.

---

## 7. Expected Outputs

| Output | Description |
|--------|-------------|
| Dimensional model design | Complete model specification: facts, dimensions, grain, relationships, SCD types |
| Entity-relationship diagram | Visual representation of the model relationships |
| SDD | Solution Design Document with model rationale and architecture decisions |
| Data dictionary | Column-level documentation for all modeled entities |
| Source-to-target mapping | Mapping from source system columns to model columns with transformation logic |
| Naming compliance report | Validation that all proposed names comply with `/policies/naming-standards.md` |
| ADR | Architecture Decision Records (conditional: Tier 3) |
| Handoff package | Design handoff package (conditional: Tier 3) |
| Change log | Versioned record of design decisions |

---

## 8. Definition of Done Reference

All mandatory DoD items for `model-design-only` per `/policies/definition-of-done.md` Section 3:

- G0 Request Intake passed (mandatory)
- G1 Design Review passed (mandatory)
- G4 Documentation Review passed (mandatory)
- G5 Delivery Readiness passed (mandatory)
- Naming standards compliant (mandatory)
- Request summary (mandatory)
- Change log (mandatory)
- SDD (mandatory)
- Data dictionary (mandatory)
- ADR (conditional: Tier 3)
- Handoff package (conditional: Tier 3)
- Approval obtained (conditional: when the design will proceed to implementation)

---

## 9. Model Design Standards

The dimensional model must address the following elements:

| Element | Requirement |
|---------|-------------|
| Fact identification | All measurable business events identified with explicit grain statements |
| Dimension identification | All descriptive context entities identified with SCD type assignment |
| Grain declaration | Each fact table has a single, unambiguous grain statement |
| Relationship mapping | All fact-to-dimension relationships defined with cardinality |
| Key strategy | Surrogate key strategy and natural key identification for all entities |
| Hierarchy definition | All analytical hierarchies identified within dimensions |
| SCD classification | Each dimension assigned an SCD type (Type 1, Type 2, or hybrid) with justification |
| Degenerate dimensions | Transaction identifiers and codes that belong in fact tables identified |
| Naming compliance | All proposed entity and column names validated against `/policies/naming-standards.md` |
| Conformed dimensions | Shared dimensions identified and marked for reuse across fact tables |

---

## 10. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Insufficient source data | `received` | `waiting_for_context` | Request additional source documentation or data access |
| Unclear business requirements | `triaged` | `waiting_for_context` | Request clarification on analytical requirements |
| G1 design review denied | `awaiting_approval` | `planned` | Revise model based on operator feedback |
| Naming conflicts | `executing` | `executing` | Resolve naming conflicts with operator; update design |
| Source schema changes during design | `executing` | `waiting_for_context` | Re-profile source data; update design |

---

## 11. Transition to Implementation

When the model design is approved and the operator requests implementation:

1. The model-design-only request transitions to `closed`.
2. A new request is created using the appropriate implementation workflow (`full-implementation`, `phase-implementation`, or `feature-addition`).
3. The implementation request references the approved model design as input.
4. The implementation workflow may bypass parts of Steps 3-4 (source analysis and modeling) since the design is already approved.

---

## 12. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition rules |
| `/policies/quality-gates.md` | Gate criteria for G0, G1, G4, G5 |
| `/policies/approval-matrix.md` | Approval requirements |
| `/policies/definition-of-done.md` | DoD checklist for `model-design-only` |
| `/policies/naming-standards.md` | Naming conventions for model entities |
| `/policies/documentation-standards.md` | Documentation requirements |
| `/templates/docs/` | Document templates for SDD and data dictionary |
| `/templates/models/` | Model design templates |
| `/workflows/full-implementation.md` | Downstream workflow for full build from design |
| `/workflows/phase-implementation.md` | Downstream workflow for phased build from design |
| `/workflows/feature-addition.md` | Downstream workflow for adding to existing build |
| `/skills/orchestrator.md` | Workflow execution and coordination |
| `/skills/request-analyst.md` | Request classification |
| `/skills/source-data-analyst.md` | Source data profiling |
| `/skills/dimensional-modeler.md` | Model design |
| `/skills/documentation-engineer.md` | Design documentation |

---

## 13. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
