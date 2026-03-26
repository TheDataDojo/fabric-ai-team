# CI/CD Promotion and Rehydration Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All promotion activities across development, test, and production environments, including workspace rehydration and rebuild procedures for Microsoft Fabric artefacts.

---

## 1. Purpose

This policy defines the promotion model for moving artefacts from development through test to production, the rehydration principles that govern how environments are rebuilt from source-controlled definitions, and the rebuild requirements that ensure consistency and repeatability across all customer environments.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Promotion | The controlled movement of artefacts from a lower environment to a higher environment |
| Rehydration | The process of rebuilding a workspace and its artefacts from source-controlled definitions and metadata |
| Environment | A Microsoft Fabric workspace configured for a specific stage (dev, test, prod) |
| Deployment Manifest | A versioned package listing all artefacts, configurations, and dependencies for a promotion |
| Rebuild | A full rehydration of an environment from scratch, including schema creation, data load, and configuration |

---

## 3. Promotion Model

### 3.1 Environment Stages

| Stage | Workspace Pattern | Purpose | Data |
|---|---|---|---|
| **Dev** | `ws_{customer}_dev` | Development, experimentation, initial build | Synthetic or sampled data only |
| **Test** | `ws_{customer}_test` | Integration testing, UAT, quality gate execution | Representative subset of production data or synthetic equivalent |
| **Prod** | `ws_{customer}_prod` | Live customer-facing environment | Full production data |

### 3.2 Promotion Flow

```
Dev ──[G0-G2 pass]──> Test ──[G3-G4 pass]──> Prod ──[G5 pass]──> Delivered
```

Each promotion step is a discrete, auditable event. No artefact may skip an environment stage.

### 3.3 Promotion Prerequisites by Stage

#### Dev to Test

| Prerequisite | Verification |
|---|---|
| All G0 checks pass | Request completeness, schema validity |
| All G1 checks pass | Naming compliance, no schema conflicts, approach sound |
| All G2 checks pass | Lint pass, no secrets in code, error handling present |
| Unit tests pass | All notebook and pipeline unit tests execute successfully |
| Code review complete | At least one peer review recorded |
| No open blocking clarifications | All Tier 2+ clarifications resolved |
| Deployment manifest assembled | `/schemas/release-manifest.schema.yaml` validated |

Approval: Auto-progress per `/policies/approval-matrix.md` unless a risk trigger fires.

#### Test to Prod

| Prerequisite | Verification |
|---|---|
| All G3 checks pass | Row counts, nulls, schema drift, business rules validated |
| All G4 checks pass | Documentation meets minimum requirements per complexity tier |
| Integration tests pass | End-to-end pipeline execution with representative data |
| Data contract validation | All contracts in active state with no unresolved drift per `/policies/data-contracts-and-drift.md` |
| Performance baseline met | Execution times within acceptable thresholds per `/policies/capacity-finops-performance.md` |
| UAT signoff recorded | Customer or delegate has approved test results |

Approval: Explicit human approval required per `/policies/approval-matrix.md`. No exceptions.

#### Prod Delivery

| Prerequisite | Verification |
|---|---|
| G5 gate passes | Manifest complete, all prior gates green |
| Production approval recorded | Formal signoff in the signoff tracker workbook |
| Rollback plan documented | Rollback procedure tested and confirmed viable |
| Change window confirmed | Promotion scheduled within an approved change window per `/policies/change-windows-freeze.md` |
| Monitoring configured | Observability instrumentation confirmed per `/policies/observability.md` |

### 3.4 Promotion Execution Steps

1. The deployment manifest is validated against `/schemas/release-manifest.schema.yaml`.
2. A pre-promotion snapshot of the target environment is captured for rollback purposes.
3. Artefacts are deployed to the target environment in dependency order.
4. Post-deployment verification runs: schema checks, connectivity tests, sample query execution.
5. Monitoring dashboards are confirmed operational.
6. The promotion event is logged with: source environment, target environment, manifest version, deployer, timestamp, verification results.
7. The work item transitions to the appropriate state: `ready_for_delivery` after test-to-prod, `delivered` after prod delivery.

### 3.5 Promotion Rollback

If post-deployment verification fails:

1. Processing is halted in the target environment.
2. The pre-promotion snapshot is restored.
3. A rollback event is logged with failure details.
4. The work item transitions to `qa_failed` state.
5. Root cause analysis is initiated.
6. The promotion is reattempted only after the root cause is addressed and all prerequisite gates pass again.

---

## 4. Rehydration Principles

### 4.1 Source of Truth

The source-controlled repository is the single source of truth for all artefact definitions. No environment-only configuration is permitted. Every setting, schema, transformation, and pipeline definition must exist in the repository.

### 4.2 Idempotent Deployment

Rehydration must be idempotent. Running the rehydration process multiple times against the same environment with the same manifest must produce identical results. This requires:

- Schema creation uses `CREATE IF NOT EXISTS` semantics.
- Configuration settings use `UPSERT` semantics.
- Data loads use explicit truncate-and-reload or merge strategies, never append-only without deduplication.

### 4.3 Environment Parity

All environments must be structurally identical. Differences are limited to:

| Permitted Difference | Example |
|---|---|
| Connection strings | Dev points to dev source, prod to prod source |
| Capacity allocation | Dev uses shared capacity, prod uses dedicated |
| Data volume | Dev uses sample data, prod uses full data |
| Refresh schedules | Dev is manual, prod is scheduled |
| Access permissions | Dev has broader access, prod is restricted |

Structural differences (different tables, different columns, different transformation logic) are prohibited.

### 4.4 Configuration Externalisation

Environment-specific values are externalised into configuration files:

```
customers/{customer}/config/
  ├── dev.yaml
  ├── test.yaml
  └── prod.yaml
```

Each configuration file contains only the permitted differences listed above. The rehydration process merges the artefact definitions with the environment-specific configuration to produce the deployed state.

### 4.5 No Manual Configuration

No manual configuration changes are permitted in any environment. All changes must flow through the promotion pipeline. If a manual change is detected during environment scout execution, it is flagged as drift and must be resolved before the next promotion.

---

## 5. Rebuild Requirements

### 5.1 When Rebuild is Required

A full rebuild (destroy and rehydrate) is required when:

| Condition | Reason |
|---|---|
| Breaking schema change | Existing schema cannot be altered in place |
| Corruption detected | Data or metadata corruption found in the environment |
| Security incident | Environment compromised; clean rebuild required |
| Major version upgrade | Platform upgrade requires fresh workspace |
| Customer portability | Environment being migrated to a new tenant or region |

### 5.2 Rebuild Procedure

1. **Export current state** — Capture a full environment snapshot including data, schemas, configurations, and permissions.
2. **Validate source definitions** — Confirm all artefact definitions in the repository are current and complete.
3. **Provision workspace** — Create a new workspace following naming standards per `/policies/naming-standards.md`.
4. **Deploy infrastructure** — Create lakehouses, warehouses, and environments per the deployment manifest.
5. **Deploy schemas** — Apply table definitions, views, and stored procedures.
6. **Deploy artefacts** — Deploy notebooks, pipelines, dataflows, and semantic models.
7. **Apply configuration** — Merge environment-specific configuration values.
8. **Load reference data** — Populate lookup tables and reference datasets.
9. **Execute initial data load** — Run full-load pipelines to populate the environment.
10. **Run validation** — Execute all G3 quality checks against the rebuilt environment.
11. **Configure monitoring** — Apply observability instrumentation.
12. **Verify access** — Confirm permissions are correctly applied per the three-tier model.
13. **Document rebuild** — Record the rebuild event with reason, timestamp, and verification results.

### 5.3 Rebuild Validation

A rebuild is considered successful when:

- All quality gates (G0 through G5) pass against the rebuilt environment.
- Row counts match the pre-rebuild snapshot within acceptable tolerance (defined per entity in the data contract).
- All downstream consumers (semantic models, reports) connect and return expected results.
- Performance baselines are met per `/policies/capacity-finops-performance.md`.
- All permissions are verified per `/policies/security-and-governance.md`.

---

## 6. Artefact Dependency Management

### 6.1 Dependency Declaration

Every artefact in the deployment manifest must declare its dependencies:

| Dependency Type | Example |
|---|---|
| Schema dependency | Notebook requires lakehouse table to exist |
| Artefact dependency | Pipeline references a notebook |
| Data dependency | Gold table requires silver table to be populated |
| Configuration dependency | Notebook reads from environment-specific config |

### 6.2 Deployment Ordering

Artefacts are deployed in topological order based on their declared dependencies. Circular dependencies are prohibited and will cause the promotion to fail at manifest validation.

### 6.3 Dependency Verification

After deployment, all declared dependencies are verified:
- Schema dependencies: target tables exist with expected columns.
- Artefact dependencies: referenced artefacts exist and are accessible.
- Data dependencies: required data is present (or marked as pending initial load).
- Configuration dependencies: all referenced config values are defined.

---

## 7. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/approval-matrix.md` | Reference | Promotion approval requirements by environment |
| `/policies/quality-gates.md` | Reference | Gate prerequisites for each promotion step |
| `/policies/data-contracts-and-drift.md` | Reference | Contract validation before test-to-prod promotion |
| `/policies/capacity-finops-performance.md` | Reference | Performance baseline validation |
| `/policies/change-windows-freeze.md` | Reference | Promotion scheduling within change windows |
| `/policies/naming-standards.md` | Reference | Workspace and artefact naming during provisioning |
| `/policies/security-and-governance.md` | Reference | Permission verification during rebuild |
| `/policies/observability.md` | Reference | Monitoring configuration after deployment |
| `/schemas/release-manifest.schema.yaml` | Reference | Manifest schema validation |
| `/workflows/release-deployment.md` | Reference | End-to-end deployment workflow |

---

## 8. Relationship to Core Blueprint

This policy extends the **Release Management** principle of the core blueprint. The core blueprint establishes that all artefacts flow through a controlled promotion pipeline with quality gates at each stage. This policy provides the concrete environment model, promotion prerequisites, rehydration principles, and rebuild procedures that operationalise release management for Microsoft Fabric workspaces.

The rehydration-first approach ensures that environments are always reproducible from source control, eliminating configuration drift and enabling rapid recovery from failures or security incidents.

---

## 9. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
