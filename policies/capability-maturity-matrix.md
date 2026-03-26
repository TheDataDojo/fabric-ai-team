# Capability Maturity Matrix Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All delivery capabilities and their operational maturity across the AI Fabric Dev Team.

---

## 1. Purpose

This policy defines the four maturity levels (M1-M4) with specific thresholds, the assessment criteria, quarterly assessment cadence, level transition rules, and the service implications of each maturity level. It ensures that capabilities operate with oversight proportional to their proven reliability, and that maturity progression is data-driven and governed.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Capability | A distinct functional area of the AI Fabric Dev Team (e.g., notebook building, pipeline building, semantic modelling, data validation) |
| Maturity Level | One of four graduated levels (M1-M4) reflecting the proven reliability and autonomy of a capability |
| Assessment | A structured evaluation of a capability's metrics against maturity level thresholds |
| Promotion | Advancement of a capability to a higher maturity level based on meeting all threshold criteria |
| Demotion | Regression of a capability to a lower maturity level based on sustained metrics decline or critical incidents |
| Oversight | The degree of human review and approval required for a capability's outputs |

---

## 3. Four Maturity Levels

### 3.1 M1 — Experimental

**Definition:** The capability is new or recently introduced. Insufficient track record to assess reliability. High oversight required.

**Thresholds:**

| Criterion | Threshold |
|---|---|
| Delivery count | Fewer than 3 successful deliveries |
| First-pass rate | No minimum (insufficient data) |
| Rework rate | No maximum (insufficient data) |
| Defect rate | No maximum (insufficient data) |
| Pattern coverage | No minimum |
| Baseline availability | Not required |

**Operational model:**

| Dimension | Requirement |
|---|---|
| Oversight | Full human review required at every quality gate (G0-G5) |
| Approval | Operator approval required regardless of tier or environment per `/policies/approval-matrix.md` |
| Autonomy | No autonomous operation; every decision requires human confirmation |
| Risk posture | High risk; untested capability with limited track record |
| Request classification | All requests treated as Tier 2+ regardless of actual tier |

### 3.2 M2 — Controlled Beta

**Definition:** The capability has a growing track record. Sufficient evidence to allow limited autonomy in low-risk scenarios.

**Thresholds:**

| Criterion | Threshold |
|---|---|
| Delivery count | 3-9 successful deliveries |
| First-pass rate | No minimum (tracking begins) |
| Rework rate | No maximum (tracking begins) |
| Defect rate | No maximum (tracking begins) |
| Pattern coverage | No minimum |
| Baseline availability | Recommended |

**Operational model:**

| Dimension | Requirement |
|---|---|
| Oversight | Human review at critical decision points (G1 design, G3 data validation, G5 delivery readiness) |
| Approval | Operator approval required for Tier 2+ requests or test/prod environments per `/policies/approval-matrix.md` |
| Autonomy | Limited autonomous operation for Tier 1 requests in dev environments |
| Risk posture | Moderate risk; growing evidence base but insufficient for full autonomy |
| Request classification | Tier 1 requests in dev may use standard model; all others elevated |

### 3.3 M3 — Launch Ready

**Definition:** The capability has a substantial track record demonstrating reliable operation. Standard governance applies.

**Thresholds:**

| Criterion | Threshold |
|---|---|
| Delivery count | 10 or more successful deliveries |
| First-pass rate | Greater than 85% (gates passed on first attempt) |
| Rework rate | No maximum (tracked for trending) |
| Defect rate | No maximum (tracked for trending) |
| Pattern coverage | No minimum (tracked for trending) |
| Baseline availability | Required for standard scenarios |

**Operational model:**

| Dimension | Requirement |
|---|---|
| Oversight | Standard controls apply per `/policies/approval-matrix.md` and `/policies/quality-gates.md` |
| Approval | Standard model: auto-progress in dev, notification in test, explicit approval in prod |
| Autonomy | Autonomous operation within governed boundaries defined by policies |
| Risk posture | Low risk; substantial evidence of reliable operation |
| Request classification | Standard classification per `/skills/request-analyst.md` |

### 3.4 M4 — Optimised

**Definition:** The capability has an extensive track record with consistently high quality. Reduced oversight is warranted.

**Thresholds:**

| Criterion | Threshold |
|---|---|
| Delivery count | 25 or more successful deliveries |
| First-pass rate | Greater than 90% |
| Rework rate | Less than 10% (requests requiring rework after gate failure) |
| Defect rate | Less than 5% (deliveries with post-delivery defects) |
| Pattern coverage | Greater than 90% of solutions use registered patterns |
| Baseline availability | Active regression baselines exist for all standard scenarios |

**Operational model:**

| Dimension | Requirement |
|---|---|
| Oversight | Reduced oversight; human review at G5 only for standard requests |
| Approval | Standard model with G5-only review for standard requests; full model retained for Tier 3 and prod |
| Autonomy | Full autonomous operation with minimal oversight for standard requests |
| Risk posture | Minimal risk; comprehensive evidence of consistent, high-quality operation |
| Request classification | Standard classification with reduced overhead for routine tasks |

---

## 4. Assessment Criteria

Each capability is assessed on the following dimensions:

| Criterion | Description | Data Source |
|---|---|---|
| Delivery count | Total number of successful deliveries that reached `delivered` or `closed` state | Execution journal state transitions |
| First-pass rate | Percentage of quality gates passed on the first attempt (no `qa_failed` transitions before passing) | State transition history |
| Rework rate | Percentage of requests that required rework after a gate failure | Near-miss learning records per `/policies/post-delivery-learning.md` |
| Defect rate | Percentage of deliveries that generated post-delivery defect learning records | Defect learning records per `/policies/post-delivery-learning.md` |
| Pattern coverage | Percentage of solutions that used a registered pattern rather than from-scratch development | Pattern retrieval records per `/policies/pattern-library-retrieval.md` |
| Baseline availability | Whether active regression baselines exist for the capability's standard scenarios | Baseline records per `/policies/regression-benchmark-harness.md` |

### 4.1 Measurement Rules

- Delivery count is cumulative and never resets (except after a major capability redesign).
- First-pass rate is calculated over a rolling 12-month window.
- Rework rate is calculated over a rolling 12-month window.
- Defect rate is calculated over a rolling 12-month window.
- Pattern coverage is calculated over a rolling 6-month window.
- Baseline availability is assessed at the point of each assessment.

---

## 5. Assessment Cadence

### 5.1 Quarterly Assessment

Capability maturity is assessed quarterly:

| Activity | Timing | Owner |
|---|---|---|
| Metrics collection | First week of quarter | Automated from execution data |
| Assessment review | Second week of quarter | Delivery lead and team lead |
| Level transition decisions | Second week of quarter | Team lead approval |
| Updated maturity matrix publication | Third week of quarter | System update |
| Stakeholder communication | Third week of quarter | Delivery lead notifies affected engagements |

### 5.2 Ad-Hoc Assessment

Ad-hoc assessments may be triggered by:

| Trigger | Scope | Timeline |
|---|---|---|
| Sustained metrics decline | 3 consecutive months below threshold for any criterion | Within 5 business days of detection |
| Critical incident | SEV-1 or SEV-2 incident directly caused by a specific capability | During post-incident review per `/policies/incident-sre-mode.md` |
| Capability request | Request to elevate a capability for a specific customer engagement | Within 10 business days of request |
| Platform change | Significant Microsoft Fabric platform update affecting capability behaviour | At next scheduled assessment or within 20 business days |

---

## 6. Level Transition Rules

### 6.1 Promotion

A capability is promoted to the next maturity level when ALL criteria for the target level are met:

| Transition | Required Criteria |
|---|---|
| M1 to M2 | 3+ successful deliveries |
| M2 to M3 | 10+ successful deliveries AND greater than 85% first-pass rate |
| M3 to M4 | 25+ successful deliveries AND greater than 90% first-pass rate AND less than 10% rework rate AND less than 5% defect rate AND greater than 90% pattern coverage AND active regression baselines for all standard scenarios |

Promotion requirements:
- All criteria must be met simultaneously at the time of assessment.
- Team lead approval is required for all promotions.
- Promotion is recorded in the execution journal.
- All active engagements using the capability are notified of the maturity level change.

### 6.2 Demotion

A capability is demoted when sustained metrics decline is observed:

| Demotion Trigger | Definition | Response |
|---|---|---|
| Sustained decline | 3 consecutive months where any criterion falls below the current level's threshold | Month 1: notification; Month 2: warning; Month 3: demotion |
| Critical incident | A SEV-1 or SEV-2 incident directly caused by the capability per `/policies/incident-sre-mode.md` | Immediate demotion by one level |
| Pattern failure | A registered pattern associated with the capability fails regression benchmarks per `/policies/regression-benchmark-harness.md` | Review at next assessment; immediate if failure is critical |

Demotion requirements:
- Demotions are immediate for critical incidents; gradual for sustained decline.
- Team lead approval is required.
- Demotion is recorded in the execution journal.
- A remediation plan is developed within 10 business days of demotion.
- All active engagements using the capability are notified.

### 6.3 Transition Effects

When a capability's maturity level changes:

| Effect | Promotion | Demotion |
|---|---|---|
| In-flight requests | Continue at previously assigned oversight level | Elevated to new (higher) oversight level immediately |
| New requests | Adopt updated maturity level's oversight requirements | Adopt updated maturity level's oversight requirements |
| Routing manifest | Maturity level field updated for new requests | Maturity level field updated for all active requests |
| Pattern library | No change | Associated patterns reviewed for quality |

---

## 7. Service Implications

### 7.1 Oversight Model by Level

| Level | Request Classification | Approval Model | Quality Gate Model |
|---|---|---|---|
| M1 | All requests treated as Tier 2+ | Operator approval at every gate | Full human review at every gate |
| M2 | Tier 1/dev: standard; others: elevated | Operator approval for Tier 2+ or test/prod | Human review at G1, G3, G5 |
| M3 | Standard per `/skills/request-analyst.md` | Standard per `/policies/approval-matrix.md` | Standard per `/policies/quality-gates.md` |
| M4 | Standard with reduced overhead | Standard with G5-only review for standard requests | Automated gates with human review at G5 only |

### 7.2 Routing Manifest Integration

The routing manifest includes maturity-level fields:

| Manifest Field | Value | Impact |
|---|---|---|
| capability_maturity | M1, M2, M3, or M4 | Determines oversight requirements |
| oversight_level | full, enhanced, standard, reduced | Derived from maturity level |
| approval_override | Any maturity-driven approval escalation | Overrides standard approval if more restrictive |

### 7.3 Customer Communication

Customers are informed of capability maturity levels:
- At engagement onboarding: current maturity levels for all capabilities that will be used.
- At quarterly assessments: any maturity level changes affecting their engagement.
- At maturity transitions: specific notification of the change and its implications for their oversight model.

---

## 8. Maturity Improvement Roadmap

For each capability below M4, a maturity improvement roadmap is maintained:

| Component | Description |
|---|---|
| Current level | The capability's current maturity level |
| Target level | The next target level |
| Gap analysis | Which criteria are not yet met and by how much |
| Improvement actions | Specific actions to close each gap |
| Timeline | Estimated timeline to reach the target level |
| Dependencies | Prerequisites for advancement (patterns needed, baselines to create) |

Improvement roadmaps are reviewed at each quarterly assessment.

---

## 9. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/approval-matrix.md` | Reference | Maturity-driven approval escalation |
| `/policies/quality-gates.md` | Reference | Maturity-driven gate review requirements |
| `/policies/post-delivery-learning.md` | Inbound | Defect and near-miss rates feed maturity metrics |
| `/policies/regression-benchmark-harness.md` | Inbound | Baseline availability assessment |
| `/policies/pattern-library-retrieval.md` | Inbound | Pattern coverage assessment |
| `/policies/incident-sre-mode.md` | Inbound | Critical incidents trigger demotion assessment |
| `/policies/service-packaging-guardrails.md` | Reference | Efficiency data by capability |
| `/policies/knowledge-refresh.md` | Reference | Strategic refresh triggered by maturity advancement |
| `/skills/request-analyst.md` | Outbound | Maturity level influences request classification |

---

## 10. Relationship to Core Blueprint

This policy extends the **Classification** principle of the core blueprint. The core blueprint establishes that requests are classified and tiered to determine appropriate governance. This policy adds a capability dimension to classification, ensuring that the maturity and proven reliability of each capability influences the oversight applied to requests that use it.

The four maturity levels create a graduated autonomy model where capabilities earn reduced oversight through demonstrated performance. This balances efficiency (avoiding unnecessary human review for proven capabilities) with safety (requiring maximum oversight for unproven capabilities).

---

## 11. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
