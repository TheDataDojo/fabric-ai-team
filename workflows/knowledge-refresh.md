# Workflow: Knowledge Refresh

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team

---

## 1. Purpose

This workflow governs the end-to-end knowledge refresh process across three cadences: urgent, standard, and strategic. It ensures that the AI Fabric Dev Team continuously incorporates new Fabric releases, documentation updates, community best practices, operator submissions, and learning loop outputs into shared templates, patterns, and policies in a controlled, validated manner.

---

## 2. Scope

Covers detection, assessment, validation, approval, promotion, and deprecation of knowledge candidates across all three cadences. Applies to all shared assets including templates, DAX patterns, pipeline definitions, policies, and skill instructions.

---

## 3. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Trigger source | Detection of a new Fabric release, documentation update, community best practice, operator submission, or learning loop output from `/workflows/post-delivery-review.md` |
| Candidate record | A knowledge refresh candidate can be recorded per `/schemas/knowledge-refresh-candidate.schema.yaml` |
| Shared asset scope | The candidate affects one or more shared assets (templates, patterns, policies, skills) |

---

## 4. Cadence Definitions

| Cadence | Trigger | Target Turnaround | Example |
|---------|---------|-------------------|---------|
| **Urgent** | Breaking change, security vulnerability, critical deprecation | 1 business day | Fabric API breaking change that affects active deliveries |
| **Standard** | New feature, improved pattern, documentation correction | 5 business days | New lakehouse optimization technique from Fabric release notes |
| **Strategic** | Architecture evolution, major version upgrade, process improvement | 15 business days | Adoption of a new medallion layer pattern across all customers |

---

## 5. Step Table

### Phase 1: Detection

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 1.1 | `orchestrator` | Monitor knowledge sources: Fabric release notes, Microsoft documentation, community forums, operator submissions, learning loop outputs from `/workflows/post-delivery-review.md` | -- |
| 1.2 | `request-analyst` | Classify candidate as `critical`, `standard`, `informational`, or `not_applicable` | G0 |
| 1.3 | `orchestrator` | Record candidate per `/schemas/knowledge-refresh-candidate.schema.yaml` with classification, source reference, and affected asset list | -- |
| 1.4 | `orchestrator` | Assign cadence (urgent, standard, strategic) based on classification and impact | -- |

### Phase 2: Assessment

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 2.1 | `request-analyst` | Evaluate relevance to current customer engagements and shared asset library | -- |
| 2.2 | `request-analyst` | Determine impact scope: number of affected templates, patterns, policies, and active customer projects | -- |
| 2.3 | `request-analyst` | Assess breaking potential: will this change invalidate existing deliveries or require rework | -- |
| 2.4 | `orchestrator` | Identify all affected assets by name and path; record in candidate record | G1 |

### Phase 3: Validation

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 3.1 | `notebook-builder` / `pipeline-builder` | Test the proposed change in an isolated environment; apply to a copy of affected templates or patterns | -- |
| 3.2 | `data-validator` | Run regression comparison against baseline outputs to confirm no unintended side effects | G3 |
| 3.3 | `orchestrator` | Verify no breaking changes to existing customer deliveries; document compatibility findings | G2 |
| 3.4 | `documentation-writer` | Prepare change summary with evidence of validation results | -- |

### Phase 4: Approval

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 4.1 | `orchestrator` | Present validated change to operator with: candidate record, impact assessment, validation evidence, and recommended action | -- |
| 4.2 | `operator` | Review and approve, reject, or request modifications | -- |
| 4.3 | `orchestrator` | Record approval decision and rationale in candidate record | -- |

### Phase 5: Promotion

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 5.1 | `orchestrator` | Update shared templates, patterns, and policies with the approved change | G2 |
| 5.2 | `orchestrator` | Update registry entries with new versions, effective dates, and change descriptions | -- |
| 5.3 | `orchestrator` | Notify affected customer projects of the change and any required actions | -- |
| 5.4 | `documentation-writer` | Update relevant documentation to reflect the promoted change | G4 |

### Phase 6: Deprecation

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 6.1 | `orchestrator` | Mark superseded knowledge as deprecated per `/policies/asset-management.md` | -- |
| 6.2 | `orchestrator` | Set deprecation date and removal target date on superseded assets | -- |
| 6.3 | `documentation-writer` | Update documentation to reference the replacement and note the deprecation | G4 |

---

## 6. State Progression

```
received -> triaged -> planned -> awaiting_approval -> executing -> delivered -> closed
```

1. **received -> triaged**: Candidate detected and classified (Phase 1).
2. **triaged -> planned**: Assessment complete, impact scope documented (Phase 2).
3. **planned -> awaiting_approval**: Validation passed, change presented to operator for approval (Phase 3 complete, Phase 4 begins).
4. **awaiting_approval -> executing**: Operator approves; promotion and deprecation begin (Phase 5 and 6).
5. **executing -> delivered**: All shared assets updated, notifications sent.
6. **delivered -> closed**: Operator confirms promotion is complete.

---

## 7. Exit Conditions

| Outcome | Description |
|---------|-------------|
| Promoted | Candidate validated, approved, and promoted into shared assets; superseded knowledge deprecated |
| Rejected | Candidate assessed and rejected by operator with documented reason; candidate record closed |
| Deferred | Candidate assessed but deferred to a future cadence cycle with documented reason |

---

## 8. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Candidate fails validation | `executing` | `qa_failed` | Document failure reason; revise candidate or reject |
| Operator rejects change | `awaiting_approval` | `cancelled` | Record rejection rationale; close candidate |
| Breaking change discovered post-promotion | `delivered` | `executing` | Initiate urgent cadence rollback; restore previous asset versions |
| Insufficient evidence for assessment | `triaged` | `waiting_for_context` | Request additional information from source or operator |

---

## 9. Integration Points

| Reference | Purpose |
|-----------|---------|
| `/policies/asset-management.md` | Deprecation rules and asset lifecycle management |
| `/policies/control-plane.md` | Canonical state machine and transition guards |
| `/policies/approval-matrix.md` | Approval requirements for shared asset changes |
| `/policies/change-management.md` | Versioning and rollback rules for promoted changes |
| `/workflows/post-delivery-review.md` | Source of learning loop pattern candidates |
| `/schemas/knowledge-refresh-candidate.schema.yaml` | Candidate record schema |
| `/skills/request-analyst.md` | Classification and impact assessment |
| `/skills/documentation-writer.md` | Change documentation |

---

## 10. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-25 | Initial release |
