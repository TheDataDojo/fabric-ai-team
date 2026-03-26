# Post-Delivery Learning Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All completed deliveries, near-misses, and operational outcomes across customer engagements.

---

## 1. Purpose

This policy defines the post-delivery learning loop including five capture points, learning record format, the promotion process through knowledge refresh, and aggregation reporting. It ensures that operational experience is systematically captured and channelled into validated improvements through the controlled knowledge refresh lifecycle.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Learning Capture | The structured recording of an operational observation that may inform system improvement |
| Near-Miss | A quality gate failure that was corrected through rework within the same request |
| Defect | A post-delivery issue traced back to a prior delivery as root cause |
| Pattern Candidate | A from-scratch solution that passed all gates and may be suitable for the pattern registry |
| Calibration | A comparison of decision confidence at execution time to actual outcome at delivery |
| Efficiency | A comparison of estimated effort to actual effort for estimation model improvement |
| Promotion | The process of converting a learning record into a system improvement through knowledge refresh |

---

## 3. Five Learning Capture Points

### 3.1 Near-Miss

**Trigger:** Any state transition from `qa_failed` back to `executing` that subsequently reaches `ready_for_delivery`.

**Capture content:**

| Field | Description |
|---|---|
| failed_gate | Which quality gate (G0-G5) failed |
| failure_reason | Specific reason for the gate failure |
| rework_description | What was changed to resolve the failure |
| root_cause | Why the failure occurred in the first place |
| prevention_recommendation | Suggested action to prevent similar failures |
| time_to_remediate | Duration from failure to successful re-pass |

**Purpose:** Capture what nearly went wrong to prevent future occurrences. Near-misses are leading indicators of potential systemic issues.

**Example:** A G2 code review fails because a notebook uses a deprecated API. The rework replaces the API call. The root cause is that the pattern template has not been updated. The prevention recommendation is to update the template through knowledge refresh.

### 3.2 Defect

**Trigger:** Any incident or change request that references a previously `delivered` or `closed` request as the root cause.

**Capture content:**

| Field | Description |
|---|---|
| original_request_id | Reference to the delivery that introduced the defect |
| defect_description | Description of the defect as observed |
| root_cause_analysis | Analysis of why the defect was introduced |
| delivery_phase | Phase where the defect was introduced (design, build, test, deploy) |
| escaped_gate | Which quality gate should have caught this defect |
| prevention_recommendation | Suggested action to prevent similar defects |
| customer_impact | Description of the impact on the customer |

**Purpose:** Understand why the defect escaped quality gates and prevent recurrence.

**Example:** A semantic model produces incorrect totals because a DAX measure uses SUM instead of SUMX for a many-to-many relationship. The root cause is incorrect pattern selection. The escaped gate is G3 (data validation). The prevention recommendation is to add a specific DAX validation check for many-to-many scenarios.

### 3.3 Pattern Candidate

**Trigger:** G5 passage where no registered pattern was used, per `/policies/pattern-library-retrieval.md`.

**Capture content:**

| Field | Description |
|---|---|
| solution_description | Description of the approach taken |
| problem_type | The category of problem solved (ingestion, transformation, etc.) |
| quality_gate_results | Summary of all gate results (especially first-pass success) |
| generalisability_assessment | Analysis of whether this approach could serve other customers |
| implementation_reference | Reference to the artefact(s) implementing this approach |
| customer_data_references | Elements that would need abstraction per `/policies/provenance-enforcement.md` |

**Purpose:** Identify solutions worthy of promotion to the shared pattern library.

### 3.4 Calibration

**Trigger:** Every request that reaches `delivered` or `closed` state.

**Capture content:**

| Field | Description |
|---|---|
| decision_points | Key decisions made during execution (pattern selection, assumption choices, design decisions) |
| confidence_at_decision | Confidence level at each decision point (high/medium/low) |
| actual_outcome | Whether the decision proved correct at delivery |
| accuracy_assessment | Whether confidence was appropriately calibrated |
| threshold_adjustment | Recommendation for adjusting confidence thresholds |

**Purpose:** Calibrate confidence thresholds to improve future decision accuracy. If decisions marked as "high confidence" frequently prove incorrect, the threshold needs adjustment.

### 3.5 Efficiency

**Trigger:** Every request that reaches `delivered` or `closed` state.

**Capture content:**

| Field | Description |
|---|---|
| estimated_duration | Duration estimated during triage per `/policies/service-packaging-guardrails.md` |
| actual_duration | Actual duration from `executing` to `ready_for_delivery` |
| variance | Difference between estimated and actual (positive = over-run, negative = early) |
| variance_root_cause | Reason for the variance (scope change, rework, blocking, external dependency, estimation error) |
| size_category | Package size assigned during triage |
| estimation_adjustment | Recommendation for adjusting estimation model parameters |

**Purpose:** Calibrate estimation models to improve future sizing accuracy.

---

## 4. Learning Record Format

All learning records follow a common structure:

| Field | Description | Required |
|---|---|---|
| learning_id | Unique identifier for the learning record | Yes |
| capture_type | One of: near_miss, defect, pattern_candidate, calibration, efficiency | Yes |
| request_id | Reference to the originating request | Yes |
| customer_id | Customer context (for isolation; learning records are customer-scoped until abstracted) | Yes |
| capture_date | Date the learning was captured | Yes |
| description | Narrative description of the learning | Yes |
| root_cause | Root cause analysis (for near-miss and defect types) | Conditional |
| recommendation | Recommended action or system improvement | Yes |
| promotion_status | Status: captured, under_review, promoted, deferred, rejected | Yes |
| promotion_reference | Reference to the knowledge refresh record if promoted | Conditional |
| reviewer | Person who reviewed the learning record | Yes (after review) |
| review_date | Date of review | Yes (after review) |

---

## 5. Promotion Through Knowledge Refresh

### 5.1 Absolute Rule

No learning record directly modifies the shared system. All changes flow through the controlled promotion path defined in `/policies/knowledge-refresh.md`. This ensures that operational observations are validated before they influence future deliveries.

### 5.2 Promotion Path

| Step | Action | Owner |
|---|---|---|
| 1 | Learning record is captured (automatic for calibration and efficiency; requires review for near-miss, defect, and pattern candidate) | System / Delivery engineer |
| 2 | Learning record is reviewed for actionability and generalisability | Delivery lead |
| 3 | Actionable learnings are submitted to the knowledge refresh workflow per `/policies/knowledge-refresh.md` | Delivery lead |
| 4 | The knowledge refresh lifecycle (detect, assess, validate, approve, promote) is followed | Per knowledge refresh policy |
| 5 | Approved changes are integrated into the shared system (patterns, templates, policies, thresholds) | System |
| 6 | The learning record is updated with promotion_status and promotion_reference | System |

### 5.3 Promotion Criteria by Capture Type

| Capture Type | Promotion Target | Promotion Criteria |
|---|---|---|
| Near-miss | Quality gate checklist update, policy clarification, or pattern improvement | Root cause is systemic (not a one-time error); prevention is generalisable |
| Defect | Quality gate checklist update, regression baseline update, or pattern fix | Defect could affect other customers or engagements |
| Pattern candidate | Pattern registry per `/policies/model-pattern-registry.md` | Passes generalisability, quality, novelty, and complexity review per `/policies/pattern-library-retrieval.md` |
| Calibration | Confidence threshold adjustment in routing or decision logic | Statistical significance demonstrated across 10+ data points |
| Efficiency | Estimation model parameters in service packaging per `/policies/service-packaging-guardrails.md` | Statistical significance demonstrated across 10+ data points |

### 5.4 Deferred and Rejected Learnings

- Learnings that do not meet promotion criteria are marked as `deferred` with a re-evaluation date.
- Deferred learnings are re-evaluated at the next quarterly review.
- Learnings that are determined to be non-generalisable or one-time events are marked as `rejected` with documented rationale.
- Rejected learnings are retained for historical reference but excluded from promotion review.

---

## 6. Learning Aggregation

### 6.1 Quarterly Aggregation

Learning records are aggregated quarterly to identify systemic trends:

| Aggregation | Analysis | Action Trigger |
|---|---|---|
| Near-miss frequency by gate | Identifies which gates catch the most issues | If one gate accounts for more than 40% of near-misses, that gate's checklist is reviewed |
| Defect frequency by delivery phase | Identifies which phases introduce the most defects | If one phase accounts for more than 40% of defects, that phase's procedures are reviewed |
| Pattern candidate volume by category | Indicates gaps in the pattern library | Categories with 3+ candidates per quarter are prioritised for pattern development |
| Calibration drift | Identifies systematic over- or under-confidence in decisions | Statistical analysis triggers threshold adjustment |
| Estimation accuracy trend | Identifies systematic over- or under-estimation by size category | Persistent variance above 25% triggers estimation model recalibration |

### 6.2 Aggregation Reporting

Quarterly learning aggregation reports include:
- Total learning records captured by type.
- Promotion rate (percentage of learnings that resulted in system improvements).
- Trend comparison to prior quarters.
- Top systemic issues identified.
- Action items with owners and due dates.

Aggregation results feed into the quarterly capability maturity assessment per `/policies/capability-maturity-matrix.md`.

---

## 7. Customer Isolation in Learning

- Learning records are customer-scoped and respect customer isolation per `/policies/provenance-enforcement.md`.
- Aggregation reporting uses anonymised customer references.
- Pattern candidates undergo the abstraction process before any promotion to shared assets.
- No customer-specific data or identifiers appear in aggregation reports.

---

## 8. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/knowledge-refresh.md` | Outbound | Promotion path for actionable learnings |
| `/policies/pattern-library-retrieval.md` | Outbound | Pattern candidate flagging and review |
| `/policies/model-pattern-registry.md` | Outbound | Pattern candidate promotion to registry |
| `/policies/capability-maturity-matrix.md` | Outbound | Aggregation results feed maturity assessment |
| `/policies/quality-gates.md` | Reference | Gate failure triggers near-miss capture |
| `/policies/incident-sre-mode.md` | Reference | Incidents trigger defect capture |
| `/policies/service-packaging-guardrails.md` | Reference | Efficiency data calibrates estimation models |
| `/policies/provenance-enforcement.md` | Reference | Customer isolation in learning records |
| `/policies/control-plane.md` | Reference | State transitions trigger capture |

---

## 9. Relationship to Core Blueprint

This policy extends the **Observability** principle of the core blueprint. The core blueprint establishes that observability is built in, not bolted on. This policy provides the structured post-delivery learning capture and aggregation that extends observability beyond runtime monitoring into the continuous improvement domain.

Learning records linked to execution journal entries provide full traceability from operational observation through analysis to system improvement. The five capture points ensure that different types of learning — failures, successes, accuracy, and efficiency — are all systematically captured and processed.

---

## 10. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
