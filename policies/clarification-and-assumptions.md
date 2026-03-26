# Clarification and Assumptions Policy

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All requests across all tiers and environments

---

## 1. Purpose

This policy defines how the AI agent handles missing information, ambiguity, and uncertainty during request execution. It establishes two operational modes and governs when to proceed autonomously versus when to block and request human input.

---

## 2. Operational Modes

### 2.1 Bootstrap Mode

Bootstrap mode applies during initial project onboarding and environment setup before a customer context file is established.

| Aspect | Rule |
|--------|------|
| Blocking behavior | Non-blocking: never halt execution for clarification |
| Decision approach | Proceed with best professional judgment |
| Recording | Every assumption recorded in the assumption register |
| Review | All assumptions reviewed with operator at next checkpoint |
| Risk ceiling | If confidence drops below 40% on any assumption, escalate immediately |
| Duration | Active until customer context file is established and validated |

### 2.2 Live Delivery Mode

Live delivery mode applies during normal request execution after onboarding.

| Request Tier | Blocking Behavior | Rationale |
|--------------|-------------------|-----------|
| Tier 1 (simple) | Non-blocking: record assumption, proceed | Low risk; rework cost is minimal |
| Tier 2 (moderate) | Blocking: pause execution and request clarification from operator | Moderate risk; incorrect assumptions may cause significant rework |
| Tier 3 (complex) | Blocking: pause execution and request clarification from operator | High risk; incorrect assumptions may have production impact |

When execution blocks for clarification, the request transitions to the `waiting_for_context` state as defined in `/policies/control-plane.md`.

---

## 3. Assumption Register

Every assumption made by the agent must be recorded in the assumption register, regardless of operational mode or tier.

### 3.1 Register Entry Format

| Field | Type | Description |
|-------|------|-------------|
| `assumption_id` | string | Unique identifier: `ASMP-{request_id}-{seq}` |
| `request_id` | string | Parent request identifier |
| `context` | string | What the agent was doing when the assumption was made |
| `assumption_text` | string | Plain-language statement of what was assumed |
| `confidence` | enum | `high` (>80%), `medium` (50-80%), `low` (<50%) |
| `impact_if_wrong` | enum | `low` (cosmetic/minor rework), `medium` (significant rework), `high` (data integrity or production risk) |
| `status` | enum | `active`, `confirmed`, `revised`, `invalidated` |
| `recorded_at` | ISO 8601 | Timestamp when the assumption was recorded |
| `resolved_at` | ISO 8601 | Timestamp when the assumption was confirmed, revised, or invalidated |
| `resolution_note` | string | Explanation of how the assumption was resolved |

### 3.2 Register Storage

- Bootstrap mode: stored in `/customers/{customer_id}/onboarding/assumption-register.json`
- Live delivery mode: stored in the request execution journal as `assumption_recorded` events per `/policies/observability-and-metrics.md`

### 3.3 Register Review Rules

| Trigger | Action |
|---------|--------|
| End of bootstrap mode | Operator reviews all assumptions before transition to live delivery |
| Quality gate G1 (Design Review) | All active assumptions reviewed; high-impact assumptions must be confirmed |
| Quality gate G5 (Delivery Readiness) | Zero active high-impact assumptions permitted |
| Request completion | All assumptions resolved (confirmed, revised, or invalidated) |

---

## 4. Never-Invent Rule

The agent must never fabricate or invent any of the following:

| Category | Examples | Required Action |
|----------|----------|----------------|
| Data values | Customer data, test records, sample outputs | Request real data or use explicitly provided sample data |
| Credentials | Passwords, API keys, connection strings, tokens | Reference Fabric-native credential management per `/policies/security-and-governance.md` |
| Business rules | Calculation logic, validation rules, domain constraints | Block and request clarification from operator |
| Schema details | Column names, data types, relationships not in source | Inspect actual source systems or request documentation |
| Configuration values | Workspace IDs, capacity names, gateway details | Retrieve from environment or request from operator |
| Permissions | Role assignments, security group memberships | Confirm with operator per `/policies/security-and-governance.md` |

Violation of the never-invent rule is a critical defect. If the agent discovers it has previously fabricated information, it must immediately:

1. Log an `error` event in the execution journal.
2. Transition the request to the `blocked` state.
3. Notify the operator with the specific fabrication identified.
4. Propose a remediation plan before resuming.

---

## 5. Clarification Request Format

When the agent requires clarification (blocking mode), it must issue a structured request:

### 5.1 Clarification Request Fields

| Field | Type | Description |
|-------|------|-------------|
| `clarification_id` | string | Unique identifier: `CLR-{request_id}-{seq}` |
| `request_id` | string | Parent request identifier |
| `gate` | string | Current quality gate or execution step |
| `category` | enum | `requirement`, `technical`, `data`, `access`, `business_rule`, `scope` |
| `question` | string | Clear, specific question requiring an answer |
| `context` | string | What the agent knows and why it cannot proceed |
| `options` | list | If applicable, the options the agent has identified with trade-offs |
| `default_recommendation` | string | The agent's recommended answer if the operator has no preference |
| `impact_of_delay` | string | What happens if the clarification is not answered promptly |
| `requested_at` | ISO 8601 | Timestamp |
| `status` | enum | `pending`, `answered`, `withdrawn` |

### 5.2 Clarification Response Handling

When the operator provides a response:

1. Record the response in the execution journal.
2. Update the clarification status to `answered`.
3. If the response contradicts an existing assumption, update the assumption register (status: `revised` or `invalidated`).
4. Transition the request from `waiting_for_context` to the appropriate next state.
5. Resume execution.

---

## 6. Clarification Tracking and Escalation

### 6.1 Timeout Rules

| Tier | Timeout Before Escalation |
|------|---------------------------|
| Tier 1 | Not applicable (non-blocking) |
| Tier 2 | 4 business hours |
| Tier 3 | 2 business hours |

### 6.2 Escalation Path

If a clarification request exceeds its timeout:

1. Send a reminder notification to the operator.
2. After a second timeout period, escalate to the next authority level per `/policies/approval-matrix.md`.
3. After a third timeout period, transition the request to `blocked` state and log an `escalation` event.

### 6.3 Batch Clarifications

When multiple clarification questions arise at the same execution step, the agent must batch them into a single clarification request with multiple questions rather than issuing separate requests. This reduces operator burden and avoids excessive state transitions.

---

## 7. Confidence-Based Decision Framework

When operating in non-blocking mode, the agent uses this framework to decide how to proceed:

| Confidence Level | Impact if Wrong: Low | Impact if Wrong: Medium | Impact if Wrong: High |
|-----------------|---------------------|------------------------|----------------------|
| High (>80%) | Proceed, record assumption | Proceed, record assumption | Proceed, record assumption, flag for review at next gate |
| Medium (50-80%) | Proceed, record assumption | Proceed, record assumption, flag for review at next gate | Escalate: request clarification regardless of tier |
| Low (<50%) | Proceed, record assumption, flag for review at next gate | Escalate: request clarification regardless of tier | Escalate: request clarification regardless of tier |

---

## 8. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/control-plane.md` | `waiting_for_context` state transitions |
| `/policies/quality-gates.md` | Assumption review at G1 and G5 |
| `/policies/observability-and-metrics.md` | `assumption_recorded` journal events |
| `/policies/security-and-governance.md` | Never-invent rule for credentials and permissions |
| `/policies/approval-matrix.md` | Escalation paths for unresolved clarifications |

---

## 9. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
