# Incident and SRE Mode Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All production incidents, service disruptions, and reliability events across customer engagements.

---

## 1. Purpose

This policy defines the incident severity classification, response targets, lifecycle stages, known-error database management, and post-incident review process. It ensures that production issues are triaged rapidly, communicated clearly, resolved systematically, and prevented from recurring.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Incident | An unplanned interruption or degradation of a delivered service or data pipeline |
| SRE Mode | An operational state where the team prioritises incident resolution over new delivery work |
| Known Error | A documented incident pattern with a confirmed root cause and a workaround or permanent fix |
| Post-Incident Review (PIR) | A structured analysis conducted after incident resolution to identify root causes and preventive actions |
| Responder | The person or team actively working to resolve an incident |
| Incident Commander | The person coordinating the overall incident response for SEV-1 and SEV-2 incidents |

---

## 3. Four Severity Levels

### 3.1 SEV-1 — Critical

**Definition:** Complete loss of data pipeline execution or data availability for a production customer. Semantic models and reports are non-functional. Data freshness SLA is breached or imminent.

**Response targets:**

| Metric | Target |
|---|---|
| Acknowledgement | 15 minutes |
| Initial assessment | 30 minutes |
| First update to stakeholders | 45 minutes |
| Ongoing update cadence | Every 30 minutes |
| Resolution target | 4 hours |
| Post-incident review | Within 3 business days |

**Characteristics:**
- All delivery work for the affected customer is suspended.
- SRE Mode is activated for the responding team.
- An incident commander is assigned immediately.
- Customer stakeholder is notified within the first update window.
- Escalation to platform team occurs if resolution is not achieved within 2 hours.
- Work item transitions to `blocked` state.

### 3.2 SEV-2 — High

**Definition:** Significant degradation of a production pipeline or data quality issue affecting downstream consumers. Partial data loss or corruption detected. Performance degradation exceeding 50% of baseline.

**Response targets:**

| Metric | Target |
|---|---|
| Acknowledgement | 30 minutes |
| Initial assessment | 1 hour |
| First update to stakeholders | 2 hours |
| Ongoing update cadence | Every 2 hours |
| Resolution target | 8 hours |
| Post-incident review | Within 5 business days |

**Characteristics:**
- Delivery work continues for unaffected artefacts.
- An incident commander is assigned.
- Customer stakeholder is notified at the first update.
- Workaround implementation is prioritised if a permanent fix requires more than the resolution target.
- Work item transitions to `blocked` state.

### 3.3 SEV-3 — Medium

**Definition:** Non-critical pipeline failure with limited downstream impact. A single notebook or pipeline activity fails but does not affect overall data freshness. Data quality threshold breach for non-critical metrics.

**Response targets:**

| Metric | Target |
|---|---|
| Acknowledgement | 2 hours |
| Initial assessment | 4 hours |
| First update to stakeholders | Next business day |
| Ongoing update cadence | Daily |
| Resolution target | 2 business days |
| Post-incident review | Within 10 business days (optional for isolated issues) |

**Characteristics:**
- Delivery work continues normally.
- No incident commander required; assigned to the delivery engineer.
- Customer stakeholder is notified if the issue persists beyond the resolution target.
- Work item transitions to `qa_failed` state.

### 3.4 SEV-4 — Low

**Definition:** Cosmetic issue, non-blocking warning, or minor configuration discrepancy that does not affect data accuracy, freshness, or availability.

**Response targets:**

| Metric | Target |
|---|---|
| Acknowledgement | 1 business day |
| Initial assessment | 2 business days |
| First update to stakeholders | Not required unless requested |
| Ongoing update cadence | Weekly if open |
| Resolution target | 5 business days |
| Post-incident review | Not required |

**Characteristics:**
- Normal delivery work continues.
- Resolved during standard work cycles.
- No state transition required; tracked as a maintenance item.

---

## 4. Five-Stage Incident Lifecycle

### 4.1 Stage 1 — Detection

Incidents are detected through:

| Source | Method |
|---|---|
| Automated monitoring | Pipeline failure alerts, data quality check failures, performance threshold breaches |
| Customer report | Customer stakeholder reports an issue via agreed communication channel |
| Scheduled validation | Periodic data validation runs detect anomalies |
| Drift detection | Schema drift detection per `/policies/data-contracts-and-drift.md` identifies breaking changes |
| Cross-reference check | Environment scout discovers discrepancies between expected and actual state |

Upon detection, an incident record is created with: detection source, affected customer, affected artefacts, observed symptoms, and initial severity assessment.

### 4.2 Stage 2 — Triage

Triage determines the severity, scope, and assignment:

1. **Severity assignment** — Classify per Section 3 based on impact and urgency.
2. **Scope determination** — Identify all affected artefacts, data flows, and downstream consumers.
3. **Assignment** — Assign a responder (SEV-3/4) or incident commander (SEV-1/2).
4. **Known-error check** — Search the known-error database for matching patterns (Section 5).
5. **Initial communication** — Notify relevant stakeholders per the severity response targets.
6. **State transition** — Work item transitions to `blocked` (SEV-1/2) or `qa_failed` (SEV-3).

### 4.3 Stage 3 — Investigation

Investigation follows a structured approach:

1. **Gather evidence** — Collect logs, error messages, execution metrics, and data samples.
2. **Timeline reconstruction** — Determine when the issue started and what changed.
3. **Hypothesis formation** — Develop candidate root causes based on evidence.
4. **Hypothesis testing** — Validate or eliminate each candidate through targeted investigation.
5. **Root cause confirmation** — Document the confirmed root cause with supporting evidence.
6. **Impact assessment** — Quantify the blast radius per `/policies/change-impact-blast-radius.md`.

During investigation, updates are provided to stakeholders per the cadence defined for the severity level.

### 4.4 Stage 4 — Resolution

Resolution proceeds through:

1. **Workaround** (if available) — Implement a temporary fix to restore service while developing a permanent solution. Workarounds must be documented and have a defined expiry.
2. **Permanent fix** — Develop, test, and deploy the permanent resolution.
3. **Verification** — Confirm the fix resolves the issue without introducing new problems.
4. **Regression testing** — Run applicable regression tests per `/policies/regression-benchmark-harness.md`.
5. **Quality gates** — Re-run all applicable quality gates before restoration.
6. **Restoration** — Return the affected artefacts to normal operation.
7. **State transition** — Work item transitions from `blocked`/`qa_failed` to `executing` (if further work needed) or `ready_for_delivery` (if fix is the final deliverable).

For SEV-1 and SEV-2 incidents, resolution changes may use the emergency change window per `/policies/change-windows-freeze.md`, bypassing the standard window requirement with post-action documentation.

### 4.5 Stage 5 — Closure

Closure completes the incident lifecycle:

1. **Stakeholder confirmation** — Customer or stakeholder confirms the issue is resolved.
2. **Documentation** — Incident record is completed with root cause, resolution, timeline, and lessons learned.
3. **Known-error update** — If the incident reveals a new pattern, the known-error database is updated (Section 5).
4. **Metrics update** — Incident metrics are recorded for reporting and trend analysis.
5. **Post-incident review** — Scheduled per the severity response targets (Section 6).
6. **Learning capture** — Relevant findings are logged per `/policies/post-delivery-learning.md`.

---

## 5. Known-Error Database

### 5.1 Structure

Each known-error entry contains:

| Field | Description |
|---|---|
| error_id | Unique identifier following pattern `ke_{domain}_{sequence}` |
| title | Concise description of the error pattern |
| symptoms | Observable symptoms that indicate this error |
| root_cause | Confirmed root cause explanation |
| affected_artefacts | Types of artefacts susceptible to this error |
| detection_method | How this error is typically detected |
| workaround | Temporary resolution steps (if available) |
| permanent_fix | Permanent resolution steps |
| prevention | Steps to prevent recurrence |
| related_incidents | List of incident IDs where this error has occurred |
| status | Active, resolved (permanent fix available), or deprecated |

### 5.2 Maintenance

- New entries are created during incident closure when a novel error pattern is identified.
- Existing entries are updated when new incidents reveal additional symptoms or improved workarounds.
- Entries are reviewed quarterly for continued relevance.
- Deprecated entries are archived but remain searchable for historical reference.
- The known-error database is a detection source for `/policies/knowledge-refresh.md`.

### 5.3 Usage During Triage

During triage, the responder searches the known-error database by:
1. Symptom keyword match against the observed symptoms.
2. Affected artefact type match.
3. Error message pattern match.

If a match is found, the workaround is applied immediately to restore service while the permanent fix is evaluated for deployment.

---

## 6. Post-Incident Review

### 6.1 When Required

| Severity | PIR Required | Timeline |
|---|---|---|
| SEV-1 | Mandatory | Within 3 business days |
| SEV-2 | Mandatory | Within 5 business days |
| SEV-3 | Optional (mandatory if recurrence) | Within 10 business days |
| SEV-4 | Not required | Not applicable |

### 6.2 PIR Structure

Each PIR addresses:

| Section | Content |
|---|---|
| Timeline | Chronological sequence of events from detection to closure |
| Root cause analysis | Confirmed root cause with supporting evidence |
| Impact assessment | Quantified impact on data, customers, and SLAs |
| Response evaluation | Assessment of response effectiveness against targets |
| What went well | Aspects of the response that were effective |
| What could improve | Aspects of the response that need improvement |
| Action items | Specific, assigned, time-bound preventive actions |

### 6.3 Action Item Tracking

PIR action items are tracked to completion:
- Each action item has an owner, due date, and definition of done.
- Action items are reviewed weekly until completed.
- Overdue action items are escalated to the team lead.
- Completed action items may feed into the knowledge refresh process per `/policies/knowledge-refresh.md`.

---

## 7. SRE Mode Activation

### 7.1 Trigger

SRE Mode is activated when:
- A SEV-1 incident is declared.
- Two or more concurrent SEV-2 incidents affect the same customer.
- A SEV-2 incident exceeds its resolution target without a workaround.

### 7.2 Behaviour During SRE Mode

- All new delivery work for the affected customer is paused.
- Active work items transition to `blocked` state with the incident reference.
- The responding team focuses exclusively on incident resolution.
- Update cadence increases to every 15 minutes for SEV-1.
- Approval matrix shifts: emergency approvals are granted by any senior engineer, with retrospective formal approval within 24 hours per `/policies/approval-matrix.md`.

### 7.3 Deactivation

SRE Mode is deactivated when:
- The triggering incident is resolved and verified.
- All affected artefacts are restored to normal operation.
- The incident commander confirms deactivation.
- Paused work items transition back to their pre-incident state.

---

## 8. Incident Metrics

| Metric | Definition | Target |
|---|---|---|
| Mean time to acknowledge (MTTA) | Time from detection to acknowledgement | Per severity targets |
| Mean time to resolve (MTTR) | Time from detection to resolution | Per severity targets |
| Incident recurrence rate | Percentage of incidents matching a known-error pattern | Less than 20% |
| PIR completion rate | Percentage of required PIRs completed on time | 100% |
| Action item completion rate | Percentage of PIR action items completed by due date | 90% or higher |
| SRE Mode frequency | Number of SRE Mode activations per quarter | Trending downward |

---

## 9. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/control-plane.md` | Reference | Incident state transitions use the canonical state model |
| `/policies/approval-matrix.md` | Reference | Emergency approval rules during incidents |
| `/policies/data-contracts-and-drift.md` | Reference | Drift detection as incident source |
| `/policies/change-impact-blast-radius.md` | Reference | Impact assessment during investigation |
| `/policies/regression-benchmark-harness.md` | Reference | Regression testing during resolution |
| `/policies/change-windows-freeze.md` | Reference | Emergency change window for SEV-1/2 |
| `/policies/knowledge-refresh.md` | Outbound | PIR findings feed knowledge refresh |
| `/policies/post-delivery-learning.md` | Outbound | Incident learnings captured for improvement |
| `/policies/observability.md` | Reference | Monitoring and alerting for detection |
| `/workflows/incident-response.md` | Reference | Workflow execution for incident handling |

---

## 10. Relationship to Core Blueprint

This policy extends the **Control Plane** and **Approval Model** principles of the core blueprint. The core blueprint establishes that work items follow a canonical state model and that approvals are required for production changes. This policy provides the incident-specific state transitions, severity-based response targets, and emergency approval procedures that handle unplanned disruptions within the control plane framework.

The SRE Mode activation ensures that incident resolution receives appropriate priority without abandoning the governance controls that protect customer environments.

---

## 11. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
