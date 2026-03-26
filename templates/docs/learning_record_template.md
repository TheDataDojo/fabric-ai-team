# Learning Record

> Captures a discrete lesson learned during request execution, incident response, or quality gate failure. Learning records feed into the knowledge management system and may be promoted to pattern updates, template revisions, or policy changes.

---

## Document Control

| Field | Value |
|---|---|
| Learning Record ID | Unique identifier following the pattern `LR-YYYY-NNN`, e.g., `LR-2026-042` |
| Request ID | The request or incident that generated this learning, e.g., `REQ-2026-0042` or `INC-2026-0018` |
| Type | Classification of the learning: Near Miss, Defect, Pattern Candidate, Calibration, Efficiency Gain, Anti-Pattern |
| Captured At | ISO 8601 timestamp when the learning was recorded |
| Captured By | Name or identifier of the person or agent that captured the learning |
| Status | Draft / Reviewed / Promoted / Archived |

**Learning Type Definitions:**
- **Near Miss**: Something almost went wrong but was caught before causing impact. Indicates a gap in prevention controls.
- **Defect**: Something did go wrong. A bug, logic error, or process failure that caused measurable impact.
- **Pattern Candidate**: A successful approach that could be generalized and reused across engagements.
- **Calibration**: An assumption, threshold, or heuristic that proved incorrect and needs adjustment.
- **Efficiency Gain**: A technique or shortcut that reduced delivery time or effort without sacrificing quality.
- **Anti-Pattern**: An approach that seemed reasonable but produced poor results and should be avoided.

---

## Description

Provide a clear, concise description of what was learned. Write it so that someone unfamiliar with the specific request or incident can understand the lesson without reading the full request history.

Example: "Silver-layer notebooks that use `SELECT *` from bronze tables are fragile to additive source schema changes. When the source system added a new column (`customer_status_v2`), the notebook failed because downstream column references could not resolve. Explicit column selection from the data contract schema eliminates this fragility."

---

## Context

Describe the circumstances in which the learning arose. Include enough detail to understand why the situation occurred and what made it noteworthy.

| Field | Value |
|---|---|
| Customer | Customer name, e.g., "Contoso" |
| Domain | Data domain involved, e.g., "Sales" |
| Layer | Medallion layer where the issue occurred, e.g., "Silver" |
| Artifact | Specific artifact involved, e.g., "`nb_silver_sales_orders`" |
| Workflow Step | The workflow step during which the learning was captured, e.g., "Step 4 of `build-notebook` workflow" |
| State at Capture | The canonical state of the request when the learning was identified, e.g., "`executing`" or "`qa_failed`" |

---

## Root Cause

Explain why the situation occurred at its most fundamental level. Use the five-whys technique if the cause is not immediately obvious.

Example: "The root cause is that the notebook template (`templates/notebooks/nb_silver_transform.py`) uses `SELECT *` as the default pattern for reading from bronze tables. This was originally chosen for simplicity during initial development, but it creates an implicit dependency on the source schema remaining static. Since source schemas evolve independently of the data pipeline, this default pattern is inherently fragile."

---

## Evidence

List the concrete evidence that supports this learning. Each item must be traceable to a specific artifact, log entry, or observation.

| # | Evidence | Source | Relevance |
|---|---|---|---|
| 1 | Notebook `nb_silver_sales_orders` failed with AnalysisException referencing a column not in the source DataFrame | Pipeline execution log, `lh_contoso_control.pipeline_execution`, run ID 2026-03-20-001 | Proves that implicit column references cause hard failures on schema drift |
| 2 | Three other silver notebooks in the same engagement also use `SELECT *` and are vulnerable to the same failure mode | Code review of `nb_silver_sales_customers`, `nb_silver_finance_journals`, `nb_silver_finance_gl` | Demonstrates this is a systemic pattern, not an isolated case |
| 3 | The notebook template in `templates/notebooks/nb_silver_transform.py` uses `SELECT *` as the default | Template source code review | Confirms the root cause is in the template, not in customer-specific implementation |

---

## Linked Items

| Item ID | Type | Relationship |
|---|---|---|
| INC-2026-0018 | Incident | The incident that surfaced this learning |
| REQ-2026-0046 | Remediation Request | Request to fix all existing notebooks that use `SELECT *` |
| LR-2026-043 | Related Learning | Schema drift detection pattern — complementary learning from the same incident |
| BR-010 | Business Rule | Fiscal calendar rule that was also affected by the schema change |

---

## Promotion Recommendation

Based on the type and severity of this learning, recommend whether it should be promoted to a change in templates, policies, or patterns.

| Field | Value |
|---|---|
| Promote? | Yes / No / Deferred |
| Promotion Target | Where the learning should be applied: Template Update / Policy Change / Pattern Library Addition / Workflow Revision / Training Material |
| Specific Change | Describe the exact change to make, e.g., "Update `templates/notebooks/nb_silver_transform.py` to use explicit column selection from a `contract_columns` parameter instead of `SELECT *`" |
| Impact Scope | How many engagements or assets are affected by the promotion, e.g., "All future silver notebooks across all customers; 4 existing notebooks in the Contoso engagement need retrofitting" |
| Priority | High (apply before next delivery) / Medium (apply within current quarter) / Low (apply at next template revision cycle) |

---

## Promotion Status

Track the lifecycle of the promotion from recommendation through implementation.

| Date | Action | Actor | Notes |
|---|---|---|---|
| 2026-03-22 | Learning captured and promotion recommended | K. Lee | Captured during post-incident review for INC-2026-0018 |
| 2026-03-23 | Promotion approved by engagement lead | A. Chen | Approved as High priority; template update to be applied before next notebook build |
| 2026-03-25 | Template updated | K. Lee | `templates/notebooks/nb_silver_transform.py` now uses explicit column selection |
| 2026-03-28 | Existing notebooks retrofitted | K. Lee | All 4 Contoso silver notebooks updated; tested in dev; promoted to test |
