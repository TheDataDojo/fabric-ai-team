# Provenance Enforcement Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All generated artefacts across all customer engagements and the shared pattern library.

---

## 1. Purpose

This policy defines the provenance metadata requirements for all generated artefacts, cross-customer validation rules, and the pattern abstraction process. It ensures absolute customer isolation at the artefact level and prevents cross-customer data contamination. Every artefact must carry traceable provenance metadata, and every promotion to shared assets must pass rigorous abstraction verification.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Provenance | The documented origin, ownership, and lineage of an artefact |
| Provenance Metadata | Structured fields embedded in every artefact identifying its customer, project, and creation context |
| Cross-Customer Contamination | The presence of one customer's data, references, or identifiers in another customer's artefacts |
| Pattern Abstraction | The process of removing all customer-identifying information from an artefact before promoting it to the shared pattern library |
| Provenance Violation | A detected breach of customer isolation at the artefact level |

---

## 3. Provenance Metadata Fields

Every generated artefact must carry the following provenance metadata:

| Field | Description | Format | Required |
|---|---|---|---|
| customer_id | Unique identifier of the owning customer | String, matching customer context file | Yes |
| project_id | Unique identifier of the project within the customer engagement | String, format `prj_{customer}_{name}` | Yes |
| request_id | Unique identifier of the originating request | String, format `req_{sequential_id}` | Yes |
| capability | The skill or capability that generated the artefact | String, matching a skill file name | Yes |
| timestamp | UTC timestamp of artefact generation | ISO 8601 datetime | Yes |
| version | Semantic version of the artefact | SemVer format (major.minor.patch) | Yes |
| environment | Target environment (dev, test, prod) | String | Yes |
| author | Identity that created the artefact (agent service principal or human) | String | Yes |

### 3.1 Metadata Placement

Provenance metadata is embedded in artefacts according to their type:

| Artefact Type | Metadata Location |
|---|---|
| Notebooks | Metadata header cell (first cell, JSON comment block) |
| Pipelines | Pipeline JSON metadata section |
| SQL scripts | Header comment block |
| Semantic models | Model metadata annotations |
| Data contracts | Contract header fields per `/policies/data-contracts-and-drift.md` |
| Documentation | YAML front matter |
| Configuration files | Top-level metadata section |
| Workbooks | Metadata sheet per `/policies/workbook-standards.md` |

### 3.2 Shared Asset Metadata

Artefacts in the shared pattern library carry different provenance:

| Field | Description | Required |
|---|---|---|
| registry_id | Registry entry identifier per `/policies/model-pattern-registry.md` | Yes |
| version | Semantic version of the shared asset | Yes |
| abstraction_date | Date customer-specific content was removed | Yes |
| abstraction_verifier | Identity that verified the abstraction | Yes |
| source_customer | Removed — must not be present | Must be absent |

---

## 4. Cross-Customer Validation

At every quality gate (G0 through G5), all artefacts are checked for provenance integrity:

### 4.1 Validation Checks

| Check | Description | Gates |
|---|---|---|
| Ownership verification | Every artefact's customer_id matches the current request's customer_id | G0, G2, G5 |
| Project consistency | Every artefact's project_id matches the current request's project_id | G0, G2, G5 |
| No foreign references | No artefact contains hardcoded references to another customer's workspace, lakehouse, or data | G2 |
| No foreign data | No artefact contains sample data, test data, or embedded data from another customer | G2, G3 |
| No foreign credentials | No artefact contains connection strings, service principal IDs, or access tokens from another customer | G2, G5 |
| No customer leakage in shared assets | Shared patterns contain no customer-identifying information | G2 (during pattern promotion) |

### 4.2 Validation Scope

- Validation covers all artefacts in the release manifest, not just newly created ones.
- Validation is automated and runs as part of the quality gate checklist per `/policies/quality-gates.md`.
- Manual review is required for G5 validation of confidential and restricted data per `/policies/compliance-governance-controls.md`.

### 4.3 Automated Scanning

The automated provenance scanner checks for:

| Scan Target | Detection Method |
|---|---|
| Customer identifiers | Pattern matching against all known customer_id values |
| Workspace names | Pattern matching against all known workspace names across customers |
| Lakehouse names | Pattern matching for customer-specific lakehouse names |
| Connection strings | Pattern matching for connection string formats |
| Service principal IDs | Pattern matching for GUID formats in connection contexts |
| Hardcoded paths | Pattern matching for customer-specific file and table paths |
| Sample data | Comparison of embedded data against known customer data patterns |

---

## 5. Pattern Abstraction Process

When a customer-specific solution is promoted to the shared pattern library, all customer-identifying information must be removed:

### 5.1 Abstraction Steps

| Step | Action | Verification |
|---|---|---|
| 1 | Remove all provenance metadata fields (customer_id, project_id, request_id) | Automated scan confirms no customer identifiers |
| 2 | Replace customer-specific names with generic placeholders (e.g., `{customer}`, `{domain}`) | Manual review confirms no customer names in code, comments, or documentation |
| 3 | Remove customer-specific data references (table names, column names, business terms) | Automated scan confirms no customer-specific references |
| 4 | Replace customer-specific configuration with parameterised variables | Review confirms all config is parameterised |
| 5 | Remove or generalise customer-specific business logic | Review confirms logic is domain-agnostic or clearly parameterised |
| 6 | Remove any embedded sample data that originated from the customer | Scan confirms no customer data embedded in the artefact |
| 7 | Add shared asset provenance metadata (registry_id, version, abstraction_date, abstraction_verifier) | Metadata present and correctly formatted |

### 5.2 Abstraction Verification

The abstracted pattern must pass the following verification before promotion to the registry per `/policies/model-pattern-registry.md`:

1. **Automated provenance scan** returns zero customer identifiers across all known customers.
2. **Independent peer review** by a reviewer who was not involved in the original customer engagement confirms customer-agnosticism.
3. **Clean deployment test** — the pattern is deployable in a clean environment with no customer-specific dependencies.
4. **Operator approval** per `/policies/approval-matrix.md` is obtained for the promotion.

### 5.3 Abstraction Documentation

The abstraction process produces a record:

| Field | Description |
|---|---|
| abstraction_id | Unique identifier for the abstraction event |
| source_artefact | Reference to the original customer-specific artefact |
| target_registry_entry | Reference to the promoted registry entry |
| elements_removed | List of customer-specific elements that were removed or replaced |
| elements_generalised | List of elements that were parameterised |
| verifier | Identity of the independent reviewer |
| verification_date | Date the abstraction was verified |
| scan_results | Results of the automated provenance scan |

---

## 6. Provenance Violation Response

Cross-customer provenance contamination is treated as a security incident:

### 6.1 Violation Classification

| Violation Type | Severity | Description |
|---|---|---|
| Foreign customer_id in artefact | Critical | An artefact contains provenance metadata from a different customer |
| Foreign data reference | Critical | An artefact references data objects belonging to another customer |
| Foreign credential | Critical | An artefact contains connection information for another customer's resources |
| Incomplete abstraction | High | A shared pattern retains customer-identifying information |
| Missing provenance | Medium | An artefact is missing required provenance metadata fields |

### 6.2 Critical Violation Response

1. **Halt operations** — All executing requests for the affected customers are immediately paused. Work items transition to `blocked` with reason code `provenance_violation`.
2. **Notify** — Operator and Tenant-Admin are notified immediately.
3. **Investigate** — Determine the scope of contamination: which artefacts, which customers, which data.
4. **Contain** — Isolate all affected artefacts. Remove contaminated artefacts from target environments.
5. **Remediate** — Correct the contamination. Regenerate affected artefacts with proper provenance.
6. **Verify** — Run the full provenance scan against all artefacts for affected customers.
7. **Resume** — Operations resume only after investigation is complete and remediation is verified.
8. **Post-incident review** — Mandatory per `/policies/incident-sre-mode.md` within 3 business days.

### 6.3 High Violation Response

1. The affected shared pattern is immediately removed from the active registry.
2. Operator is notified.
3. All instantiations of the affected pattern are reviewed for contamination.
4. The pattern is corrected through the abstraction process and re-verified.
5. Re-promotion follows the standard approval process per `/policies/approval-matrix.md`.

### 6.4 Medium Violation Response

1. The affected artefact is flagged for correction.
2. Missing provenance metadata is populated.
3. The artefact must pass provenance validation before the next quality gate.

---

## 7. Provenance in the Delivery Lifecycle

| State | Provenance Requirement |
|---|---|
| `received` | Request provenance (customer_id, request_id) established |
| `triaged` | Project_id confirmed from customer context |
| `executing` | All generated artefacts carry full provenance metadata |
| `qa_failed` | Provenance scan failure documented with violation details |
| `ready_for_delivery` | G5 provenance validation passed |
| `delivered` | Provenance metadata immutable; archived with delivery |
| `closed` | Provenance records retained per retention policy |

---

## 8. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/quality-gates.md` | Reference | Provenance validation at every quality gate |
| `/policies/compliance-governance-controls.md` | Reference | Enhanced validation for confidential and restricted data |
| `/policies/model-pattern-registry.md` | Reference | Abstraction process for pattern promotion |
| `/policies/incident-sre-mode.md` | Reference | Critical violation response as incident |
| `/policies/approval-matrix.md` | Reference | Approval for pattern promotion |
| `/policies/security-and-governance.md` | Reference | Customer isolation principles |
| `/policies/customer-portability-exit.md` | Reference | Provenance handling during exit |
| `/policies/knowledge-refresh.md` | Reference | Abstracted patterns subject to knowledge refresh |
| `/policies/control-plane.md` | Reference | State transitions during violation response |

---

## 9. Relationship to Core Blueprint

This policy extends the **Customer Isolation** principle of the core blueprint. The core blueprint establishes that customer isolation is absolute and that no cross-customer reading or writing is permitted. This policy implements isolation at the artefact provenance level with automated validation at every quality gate.

The pattern abstraction process enables the team to learn from customer engagements and build shared reusable assets while maintaining absolute customer isolation. By requiring rigorous abstraction verification before any customer-originated solution enters the shared library, this policy ensures that the benefits of cross-engagement learning do not compromise customer data privacy.

---

## 10. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
