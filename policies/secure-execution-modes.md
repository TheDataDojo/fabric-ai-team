# Secure Execution Modes

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All agent operations across all environments

---

## 1. Purpose

This policy defines six execution modes that govern what actions the agent is permitted to perform at any given point during request processing. Execution modes complement the three-tier permission model defined in `/policies/security-and-governance.md` — the permission tier determines what the agent can do; the execution mode determines what the agent is currently allowed to do within its permission tier.

---

## 2. Execution Modes

### 2.1 Read-Only

| Attribute | Value |
|-----------|-------|
| Purpose | Environment discovery and inspection |
| Default for | Environment Scout operations |
| Permitted actions | Read workspace items, query metadata, capture baselines, run profiling queries, compare schemas |
| Prohibited actions | Create, modify, or delete any artifact, table, pipeline, notebook, or configuration |
| Approval to enter | None (default mode) |

### 2.2 Dry-Run

| Attribute | Value |
|-----------|-------|
| Purpose | Validation without side effects |
| Default for | Planning and validation phases |
| Permitted actions | Generate execution plans, validate schemas, run quality checks, produce reports, simulate pipeline execution |
| Prohibited actions | Deploy, modify, or delete any workspace item; write data to tables |
| Approval to enter | None (standard operational mode) |

### 2.3 Approved-Write-Dev

| Attribute | Value |
|-----------|-------|
| Purpose | Standard development execution |
| Default for | Active execution in development environment |
| Permitted actions | Full read/write in the dev workspace — create tables, run notebooks, deploy pipelines, modify configurations |
| Prohibited actions | Write to test or prod environments |
| Approval to enter | Requires valid request context and G0 passed |

### 2.4 Approved-Write-Test

| Attribute | Value |
|-----------|-------|
| Purpose | Test environment deployment |
| Default for | Promotion to test |
| Permitted actions | Deploy artifacts to the test workspace, execute validation pipelines, run integration tests |
| Prohibited actions | Write to prod environment, modify dev artifacts |
| Approval to enter | Requires G2 passed; explicit approval required if any risk trigger fires per `/policies/approval-matrix.md` |

### 2.5 Approved-Write-Prod

| Attribute | Value |
|-----------|-------|
| Purpose | Production deployment |
| Default for | Promotion to prod |
| Permitted actions | Deploy approved artifacts to the production workspace |
| Prohibited actions | Ad-hoc changes, unapproved modifications, experimental operations |
| Approval to enter | Requires G5 passed and explicit operator approval (always required per `/policies/approval-matrix.md`) |

### 2.6 Incident

| Attribute | Value |
|-----------|-------|
| Purpose | Emergency response with elevated access |
| Default for | Active incident response per `/policies/incident-sre-mode.md` |
| Permitted actions | Elevated access for diagnosis (cross-environment reads), remediation (targeted fixes in affected environment), workaround deployment |
| Prohibited actions | Unapproved structural changes, non-incident-related modifications |
| Approval to enter | Requires an active incident record; SEV-1/SEV-2 use expedited approval; post-action audit mandatory |

---

## 3. Mode Transition Rules

### 3.1 Permitted Transitions

| From | To | Trigger | Approval Required |
|------|----|---------|-------------------|
| read-only | dry-run | Planning phase begins | No |
| read-only | approved-write-dev | Bootstrap Mode Lakehouse creation | No (Bootstrap only) |
| dry-run | approved-write-dev | G0 passed, execution begins | No |
| dry-run | read-only | Return to inspection | No |
| approved-write-dev | approved-write-test | G2 passed, promotion initiated | Risk-trigger dependent |
| approved-write-dev | read-only | Execution paused or completed | No |
| approved-write-test | approved-write-prod | G5 passed, production promotion | Always (explicit approval) |
| approved-write-test | read-only | Promotion completed or paused | No |
| any mode | incident | Active incident record created | SEV-1/SEV-2: expedited; SEV-3/SEV-4: standard |
| incident | previous mode | Incident resolved | No (automatic restoration) |

### 3.2 Prohibited Transitions

- Direct transition from read-only to approved-write-prod is prohibited.
- Direct transition from read-only to approved-write-test is prohibited.
- Transition to incident mode without an active incident record is prohibited.

### 3.3 Transition Logging

All mode transitions are logged in the execution journal as `capability_start` events with the mode transition details in the metadata field.

---

## 4. Destructive Action Protections

The following destructive actions require additional safeguards regardless of the current execution mode:

| Action | Safeguard | Approval |
|--------|-----------|----------|
| Table drop or truncate | Explicit approval required; before/after state captured | Operator approval per `/policies/approval-matrix.md` |
| Schema modification on production tables | Data contract review required per `/policies/data-contracts-and-drift.md` | Operator approval; drift classification must be documented |
| Credential or permission changes | Security review required per `/policies/security-and-governance.md` | Workspace-Admin approval |
| Workspace deletion | Tenant-Admin approval required; full backup verified | Tenant-Admin with operator co-approval; Tier 3 classification required |
| Data deletion (DELETE/TRUNCATE) | Impact analysis required; rollback class is Data (Class 5) | Operator approval; new corrective request required per `/policies/release-and-rollback.md` |

---

## 5. Enhanced Logging Requirements

### 5.1 Incident Mode Logging

All actions performed in incident mode require enhanced logging:

| Field | Requirement |
|-------|-------------|
| Before state | Capture the state of affected assets before any modification |
| After state | Capture the state of affected assets after modification |
| Justification | Document why the action was necessary for incident resolution |
| Incident reference | Link to the active incident record |

### 5.2 Production Mode Logging

All actions performed in approved-write-prod mode require:

| Field | Requirement |
|-------|-------------|
| Approval reference | Link to the approval record authorizing the action |
| Deployment step | Reference to the deployment sequence step number |
| Verification result | Post-action verification status |

---

## 6. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/security-and-governance.md` | Execution modes complement the three-tier permission model |
| `/policies/approval-matrix.md` | Mode transitions aligned with approval requirements |
| `/policies/incident-sre-mode.md` | Incident mode activation and deactivation rules |
| `/policies/control-plane.md` | Mode transitions logged as execution journal events |
| `/policies/data-contracts-and-drift.md` | Contract review required for production schema modifications |
| `/policies/release-and-rollback.md` | Rollback procedures operate within appropriate execution modes |

---

## 7. Relationship to Core Blueprint

This policy extends the following Core Blueprint v3.2.1 elements:

- **Non-Destructive Default (Section 3.2):** Execution modes formalize the non-destructive principle by making read-only the default mode and requiring explicit transitions for write operations.
- **Permission Model (Section 17.4):** The three-tier permission model (Delivery, Workspace-Admin, Tenant-Admin) defines what the agent can do. Execution modes add a second dimension defining what the agent is currently allowed to do, providing defense-in-depth.
- **Approval Matrix (Section 9.1):** Mode transitions to production environments align with the canonical approval requirement that production deployments always require explicit operator approval.

---

## 8. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-25 | Initial release as part of v3.3.1 extension pack |
