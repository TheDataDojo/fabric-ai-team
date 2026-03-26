# Request Summary

## Request Information

| Field       | Value                                           |
|-------------|-------------------------------------------------|
| Request ID  | Unique identifier (e.g., REQ-2025-042)          |
| Customer    | Customer or project name                        |
| Project     | Project or workstream this request belongs to   |
| Type        | Request type (e.g., Bug Fix, Enhancement, New Report, Data Fix) |
| Tier        | Service tier (e.g., Tier 1 - Standard Support)  |
| Priority    | Low / Medium / High / Critical                  |
| Requested By| Name and role of the person who raised the request |
| Date Opened | YYYY-MM-DD                                      |
| Date Closed | YYYY-MM-DD                                      |
| Assigned To | Name of the person who fulfilled the request    |

---

## Description

Describe what was requested in 2-3 sentences. State the business need or problem that triggered this request, written clearly enough that someone unfamiliar with the project can understand the intent.

Example: "The Finance team reported that the Monthly Revenue report was showing duplicate rows for intercompany transactions. This was causing revenue to be overstated by approximately 12% in the EMEA region view."

---

## What Was Done

Describe the changes made to resolve this request. Include which artifacts were created or modified, the approach taken, and any design decisions made. Be specific enough that another engineer could understand what changed without reviewing the code.

Example: "Added a deduplication step in the Silver-layer notebook (`nb_silver_transactions`) that filters out intercompany transaction pairs using the `ic_flag` column. Updated the Gold-layer merge logic to propagate the filtered dataset. No changes were needed to the semantic model or reports."

Include:
- **Artifacts Modified**: List each pipeline, notebook, semantic model, or report that was changed.
- **Approach**: Briefly describe the technical approach (e.g., "Added a WHERE clause", "Created a new calculated column", "Modified the incremental refresh window").
- **Configuration Changes**: Note any parameter, schedule, or permission changes made.

---

## Testing Performed

Describe the validation steps taken to confirm the fix or enhancement works correctly, and state the results.

- **Unit Testing**: Describe any isolated tests run on the modified component (e.g., "Ran the Silver notebook with a sample of 1,000 rows containing known duplicates; output contained zero duplicate intercompany pairs").
- **Integration Testing**: Describe end-to-end pipeline run results (e.g., "Triggered full pipeline run; all stages completed successfully in 22 minutes").
- **Data Validation**: Describe reconciliation checks performed (e.g., "Compared report totals against source ERP extract; values match within 0.01% rounding tolerance").
- **User Validation**: Note whether the requester reviewed and confirmed the fix (e.g., "Finance team confirmed EMEA revenue figures now match their manual calculation").

---

## Artifacts

List all artifacts that were created or modified as part of this request.

| Artifact Name | Type | Location (Workspace / Path) | Version | Change Description |
|--------------|------|----------------------------|---------|-------------------|
| e.g., nb_silver_transactions | Notebook | Prod / SalesAnalytics | 1.3 | Added intercompany deduplication logic |
| e.g., pl_daily_sales | Pipeline | Prod / SalesAnalytics | 1.2 | No change (re-validated only) |

---

## Notes

Record any additional context that may be useful for the customer or for future reference. This might include:

- **Root Cause**: If this was a bug fix, explain what caused the original issue (e.g., "The source system began sending intercompany transactions in a new format as of 2025-02-01, which bypassed the existing filter").
- **Scope Limitations**: Note anything that was considered but deferred (e.g., "A broader deduplication review across all transaction types is recommended but was outside the scope of this request").
- **Follow-Up Actions**: List any actions the customer should take (e.g., "Monitor the EMEA revenue figures for the next 3 business days to confirm consistency").
- **Related Requests**: Reference any related request IDs (e.g., "See also REQ-2025-038 which addressed a similar issue in the APAC region").
