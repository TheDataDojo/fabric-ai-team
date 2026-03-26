# Control Plane

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All request lifecycle management

---

## 1. Purpose

This policy defines the canonical state machine that governs every request from intake through closure. It establishes the authoritative set of states, transition rules, retry logic, checkpointing, resume protocols, and concurrency management.

---

## 2. Canonical States

The following 12 states are the **ONLY** valid states in the system. No other state names are permitted.

| State | Description |
|-------|-------------|
| `received` | Request has been submitted and is awaiting intake processing |
| `triaged` | Request has passed G0, classified by tier and workload type |
| `waiting_for_context` | Execution paused; awaiting clarification or additional information from operator |
| `planned` | Design and execution plan created; awaiting design review |
| `awaiting_approval` | Execution paused; awaiting explicit human approval at a gate or deployment |
| `executing` | Active work in progress; agent is building, coding, or configuring |
| `qa_failed` | Quality gate validation failed; awaiting remediation |
| `blocked` | Execution cannot continue due to external dependency, repeated failure, or escalation |
| `ready_for_delivery` | All quality gates passed; release package assembled; awaiting delivery approval |
| `delivered` | Artifacts deployed to target environment; handoff complete |
| `closed` | Request fully completed; all documentation finalized; no further action |
| `cancelled` | Request terminated before completion; reason documented |

---

## 3. External State Mapping

External systems or operators may use alternate terminology. The agent must map these to canonical states:

| External Term | Canonical State |
|--------------|----------------|
| completed | `closed` |
| done | `closed` |
| finished | `closed` |
| failed | `qa_failed` or `blocked` (context-dependent) |
| in_progress | `executing` |
| in_review | `awaiting_approval` |
| pending | `received` or `awaiting_approval` (context-dependent) |
| on_hold | `blocked` |
| new | `received` |
| approved | `executing` or `ready_for_delivery` (context-dependent) |
| rejected | `blocked` (per hard execution gating — denial is a HARD STOP, not a return to planned) |

The agent must never store or report an external term as a state. Always use the canonical form.

> **v3.3.2 ENFORCEMENT NOTE:** The mapping of "rejected" has changed from
> `planned` to `blocked`. Under hard execution gating (`policies/execution-gating.md`),
> a denial terminates execution immediately. The request enters `blocked` state
> with reason `approval_denied`. It does NOT return to `planned` for re-work.
> The operator must re-invoke with a new, valid approval token.

---

## 4. State Transition Table

| From State | To State | Guard Condition | Trigger |
|-----------|----------|-----------------|---------|
| `received` | `triaged` | G0 passes | Intake validation complete |
| `received` | `waiting_for_context` | G0 requires clarification | Missing required information |
| `received` | `cancelled` | Operator cancels | Explicit cancellation |
| `triaged` | `planned` | Execution plan created | Planning complete |
| `triaged` | `waiting_for_context` | Planning requires clarification | Missing information for planning |
| `triaged` | `cancelled` | Operator cancels | Explicit cancellation |
| `waiting_for_context` | `triaged` | Clarification received during triage | Operator responds |
| `waiting_for_context` | `planned` | Clarification received during planning | Operator responds |
| `waiting_for_context` | `executing` | Clarification received during execution | Operator responds |
| `waiting_for_context` | `blocked` | Clarification timeout exceeded | Escalation threshold reached |
| `waiting_for_context` | `cancelled` | Operator cancels | Explicit cancellation |
| `planned` | `awaiting_approval` | G1 requires approval | Design review approval needed |
| `planned` | `executing` | G1 passes (auto-approved in dev) | Design approved |
| `planned` | `waiting_for_context` | Design requires clarification | Missing information |
| `planned` | `cancelled` | Operator cancels | Explicit cancellation |
| `awaiting_approval` | `executing` | Approval granted (valid token, decision=approved) | Operator approves |
| `awaiting_approval` | `blocked` | **Approval denied — HARD STOP** | Operator denies → `ExecutionGatedError` raised → exit code 78 |
| `awaiting_approval` | `blocked` | Approval timeout exceeded | Escalation threshold reached |
| `awaiting_approval` | `blocked` | Approval token missing or expired | Guard enforcement per `policies/execution-gating.md` |
| `awaiting_approval` | `cancelled` | Operator cancels | Explicit cancellation |
| `executing` | `awaiting_approval` | Risk trigger fires at G2/G4/G5 | Approval required |
| `executing` | `qa_failed` | G3 data validation fails | Validation failure |
| `executing` | `ready_for_delivery` | G4 and G5 pass | All gates cleared |
| `executing` | `waiting_for_context` | Execution requires clarification | Missing information |
| `executing` | `blocked` | External dependency or max retries | Unresolvable issue |
| `executing` | `cancelled` | Operator cancels | Explicit cancellation |
| `qa_failed` | `executing` | Fix applied, rework cycle < 3 | Agent remediates |
| `qa_failed` | `blocked` | Rework cycle >= 3 | Max rework exceeded |
| `qa_failed` | `cancelled` | Operator cancels | Explicit cancellation |
| `blocked` | `executing` | Operator unblocks | External dependency resolved |
| `blocked` | `planned` | Operator requests re-plan | Scope or approach change needed |
| `blocked` | `cancelled` | Operator cancels | Explicit cancellation |
| `ready_for_delivery` | `awaiting_approval` | Prod deployment or risk-triggered test | Deployment approval required |
| `ready_for_delivery` | `delivered` | Deployment approval granted or auto-approved | Artifacts deployed |
| `ready_for_delivery` | `executing` | Delivery review finds issues | Rework required |
| `ready_for_delivery` | `cancelled` | Operator cancels | Explicit cancellation |
| `delivered` | `closed` | Handoff confirmed, documentation finalized | Operator confirms closure |
| `delivered` | `executing` | Post-delivery issue found | Rework required |
| `cancelled` | (terminal) | No transitions out | Final state |
| `closed` | (terminal) | No transitions out | Final state |

---

## 5. State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> received

    received --> triaged : G0 passes
    received --> waiting_for_context : Needs clarification
    received --> cancelled : Operator cancels

    triaged --> planned : Plan created
    triaged --> waiting_for_context : Needs info
    triaged --> cancelled : Operator cancels

    waiting_for_context --> triaged : Info received (triage)
    waiting_for_context --> planned : Info received (planning)
    waiting_for_context --> executing : Info received (execution)
    waiting_for_context --> blocked : Timeout exceeded
    waiting_for_context --> cancelled : Operator cancels

    planned --> awaiting_approval : G1 needs approval
    planned --> executing : G1 auto-approved
    planned --> waiting_for_context : Needs info
    planned --> cancelled : Operator cancels

    awaiting_approval --> executing : Approved
    awaiting_approval --> planned : Denied
    awaiting_approval --> blocked : Timeout exceeded
    awaiting_approval --> cancelled : Operator cancels

    executing --> awaiting_approval : Risk trigger
    executing --> qa_failed : G3 fails
    executing --> ready_for_delivery : G4+G5 pass
    executing --> waiting_for_context : Needs info
    executing --> blocked : Dependency/max retries
    executing --> cancelled : Operator cancels

    qa_failed --> executing : Fix applied
    qa_failed --> blocked : Max rework exceeded
    qa_failed --> cancelled : Operator cancels

    blocked --> executing : Unblocked
    blocked --> planned : Re-plan needed
    blocked --> cancelled : Operator cancels

    ready_for_delivery --> awaiting_approval : Prod/risk deploy
    ready_for_delivery --> delivered : Deploy approved
    ready_for_delivery --> executing : Issues found
    ready_for_delivery --> cancelled : Operator cancels

    delivered --> closed : Confirmed
    delivered --> executing : Post-delivery issue

    closed --> [*]
    cancelled --> [*]
```

---

## 6. Retry Rules

### 6.1 Retry Policy

| Parameter | Value |
|-----------|-------|
| Maximum retries per capability | 3 |
| Backoff strategy | Exponential: 1s, 2s, 4s |
| Retry scope | Individual capability step, not entire request |
| Retryable errors | Transient errors only (network timeout, throttling, temporary service unavailability) |
| Non-retryable errors | Permanent errors (invalid configuration, permission denied, schema mismatch) |

### 6.2 After Max Retries

When a capability exhausts its retry budget:

1. Log an `error` event with classification `permanent` in the execution journal.
2. Transition the request to `blocked` state.
3. Notify the operator with error details and retry history.

---

## 7. Idempotency Contract

Every capability executed by the agent must be safely re-runnable:

- Use MERGE/UPSERT patterns instead of INSERT for data operations.
- Use CREATE IF NOT EXISTS for artifact creation.
- Use conditional updates (check current state before applying change).
- Record capability execution IDs to detect duplicate execution.
- If a capability has already been successfully executed (detected via checkpoint), skip it on resume.

---

## 8. Checkpointing

### 8.1 Checkpoint Triggers

A checkpoint is created:

- Before each capability step begins.
- After each capability step completes successfully.
- Before each quality gate evaluation.
- After each state transition.

### 8.2 Checkpoint Format

```json
{
  "checkpoint_id": "CKP-{request_id}-{seq}",
  "request_id": "REQ-xxx",
  "state": "executing",
  "capability_index": 3,
  "capability_name": "create_bronze_table",
  "status": "pending|completed",
  "artifacts_created": ["lh_bronze_sales.bronze_customers"],
  "timestamp": "2026-03-24T10:00:00Z",
  "resumable": true,
  "context_snapshot": {}
}
```

### 8.3 Checkpoint Storage

Checkpoints are stored in `/customers/{customer_id}/{project_id}/checkpoints/`.

---

## 9. Resume Protocol

When resuming from a checkpoint:

1. Load the last successful checkpoint for the request.
2. Verify the current state matches the checkpoint state.
3. Verify all artifacts listed in the checkpoint still exist and are unchanged.
4. If verification passes, continue from the next capability step.
5. If verification fails, log a discrepancy, transition to `blocked`, and notify the operator.

---

## 10. Rollback Integration

When rollback is required during execution:

- Reference `/policies/release-and-rollback.md` for rollback class definitions and procedures.
- Rollback scope is determined by the artifacts created since the last successful checkpoint.
- Rollback does not change the request state directly; state transitions follow the standard table above.

---

## 11. Concurrency Management

### 11.1 Concurrency Limits

| Scope | Maximum Concurrent |
|-------|-------------------|
| Per project | 1 active request in `executing` state |
| Per customer | 3 active requests in `executing` state across all projects |
| Global | No hard limit (governed by capacity) |

### 11.2 Queue Management

When a request cannot start due to concurrency limits:

- The request remains in `planned` or `awaiting_approval` state.
- The request is placed in a FIFO queue per project.
- When a slot opens, the next queued request is promoted.

### 11.3 Queue Fairness

| Rule | Threshold | Action |
|------|-----------|--------|
| Aging promotion | Queue time exceeds 2x the tier SLO target | Promote one priority level (max one promotion) |
| Hard ceiling | Queue time exceeds 3x the tier SLO target | Must begin execution or escalate to operator |

SLO targets by tier:

| Tier | SLO Target |
|------|-----------|
| Tier 1 | 4 business hours |
| Tier 2 | 2 business days |
| Tier 3 | 5 business days |

---

## 12. Escalation Thresholds

| Condition | Tier 1 | Tier 2 | Tier 3 |
|-----------|--------|--------|--------|
| Time in `waiting_for_context` | 8 hours | 4 hours | 2 hours |
| Time in `awaiting_approval` | 24 hours | 10 hours | 5 hours |
| Time in `blocked` | 24 hours | 8 hours | 4 hours |
| Time in `qa_failed` | 12 hours | 6 hours | 3 hours |

When an escalation threshold is reached, the agent logs an `escalation` event and notifies the next authority level per `/policies/approval-matrix.md`.

---

## 13. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/quality-gates.md` | Gate evaluations trigger state transitions |
| `/policies/approval-matrix.md` | Approval requirements at transition guards |
| `/policies/release-and-rollback.md` | Rollback procedures during execution |
| `/policies/clarification-and-assumptions.md` | `waiting_for_context` transitions |
| `/policies/observability-and-metrics.md` | `status_change` and `checkpoint_created` events |

---

## 14. v3.3 Cross-Reference Updates

This section is reserved for cross-reference notes added by v3.3.x extension packs.

---

## 15. v3.3 Extension: Additional Blocked Reason Codes

The `blocked` state supports the following specific reason codes for enhanced traceability. These extend the existing blocked state semantics without altering the canonical state model.

| Reason Code | Trigger | Resolution |
|------------|---------|------------|
| `paused_by_operator` | Operator explicitly pauses the request per `/policies/service-packaging-guardrails.md` | Operator resumes the request |
| `paused_by_customer` | Customer requests a pause (e.g., budget hold, priority shift) | Customer confirms readiness to resume |
| `freeze_period` | Current time falls within a defined freeze period per `/policies/change-windows-freeze.md` | Freeze period expires or emergency exception granted for SEV-1/SEV-2 |
| `dependency_incident` | A dependency is affected by an active incident per `/policies/incident-sre-mode.md` | Incident resolved and dependency validated |
| `capacity_exceeded` | Workspace capacity budget would be exceeded by the operation per `/policies/capacity-finops-performance.md` | Capacity freed or budget increased |

These reason codes are recorded in the execution journal `status_change` event details. They do not introduce new states — `blocked` remains the canonical state.

---

## 16. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.1.0 | 2026-03-25 | v3.3.1 extension: additional blocked reason codes for service packaging, freeze periods, and incidents |
| 1.0.0 | 2026-03-24 | Initial release |
