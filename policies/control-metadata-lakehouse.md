# Control Metadata Lakehouse Standard

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All projects across all customers

---

## 1. Purpose

This policy establishes the Control Metadata Lakehouse as a mandatory, persistent, queryable metadata store for every project. The Lakehouse serves as the single system of record for mappings, rules, lineage, decisions, and generated artifacts. It enables metadata-driven delivery, automated impact analysis, evidence-grounded decisions, and complete project traceability.

---

## 2. Mandatory Standard

Every project must have a Control Metadata Lakehouse. It is created during project setup or customer onboarding and maintained throughout the engagement lifecycle. No request may pass G0 without a valid, accessible Control Metadata Lakehouse.

---

## 3. Naming Convention

The Control Metadata Lakehouse follows the project naming convention:

```
lh_control_{project_id}
```

The Lakehouse is created in the development workspace. For projects with multiple environments, the development workspace Lakehouse is the authoritative source. Test and production environments may have read-only replicas if required by the customer's architecture.

---

## 4. Fourteen Metadata Domains

The Lakehouse contains tables organized into fourteen metadata domains. Each domain has a designated table prefix and serves a specific purpose in the delivery lifecycle.

| # | Domain | Table Prefix | Purpose | Key Entities |
|---|--------|-------------|---------|--------------|
| 1 | Environment and Inventory | `env_` | Workspace items, infrastructure, and configuration | Workspaces, lakehouses, warehouses, tables, pipelines, notebooks, semantic models |
| 2 | Source Catalog | `src_` | Source system metadata and profiling statistics | Source systems, entities, columns, data types, profiling statistics |
| 3 | Target Catalog | `tgt_` | Target entity definitions by medallion layer | Target entities, columns, SCD type, surrogate key strategy |
| 4 | Source-to-Target Mappings | `map_` | Column-level source-to-target mapping definitions | Source column, target column, transformation type, signoff status |
| 5 | Business Rules | `rule_biz_` | Business rule definitions and approval status | Rule ID, description, affected entities, logic, approval status |
| 6 | Transformation Rules | `rule_transform_` | Transformation logic per entity and column | Entity, transformation type, logic expression, dependencies |
| 7 | Data Quality Rules | `rule_dq_` | Data quality check definitions and execution results | Check type, threshold, severity, remediation, last execution result |
| 8 | Lineage and Dependency | `lineage_` | Data lineage and asset dependency graph | Source node, target node, relationship type, impact radius |
| 9 | Request and Run Journals | `journal_` | Request processing records and pipeline run history | Request summaries, run records, timing, errors |
| 10 | Approvals and Release Evidence | `approval_` | Approval records and quality gate results | Approval records, release manifests, gate results |
| 11 | AI Decision Records | `ai_` | Structured AI decision audit trail | Decision ID, category, evidence, confidence, outcome |
| 12 | Model and Pattern Registry Refs | `registry_` | References to registry assets used in the project | Asset ID, version, usage context |
| 13 | Standards Refresh and Knowledge | `knowledge_` | Knowledge refresh events and applied updates | Refresh event, validated change, applied version |
| 14 | Generated Artifact Registry | `artifact_` | Inventory of all generated artifacts with versions | Artifact name, type, version, path, export status |

---

## 5. Generated Outputs

The following outputs are generated from Lakehouse contents. The Lakehouse is the authoritative source; if a conflict exists between a Lakehouse record and a downstream artifact, the Lakehouse record is authoritative.

| # | Output | Source Domains | Purpose |
|---|--------|---------------|---------|
| 1 | Mapping Workbook | Source catalog, target catalog, source-to-target mappings | Column-level mapping documentation for customer review |
| 2 | Business Rule Workbook | Business rules | Business rule documentation for customer review and signoff |
| 3 | Transformation Specification | Transformation rules, mapping linkages | Detailed transformation logic documentation |
| 4 | Lineage Report | Lineage and dependency | Visual and tabular data lineage documentation |
| 5 | Data Dictionary | Source catalog, target catalog, business glossary | Comprehensive column-level documentation |
| 6 | Object Inventory | Environment and inventory | Complete workspace item inventory |
| 7 | Impact Analysis Report | Lineage model, data contracts, blast radius queries | Change impact and dependency analysis |
| 8 | Release Manifest | Approvals, quality evidence, artifact registry | Deployable release package descriptor |
| 9 | Handoff Package | All domains combined | Complete project handoff documentation |

---

## 6. Greenfield Behavior

For new projects with no existing Fabric assets:

1. The `nb_control_lakehouse_init.py` notebook (located at `/templates/notebooks/nb_control_lakehouse_init.py`) creates the Lakehouse as `lh_control_{project_id}` in the development workspace.
2. All fourteen domain tables are initialized with empty schemas (Delta tables with defined column structures but zero rows).
3. The Environment Scout validates that all tables were created successfully.
4. The Lakehouse is immediately ready for metadata population during delivery.

---

## 7. Existing-Environment Behavior

For projects set up in existing customer environments with prior Fabric assets:

1. The Environment Scout checks for the existence of `lh_control_{project_id}` in the target workspace.
2. If the Lakehouse does not exist, it is created using the initialization notebook.
3. The metadata backfill workflow (`/workflows/metadata-backfill.md`) is triggered to discover existing assets and populate the Lakehouse.
4. Backfilled metadata is flagged with status `inferred` until confirmed by the operator.
5. The operator reviews and confirms inferred metadata before it is treated as authoritative.

---

## 8. Control and Governance

| Rule | Description |
|------|-------------|
| Governance level | The Lakehouse is subject to the same governance controls as production data assets |
| Schema changes | Any modification to Lakehouse domain table schemas requires operator approval |
| Access control | Access is restricted to the delivery identity within the project scope |
| Source of truth | The Lakehouse is the single source of truth for project metadata; downstream artifacts are derived |
| Naming | Follows project naming convention: `lh_control_{project_id}` |
| Backup | The Lakehouse is included in the project's backup and rehydration scope |
| Exit | The Lakehouse is exported as part of the metadata exit package per `/policies/customer-portability-exit.md` |

---

## 9. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/ai-decision-policy.md` | AI decision records stored in the `ai_` domain |
| `/policies/data-contracts-and-drift.md` | Data contracts and drift events reference Lakehouse metadata |
| `/policies/change-impact-blast-radius.md` | Impact analysis queries the `lineage_` domain |
| `/policies/regression-benchmark-harness.md` | Regression baselines stored in the Lakehouse |
| `/policies/customer-portability-exit.md` | Lakehouse export is part of the metadata exit package |
| `/workflows/metadata-backfill.md` | Backfill workflow populates the Lakehouse from existing environments |
| `/workflows/project-setup.md` | Lakehouse creation is a mandatory project setup step |
| `/templates/notebooks/nb_control_lakehouse_init.py` | Initialization notebook creates the Lakehouse and domain tables |
| `/schemas/control-metadata-lakehouse.schema.yaml` | Schema contract for Lakehouse metadata |

---

## 10. Relationship to Core Blueprint

This policy extends the following Core Blueprint v3.2.1 elements:

- **Context Model (Sections 6.1–6.2):** The Control Metadata Lakehouse provides persistent, queryable storage for project context that was previously maintained only in session memory and file-based context files.
- **Environment Scout Capability:** The Environment Scout is extended to detect, validate, and populate the Lakehouse during environment inspection.
- **Artifact-Centric Delivery (Section 3.2):** The Lakehouse adds metadata infrastructure to the existing artifact-centric model, enabling metadata-driven delivery and automated output generation.

---

## 11. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-25 | Initial release as part of v3.3.1 extension pack |
