# AI Decision Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All AI-assisted decisions across all capabilities and environments

---

## 1. Purpose

This policy defines the decision classification framework that governs how the AI Fabric Dev Team handles decisions during request processing. It establishes four decision categories with explicit routing rules, confidence thresholds, grounding requirements, fallback behavior, and audit logging requirements.

---

## 2. Decision Categories

Every decision made during request processing is classified into exactly one of the following four categories. The category determines the level of evidence, confidence, and approval required.

### 2.1 Deterministic Required

Decisions that are fully determined by defined rules with no ambiguity or judgment involved.

| Attribute | Value |
|-----------|-------|
| Evidence required | Rule reference only |
| Reasoning trace | Not required |
| Confidence score | Not applicable |
| Approval | Not required |
| Audit record | Logged with category and rule reference |

**Example decisions:**
- Naming convention application (direct pattern substitution)
- State transition determination (lookup in `/policies/control-plane.md` transition table)
- Schema validation (field presence and type checking)
- Approval routing (lookup in `/policies/approval-matrix.md`)
- Rollback class assignment (deterministic mapping from artifact type)

### 2.2 AI-Assisted

Decisions that follow defined rules but require pattern matching, classification, or assessment where the agent applies judgment within bounded parameters.

| Attribute | Value |
|-----------|-------|
| Evidence required | Rule reference plus reasoning trace |
| Reasoning trace | Required — must document the reasoning path |
| Confidence score | Required — must exceed 0.8 threshold for auto-progression |
| Approval | Auto-progress with audit trail if confidence ≥ 0.8 |
| Audit record | Logged with category, reasoning trace, and confidence score |

**Example decisions:**
- Complexity tier classification (Tier 1, 2, or 3)
- Entry-point detection (greenfield, bronze exists, etc.)
- Clarification assessment (blocking vs non-blocking information gap)
- Error classification (transient, permanent, operator-required)
- Documentation completeness assessment

**Threshold rule:** If confidence falls below 0.8, the decision escalates to Human Approval Required.

### 2.3 AI-Preferred with Grounding

Decisions where the agent has strong capability but must ground its reasoning in retrievable evidence before proceeding. These decisions involve inference, optimization, or design judgment.

| Attribute | Value |
|-----------|-------|
| Evidence required | At least one evidence type must be retrieved and cited |
| Reasoning trace | Required — must include grounding citations |
| Confidence score | Required — mandatory for all decisions in this category |
| Approval | Operator review at the next quality gate |
| Audit record | Logged with category, evidence references, grounding citations, and confidence score |

**Acceptable evidence types:**
- Source data profiling results
- Pattern library match from `/policies/pattern-library-retrieval.md`
- Prior project reference (anonymized, from pattern registry)
- External documentation (Microsoft Fabric docs, Kimball methodology)
- Architecture Decision Record (ADR)
- Customer-provided business rules or workbooks

**Example decisions:**
- Dimensional model inference (fact vs dimension, grain definition)
- SCD strategy selection (Type 1, 2, 3, or hybrid)
- Performance optimization strategy
- Pattern selection from the registry
- Data quality threshold calibration
- Ingestion strategy selection (full, incremental, streaming)

**Escalation rule:** If no evidence is retrievable for a decision in this category, the decision must escalate to Human Approval Required.

### 2.4 Human Approval Required

Decisions that require explicit human judgment and approval before the system may proceed. These involve irreversible actions, security implications, or insufficient AI confidence.

| Attribute | Value |
|-----------|-------|
| Evidence required | Full evidence package assembled for operator |
| Reasoning trace | Required — included in decision package |
| Confidence score | Documented but does not gate the decision |
| Approval | Explicit operator approval per `/policies/approval-matrix.md` |
| Audit record | Logged with full decision package, approval record, and outcome |

**Example decisions:**
- Production deployment authorization
- Schema-breaking changes to contracted entities
- Security configuration changes (RLS, permissions, credentials)
- Data rollback decisions (Class 5 rollback)
- Customer-facing deliverable sign-off
- Any decision where AI confidence falls below 0.5
- Any AI-Preferred decision where no evidence could be retrieved
- Cross-customer impact decisions

---

## 3. Grounding Requirements

### 3.1 When Grounding Is Required

All decisions classified as AI-Preferred with Grounding must include at least one grounding citation before the decision can be recorded and acted upon.

### 3.2 Grounding Process

1. Identify the decision type and required evidence.
2. Query available evidence sources (profiling data, pattern registry, ADRs, documentation).
3. Retrieve and evaluate at least one relevant evidence item.
4. Cite the evidence in the decision record's `grounding_citations` field.
5. If no evidence is available, escalate to Human Approval Required.

### 3.3 Evidence Quality

Evidence must be:
- **Retrievable:** The evidence source must be identifiable and accessible.
- **Relevant:** The evidence must directly relate to the decision being made.
- **Current:** Evidence from prior projects must still be applicable (patterns not deprecated, methodology not superseded).

---

## 4. Confidence Handling

### 4.1 Confidence Bands

| Band | Score Range | Behavior |
|------|-----------|----------|
| High | > 0.8 | AI-Assisted decisions auto-progress. AI-Preferred decisions proceed to quality gate review. |
| Medium | 0.5 – 0.8 | AI-Assisted decisions require enhanced logging and operator notification. AI-Preferred decisions proceed with operator flagging at next gate. |
| Low | < 0.5 | All decisions escalate to Human Approval Required regardless of original category. |

### 4.2 Confidence Calibration

Confidence scores are calibrated through the post-delivery learning loop per `/policies/post-delivery-learning.md`. The calibration process compares predicted confidence to actual outcomes and adjusts thresholds when systematic over-confidence or under-confidence is detected.

---

## 5. Fallback Behavior

When a decision cannot be made autonomously (insufficient evidence, low confidence, or category requires human approval):

1. **Halt** autonomous progression for the affected execution step.
2. **Record** the decision point with all available context in the Control Metadata Lakehouse.
3. **Present** a structured decision package to the operator per `/templates/docs/ai_decision_package_template.md`.
4. **Transition** the request to `awaiting_approval` if the decision gates further execution.
5. **Wait** for explicit operator approval before resuming.
6. **Log** the operator's decision and rationale in the decision record.

---

## 6. Audit Logging

Every decision — regardless of category — produces a structured record per `/schemas/ai-decision-record.schema.yaml`. Records are stored in the Control Metadata Lakehouse AI decision domain (table prefix: `ai_`).

### 6.1 Audit Record Contents

| Field | Description |
|-------|-------------|
| `decision_id` | Unique decision identifier |
| `request_id` | Parent request |
| `step_id` | Execution step |
| `category` | Decision category |
| `description` | What was being decided |
| `evidence_references` | Evidence consulted |
| `confidence_score` | Numeric confidence (nullable for deterministic) |
| `grounding_citations` | Specific grounding evidence (nullable) |
| `outcome` | The decision made |
| `actor` | system or operator |
| `timestamp` | When the decision was recorded |

### 6.2 Audit Completeness

At every quality gate, the QA Analyst verifies that all decisions made during the preceding execution steps have corresponding audit records. Missing records are a gate failure.

---

## 7. Decision Routing Protocol

The Orchestrator serves as the master decision router. At each execution step:

1. Identify all decision points within the step.
2. Classify each decision into one of the four categories.
3. For Deterministic Required: execute directly, log the decision.
4. For AI-Assisted: verify confidence ≥ 0.8, execute with audit trail, escalate if below threshold.
5. For AI-Preferred with Grounding: retrieve evidence, record decision with grounding, queue for gate review.
6. For Human Approval Required: assemble decision package, transition to `awaiting_approval`, wait for operator.

---

## 8. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/approval-matrix.md` | Human Approval Required decisions follow the canonical approval authority chain |
| `/policies/control-plane.md` | Fallback transitions use `awaiting_approval` state |
| `/policies/observability-and-metrics.md` | Decision records contribute to confidence calibration metrics |
| `/policies/post-delivery-learning.md` | Confidence calibration learning records feed threshold adjustments |
| `/policies/pattern-library-retrieval.md` | Pattern matches serve as grounding evidence for AI-Preferred decisions |
| `/schemas/ai-decision-record.schema.yaml` | Schema contract for all decision records |
| `/templates/docs/ai_decision_package_template.md` | Template for operator escalation packages |

---

## 9. Relationship to Core Blueprint

This policy extends the following Core Blueprint v3.2.1 elements:

- **Approval Matrix (Section 9.1):** Decision categories integrate with the canonical approval model. Human Approval Required decisions follow the same approval authority chain and risk trigger framework.
- **Quality Gates (Section 14.1):** Decision audit verification is added as a check within existing gates G0–G5. No new gates are introduced.
- **Execution Journal (Section 15.1):** Decision records use the existing journal infrastructure. The `ai_decision_records` table in the Control Metadata Lakehouse extends the observability model.

---

## 10. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-25 | Initial release as part of v3.3.1 extension pack |
