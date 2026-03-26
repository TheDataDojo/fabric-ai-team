# Workflow: Metadata Backfill

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team

---

## 1. Purpose

This workflow governs the process of populating the Control Metadata Lakehouse from an existing customer environment that was set up before the v3.3.1 upgrade. It discovers existing workspace items, profiles sources and targets, infers mappings and rules from existing code, and populates all metadata domain tables with appropriate confidence flags.

---

## 2. Scope

Covers the full metadata backfill process for environments where the Control Metadata Lakehouse structure exists but metadata domain tables are empty. Applies to existing workspaces containing tables, pipelines, notebooks, and semantic models that predate the v3.3.1 metadata framework.

---

## 3. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Control Metadata Lakehouse | Lakehouse exists with the expected domain table structure but metadata domains are empty |
| Existing workspace | Customer workspace contains existing tables, pipelines, notebooks, and semantic models |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/customer-context.yaml` |
| Operator authorization | Operator has authorized the backfill process for this customer environment |

---

## 4. Step Table

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 1 | `environment-scout` | **Environment discovery** — Run full workspace inventory across all mapped workspaces for this customer. Discover all lakehouses, warehouses, tables, views, pipelines, notebooks, semantic models, dataflows, and environments. Record item counts, types, and identifiers. | G0 |
| 2 | `orchestrator` | **Environment inventory load** — Populate `env_` domain tables with all discovered workspace items. Record workspace ID, item type, item name, item identifier, and discovery timestamp for each item. Flag all entries with source `backfill` and status `discovered`. | -- |
| 3 | `data-validator` | **Source catalog extraction** — Profile all existing source tables across bronze and landing lakehouses. Record table names, column names, data types, row counts, null percentages, and distinct value counts. Populate `src_` domain tables with profiling results. Flag all entries with source `backfill` and status `profiled`. | G3 |
| 4 | `data-validator` | **Target catalog extraction** — Catalog all existing target tables by medallion layer (silver, gold). Record table names, column names, data types, row counts, and layer assignment. Populate `tgt_` domain tables with catalog results. Flag all entries with source `backfill` and status `profiled`. | G3 |
| 5 | `notebook-builder` | **Mapping inference** — Analyze existing notebook code to identify source-to-target column mappings. Parse transformation logic to determine mapping type (direct, derived, aggregated). Populate `map_` domain tables with inferred mappings. Flag all entries with source `backfill` and status `inferred`. | -- |
| 6 | `notebook-builder` | **Rule extraction** — Extract transformation rules from existing notebook code (filters, joins, aggregations, type conversions). Extract data quality rules from existing validation notebooks or inline checks. Populate `rule_` domain tables with extracted rules. Flag all entries with source `backfill` and status `inferred`. | -- |
| 7 | `orchestrator` | **Lineage inference** — Analyze pipeline activity dependencies to determine data flow sequences. Analyze notebook input/output references to determine table-level lineage. Populate `lineage_` domain tables with inferred lineage relationships. Flag all entries with source `backfill` and status `inferred`. | -- |
| 8 | `orchestrator` | **Artifact registry population** — Register all existing artifacts (notebooks, pipelines, semantic models) with current versions. Compute checksums for all registered artifacts where possible. Populate `artifact_` domain tables with registry entries. Flag all entries with source `backfill` and status `registered`. | -- |
| 9 | `data-validator` | **Validation** — Cross-reference populated metadata against the observed workspace state from Step 1. Identify discrepancies between metadata records and actual workspace items. Flag any orphaned metadata (records without corresponding workspace items) or missing metadata (workspace items without corresponding records). Produce a validation summary report. | G3 |
| 10 | `operator` | **Operator review** — Present backfill results to operator including: total items discovered, metadata records created, inferred mappings count, extracted rules count, and discrepancy list. Operator reviews and confirms or corrects inferred mappings and rules. Operator marks reviewed entries with status `confirmed` to replace `inferred`. | -- |

---

## 5. State Progression

```
received -> triaged -> executing -> delivered -> closed
```

1. **received -> triaged**: Backfill request validated; Control Metadata Lakehouse confirmed empty (Step 1 preparation).
2. **triaged -> executing**: Discovery and population steps execute sequentially (Steps 1-9).
3. **executing -> delivered**: Validation complete, backfill results presented to operator (Step 10).
4. **delivered -> closed**: Operator confirms backfill results; inferred entries confirmed or corrected.

---

## 6. Metadata Status Lifecycle

All backfilled metadata entries follow this status progression:

| Status | Meaning | Set By |
|--------|---------|--------|
| `discovered` | Item found in workspace; basic attributes recorded | Environment discovery (Step 1-2) |
| `profiled` | Item profiled with detailed attributes (counts, types, distributions) | Catalog extraction (Steps 3-4) |
| `inferred` | Relationship or rule derived from code analysis; not yet validated by operator | Mapping/rule/lineage inference (Steps 5-7) |
| `registered` | Artifact registered with version and checksum | Artifact registry (Step 8) |
| `confirmed` | Operator has reviewed and approved the entry as accurate | Operator review (Step 10) |
| `rejected` | Operator has reviewed and marked the entry as incorrect | Operator review (Step 10) |

Entries with status `inferred` are never treated as authoritative. Only `confirmed` entries are used for downstream automation and validation.

---

## 7. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Workspace access denied | `executing` | `blocked` | Request appropriate permission elevation per `/policies/approval-matrix.md` |
| Notebook code unparseable | `executing` | `executing` | Skip inference for affected notebook; flag as `manual_review_required`; continue with remaining items |
| Control Metadata Lakehouse not empty | `triaged` | `waiting_for_context` | Confirm with operator whether to append, overwrite, or abort; proceed per operator instruction |
| Validation reveals significant discrepancies | `executing` | `qa_failed` | Review and correct discrepancies before presenting to operator |
| Operator rejects majority of inferred entries | `delivered` | `executing` | Reassess inference approach; re-run affected steps with operator guidance |

---

## 8. Integration Points

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition guards |
| `/policies/approval-matrix.md` | Operator approval for backfill execution |
| `/policies/customer-isolation.md` | Namespace isolation during backfill |
| `/policies/quality-gates.md` | Gate definitions for validation steps |
| `/skills/environment-scout.md` | Workspace discovery and inventory |
| `/skills/notebook-builder.md` | Code analysis for mapping and rule inference |
| `/skills/data-validator.md` | Table profiling and validation |

---

## 9. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-25 | Initial release |
