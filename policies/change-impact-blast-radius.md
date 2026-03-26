# Change Impact and Blast Radius Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All proposed changes to delivered artefacts, schemas, pipelines, semantic models, and shared assets across customer engagements.

---

## 1. Purpose

This policy defines the dependency query process, impact classification methodology, blast radius quantification, and approval implications for changes. It ensures that every proposed change is assessed for its downstream impact before execution, and that approval requirements scale with the breadth and severity of the change.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Blast Radius | The scope of systems, artefacts, data, and consumers affected by a proposed change |
| Dependency Query | The process of tracing all upstream and downstream dependencies of an artefact |
| Impact Classification | The categorisation of change impact by type and severity |
| Change Initiator | The person or process proposing a change |
| Impact Register | The documented record of a change's assessed impact, blast radius, and mitigation plan |

---

## 3. Dependency Query

### 3.1 Query Process

Before any change is executed, a dependency query must be performed:

1. **Identify the change target** — The specific artefact, schema element, or configuration being changed.
2. **Trace upstream dependencies** — Identify all sources that feed data or configuration into the change target.
3. **Trace downstream dependencies** — Identify all consumers that read data or depend on the change target's output.
4. **Trace lateral dependencies** — Identify artefacts that share resources, schemas, or patterns with the change target.
5. **Identify cross-domain dependencies** — Determine if the change affects artefacts outside the immediate business domain.
6. **Identify cross-customer dependencies** — Determine if the change affects shared assets used by multiple customers.

### 3.2 Dependency Types

| Dependency Type | Description | Example |
|---|---|---|
| Schema dependency | Target artefact reads from or writes to a specific table/column | Notebook reads from `silver.orders` table |
| Artefact dependency | Target artefact is referenced by another artefact | Pipeline calls a notebook |
| Data dependency | Target artefact's output is consumed as input by another artefact | Gold table feeds a semantic model |
| Configuration dependency | Target artefact relies on a shared configuration value | Notebook reads connection string from config |
| Pattern dependency | Target artefact implements a shared pattern | Notebook uses the standard bronze ingestion pattern |
| Contract dependency | Target artefact is governed by a data contract | Silver table has a data contract defining its schema |

### 3.3 Dependency Graph

The dependency graph includes:

| Graph Element | Description |
|---|---|
| Nodes | All workspace items: notebooks, pipelines, lakehouses, warehouses, semantic models, dataflows |
| Edges | Dependencies between items: data flow (reads/writes), orchestration (triggers), reference (semantic model sources) |
| Direction | Upstream (what does this asset depend on) and downstream (what depends on this asset) |
| Depth | Full transitive closure — all indirect dependencies are included |

The query returns all assets within the transitive closure of the changed asset's downstream dependencies.

---

## 4. Operation-Level Impact Classification

Every operation — regardless of whether it changes an existing asset or creates a new one — is classified by impact level before execution. This classification drives approval requirements.

### 4.0 Impact Levels

| Level | Definition | Approval Requirement | Examples |
|---|---|---|---|
| **Low** | Change is isolated to a single non-production asset with no downstream consumers. No schema alterations. | Per environment default (dev: auto, test: notify) | Fixing a bronze notebook comment, adjusting a silver transformation threshold, adding a non-key column to a dev table |
| **Medium** | Change affects multiple assets within the same domain, or modifies schema on silver-layer tables, or introduces new entities. | Operator approval required in test and prod. Notification in dev. | Adding a new silver entity, modifying a silver SCD strategy, adding a new dimension |
| **High** | Change affects gold-layer tables, fact tables, schema-altering transformations, conformed dimensions, or cross-domain assets. | **Mandatory operator approval in ALL environments including dev.** Impact analysis report required. | Modifying fact_sales grain, altering a conformed dimension schema, changing a surrogate key strategy, dropping/renaming a gold column |

### 4.0.1 Mandatory High-Impact Operations

The following operations are ALWAYS classified as **High** regardless of blast radius:

| Operation | Rationale | Required Gate |
|---|---|---|
| Gold layer table schema modification | Directly affects semantic models and reports | G1 design review + operator approval |
| Fact table grain change | Alters fundamental analytical unit; breaks all existing measures | G1 + G2 + impact analysis |
| Fact table column addition/removal | May break semantic model relationships and DAX measures | G1 + operator approval |
| Conformed dimension schema change | Affects all star schemas referencing the dimension | G1 + blast radius analysis + operator approval |
| Surrogate key strategy change | Breaking change to all downstream fact tables | G1 + full regression + operator approval |
| Data contract breaking change | May halt dependent transformations | G1 + operator approval |
| Silver-to-gold mapping change | Alters how business data is represented in gold | G1 + operator approval |

### 4.0.2 Impact Classification Procedure

1. Identify the operation type from Section 4.0.1 (if listed, classify as High immediately).
2. If not listed, count affected downstream dependencies.
3. Apply the level from Section 4.0 based on scope.
4. Log the classification in `lh_control.journal_impact_classifications`.
5. Attach the impact level to the request manifest.

---

## 4.1 Dependency Impact Classification

Each affected dependency is additionally classified by impact type:

### 4.1.1 No Impact

**Definition:** The dependency is unaffected by the proposed change. The dependency does not reference the changed element. Its inputs, outputs, and behaviour remain identical.

**Action:** No further assessment required. Logging only.

### 4.1.2 Minor Impact

**Definition:** The dependency is affected in a superficial way that does not alter data, logic, or behaviour (display name changes, documentation updates, comment modifications).

**Action:** Note in the impact register. Update documentation. No testing or approval escalation required.

### 4.1.3 Significant Impact (Functional)

**Definition:** The dependency's behaviour changes in a way that alters outputs but does not break existing functionality (new data elements available, performance changes within thresholds, default value changes for optional parameters).

**Action:** Document in the impact register with expected output changes. Regression testing required per `/policies/regression-benchmark-harness.md`. Standard approval per `/policies/approval-matrix.md`.

### 4.1.4 Breaking Impact

**Definition:** The dependency will fail or produce incorrect results if the change is applied without modification (required columns removed or renamed, incompatible data type changes, join key alterations, business rule invalidation, API contract breakage).

**Action:** Document in the impact register with required remediation for each affected dependency. All affected dependencies must be updated as part of the same change. Full regression testing required. Elevated approval per `/policies/approval-matrix.md`. Remediation plan required before execution begins.

### 4.1.5 Classification Criteria

| Factor | Assessment |
|---|---|
| Schema dependency | Does the affected asset consume columns or types being changed? |
| Logic dependency | Does the affected asset's transformation logic depend on the changed behaviour? |
| Contract dependency | Does the change violate an existing data contract per `/policies/data-contracts-and-drift.md`? |
| Performance dependency | Could the change affect the performance profile of the dependent asset? |
| Consumer dependency | Does the affected asset serve end users or downstream consumers? |

---

## 5. Blast Radius Quantification

The blast radius is quantified on a four-level scale:

### 5.1 Isolated

**Definition:** The change affects only the target artefact. No other artefacts, data flows, or consumers are impacted. Zero downstream dependencies affected.

**Approval implication:** Standard approval per the artefact's environment and package size. No escalation required.

**Example:** Fixing a typo in a notebook comment. Adjusting an internal variable name that is not exposed in outputs.

### 5.2 Contained

**Definition:** The change affects the target artefact and a small number of directly connected dependencies within the same business domain. 1-5 downstream or lateral dependencies affected. No cross-domain or cross-customer impact.

**Approval implication:** Standard approval with impact report attached. Dependency owner notification required. All affected artefacts must be included in the same deployment manifest.

**Example:** Changing a column name in a silver table that is referenced by two gold tables and one semantic model, all within the sales domain.

### 5.3 Cross-Domain

**Definition:** The change affects artefacts across multiple business domains within the same customer engagement. 6 or more dependencies affected, or dependencies span 2+ business domains. Multiple delivery team members may need to coordinate.

**Approval implication:** Elevated approval required per `/policies/approval-matrix.md`. Design review at G1 is mandatory. Coordinated deployment plan required. All affected domain owners must be consulted.

**Example:** Changing the customer dimension table structure that is referenced by sales, finance, and marketing domains.

### 5.4 Cross-Project

**Definition:** The change affects shared assets used across multiple customer engagements, or requires changes to the team's shared patterns, templates, or policies.

**Approval implication:** Team lead approval required. Impact assessment must include all affected customers. Changes to shared assets follow the knowledge refresh lifecycle per `/policies/knowledge-refresh.md`. Customer isolation must be verified per `/policies/provenance-enforcement.md`.

**Example:** Updating a shared bronze ingestion pattern that is used across 5 customer engagements.

---

## 6. Blast Radius and Approval Matrix

| Blast Radius | Impact Type | Minimum Approval | Additional Requirements |
|---|---|---|---|
| Isolated | Any | Per environment default | Standard quality gates |
| Contained | Minor | Per environment default | Dependency owner notification |
| Contained | Significant | Per environment default | Regression testing |
| Contained | Breaking | Delivery lead | Coordinated deployment |
| Cross-Domain | Minor | Delivery lead | All domain owners notified |
| Cross-Domain | Significant | Delivery lead | Full regression, coordinated deployment |
| Cross-Domain | Breaking | Senior engineer | Design review, phased deployment plan |
| Cross-Project | Any impact | Team lead | Knowledge refresh, customer isolation verification |

All approvals follow the base requirements in `/policies/approval-matrix.md`. The blast radius adds additional requirements on top of the base.

---

## 7. Impact Assessment Procedure

### 7.1 Step-by-Step Process

1. **Describe the change** — Document the proposed change with specific details of what is being modified.
2. **Run dependency query** — Execute the dependency query per Section 3.
3. **Classify impacts** — For each affected dependency, classify the impact per Section 4.
4. **Quantify blast radius** — Determine the blast radius level per Section 5.
5. **Develop mitigation plan** — For significant and breaking impacts, document the required changes to each affected dependency.
6. **Estimate effort** — Determine the total effort including all dependency updates.
7. **Determine package size** — Reassess the service package size per `/policies/service-packaging-guardrails.md` based on the total scope.
8. **Prepare rollback plan** — Document the steps to reverse the change if issues arise.
9. **Obtain approval** — Submit the impact register for approval per Section 6.
10. **Plan deployment** — For contained and larger blast radii, develop a coordinated deployment plan respecting change windows per `/policies/change-windows-freeze.md`.
11. **Execute and verify** — Execute the change and all dependency updates, then run regression testing.

### 7.2 Impact Register Contents

| Field | Description |
|---|---|
| change_id | Unique identifier for the proposed change |
| change_description | Detailed description of the proposed change |
| change_initiator | Person or process proposing the change |
| dependency_map | Output of the dependency query |
| impact_classifications | Impact classification for each affected dependency |
| blast_radius | Quantified blast radius level |
| mitigation_plan | Required changes to each affected dependency |
| estimated_effort | Total effort including all dependency updates |
| approval_requirement | Required approval level based on blast radius and impact type |
| deployment_plan | Sequenced deployment plan for all affected artefacts |
| rollback_plan | Procedure to reverse the change if issues arise |

---

## 8. Quality Gate Integration

Impact assessment is part of quality gate G0 per `/policies/quality-gates.md`:

| Request Tier | Impact Analysis Requirement |
|---|---|
| Tier 1 | Impact analysis optional; recommended for changes to shared assets |
| Tier 2 | Impact analysis required; report must be attached to the request |
| Tier 3 | Impact analysis required; report must be reviewed and approved before planning begins |

- Every change request must include an impact assessment before transitioning from `received` to `triaged`.
- The blast radius informs the tier assignment during request analysis.
- Cross-domain and cross-project blast radii automatically escalate the request tier.
- Impact assessments are re-evaluated at G1 (design review) to confirm initial assessment accuracy.
- Impact analysis failure (inability to determine blast radius) blocks progression from `received` to `triaged`.

---

## 9. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/quality-gates.md` | Reference | Impact assessment is part of G0; re-evaluated at G1 |
| `/policies/approval-matrix.md` | Reference | Blast radius determines additional approval requirements |
| `/policies/regression-benchmark-harness.md` | Reference | Regression testing for significant and breaking impacts |
| `/policies/knowledge-refresh.md` | Reference | Cross-project changes trigger knowledge refresh |
| `/policies/provenance-enforcement.md` | Reference | Customer isolation verification for cross-project changes |
| `/policies/service-packaging-guardrails.md` | Reference | Package size reassessment based on total scope |
| `/policies/data-contracts-and-drift.md` | Reference | Schema changes assessed against active contracts |
| `/policies/control-plane.md` | Reference | State transitions based on impact assessment results |
| `/policies/change-windows-freeze.md` | Reference | Deployment scheduling based on blast radius |
| `/workflows/change-request.md` | Reference | Change request workflow includes impact assessment |

---

## 10. Relationship to Core Blueprint

This policy extends the **Quality Gates G0** principle of the core blueprint. The core blueprint establishes that request completeness is the first quality gate, including schema validity and required fields. This policy adds impact assessment as a core component of request completeness, ensuring that no change proceeds without a documented understanding of its downstream effects.

The blast radius quantification provides a shared vocabulary for discussing change scope and risk, enabling proportional governance — lightweight for isolated changes, rigorous for cross-project changes.

---

## 11. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.1.0 | 2026-03-25 | Fabric AI Dev Team | v3.3.2: Added operation-level impact classification (low/medium/high), mandatory high-impact operations list, impact classification procedure |
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
