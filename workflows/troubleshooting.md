# Workflow: Troubleshooting

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Workload Type:** `troubleshooting`
**Typical Tier:** Tier 1
**Quality Gates:** G0, G4 (conditional), G5 (conditional)

---

## 1. Purpose

This workflow governs the investigation and diagnosis of issues without necessarily implementing a fix. The primary deliverable is a findings report with actionable recommendations. If a fix is warranted, this workflow transitions to the `bug-fix` workflow. Troubleshooting is appropriate when the root cause is unknown, when the operator needs an investigation before committing to a fix, or when the issue may not be a defect.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Request type | Reported issue, unexpected behavior, or question requiring investigation |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/` |
| Project context | Project context exists (may or may not have deployed artifacts) |
| Issue evidence | Some evidence of the issue exists (error message, unexpected output, user report) |
| Workspace access | Target Fabric workspace is accessible at Delivery permission tier |

---

## 3. Required Inputs

- Issue description: what was observed, when, and by whom
- Target environment (dev, test, prod)
- Any error messages, logs, or screenshots
- Expected behavior (if known)
- Urgency level (informational, time-sensitive, blocking)

---

## 4. Step Table

| Step | Capability | Activity | Quality Gate |
|------|-----------|----------|-------------|
| 1 | `request-analyst` | Classify request as `troubleshooting`, assign Tier 1, assess urgency, generate routing manifest | G0 |
| 2 | `environment-scout` | Discover workspace topology, locate relevant artifacts, assess current environment state and health | -- |
| 3 | `source-data-analyst` | Symptom analysis: reproduce or observe the reported issue; collect diagnostic data | -- |
| 4 | `source-data-analyst` | Hypothesis formation: generate ranked list of potential root causes based on symptoms and data lineage | -- |
| 5 | `fabric-engineer` | Investigation: systematically test each hypothesis; trace data through pipeline layers; inspect configurations | -- |
| 6 | `documentation-engineer` | Findings report: document root cause (confirmed or probable), evidence, impact, and recommendations | G4 (conditional) |
| 7 | `orchestrator` | Recommendation delivery: present findings to operator with recommended next steps | G5 (conditional) |

---

## 5. State Progression

```
received -> triaged -> planned -> executing -> ready_for_delivery -> delivered -> closed
```

Typical state flow:

1. **received -> triaged**: G0 passes; request classified as `troubleshooting`, Tier 1.
2. **triaged -> planned**: Investigation plan defined with hypothesis list.
3. **planned -> executing**: No G1 required for troubleshooting. Auto-progresses.
4. **executing**: Steps 3-6 execute. Investigation proceeds without approval gates.
5. **executing -> ready_for_delivery**: Findings report assembled. G4 conditional (required when findings should be documented). G5 conditional (required when deliverables produced).
6. **ready_for_delivery -> delivered**: Findings delivered to operator.
7. **delivered -> closed**: Operator acknowledges findings. Or transitions to `bug-fix` workflow.

---

## 6. Approval Points

| Point | Gate | Environment Behavior |
|-------|------|---------------------|
| Documentation review | G4 | Conditional: required when investigation produces findings that should be documented |
| Delivery readiness | G5 | Conditional: required when deliverables include actionable recommendations requiring operator sign-off |

Troubleshooting has minimal approval overhead by design. The primary control is the findings report quality, not execution gates.

---

## 7. Expected Outputs

| Output | Description |
|--------|-------------|
| Findings report | Documented investigation results: root cause, evidence, impact assessment |
| Hypothesis log | Ranked list of hypotheses tested with results for each |
| Diagnostic evidence | Logs, query results, data samples, and screenshots collected during investigation |
| Recommendations | Actionable next steps: fix via `bug-fix` workflow, enhancement, configuration change, or no action |
| Change log | Record of any diagnostic actions that modified artifacts (conditional) |

---

## 8. Definition of Done Reference

DoD items for `troubleshooting` per `/policies/definition-of-done.md` Section 3:

- G0 Request Intake passed (mandatory)
- Request summary (mandatory)
- Code committed (conditional: when diagnostic scripts should be preserved)
- G4 Documentation Review (conditional: when findings should be documented)
- G5 Delivery Readiness (conditional: when deliverables are produced)
- Change log (conditional: when diagnostic actions modified any artifact)

---

## 9. Hypothesis-Driven Investigation

The agent follows a structured hypothesis-driven approach:

| Phase | Activity | Output |
|-------|----------|--------|
| Symptom collection | Gather all available evidence: error messages, logs, data samples, timestamps | Symptom inventory |
| Hypothesis generation | Propose ranked root cause candidates based on symptoms and domain knowledge | Hypothesis list (ranked by likelihood) |
| Hypothesis testing | Test each hypothesis systematically, starting with most likely | Test results per hypothesis |
| Root cause confirmation | Confirm or rule out root cause with evidence | Confirmed root cause or "probable" with confidence level |
| Impact assessment | Determine scope of impact: which artifacts, which data, which consumers affected | Impact summary |
| Recommendation | Propose next steps based on confirmed root cause and impact | Actionable recommendation |

---

## 10. Transition to Bug Fix

When troubleshooting confirms a defect that warrants correction:

1. The troubleshooting request transitions to `delivered` with findings report.
2. A new `bug-fix` request is created referencing the troubleshooting findings.
3. The bug-fix request inherits the root cause analysis from the troubleshooting findings.
4. The troubleshooting request transitions to `closed` once the bug-fix request is created.

The operator may also decide that no fix is needed (e.g., expected behavior, configuration issue resolved during investigation, or risk-accepted known limitation). In that case, the troubleshooting request transitions directly to `closed`.

---

## 11. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Insufficient evidence | `received` | `waiting_for_context` | Request additional evidence from operator |
| Cannot reproduce issue | `executing` | `waiting_for_context` | Request reproduction steps or additional context |
| All hypotheses ruled out | `executing` | `blocked` | Escalate to operator; may need external expertise |
| Investigation modifies artifacts | `executing` | `executing` | Log all changes; ensure reversibility |
| Access denied to required artifacts | `executing` | `blocked` | Request permission elevation or operator assistance |

---

## 12. Investigation Safety Rules

| Rule | Description |
|------|-------------|
| Read-only default | Investigation should be read-only unless write access is explicitly needed |
| Diagnostic isolation | Diagnostic queries should not affect production workloads (use READ_UNCOMMITTED or copies) |
| Change logging | Any modification made during investigation must be logged in the execution journal |
| Rollback readiness | Any diagnostic change must be reversible; document the rollback before making the change |
| No speculative fixes | Do not apply fixes during troubleshooting; transition to `bug-fix` workflow for fixes |

---

## 13. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine and transition rules |
| `/policies/quality-gates.md` | Gate criteria (G0, G4, G5 only for this workflow) |
| `/policies/definition-of-done.md` | DoD checklist for `troubleshooting` |
| `/policies/clarification-and-assumptions.md` | Clarification requests during investigation |
| `/workflows/bug-fix.md` | Downstream workflow when a defect is confirmed |
| `/workflows/enhancement.md` | Alternative if findings suggest improvement rather than defect |
| `/skills/orchestrator.md` | Workflow execution and coordination |
| `/skills/request-analyst.md` | Request classification and urgency assessment |
| `/skills/environment-scout.md` | Workspace discovery and health assessment |
| `/skills/source-data-analyst.md` | Symptom analysis and data lineage tracing |
| `/skills/fabric-engineer.md` | Hypothesis testing and artifact inspection |
| `/skills/documentation-engineer.md` | Findings report creation |

---

## 14. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
