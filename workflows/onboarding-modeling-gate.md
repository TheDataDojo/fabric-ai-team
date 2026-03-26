# Workflow: Onboarding & Modeling Gate (OMG)

**Version:** 1.0.0
**Effective:** 2026-03-26
**Owner:** Fabric AI Dev Team
**Workload Type:** `onboarding-modeling-gate` (Stage -1, optional)
**Typical Tier:** Inherits from parent request
**Quality Gates:** OMG validation (pre-G1), then integrates with G1+

---

## 1. Purpose

This workflow governs the optional Onboarding & Modeling Gate — a pre-implementation
stage that generates customer review artifacts (mapping documents, dimensional models,
KPI catalogs, star schemas, and approval packages) before any build work begins.

When OMG is disabled (default), this workflow is skipped entirely. When enabled, it
produces a customer review package and blocks downstream implementation until approved.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| OMG enabled | `onboarding_modeling_gate.enabled == true` in customer/project/request context |
| Request type | `full-implementation`, `phase-implementation`, or `feature-addition` |
| Source data profiled | `source-data-analyst` has completed profiling (Step 3 of parent workflow) |
| Customer context | Customer context file loaded |
| Control metadata LH | `lh_control_{project_id}` exists and is accessible |

If `onboarding_modeling_gate.enabled == false` or absent, this workflow is **not invoked**.

---

## 3. Required Inputs

- Source analysis report from `source-data-analyst`
- Customer context (business requirements, domain context)
- OMG configuration (`source_layer`: `bronze` or `silver`)
- Existing approved OMG packages (if any — for reuse)
- Existing conformed dimension registry (if any)

---

## 4. Step Table

| Step | Capability | Activity | Metadata Writes |
|------|-----------|----------|-----------------|
| -1.1 | `orchestrator` | Check OMG configuration; skip if disabled. Log config snapshot. | `journal_` (config check logged), `env_` (workspace item inventory snapshot) |
| -1.2 | `orchestrator` | Load existing approved OMG artifacts for reuse; record consumed patterns and templates | `registry_` (reuse references, consumed OMG templates), `knowledge_` (prior modeling decisions loaded as baseline) |
| -1.3 | `dimensional-modeler` | Generate dimensional model: facts, dimensions, conformed dims, grain, relationships, SK strategy, unknown member handling | `tgt_` (target catalog), `ai_` (design decisions), `lineage_` (dependency graph) |
| -1.4 | `source-data-analyst` | Generate mapping document based on `source_layer` config. If `bronze`: Bronze→Silver + Silver→Gold + Source→Gold view. If `silver`: Silver→Gold only. Register source entities. | `map_` (mapping records), `lineage_` (mapping edges), `src_` (source entities and columns), `rule_transform_` (preliminary transformation logic from mapping `transformation_logic` fields) |
| -1.5 | `semantic-model-builder` | Generate KPI / measures catalog from dimensional model and business requirements | `rule_biz_` (KPI definitions), `ai_` (KPI derivation decisions) |
| -1.6 | `dimensional-modeler` | Generate star schema representation: ERD (Mermaid), table inventory, relationship matrix, conformed dimension map. Derive preliminary DQ rules from constraints. | `artifact_` (schema diagram), `lineage_` (relationship edges), `rule_dq_` (preliminary DQ rules: grain checks, null handling, validation rules from mappings) |
| -1.7 | `orchestrator` | Assemble approval package: bundle all artifacts, compute hashes, version package. Record modeling rationale. | `approval_` (package record), `artifact_` (package registry entry), `knowledge_` (modeling assumptions and design rationale) |
| -1.8 | `orchestrator` | Validate OMG artifacts against schemas (pre-G1 quality check) | `journal_` (validation results) |
| -1.9 | `orchestrator` | Register all artifacts in control metadata lakehouse. Validate all 14 domains have coverage. | All 14 domains per policy Section 7 — no partial coverage permitted |
| -1.10 | `orchestrator` | Transition to `awaiting_approval` with reason `omg_review_pending`; block until approved | `journal_` (status change), `approval_` (approval request) |

---

## 5. State Progression

```
planned -> [OMG Stage -1 executes] -> awaiting_approval (omg) -> executing
```

Detailed flow:

1. **planned**: OMG configuration detected as enabled after G1 design review.
2. **executing (OMG generation)**: Steps -1.1 through -1.9 run within the `executing` state.
3. **awaiting_approval (OMG)**: Step -1.10 — package submitted for customer review.
4. **executing**: Customer approves → proceed to Stage 0+ implementation.

Or if denied:

3. **awaiting_approval (OMG)** → **blocked**: Customer denies → hard stop per `execution-gating.md`.

---

## 6. Approval Points

| Point | Gate | Environment Behavior |
|-------|------|---------------------|
| OMG package review | OMG (pre-G1) | All environments: customer approval required when OMG enabled |

The OMG approval uses the same approval authority chain as `policies/approval-matrix.md`.
The approval token format follows: `OMG-{customer_id}-{request_id}-{version}`.

---

## 7. Source Layer Handling

### 7.1 When `source_layer = bronze`

Three mapping sets are generated:

| Mapping Set | From | To | Content |
|---|---|---|---|
| Bronze → Silver | Bronze tables | Silver tables | Cleansing, conforming, deduplication, SCD application |
| Silver → Gold | Silver tables | Gold tables (facts + dims) | Star schema transforms, SK assignment, grain alignment |
| Source → Gold (consolidated) | Original source | Gold tables | End-to-end lineage view for customer understanding |

### 7.2 When `source_layer = silver`

One mapping set is generated:

| Mapping Set | From | To | Content |
|---|---|---|---|
| Silver → Gold | Silver tables | Gold tables (facts + dims) | Star schema transforms, SK assignment, grain alignment |

---

## 8. Expected Outputs

| Output | Description |
|--------|-------------|
| Mapping document | Column-level source-to-target mappings per `schemas/omg-mapping-document.schema.yaml` |
| Dimensional model package | Kimball star schema spec per `schemas/omg-dimensional-model.schema.yaml` |
| KPI / measures catalog | Business KPIs and measures per `schemas/omg-kpi-catalog.schema.yaml` |
| Star schema representation | ERD + table inventory + relationship matrix per `schemas/omg-star-schema.schema.yaml` |
| Approval package | Versioned, hashed bundle per `schemas/omg-approval-package.schema.yaml` |

---

## 9. Re-Ingestion Workflow

When the customer returns a reviewed/modified package:

| Step | Activity | Validation |
|------|----------|-----------|
| 1 | Receive returned package | Schema validation against OMG schemas |
| 2 | Version the package | Increment version, set `superseded_by` on prior version |
| 3 | Diff against current metadata | Field-level comparison, log changes |
| 4 | Validate changes | Business rule validation, naming compliance, SK strategy compliance |
| 5 | Update control metadata | Write new version to all affected metadata domains |
| 6 | Check approval status | `decision == approved` required to proceed |
| 7 | Proceed or iterate | If approved → Stage 0. If changes requested → repeat from step 1 |

---

## 10. Reuse Protocol

Before generating new OMG artifacts, the orchestrator checks:

1. **Existing approved packages**: Load from `artifact_` registry where `artifact_type = omg_package` and `status = approved`.
2. **Conformed dimensions**: Load from `customers/{customer_id}/registry/conformed_dimensions.yaml`.
3. **Prior mappings**: Load approved mappings from `map_` domain.

Reuse rules:
- Conformed dimensions are inherited, not regenerated.
- New mappings are additive to existing approved mappings.
- Existing KPIs are preserved; new KPIs are appended.
- Reuse decisions logged in `ai_` domain.

---

## 11. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| OMG artifact generation fails | `executing` | `qa_failed` | Diagnose and regenerate |
| OMG schema validation fails | `executing` | `qa_failed` | Fix non-compliant artifacts |
| Customer denies OMG package | `awaiting_approval` | `blocked` | Hard stop; await re-invocation with new approval |
| Customer requests changes | `awaiting_approval` | `executing` | Re-enter OMG generation with feedback |
| Re-ingested package fails validation | `executing` | `qa_failed` | Log validation errors, notify customer |

---

## 12. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/onboarding-modeling-gate.md` | OMG policy — configuration, artifacts, governance |
| `/policies/execution-gating.md` | Hard gating enforcement for OMG approval |
| `/policies/approval-matrix.md` | Approval authority chain |
| `/policies/control-plane.md` | Canonical state model |
| `/policies/control-metadata-lakehouse.md` | Metadata domain writes |
| `/policies/surrogate-key-strategy.md` | Integer SK mandate for dimensional model |
| `/policies/data-contracts-and-drift.md` | OMG mappings seed contracts |
| `/skills/orchestrator.md` | Workflow execution and OMG sequencing |
| `/skills/dimensional-modeler.md` | Dimensional model generation |
| `/skills/source-data-analyst.md` | Mapping document generation |
| `/skills/semantic-model-builder.md` | KPI catalog generation |
| `/schemas/omg-*.schema.yaml` | OMG artifact schemas |
| `/templates/docs/omg_*.md` | OMG artifact templates |

---

## 13. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-26 | Initial release as part of v3.3.3 OMG capability |
