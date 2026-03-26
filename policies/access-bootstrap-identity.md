# Access Bootstrap and Identity Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All identity provisioning, access bootstrapping, and permission management for AI agent and human participants across customer engagements.

---

## 1. Purpose

This policy defines the three-tier identity model, the bootstrap procedure for provisioning access to new customer environments, the least-privilege principles governing all access grants, and the identity separation requirements between agent and human actors. It ensures that every participant operates with the minimum access necessary and that identities are traceable, auditable, and revocable.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Identity | A uniquely identifiable actor (human or agent) that interacts with customer environments |
| Bootstrap | The initial provisioning of identities and permissions when a new customer environment is created |
| Least Privilege | The principle that every identity receives only the minimum permissions required to perform its assigned function |
| Service Principal | A non-interactive identity used by automated processes and the AI agent |
| Identity Separation | The requirement that distinct identities are used for distinct roles and that no identity accumulates permissions beyond its designated tier |
| Access Grant | A documented permission assignment linking an identity to a resource with a defined scope and duration |

---

## 3. Three-Tier Identity Model

### 3.1 Tier 1 — Delivery (Default)

**Scope:** Customer workspace read/write within assigned items.

**Granted to:** AI agent service principal, delivery engineers.

**Permissions:**

| Permission | Scope | Constraints |
|---|---|---|
| Read lakehouse data | Assigned lakehouses within the customer workspace | Read-only access to source and target tables |
| Write lakehouse data | Assigned target lakehouses | Write only to designated target tables |
| Execute notebooks | Assigned notebooks | Cannot create or delete notebooks at this tier |
| Execute pipelines | Assigned pipelines | Cannot create or delete pipelines at this tier |
| Read semantic models | Assigned models | Read-only access to model definitions |
| Read workspace metadata | Customer workspace | Item inventory and configuration only |

**Restrictions:**
- Cannot modify workspace settings.
- Cannot manage capacity.
- Cannot grant or revoke permissions for other identities.
- Cannot access other customers' workspaces.
- Cannot create new workspace items (notebooks, pipelines, lakehouses) without explicit elevation.

### 3.2 Tier 2 — Workspace-Admin

**Scope:** Workspace settings, item creation and deletion, capacity management within the customer workspace.

**Granted to:** Senior engineers, delivery leads.

**Permissions:**

| Permission | Scope | Constraints |
|---|---|---|
| All Tier 1 permissions | Customer workspace | Inherited from Tier 1 |
| Create workspace items | Customer workspace | Notebooks, pipelines, lakehouses, semantic models |
| Delete workspace items | Customer workspace | With approval per `/policies/approval-matrix.md` |
| Modify workspace settings | Customer workspace | Refresh schedules, gateway configurations |
| Manage item permissions | Customer workspace | Grant/revoke Tier 1 access to other identities |
| Capacity monitoring | Customer capacity | Read-only access to capacity metrics |

**Restrictions:**
- Cannot modify tenant-level settings.
- Cannot access other customers' workspaces.
- Cannot grant Workspace-Admin or Tenant-Admin permissions.
- Item deletion requires approval per `/policies/approval-matrix.md`.

### 3.3 Tier 3 — Tenant-Admin

**Scope:** Cross-workspace, tenant-level configuration and administration.

**Granted to:** Platform team only.

**Permissions:**

| Permission | Scope | Constraints |
|---|---|---|
| All Tier 2 permissions | All customer workspaces | Cross-customer scope |
| Tenant settings management | Fabric tenant | Admin portal configuration |
| Capacity provisioning | Fabric tenant | Create, resize, and assign capacities |
| Cross-workspace operations | All workspaces | User management, workspace creation |
| Security policy management | Fabric tenant | DLP, sensitivity labels, audit configuration |

**Restrictions:**
- Limited to the platform team; never granted to delivery personnel or the AI agent.
- All actions logged with enhanced audit trail.
- Cross-customer operations require documented justification and customer isolation verification.

---

## 4. Bootstrap Procedure

### 4.1 Prerequisites

Before bootstrapping access for a new customer environment:

1. Customer context file exists at `customers/{customer}/context.yaml`.
2. Customer onboarding checklist is complete per `/policies/customer-onboarding.md`.
3. Data classification has been performed per `/policies/compliance-governance-controls.md`.
4. Workspace naming follows standards per `/policies/naming-standards.md`.
5. Approval for environment creation has been obtained per `/policies/approval-matrix.md`.

### 4.2 Bootstrap Sequence

The bootstrap procedure executes in this order:

| Step | Action | Verification |
|---|---|---|
| 1 | Create customer workspaces (dev, test, prod) | Workspaces exist with correct names |
| 2 | Assign capacity to workspaces | Capacity association confirmed |
| 3 | Create service principal for AI agent (if not existing) | Service principal exists in identity provider |
| 4 | Create service principal for pipeline execution (if not existing) | Service principal exists in identity provider |
| 5 | Grant Tier 1 permissions to AI agent service principal | Permissions verified via access test |
| 6 | Grant Tier 1 permissions to assigned delivery engineers | Permissions verified via access test |
| 7 | Grant Tier 2 permissions to delivery lead | Permissions verified via access test |
| 8 | Create lakehouses per environment (bronze, silver, gold) | Lakehouses exist with correct names |
| 9 | Apply data classification labels | Labels visible in workspace |
| 10 | Configure audit logging | First audit event captured |
| 11 | Document all access grants in the access register | Access register complete and reviewed |

### 4.3 Bootstrap Validation

The bootstrap is validated by:

1. The AI agent service principal executes a read operation against each lakehouse to confirm access.
2. The delivery engineer executes a notebook to confirm execute permissions.
3. The delivery lead creates a test item and deletes it to confirm Workspace-Admin permissions.
4. Audit logs are reviewed to confirm all bootstrap actions were captured.
5. Cross-customer isolation is verified: the AI agent cannot access any other customer's workspace.

### 4.4 Bootstrap Documentation

The following records are created during bootstrap:

| Document | Contents | Storage |
|---|---|---|
| Access register | All identities, permissions, grant dates, and expiry dates | `customers/{customer}/access/access-register.yaml` |
| Bootstrap log | Timestamped sequence of all bootstrap actions and verification results | `customers/{customer}/access/bootstrap-log.yaml` |
| Isolation test results | Results of cross-customer access tests | `customers/{customer}/access/isolation-test.yaml` |

---

## 5. Least-Privilege Principles

### 5.1 Core Rules

1. **Default deny** — No identity has access to any resource until explicitly granted.
2. **Minimum scope** — Permissions are granted at the narrowest scope possible (item level preferred over workspace level).
3. **Time-bounded** — All access grants for Tier 2 and above have an expiry date. Maximum duration is 90 days; renewal requires re-justification.
4. **Purpose-linked** — Every access grant must reference a specific engagement, work item, or operational requirement.
5. **Revocable** — All permissions can be revoked immediately without side effects on other identities.

### 5.2 Elevation Procedure

When a Tier 1 identity needs temporary Tier 2 permissions:

1. A documented elevation request is submitted with justification, scope, and requested duration.
2. The delivery lead approves the elevation per `/policies/approval-matrix.md`.
3. Tier 2 permissions are granted with an explicit expiry (maximum 7 days for routine tasks, 24 hours for emergency tasks).
4. The elevation is logged in the access register.
5. Upon expiry, permissions automatically revert to Tier 1.
6. If the elevation is needed beyond the expiry, a new request is required.

### 5.3 Permission Accumulation Prevention

To prevent permission accumulation:

- Identities are reviewed at the cadence defined in `/policies/compliance-governance-controls.md`.
- When an identity changes roles (e.g., engineer moves to a different customer), all permissions from the previous role are revoked before new permissions are granted.
- Service principals are scoped to a single customer; a new service principal is created for each customer engagement.

---

## 6. Identity Separation

### 6.1 Agent vs. Human Separation

| Requirement | Rationale |
|---|---|
| The AI agent uses a dedicated service principal, not a shared human identity | Ensures agent actions are distinctly traceable in audit logs |
| Human engineers use their individual identities, not shared service accounts | Ensures human actions are attributable to specific individuals |
| The AI agent service principal is separate from pipeline execution service principals | Prevents the agent from inheriting pipeline-level permissions beyond its scope |

### 6.2 Environment Separation

| Requirement | Rationale |
|---|---|
| Dev, test, and prod environments use distinct permission grants | Prevents accidental cross-environment actions |
| Production access is never implicitly inherited from dev or test access | Ensures production access requires explicit approval |
| Service principals for non-production environments cannot access production | Prevents data leakage from prod to non-prod channels |

### 6.3 Customer Separation

| Requirement | Rationale |
|---|---|
| Each customer engagement uses a distinct set of service principals | Prevents cross-customer data access |
| No identity has concurrent access to multiple customers' restricted data | Protects against accidental cross-customer data exposure |
| Cross-customer operations (e.g., pattern promotion) use identities with no customer data access | Ensures shared asset operations cannot access customer-specific data |

---

## 7. Access Lifecycle

| Event | Action | Documentation |
|---|---|---|
| New engagement | Bootstrap procedure (Section 4) | Access register, bootstrap log |
| New team member | Tier 1 grant with engagement scope | Access register update |
| Role change | Revoke old permissions, grant new | Access register update, revocation record |
| Engagement completion | Revoke all engagement-specific permissions | Access register update, revocation record |
| Periodic review | Validate all active grants | Access review report |
| Security incident | Suspend and review all affected permissions | Incident record, access review |

---

## 8. Audit and Compliance

### 8.1 Audit Requirements

All access-related events must be captured in audit logs:

| Event Type | Log Content | Retention |
|---|---|---|
| Permission grant | Identity, resource, scope, grantor, justification, expiry | 24 months |
| Permission revocation | Identity, resource, revoker, reason | 24 months |
| Access exercise | Identity, resource, action, timestamp | Per data classification tier |
| Elevation request | Requestor, justification, approver, duration | 24 months |
| Access review | Reviewer, findings, actions taken | 24 months |

### 8.2 Compliance Reporting

Monthly access compliance reports include:
- Count of active identities by tier and customer.
- Count of expired but unrevoked permissions (target: zero).
- Count of elevation requests and their outcomes.
- Access review completion status.
- Any access anomalies detected and their resolution.

---

## 9. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/security-and-governance.md` | Reference | Three-tier permissions model definition |
| `/policies/approval-matrix.md` | Reference | Elevation and deletion approval requirements |
| `/policies/compliance-governance-controls.md` | Reference | Data classification drives access control levels |
| `/policies/customer-onboarding.md` | Reference | Bootstrap triggered during onboarding |
| `/policies/incident-sre-mode.md` | Reference | Emergency access procedures during incidents |
| `/policies/naming-standards.md` | Reference | Workspace naming during bootstrap |
| `/policies/observability.md` | Reference | Audit logging configuration |

---

## 10. Relationship to Core Blueprint

This policy extends the **Permission Model** principle of the core blueprint. The core blueprint establishes a three-tier permissions model (Delivery, Workspace-Admin, Tenant-Admin) with Delivery as the default agent tier. This policy provides the detailed identity model, bootstrap procedure, least-privilege enforcement, and identity separation requirements that operationalise the permission model for multi-customer, multi-environment operations.

The bootstrap procedure ensures that every new customer environment starts with correctly scoped, documented, and verifiable access. The least-privilege principles ensure that no identity accumulates unnecessary permissions over time.

---

## 11. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
