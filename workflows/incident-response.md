# Workflow: Incident Response

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team

---

## 1. Purpose

This workflow governs the full incident lifecycle from detection through post-incident review. It defines severity-specific response procedures, escalation paths, expedited approval mechanisms, and post-incident learning capture for all four severity levels (SEV-1 through SEV-4).

---

## 2. Scope

Covers the full incident lifecycle for all four severity levels across all customer environments. Applies to automated alerts, operator reports, customer reports, and monitoring anomalies that indicate a failure or degradation of a delivered Fabric solution.

---

## 3. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Trigger source | Automated alert, operator report, customer report, or monitoring anomaly |
| Affected asset | One or more delivered Fabric assets (notebooks, pipelines, semantic models, lakehouses) are impacted |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/customer-context.yaml` |

---

## 4. Severity Definitions

| Severity | Impact | Response Target | Resolution Target | Post-Incident Review |
|----------|--------|----------------|-------------------|---------------------|
| **SEV-1** | Complete production outage; data loss risk; all users affected | 15 minutes | 4 hours | Within 5 business days |
| **SEV-2** | Major feature unavailable; significant data quality degradation; many users affected | 30 minutes | 8 hours | Within 5 business days |
| **SEV-3** | Minor feature impaired; workaround available; limited users affected | 2 hours | 3 business days | Within 10 business days |
| **SEV-4** | Cosmetic issue; no functional impact; single user affected | 4 hours | 5 business days | Optional |

---

## 5. Step Table

### Phase 1: Detection

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 1.1 | `troubleshooter` | Identify the incident from alert, report, or anomaly; gather initial symptoms and error messages | -- |
| 1.2 | `request-analyst` | Classify severity (SEV-1 through SEV-4) based on impact scope, user count, and data risk | G0 |
| 1.3 | `orchestrator` | Create incident record per `/schemas/incident-record.schema.yaml` with severity, timestamp, symptoms, and affected customer | -- |
| 1.4 | `orchestrator` | For SEV-1 and SEV-2: immediately notify operator and all assigned responders | -- |

### Phase 2: Triage

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 2.1 | `troubleshooter` | Assess scope and impact: identify all affected assets, downstream dependencies, and impacted data flows | -- |
| 2.2 | `environment-scout` | Snapshot current workspace state for affected assets; compare against last known good state | -- |
| 2.3 | `troubleshooter` | Check known-error database per `/schemas/known-error-record.schema.yaml` for matching symptoms and existing workarounds | -- |
| 2.4 | `orchestrator` | Assign responders based on severity and affected asset type; update incident record with triage findings | -- |

### Phase 3: Remediation

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 3.1 | `troubleshooter` | If a known-error match exists: apply documented workaround immediately to restore service | -- |
| 3.2 | `troubleshooter` | Diagnose root cause through log analysis, error trace review, and environment comparison | -- |
| 3.3 | `notebook-builder` / `pipeline-builder` | Implement fix in incident execution mode per `/policies/secure-execution-modes.md` | G2 |
| 3.4 | `orchestrator` | For SEV-1 and SEV-2: obtain expedited approval per `/policies/approval-matrix.md` (approval window reduced to match response target) | -- |
| 3.5 | `orchestrator` | Deploy fix to affected environment; for production, follow expedited promotion path | -- |

### Phase 4: Resolution

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 4.1 | `data-validator` | Verify fix resolves the reported symptoms; confirm affected data flows are operational | G3 |
| 4.2 | `data-validator` | Run regression tests against affected assets to confirm no collateral damage | G3 |
| 4.3 | `troubleshooter` | Update known-error database per `/schemas/known-error-record.schema.yaml` with root cause, fix applied, and prevention guidance | -- |
| 4.4 | `orchestrator` | Transition incident to resolved; notify operator and affected customer | -- |

### Phase 5: Post-Incident Review

| Step | Capability / Actor | Activity | Quality Gate |
|------|-------------------|----------|--------------|
| 5.1 | `orchestrator` | Schedule post-incident review within SLA (5 business days for SEV-1 and SEV-2; 10 business days for SEV-3; optional for SEV-4) | -- |
| 5.2 | `troubleshooter` | Document root cause analysis: timeline, contributing factors, detection gap, and resolution steps | -- |
| 5.3 | `orchestrator` | Identify process improvements: detection enhancements, monitoring gaps, runbook updates, and preventive measures | -- |
| 5.4 | `documentation-writer` | Produce learning records per `/policies/post-delivery-learning.md` and update runbooks | G4 |
| 5.5 | `orchestrator` | Route learning records to `/workflows/knowledge-refresh.md` for pattern promotion if applicable | -- |

---

## 6. Incident Lifecycle States

Incidents use their own lifecycle states that are distinct from the canonical request states:

| Incident State | Description | Linked Request State |
|---------------|-------------|---------------------|
| `detected` | Incident identified and recorded | `received` |
| `triaging` | Scope and impact assessment in progress | `triaged` |
| `remediating` | Fix development and deployment in progress | `executing` |
| `resolved` | Fix verified, service restored | `delivered` |
| `reviewed` | Post-incident review complete, learning captured | `closed` |

Linked requests (such as bug fix requests created during remediation) follow the canonical 12-state model.

---

## 7. Expedited Approval Paths

| Severity | Approval Requirement | Approval Window |
|----------|---------------------|----------------|
| **SEV-1** | Operator verbal or written approval; retrospective formal approval within 24 hours | Immediate (within response target) |
| **SEV-2** | Operator written approval via expedited channel | Within 30 minutes of fix readiness |
| **SEV-3** | Standard approval per `/policies/approval-matrix.md` | Standard timeline |
| **SEV-4** | Auto-progress in dev; standard approval in test/prod | Standard timeline |

---

## 8. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Severity misclassified | `triaging` | `detected` | Reclassify and re-triage with corrected severity |
| Fix introduces new issues | `resolved` | `remediating` | Roll back fix; re-enter remediation with expanded scope |
| Root cause unidentifiable | `remediating` | `triaging` | Escalate to operator; request additional diagnostic access or expertise |
| Fix approval denied | `remediating` | `triaging` | Revise fix approach based on operator feedback |
| SLA breach on post-incident review | `resolved` | `resolved` | Escalate to operator; review remains mandatory for SEV-1 and SEV-2 |

---

## 9. Integration Points

| Reference | Purpose |
|-----------|---------|
| `/policies/control-plane.md` | Canonical state machine for linked requests |
| `/policies/approval-matrix.md` | Standard and expedited approval requirements |
| `/policies/secure-execution-modes.md` | Incident execution mode constraints |
| `/policies/post-delivery-learning.md` | Learning capture from incidents |
| `/policies/error-handling.md` | Retry and escalation procedures |
| `/policies/observability.md` | Monitoring and alerting standards |
| `/workflows/knowledge-refresh.md` | Routing of incident learnings for pattern promotion |
| `/schemas/incident-record.schema.yaml` | Incident record structure |
| `/schemas/known-error-record.schema.yaml` | Known error database record structure |
| `/skills/troubleshooter.md` | Diagnosis and fix capabilities |
| `/skills/environment-scout.md` | Workspace state snapshot |

---

## 10. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-25 | Initial release |
