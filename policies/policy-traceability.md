# Policy Traceability

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All decisions made during request processing across all workflows

---

## 1. Purpose

This policy mandates that every major decision produced during delivery includes a structured trace linking the decision to the policy that governed it, the specific rule applied, and the metadata inputs that informed it. This eliminates ungrounded or free-text justifications and ensures that every action is auditable against the governing policy framework.

---

## 2. Core Rules

| # | Rule | Enforcement |
|---|---|---|
| T1 | Every decision that selects between alternatives MUST include a `policy_ref` identifying the governing policy file and section. | Validated at G2 (code review) and G5 (delivery readiness) |
| T2 | Every decision MUST include a `rule_ref` identifying the specific rule, criterion, or threshold applied. | Validated at G5 |
| T3 | Every decision MUST list `metadata_inputs` — the specific data points, profiling results, or contract values that informed the decision. | Validated at G5 |
| T4 | Free-text justifications without structured trace fields are NOT accepted as decision records. | Rejected at G5 metadata completeness check |
| T5 | Decision traces are immutable once written. Corrections create a new trace referencing the original. | Enforced by `lh_control` write rules |

---

## 3. Decision Trace Structure

Every decision trace follows the schema defined in `/schemas/decision-trace.schema.yaml`:

| Field | Type | Required | Description |
|---|---|---|---|
| `trace_id` | string | Yes | Unique identifier: `DT-{entity}-{date}-{seq}` |
| `request_id` | string | Yes | Parent request identifier |
| `step_id` | string | Yes | Workflow step where the decision was made |
| `decision_type` | enum | Yes | Category of decision (see Section 4) |
| `decision_description` | string | Yes | What was decided |
| `outcome` | string | Yes | The selected option or result |
| `policy_ref` | string | Yes | Policy file path + section (e.g., `/policies/surrogate-key-strategy.md Section 3.2`) |
| `rule_ref` | string | Yes | Specific rule ID or criterion (e.g., `R1: SK must be bigint`) |
| `metadata_inputs` | list | Yes | Data points that informed the decision |
| `confidence` | number | No | Confidence score (0.0-1.0) for AI-assisted decisions |
| `actor` | enum | Yes | `system`, `operator`, `ai_assisted` |
| `timestamp` | string | Yes | ISO-8601 UTC timestamp |
| `supersedes` | string | No | `trace_id` of a previous trace this corrects |

---

## 4. Decision Types Requiring Traces

| Decision Type | Example | Minimum Policy Depth |
|---|---|---|
| `scd_strategy_selection` | Choosing SCD Type 2 for dim_customer | `/policies/surrogate-key-strategy.md` + SCD matrix rationale |
| `surrogate_key_generation` | Selecting bigint vs. hash | `/policies/surrogate-key-strategy.md` Rule R1-R4 |
| `impact_classification` | Classifying a change as High impact | `/policies/change-impact-blast-radius.md` Section 4.0 |
| `approval_decision` | Approving or denying a gate | `/policies/approval-matrix.md` Section 3/4/5 |
| `contract_validation` | Applying reject vs. quarantine behaviour | `/policies/data-contracts-and-drift.md` Section 5.0.2 |
| `drift_classification` | Classifying schema drift as breaking | `/policies/data-contracts-and-drift.md` Section 4 |
| `naming_override` | Applying a customer naming override | `/policies/naming-standards.md` + customer CLAUDE.md |
| `execution_mode_selection` | Selecting write-dev vs. dry-run mode | `/policies/secure-execution-modes.md` |
| `tier_assignment` | Assigning request to Tier 2 | `/policies/clarification-and-assumptions.md` + request schema |
| `pattern_selection` | Choosing a notebook template | `/policies/pattern-library-retrieval.md` |
| `grain_definition` | Defining fact table grain | Dimensional modeling rationale + source profiling |
| `data_quality_threshold` | Setting null tolerance to 1% | Contract specification + business requirement |

---

## 5. Metadata Inputs

The `metadata_inputs` field must contain specific, verifiable references — not vague descriptions:

### 5.1 Acceptable Metadata Inputs

| Input Type | Format | Example |
|---|---|---|
| Profiling statistic | `profile:{entity}.{column}.{metric}={value}` | `profile:bronze_customers.segment.distinct_count=5` |
| Contract value | `contract:{contract_id}.{field}={value}` | `contract:dc_erp_silver_customers.null_rate_threshold=0.01` |
| Source catalog entry | `src:{source_system}.{table}.{attribute}={value}` | `src:erp.dbo.customers.row_count=48500` |
| Environment state | `env:{workspace}.{item}.{attribute}={value}` | `env:ws_demo_dev.lh_demo_gold.exists=true` |
| Policy rule | `policy:{file}:{rule_id}` | `policy:surrogate-key-strategy.md:R1` |
| Prior decision | `decision:{trace_id}` | `decision:DT-customers-20260325-001` |

### 5.2 Unacceptable Metadata Inputs

- "Based on best practices" (no specific citation)
- "Standard approach" (no policy reference)
- "Per discussion with stakeholder" (no structured record)
- Empty or null metadata_inputs list

---

## 6. Integration Points

| Policy | Integration |
|---|---|
| `/policies/ai-decision-policy.md` | AI decision records must include policy traceability fields |
| `/policies/control-metadata-lakehouse.md` | Decision traces stored in `ai_` domain (Domain 11) |
| `/policies/quality-gates.md` | G5 validates trace completeness |
| `/policies/approval-matrix.md` | Approval decisions must include traces |
| `/schemas/decision-trace.schema.yaml` | Schema contract for trace records |
| `/schemas/ai-decision-record.schema.yaml` | Extended with `policy_ref`, `rule_ref`, `metadata_inputs` |

---

## 7. Revision History

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-03-25 | Initial release |
