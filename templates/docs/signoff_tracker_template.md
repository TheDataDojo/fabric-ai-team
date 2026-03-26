# Customer Signoff Tracker

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the document author    |
| Date         | Date of last revision (YYYY-MM-DD) |
| Status       | Active / Complete / Archived        |

---

## Tracker Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Project        | Project or engagement name, e.g., "Contoso Sales Analytics" |
| Customer       | Customer name, e.g., "Contoso" |
| Engagement Lead | Lead engineer or consultant managing the engagement |
| Customer Sponsor | Customer-side project owner or sponsor |
| Tracker Created | Date the tracker was initiated (YYYY-MM-DD) |

---

## Signoff Register

Each row represents a discrete artifact or deliverable that requires customer review and approval. Track the full lifecycle from presentation to final signoff.

| # | Artifact Name | Artifact Type | Version | Presented Date | Reviewer | Review Status | Conditions | Signoff Date | Notes |
|---|---------------|---------------|---------|---------------|----------|---------------|------------|-------------|-------|
| 1 | Solution Design Document — Sales Analytics | SDD | 2.0 | 2026-02-15 | J. Martinez (Business Owner) | Approved | None | 2026-02-18 | Approved after incorporating feedback on fiscal quarter logic |
| 2 | Source-to-Target Mapping — Orders | Mapping Workbook | 1.1 | 2026-02-20 | K. Patel (Data Steward) | Approved with Conditions | "Confirm leading-zero removal is safe for all VBELN ranges" | 2026-02-25 | Condition resolved via CLR-2026-0042-001; customer confirmed safe |
| 3 | Data Quality Rules — Sales Domain | DQ Rule Workbook | 1.0 | 2026-03-01 | P. Garcia (Finance Manager) | Approved | None | 2026-03-03 | All 8 rules validated against business expectations |
| 4 | Semantic Model — Sales | Semantic Model Spec | 1.0 | 2026-03-10 | T. Williams (Sales Director) | Pending | N/A | N/A | Presented in review session; awaiting written confirmation |
| 5 | Business Glossary — Sales Domain | Business Glossary | 1.0 | 2026-03-12 | T. Williams (Sales Director) | Rejected | N/A | N/A | Requested changes to "Active Customer" definition — must include demo accounts |
| 6 | Data Contract — silver.orders | Data Contract | 2.0 | 2026-03-15 | K. Patel (Data Steward) | Approved | "Volume expectations to be updated after first production month" | 2026-03-17 | Volume numbers are estimates; will be revised with actuals |

**Review Status Definitions:**
- **Pending**: Artifact has been presented to the reviewer but no decision has been communicated yet.
- **Approved**: Reviewer has accepted the artifact as-is. No further action required.
- **Approved with Conditions**: Reviewer has accepted the artifact subject to stated conditions being met. Conditions must be resolved and documented before the artifact is considered fully approved.
- **Rejected**: Reviewer has declined the artifact. Rework is required; the specific feedback should be captured in the Notes column and a revised version must be re-presented.

---

## Summary

Aggregate the signoff register to provide a quick status overview for the engagement.

| Metric | Value |
|--------|-------|
| Total Artifacts Requiring Signoff | Total count of items in the register, e.g., 6 |
| Approved (unconditional) | Count of items with status "Approved", e.g., 2 |
| Approved with Conditions | Count of items with status "Approved with Conditions", e.g., 2 |
| Conditions Resolved | Count of conditional approvals where all conditions have been met, e.g., 1 of 2 |
| Pending | Count of items awaiting reviewer response, e.g., 1 |
| Rejected (requires rework) | Count of items rejected, e.g., 1 |
| Overall Completion Rate | Percentage of fully approved items (including resolved conditional approvals) out of total, e.g., 50% (3 of 6) |
| Blocking Items | List any artifacts whose pending/rejected status blocks downstream work, e.g., "Semantic Model signoff blocks G5 delivery gate" |
