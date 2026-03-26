# Customer Portability and Exit Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All customer exit procedures, data portability packages, and engagement closure activities.

---

## 1. Purpose

This policy defines the seven exit packages, portability principles, exit-at-onboarding preparation, the 10-day delivery target for exit execution, and the rehydration test requirement. It ensures that every customer can leave the engagement with a complete, self-sufficient set of artefacts and documentation, with no lock-in to the AI Fabric Dev Team's tooling or processes.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Exit Package | A structured collection of artefacts, documentation, and data delivered to a customer upon engagement conclusion |
| Portability | The ability of all delivered artefacts to function independently of the AI Fabric Dev Team's infrastructure and processes |
| Exit-at-Onboarding | The practice of preparing exit artefacts from the beginning of the engagement rather than only at conclusion |
| Rehydration Test | A validation exercise confirming that the exit package can be used to rebuild the customer's environment from scratch |
| Knowledge Transfer | The structured handover of operational knowledge from the delivery team to the customer's team |

---

## 3. Portability Principles

### 3.1 No Lock-In

Every artefact delivered to a customer must be:

| Principle | Requirement |
|---|---|
| Self-contained | Functions without any dependency on the AI Fabric Dev Team's shared assets, patterns, or infrastructure |
| Standards-based | Uses Microsoft Fabric native formats and APIs; no proprietary tooling required |
| Documented | Includes sufficient documentation for a competent Fabric engineer to understand, modify, and extend |
| Transferable | Can be handed to any other team or vendor for continued operation |

### 3.2 Exit-at-Onboarding Rule

Exit preparation begins at customer onboarding, not at engagement conclusion:

| Onboarding Activity | Exit Preparation |
|---|---|
| Workspace creation | Document workspace configuration for reproduction |
| Lakehouse setup | Record schema definitions in version-controlled format |
| Notebook development | Ensure all notebooks are self-contained with inline documentation |
| Pipeline configuration | Export pipeline definitions in portable JSON format |
| Semantic model creation | Document model structure, relationships, and DAX measures |
| Access configuration | Record all permission grants and identity assignments |
| Data contract establishment | Archive contract definitions in the exit package directory |

The exit package directory is created at onboarding:

```
customers/{customer}/exit-package/
  ├── README.md
  ├── code/
  ├── configuration/
  ├── metadata/
  ├── documentation/
  ├── models/
  ├── knowledge-transfer/
  └── rebuild/
```

### 3.3 Continuous Exit Readiness

Throughout the engagement, exit package artefacts are kept current:
- Every delivered artefact has a copy or reference in the exit package directory.
- Documentation is updated as part of each delivery cycle, not deferred.
- Configuration changes are reflected in the exit package within the same delivery cycle.
- The exit pack is never more than one delivery behind the current state.
- Exit readiness is reviewed quarterly as part of the engagement health check.

---

## 4. Seven Exit Packages

### 4.1 Package 1 — Code Package

| Attribute | Value |
|---|---|
| **Contents** | All notebooks (PySpark, SQL), pipeline definitions, stored procedures, SQL scripts, custom functions |
| **Format** | Source files in repository structure; pipeline JSON exports |
| **Completeness check** | Every artefact in the release manifest has a corresponding entry in the code package |

### 4.2 Package 2 — Configuration Package

| Attribute | Value |
|---|---|
| **Contents** | Pipeline parameters, connection configurations (secrets redacted, connection patterns documented), workspace settings, environment variables, capacity configurations |
| **Format** | YAML/JSON configuration files with environment substitution markers |
| **Completeness check** | Every environment-specific value has a documented substitution variable |

### 4.3 Package 3 — Metadata Package

| Attribute | Value |
|---|---|
| **Contents** | Complete lakehouse metadata export including all domains (mapping, business rules, transformation, quality rules, glossary, contracts, baselines, lineage) |
| **Format** | Delta table exports or Parquet files with schema documentation |
| **Completeness check** | All lakehouse domains are exported; row counts validated against source |

### 4.4 Package 4 — Documentation Package

| Attribute | Value |
|---|---|
| **Contents** | All solution design documents, data dictionaries, architecture overview, data flow diagrams, runbooks, workbooks |
| **Format** | Markdown files, Excel workbooks, diagrams |
| **Completeness check** | Every artefact has corresponding documentation per `/policies/documentation-standards.md` |

### 4.5 Package 5 — Model Package

| Attribute | Value |
|---|---|
| **Contents** | Semantic model definitions (TMDL/TMSL), DAX measures, relationship schemas, calculation groups, display folders |
| **Format** | TMDL files in repository structure; TMSL JSON exports |
| **Completeness check** | Model definitions can be deployed to create a functional semantic model |

### 4.6 Package 6 — Knowledge Transfer Package

| Attribute | Value |
|---|---|
| **Contents** | Training materials, walkthrough guides, recorded sessions (if available), FAQ documents, operational procedures, known-error database extracts |
| **Format** | Markdown guides, slide decks |
| **Completeness check** | Covers all delivered capabilities; reviewed by customer representative |

### 4.7 Package 7 — Rebuild Package

| Attribute | Value |
|---|---|
| **Contents** | Rehydration runbook, environment specifications (workspace layout, capacity requirements, connection requirements), deployment sequence, regression baselines, access register |
| **Format** | Markdown runbook with step-by-step procedures; YAML environment specifications |
| **Completeness check** | Validated through a rehydration test per `/policies/cicd-promotion-rehydration.md` |

---

## 5. Exit Execution

### 5.1 Ten-Day Delivery Target

The complete exit package must be assembled, validated, and delivered within 10 business days of exit initiation.

| Day | Activity |
|---|---|
| 1-2 | Exit package audit — verify all seven packages are current and complete |
| 3-4 | Gap remediation — create or update any missing artefacts |
| 5-6 | Rehydration test — validate the exit package per Section 6 |
| 7-8 | Knowledge transfer sessions — deliver operational handover to customer team |
| 9 | Final review — customer reviews and confirms completeness |
| 10 | Formal handover — exit package delivered, access transition initiated |

### 5.2 Exit Initiation

Exit is initiated when:
- Customer requests engagement conclusion.
- Engagement contract reaches its defined end date.
- Mutual agreement to conclude the engagement.

Upon exit initiation:
- All active requests for the customer transition to `blocked` with reason code `exit_in_progress`.
- No new requests are accepted for the customer during the exit process.
- The exit process itself follows the standard state model and approval flow per `/policies/approval-matrix.md`.

### 5.3 Access Transition

During exit, access is transitioned:

1. Customer team receives full Workspace-Admin access to all customer workspaces.
2. AI Fabric Dev Team access is downgraded to read-only for a 30-day transition period.
3. After the transition period, all AI Fabric Dev Team access is revoked.
4. Service principals created for the engagement are decommissioned.
5. Access revocation is documented in the access register per `/policies/access-bootstrap-identity.md`.

### 5.4 Data Handling at Exit

- All customer data remains in the customer's workspaces.
- No customer data is retained by the AI Fabric Dev Team after the transition period.
- Baselines, test data, and quality reports containing customer data are included in the exit package and removed from team storage.
- Pattern abstractions derived from the engagement (per `/policies/provenance-enforcement.md`) are retained only if they contain no customer-specific data.

---

## 6. Rehydration Test

### 6.1 Purpose

The rehydration test validates that the exit package is sufficient to rebuild the customer's environment from scratch without assistance from the AI Fabric Dev Team.

### 6.2 Procedure

1. Provision a clean workspace following the configuration package.
2. Deploy all artefacts from the code package.
3. Apply all schemas from the metadata package.
4. Deploy semantic models from the model package.
5. Configure connections and schedules from the configuration package.
6. Load test data from regression baselines in the rebuild package.
7. Execute all pipelines and notebooks.
8. Validate outputs against regression baselines per `/policies/regression-benchmark-harness.md`.
9. Verify semantic models connect and return expected results.
10. Confirm the rebuild runbook steps are complete and accurate.

### 6.3 Success Criteria

| Criterion | Verification |
|---|---|
| All artefacts deploy without error | Deployment log shows zero failures |
| All schemas create successfully | Table and view creation completes |
| All pipelines execute successfully | Pipeline runs complete with success status |
| Output matches regression baselines | Per `/policies/regression-benchmark-harness.md` comparison rules |
| Semantic models are queryable | Test queries return expected results |
| Documentation is sufficient | A reviewer unfamiliar with the engagement can follow the runbooks |

### 6.4 Quarterly Rehydration

Rehydration tests are not only performed at exit:
- At least one rehydration test per customer per quarter during the active engagement.
- Quarterly tests validate that the exit packages are current and sufficient.
- Rehydration test failures are treated as defects and remediated before the next delivery.

### 6.5 Rehydration Test Failure

If the rehydration test fails:
1. Failures are documented with root cause.
2. Missing or incorrect artefacts are remediated.
3. The rehydration test is re-executed.
4. The 10-day timeline is extended if needed, with customer notification.

---

## 7. Post-Exit

### 7.1 Engagement Closure

After successful exit delivery:
1. All work items transition to `closed` state.
2. The customer context file is archived.
3. Post-delivery learning captures are completed per `/policies/post-delivery-learning.md`.
4. Engagement metrics are finalised and archived.
5. Pattern candidates from the engagement are evaluated for promotion per `/policies/model-pattern-registry.md`.

### 7.2 Retention

| Item | Retention Period |
|---|---|
| Engagement records (non-data) | 24 months after closure |
| Customer data | Removed within 30 days of access revocation |
| Pattern abstractions | Indefinite (contain no customer data) |
| Quality reports | 12 months after closure |
| Financial records | Per regulatory requirements |

---

## 8. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/customer-onboarding.md` | Reference | Exit-at-onboarding preparation begins during onboarding |
| `/policies/access-bootstrap-identity.md` | Reference | Access revocation during exit |
| `/policies/cicd-promotion-rehydration.md` | Reference | Rehydration testing procedures |
| `/policies/regression-benchmark-harness.md` | Reference | Rehydration test uses regression baselines |
| `/policies/provenance-enforcement.md` | Reference | Pattern abstraction during exit data handling |
| `/policies/compliance-governance-controls.md` | Reference | Data classification handling during exit |
| `/policies/documentation-standards.md` | Reference | Documentation completeness requirements |
| `/policies/post-delivery-learning.md` | Reference | Learning captures at engagement closure |
| `/policies/model-pattern-registry.md` | Reference | Pattern evaluation at engagement closure |
| `/policies/approval-matrix.md` | Reference | Exit approval per standard process |
| `/policies/control-plane.md` | Reference | Work item state transitions during exit |
| `/workflows/decommission.md` | Reference | Decommission workflow for asset retirement |

---

## 9. Relationship to Core Blueprint

This policy extends the **Customer Onboarding** principle of the core blueprint. The core blueprint establishes that new customer setup follows a defined procedure. This policy provides the complementary exit procedure, ensuring that the engagement lifecycle is complete from onboarding through delivery to exit.

The exit-at-onboarding principle ensures that portability is not an afterthought. By building exit readiness into every delivery cycle, the team avoids the common pitfall of scrambling to document and package artefacts at engagement conclusion.

---

## 10. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
