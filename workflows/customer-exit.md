# Workflow: Customer Exit

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team

---

## 1. Purpose

This workflow governs the full customer exit process from initiation through engagement closure. It ensures that all customer assets are packaged into a comprehensive exit pack, knowledge is transferred, the exit pack is validated through a rehydration test, and the engagement is formally closed with full customer isolation preserved throughout.

---

## 2. Scope

Covers the full customer exit process including in-flight work resolution, exit pack assembly across all seven package types (code, configuration, metadata, documentation, model, knowledge transfer, rebuild), rehydration testing, customer handoff, and engagement closure. Target delivery is 10 business days from exit initiation.

---

## 3. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Trigger | Customer requests exit, contract end date reached, or mutual agreement to close engagement |
| Customer context | Active customer context exists at `/customers/{customer_id}/context/customer-context.yaml` with status `active` |
| Operator authorization | Operator has authorized the exit process |

---

## 4. Step Table

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 1 | `request-analyst` | **Exit initiation** — Document exit request with reason and scope. Confirm exit scope (full exit or partial). Review exit-pack definition established during onboarding. Create exit tracking record. | G0 |
| 2 | `orchestrator` | **In-flight work resolution** — Inventory all active requests for this customer. Complete or cancel all in-flight work. Ensure every request reaches `closed` or `cancelled` state. Document disposition of each request. | -- |
| 3 | `notebook-builder` | **Code package assembly** — Export all notebooks with current versions. Export all pipeline definitions as JSON. Export all SQL scripts and stored procedures. Package into `/customers/{customer_id}/exit-pack/code/`. | G2 |
| 4 | `orchestrator` | **Configuration package assembly** — Export all pipeline parameters and scheduling configurations. Export connection configurations (without secrets). Export workspace settings and capacity configurations. Package into `/customers/{customer_id}/exit-pack/configuration/`. | G2 |
| 5 | `orchestrator` | **Metadata package assembly** — Export complete Control Metadata Lakehouse contents to portable format (CSV or Parquet). Include all domain tables (env_, src_, tgt_, map_, rule_, lineage_, artifact_). Package into `/customers/{customer_id}/exit-pack/metadata/`. | G3 |
| 6 | `documentation-writer` | **Documentation package assembly** — Compile all solution design documents. Compile all data dictionaries. Compile all runbooks and operational guides. Compile all architecture decision records. Compile all workbooks and analysis outputs. Package into `/customers/{customer_id}/exit-pack/documentation/`. | G4 |
| 7 | `semantic-modeler` | **Model package assembly** — Export all semantic model definitions. Export all DAX measures and calculation groups. Export relationship schemas and hierarchies. Package into `/customers/{customer_id}/exit-pack/models/`. | G2 |
| 8 | `documentation-writer` | **Knowledge transfer** — Produce training materials covering solution architecture and operations. Produce walkthrough guides for each major component. Schedule and conduct knowledge transfer sessions with customer team. Record knowledge transfer completion. | G4 |
| 9 | `documentation-writer` | **Rebuild package assembly** — Produce rehydration runbook with step-by-step environment rebuild instructions. Document environment specifications (capacity, SKU, region). Document all external dependencies and connection requirements. Package into `/customers/{customer_id}/exit-pack/rebuild/`. | G4 |
| 10 | `data-validator` | **Rehydration test** — Execute the rehydration runbook in an isolated test environment. Validate that the exit pack enables full environment rebuild. Verify all components deploy and connect correctly. Document any gaps or manual steps required. | G3 |
| 11 | `release-packager` | **Exit pack manifest** — Produce exit pack manifest per `/templates/docs/exit_pack_manifest_template.md`. Calculate completeness score across all seven package types. Verify 100% completeness score before proceeding to handoff. | G5 |
| 12 | `operator` | **Customer handoff** — Deliver complete exit pack to customer. Conduct exit pack walkthrough covering all package contents. Obtain formal customer acknowledgment of receipt and completeness. | -- |
| 13 | `orchestrator` | **Engagement closure** — Revoke all agent and team access to customer workspaces. Archive customer namespace at `/customers/{customer_id}/`. Update customer context status from `active` to `inactive`. Record engagement closure date and final disposition. | -- |

---

## 5. State Progression

```
received -> triaged -> planned -> awaiting_approval -> executing -> ready_for_delivery -> delivered -> closed
```

1. **received -> triaged**: Exit request validated and classified (Step 1).
2. **triaged -> planned**: Exit scope confirmed, in-flight work inventoried (Step 2 planning).
3. **planned -> awaiting_approval**: Exit plan presented to operator for approval.
4. **awaiting_approval -> executing**: Operator approves exit plan; package assembly begins (Steps 2-10).
5. **executing -> ready_for_delivery**: All packages assembled, rehydration test passed, manifest at 100% completeness (Step 11).
6. **ready_for_delivery -> delivered**: Exit pack handed to customer with acknowledgment (Step 12).
7. **delivered -> closed**: Engagement closure complete, access revoked, namespace archived (Step 13).

---

## 6. Exit Pack Structure

```
/customers/{customer_id}/exit-pack/
  code/
    notebooks/
    pipelines/
    scripts/
  configuration/
    parameters/
    connections/
    workspace-settings/
  metadata/
    control-metadata-export/
  documentation/
    design-documents/
    data-dictionaries/
    runbooks/
    decision-records/
    workbooks/
  models/
    semantic-models/
    dax-measures/
    relationships/
  knowledge-transfer/
    training-materials/
    walkthrough-guides/
  rebuild/
    rehydration-runbook.md
    environment-specifications.yaml
    dependency-manifest.yaml
  exit-pack-manifest.yaml
```

---

## 7. Completeness Scoring

The exit pack manifest tracks completeness across all package types:

| Package | Weight | Scoring Criteria |
|---------|--------|-----------------|
| Code | 20% | All notebooks, pipelines, and scripts exported with current versions |
| Configuration | 10% | All parameters, connections (sans secrets), and settings exported |
| Metadata | 15% | All Control Metadata Lakehouse domains exported completely |
| Documentation | 15% | All SDDs, dictionaries, runbooks, and ADRs present |
| Models | 10% | All semantic models, DAX, and relationships exported |
| Knowledge Transfer | 15% | Training materials complete, sessions conducted |
| Rebuild | 15% | Rehydration runbook validated through test execution |

A score of 100% is required before customer handoff. Any missing items must be resolved or formally waived by the operator.

---

## 8. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| In-flight work cannot be completed | `executing` | `blocked` | Escalate to operator for disposition decision (complete, cancel, or defer) |
| Rehydration test fails | `executing` | `qa_failed` | Identify gaps in exit pack; remediate and re-test |
| Customer disputes completeness | `delivered` | `executing` | Address specific gaps identified by customer; re-assemble affected packages |
| Access revocation blocked | `delivered` | `blocked` | Escalate to Workspace-Admin for access revocation |
| Completeness score below 100% | `executing` | `executing` | Remediate missing items or obtain operator waiver for each gap |

---

## 9. Integration Points

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition guards |
| `/policies/customer-isolation.md` | Namespace isolation rules during exit |
| `/policies/security-and-governance.md` | Access revocation and secret handling |
| `/policies/approval-matrix.md` | Exit plan approval requirements |
| `/policies/asset-management.md` | Asset archival and retention rules |
| `/workflows/customer-onboarding.md` | Original exit-pack definition from onboarding |
| `/templates/docs/exit_pack_manifest_template.md` | Exit pack manifest template |
| `/skills/release-packager.md` | Manifest assembly and completeness scoring |
| `/skills/documentation-writer.md` | Documentation and knowledge transfer materials |

---

## 10. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-25 | Initial release |
