# Service Packaging and Guardrails Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All service packaging, work-in-progress limits, queue management, and flow control across customer engagements.

---

## 1. Purpose

This policy defines the four service package sizes, work-in-progress (WIP) limits, expedited request rules, and pause/resume/rollover procedures. It ensures that the AI Fabric Dev Team maintains sustainable throughput, predictable delivery timelines, and fair resource allocation across all customer engagements.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Service Package | A standardised unit of work with defined scope, effort estimate, and delivery timeline |
| WIP Limit | The maximum number of work items that may be in active execution simultaneously |
| Expedited Request | A work item that bypasses the standard queue position due to urgency |
| Rollover | The transfer of an incomplete work item from one delivery cycle to the next |
| Queue Position | The priority-ordered position of a work item waiting for execution |
| Cycle | A defined delivery period (typically one week) within which work items are planned and executed |

---

## 3. Four Service Package Sizes

### 3.1 Small

**Scope:** Single-artefact changes with minimal complexity and no cross-domain impact.

| Attribute | Value |
|---|---|
| Effort estimate | 1-4 hours |
| Typical artefacts | 1 notebook or 1 pipeline modification |
| Quality gates required | G0, G2, G4 |
| Delivery timeline | 1-2 business days |
| Approval requirement | Dev: auto-progress; Test/Prod: per `/policies/approval-matrix.md` |

**Examples:**
- Fix a column mapping in an existing silver notebook
- Add a new DQ check to an existing validation notebook
- Update a DAX measure in a semantic model
- Modify a pipeline schedule

### 3.2 Medium

**Scope:** Multi-artefact features within a single domain, or single-artefact changes with moderate complexity.

| Attribute | Value |
|---|---|
| Effort estimate | 4-16 hours |
| Typical artefacts | 2-5 notebooks and/or pipelines within one domain |
| Quality gates required | G0, G1, G2, G3, G4 |
| Delivery timeline | 3-5 business days |
| Approval requirement | Design review at G1; environment-specific per `/policies/approval-matrix.md` |

**Examples:**
- Build a new silver-layer entity with ingestion pipeline
- Add a new dimension table to an existing star schema
- Implement incremental processing for an existing full-load notebook
- Create a new data quality validation suite for an entity

### 3.3 Large

**Scope:** Cross-domain features or significant architectural changes within a customer engagement.

| Attribute | Value |
|---|---|
| Effort estimate | 16-40 hours |
| Typical artefacts | 5-15 artefacts spanning multiple domains or layers |
| Quality gates required | G0, G1, G2, G3, G4, G5 |
| Delivery timeline | 5-10 business days |
| Approval requirement | Full design review; explicit approval at G1 and G5 per `/policies/approval-matrix.md` |

**Examples:**
- Build a complete bronze-to-gold pipeline for a new subject area
- Implement a new semantic model with multiple fact and dimension tables
- Migrate a customer from full-load to incremental processing across all entities
- Implement cross-domain data quality rules spanning multiple subject areas

### 3.4 Extra-Large

**Scope:** Customer-wide initiatives, platform migrations, or multi-domain transformations requiring coordinated delivery.

| Attribute | Value |
|---|---|
| Effort estimate | 40+ hours |
| Typical artefacts | 15+ artefacts spanning the full customer environment |
| Quality gates required | G0, G1, G2, G3, G4, G5 with intermediate checkpoints |
| Delivery timeline | 10-20 business days |
| Approval requirement | Full design review; phased delivery plan; checkpoint approvals per `/policies/approval-matrix.md` |

**Examples:**
- Onboard a new customer with full data platform build
- Re-architect a customer's entire data model
- Implement a major platform upgrade across all customer artefacts
- Build a comprehensive data quality framework for an entire customer

**Decomposition requirement:** Extra-large packages must be decomposed into medium or large sub-packages, each independently deliverable and testable. The sub-packages are coordinated through a parent work item that tracks overall progress.

### 3.5 Sizing Rules

- Size is assigned during the triage phase by the request analyst skill per `/skills/request-analyst.md`.
- Size classification influences WIP counting, SLO targets, and resource allocation.
- If actual work exceeds the estimated size by more than 50%, the request must be re-triaged and re-sized.
- Extra-large requests should be decomposed into smaller deliverables where possible.

---

## 4. WIP Limits

### 4.1 Per-Customer Limit

**Maximum 3 active work items per customer at any time.**

Active means the work item is in the `executing` state. Items in `blocked`, `waiting_for_context`, `awaiting_approval`, or `qa_failed` do not count against WIP limits.

| Rationale | Detail |
|---|---|
| Resource contention | Multiple concurrent builds in the same workspace create merge conflicts and testing interference |
| Quality focus | Limiting concurrency ensures each work item receives adequate attention |
| Predictability | Customers receive predictable delivery timelines when work is sequenced |

### 4.2 Total Limit

**Maximum 15 active work items across all customers at any time.**

| Rationale | Detail |
|---|---|
| Team capacity | Total limit reflects the team's sustainable delivery capacity |
| Context switching | Excessive concurrency degrades quality through excessive context switching |
| Shared resource management | Agent compute, review capacity, and pattern library updates are shared resources |

### 4.3 WIP Limit Enforcement

- When a customer's WIP limit is reached, new work items for that customer enter `triaged` state and queue for execution.
- When the total WIP limit is reached, new work items across all customers queue regardless of individual customer limits.
- WIP limits are checked at the `triaged` to `planned` transition and the `planned` to `executing` transition.
- An item cannot transition to `executing` if it would breach either limit.

### 4.4 WIP Limit Exceptions

WIP limits may be temporarily exceeded only for:

| Exception | Condition | Maximum Overage |
|---|---|---|
| SEV-1 incident remediation | Active SEV-1 per `/policies/incident-sre-mode.md` | +1 per affected customer |
| SEV-2 incident remediation | Active SEV-2 per `/policies/incident-sre-mode.md` | +1 per affected customer |
| Expedited request (Section 5) | Approved expedited request | +1 total |

Exceptions are logged with justification. The overage must be resolved (by completing or pausing existing items) within 2 business days.

---

## 5. Expedited Request Rules

### 5.1 Eligibility

A request qualifies for expedited processing when:

| Criterion | Threshold |
|---|---|
| Business impact | Documented revenue impact or regulatory deadline |
| Incident dependency | Resolution of a SEV-1 or SEV-2 incident depends on this work |
| Customer escalation | Customer executive has formally escalated with business justification |
| Time sensitivity | A change window or external deadline is imminent (within 3 business days) |

Not eligible for expedited processing:
- Requests that have been previously de-prioritised.
- Requests that failed quality gates (must remediate first).
- Requests exceeding extra-large size.

### 5.2 Expedited Procedure

1. The requestor submits an expedited justification with the work item.
2. The delivery lead assesses the justification against the eligibility criteria.
3. If approved, the work item is inserted ahead of the current queue position.
4. The displaced work item(s) are notified of the delay with a revised timeline.
5. Expedited work items follow the same quality gates — no gate is skipped.
6. Delivery timeline is compressed but quality gates are not relaxed.
7. The expedited event is logged for capacity planning and trend analysis.
8. Expedited requests count as 1.5x against WIP limits (one expedited request consumes 1.5 WIP slots).

### 5.3 Expedited Constraints

- Maximum 1 expedited request per customer at a time.
- Maximum 2 expedited requests per customer per month.
- Maximum 5 expedited requests across all customers per month.
- Expedited requests that fail quality gates are de-expedited and return to normal queue position.
- Repeated expedited requests from the same customer trigger a capacity planning review.

---

## 6. Pause, Resume, and Rollover

### 6.1 Pause

A work item may be paused (transitioned to `blocked` state) when:

| Condition | Procedure |
|---|---|
| Customer is unresponsive | After 3 business days without response to a blocking clarification, the item is paused |
| External dependency | A dependency outside the team's control prevents progress |
| Customer request | Customer explicitly requests work to be paused |
| Capacity rebalancing | Work is paused to accommodate a higher-priority item (with customer notification) |

**Pause effects:**
- The paused item releases its WIP slot.
- The item retains its current state and all progress.
- A pause timestamp, reason code (`paused_by_operator`, `paused_by_customer`, `external_dependency`, `capacity_rebalance`), and reason description are recorded.
- The customer is notified of the pause and the conditions for resumption.
- Maximum pause duration: 30 calendar days. After 30 days, the request requires re-triage.

### 6.2 Resume

A paused work item resumes when:

| Condition | Procedure |
|---|---|
| Blocking condition resolved | The external dependency or clarification is received |
| Customer requests resumption | Customer confirms readiness to proceed |
| Capacity available | A WIP slot is available for the customer |

**Resume effects:**
- The item re-enters the queue at its original priority position (not at the back of the queue).
- A WIP slot is consumed. WIP limits are checked before resume; if limits are exceeded, resume is queued.
- If the pause exceeded 14 days, a staleness review is performed to confirm the work scope is still valid. Resume requires operator approval.
- The customer is notified of resumption with an updated timeline.

### 6.3 Rollover

When a work item is not completed within its planned delivery cycle:

| Condition | Procedure |
|---|---|
| Effort underestimated | Remaining effort is re-estimated and the item rolls to the next cycle |
| Blocked mid-cycle | Item is paused per Section 6.1; rolls to the next cycle when unblocked |
| Quality gate failure | Item remains in `qa_failed` state; remediation is scheduled in the next cycle |
| Billing period boundary | Request carries over to the next period without re-approval; effort is allocated to the period in which it was performed |

**Rollover rules:**
- Maximum 2 consecutive rollovers for any work item.
- After 2 rollovers, the item is escalated to the delivery lead for re-scoping or cancellation.
- Rollover events are logged and contribute to estimation accuracy metrics.
- The customer is notified of each rollover with an updated timeline and explanation.
- Rolled-over items retain priority over new items of equal or lower tier in the next cycle.

---

## 7. SLO Targets by Size

| Size | Target Cycle Time | Target First-Pass Rate | Escalation Threshold |
|---|---|---|---|
| Small | 4 hours | 95% | 8 hours |
| Medium | 2 business days | 90% | 4 business days |
| Large | 5 business days | 85% | 8 business days |
| Extra-Large | 10 business days | 80% | 15 business days |

Escalation threshold breaches trigger delivery lead notification.

---

## 8. Queue Management

### 8.1 Priority Ordering

Work items in the queue are ordered by:

| Priority Factor | Weight | Description |
|---|---|---|
| Severity/urgency | Highest | SEV-1/2 dependencies first |
| Customer SLA tier | High | Premium customers receive priority |
| Age in queue | Medium | Older items receive increasing priority |
| Package size | Low | Smaller packages preferred when priority is equal (faster throughput) |
| Dependencies | Blocking | Items that unblock other items receive priority boost |

### 8.2 Starvation Prevention

- No customer's work item may remain in queue for more than 2 cycles without starting execution.
- If a work item reaches this threshold, it receives an automatic priority boost.
- The delivery lead is notified of any item approaching the starvation threshold.

### 8.3 Capacity Reporting

Weekly capacity reports include:
- Current WIP count per customer and total.
- Queue depth per customer and total.
- Average cycle time by package size (last 30 days).
- Rollover rate (last 30 days).
- Expedited request count (last 30 days).

---

## 9. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/control-plane.md` | Reference | State transitions govern WIP slot allocation |
| `/policies/approval-matrix.md` | Reference | Package-size-specific approval requirements; expedited approval |
| `/policies/quality-gates.md` | Reference | Gate requirements by package size |
| `/policies/incident-sre-mode.md` | Reference | WIP limit exceptions for incident remediation |
| `/policies/clarification-and-assumptions.md` | Reference | Blocking clarifications trigger pause |
| `/policies/change-impact-blast-radius.md` | Reference | Package sizing informed by blast radius |
| `/policies/capacity-finops-performance.md` | Reference | Capacity consumption by package size |
| `/policies/observability.md` | Reference | SLO measurement and reporting |
| `/skills/request-analyst.md` | Reference | Size classification during triage |
| `/workflows/new-request.md` | Reference | Request routing to package size |

---

## 10. Relationship to Core Blueprint

This policy extends the **Concurrency/Queue** principle of the core blueprint. The core blueprint establishes that work items are managed through a controlled queue with defined states. This policy provides the concrete WIP limits, package sizing framework, and flow control mechanisms that ensure sustainable, predictable delivery throughput.

The four package sizes provide a common vocabulary for scoping work, setting expectations, and allocating resources. The WIP limits prevent overcommitment. The pause/resume/rollover procedures handle the real-world interruptions that occur in multi-customer delivery operations.

---

## 11. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
