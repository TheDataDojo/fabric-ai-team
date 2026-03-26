# Change Windows and Freeze Periods Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All deployment operations across all customer environments.

---

## 1. Purpose

This policy defines standard change windows, freeze periods, enforcement mechanisms, emergency exceptions for SEV-1 and SEV-2 incidents, and autonomous scheduling rules. It ensures that changes are deployed only during approved windows and that critical business periods are protected from unplanned disruptions.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Change Window | A defined time period during which deployments and configuration changes are permitted |
| Freeze Period | A defined time period during which no changes are permitted to specified environments |
| Emergency Exception | A documented bypass of freeze restrictions for critical incident resolution |
| Autonomous Scheduling | The system's ability to schedule deployments within approved windows without human intervention |
| Out-of-Window Deployment | A deployment executed outside the standard change window with explicit approval |

---

## 3. Standard Change Windows

### 3.1 Default Windows

When a customer context file does not specify custom change windows, the following defaults apply:

| Environment | Default Window | Rationale |
|---|---|---|
| **Dev** | Anytime (24/7) | Development environments have no end-user impact |
| **Test** | Business hours (Monday-Friday, 08:00-18:00 customer local time) | Test environments may be used by QA teams during business hours |
| **Prod** | Tuesday and Thursday, 22:00-06:00 customer local time | Minimises end-user impact; avoids Monday (post-weekend catch-up) and Friday (pre-weekend risk) |

### 3.2 Custom Windows

Customers may define custom change windows in their context file:

| Field | Description | Format |
|---|---|---|
| environment | Target environment (dev, test, prod) | String |
| days | Permitted days of the week | Array of day names |
| start_time | Window start time in customer local timezone | HH:MM |
| end_time | Window end time in customer local timezone | HH:MM |
| timezone | Customer timezone for window calculation | IANA timezone string |
| max_changes_per_window | Maximum number of deployments per window | Integer |

### 3.3 Window Constraints

- Production change windows must be at least 4 hours long to allow for deployment, verification, and potential rollback.
- No more than 3 production change windows per week.
- Test environment windows must not overlap with active UAT sessions unless approved by the customer.
- Change window definitions are reviewed quarterly with the customer.

---

## 4. Freeze Periods

### 4.1 Freeze Period Definition

Freeze periods are defined per customer in the customer context file:

| Field | Description | Format |
|---|---|---|
| name | Descriptive name for the freeze period | String |
| start_date | Freeze start date and time | ISO 8601 datetime |
| end_date | Freeze end date and time | ISO 8601 datetime |
| environments | Affected environments | Array (e.g., ["test", "prod"]) |
| reason | Business reason for the freeze | String |
| declared_by | Who declared the freeze | String |
| exception_allowed | Whether SEV-1/2 exceptions are permitted | Boolean (default: true) |

### 4.2 Common Freeze Periods

| Period | Typical Duration | Affected Environments | Reason |
|---|---|---|---|
| Year-end close | December 15 - January 15 | Test, Prod | Financial reporting period |
| Quarterly close | Last 5 business days of quarter | Prod | Financial reporting period |
| Audit periods | As defined by customer | Test, Prod | External or internal audit |
| Major customer events | As defined by customer | Prod | Product launches, conferences, peak sales |
| Platform upgrades | As communicated by Microsoft | All | Microsoft Fabric platform maintenance |

### 4.3 Freeze Announcement

- Planned freeze periods must be announced at least 10 business days in advance.
- Emergency freeze periods (e.g., unexpected audit) must be announced as soon as known, with a minimum of 24 hours notice.
- Freeze announcements include: name, start date, end date, affected environments, reason, and exception policy.
- All active engagements affected by the freeze are notified.

---

## 5. Freeze Enforcement

### 5.1 Pre-Operation Check

Before any deployment or write operation, the system:

1. Determines the target environment.
2. Checks the current time against the defined change windows for that environment.
3. Checks the current date against all active freeze periods for that environment.
4. If the operation falls outside an approved window OR within a freeze period, the operation is blocked.

### 5.2 Blocked Operations

| Scenario | State Transition | Reason Code | Behaviour |
|---|---|---|---|
| Outside change window | Request remains in current state | `outside_change_window` | Deployment queued for next available window |
| Within freeze period | Request transitions to `blocked` | `freeze_period` | Deployment blocked until freeze ends or exception granted |

- Operations blocked by change windows are automatically retried at the next available window.
- Operations blocked by freeze periods remain in `blocked` state until the freeze period ends or an emergency exception is granted.

### 5.3 Enforcement Scope

| Operation Type | Dev | Test | Prod |
|---|---|---|---|
| Data pipeline execution | Not enforced | Window enforced | Window enforced |
| Notebook deployment | Not enforced | Window enforced | Window enforced |
| Semantic model deployment | Not enforced | Window enforced | Window enforced |
| Configuration changes | Not enforced | Window enforced | Window enforced |
| Schema changes | Freeze only | Window and freeze | Window and freeze |
| Read-only operations | Not enforced | Not enforced | Not enforced |

Read-only operations (monitoring, reporting, environment scout) are never subject to window or freeze enforcement.

---

## 6. Emergency Exceptions for SEV-1 and SEV-2

### 6.1 Exception Eligibility

Only SEV-1 and SEV-2 incidents per `/policies/incident-sre-mode.md` may bypass freeze periods. SEV-3 and SEV-4 incidents must wait for the freeze to end.

### 6.2 Bypass Authorisation

| Severity | Bypass Authority | Pre-Authorisation |
|---|---|---|
| SEV-1 (Critical) | Incident commander with operator authority | Bypass is automatic for confirmed SEV-1; post-action audit mandatory |
| SEV-2 (High) | Operator approval required before bypass | Operator reviews and explicitly authorises the bypass |

### 6.3 Exception Constraints

- Emergency exceptions apply only to the specific artefacts required to resolve the incident.
- No unrelated changes may be included in an emergency exception deployment.
- The minimum viable fix is deployed; comprehensive remediation waits for the next standard window.
- All emergency exception deployments include enhanced monitoring for the first 24 hours after deployment.

### 6.4 Post-Action Audit

All freeze bypasses require post-action audit:

| Audit Element | Description | Timeline |
|---|---|---|
| Incident reference | Link to the incident record per `/policies/incident-sre-mode.md` | Immediate |
| Bypass justification | Business reason for the bypass | Within 24 hours |
| Changes deployed | List of all changes made during the bypass | Within 24 hours |
| Impact assessment | Assessment of any disruption caused by the bypass | Within 2 business days |
| Verification results | Post-deployment verification outcomes | Within 24 hours |
| Lessons learned | Whether the incident could have been prevented or resolved without a freeze bypass | Within 5 business days |

Audit records are stored and linked to both the incident record and the freeze period record.

---

## 7. Autonomous Scheduling

### 7.1 Scheduling Rules

The system autonomously schedules deployments within approved windows:

| Rule | Description |
|---|---|
| Window alignment | Deployments are scheduled for the next available change window |
| Priority ordering | Expedited requests are scheduled before standard requests per `/policies/service-packaging-guardrails.md` |
| Capacity awareness | Scheduling respects the max_changes_per_window limit |
| Dependency ordering | Dependent deployments are scheduled in the same window in dependency order |
| Buffer time | A minimum 30-minute buffer is maintained between sequential deployments |
| Rollback reservation | At least 1 hour of window time is reserved after the last deployment for potential rollback |
| Freeze awareness | The scheduler does not schedule deployments into known freeze periods |

### 7.2 Scheduling Preferences

When multiple windows are available:

| Preference | Rationale |
|---|---|
| Earlier window preferred | Reduces wait time for the customer |
| Mid-week preferred over Monday/Friday | Reduces risk of weekend and start-of-week complications |
| Windows with fewer scheduled changes preferred | Reduces concurrent deployment risk |
| Windows followed by business hours preferred | Enables rapid response if issues arise |

### 7.3 Out-of-Window Requests

Deployments requested outside approved windows:

1. The operator is notified with the deployment details, target window, and next available window.
2. If the operator approves the out-of-window deployment, it proceeds with enhanced logging.
3. Out-of-window deployments are flagged in the execution journal for audit purposes.
4. The customer is notified of the out-of-window deployment.

---

## 8. Calendar Management

### 8.1 Change Calendar

A consolidated change calendar is maintained showing:
- All customer change windows across all environments.
- All active and planned freeze periods.
- All scheduled deployments.
- All completed deployments with outcomes.

### 8.2 Calendar Conflicts

When a scheduled deployment conflicts with a newly declared freeze:
1. The deployment is automatically rescheduled to the next available window after the freeze.
2. The customer is notified of the rescheduling with the new timeline.
3. If the deployment is urgent, it follows the expedited process per `/policies/service-packaging-guardrails.md`.

---

## 9. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/control-plane.md` | Reference | State transitions for blocked operations |
| `/policies/incident-sre-mode.md` | Reference | Emergency exception rules for SEV-1/SEV-2 |
| `/policies/approval-matrix.md` | Reference | Approval for out-of-window deployments |
| `/policies/service-packaging-guardrails.md` | Reference | Priority ordering for scheduling |
| `/policies/cicd-promotion-rehydration.md` | Reference | Promotion scheduling within windows |
| `/policies/knowledge-refresh.md` | Reference | Monthly refresh cycles respect freeze periods |
| `/policies/observability.md` | Reference | Enhanced monitoring for exception deployments |
| Customer context files | Read | Change window and freeze period definitions |

---

## 10. Relationship to Core Blueprint

This policy extends the **Control Plane** principle of the core blueprint. The core blueprint establishes that work items follow a canonical state model with defined transitions. This policy adds time-based scheduling constraints that ensure changes are deployed only during approved windows, protecting customer environments from disruption during critical business periods.

The emergency exception mechanism preserves the governance framework while acknowledging that production incidents require rapid response regardless of calendar constraints. The mandatory post-action audit ensures that every exception is documented and reviewed.

---

## 11. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
