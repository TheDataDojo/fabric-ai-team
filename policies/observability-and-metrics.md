# Observability and Metrics

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All agent operations, all requests, all environments

---

## 1. Purpose

This policy defines the observability framework for tracking, measuring, and reporting on all agent operations. It establishes the execution journal format, canonical event types, aggregation tiers, metric definitions, error classification, SLO targets, and review cadence.

---

## 2. Execution Journal

The execution journal is the authoritative record of all events that occur during request processing.

### 2.1 Canonical Event Enum

The following 12 event types are the **ONLY** valid event types in the journal:

| Event Type | Description | Emitted When |
|-----------|-------------|--------------|
| `status_change` | Request state transition | Any state change per `/policies/control-plane.md` |
| `capability_start` | Agent begins a capability step | Before executing a notebook, pipeline, or configuration task |
| `capability_end` | Agent completes a capability step | After a capability step finishes (success or failure) |
| `gate_start` | Quality gate evaluation begins | Before evaluating any G0-G5 gate |
| `gate_result` | Quality gate evaluation completes | After gate evaluation with pass/fail result |
| `approval_request` | Approval requested from operator | When execution requires human approval |
| `approval_decision` | Approval granted or denied | When operator responds to approval request |
| `assumption_recorded` | Assumption captured in register | When agent records an assumption |
| `checkpoint_created` | Execution checkpoint saved | Before/after capability steps and state transitions |
| `error` | Error occurred during execution | Any error (transient, permanent, or operator-required) |
| `escalation` | Issue escalated to higher authority | When timeout, rework limit, or severity threshold is reached |
| `permission_elevation` | Permission tier changed | When agent elevates or de-escalates permission tier |

### 2.2 Journal Entry Format

```json
{
  "entry_id": "JRN-{request_id}-{seq}",
  "request_id": "REQ-xxx",
  "customer_id": "acme",
  "project_id": "sales-analytics",
  "event_type": "capability_start",
  "timestamp": "2026-03-24T10:00:00Z",
  "actor": "agent",
  "environment": "dev",
  "details": {
    "capability_name": "create_bronze_table",
    "capability_index": 3,
    "state_before": "executing",
    "state_after": "executing",
    "metadata": {}
  },
  "duration_ms": null,
  "result": null,
  "error_classification": null,
  "related_entries": []
}
```

### 2.3 Journal Entry Rules

- Every entry must have a unique `entry_id`.
- Entries are append-only and immutable.
- `capability_start` and `capability_end` entries must be paired (same capability_name and capability_index).
- `gate_start` and `gate_result` entries must be paired.
- `approval_request` and `approval_decision` entries must be paired.
- `permission_elevation` entries must occur in pairs (elevate and de-escalate).
- `duration_ms` is populated on `capability_end`, `gate_result`, and `approval_decision` events (measuring time since the corresponding start event).

---

## 3. Four-Tier Aggregation Model

Metrics are collected and aggregated across four tiers. Higher tiers are derived from lower tiers; no independent data collection occurs at higher tiers.

### 3.1 Tier 1: Per-Run

| Scope | A single capability step within a request |
|-------|------------------------------------------|
| Source | `capability_start` and `capability_end` journal entries |
| Granularity | Individual notebook execution, pipeline run, or configuration action |
| Key metrics | Duration, success/failure, retry count, error classification |
| Retention | Retained with request lifecycle |

### 3.2 Tier 2: Per-Request

| Scope | Full lifecycle of a single request (received to closed/cancelled) |
|-------|------------------------------------------------------------------|
| Source | Aggregation of all Tier 1 metrics for the request |
| Granularity | One record per request |
| Key metrics | Cycle time, gate pass rates, rework count, assumption count, approval wait time |
| Retention | 12 months after request closure |

### 3.3 Tier 3: Per-Project

| Scope | All requests within a customer project |
|-------|----------------------------------------|
| Source | Aggregation of all Tier 2 metrics for the project |
| Granularity | One record per project per reporting period |
| Key metrics | Throughput, average cycle time, quality score, SLO adherence |
| Retention | 24 months |

### 3.4 Tier 4: Service-Level

| Scope | All customers and projects |
|-------|---------------------------|
| Source | Aggregation of all Tier 3 metrics |
| Granularity | One record per reporting period |
| Key metrics | Service throughput, overall quality score, SLO adherence, capacity utilization |
| Retention | Indefinite |

---

## 4. Metric Definitions

### 4.1 Cycle Time

| Attribute | Value |
|-----------|-------|
| Definition | Elapsed time from request `received` to `closed` or `cancelled` |
| Derivation source | Tier 2: difference between first `status_change` (to `received`) and last `status_change` (to `closed`/`cancelled`) |
| Unit | Business hours |
| Excludes | Time in `waiting_for_context`, `awaiting_approval`, and `blocked` states (these are tracked separately as wait time) |

### 4.2 Throughput

| Attribute | Value |
|-----------|-------|
| Definition | Number of requests completed (reaching `closed` state) per reporting period |
| Derivation source | Tier 3: count of Tier 2 records with final state `closed` in the period |
| Unit | Requests per week/month |
| Segmentation | By tier, workload type, and customer |

### 4.3 Quality Score

| Attribute | Value |
|-----------|-------|
| Definition | Percentage of quality gates passed on first attempt (no rework) |
| Derivation source | Tier 2: count of gates with attempt=1 and decision=pass, divided by total gates evaluated |
| Unit | Percentage (0-100%) |
| Target | 85% or higher |

### 4.4 Rework Rate

| Attribute | Value |
|-----------|-------|
| Definition | Percentage of quality gates requiring rework (attempt > 1) |
| Derivation source | Tier 2: count of gates with attempt > 1, divided by total gates evaluated |
| Unit | Percentage (0-100%) |
| Target | 15% or lower |

### 4.5 SLO Adherence

| Attribute | Value |
|-----------|-------|
| Definition | Percentage of requests completed within SLO target time |
| Derivation source | Tier 3: count of Tier 2 records with cycle time <= SLO target, divided by total completed requests |
| Unit | Percentage (0-100%) |
| Target | 90% or higher |

### 4.6 Wait Time

| Attribute | Value |
|-----------|-------|
| Definition | Total time a request spent in non-active states (`waiting_for_context`, `awaiting_approval`, `blocked`) |
| Derivation source | Tier 2: sum of durations in specified states from `status_change` events |
| Unit | Business hours |
| Purpose | Identify bottlenecks in human response and external dependencies |

### 4.7 Approval Turnaround

| Attribute | Value |
|-----------|-------|
| Definition | Time between `approval_request` and `approval_decision` events |
| Derivation source | Tier 2: difference between paired approval events |
| Unit | Business hours |
| Purpose | Measure operator responsiveness |

---

## 5. Error Classification

Every `error` event must be classified into one of three categories:

| Classification | Description | Agent Response |
|---------------|-------------|----------------|
| `transient` | Temporary failure expected to resolve on retry (network timeout, throttling, temporary service unavailability) | Retry per `/policies/control-plane.md` retry rules (max 3, exponential backoff) |
| `permanent` | Failure that will not resolve on retry (invalid schema, permission denied, missing artifact) | Transition to `blocked`; log error details; notify operator |
| `operator_required` | Failure requiring human judgment or intervention (ambiguous data, conflicting requirements, access provisioning) | Transition to `blocked` or `waiting_for_context`; notify operator with context |

### 5.1 Error Entry Details

```json
{
  "event_type": "error",
  "details": {
    "error_code": "ERR-{category}-{seq}",
    "classification": "transient|permanent|operator_required",
    "message": "Human-readable error description",
    "capability_name": "create_bronze_table",
    "retry_count": 2,
    "stack_context": "Relevant context without sensitive data",
    "resolution": "Action taken or recommended"
  }
}
```

---

## 6. SLO Definitions by Tier

| Tier | Cycle Time SLO | Quality Score SLO | Response Time SLO |
|------|---------------|-------------------|-------------------|
| Tier 1 (simple) | 4 business hours | 90% first-pass | Acknowledge within 30 minutes |
| Tier 2 (moderate) | 2 business days | 85% first-pass | Acknowledge within 2 hours |
| Tier 3 (complex) | 5 business days | 80% first-pass | Acknowledge within 4 hours |

### 6.1 SLO Breach Handling

When an SLO is breached or at risk:

1. Log an `escalation` event in the execution journal.
2. Notify the operator with current metrics and projected completion time.
3. Apply queue fairness rules per `/policies/control-plane.md` if the breach is due to queuing.
4. Include in the next review cadence report.

---

## 7. Review Cadence

### 7.1 Weekly Review

| Scope | Tier 2 and Tier 3 metrics |
|-------|---------------------------|
| Content | Open requests status, SLO adherence, blocked requests, rework trends |
| Audience | Operators, project leads |
| Output | Weekly summary report |

### 7.2 Monthly Review

| Scope | Tier 3 metrics per project |
|-------|---------------------------|
| Content | Throughput trends, quality score trends, cycle time analysis, error patterns |
| Audience | Operators, Workspace-Admins, customer stakeholders |
| Output | Monthly project performance report |

### 7.3 Quarterly Review

| Scope | Tier 4 service-level metrics |
|-------|------------------------------|
| Content | Service health, capacity planning, SLO target review, process improvement opportunities |
| Audience | Tenant-Admins, service leadership |
| Output | Quarterly service review report |

---

## 8. Dashboard Indicators

| Indicator | Source Tier | Visualization |
|-----------|-----------|---------------|
| Active requests by state | Tier 2 | Stacked bar chart by canonical state |
| SLO adherence trend | Tier 3 | Line chart over time by tier |
| Quality score trend | Tier 3 | Line chart over time by project |
| Rework hotspots | Tier 2 | Heat map by gate and workload type |
| Approval turnaround | Tier 2 | Box plot by gate type |
| Error frequency | Tier 2 | Time series by classification |
| Throughput | Tier 3 | Bar chart by period and tier |

---

## 9. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/control-plane.md` | State transitions generate `status_change` events; retry rules; SLO thresholds for queue fairness |
| `/policies/quality-gates.md` | Gate evaluations generate `gate_start` and `gate_result` events |
| `/policies/approval-matrix.md` | Approval workflows generate `approval_request` and `approval_decision` events |
| `/policies/clarification-and-assumptions.md` | Assumptions generate `assumption_recorded` events |
| `/policies/security-and-governance.md` | Permission changes generate `permission_elevation` events; audit trail requirements |

---

## 10. v3.3 Cross-Reference Updates

This section is reserved for cross-reference notes added by v3.3.x extension packs.

---

## 11. v3.3 Extension: Learning Metrics and Extended Metric Definitions

### 11.1 Learning Metrics Cross-Reference

The post-delivery learning loop defined in `/policies/post-delivery-learning.md` produces structured learning records that feed into the observability framework. The following additional metrics are derived from learning records:

| Metric | Derivation Source | Unit | Target |
|--------|------------------|------|--------|
| Near-miss rate | Count of near_miss learning records / total requests closed | Percentage | Decreasing trend |
| Pattern candidate rate | Count of pattern_candidate records / total from-scratch solutions | Percentage | Increasing trend |
| Confidence calibration score | Correlation between AI decision confidence scores and actual outcomes | Coefficient (0–1) | > 0.7 |
| Defect escape rate | Count of defect learning records / total requests closed | Percentage | < 5% |
| Efficiency deviation | Average (actual cycle time - estimated cycle time) / estimated cycle time | Percentage | Within ±20% |

### 11.2 Operational Health Metrics

The following metrics are added to support the extended operational capabilities:

| Metric | Source | Unit | Purpose |
|--------|--------|------|---------|
| Incident MTTR (Mean Time to Resolve) | `/policies/incident-sre-mode.md` incident records | Hours | Measure incident response effectiveness |
| Capacity utilization trend | `/policies/capacity-finops-performance.md` baseline comparisons | Percentage | Track resource consumption patterns |
| Schema drift frequency | `/policies/data-contracts-and-drift.md` drift events | Events per period | Monitor data contract stability |
| Provenance violation count | `/policies/provenance-enforcement.md` validation results | Count per period | Must be zero |
| Knowledge refresh backlog | `/policies/knowledge-refresh.md` pending candidates | Count | Monitor refresh currency |
| Maturity level distribution | `/policies/capability-maturity-matrix.md` assessments | Count per level | Track capability maturation |
| Regression pass rate | `/policies/regression-benchmark-harness.md` reports | Percentage | > 95% |

### 11.3 Review Cadence Extensions

The quarterly review (Section 7.3) is extended to include:

- Capability maturity assessment results per `/policies/capability-maturity-matrix.md`
- Learning loop effectiveness (pattern promotion rate, confidence calibration trend)
- Incident trends and MTTR analysis
- Capacity and cost optimization opportunities

---

## 12. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.1.0 | 2026-03-25 | v3.3.1 extension: learning metrics, operational health metrics, and review cadence extensions |
| 1.0.0 | 2026-03-24 | Initial release |
