# Documentation Standards

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All deliverable documentation across all tiers

---

## 1. Purpose

This policy defines documentation requirements proportional to request complexity. It ensures that every delivery includes appropriate documentation without over-documenting simple changes or under-documenting complex ones.

---

## 2. Proportional Documentation Matrix

### 2.1 Required Documents by Tier

| Document | Tier 1 (Simple) | Tier 2 (Moderate) | Tier 3 (Complex) |
|----------|:---------------:|:------------------:|:----------------:|
| Request summary | Mandatory | Mandatory | Mandatory |
| Change log | Mandatory | Mandatory | Mandatory |
| Solution Design Document (SDD) | Not required | Mandatory | Mandatory |
| Data dictionary | Not required | Mandatory | Mandatory |
| Runbook | Not required | Mandatory | Mandatory |
| Architecture Decision Record (ADR) | Not required | Not required | Mandatory |
| Handoff package | Not required | Not required | Mandatory |
| ERD / data model diagram | Not required | Conditional | Mandatory |
| Data flow diagram | Not required | Conditional | Mandatory |
| Pipeline diagram | Not required | Conditional | Mandatory |
| State diagram | Not required | Not required | Conditional |
| Deployment diagram | Not required | Not required | Conditional |

**Conditional:** Required when the workload type involves the relevant artifact (e.g., ERD is required for Tier 2 if the request involves data modeling).

---

## 3. Document Specifications

### 3.1 Request Summary

A concise record of what was requested and what was delivered.

| Section | Content |
|---------|---------|
| Request ID | Unique request identifier |
| Customer/Project | Customer and project identifiers |
| Tier and workload type | Classification per intake |
| Scope statement | What was requested |
| Delivery summary | What was delivered |
| Artifacts list | All artifacts created or modified with versions |
| Assumptions | Summary of assumptions made (reference assumption register) |
| Known limitations | Any known constraints or limitations of the delivered solution |

### 3.2 Change Log

A chronological record of all changes made during the request.

| Field | Description |
|-------|-------------|
| Date | Date of change |
| Artifact | Artifact affected |
| Change type | Created, modified, deleted, configured |
| Description | What changed and why |
| Version | Artifact version after change |

### 3.3 Solution Design Document (SDD)

| Section | Content |
|---------|---------|
| Overview | Solution summary and objectives |
| Architecture | High-level architecture with component descriptions |
| Data model | Logical and physical data model |
| Processing logic | ETL/ELT logic, transformations, business rules |
| Security | Access control, RLS, data masking |
| Performance | Expected volumes, optimization strategies |
| Dependencies | Upstream and downstream dependencies |
| Naming compliance | Confirmation of naming standard adherence |

### 3.4 Data Dictionary

| Field | Description |
|-------|-------------|
| Table name | Full qualified table name per naming standards |
| Column name | Column name per naming standards |
| Data type | Spark/SQL data type |
| Nullable | Yes/No |
| Description | Business meaning of the column |
| Source | Source system and field mapping |
| Transformation | Any transformation applied |
| Example values | Representative sample values |

### 3.5 Runbook

| Section | Content |
|---------|---------|
| Overview | What the solution does and when it runs |
| Prerequisites | Required permissions, connections, dependencies |
| Normal operation | How to monitor and verify normal execution |
| Troubleshooting | Common issues and resolution steps |
| Manual intervention | Steps for manual recovery if automated processes fail |
| Contact | Escalation contacts |

### 3.6 Architecture Decision Record (ADR)

| Section | Content |
|---------|---------|
| Title | Short descriptive title |
| Status | Proposed, accepted, deprecated, superseded |
| Context | What situation prompted the decision |
| Decision | What was decided and why |
| Alternatives considered | Other options evaluated with trade-offs |
| Consequences | Positive and negative outcomes of the decision |
| Related decisions | Links to related ADRs |

### 3.7 Handoff Package

| Component | Content |
|-----------|---------|
| Executive summary | Business-level summary of what was delivered |
| Technical summary | Technical overview for the support team |
| Artifact inventory | Complete list of all artifacts with locations |
| Access requirements | Permissions needed to operate and maintain |
| Monitoring guide | What to monitor and alerting thresholds |
| Rollback procedures | How to roll back if issues arise post-delivery |
| Open items | Any deferred items or known issues |
| Training notes | Guidance for end users or administrators |

---

## 4. Diagram Type Selection Guide

| Diagram Type | When to Use | Tool/Format |
|-------------|------------|-------------|
| ERD (Entity Relationship) | Any request involving data modeling, table creation, or relationship changes | Mermaid erDiagram |
| Data flow diagram | Any request involving data movement between systems or layers | Mermaid flowchart |
| Pipeline diagram | Any request creating or modifying Fabric pipelines | Mermaid flowchart |
| State diagram | Requests involving complex workflow or status tracking | Mermaid stateDiagram-v2 |
| Deployment diagram | Tier 3 requests involving multi-workspace or multi-environment deployment | Mermaid flowchart with subgraphs |

### 4.1 Diagram Quality Requirements

- All diagrams must render correctly in standard Mermaid viewers.
- All labels must use full artifact names per `/policies/naming-standards.md`.
- Diagrams must reflect the current state of the solution (not aspirational or draft).
- Diagrams must be updated when the underlying artifacts change.

---

## 5. Template References

All documents must use templates from the `/templates/docs/` directory:

| Template | Path |
|----------|------|
| Request summary | `/templates/docs/request-summary.md` |
| Change log | `/templates/docs/change-log.md` |
| SDD | `/templates/docs/sdd.md` |
| Data dictionary | `/templates/docs/data-dictionary.md` |
| Runbook | `/templates/docs/runbook.md` |
| ADR | `/templates/docs/adr.md` |
| Handoff package | `/templates/docs/handoff-package.md` |

If a template does not exist, the agent must create it following the specifications in this policy before using it.

---

## 6. Document Lifecycle

Every document follows this lifecycle:

| Status | Description | Transition |
|--------|-------------|------------|
| `draft` | Initial creation; content may be incomplete | Author creates |
| `review` | Submitted for review at quality gate G4 | Agent submits for review |
| `approved` | Reviewed and accepted | G4 passes |
| `superseded` | Replaced by a newer version | New version approved |

### 6.1 Lifecycle Rules

- Documents in `draft` status may be freely edited.
- Documents in `review` status may only be edited to address review feedback.
- Documents in `approved` status require a new version to modify (previous version becomes `superseded`).
- `superseded` documents are retained for reference but clearly marked.

---

## 7. Naming and Versioning

### 7.1 Document File Naming

Pattern: `{document_type}_{request_id}_v{version}.md`

Examples:
- `sdd_REQ-042_v1.0.md`
- `data-dictionary_REQ-042_v1.0.md`
- `runbook_REQ-042_v1.0.md`

### 7.2 Version Numbering

- Major version: incremented when document scope or structure changes significantly.
- Minor version: incremented for content updates within the existing structure.
- Format: `v{major}.{minor}` (e.g., v1.0, v1.1, v2.0).

### 7.3 Storage Location

All request documentation is stored in: `/customers/{customer_id}/{project_id}/docs/`

---

## 8. Quality Gate Integration

| Gate | Documentation Role |
|------|-------------------|
| G0 | Request summary created (draft) |
| G1 | SDD created (draft) for Tier 2+; ADR created (draft) for Tier 3 |
| G2 | No documentation gate |
| G3 | Data dictionary updated with validation results |
| G4 | All documents reviewed; must achieve `approved` status |
| G5 | Handoff package assembled for Tier 3; all documents finalized |

---

## 9. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/quality-gates.md` | G4 documentation review criteria |
| `/policies/definition-of-done.md` | Documentation requirements per workload type |
| `/policies/naming-standards.md` | Artifact names in documentation must match naming standards |
| `/policies/release-and-rollback.md` | Rollback procedures documented in runbooks and handoff packages |
| `/policies/asset-management.md` | Document versioning aligned with asset versioning |

---

## 10. v3.3 Cross-Reference Updates

This section is reserved for cross-reference notes added by v3.3.x extension packs.

---

## 11. v3.3 Extension: Exit-Readiness Cross-Reference

### 11.1 Exit-Ready Documentation

All documentation produced during delivery must be structured for customer portability per `/policies/customer-portability-exit.md`. This means:

1. All documentation must be self-describing — a reader without access to the AI Fabric Dev Team system must be able to understand the solution from the documentation alone.
2. The handoff package (Tier 3) or request summary (Tier 1–2) must reference all related artifacts by name, type, version, and location.
3. Runbooks must include instructions that can be executed by the customer's own team without AI Fabric Dev Team involvement.
4. Data dictionaries must include full lineage from source to target.

### 11.2 Exit Pack Documentation

When a customer exit is initiated per `/workflows/customer-exit.md`, the following additional documentation is produced:

| Document | Template | Purpose |
|----------|----------|---------|
| Exit Pack Manifest | `/templates/docs/exit_pack_manifest_template.md` | Complete inventory of all deliverables with locations and checksums |
| Rehydration Test Evidence | `/templates/docs/rehydration_test_evidence_template.md` | Evidence that the environment can be rebuilt from exit pack |

---

## 12. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.1.0 | 2026-03-25 | v3.3.1 extension: exit-readiness and exit pack documentation cross-references |
| 1.0.0 | 2026-03-24 | Initial release |
