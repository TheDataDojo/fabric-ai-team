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

## 8. Mandatory Metadata Write Requirements

Every workflow step and every notebook execution MUST write to at least one metadata domain. This ensures complete traceability and audit coverage.

### 8.1 Workflow-to-Metadata Write Matrix

| Workflow Step | Required Metadata Writes | Target Domain(s) |
|---|---|---|
| Request intake (G0) | Request log entry, classification record | `journal_` (Domain 9) |
| Environment discovery | Environment snapshot, asset inventory | `env_` (Domain 1) |
| Source profiling | Source catalog entries, profiling statistics | `src_` (Domain 2) |
| Dimensional modeling | Target catalog entries, SCD strategy decisions | `tgt_` (Domain 3), `ai_` (Domain 11) |
| Mapping definition | Source-to-target mapping records | `map_` (Domain 4) |
| Business rule definition | Business rule records with approval status | `rule_biz_` (Domain 5) |
| Transformation build | Transformation rule records | `rule_transform_` (Domain 6) |
| Contract validation | Contract validation results | `journal_` (Domain 9), `rule_dq_` (Domain 7) |
| Data quality checks | DQ rule results | `rule_dq_` (Domain 7) |
| Pipeline execution | Pipeline run record with timing and status | `journal_` (Domain 9) |
| Notebook execution | Notebook run record with inputs/outputs | `journal_` (Domain 9) |
| Impact analysis | Lineage query results, blast radius | `lineage_` (Domain 8) |
| Approval decision | Approval record with justification | `approval_` (Domain 10) |
| AI decision | Structured decision record with evidence | `ai_` (Domain 11) |
| Pattern selection | Registry reference with version | `registry_` (Domain 12) |
| Knowledge refresh | Refresh event record | `knowledge_` (Domain 13) |
| Artifact generation | Artifact registry entry with version and path | `artifact_` (Domain 14) |
| Quality gate result | Gate evidence record | `approval_` (Domain 10), `journal_` (Domain 9) |
| Release packaging | Release manifest record | `approval_` (Domain 10), `artifact_` (Domain 14) |
| Policy decision trace | Decision trace with policy_ref + rule_ref | `ai_` (Domain 11), `journal_` (Domain 9) |

### 8.2 Execution Log Standard

Every notebook and pipeline execution MUST write a structured execution log to `journal_notebook_runs` or `journal_pipeline_runs`:

| Field | Type | Required | Description |
|---|---|---|---|
| `run_id` | string | Yes | Unique run identifier (UUID) |
| `artifact_name` | string | Yes | Notebook or pipeline name |
| `artifact_type` | enum | Yes | `notebook`, `pipeline` |
| `customer_id` | string | Yes | Customer identifier |
| `environment` | enum | Yes | `dev`, `test`, `prod` |
| `start_timestamp` | timestamp | Yes | UTC start time |
| `end_timestamp` | timestamp | Yes | UTC end time |
| `status` | enum | Yes | `success`, `failed`, `skipped` |
| `input_parameters` | string | Yes | JSON of input parameters |
| `output_summary` | string | Yes | JSON of output metrics (row counts, etc.) |
| `error_message` | string | No | Error details if status = `failed` |
| `policy_references` | list | Yes | Policies governing this execution |
| `contract_validations` | list | No | Contract validation result IDs |
| `decision_trace_ids` | list | No | Decision trace IDs generated during execution |
| `batch_id` | string | Yes | Batch identifier for lineage |

### 8.3 Decision Log Standard

Every non-trivial decision (AI-assisted, operator, or policy-driven) MUST be logged to `ai_decision_records`:

| Requirement | Description |
|---|---|
| Deterministic decisions | Logged with category `deterministic_required`, no confidence score |
| AI-assisted decisions | Logged with evidence references and confidence score |
| Operator decisions | Logged with `actor: operator` and justification |
| Policy-driven decisions | Logged with `policy_reference` and `rule_reference` fields |

### 8.4 Lineage Graph Completeness

The `lineage_` domain MUST contain a complete dependency graph at all times:

| Requirement | Validation |
|---|---|
| Every bronze table has an upstream source entry | `src_` references exist |
| Every silver table has a bronze-to-silver edge | `lineage_` edge exists |
| Every gold table has a silver-to-gold edge | `lineage_` edge exists |
| Every fact table has edges to all referenced dimensions | FK relationships mapped |
| Every semantic model has edges to gold source tables | Model-to-table references mapped |
| Lineage is updated on every artifact creation or modification | Verified at G5 |

### 8.5 Metadata Completeness Gate

At **G5 (Delivery Readiness)**, the following metadata completeness checks are mandatory:

| Check | Pass Condition |
|---|---|
| All 14 domains have been written to during the request lifecycle | At least one record per domain relevant to the workload type |
| Execution logs exist for every notebook/pipeline run | `journal_` records match artifact count |
| All AI decisions are logged | `ai_` records exist for every non-trivial decision |
| Lineage graph is complete | All edges validated per Section 8.4 |
| Contract validation results exist | `journal_contract_validations` records for all Silver/Gold entities |
| Approval history is complete | `approval_` records for every gate that required approval |

---

## 9. Control and Governance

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

## 10. Integration Points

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

## 11. Relationship to Core Blueprint

This policy extends the following Core Blueprint v3.2.1 elements:

- **Context Model (Sections 6.1–6.2):** The Control Metadata Lakehouse provides persistent, queryable storage for project context that was previously maintained only in session memory and file-based context files.
- **Environment Scout Capability:** The Environment Scout is extended to detect, validate, and populate the Lakehouse during environment inspection.
- **Artifact-Centric Delivery (Section 3.2):** The Lakehouse adds metadata infrastructure to the existing artifact-centric model, enabling metadata-driven delivery and automated output generation.

---

## 12. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.1.0 | 2026-03-25 | Added Sections 8.1-8.5: mandatory metadata write requirements, execution logs, decision logs, lineage completeness, metadata completeness gate |
| 1.0.0 | 2026-03-25 | Initial release as part of v3.3.1 extension pack |
