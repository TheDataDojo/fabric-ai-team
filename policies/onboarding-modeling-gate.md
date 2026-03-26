# Onboarding & Modeling Gate (OMG) Policy
# ============================================================================
# Version     : 1.0.0
# Effective   : 2026-03-26
# Authority   : CLAUDE.md Layer 2 (policy)
# ============================================================================
#
# This policy establishes an OPTIONAL pre-implementation onboarding workflow
# that generates customer review artifacts before implementation begins.
# When disabled (default), the system operates autonomously as today.
# When enabled, implementation is blocked until an OMG approval token exists.

---

## 1. PURPOSE AND SCOPE

This policy defines the Onboarding & Modeling Gate (OMG) — an optional,
gated pre-implementation stage that produces a customer review package
containing mapping documents, dimensional models, KPI catalogs, star schema
representations, and an approval package.

**Scope:** All workflows that involve medallion architecture builds
(`full-implementation`, `phase-implementation`, `feature-addition`).

**Classification:** This is a **Deterministic** policy (AI Decision Policy
category 1). OMG is either enabled or disabled — no confidence threshold applies.

---

## 2. OPTIONALITY PRINCIPLE

OMG is **disabled by default**. The system remains fully autonomous unless
OMG is explicitly enabled in the project or customer context.

```
IF omg.enabled == false THEN skip OMG entirely — proceed as today.
IF omg.enabled == true  THEN execute OMG before any implementation stage.
```

When OMG is disabled:
- No OMG artifacts are generated.
- No OMG approval is required.
- All existing workflows execute unchanged.
- No performance penalty or additional latency.

---

## 3. CONFIGURATION MODEL

OMG is configured in the customer or project context file.

```yaml
onboarding_modeling_gate:
  enabled: true | false          # Default: false
  source_layer: bronze | silver  # Default: bronze
```

### 3.1 Configuration Precedence

| Level | Location | Override Behavior |
|---|---|---|
| System default | Hardcoded | `enabled: false` |
| Customer-level | `customers/{customer_id}/context/context.yaml` | Overrides system default |
| Project-level | `customers/{customer_id}/{project_id}/context.yaml` | Overrides customer-level |
| Request-level | Inline in request payload | Overrides project-level for this request only |

### 3.2 Source Layer Semantics

| Source Layer | Artifacts Generated | Use Case |
|---|---|---|
| `bronze` | Bronze→Silver mapping + Silver→Gold mapping + consolidated Source→Gold view | Greenfield builds from raw source data |
| `silver` | Silver→Gold mapping only | Builds where silver layer already exists or is externally managed |

---

## 4. STAGE -1: ONBOARDING & MODELING GATE

OMG executes as **Stage -1** — before any build or implementation stage in the
pipeline. It sits between planning (G1 design review) and execution.

### 4.1 Pipeline Position

```
Stage -1: Onboarding & Modeling Gate (optional, gated)
  ↓ omg_approval_token exists and decision == approved
Stage 0: Request Approval (existing — per execution-gating.md)
  ↓
Stage 1: Contract Validation
  ↓
Stage 2+: Implementation stages
```

### 4.2 Execution Flow

```
1. Check OMG configuration
   ├── enabled == false → SKIP to Stage 0 (existing behavior)
   └── enabled == true  → Continue to step 2

2. Determine source_layer
   ├── bronze → Generate Bronze→Silver + Silver→Gold + Source→Gold view
   └── silver → Generate Silver→Gold only

3. Generate OMG artifacts (Section 5)

4. Assemble approval package (Section 5.5)

5. Register artifacts in control metadata lakehouse (Section 7)

6. Transition to awaiting_approval (OMG)

7. Block until omg_approval_token exists with decision == approved
   ├── approved → Proceed to Stage 0
   ├── approved_with_conditions → Proceed with conditions recorded
   ├── denied → HARD STOP per execution-gating.md
   ├── pending → Wait
   └── not_requested → HARD STOP
```

### 4.3 Blocking Behavior

When OMG is enabled and no valid approval exists:

- All downstream implementation stages are **blocked**.
- The request state transitions to `awaiting_approval` with reason `omg_review_pending`.
- The system returns a structured `BLOCKED` status.
- This integrates with the hard execution gating policy (`policies/execution-gating.md`).
- The `lib_execution_guard.py` module recognizes `omg_approval` as a gated operation.

---

## 5. REQUIRED ARTIFACTS

### 5.1 Mapping Document

Column-level source-to-target mapping for customer review.

| Field | Type | Required | Description |
|---|---|---|---|
| `mapping_id` | string | Yes | Unique mapping record identifier |
| `source_layer` | enum | Yes | `bronze`, `silver` |
| `source_table` | string | Yes | Fully qualified source table name |
| `source_column` | string | Yes | Source column name |
| `destination_layer` | enum | Yes | `silver`, `gold` |
| `destination_table` | string | Yes | Fully qualified destination table name |
| `destination_column` | string | Yes | Destination column name |
| `transformation_logic` | string | Yes | Transformation expression or rule reference |
| `business_rule` | string | No | Business rule governing this mapping |
| `grain_context` | string | Yes | Grain level this mapping operates at |
| `scd_type` | enum | No | `type_0`, `type_1`, `type_2`, `type_3`, `none` |
| `conformed_dimension_flag` | boolean | Yes | Whether target is a conformed dimension |
| `default_handling` | string | Yes | How nulls/missing values are handled |
| `validation_rule` | string | No | Validation rule applied post-mapping |
| `status` | enum | Yes | `draft`, `reviewed`, `approved`, `rejected` |
| `reviewer_comment` | string | No | Customer reviewer feedback |

Schema: `schemas/omg-mapping-document.schema.yaml`

### 5.2 Dimensional Model Package

Kimball-style dimensional model specification.

| Component | Required | Description |
|---|---|---|
| Fact tables | Yes | Table name, grain statement, measures, degenerate dimensions, FKs |
| Dimensions | Yes | Table name, attributes, SCD type per attribute, business keys |
| Conformed dimensions | Yes | Shared dimensions with cross-domain scope and governance owner |
| Grain definitions | Yes | One grain statement per fact table — atomic or aggregated |
| Relationships | Yes | FK relationships between facts and dimensions |
| Surrogate key strategy | Yes | `bigint` per `policies/surrogate-key-strategy.md` — method and generation approach |
| Unknown member handling | Yes | Strategy for late-arriving dimensions and missing FK lookups |

Schema: `schemas/omg-dimensional-model.schema.yaml`

### 5.3 KPI / Measures Catalog

Business measures and KPIs for customer review and semantic layer planning.

| Field | Type | Required | Description |
|---|---|---|---|
| `kpi_id` | string | Yes | Unique KPI identifier |
| `kpi_name` | string | Yes | Business name of the KPI |
| `business_definition` | string | Yes | Plain-language definition |
| `calculation_logic` | string | Yes | DAX or SQL expression |
| `aggregation_type` | enum | Yes | `SUM`, `COUNT`, `AVG`, `MIN`, `MAX`, `DISTINCTCOUNT`, `CUSTOM` |
| `dimensional_context` | list | Yes | Dimensions this KPI can be sliced by |
| `grain_dependency` | string | Yes | Fact table grain this KPI depends on |
| `source_fields` | list | Yes | Source columns feeding this KPI |
| `semantic_layer_target` | string | Yes | Target semantic model and measure group |
| `owner` | string | Yes | Business owner of this KPI |
| `approval_status` | enum | Yes | `draft`, `reviewed`, `approved`, `rejected` |

Schema: `schemas/omg-kpi-catalog.schema.yaml`

### 5.4 Star Schema Representation

Structured schema graph for customer review of facts, dimensions, and relationships.

| Component | Format | Description |
|---|---|---|
| ERD diagram | Mermaid syntax | Visual representation of facts, dimensions, and relationships |
| Table inventory | YAML list | All tables with column counts, key columns, and grain |
| Relationship matrix | Table | Fact-to-dimension FK mappings with cardinality |
| Conformed dimension map | Table | Which dimensions are shared across subject areas |

Schema: `schemas/omg-star-schema.schema.yaml`

### 5.5 Approval Package

Bundles all OMG artifacts into a versioned, hashable package for customer sign-off.

| Field | Type | Required | Description |
|---|---|---|---|
| `package_id` | string | Yes | Unique package identifier: `OMG-{customer_id}-{seq}` |
| `package_version` | string | Yes | Semantic version of this package |
| `artifact_set_hash` | string | Yes | SHA-256 hash of all constituent artifact hashes |
| `artifacts` | list | Yes | List of artifact references with individual hashes |
| `approver` | string | No | Identity of reviewer (populated on review) |
| `decision` | enum | No | `pending`, `approved`, `approved_with_conditions`, `denied` |
| `comments` | string | No | Reviewer comments |
| `timestamp` | string | No | ISO-8601 decision timestamp |
| `expiry` | string | No | ISO-8601 approval expiry |
| `superseded_by` | string | No | Package ID of newer version that supersedes this one |

Schema: `schemas/omg-approval-package.schema.yaml`

---

## 6. GOVERNANCE INTEGRATION

### 6.1 Execution Gating

OMG integrates with `policies/execution-gating.md` through a new operation type:

| Operation | Impact Level | Gate Type |
|---|---|---|
| `omg_approval` | `high` | Hard gate — all environments when OMG enabled |

The `lib_execution_guard.py` OPERATION_IMPACT registry is extended:

```python
"omg_approval": "high",  # Hard gate when OMG is enabled
```

### 6.2 Approval Model

OMG reuses the existing approval record model from `policies/approval-matrix.md`.
The approval record includes:

- `gate`: `omg_review`
- `operation`: `omg_approval`
- `risk_triggers`: `["omg_gate_enabled"]`

### 6.3 State Model Integration

OMG uses the existing `awaiting_approval` canonical state. No new states are introduced.

| Transition | Guard | Trigger |
|---|---|---|
| `planned` → `awaiting_approval` | OMG enabled, artifacts generated | OMG package assembled |
| `awaiting_approval` → `executing` | OMG approval granted | Customer approves package |
| `awaiting_approval` → `blocked` | OMG approval denied | Customer denies — hard stop |

### 6.4 Quality Gate Integration

OMG artifacts are validated at a pre-G1 checkpoint:

| Check | Pass Condition |
|---|---|
| All required artifact types generated | Mapping doc + dim model + KPI catalog + star schema + approval package |
| Mapping document completeness | All required fields populated per schema |
| Dimensional model Kimball compliance | Grain defined, SKs integer-based, unknown member strategy present |
| KPI catalog completeness | All KPIs have business definitions and calculation logic |
| Star schema consistency | All FK references resolve, no orphan dimensions |
| Approval package integrity | artifact_set_hash matches computed hash of artifacts |

---

## 7. METADATA INTEGRATION

OMG artifacts are registered in the control metadata lakehouse across **all 14 domains**.
No partial coverage is permitted — every domain must receive at least one write during OMG execution.

| # | Domain | Table Prefix | OMG Data Written |
|---|---|---|---|
| 1 | Environment & Inventory | `env_` | Workspace items targeted by OMG (lakehouses, control LH, workspace references) |
| 2 | Source Catalog | `src_` | Source system entities and columns discovered during mapping document generation |
| 3 | Target Catalog | `tgt_` | Dimensional model table definitions (facts, dimensions, conformed dimensions) |
| 4 | Source-to-Target Mappings | `map_` | OMG mapping document records (column-level S2T) |
| 5 | Business Rules | `rule_biz_` | KPI definitions and business rules from KPI catalog |
| 6 | Transformation Rules | `rule_transform_` | Preliminary transformation logic extracted from mapping document `transformation_logic` fields |
| 7 | Data Quality Rules | `rule_dq_` | Preliminary DQ rules derived from mapping constraints (`validation_rule`, null handling, grain checks) |
| 8 | Lineage and Dependency | `lineage_` | Source→target lineage edges from mapping document and star schema relationships |
| 9 | Request and Run Journals | `journal_` | OMG execution log (config check, artifact generation steps, validation results, state transitions) |
| 10 | Approvals and Release Evidence | `approval_` | OMG approval package records and gate decisions |
| 11 | AI Decision Records | `ai_` | Decisions made during OMG artifact generation (table classification, SCD assignment, reuse decisions) |
| 12 | Model and Pattern Registry Refs | `registry_` | OMG templates and patterns consumed during artifact generation |
| 13 | Standards Refresh and Knowledge | `knowledge_` | Initial knowledge baseline: source analysis findings, modeling assumptions, design rationale |
| 14 | Generated Artifact Registry | `artifact_` | All OMG artifact files with versions and hashes |

### 7.1 Domain Coverage Enforcement

OMG metadata registration is validated as a completeness check before transitioning to
`awaiting_approval`. All 14 domains must contain at least one OMG-sourced record.
Missing domain coverage blocks the OMG package from being submitted for review.

### 7.2 Linkage to Downstream Metadata

OMG metadata links to:
- **Data contracts** — mapping documents seed pre-Silver contract definitions.
- **Lineage** — mapping records create lineage edges in the `lineage_` domain.
- **KPI catalog** — KPI records feed the semantic model builder's measure list.
- **Approval records** — OMG approval links to downstream execution approval tokens.
- **Customer/request context** — OMG package is recorded in the request journal.
- **Source catalog** — source entities feed environment scout and contract validation.
- **Transformation rules** — preliminary transforms seed notebook builder logic.
- **DQ rules** — preliminary quality checks seed data validator configuration.
- **Pattern registry** — consumed templates establish traceability for generated artifacts.
- **Knowledge baseline** — modeling assumptions and rationale feed post-delivery learning.

---

## 8. RE-INGESTION AND ITERATION

### 8.1 Customer Review Cycle

The customer may return a reviewed package with modifications. The system must:

1. **Version** the returned package — increment `package_version`.
2. **Validate** the returned package against OMG schemas.
3. **Compare** against the current metadata/model/contracts using diff analysis.
4. **Record** all changes as a new version in the artifact registry.
5. **Proceed** only if the returned package is valid and has `decision = approved`.

### 8.2 Iteration Model

```
v1.0 (system-generated) → Customer review → v1.1 (customer-modified)
  → Validation → Diff analysis → Metadata update → Approval check
    ├── approved → Proceed to implementation
    └── changes requested → v1.2 (re-generated or re-modified) → repeat
```

### 8.3 Versioning Rules

| Rule | Description |
|---|---|
| Immutable versions | Once submitted, a package version is immutable |
| Supersession | New versions supersede previous versions via `superseded_by` |
| Diff tracking | Changes between versions are logged in the artifact registry |
| Hash verification | Every version has an independent `artifact_set_hash` |

---

## 9. REUSE MODEL

### 9.1 Reusable Artifacts

Approved OMG artifacts are reusable for:

| Scenario | Reuse Behavior |
|---|---|
| New source system added to existing project | Reuse existing conformed dimensions; extend mapping document |
| Incremental extension (new subject area) | Reuse existing bus matrix; add new fact/dimension entries |
| Cross-project conformed dimensions | Reference approved conformed dimensions from registry |
| Template generation | Approved models become customer-specific templates |

### 9.2 Reuse Procedure

1. Before generating new OMG artifacts, check the customer's artifact registry for existing approved packages.
2. If an approved dimensional model exists, load it as the baseline for augmentation.
3. Conformed dimensions from prior packages are inherited — not regenerated.
4. New mappings are additive to existing approved mappings unless explicitly replacing.
5. Reuse decisions are recorded in the AI decision log with `reuse_source` references.

---

## 10. INTERACTION WITH EXISTING POLICIES

| Policy | Interaction |
|---|---|
| `policies/execution-gating.md` | OMG adds `omg_approval` operation type; reuses hard gating |
| `policies/approval-matrix.md` | OMG approval follows existing approval authority chain |
| `policies/control-plane.md` | Uses existing `awaiting_approval` state; no new states |
| `policies/control-metadata-lakehouse.md` | OMG writes to all 14 metadata domains |
| `policies/data-contracts-and-drift.md` | OMG mappings seed data contract definitions |
| `policies/surrogate-key-strategy.md` | Dimensional model enforces integer SK mandate |
| `policies/policy-traceability.md` | All OMG decisions include policy_ref + rule_ref traces |
| `policies/naming-standards.md` | All OMG artifacts follow naming conventions |

---

## 11. NON-DISRUPTION GUARANTEE

This policy guarantees:

1. **No breaking changes** — existing autonomous execution is unaffected when OMG is disabled.
2. **No duplicate logic** — OMG reuses existing approval, gating, and metadata systems.
3. **No new states** — uses existing canonical states only.
4. **No mandatory overhead** — zero cost when disabled.
5. **Modular integration** — OMG is a self-contained capability that plugs into existing workflows.

---

## 12. REVISION HISTORY

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-03-26 | Initial release as part of v3.3.3 OMG capability |

---

*End of onboarding-modeling-gate.md v1.0.0*
