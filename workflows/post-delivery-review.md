# Workflow: Post-Delivery Review

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team

---

## 1. Purpose

This workflow governs the post-delivery learning capture process that is triggered after a request reaches the `closed` state. It systematically reviews decision confidence, near-miss events, pattern candidates, efficiency metrics, and defect linkages to produce structured learning records that feed back into the knowledge refresh cycle.

---

## 2. Scope

Covers the learning capture process for every request that transitions to `closed` state. Produces structured learning records stored in the Control Metadata Lakehouse and routes actionable findings to the appropriate review or promotion workflows.

---

## 3. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Trigger | Request transitions to `closed` state |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/customer-context.yaml` |
| Execution journal | Execution journal for the request is available with gate results, rework events, and timing data |

---

## 4. Step Table

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 1 | `data-validator` | **Decision confidence review** — Retrieve AI decision confidence scores recorded during execution (classification, tier assignment, assumption decisions). Compare confidence scores against actual outcomes (gate pass/fail, rework required, customer acceptance). Flag calibration discrepancies where confidence was high but outcome was negative, or confidence was low but outcome was positive. Produce calibration learning records for each discrepancy. | -- |
| 2 | `troubleshooter` | **Near-miss identification** — Review the execution journal for gate failure events that were subsequently resolved. Review rework events where a quality gate initially failed before passing on retry. Capture near-miss learning records documenting the root cause of each gate failure, the resolution applied, and preventive measures for future requests. | -- |
| 3 | `request-analyst` | **Pattern candidate flagging** — Identify solutions built from scratch (not derived from existing templates or patterns) that passed all quality gates on first attempt. Evaluate whether these solutions represent reusable patterns for future engagements. Create pattern candidate learning records with the solution description, applicability scope, and template extraction feasibility. | -- |
| 4 | `orchestrator` | **Efficiency analysis** — Compare actual cycle time (elapsed time from `received` to `closed`) against the estimated cycle time recorded at `planned` state. Record deviations with contributing factors (blocking clarifications, approval delays, rework cycles, external dependencies). Produce efficiency learning records for deviations exceeding 20% of the estimate. | -- |
| 5 | `data-validator` | **Defect linkage** — Check for post-delivery defects reported against assets delivered in prior requests for the same customer project. Link any discovered defects to the current request's delivery to identify systemic quality gaps. Create defect learning records documenting the defect, its root cause, and the gap in the quality gate process that allowed it through. | -- |
| 6 | `orchestrator` | **Learning record production** — Produce structured learning records per `/schemas/learning-record.schema.yaml` for all findings from Steps 1-5. Store all learning records in the Control Metadata Lakehouse learning domain tables. Tag each record with the request ID, customer ID, project ID, and learning category (calibration, near-miss, pattern-candidate, efficiency, defect). | G3 |
| 7 | `orchestrator` | **Promotion routing** — Route calibration learning records to operator for review and confidence model adjustment. Route near-miss learning records to operator for process improvement review. Route pattern candidate learning records to `/workflows/knowledge-refresh.md` for assessment and potential promotion into shared templates. Route defect learning records to operator for quality gate enhancement review. | -- |

---

## 5. State Progression

The post-delivery review is a sub-process that runs after the parent request reaches `closed`. It does not alter the parent request state.

```
(parent request: closed) -> post-delivery review executes as background process
```

If the post-delivery review itself is tracked as a request, it follows:

```
received -> triaged -> executing -> delivered -> closed
```

1. **received -> triaged**: Review triggered by parent request closure.
2. **triaged -> executing**: Steps 1-6 execute sequentially.
3. **executing -> delivered**: All learning records produced and stored.
4. **delivered -> closed**: All records routed to appropriate reviewers or workflows.

---

## 6. Learning Record Categories

| Category | Source Step | Routing Destination |
|----------|-----------|-------------------|
| `calibration` | Step 1 | Operator review for confidence model adjustment |
| `near-miss` | Step 2 | Operator review for process improvement |
| `pattern-candidate` | Step 3 | `/workflows/knowledge-refresh.md` for promotion assessment |
| `efficiency` | Step 4 | Operator review for estimation improvement |
| `defect` | Step 5 | Operator review for quality gate enhancement |

---

## 7. Exit Conditions

| Condition | Description |
|-----------|-------------|
| All records produced | Learning records for all applicable categories have been created and stored in the Control Metadata Lakehouse |
| All records routed | Each learning record has been routed to the appropriate destination (operator review or knowledge refresh workflow) |
| No pending analysis | All five analysis steps have completed; no steps deferred or skipped |

---

## 8. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Execution journal unavailable | `triaged` | `blocked` | Request execution journal reconstruction from available gate reports and state transition logs |
| Confidence scores not recorded | `executing` | `executing` | Skip calibration analysis for this request; flag gap for future process enforcement |
| Learning record schema validation fails | `executing` | `qa_failed` | Correct record format and re-validate against `/schemas/learning-record.schema.yaml` |
| Knowledge refresh workflow unavailable | `executing` | `executing` | Queue pattern candidate records for later routing; complete remaining steps |

---

## 9. Integration Points

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and `closed` state definition |
| `/policies/post-delivery-learning.md` | Learning capture requirements and record standards |
| `/policies/quality-gates.md` | Gate definitions referenced in near-miss analysis |
| `/workflows/knowledge-refresh.md` | Destination for pattern candidate promotion |
| `/schemas/learning-record.schema.yaml` | Learning record structure and validation |
| `/skills/request-analyst.md` | Pattern candidate identification |
| `/skills/data-validator.md` | Confidence review and defect linkage |
| `/skills/troubleshooter.md` | Near-miss root cause analysis |

---

## 10. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-25 | Initial release |
