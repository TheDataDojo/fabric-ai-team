# Workflow: Documentation Only

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Workload Type:** `documentation-only`
**Typical Tier:** Tier 1
**Quality Gates:** G0, G4, G5

---

## 1. Purpose

This workflow governs the creation or update of documentation without any code or artifact changes. It applies when documentation needs to be written, revised, or reorganized independently of a code delivery. Examples include creating an SDD for an existing undocumented solution, updating a data dictionary after a prior delivery, writing ADRs retroactively, or producing handoff documentation.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Request type | Documentation creation or update with no code changes required |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/` |
| Project context | Project context exists (artifacts may or may not exist depending on the documentation type) |
| Subject matter | The subject of the documentation is sufficiently understood or discoverable |
| Workspace access | Target Fabric workspace is accessible at Delivery permission tier (for content gathering) |

---

## 3. Required Inputs

- Customer request specifying which documentation is needed
- Document type (SDD, data dictionary, runbook, ADR, change log, handoff package)
- Target audience (technical team, business stakeholders, operations team)
- Source of truth for content (existing artifacts, prior documentation, operator knowledge)

---

## 4. Step Table

| Step | Capability | Activity | Quality Gate |
|------|-----------|----------|-------------|
| 1 | `request-analyst` | Classify request as `documentation-only`, assign Tier 1, identify document scope, generate routing manifest | G0 |
| 2 | `environment-scout` | Discover workspace topology, inventory existing artifacts and documentation for content gathering | -- |
| 3 | `documentation-engineer` | Content gathering: inspect existing artifacts, extract metadata, review prior documentation, compile source material | -- |
| 4 | `documentation-engineer` | Document creation: draft documents using appropriate templates from `/templates/docs/`, following `/policies/documentation-standards.md` | -- |
| 5 | `documentation-engineer` | Review: validate document completeness, accuracy against artifacts, template compliance, and version alignment | G4 |
| 6 | `orchestrator` | Assemble delivery package with finalized documentation | G5 |

---

## 5. State Progression

```
received -> triaged -> planned -> executing -> ready_for_delivery -> delivered -> closed
```

Typical state flow:

1. **received -> triaged**: G0 passes; request classified as `documentation-only`, Tier 1.
2. **triaged -> planned**: Documentation plan created (which documents, which templates, content sources).
3. **planned -> executing**: No G1 required for documentation-only. Auto-progresses.
4. **executing**: Steps 3-5 execute. Content gathered, documents drafted, G4 documentation review.
5. **executing -> ready_for_delivery**: G4 and G5 pass.
6. **ready_for_delivery -> delivered**: Tier 1 dev: auto. Test (no risk): notify. Prod: always approval.
7. **delivered -> closed**: Operator confirms documentation is acceptable.

---

## 6. Approval Points

| Point | Gate | Environment Behavior |
|-------|------|---------------------|
| Documentation review | G4 | Dev: auto-progress. Test: notify (approval on risk trigger). Prod: always approval |
| Delivery readiness | G5 | Tier 1 dev: auto. Test (no risk): notify. Prod: always approval. Tier 2+: approval required per `/policies/approval-matrix.md` |

Documentation-only workflows skip G1 (no design), G2 (no code), and G3 (no data). The quality focus is on documentation accuracy and completeness at G4.

---

## 7. Expected Outputs

| Output | Description |
|--------|-------------|
| Requested documents | Documents per the request scope, using templates from `/templates/docs/` |
| Change log | Record of documentation changes or creation |
| Request summary | Summary of what was documented and why |

Possible document types produced:

| Document Type | Template Source | When Produced |
|---------------|---------------|---------------|
| SDD | `/templates/docs/` | When solution architecture documentation is requested |
| Data dictionary | `/templates/docs/` | When column-level documentation is requested |
| Runbook | `/templates/docs/` | When operational documentation is requested |
| ADR | `/templates/docs/` | When architecture decision documentation is requested |
| Change log | `/templates/docs/` | Always produced as part of any documentation delivery |
| Handoff package | `/templates/docs/` | When delivery handoff documentation is requested |

---

## 8. Definition of Done Reference

All mandatory DoD items for `documentation-only` per `/policies/definition-of-done.md` Section 3:

- G0 Request Intake passed (mandatory)
- G4 Documentation Review passed (mandatory)
- G5 Delivery Readiness passed (mandatory)
- Request summary (mandatory)
- Change log (mandatory)
- Approval obtained (conditional: required for Tier 2+ documentation changes)

---

## 9. Quality Criteria for Documentation

| Criterion | Validation |
|-----------|-----------|
| Completeness | All sections of the template are filled; no placeholder text remains |
| Accuracy | Documentation matches the current state of implemented artifacts |
| Template compliance | Documents follow standard templates from `/templates/docs/` |
| Naming compliance | All references to artifacts use correct names per `/policies/naming-standards.md` |
| Version alignment | Document version matches the artifact version it describes |
| Diagram accuracy | All diagrams render correctly and reflect current state (if applicable) |
| Audience appropriateness | Content is written for the specified target audience |

---

## 10. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Unclear documentation scope | `received` | `waiting_for_context` | Request clarification on which documents are needed |
| Artifacts not accessible | `executing` | `waiting_for_context` | Request workspace access or artifact details from operator |
| G4 review fails | `executing` | `executing` | Agent fixes documentation issues, re-submits to G4 |
| 3x G4 failures | `executing` | `blocked` | Escalate to operator |
| Content conflict | `executing` | `waiting_for_context` | Request operator clarification on conflicting information |

---

## 11. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition rules |
| `/policies/quality-gates.md` | Gate criteria for G0, G4, G5 |
| `/policies/approval-matrix.md` | Approval requirements |
| `/policies/definition-of-done.md` | DoD checklist for `documentation-only` |
| `/policies/documentation-standards.md` | Documentation requirements and standards by tier |
| `/policies/naming-standards.md` | Naming conventions referenced in documentation |
| `/templates/docs/` | Document templates |
| `/skills/orchestrator.md` | Workflow execution and coordination |
| `/skills/request-analyst.md` | Request classification |
| `/skills/environment-scout.md` | Workspace discovery for content gathering |
| `/skills/documentation-engineer.md` | Document creation and review |

---

## 12. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
