# Post-Incident Review

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the review facilitator |
| Date         | Date of review session (YYYY-MM-DD) |
| Status       | Draft / In Review / Final           |

---

## Review Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Incident ID    | Reference to the incident being reviewed, e.g., `IR-2026-012` |
| Incident Title | Short description from the incident report, e.g., "Silver pipeline failure — orders table schema mismatch" |
| Review Date    | Date the review session was held (YYYY-MM-DD), e.g., 2026-03-22 |
| Facilitator    | Person who led the review session, e.g., "A. Chen, Senior Engineer" |
| Participants   | Names and roles of all attendees, e.g., "K. Lee (Data Engineer), A. Chen (Senior Engineer), P. Garcia (Business Owner), M. Nguyen (Operations)" |
| Review Duration | Length of the review session, e.g., "45 minutes" |

---

## Incident Summary

Provide a one-paragraph recap of the incident covering what happened, when, the impact, and the resolution. This should be understandable by someone who has not read the full incident report.

Example: "On 2026-03-20 at 03:00 UTC, the daily sales pipeline `pl_sales_ingest_orders` failed because the source system (SAP ECC) had been upgraded overnight, renaming the `customer_status` column to `customer_status_v2`. The silver notebook referenced the old column name and threw an AnalysisException. The failure caused a 28-hour data freshness breach affecting the sales analytics team's morning standup report. The incident was detected by automated alerting within 15 minutes, diagnosed within 45 minutes, and resolved within 2 hours 45 minutes by updating the notebook to use explicit column selection and re-running the pipeline."

---

## Timeline Review

Review the key timeline events from the incident report and add retrospective commentary on what worked, what was slow, and what could be improved.

| Timestamp (UTC) | Event | Commentary |
|-----------------|-------|------------|
| 2026-03-20T03:00:00Z | Pipeline triggered by schedule | Normal operation; no issue. |
| 2026-03-20T03:12:00Z | Notebook failure | Failure mode was clear (AnalysisException with specific column name). Error messages were actionable. |
| 2026-03-20T03:15:00Z | Alert fired (3 minutes after failure) | Detection was fast. Alerting configuration is working well. |
| 2026-03-20T03:30:00Z | On-call engineer acknowledged (15 minutes after alert) | Acceptable response time for a Sev 2 incident (SLA is 4 hours). Could be faster if on-call had mobile alerts instead of Teams-only. |
| 2026-03-20T04:00:00Z | Root cause identified (30 minutes into investigation) | Investigation was efficient because error message directly pointed to the issue. Less clear incidents may take longer. |
| 2026-03-20T05:45:00Z | Resolution complete | Total time to resolution (2h45m) was within acceptable bounds. The 30-minute gap between hotfix and prod deployment was due to waiting for emergency approval — this could be streamlined. |

---

## Root Cause

Provide the detailed root cause analysis. Reference or expand upon the analysis from the incident report.

**Primary Root Cause:** The absence of a source-side data contract and change notification protocol between the customer's IT operations team and the data engineering team. The source system upgrade was legitimate, but the data team was not notified in advance.

**Technical Root Cause:** The silver notebook used `SELECT *` semantics (reading all columns from the source DataFrame and referencing them by name), which made it fragile to any schema change — additions, removals, or renames.

**Process Root Cause:** The customer onboarding workflow established consumer-side data contracts (within the Fabric solution) but did not establish source-side contracts (between customer IT and the data team). The onboarding checklist did not include a step for setting up change notification protocols with the customer's IT team.

---

## Contributing Factors

List factors that contributed to the incident occurring or to its severity, even if they were not the root cause.

| # | Factor | Contribution |
|---|--------|-------------|
| 1 | No schema drift detection at bronze-to-silver boundary | The schema change could have been detected and handled gracefully instead of causing a hard failure |
| 2 | Source system upgrade performed outside agreed maintenance window | The upgrade happened on a Wednesday night instead of the agreed Sunday maintenance window, reducing preparation time |
| 3 | No pre-deployment notification channel between customer IT and data team | Even if a source-side contract existed, there was no established channel (email distribution list, Teams channel) for communicating upcoming changes |

---

## What Went Well

Acknowledge aspects of the incident response that worked effectively. Reinforcing positive behaviors is as important as identifying improvements.

| # | Positive Aspect |
|---|----------------|
| 1 | Automated alerting detected the failure within 3 minutes and notified the correct channel |
| 2 | Error messages in the Spark logs were specific and actionable — the engineer could identify the root cause without extensive debugging |
| 3 | Emergency change approval process worked smoothly — verbal approval followed by retroactive formal logging was efficient without bypassing governance |
| 4 | Data was fully recovered with no loss — the bronze layer retained all source data, enabling a clean re-processing |

---

## What Could Be Improved

Identify specific areas where the response, prevention, or detection could be enhanced.

| # | Improvement Area | Current State | Desired State |
|---|-----------------|---------------|---------------|
| 1 | Schema drift detection | No pre-execution schema validation at the bronze-to-silver boundary | Automated schema comparison against the data contract before notebook execution begins |
| 2 | Source-side data contracts | Not established for any customer engagement | Every customer engagement has a source-side contract that includes a change notification clause |
| 3 | On-call alerting | Alerts delivered only to Teams channel | On-call engineer receives mobile push notification for Sev 1 and Sev 2 alerts |
| 4 | Notebook resilience | Notebooks use implicit column references (`SELECT *` with downstream name references) | Notebooks use explicit column selection from the data contract schema |

---

## Action Items

Concrete, assignable actions that result from this review. Each action must have an owner and a target date.

| # | Action | Owner | Due Date | Status |
|---|--------|-------|----------|--------|
| 1 | Establish source-side data contract with Contoso IT for all ERP source entities | K. Lee | 2026-04-05 | In progress (REQ-2026-0045) |
| 2 | Add schema drift detection to all bronze-to-silver notebooks across all engagements | K. Lee | 2026-04-15 | Planned (REQ-2026-0046) |
| 3 | Update customer onboarding workflow to include source-side contract establishment as a required step | A. Chen | 2026-04-01 | Planned |
| 4 | Migrate all silver notebooks from `SELECT *` to explicit column selection | K. Lee | 2026-04-30 | Planned |
| 5 | Configure mobile push notifications for on-call engineers on Sev 1 and Sev 2 alerts | M. Nguyen | 2026-04-10 | Planned |

---

## Process Changes Recommended

Describe any changes to standing processes, policies, or templates that should be made based on the lessons from this incident.

| # | Process/Policy | Recommended Change | Rationale |
|---|---------------|-------------------|-----------|
| 1 | `workflows/customer-onboarding.md` | Add step: "Establish source-side data contracts and change notification protocol with customer IT" | Prevents recurrence of unnotified source schema changes |
| 2 | `templates/notebooks/nb_silver_transform.py` | Update template to use explicit column selection from a contract schema parameter instead of `SELECT *` | Makes all new silver notebooks resilient to additive schema changes by default |
| 3 | `policies/change-management.md` | Add section on source-side change notification requirements | Codifies the expectation that customers communicate upstream changes |

---

## Learning Records Generated

List any learning records created as a result of this incident and its review.

| Learning Record ID | Type | Summary | Promotion Status |
|-------------------|------|---------|-----------------|
| LR-2026-042 | Near Miss → Defect | SCD2 merge and general silver notebooks are fragile to source schema changes when using implicit column references | Promoted — template update applied |
| LR-2026-043 | Pattern Candidate | Schema drift detection pattern using environment-scout snapshots compared against data contracts | Submitted — under review for pattern library |
| LR-2026-044 | Calibration | Customer onboarding workflow missing source-side contract establishment | Promoted — onboarding workflow update planned |
