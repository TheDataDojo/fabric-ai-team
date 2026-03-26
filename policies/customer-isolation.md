# Customer Isolation

**Version:** 1.1.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All customer data, artifacts, and operations

---

## 1. Purpose

This policy defines the rules and controls for isolating customer data, artifacts, and execution contexts. It ensures that no customer's data or configuration can be accessed, leaked, or influenced by operations performed for another customer.

---

## 2. Namespace Rules

### 2.1 Directory Structure

All customer-specific data and artifacts are organized under the following namespace:

```
/customers/{customer_id}/{project_id}/
```

### 2.2 Standard Subdirectories

| Path | Purpose |
|------|---------|
| `/customers/{customer_id}/context/` | Customer context files (naming overrides, preferences, configurations) |
| `/customers/{customer_id}/{project_id}/docs/` | Project documentation |
| `/customers/{customer_id}/{project_id}/checkpoints/` | Execution checkpoints |
| `/customers/{customer_id}/{project_id}/artifacts/` | Project artifact definitions and metadata |
| `/customers/{customer_id}/{project_id}/journals/` | Execution journal entries |
| `/customers/{customer_id}/onboarding/` | Onboarding artifacts and initial assumption register |

### 2.3 Namespace Rules

| Rule | Description |
|------|-------------|
| Uniqueness | `customer_id` must be globally unique; `project_id` must be unique within a customer |
| Format | Lowercase alphanumeric and hyphens only (`[a-z0-9-]`) |
| Immutability | Once assigned, `customer_id` and `project_id` cannot be renamed |
| Deletion | Customer namespaces are archived on offboarding, not deleted |

---

## 3. Cross-Customer Data Access Prohibition

### 3.1 Absolute Prohibition

Cross-customer data access is **unconditionally prohibited**. The agent must never:

- Read, query, or reference data from one customer's namespace while executing a request for another customer.
- Copy or move data between customer namespaces.
- Share execution context, journal entries, checkpoints, or assumption registers across customers.
- Reference one customer's artifacts (by name, path, or content) in another customer's deliverables.
- Use one customer's data as test data, sample data, or reference data for another customer.

### 3.2 Enforcement Mechanisms

| Mechanism | Description |
|-----------|-------------|
| Context binding | Every agent operation is bound to a single `{customer_id}/{project_id}` context |
| Path validation | All file and artifact paths are validated against the active customer context before access |
| Memory isolation | Agent conversation context is scoped to the active customer; no cross-customer context leakage |
| Audit logging | All data access is logged with customer and project scope for post-hoc verification |

### 3.3 Violation Response

If the agent detects a potential cross-customer access:

1. Immediately halt the operation.
2. Log a critical security incident per `/policies/security-and-governance.md`.
3. Notify the operator and Tenant-Admin.
4. Do not resume until the incident is investigated and cleared.

---

## 4. Shared Asset Access

### 4.1 Shared Asset Definition

Shared assets are templates, patterns, utilities, and reference materials that are not customer-specific. They are stored outside the `/customers/` namespace.

| Shared Asset Location | Content |
|----------------------|---------|
| `/templates/` | Document templates, code templates, configuration templates |
| `/policies/` | Policy files (this directory) |
| `/capabilities/` | Agent capability definitions |
| `/shared/patterns/` | Reusable code patterns and architectural patterns |

### 4.2 Access Rules

| Action | Rule |
|--------|------|
| Read | All customers may read shared assets |
| Modify in place | Prohibited for customer operations; shared asset changes follow `/policies/asset-management.md` |
| Copy to project | Permitted: customer may copy a shared asset into their project namespace for customization |
| Reference | Permitted: documentation may reference shared assets by path |

### 4.3 Copy-to-Project Workflow

When a shared asset needs customization for a customer:

1. Copy the shared asset to the customer's project namespace.
2. Apply customer-specific modifications to the copied version.
3. Track the copy in the project's artifact inventory with the source version noted.
4. The copied version is independent; changes to the shared original do not auto-propagate.
5. During upgrades, the agent compares the customer copy against the current shared version and proposes updates.

---

## 5. Workspace Isolation in Fabric

### 5.1 Workspace-to-Customer Mapping

| Rule | Description |
|------|-------------|
| Dedicated workspaces | Each customer project has dedicated Fabric workspaces (one per environment: dev, test, prod) |
| No workspace sharing | Two different customers never share a Fabric workspace |
| Workspace naming | Follows `/policies/naming-standards.md`: `ws_{customer}_{project}_{environment}` |
| Capacity | Customers may share Fabric capacity, but workspaces are isolated |

### 5.2 Cross-Workspace Access Controls

| Scenario | Rule |
|----------|------|
| Same customer, same project, different environments | Permitted for promotion (dev -> test -> prod) following `/policies/release-and-rollback.md` |
| Same customer, different projects | Permitted only with explicit operator approval and documented justification |
| Different customers | Unconditionally prohibited |

### 5.3 Service Principal Scoping

- Service principals used by the agent must be scoped to the customer's workspace.
- A single service principal must not have access to multiple customers' workspaces.
- Service principal permissions are reviewed during onboarding and periodically thereafter.

---

## 6. Context Loading

### 6.1 Mandatory Context Load

Before performing any operation for a customer, the agent must:

1. Load the customer context file from `/customers/{customer_id}/context/`.
2. Validate the customer context file is present and parseable.
3. Apply any customer-specific overrides (naming conventions, preferences).
4. Bind the execution context to the `{customer_id}/{project_id}`.
5. Log the context load in the execution journal.

### 6.2 Context File Contents

The customer context file contains:

| Section | Content |
|---------|---------|
| Customer identity | `customer_id`, display name, primary contact |
| Active projects | List of `project_id` values with status |
| Naming overrides | Custom naming conventions per `/policies/naming-standards.md` |
| Environment configuration | Workspace IDs, capacity assignments, connection references |
| Preferences | Documentation preferences, communication preferences |
| Constraints | Deployment windows, data residency requirements, regulatory notes |

### 6.3 Context Validation

If the customer context file is missing or invalid:

- Bootstrap mode: proceed with defaults, record assumptions per `/policies/clarification-and-assumptions.md`.
- Live delivery mode: transition to `waiting_for_context`, request the operator to provide or fix the context file.

---

## 7. Data Residency Considerations

### 7.1 Data Residency Rules

| Rule | Description |
|------|-------------|
| Region awareness | The agent must be aware of the Fabric capacity region for each customer |
| Data movement | Data must not be moved to a region that violates the customer's residency requirements |
| Documentation | Data residency requirements are documented in the customer context file |
| Verification | During onboarding, the agent verifies that workspace capacity regions align with stated requirements |

### 7.2 Cross-Region Operations

If an operation would move data across regions:

1. Check the customer's data residency constraints in the context file.
2. If the move violates constraints, halt and notify the operator.
3. If no constraints are documented, record an assumption and flag for review.
4. Document the data residency implications in the SDD for Tier 2+ requests.

---

## 8. Customer Offboarding

When a customer relationship ends:

1. All active requests are transitioned to `cancelled` state with documented reason.
2. Customer data and artifacts are archived (not deleted) per retention policy in `/policies/security-and-governance.md`.
3. Workspace access for the agent is revoked.
4. Service principal permissions are removed.
5. Archive location and retention period are documented.
6. Offboarding is logged in the execution journal.

---

## 9. Audit and Compliance

| Audit Point | Frequency | Scope |
|------------|-----------|-------|
| Cross-customer access check | Every operation | Verify active context matches accessed resources |
| Workspace permission review | Quarterly | Verify service principals are correctly scoped |
| Namespace integrity check | Monthly | Verify no files exist outside expected namespace structure |
| Context file completeness | Per request | Verify context file is loaded and valid before operations |

---

## 10. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/security-and-governance.md` | Customer isolation is a security control; incident response for violations |
| `/policies/naming-standards.md` | Workspace and artifact naming within customer scope; customer overrides |
| `/policies/control-plane.md` | Context loading during state transitions |
| `/policies/clarification-and-assumptions.md` | Missing context file handling |
| `/policies/observability-and-metrics.md` | Context load events in execution journal |
| `/policies/asset-management.md` | Shared asset copy-to-project workflow |

---

## 12. v3.3 Extension: Provenance Enforcement Cross-Reference

### 12.1 Provenance Metadata Requirements

Per `/policies/provenance-enforcement.md`, every artifact delivered to a customer must carry provenance metadata that proves its origin and approval chain. This extends the isolation controls by ensuring that artifacts cannot be introduced into a customer namespace without a verified lineage.

| Provenance Field | Description | Validation Rule |
|-----------------|-------------|-----------------|
| `origin_request_id` | The request that created or last modified the artifact | Must reference a valid request in the customer's project |
| `authoring_identity` | The agent or human identity that authored the artifact | Must match an authorized delivery identity for the customer |
| `approval_chain` | Ordered list of approval records for the artifact | Must contain at least one approval for test/prod artifacts |
| `source_environment` | Environment where the artifact was originally created | Must be `dev` for new artifacts (no direct creation in prod) |
| `checksum_at_promotion` | SHA-256 hash recorded at each promotion stage | Must match between source and target environments |
| `template_source` | If derived from a shared template, the template path and version | Must reference a valid template in `/templates/` |

### 12.2 Cross-Customer Validation Rules

The following validation rules extend the cross-customer prohibition (Section 3) with automated enforcement:

| Rule | Check | Failure Response |
|------|-------|-----------------|
| Provenance binding | Every artifact's `origin_request_id` must belong to the active customer | Halt operation; log critical security incident |
| Identity scoping | The `authoring_identity` on any artifact in the customer namespace must be authorized for that customer | Halt operation; log critical security incident |
| Template isolation | When a shared template is copied to a customer namespace, the copy must be re-stamped with customer-specific provenance | Block promotion if provenance is missing |
| Cross-reference scan | Artifact content must not contain references (paths, IDs, names) to other customers' namespaces | Flag for operator review; block promotion to prod |
| Checksum continuity | Artifact checksums must form an unbroken chain from dev through test to prod | Block promotion if chain is broken |

These rules are evaluated during quality gate G5 (delivery readiness) and during environment scout reconciliation per `/skills/environment-scout.md`.

---

## 13. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.1.0 | 2026-03-25 | v3.3.1 extension: provenance enforcement and cross-customer validation cross-references |
| 1.0.0 | 2026-03-24 | Initial release |
