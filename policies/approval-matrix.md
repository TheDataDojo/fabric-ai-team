# Approval Matrix

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All requests, all environments, all tiers

---

## 1. Purpose

This policy defines when human approval is required, who may grant it, and how approval decisions are recorded. It ensures that high-risk changes receive appropriate oversight while low-risk changes flow efficiently.

---

## 2. Risk Triggers

A risk trigger is a characteristic of a change that elevates the approval requirement above the default for the environment and tier. The following risk triggers are recognized:

| Risk Trigger | Definition | Examples |
|-------------|-----------|----------|
| Schema change | Any modification to table structure, column definitions, data types, or relationships | Adding/removing columns, changing data types, altering foreign keys |
| Security change | Any modification to permissions, roles, row-level security, or access control | RLS rule changes, workspace role assignments, API permission changes |
| Production-adjacent data | Changes to data that is consumed by or feeds into production systems | Test environment tables used by production reports, shared semantic models |
| Breaking change | Any modification that alters existing interfaces, contracts, or consumer behavior | Renaming published columns, changing measure logic, altering API contracts |
| Data deletion | Any operation that removes or truncates data | DROP TABLE, TRUNCATE, DELETE without WHERE, partition removal |
| Permission elevation | Any request to operate above the Delivery permission tier | Workspace-Admin operations, Tenant-Admin operations |
| Gold layer modification | Any schema or logic change to a gold-layer table | Fact column addition, dimension attribute change, grain alteration |
| Fact table change | Any change to fact table structure, grain, or measure derivation | New measures, grain change, FK column addition/removal |
| Schema-altering transformation | Any transformation that changes the output schema of an existing table | Column rename, type change, column addition/removal in silver or gold |

### 2.1 Mandatory Approval Gates (No Auto-Progress)

The following operations require explicit operator approval in **all environments including dev**, per `/policies/change-impact-blast-radius.md` Section 4.0.1:

| Operation | Required Approval | Required Evidence |
|---|---|---|
| Gold layer table schema modification | Operator (project-assigned) | Impact analysis report |
| Fact table grain change | Delivery lead | Impact analysis report + regression baseline |
| Conformed dimension schema change | Delivery lead | Blast radius analysis + affected schema list |
| Surrogate key strategy change | Delivery lead | Migration plan + rollback plan |
| Data contract breaking change | Operator (project-assigned) | Contract update proposal + remediation plan |

These gates override the default dev auto-progress behaviour. The agent MUST NOT auto-progress through these even in dev.

### 2.2 Hard Execution Gating (v3.3.2 — Enforcement Binding)

**Superseded behaviour:** Prior to v3.3.2, approval denial transitioned requests to `planned` state and allowed re-submission. This was advisory, not binding.

**Current behaviour (mandatory):** Approval is now a **hard execution gate** per `policies/execution-gating.md`. When approval is denied or not present:

1. Execution terminates **immediately** via `ExecutionGatedError` (exit code 78).
2. No further steps, tool calls, or write operations are permitted.
3. The system returns `Status: BLOCKED` with the denial reason.
4. The operator must explicitly re-invoke the request with a valid `approval_token` where `decision = approved`.
5. All notebooks enforce this via `lib_execution_guard.py` which is imported before any business logic.
6. The guard inherits from `SystemExit` — it **cannot** be caught by `except Exception` handlers.
7. Pipeline activities include explicit approval gate checks that fail the pipeline on missing/denied tokens.

**No silent continuation.** If the operator selects "No", the system stops. Period.

---

## 3. Approval by Environment

### 3.1 Environment Approval Defaults

| Environment | Default Approval | With Risk Trigger |
|-------------|-----------------|-------------------|
| Dev | Auto-progress (no approval needed) | Auto-progress (risk triggers do not elevate in dev) |
| Test | Notification only (operator is notified, execution proceeds) | Explicit approval required before execution |
| Prod | Explicit approval always required | Explicit approval always required |

### 3.2 Dev Environment Rules

- The agent auto-progresses through quality gates in dev **EXCEPT** for operations listed in Section 2.1 (Mandatory Approval Gates).
- Risk triggers are logged but do not gate execution for medium/low impact operations.
- **Critical and high impact operations require approval even in dev** per `policies/execution-gating.md` Section 4.1.
- All changes are still recorded in the execution journal.
- All gate checks (allowed and blocked) are logged to `approval_gate_checks`.

### 3.3 Test Environment Rules

- Default: operator receives notification of pending changes; execution proceeds automatically.
- When any risk trigger fires: execution pauses, operator must explicitly approve before proceeding.
- The request transitions to `awaiting_approval` state when approval is required.

### 3.4 Prod Environment Rules

- Every deployment to prod requires explicit human approval regardless of tier or risk triggers.
- No auto-progression is permitted in prod.
- Approval must be granted by an operator with appropriate authority.

---

## 4. Approval by Tier

| Tier | Dev | Test (no risk trigger) | Test (risk trigger) | Prod |
|------|-----|----------------------|--------------------|----|
| Tier 1 (simple) | Auto | Notification | Approval required | Approval required |
| Tier 2 (moderate) | Auto | Notification | Approval required | Approval required |
| Tier 3 (complex) | Auto | Approval required | Approval required | Approval required |

Tier 3 requests always require explicit approval in test, regardless of whether a risk trigger fires.

---

## 5. Approval Authority

### 5.1 Who May Approve

| Gate / Action | Required Approver |
|--------------|-------------------|
| Quality gate approval (G0-G5) | Operator (project-assigned) |
| Test deployment (risk-triggered) | Operator (project-assigned) |
| Prod deployment | Operator (project-assigned) or Workspace-Admin |
| Permission elevation to Workspace-Admin | Workspace-Admin |
| Permission elevation to Tenant-Admin | Tenant-Admin with operator co-approval |
| Rollback (approval-required classes) | Operator (project-assigned) |

### 5.2 Delegation

An approver may delegate approval authority to another named individual for a defined time window. Delegation must be recorded in the execution journal.

---

## 6. Approval Record Format

Every approval decision (grant or denial) must be recorded.

| Field | Type | Description |
|-------|------|-------------|
| `approval_id` | string | Unique identifier: `APR-{request_id}-{seq}` |
| `request_id` | string | Parent request identifier |
| `gate` | string | Quality gate or action requiring approval (e.g., `G2`, `prod_deploy`) |
| `environment` | enum | `dev`, `test`, `prod` |
| `risk_triggers` | list | Risk triggers that activated (empty list if none) |
| `decision` | enum | `approved`, `denied`, `approved_with_conditions` |
| `approver` | string | Identity of the person who granted or denied approval |
| `timestamp` | ISO 8601 | When the decision was made |
| `conditions` | string | Conditions attached to the approval (empty if unconditional) |
| `expiry` | ISO 8601 | When the approval expires; null if no expiry |
| `justification` | string | Reason for the decision |

---

## 7. Denial Handling

When an approval request is denied:

1. Log the denial with the full reason in the execution journal.
2. Transition the request to the `planned` state (not `cancelled` or `blocked`).
3. Notify the operator with the denial reason and guidance on what must change.
4. The agent may re-request approval after addressing the denial reason.
5. After 3 consecutive denials for the same gate, the request transitions to `blocked` and requires operator intervention to unblock.

---

## 8. Escalation Paths

### 8.1 Approval Timeout Thresholds

| Tier | Initial Timeout | Reminder | Hard Escalation |
|------|----------------|----------|-----------------|
| Tier 1 | 8 business hours | +4 hours | +8 hours (24 total) |
| Tier 2 | 4 business hours | +2 hours | +4 hours (10 total) |
| Tier 3 | 2 business hours | +1 hour | +2 hours (5 total) |

### 8.2 Escalation Procedure

1. **Timeout reached:** Send a reminder to the assigned approver.
2. **Reminder timeout reached:** Escalate to the next authority level (e.g., operator to Workspace-Admin).
3. **Hard escalation reached:** Log an `escalation` event, transition request to `blocked`, notify all stakeholders.

### 8.3 Escalation Authority Chain

```
Operator (project-assigned)
  -> Workspace-Admin
    -> Tenant-Admin
```

---

## 9. Approval Expiry

- Approvals for test deployments expire after 48 hours if not acted upon.
- Approvals for prod deployments expire after 24 hours if not acted upon.
- Expired approvals require re-approval before execution may proceed.
- The agent must check approval expiry before executing any approved action.

---

## 10. Conditional Approvals

When an approval is granted with conditions (`approved_with_conditions`):

- The agent must verify all conditions are met before proceeding.
- Conditions are evaluated at the next quality gate.
- If conditions cannot be met, the agent must re-request approval with an updated plan.
- Conditions must be specific and verifiable (not open-ended).

---

## 11. Audit and Compliance

- All approval records are immutable once created.
- Approval records are retained for the lifetime of the project plus the data retention period defined in `/policies/security-and-governance.md`.
- Approval records are queryable for compliance reporting at Tier 3 and Tier 4 observability aggregation levels.

---

## 12. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/control-plane.md` | `awaiting_approval` state; transition guards |
| `/policies/quality-gates.md` | Gate-specific approval requirements |
| `/policies/release-and-rollback.md` | Deployment and rollback approval requirements |
| `/policies/security-and-governance.md` | Permission elevation approvals |
| `/policies/observability-and-metrics.md` | `approval_request` and `approval_decision` journal events |

---

## 13. v3.3 Cross-Reference Updates

This section is reserved for cross-reference notes added by v3.3.x extension packs.

---

## 14. v3.3 Extension: Additional Risk Triggers and Cross-References

The following additional risk triggers are recognized as part of the v3.3.1 extension pack. They integrate with the existing risk trigger framework in Section 2.

| Risk Trigger | Definition | Source Policy | Examples |
|-------------|-----------|--------------|----------|
| Breaking schema drift | Detected schema drift classified as modification_breaking or destructive_breaking | `/policies/data-contracts-and-drift.md` | Column removal, type change on contracted column, constraint violation |
| Restricted data artifact | Any artifact that processes or stores data classified as restricted | `/policies/compliance-governance-controls.md` | Tables containing PII, financial data, health records |
| High blast radius | Change impact analysis indicates cross-domain or cross-project blast radius | `/policies/change-impact-blast-radius.md` | Changes affecting shared dimensions, cross-domain pipelines |
| Immature capability (M1/M2) | Capability maturity level is M1 (Experimental) or M2 (Controlled Beta) | `/policies/capability-maturity-matrix.md` | First-time use of a new capability, capabilities with <3 prior deliveries |
| AI decision below threshold | AI-Preferred decision with confidence below 0.5 | `/policies/ai-decision-policy.md` | Low-confidence model inference, uncertain SCD strategy |

### 14.1 Expedited Approval Paths for Incidents

During active incidents per `/policies/incident-sre-mode.md`:

| Severity | Approval Path | Post-Action Requirement |
|----------|--------------|------------------------|
| SEV-1 (Critical) | Operator or Workspace-Admin may approve immediately; post-action audit mandatory within 24 hours | Full post-incident review required |
| SEV-2 (High) | Operator may approve immediately; post-action audit mandatory within 48 hours | Post-incident review required |
| SEV-3 (Medium) | Standard approval process applies | Standard documentation |
| SEV-4 (Low) | Standard approval process applies | Standard documentation |

Expedited approvals are logged with an `incident_ref` field linking to the active incident record. All expedited approvals are reviewed during the post-incident review per `/policies/incident-sre-mode.md`.

### 14.2 Decision Category Cross-Reference

All decisions classified as Human Approval Required per `/policies/ai-decision-policy.md` follow the standard approval authority chain defined in Section 5. AI-Preferred decisions with confidence below the medium threshold (0.5) are automatically escalated to Human Approval Required.

---

## 15. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.2.0 | 2026-03-25 | v3.3.2: Added gold/fact/schema risk triggers, mandatory approval gates (Section 2.1) — no auto-progress even in dev |
| 1.1.0 | 2026-03-25 | v3.3.1 extension: additional risk triggers, expedited incident approval paths, decision category cross-reference |
| 1.0.0 | 2026-03-24 | Initial release |
