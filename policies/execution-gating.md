# Execution Gating Policy
# ============================================================================
# Version     : 1.0.0
# Effective   : 2026-03-25
# Authority   : CLAUDE.md Layer 2 (policy)
# Supersedes  : Advisory approval model in approval-matrix.md Section 7
# ============================================================================
#
# This policy establishes HARD approval-bound execution gating as a
# non-negotiable system constraint. No execution proceeds without a valid
# approval token. No exceptions.

---

## 1. PURPOSE AND SCOPE

This policy converts the approval model from **advisory** (execution continues
on denial) to **binding** (execution terminates immediately on denial or
absence of approval).

**Scope:** Every workflow step, notebook execution, pipeline activity, and
tool invocation that modifies state in silver, gold, or production environments.

**Classification:** This is a **Deterministic** policy (AI Decision Policy
category 1). No confidence threshold applies — the rule is binary.

---

## 2. CORE CONSTRAINT

```
IF approval_state != "approved" THEN execution MUST terminate immediately.
```

This constraint is:
- **Non-negotiable** — no override mechanism exists below Tenant-Admin tier.
- **Non-bypassable** — the execution guard is imported before any business logic.
- **Non-deferrable** — approval cannot be obtained mid-execution.
- **Audited** — every gate check is logged to the control metadata lakehouse.

---

## 3. APPROVAL STATE MODEL

### 3.1 Valid States

| State | Meaning | Execution Permitted |
|---|---|---|
| `approved` | Operator granted approval with valid, non-expired token | YES |
| `approved_with_conditions` | Approved subject to stated conditions being met | YES (conditions verified) |
| `denied` | Operator explicitly denied approval | **NO — HARD STOP** |
| `pending` | Approval requested but not yet decided | **NO — HARD STOP** |
| `expired` | Previously approved but token has expired | **NO — HARD STOP** |
| `not_requested` | No approval request exists for this operation | **NO — HARD STOP** |

### 3.2 Only `approved` and `approved_with_conditions` permit execution.

All other states — including absence of any approval record — result in
immediate termination. There is no "default allow."

---

## 4. IMPACT CLASSIFICATION AND GATE REQUIREMENTS

### 4.1 Impact Levels

| Impact Level | Description | Approval Required | Gate Type |
|---|---|---|---|
| `critical` | Gold schema changes, fact grain changes, SK strategy changes, conformed dim changes, data contract breaking changes | ALL environments including dev | **Hard gate** |
| `high` | Gold table writes, silver SCD2 changes, cross-customer operations | ALL environments including dev | **Hard gate** |
| `medium` | Silver standard transforms, contract validations, view creation | Test + Prod | **Hard gate in test/prod; soft gate in dev** |
| `low` | Read-only operations, profiling, documentation | None | No gate |

### 4.2 Operation-to-Impact Mapping

| Operation | Impact Level | Approval Gate |
|---|---|---|
| Write to `gold.*` (any table) | `high` | Hard gate — all environments |
| Write to `gold.fact_*` | `critical` | Hard gate — all environments |
| Write to `gold.dim_*` (conformed) | `critical` | Hard gate — all environments |
| Modify gold schema | `critical` | Hard gate — all environments |
| Create/alter gold views | `medium` | Hard gate in test/prod |
| Write to `silver.*_scd2` | `high` | Hard gate — all environments |
| Write to `silver.*` (standard) | `medium` | Hard gate in test/prod |
| Contract validation (read-only) | `low` | No gate |
| Bronze ingest | `medium` | Hard gate in test/prod |
| Read-only / profiling | `low` | No gate |

---

## 5. EXECUTION GUARD SPECIFICATION

### 5.1 Guard Module

Every notebook MUST import `lib_execution_guard` and call
`ExecutionGuard.require_approval()` before any write operation.

```python
from lib_execution_guard import ExecutionGuard

guard = ExecutionGuard(
    control_lakehouse=control_lakehouse,
    operation="gold_fact_write",
    artifact_name="nb_gold_fact_sales",
    environment=environment,
    customer_id=customer_id,
    approval_token=approval_token,    # passed by orchestrator
)

# This call either returns (approved) or raises ExecutionGatedError (all other states)
guard.enforce()
```

### 5.2 Guard Behaviour

| Condition | Behaviour |
|---|---|
| Valid approval token found, not expired, decision = `approved` | Return — execution proceeds |
| Valid token, decision = `approved_with_conditions` | Verify conditions met, then return |
| Token present, decision = `denied` | Raise `ExecutionGatedError` — HARD STOP |
| Token present, decision = `pending` | Raise `ExecutionGatedError` — HARD STOP |
| Token present but expired | Raise `ExecutionGatedError` — HARD STOP |
| No token provided | Raise `ExecutionGatedError` — HARD STOP |
| No matching approval record in metadata | Raise `ExecutionGatedError` — HARD STOP |
| Guard module not imported | Notebook fails at import — cannot execute |

### 5.3 ExecutionGatedError

`ExecutionGatedError` inherits from `SystemExit` to prevent catch-all
exception handlers from suppressing it. The error:

1. Logs the denial to `journal_execution_log` with status `gated`.
2. Logs the gate check to `approval_gate_checks` table.
3. Returns a structured response:

```json
{
    "status": "BLOCKED",
    "reason": "Approval denied | not present | expired",
    "operation": "gold_fact_write",
    "artifact": "nb_gold_fact_sales",
    "environment": "dev",
    "approval_token": "apv-REQ-001-003",
    "gate_check_id": "gc-...",
    "remediation": "Re-issue request with approval_token where decision = approved"
}
```

4. Calls `sys.exit(78)` — exit code 78 = "configuration error" (reserved for gating).

---

## 6. PIPELINE ENFORCEMENT

### 6.1 Approval Gate Activities

The orchestration pipeline MUST include explicit approval gate activities
before any stage that writes to silver or gold:

```
Stage 0: Request Approval (blocking)
  ↓ approval_state == approved
Stage 1: Contract Validation (read-only, no gate needed)
  ↓
Stage 2: Silver Transforms (gated per notebook)
  ↓
Stage 2.5: Gold Approval Gate (blocking — separate approval for gold writes)
  ↓ approval_state == approved
Stage 3: Gold Dimensions (gated per notebook)
  ↓
Stage 4: Gold Fact (gated per notebook)
  ↓
Stage 5: Gold Views (gated in test/prod)
```

### 6.2 Pipeline Failure Behaviour

If any approval gate activity receives `denied`:
- Pipeline transitions to `Failed` state.
- All downstream activities are skipped.
- Pipeline output includes `BLOCKED` status with denial reason.
- No retry is attempted — operator must re-invoke with new approval.

---

## 7. DENIAL HANDLING

### 7.1 On Denial

When the operator selects "No" (denial):

1. Execution terminates **immediately** — no further steps, no tool usage.
2. System returns:
   ```
   Status: BLOCKED
   Reason: Approval denied by {approver} at {timestamp}
   Operation: {operation}
   Artifact: {artifact}
   ```
3. All in-flight operations are rolled back where possible.
4. The denial is recorded in `approval_gate_checks` with `enforcement_result = blocked`.
5. **No silent continuation** — the system MUST NOT proceed past the gate.

### 7.2 On Missing Approval

When no approval token is provided:

1. Same behaviour as denial — execution terminates immediately.
2. System returns analysis only (what would execute, what approval is needed).
3. No write operations of any kind are permitted.

---

## 8. APPROVAL RE-ENTRY MODEL

### 8.1 Re-invocation

To proceed after a denial or missing approval:

1. Operator must explicitly re-issue the request with `approval_token` set to
   a valid, non-expired approval ID where `decision = approved`.
2. The system re-evaluates the gate — it does NOT cache previous checks.
3. If the approval has expired between re-issuance and execution, the gate blocks again.

### 8.2 Approval Token Lifecycle

```
requested → pending → approved/denied → expired
                         ↓
                    (if approved) → consumed (on successful execution)
```

Tokens are single-use for `critical` operations and multi-use within expiry
for `high` and `medium` operations.

---

## 9. AUDIT AND OBSERVABILITY

### 9.1 Gate Check Log

Every `guard.enforce()` call writes to `{control_lakehouse}.approval_gate_checks`:

| Field | Type | Description |
|---|---|---|
| `gate_check_id` | string | Unique ID for this check |
| `approval_token` | string | Token evaluated (or "NONE") |
| `operation` | string | Operation being gated |
| `artifact_name` | string | Notebook or pipeline activity |
| `environment` | string | Target environment |
| `customer_id` | string | Customer scope |
| `impact_level` | string | critical / high / medium / low |
| `approval_state` | string | State found: approved / denied / pending / expired / not_found |
| `enforcement_result` | string | allowed / blocked |
| `checked_at` | timestamp | UTC timestamp of check |
| `error_message` | string | Reason for block (if blocked) |

### 9.2 Metrics

The following metrics MUST be tracked:
- Gate checks per hour (total, allowed, blocked)
- Denial rate by operation type
- Average approval latency (pending → approved/denied)
- Expired token rate

---

## 10. NON-COMPLIANCE

### 10.1 Enforcement Failures

If a notebook is found to execute a write operation without importing and
calling `lib_execution_guard`:

- The notebook fails G2 (code review) quality gate.
- The notebook MUST NOT be promoted to test or production.
- The omission is classified as a **SEV-2 security incident**.

### 10.2 Guard Bypass Attempts

Any attempt to:
- Catch and suppress `ExecutionGatedError`
- Remove the guard import
- Hardcode `approval_state = "approved"`
- Skip the guard call before write operations

Is classified as a **policy violation** and the artifact is rejected at G5.

---

## 11. PRECEDENCE

This policy has **Layer 2** authority (same as all policies).

When this policy conflicts with other policies:
- This policy wins over `approval-matrix.md` Section 7 (denial handling) —
  denial is now a hard stop, not a transition to `planned`.
- This policy wins over any workflow that auto-progresses past approval gates.
- `CLAUDE.md` (Layer 1) can override this policy via explicit declaration only.

---

*End of execution-gating.md v1.0.0*
