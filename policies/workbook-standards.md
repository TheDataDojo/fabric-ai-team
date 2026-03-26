# Workbook Standards Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All structured workbooks produced as delivery artefacts within customer engagements, including their creation, review, ingestion, and ongoing maintenance.

---

## 1. Purpose

This policy defines the six standard workbook types, their required structures, lifecycle management, and quality expectations. Workbooks are structured documents (typically Excel or equivalent tabular formats) that capture business knowledge, transformation logic, data quality rules, and approval records. They serve as the bridge between business stakeholders and technical implementation.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Workbook | A structured tabular document used to capture, validate, and communicate business or technical specifications |
| Workbook Template | A pre-defined workbook structure with headers, validation rules, and formatting stored in `/templates/docs/` |
| Ingestion | The process of parsing a completed workbook and converting its content into actionable technical artefacts |
| Workbook Owner | The person accountable for the accuracy and currency of a specific workbook instance |

---

## 3. Six Workbook Types

### 3.1 Mapping Workbook

**Purpose:** Defines source-to-target field mappings for data ingestion and transformation.

**Required sheets/sections:**

| Sheet | Contents |
|---|---|
| Source Inventory | Source system name, schema, table, column, data type, nullable flag, sample values |
| Target Inventory | Target lakehouse, schema, table, column, data type, nullable flag, business description |
| Field Mapping | Source column, target column, transformation rule, default value, mapping status |
| Lookup References | Reference tables used in mapping transformations |
| Change Log | Date, author, change description, affected mappings |

**Validation rules:**
- Every target column must have at least one source mapping or a documented default/derived rule.
- Data type compatibility must be confirmed between source and target.
- No orphan source columns — unmapped sources must be explicitly marked as excluded with a reason.

### 3.2 Business Rule Workbook

**Purpose:** Captures business logic that governs data transformation, filtering, enrichment, and derived calculations.

**Required sheets/sections:**

| Sheet | Contents |
|---|---|
| Rule Catalogue | Rule ID, name, description, category, priority, effective date |
| Rule Definitions | Rule ID, condition expression, action expression, exception handling |
| Rule Dependencies | Rule ID, depends-on rule IDs, execution order constraints |
| Test Scenarios | Rule ID, input values, expected output, pass/fail criteria |
| Change Log | Date, author, change description, affected rules |

**Validation rules:**
- Every rule must have at least one test scenario.
- Circular dependencies are prohibited; the dependency graph must be a directed acyclic graph.
- Rules with overlapping conditions must have explicit priority ordering.

### 3.3 Transformation Specification Workbook

**Purpose:** Documents the detailed transformation logic for each processing layer (bronze, silver, gold).

**Required sheets/sections:**

| Sheet | Contents |
|---|---|
| Layer Summary | Processing layer, source entities, target entities, processing mode (full/incremental), SLA |
| Transformation Steps | Step number, input, operation (filter/join/aggregate/derive/pivot), parameters, output |
| Join Specifications | Left entity, right entity, join type, join keys, cardinality expectation |
| Aggregation Specifications | Group-by columns, aggregate functions, filter conditions |
| Error Handling | Step number, error condition, handling action (skip/default/fail/log) |
| Change Log | Date, author, change description, affected steps |

**Validation rules:**
- Every transformation step must reference valid source columns from the mapping workbook.
- Join keys must exist in both entities with compatible data types.
- Aggregation specifications must define behaviour for null values.

### 3.4 Data Quality Rule Workbook

**Purpose:** Defines data quality checks to be executed during and after processing.

**Required sheets/sections:**

| Sheet | Contents |
|---|---|
| Rule Inventory | DQ Rule ID, name, category (completeness/accuracy/consistency/timeliness/uniqueness/validity), severity |
| Rule Definitions | DQ Rule ID, target entity, target column, check expression, threshold, action on failure |
| Baseline Metrics | Entity, column, metric name, baseline value, acceptable range, measurement date |
| Exception Catalogue | Exception ID, DQ Rule ID, reason, approved by, expiry date |
| Change Log | Date, author, change description, affected rules |

**Validation rules:**
- Every entity in the target schema must have at least one completeness and one validity check.
- Severity levels must be one of: critical, major, minor, informational.
- Exceptions must have an expiry date no more than 90 days from approval.

### 3.5 Business Glossary Workbook

**Purpose:** Provides a controlled vocabulary of business terms, definitions, and their mapping to technical entities.

**Required sheets/sections:**

| Sheet | Contents |
|---|---|
| Term Catalogue | Term ID, business term, definition, domain, data steward, status (active/draft/deprecated) |
| Technical Mapping | Term ID, lakehouse, schema, table, column, notes |
| Synonyms | Term ID, synonym, context where synonym is used |
| Hierarchies | Parent term ID, child term ID, relationship type |
| Change Log | Date, author, change description, affected terms |

**Validation rules:**
- Every term must have a unique, non-empty definition.
- Technical mappings must reference valid entities from the mapping workbook.
- Deprecated terms must reference their successor term.

### 3.6 Signoff Tracker Workbook

**Purpose:** Records formal approval and signoff decisions throughout the delivery lifecycle.

**Required sheets/sections:**

| Sheet | Contents |
|---|---|
| Signoff Register | Signoff ID, artefact name, artefact type, milestone, required approver role, status |
| Approval Records | Signoff ID, approver name, decision (approved/rejected/conditional), date, conditions |
| Condition Tracking | Signoff ID, condition description, resolution status, resolution date, resolved by |
| Escalation Log | Signoff ID, escalation reason, escalated to, escalation date, resolution |
| Change Log | Date, author, change description |

**Validation rules:**
- Every artefact requiring approval per `/policies/approval-matrix.md` must have a corresponding signoff entry.
- Conditional approvals must have all conditions tracked and resolved before the artefact advances to `ready_for_delivery`.
- Rejected signoffs must include a reason and trigger a return to `planned` state.

---

## 4. Workbook Lifecycle

### 4.1 Phase 1 — Generate

1. The appropriate workbook template is retrieved from `/templates/docs/`.
2. The template is instantiated with customer-specific context from `customers/{customer}/context.yaml`.
3. Pre-populated fields (entity names, column lists, known mappings) are filled from the environment scout output.
4. The workbook is saved following the naming convention defined in Section 5.
5. The workbook enters `received` state in the control plane.

### 4.2 Phase 2 — Review

1. The generated workbook is delivered to the designated business stakeholder or data steward.
2. The stakeholder reviews, corrects, and completes all sections.
3. Review comments and questions are captured in the workbook's change log.
4. The workbook is returned with a review status: approved, approved with changes, or rejected.
5. If rejected, the workbook returns to the Generate phase with documented feedback.
6. The workbook transitions to `awaiting_approval` state during review and to `planned` upon completion.

### 4.3 Phase 3 — Ingest

1. The approved workbook is parsed by the system to extract structured data.
2. Mapping workbooks generate source-to-target configuration objects.
3. Business rule workbooks generate rule execution specifications.
4. Transformation spec workbooks generate notebook parameters and step definitions.
5. DQ rule workbooks generate validation check configurations.
6. Business glossary entries update the customer's term catalogue.
7. Signoff tracker entries update the approval records in the control plane.
8. Ingestion results are validated against the workbook schemas in `/schemas/`.
9. The workbook transitions to `executing` state during ingestion.

### 4.4 Phase 4 — Update

1. When source systems, business rules, or requirements change, the relevant workbook is retrieved.
2. Changes are recorded in the change log with date, author, and affected sections.
3. The updated workbook re-enters the Review phase for stakeholder confirmation.
4. Re-ingestion occurs only for the changed sections, preserving unchanged configurations.
5. Version history is maintained; previous versions are archived, not overwritten.
6. Updates follow the change request workflow per `/workflows/change-request.md`.

---

## 5. Naming Convention

All workbooks follow the naming pattern:

```
wb_{type}_{customer}_{domain}_{version}.xlsx
```

| Component | Values |
|---|---|
| type | `mapping`, `bizrule`, `transform`, `dqrule`, `glossary`, `signoff` |
| customer | Customer short code from context file |
| domain | Business domain (e.g., `sales`, `finance`, `hr`) |
| version | Semantic version `v1_0`, `v1_1`, `v2_0` |

Examples:
- `wb_mapping_contoso_sales_v1_0.xlsx`
- `wb_dqrule_contoso_finance_v2_1.xlsx`
- `wb_signoff_contoso_sales_v1_0.xlsx`

---

## 6. Quality Requirements

### 6.1 Completeness

- All required sheets must be present with no empty required columns.
- The change log must have at least one entry (the initial creation record).
- Every sheet must have column headers matching the template exactly.

### 6.2 Consistency

- Cross-references between workbooks must resolve correctly (e.g., a DQ rule referencing a column must match the mapping workbook).
- Terminology must align with the business glossary workbook for the same customer and domain.
- Data types must be consistent across mapping, transformation, and DQ rule workbooks.

### 6.3 Traceability

- Every field mapping must trace from source through transformation to target.
- Every business rule must trace to at least one transformation step or DQ check.
- Every signoff must trace to a specific deliverable artefact.

### 6.4 Gate Integration

Workbook quality is checked at the following gates per `/policies/quality-gates.md`:
- **G0** — Workbook schema validation (required sheets and columns present).
- **G1** — Cross-reference consistency check across related workbooks.
- **G3** — Ingested workbook content validated against actual data.
- **G4** — Documentation completeness including change log currency.

---

## 7. Storage and Access

- Workbooks are stored in the customer's designated workspace.
- Access follows the three-tier permissions model per `/policies/security-and-governance.md`.
- Workbooks containing sensitive field names or sample data follow the data classification rules per `/policies/compliance-governance-controls.md`.
- Archived versions are retained for the duration of the customer engagement plus 90 days.

---

## 8. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/approval-matrix.md` | Reference | Signoff tracker aligns with approval requirements |
| `/policies/quality-gates.md` | Reference | Workbook quality checked at G0, G1, G3, G4 |
| `/policies/naming-standards.md` | Reference | Workbook naming convention compliance |
| `/policies/compliance-governance-controls.md` | Reference | Data classification for workbook content |
| `/policies/change-impact-blast-radius.md` | Reference | Workbook updates trigger impact assessment |
| `/workflows/change-request.md` | Reference | Workbook updates follow change request workflow |
| `/templates/docs/` | Source | Workbook templates |
| `/schemas/` | Reference | Schema validation for ingested content |

---

## 9. Relationship to Core Blueprint

This policy extends the **Artefact-Centric Delivery** principle of the core blueprint. The core blueprint establishes that structured artefacts are the primary medium for capturing, validating, and communicating business requirements. This policy provides the specific workbook types, their structures, and lifecycle management that operationalise artefact-centric delivery for business stakeholder collaboration.

Workbooks serve as the formal interface between business knowledge holders and technical implementation. They ensure that no transformation, mapping, or quality rule is implemented without documented, reviewed, and approved business input.

---

## 10. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
