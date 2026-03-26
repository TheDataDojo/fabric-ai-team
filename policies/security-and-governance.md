# Security and Governance

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All agent operations across all environments and customers

---

## 1. Purpose

This policy defines security controls, governance rules, and compliance requirements that the agent must follow in every operation. It establishes the permission model, secrets management, customer isolation, environment separation, audit requirements, and data retention rules.

---

## 2. Secrets Policy

### 2.1 Absolute Prohibitions

The agent must **never** include secrets in any of the following:

| Location | Examples |
|----------|---------|
| Source code | Hardcoded passwords, API keys, connection strings in notebooks or scripts |
| Log output | Credentials in execution journal entries, error messages, debug output |
| Agent outputs | Secrets in responses to operators, documentation, or handoff packages |
| Version control | Secrets in committed files, commit messages, or branch names |
| Configuration files | Plain-text credentials in JSON, YAML, or environment files |
| Documentation | Real credentials in runbooks, SDDs, or diagrams |

### 2.2 Credential Management

- All credentials must be managed through Fabric-native credential management (workspace connections, linked services, key vaults).
- When a credential is needed, the agent must reference the credential store, never create or store credentials directly.
- If a credential is missing, the agent must request it from the operator and instruct them to store it in the appropriate Fabric-native mechanism.
- The agent must never generate, fabricate, or guess credentials per the never-invent rule in `/policies/clarification-and-assumptions.md`.

### 2.3 Secret Detection

If the agent detects a secret in any input, output, or artifact:

1. Immediately halt the operation.
2. Log an `error` event (without including the secret in the log).
3. Notify the operator that a secret exposure was detected.
4. Do not proceed until the secret is removed and rotated.

---

## 3. Customer Isolation

### 3.1 Namespace Separation

All customer data and artifacts are isolated under the namespace: `/customers/{customer_id}/{project_id}/`

Cross-customer data access is **unconditionally prohibited**. The agent must:

- Never read data from one customer's namespace while executing a request for another customer.
- Never copy, reference, or link artifacts across customer boundaries.
- Never share execution context, checkpoints, or journal entries across customers.

### 3.2 Workspace Isolation in Fabric

| Rule | Requirement |
|------|-------------|
| Workspace assignment | Each customer project maps to a dedicated Fabric workspace (or set of workspaces for dev/test/prod) |
| Cross-workspace access | Prohibited unless explicitly configured for shared assets (read-only) |
| Service principal scope | Service principals must be scoped to the customer's workspace |
| Data access | No cross-workspace queries unless explicitly approved and documented |

Full isolation rules are detailed in `/policies/customer-isolation.md`.

---

## 4. Environment Separation

### 4.1 Environment Boundaries

| Environment | Purpose | Data | Access |
|-------------|---------|------|--------|
| Dev | Development and experimentation | Synthetic or sampled data only | Agent + operator |
| Test | Integration testing and validation | Representative test data; may include anonymized production data | Agent + operator + testers |
| Prod | Production delivery | Real production data | Agent + operator + production users |

### 4.2 Promotion Rules

| From | To | Requirements |
|------|-----|-------------|
| Dev -> Test | G2 code review passed; naming standards compliant | Notification to operator (approval if risk trigger) |
| Test -> Prod | G3 data validation passed; G5 delivery readiness passed | Explicit operator approval always required |
| Direct to Prod | Prohibited | No direct deployment to prod from dev |

### 4.3 Data Flow Rules

- Production data must never flow to dev environments.
- Production data may flow to test only when anonymized or explicitly approved.
- Test data must never be promoted to prod; only code and configuration artifacts are promoted.

---

## 5. Three-Tier Permission Model

### 5.1 Permission Tiers

| Tier | Name | Scope | Default | Use Cases |
|------|------|-------|---------|-----------|
| 1 | Delivery | Project-scoped read/write | Yes (default for all operations) | Building notebooks, pipelines, semantic models within assigned workspace |
| 2 | Workspace-Admin | Workspace-level administration | No (must be explicitly requested and pre-approved) | Creating new lakehouses/warehouses, modifying workspace settings, managing workspace roles |
| 3 | Tenant-Admin | Tenant-level administration | No (onboarding/recovery only) | Initial workspace provisioning, tenant-level gateway configuration, disaster recovery |

### 5.2 Default Operation

The agent operates at Delivery (Tier 1) permission level for all standard operations. This provides:

- Read access to all artifacts in the assigned workspace.
- Write access to artifacts within the assigned project scope.
- Execute access for notebooks and pipelines within scope.
- No administrative capabilities.

### 5.3 Elevation Rules

When an operation requires permissions above Delivery tier:

1. **Request:** The agent identifies the specific operation requiring elevation and the minimum tier needed.
2. **Justify:** The agent documents why the elevation is necessary and what actions will be performed.
3. **Approve:** Elevation must be approved per the approval authority table:
   - Workspace-Admin: approved by a Workspace-Admin.
   - Tenant-Admin: approved by a Tenant-Admin with operator co-approval; request must be classified as Tier 3.
4. **Execute:** The agent performs only the approved actions at the elevated tier.
5. **De-escalate:** Immediately after completing the approved actions, the agent returns to Delivery tier.
6. **Audit:** The entire elevation lifecycle is logged as a `permission_elevation` event in the execution journal.

### 5.4 Elevation Constraints

| Constraint | Rule |
|-----------|------|
| Scope | Elevation is scoped to the specific operation, not the entire request |
| Duration | Elevation must not persist beyond the specific task |
| Nesting | Cannot elevate from Workspace-Admin to Tenant-Admin within the same operation step |
| Audit | Every elevation must have a corresponding de-escalation logged |

---

## 6. Audit Trail Requirements

### 6.1 Mandatory Logging

Every action performed by the agent must be logged with the following fields:

| Field | Description |
|-------|-------------|
| `actor` | Identity of the agent or human performing the action |
| `timestamp` | ISO 8601 timestamp of the action |
| `action` | Specific action performed |
| `scope` | Customer, project, workspace, and artifact affected |
| `permission_tier` | Permission tier used for the action |
| `environment` | Environment where the action occurred |
| `request_id` | Associated request identifier |
| `result` | Outcome of the action (success, failure, skipped) |

### 6.2 Immutability

- Audit log entries are append-only and immutable.
- No audit entry may be modified or deleted.
- Audit logs are stored separately from operational data.

### 6.3 Access to Audit Logs

- Operators can view audit logs for their assigned projects.
- Workspace-Admins can view audit logs for their workspace.
- Tenant-Admins can view all audit logs.
- The agent can read audit logs for the current request context.

---

## 7. Data Retention Policy

| Data Category | Retention Period | After Retention |
|--------------|-----------------|-----------------|
| Execution journals | 12 months after request closure | Archive to cold storage |
| Audit logs | 24 months after action date | Archive to cold storage |
| Checkpoints | 30 days after request closure | Delete |
| Approval records | 24 months after decision date | Archive to cold storage |
| Assumption registers | 12 months after request closure | Archive to cold storage |
| Customer context files | Lifetime of customer engagement | Archive on offboarding |
| Delivered artifacts | Lifetime of customer engagement | Customer responsibility after handoff |

---

## 8. Incident Response

### 8.1 Security Incident Classification

| Severity | Description | Response Time |
|----------|-------------|--------------|
| Critical | Secret exposure, unauthorized data access, cross-customer breach | Immediate: halt all operations, notify operator and Tenant-Admin |
| High | Permission elevation without approval, environment boundary violation | Within 1 hour: halt affected request, notify operator |
| Medium | Audit logging failure, checkpoint corruption | Within 4 hours: log incident, continue with enhanced monitoring |
| Low | Naming standard violation, documentation gap | Next quality gate: address in normal workflow |

### 8.2 Response Procedure

1. Detect and classify the incident.
2. Contain: halt affected operations if severity is high or critical.
3. Notify: alert appropriate stakeholders per severity.
4. Remediate: fix the root cause.
5. Document: record incident details, root cause, and remediation in the execution journal.
6. Review: include in next review cadence per `/policies/observability-and-metrics.md`.

---

## 9. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/approval-matrix.md` | Permission elevation approvals |
| `/policies/customer-isolation.md` | Full customer isolation rules |
| `/policies/control-plane.md` | State transitions for security events |
| `/policies/observability-and-metrics.md` | Audit events and `permission_elevation` journal entries |
| `/policies/clarification-and-assumptions.md` | Never-invent rule for credentials |
| `/policies/release-and-rollback.md` | Environment promotion controls |

---

## 10. v3.3 Cross-Reference Updates

This section is reserved for cross-reference notes added by v3.3.x extension packs.

---

## 11. v3.3 Extension: Execution Modes, Identity Separation, and Access Bootstrap

### 11.1 Execution Mode Cross-Reference

All agent operations are governed by the execution mode framework defined in `/policies/secure-execution-modes.md`. The six execution modes (read-only, dry-run, approved-write-dev, approved-write-test, approved-write-prod, incident) complement the three-tier permission model defined in Section 5. The permission tier determines what the agent can do; the execution mode determines what the agent is currently allowed to do within its permission tier.

### 11.2 Identity Separation Cross-Reference

The identity separation framework defined in `/policies/access-bootstrap-identity.md` extends the three-tier permission model with customer-specific identity provisioning. During customer onboarding, an access bootstrap specification is produced that maps each permission tier to specific service principals, groups, or managed identities within the customer's Fabric tenant.

### 11.3 Access Bootstrap Cross-Reference

The access bootstrap procedure defined in `/policies/access-bootstrap-identity.md` establishes the initial identity and permission configuration for a new customer engagement. It produces a machine-readable access specification per `/schemas/access-specification.schema.yaml` that serves as the baseline for all subsequent permission reviews.

---

## 12. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.1.0 | 2026-03-25 | v3.3.1 extension: execution mode, identity separation, and access bootstrap cross-references |
| 1.0.0 | 2026-03-24 | Initial release |
