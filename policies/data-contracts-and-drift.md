# Data Contracts and Drift Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All data interfaces between processing layers, source systems, and downstream consumers within customer engagements.

---

## 1. Purpose

This policy defines the structure of data contracts, the classification of schema drift, and the detection and remediation procedures that protect data pipelines from unexpected structural changes. Data contracts are the formal agreements that govern the shape, semantics, and quality expectations of data at each interface boundary.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Data Contract | A versioned specification defining the schema, semantics, quality thresholds, and SLA for a data interface |
| Schema Drift | Any deviation between the observed schema of incoming data and the schema defined in the active data contract |
| Contract Owner | The person or team accountable for maintaining and evolving a specific data contract |
| Interface Boundary | A point where data crosses between systems, layers, or consumers (e.g., source-to-bronze, silver-to-gold, gold-to-semantic-model) |
| Drift Event | A recorded instance of schema drift with classification, impact assessment, and resolution status |

---

## 3. Contract Structure

Every data contract contains the following sections:

### 3.1 Contract Header

| Field | Description | Required |
|---|---|---|
| contract_id | Unique identifier following pattern `dc_{source}_{target}_{domain}` | Yes |
| version | Semantic version of the contract | Yes |
| effective_date | Date the contract version becomes active | Yes |
| contract_owner | Person or role responsible for this contract | Yes |
| source_system | Name and version of the data source | Yes |
| target_layer | Target processing layer (bronze, silver, gold) | Yes |
| refresh_frequency | Expected data delivery cadence | Yes |
| sla_freshness | Maximum acceptable data age | Yes |

### 3.2 Schema Specification

| Field | Description | Required |
|---|---|---|
| column_name | Name of the column | Yes |
| data_type | Expected data type (string, integer, decimal, date, timestamp, boolean) | Yes |
| nullable | Whether null values are permitted | Yes |
| primary_key | Whether this column is part of the primary key | Yes |
| foreign_key_ref | Reference to related contract and column if applicable | No |
| business_description | Plain-language description of the column's meaning | Yes |
| valid_values | Enumeration or range of acceptable values | No |
| default_value | Value to apply when source provides null and nullable is false | No |

### 3.3 Quality Thresholds

| Metric | Description | Required |
|---|---|---|
| completeness_minimum | Minimum percentage of non-null values for required columns | Yes |
| uniqueness_requirement | Columns that must contain unique values | Yes |
| referential_integrity | Foreign key relationships that must resolve | Yes |
| row_count_range | Expected minimum and maximum row counts per delivery | Yes |
| freshness_maximum | Maximum age of data at point of consumption | Yes |

### 3.4 Evolution Rules

| Field | Description | Required |
|---|---|---|
| allowed_drift_types | Which drift classifications are auto-remediated vs. require intervention | Yes |
| notification_contacts | People or channels notified on drift detection | Yes |
| breaking_change_process | Reference to change management procedure for breaking changes | Yes |
| deprecation_notice_period | Minimum notice before a column or table is removed | Yes |

---

## 4. Four Drift Classifications

### 4.1 Additive Non-Breaking

**Definition:** New columns, new tables, or new enum values appear in the source that do not exist in the current contract.

**Characteristics:**
- Existing columns, types, and semantics are unchanged.
- No downstream consumer is affected by the addition.
- Data quality thresholds for existing fields remain met.

**Response:**
- Automated detection logs the drift event.
- The new elements are quarantined (captured but not propagated to downstream layers).
- A contract update proposal is generated for review during the next standard change window.
- No blocking action is required; processing continues normally.
- State remains `executing` — no state transition triggered.

### 4.2 Modification Non-Breaking

**Definition:** An existing column changes in a way that is backward-compatible (e.g., widening a VARCHAR from 50 to 100, adding a new valid value to a controlled enumeration).

**Characteristics:**
- Existing data remains valid under the new definition.
- No downstream transformation logic is invalidated.
- Data quality thresholds continue to pass.

**Response:**
- Automated detection logs the drift event.
- The modification is noted and a contract update proposal is generated.
- Processing continues with the wider tolerance.
- A review is scheduled within the standard monthly cadence.
- State remains `executing` — no state transition triggered.

### 4.3 Modification Breaking

**Definition:** An existing column changes in a way that is not backward-compatible (e.g., data type change from string to integer, column rename, narrowing a VARCHAR that truncates existing data, changing column semantics).

**Characteristics:**
- Existing transformation logic may produce errors or incorrect results.
- Downstream consumers may receive unexpected data.
- Data quality thresholds may fail.

**Response:**
- Automated detection logs the drift event as a blocking issue.
- Processing halts for the affected entity; the work item transitions to `blocked` state.
- An incident is raised per `/policies/incident-sre-mode.md` at SEV-3 or higher depending on impact.
- The contract owner is notified immediately.
- A remediation plan is required before processing resumes, including contract update, transformation adjustment, and regression testing.
- Approval is required per `/policies/approval-matrix.md` before the updated contract is activated.

### 4.4 Destructive Breaking

**Definition:** A column is removed, a table is dropped, or the source system stops delivering data entirely.

**Characteristics:**
- Data loss or gap in the target layer.
- Downstream consumers lose access to expected fields.
- Semantic models and reports may break.

**Response:**
- Automated detection logs the drift event as a critical blocking issue.
- Processing halts for the affected entity; the work item transitions to `blocked` state.
- An incident is raised per `/policies/incident-sre-mode.md` at SEV-2 or SEV-1 depending on scope.
- The contract owner and customer stakeholder are notified immediately.
- Root cause analysis is initiated to determine whether the removal was intentional or accidental.
- If intentional: a contract deprecation process is initiated with impact assessment per `/policies/change-impact-blast-radius.md`.
- If accidental: the source system team is engaged to restore the missing elements.
- No processing resumes until the situation is resolved and approved.

---

## 5. Pre-Silver Contract Validation Gate

### 5.0 Mandatory Pre-Transformation Validation

**Every Bronze-to-Silver transformation MUST execute a contract validation step BEFORE applying any transformation logic.** This is a hard gate — transformation does not begin until the incoming data is validated against the active contract.

#### 5.0.1 Validation Sequence

```
1. Load active contract for the entity (from customers/{customer}/contracts/ or lh_control metadata)
2. Read incoming bronze data schema (not the data — schema only)
3. Execute schema comparison (Section 5.1)
4. Execute volume/freshness pre-checks (row count range, data age)
5. Classify any drift detected (Section 4)
6. Apply failure behaviour (Section 5.0.2)
7. If PASS: proceed to transformation
8. Log contract validation result to lh_control.journal_contract_validations
```

#### 5.0.2 Failure Behaviours

| Drift Classification | Failure Behaviour | State Impact |
|---|---|---|
| Additive non-breaking | **Flag** — log drift event, continue transformation, quarantine new columns | No state change |
| Modification non-breaking | **Flag** — log drift event, continue with wider tolerance | No state change |
| Modification breaking | **Reject** — halt transformation, log rejection, raise incident | Transition to `blocked` |
| Destructive breaking | **Reject** — halt transformation, log rejection, raise SEV-2+ incident | Transition to `blocked` |
| Volume outside range | **Quarantine** — write data to quarantine table `_quarantine_{entity}`, do not merge to silver | Transition to `qa_failed` |
| Freshness SLA breach | **Flag** — log warning, continue transformation with staleness marker | No state change |

#### 5.0.3 Quarantine Table Convention

Quarantined data is written to `{silver_lakehouse}._quarantine_{entity}` with additional columns:
- `_quarantine_reason` — description of the validation failure
- `_quarantine_timestamp` — UTC timestamp of quarantine
- `_contract_version` — version of the contract that was violated
- `_batch_id` — batch identifier for traceability

Quarantined data is reviewed by the operator before release or deletion.

#### 5.0.4 Contract Validation Result Schema

Every validation produces a structured result per `/schemas/contract-validation-result.schema.yaml`. Results are written to `lh_control.journal_contract_validations`.

#### 5.0.5 Contract Storage and Versioning

- Active contracts are stored in `customers/{customer}/contracts/{contract_id}.yaml`
- Contract versions are immutable once activated
- Only one version per entity per layer may be `active` at any time
- Contracts are registered in `lh_control.tgt_data_contracts` with version, status, and effective_date
- Contract changes follow semantic versioning (Section 7)

---

## 5. Detection Mechanisms

### 5.1 Pre-Load Schema Comparison

Before data is written to any lakehouse table, the incoming schema is compared against the active contract:

1. Column names are compared (case-insensitive, order-independent).
2. Data types are compared with compatibility rules (e.g., int32 to int64 is non-breaking).
3. Nullable flags are compared.
4. New columns are identified.
5. Missing columns are identified.
6. Type changes are classified per Section 4.

### 5.2 Post-Load Quality Validation

After data is loaded, quality thresholds from the contract are validated:

1. Row counts are compared against the expected range.
2. Completeness is measured for all required columns.
3. Uniqueness constraints are verified.
4. Referential integrity checks run against related contracts.
5. Freshness is calculated from the data timestamp to current time.

### 5.3 Continuous Monitoring

For recurring data deliveries:

1. Statistical profiles are maintained for key columns (distribution, cardinality, min/max).
2. Significant deviations from historical profiles trigger a drift investigation even if schema checks pass.
3. Trend analysis identifies gradual drift that may indicate an upstream change.

---

## 6. Remediation Procedures

### 6.1 Non-Breaking Drift Remediation

1. Generate a contract update proposal with the observed changes.
2. Schedule review within the standard change window per `/policies/change-windows-freeze.md`.
3. If approved, update the contract version with a minor version increment.
4. Propagate quarantined elements to downstream layers if approved.
5. Update transformation logic if needed (no approval escalation required).
6. Run regression tests per `/policies/regression-benchmark-harness.md` to confirm no side effects.

### 6.2 Breaking Drift Remediation

1. Halt processing for the affected entity.
2. Notify the contract owner, customer stakeholder, and relevant delivery team members.
3. Conduct root cause analysis to determine the source and intent of the change.
4. Develop a remediation plan including: contract update, transformation logic changes, downstream impact assessment, test plan.
5. Submit the remediation plan for approval per `/policies/approval-matrix.md`.
6. Execute the approved remediation.
7. Run full regression tests per `/policies/regression-benchmark-harness.md`.
8. Resume processing after all quality gates pass.
9. Update the contract with a major version increment.
10. Publish a change notice to all downstream consumers.

---

## 7. Contract Versioning

Contracts follow semantic versioning:

| Change Type | Version Impact | Example |
|---|---|---|
| Additive non-breaking | Patch increment (1.0.0 to 1.0.1) | New optional column added |
| Modification non-breaking | Minor increment (1.0.0 to 1.1.0) | Column widened |
| Modification breaking | Major increment (1.0.0 to 2.0.0) | Column type changed |
| Destructive breaking | Major increment (1.0.0 to 2.0.0) | Column removed |

Previous contract versions are archived and retained for the duration of the engagement. Active contracts are stored in `customers/{customer}/contracts/`.

---

## 8. Contract Lifecycle

| Stage | Description |
|---|---|
| Draft | Contract is being authored; not yet enforced |
| Active | Contract is enforced; drift detection runs against it |
| Deprecated | Contract is superseded; a successor version is active; retained for reference |
| Archived | Contract is no longer referenced; retained for audit purposes |

Only one version of a contract may be in `Active` stage at any time for a given interface boundary.

---

## 9. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/quality-gates.md` | Reference | Contract validation is part of G3 data validation gate |
| `/policies/approval-matrix.md` | Reference | Breaking drift remediation requires approval |
| `/policies/incident-sre-mode.md` | Reference | Breaking and destructive drift raise incidents |
| `/policies/change-impact-blast-radius.md` | Reference | Destructive drift triggers blast radius analysis |
| `/policies/change-windows-freeze.md` | Reference | Non-breaking remediation scheduled within change windows |
| `/policies/regression-benchmark-harness.md` | Reference | Remediation validated through regression testing |
| `/policies/control-plane.md` | Reference | Drift events trigger state transitions |
| `/schemas/pipeline.schema.yaml` | Reference | Contract definitions validated against pipeline schema |

---

## 10. Relationship to Core Blueprint

This policy extends the **Quality Gates G3** principle of the core blueprint. The core blueprint establishes that data validation is a mandatory gate before delivery. This policy provides the contract structure and drift classification framework that makes G3 validation concrete and actionable.

Data contracts formalise the implicit assumptions about data shape and quality that exist at every interface boundary. By classifying drift into four categories with distinct response procedures, this policy ensures that non-breaking changes flow smoothly while breaking changes receive appropriate investigation and remediation.

---

## 11. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.1.0 | 2026-03-25 | Fabric AI Dev Team | v3.3.2: Added Section 5.0 — mandatory pre-Silver contract validation gate with reject/quarantine/flag failure behaviours, quarantine table convention, and contract storage requirements |
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
