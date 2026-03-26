# OMG Validation Checklist

> Quality checklist for the Onboarding & Modeling Gate (Stage -1).
> Policy: `policies/onboarding-modeling-gate.md` Section 6.4

---

## Artifact Completeness

- [ ] Mapping document generated and populated
- [ ] Dimensional model package generated (facts, dims, grain, relationships, SK strategy, unknown member)
- [ ] KPI / measures catalog generated with business definitions and calculation logic
- [ ] Star schema representation generated (ERD, table inventory, relationship matrix, conformed dim map)
- [ ] Approval package assembled with all four artifacts

---

## Mapping Document Validation

- [ ] All required fields populated per `schemas/omg-mapping-document.schema.yaml`
- [ ] Source tables reference valid profiled entities from source catalog
- [ ] Destination tables follow naming standards (`policies/naming-standards.md`)
- [ ] Transformation logic is non-empty for every mapping
- [ ] Grain context specified for every mapping
- [ ] Conformed dimension flags set correctly
- [ ] Default handling specified for every mapping
- [ ] If `source_layer = bronze`: Bronze→Silver AND Silver→Gold mappings present
- [ ] If `source_layer = silver`: Silver→Gold mappings present

---

## Dimensional Model Validation

- [ ] Every fact table has a grain statement
- [ ] Every fact table has at least one measure
- [ ] Every fact table has at least one FK to a dimension
- [ ] Every dimension has a business key defined
- [ ] Every dimension has a surrogate key of type `bigint`
- [ ] SCD type specified for every dimension
- [ ] Conformed dimensions identified with governance owner
- [ ] Unknown member handling strategy defined
- [ ] Surrogate key generation method specified
- [ ] No orphan dimensions (every dimension referenced by at least one fact)

---

## KPI Catalog Validation

- [ ] Every KPI has a unique `kpi_id`
- [ ] Every KPI has a `business_definition`
- [ ] Every KPI has `calculation_logic` (DAX or SQL)
- [ ] Every KPI has `aggregation_type`
- [ ] Every KPI has `dimensional_context` (at least one dimension)
- [ ] Every KPI has `grain_dependency` referencing a fact table
- [ ] Every KPI has `source_fields` populated
- [ ] Every KPI has `semantic_layer_target` specified
- [ ] Every KPI has an `owner`

---

## Star Schema Validation

- [ ] ERD diagram renders correctly (valid Mermaid syntax)
- [ ] Table inventory includes all facts and dimensions from dimensional model
- [ ] Relationship matrix matches dimensional model FK definitions
- [ ] All FK references resolve (no broken references)
- [ ] Conformed dimension map consistent with dimensional model

---

## Approval Package Validation

- [ ] Package ID follows format `OMG-{customer_id}-{seq}`
- [ ] Package version is valid semantic version
- [ ] `artifact_set_hash` matches computed SHA-256 of artifact hashes
- [ ] All four artifact types included in artifacts list
- [ ] Each artifact has a valid individual hash
- [ ] If superseding a prior version, `superseded_by` set on prior package

---

## Metadata Registration

- [ ] Mapping records written to `map_` domain
- [ ] Target catalog entries written to `tgt_` domain
- [ ] KPI definitions written to `rule_biz_` domain
- [ ] Lineage edges written to `lineage_` domain
- [ ] Approval package record written to `approval_` domain
- [ ] All artifacts registered in `artifact_` domain
- [ ] AI decisions logged in `ai_` domain

---

*Checklist: `templates/validation/gate_omg_review.md` v1.0.0*
