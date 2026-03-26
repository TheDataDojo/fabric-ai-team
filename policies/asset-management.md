# Asset Management

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All artifacts, templates, and shared assets

---

## 1. Purpose

This policy defines how artifacts are versioned, deprecated, and managed throughout their lifecycle. It establishes semantic versioning rules, the deprecation lifecycle, customer override storage, shared asset change management, and template evolution.

---

## 2. Semantic Versioning Rules

### 2.1 Version Format

All artifacts use semantic versioning: `{major}.{minor}.{patch}`

| Component | When to Increment | Examples |
|-----------|-------------------|----------|
| Major | Breaking change: alters existing interfaces, removes functionality, changes behavior that consumers depend on | Renaming a published column, changing a measure calculation, removing a table |
| Minor | New functionality: adds features without breaking existing consumers | Adding a new column, new measure, new table, new pipeline step |
| Patch | Fix or refinement: corrects a defect or improves performance without changing interfaces | Bug fix, query optimization, comment improvement |

### 2.2 Version Rules

| Rule | Description |
|------|-------------|
| Initial version | All new artifacts start at `1.0.0` |
| Pre-release | Artifacts in development use `0.x.x` to indicate pre-release status |
| Immutability | Once a version is released (deployed to test or prod), its content is immutable |
| Monotonic | Versions only increment; they never decrease |
| Consistency | All artifacts in a release manifest must have their versions incremented if changed |

### 2.3 Version Tracking

Every artifact version is tracked with:

| Field | Description |
|-------|-------------|
| `artifact_name` | Full artifact name per `/policies/naming-standards.md` |
| `artifact_type` | Artifact type enum |
| `version` | Current semantic version |
| `previous_version` | Prior version (null for initial) |
| `checksum` | SHA-256 hash of artifact content |
| `changed_by` | Actor who made the change |
| `changed_at` | ISO 8601 timestamp |
| `change_type` | `major`, `minor`, `patch` |
| `change_summary` | Brief description of what changed |
| `request_id` | Request that triggered the change |

---

## 3. Deprecation Lifecycle

All artifacts follow this lifecycle:

```
active -> deprecated -> archived -> removed
```

### 3.1 Lifecycle States

| State | Description | Visibility | Usability |
|-------|-------------|-----------|-----------|
| `active` | Current version in use | Fully visible | Fully functional |
| `deprecated` | Superseded by a newer version; still functional but should not be used for new work | Visible with deprecation notice | Functional but discouraged |
| `archived` | No longer functional; retained for reference | Visible in archive only | Not functional; read-only reference |
| `removed` | Permanently deleted | Not visible | Not available |

### 3.2 Transition Rules

| Transition | Trigger | Requirements |
|-----------|---------|--------------|
| `active` -> `deprecated` | New version released that replaces this artifact | Deprecation notice published; migration path documented; consumers notified |
| `deprecated` -> `archived` | Grace period expired and all consumers migrated | Verification that no active consumers remain; operator approval |
| `archived` -> `removed` | Retention period expired | Data retention policy compliance per `/policies/security-and-governance.md`; operator approval |
| `active` -> `archived` | Emergency removal (security vulnerability, data breach) | Operator approval; incident documentation |

### 3.3 Grace Periods

| Artifact Type | Deprecation Grace Period | Archive Grace Period |
|--------------|-------------------------|---------------------|
| Semantic models | 30 days | 90 days |
| Tables and views | 30 days | 90 days |
| Notebooks and pipelines | 14 days | 60 days |
| Configuration | 7 days | 30 days |
| Templates | 14 days | 60 days |
| Documentation | Immediate (superseded version retained) | 90 days |

### 3.4 Deprecation Notice Format

```json
{
  "artifact_name": "sm_sales_departmental",
  "artifact_type": "semantic_model",
  "current_version": "2.1.0",
  "status": "deprecated",
  "deprecated_at": "2026-03-24T10:00:00Z",
  "deprecated_by": "agent",
  "reason": "Superseded by sm_sales_enterprise v3.0.0",
  "replacement": "sm_sales_enterprise",
  "replacement_version": "3.0.0",
  "migration_guide": "See ADR-042 for migration steps",
  "grace_period_end": "2026-04-23T10:00:00Z",
  "consumers_notified": ["report_monthly_sales", "dashboard_executive"]
}
```

---

## 4. Customer Override Storage

### 4.1 Storage Location

Customer-specific overrides to standard conventions and configurations are stored in: `/customers/{customer_id}/context/`

### 4.2 Override Types

| Override Type | File | Description |
|-------------|------|-------------|
| Naming conventions | `naming-overrides.json` | Customer-specific naming patterns per `/policies/naming-standards.md` |
| Documentation preferences | `doc-preferences.json` | Preferred documentation formats, diagram styles, detail levels |
| Deployment preferences | `deployment-preferences.json` | Deployment windows, notification preferences, approval delegates |
| Quality thresholds | `quality-thresholds.json` | Custom null rate thresholds, row count tolerances, validation rules |

### 4.3 Override Governance

| Rule | Description |
|------|-------------|
| Approval | All overrides must be approved by the operator |
| Documentation | Every override must include a reason and approval record |
| Decision log | Overrides are tracked in the project decision log |
| Scope | Overrides apply only to the specific customer; they do not affect system defaults |
| Review | Overrides are reviewed during quarterly review cadence per `/policies/observability-and-metrics.md` |
| Versioning | Override files are versioned using the same semantic versioning rules as other artifacts |

### 4.4 Override Format

```json
{
  "customer_id": "acme",
  "override_type": "naming_conventions",
  "version": "1.0.0",
  "overrides": [
    {
      "override_id": "OVR-acme-001",
      "scope": "notebook prefix",
      "standard_value": "nb_",
      "override_value": "etl_",
      "reason": "Customer internal standard uses 'etl' prefix",
      "approved_by": "operator",
      "approved_at": "2026-03-24T10:00:00Z",
      "effective_from": "2026-03-24",
      "effective_to": null
    }
  ]
}
```

---

## 5. Shared Asset Change Management

### 5.1 Shared Asset Scope

Shared assets are non-customer-specific resources used across the service:

| Asset Category | Location | Examples |
|---------------|----------|----------|
| Policy files | `/policies/` | This file and all other policy files |
| Document templates | `/templates/docs/` | SDD template, runbook template, ADR template |
| Code templates | `/templates/code/` | Notebook templates, pipeline templates |
| Capability definitions | `/capabilities/` | Agent capability specifications |
| Shared patterns | `/shared/patterns/` | Reusable code patterns, architectural patterns |

### 5.2 Change Management Process

Changes to shared assets require a structured process because they affect all customers:

| Step | Action | Responsible |
|------|--------|-------------|
| 1. Impact assessment | Identify all customers and projects that use the shared asset | Agent |
| 2. Version bump | Determine the appropriate version increment (major/minor/patch) | Agent |
| 3. Backward compatibility | Assess whether the change breaks existing consumers | Agent |
| 4. Change proposal | Document the proposed change with impact assessment | Agent |
| 5. Approval | Operator approval for minor/patch; Workspace-Admin approval for major | Approver |
| 6. Implementation | Apply the change to the shared asset | Agent |
| 7. Notification | Notify affected customer projects of the change | Agent |
| 8. Migration support | Assist customers with migration if a breaking change occurred | Agent |

### 5.3 Backward Compatibility Rules

| Change Type | Backward Compatible | Action Required |
|-------------|:------------------:|-----------------|
| Adding new optional fields | Yes | Minor version bump; no consumer action needed |
| Adding new required fields | No | Major version bump; migration guide required |
| Changing existing field semantics | No | Major version bump; migration guide required |
| Removing fields | No | Major version bump; deprecation period required |
| Fixing errors in existing content | Yes | Patch version bump; notification to consumers |
| Restructuring without semantic change | No | Major version bump; migration guide required |

---

## 6. Template Versioning and Evolution

### 6.1 Template Version Tracking

Every template is versioned independently:

| Field | Description |
|-------|-------------|
| `template_name` | Template identifier |
| `template_path` | Full path to the template file |
| `version` | Current semantic version |
| `compatible_with` | Range of policy versions this template is compatible with |
| `last_updated` | ISO 8601 timestamp of last update |
| `changelog` | List of changes by version |

### 6.2 Template Evolution Rules

| Rule | Description |
|------|-------------|
| Stability | Templates should be stable; changes should be infrequent and well-justified |
| Versioning | Templates follow the same semantic versioning rules as other assets |
| Deprecation | Old template versions follow the deprecation lifecycle |
| Customer copies | Customer copies of templates are independent; changes to the original do not auto-propagate |
| Upgrade path | When a template is updated, the agent identifies customer copies that may need updating |

### 6.3 Template Upgrade Process

When a shared template is updated:

1. Compare the new template version against all customer copies.
2. For each customer copy, generate a diff showing what changed.
3. For non-breaking changes (minor/patch), propose the update to the operator.
4. For breaking changes (major), create a migration guide and schedule the update.
5. Track the upgrade status per customer project.

---

## 7. Asset Registry

### 7.1 Registry Purpose

The asset registry provides a centralized inventory of all artifacts for a customer project.

### 7.2 Registry Entry Format

```json
{
  "registry_id": "REG-{customer_id}-{project_id}-{seq}",
  "artifact_name": "nb_bronze_customers_full",
  "artifact_type": "notebook",
  "version": "1.2.0",
  "status": "active",
  "rollback_class": "code_artifact",
  "workspace": "ws_acme_sales_dev",
  "path": "/workspaces/ws_acme_sales_dev/nb_bronze_customers_full",
  "checksum": "sha256:abc123...",
  "created_at": "2026-03-24T10:00:00Z",
  "last_modified_at": "2026-03-24T14:00:00Z",
  "created_by_request": "REQ-042",
  "last_modified_by_request": "REQ-045",
  "dependencies": ["lh_bronze_sales"],
  "consumers": ["pl_master_orchestration"],
  "tags": ["bronze", "customers", "full-load"]
}
```

### 7.3 Registry Maintenance

| Trigger | Action |
|---------|--------|
| Artifact created | Add entry to registry |
| Artifact modified | Update version, checksum, and modification metadata |
| Artifact deprecated | Update status to `deprecated` with deprecation details |
| Artifact archived | Update status to `archived` |
| Artifact removed | Remove entry from registry (after retention period) |

---

## 8. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/naming-standards.md` | Asset names follow naming conventions; customer overrides |
| `/policies/release-and-rollback.md` | Release manifest references asset versions and checksums |
| `/policies/quality-gates.md` | G5 validates asset versions and registry completeness |
| `/policies/documentation-standards.md` | Document versioning follows asset versioning rules |
| `/policies/customer-isolation.md` | Customer overrides stored in isolated namespace |
| `/policies/observability-and-metrics.md` | Asset changes logged in execution journal |
| `/policies/security-and-governance.md` | Data retention governs asset removal timeline |

---

## 9. v3.3 Cross-Reference Updates

This section is reserved for cross-reference notes added by v3.3.x extension packs.

---

## 10. v3.3 Extension: Knowledge Refresh and Registry Cross-References

### 10.1 Knowledge Refresh Lifecycle

The asset lifecycle defined in Section 3 is extended by the knowledge refresh lifecycle defined in `/policies/knowledge-refresh.md`. When a Fabric platform update, documentation change, or community best-practice shift is detected, existing assets may need to be evaluated against the new knowledge. The knowledge refresh policy governs how detected changes flow through assessment, validation, approval, and promotion phases before they affect active assets.

### 10.2 Model/Pattern/Instruction Registry Governance

The asset registry defined in Section 7 is extended by the model, pattern, and instruction registry defined in `/policies/model-pattern-registry.md`. The registry provides a curated inventory of approved, reusable assets with lifecycle management (creation → validation → promotion → active → evaluation → deprecation/retention). All registry assets follow the same semantic versioning and deprecation lifecycle rules defined in Sections 2 and 3 of this policy.

---

## 11. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.1.0 | 2026-03-25 | v3.3.1 extension: knowledge refresh lifecycle and registry governance cross-references |
| 1.0.0 | 2026-03-24 | Initial release |
