# AI Decision Package

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Request ID   | e.g., REQ-2026-0042                |
| Generated At | ISO-8601 timestamp of package creation |
| Decision ID  | Unique identifier for this decision point, e.g., DEC-2026-0042-003 |
| Status       | Open / Decided / Deferred           |

---

## Decision Context

Identify exactly where in the execution lifecycle this decision arose and what capability was active when escalation triggered.

| Field       | Value                                                                 |
|-------------|-----------------------------------------------------------------------|
| Request ID  | The parent request that triggered this decision, e.g., REQ-2026-0042 |
| Current State | The state of the request when escalation occurred, e.g., `executing` |
| Active Step | The specific workflow step that raised the decision, e.g., "Step 4: Apply SCD2 merge to dim_customer" |
| Capability  | The skill or workflow module that was executing, e.g., `notebook-builder` |
| Trigger     | Why the decision was escalated rather than handled autonomously, e.g., "Schema-breaking change detected — column type modification on a consumed column" |

---

## Question

State the decision question in a single, unambiguous sentence. The operator should immediately understand what they need to decide.

Example: "Should the `customer_status` column in `lh_contoso_silver.dim_customer` be changed from `STRING` to `INT` to align with the new ERP source schema, given that three downstream semantic models reference this column as a string slicer?"

---

## Options Considered

Present each viable option with a structured pros/cons analysis. Include at minimum two options; three is preferred (including a "do nothing" option when applicable).

| Option | Description | Pros | Cons |
|--------|-------------|------|------|
| A — Apply type change with downstream migration | Change the column to INT and update all three semantic models to cast back to string for display. | Aligns with source system; eliminates ongoing type-casting in silver layer. | Requires coordinated release across 4 artifacts; risk of report breakage during transition window. |
| B — Keep STRING, cast at bronze | Retain STRING in silver and gold; cast the new INT source value to STRING in the bronze-to-silver notebook. | Zero downstream impact; single-artifact change. | Introduces a permanent type mismatch with source; loses numeric comparability. |
| C — Do nothing (defer) | Leave current pipeline running with the old source schema mapping; accept that new records may fail ingestion. | No development effort required now. | Pipeline will fail on next source refresh; data freshness SLA will be breached. |

---

## Available Evidence

List every piece of evidence the AI agent gathered to inform this decision. Each item must cite its source so the operator can verify independently.

| # | Evidence Item | Source | Relevance |
|---|---------------|--------|-----------|
| 1 | Column `customer_status` is referenced in 3 semantic model measures | Environment scout snapshot of `sm_contoso_sales`, `sm_contoso_ops`, `sm_contoso_finance` | Quantifies blast radius of a type change |
| 2 | Source system changelog confirms column type changed from VARCHAR(20) to INT in ERP release 4.7 | Customer-provided release notes, dated 2026-03-20 | Confirms the source-side change is permanent and intentional |
| 3 | Historical pipeline logs show zero failures on this column for the past 90 days | Control Metadata Lakehouse, `pipeline_execution` domain | Establishes that the current mapping has been stable until this source change |

---

## Recommended Path

State the AI agent's recommendation and provide clear reasoning that links back to the evidence and the options analysis.

**Recommendation**: Option B — Keep STRING, cast at bronze.

**Reasoning**: The blast radius analysis (Evidence #1) shows three downstream semantic models would require coordinated updates under Option A. The source change is confirmed permanent (Evidence #2), so Option C is not viable. Option B contains the change to a single bronze-to-silver notebook, preserving all downstream contracts. The type-casting overhead is negligible for the current data volume. This recommendation follows the principle that the most restrictive change boundary should be preferred when multiple options exist at comparable quality levels.

---

## Risk Assessment

Describe what could go wrong with the recommended path, including second-order effects.

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| String-cast values lose leading zeros if source INT values are IDs | Medium | Medium — report filters may not match historical values | Validate sample of new INT values against historical STRING values before deploying |
| Future source changes may introduce additional type mismatches, compounding bronze casting logic | Low | Low — each casting rule is isolated and testable | Document the casting rule in the data contract for this entity; flag for review during next schema drift check |

---

## Confidence Level

Provide a numeric confidence score and the corresponding band. The score reflects how certain the AI agent is that the recommended path is correct given available evidence.

| Field            | Value |
|------------------|-------|
| Confidence Score | 0.82 (on a 0.00–1.00 scale) |
| Confidence Band  | High (0.75–0.89) |
| Band Definitions | Low: 0.00–0.49, Medium: 0.50–0.74, High: 0.75–0.89, Very High: 0.90–1.00 |
| Score Justification | Evidence is direct and verifiable (source changelog, environment scan). Minor uncertainty remains around leading-zero risk, which requires sample validation before full confidence. |

---

## Grounding Citations

Link every factual claim in this package to its evidence source. The operator must be able to trace any assertion back to a verifiable artifact.

| Claim | Evidence Reference | Verification Method |
|-------|--------------------|---------------------|
| Three semantic models reference `customer_status` | Evidence #1 — Environment scout snapshot | Re-run environment scout against the target workspace |
| Source column type changed in ERP release 4.7 | Evidence #2 — Customer release notes | Request customer IT to confirm via source system metadata query |
| Zero historical failures on this column | Evidence #3 — Pipeline execution logs | Query `pipeline_execution` domain in Control Metadata Lakehouse for the past 90 days |
