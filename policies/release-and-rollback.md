# Release and Rollback

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All deployments across all environments

---

## 1. Purpose

This policy defines how releases are packaged, deployed, and rolled back. It establishes the release manifest format, deployment rules per environment, five rollback classes with specific procedures, and post-rollback verification requirements.

---

## 2. Release Manifest Format

Every release must include a manifest listing all artifacts. Each artifact is described by a canonical 6-field tuple.

### 2.1 Artifact Tuple

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Artifact name per `/policies/naming-standards.md` |
| `type` | enum | `notebook`, `pipeline`, `lakehouse`, `warehouse`, `semantic_model`, `table`, `view`, `configuration`, `documentation` |
| `path` | string | Full path to the artifact in the workspace or repository |
| `checksum` | string | SHA-256 hash of the artifact content |
| `version` | string | Semantic version per `/policies/asset-management.md` |
| `rollback_class` | enum | `code_artifact`, `configuration`, `semantic_model`, `deployment`, `data` |

### 2.2 Manifest Structure

```json
{
  "manifest_id": "REL-{request_id}-{seq}",
  "request_id": "REQ-xxx",
  "customer_id": "acme",
  "project_id": "sales-analytics",
  "environment": "test",
  "created_at": "2026-03-24T10:00:00Z",
  "created_by": "agent",
  "approved_by": null,
  "approved_at": null,
  "artifacts": [
    {
      "name": "nb_bronze_customers_full",
      "type": "notebook",
      "path": "/workspaces/ws_acme_sales_dev/nb_bronze_customers_full",
      "checksum": "sha256:abc123...",
      "version": "1.2.0",
      "rollback_class": "code_artifact"
    }
  ],
  "rollback_plan": {},
  "deployment_notes": ""
}
```

---

## 3. Deployment Rules by Environment

### 3.1 Environment Deployment Matrix

| Rule | Dev | Test | Prod |
|------|-----|------|------|
| Approval required | No | Only when risk trigger fires or Tier 3 | Always |
| Release manifest required | Recommended | Mandatory | Mandatory |
| Rollback plan required | Recommended | Mandatory | Mandatory |
| Quality gates required | G0, G1, G2 | G0-G4 | G0-G5 |
| Deployment window | Anytime | Anytime | Defined by customer or operator |
| Post-deployment verification | Recommended | Mandatory | Mandatory |

### 3.2 Promotion Path

```
Dev -> Test -> Prod
```

- Direct deployment to prod from dev is prohibited.
- Each promotion requires the appropriate quality gates to have passed.
- Artifact checksums must match between promotion stages (no manual edits between promotions).

### 3.3 Deployment Execution

1. Validate the release manifest (all artifacts present, checksums match).
2. Verify approval status per `/policies/approval-matrix.md`.
3. Create a pre-deployment checkpoint per `/policies/control-plane.md`.
4. Deploy artifacts in dependency order (lakehouses/warehouses first, then tables, then notebooks/pipelines, then semantic models).
5. Execute post-deployment verification.
6. Update the manifest with deployment timestamp and status.

---

## 4. Five Rollback Classes

### 4.1 Class 1: Code/Artifact

| Attribute | Value |
|-----------|-------|
| Scope | Notebooks, pipelines, stored procedures, scripts |
| Rollback method | Git revert to prior committed version |
| Direction | Direct reversal: revert to the exact prior state |
| Approval required | No |
| Data impact | None: code changes do not affect persisted data |
| Automation | Fully automated; agent can execute without human intervention |
| Verification | Re-run code validation (G2 checks) against reverted version |

**Procedure:**
1. Identify the prior version from version control or artifact history.
2. Revert the artifact to the prior version.
3. Verify the reverted artifact matches the prior checksum.
4. Log the rollback in the execution journal.

### 4.2 Class 2: Configuration

| Attribute | Value |
|-----------|-------|
| Scope | Pipeline parameters, schedule settings, connection configurations, workspace settings |
| Rollback method | Revert to prior configuration state from checkpoint |
| Direction | Direct reversal: restore the exact prior configuration |
| Approval required | No |
| Data impact | None: configuration changes do not affect persisted data |
| Automation | Fully automated; agent can execute without human intervention |
| Verification | Validate configuration values match prior state |

**Procedure:**
1. Retrieve the prior configuration from the checkpoint or configuration history.
2. Apply the prior configuration.
3. Verify the configuration matches the expected prior state.
4. Log the rollback in the execution journal.

### 4.3 Class 3: Semantic Model

| Attribute | Value |
|-----------|-------|
| Scope | Semantic models, measures, calculated columns, relationships, hierarchies |
| Rollback method | Redeploy the prior version of the semantic model definition |
| Direction | Redeploy prior version; may require consumer notification |
| Approval required | Yes (operator approval) |
| Data impact | Consumers may experience temporary disruption during redeployment |
| Automation | Agent prepares rollback; operator approves execution |
| Verification | Validate model schema matches prior version; verify consumer connectivity |

**Procedure:**
1. Retrieve the prior semantic model definition from version control.
2. Request operator approval for the rollback.
3. Upon approval, redeploy the prior model definition.
4. Refresh the semantic model.
5. Verify all consumers can connect and queries return expected results.
6. Log the rollback in the execution journal.

### 4.4 Class 4: Deployment

| Attribute | Value |
|-----------|-------|
| Scope | Published reports, dashboards, apps, workspace role assignments |
| Rollback method | Unpublish the current version and redeploy the prior version |
| Direction | Unpublish and redeploy; users may experience brief unavailability |
| Approval required | Yes (operator approval) |
| Data impact | No data impact; presentation layer only |
| Automation | Agent prepares rollback; operator approves execution |
| Verification | Verify published content matches prior version; verify user access |

**Procedure:**
1. Identify the prior published version.
2. Request operator approval for the rollback.
3. Upon approval, unpublish the current version.
4. Redeploy the prior version.
5. Verify user access and content rendering.
6. Log the rollback in the execution journal.

### 4.5 Class 5: Data

| Attribute | Value |
|-----------|-------|
| Scope | Table data (inserts, updates, deletes), schema changes (DDL), partition modifications |
| Rollback method | Cannot be directly reversed; requires a new controlled request |
| Direction | Forward-only correction: create a new request to fix the data state |
| Approval required | Yes (always; operator approval mandatory) |
| Data impact | High: data changes may have propagated to downstream systems |
| Automation | Agent cannot auto-rollback data changes; must create a new request |
| Verification | Full G3 data validation on the corrective change |

**Procedure:**
1. Assess the scope and impact of the data change.
2. Document the current (incorrect) state and the desired (correct) state.
3. Create a new request with its own full lifecycle (received -> closed).
4. The corrective request is classified at the same tier or higher as the original.
5. Request operator approval before executing any corrective data changes.
6. Execute the corrective changes through all applicable quality gates.
7. Perform full G3 data validation.
8. Log the corrective request and its relationship to the original in the execution journal.

---

## 5. Rollback Plan Requirements

Every release manifest must include a rollback plan. The plan must cover:

| Section | Content |
|---------|---------|
| Artifacts affected | List of all artifacts and their rollback classes |
| Rollback sequence | Order of rollback operations (reverse of deployment order) |
| Dependencies | Downstream systems that must be notified or paused |
| Data impact assessment | Whether any data changes were made and their rollback class |
| Estimated rollback time | How long the rollback is expected to take |
| Verification steps | How to verify the rollback was successful |
| Approval requirements | Which rollback steps require approval |

---

## 6. Rollback Execution Procedure

### 6.1 Trigger Conditions

A rollback is triggered when:

- Post-deployment verification fails.
- Production issues are reported after deployment.
- Operator explicitly requests a rollback.
- Automated monitoring detects anomalies.

### 6.2 Execution Steps

1. **Assess:** Determine the scope of the rollback (full or partial).
2. **Plan:** Review the rollback plan from the release manifest.
3. **Approve:** Obtain required approvals per rollback class.
4. **Execute:** Perform rollback operations in the defined sequence.
5. **Verify:** Run post-rollback verification steps.
6. **Notify:** Inform stakeholders of the rollback and its impact.
7. **Document:** Record the rollback in the execution journal with root cause.

### 6.3 Partial Rollback

When only some artifacts need to be rolled back:

- Identify the specific artifacts requiring rollback.
- Assess dependency impact (can some artifacts be rolled back independently?).
- If dependencies exist, roll back in dependency order.
- Verify the system is in a consistent state after partial rollback.

---

## 7. Post-Rollback Verification

After every rollback, the following verification must be performed:

| Check | Description |
|-------|-------------|
| Artifact state | All rolled-back artifacts match their prior versions (checksum verification) |
| Data integrity | G3 data validation passes for any affected data |
| Consumer connectivity | All downstream consumers can connect and function |
| Functionality | Core business processes operate correctly |
| Monitoring | No error alerts or anomalies in monitoring |

---

## 8. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/approval-matrix.md` | Deployment and rollback approval requirements |
| `/policies/control-plane.md` | Checkpointing before deployment; state transitions |
| `/policies/quality-gates.md` | G5 release manifest and rollback plan validation |
| `/policies/security-and-governance.md` | Environment promotion rules |
| `/policies/observability-and-metrics.md` | Deployment and rollback journal events |
| `/policies/asset-management.md` | Artifact versioning and checksum management |

---

## 9. v3.3 Cross-Reference Updates

This section is reserved for cross-reference notes added by v3.3.x extension packs.

---

## 10. v3.3 Extension: Promotion Traceability

### 10.1 Cross-Environment Promotion Traceability

When artifacts are promoted between environments (dev → test → prod) per `/policies/cicd-promotion-rehydration.md`, the release manifest must maintain full promotion traceability:

| Field | Description |
|-------|-------------|
| `source_environment` | Environment from which the artifact was promoted |
| `source_manifest_id` | Release manifest ID in the source environment |
| `promotion_timestamp` | When the promotion occurred |
| `promotion_approved_by` | Who approved the promotion |
| `checksum_verified` | Whether the artifact checksum matched between environments |

### 10.2 Rehydration Rebuild Traceability

When an environment is rebuilt via rehydration per `/policies/cicd-promotion-rehydration.md`, the rebuild must produce a new release manifest that references the source-of-record manifest used for the rebuild. This ensures that every deployed artifact can be traced back to its approved origin.

---

## 11. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.1.0 | 2026-03-25 | v3.3.1 extension: promotion and rehydration traceability cross-references |
| 1.0.0 | 2026-03-24 | Initial release |
