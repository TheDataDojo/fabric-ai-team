# Incident Report

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the incident manager   |
| Date         | Date of last update (YYYY-MM-DD)   |
| Status       | Active / Resolved / Closed          |

---

## Incident Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Incident ID    | Unique incident identifier following the pattern `IR-YYYY-NNN`, e.g., `IR-2026-012` |
| Severity       | Severity level based on business impact: **Sev 1** (Critical — production reporting down, business decisions blocked, response within 1 hour), **Sev 2** (High — data delayed or partially incorrect, workaround exists, response within 4 hours), **Sev 3** (Medium — non-critical issue, no immediate business impact, response within 1 business day) |
| Title          | Concise incident description, e.g., "Silver pipeline failure — orders table schema mismatch after source system upgrade" |
| Status         | Current status: open, investigating, mitigated, resolved, closed |
| Customer       | Affected customer, e.g., "Contoso" |
| Environment    | Affected environment: dev, test, prod |
| Request ID (linked) | If a remediation request was created, link it here, e.g., `REQ-2026-0045` |

---

## Detection

Describe how the incident was discovered. Early and automated detection reduces blast radius.

| Field            | Value |
|------------------|-------|
| Detected At      | ISO-8601 timestamp when the incident was first observed, e.g., `2026-03-20T03:15:00Z` |
| Detected By      | Who or what detected the incident: person name, monitoring system, or customer report, e.g., "Automated pipeline failure alert" |
| Detection Method | How the incident was detected: automated alert, manual observation, customer-reported, quality gate failure, e.g., "Pipeline failure alert fired via Teams channel #data-ops-alerts" |
| Time to Detection | Elapsed time between incident start and detection, e.g., "15 minutes — pipeline failed at 03:00 UTC, alert fired at 03:15 UTC" |

---

## Impact Assessment

Quantify the impact of the incident on data assets, users, and business operations.

**Affected Assets:**

| Asset Name | Asset Type | Impact Description |
|-----------|-----------|-------------------|
| `nb_silver_sales_orders` | Notebook | Failed with AnalysisException due to unexpected column in source data |
| `pl_sales_ingest_orders` | Pipeline | Pipeline run failed at the silver notebook activity; downstream activities did not execute |
| `sm_contoso_sales` | Semantic Model | Refresh succeeded but data is stale (showing yesterday's data instead of today's) |

**Business Impact:**

| Dimension | Assessment |
|-----------|-----------|
| Affected Users | List user groups impacted, e.g., "Sales analytics team (12 users) unable to access current-day order data" |
| Business Process Impact | Describe the business consequence, e.g., "Morning sales standup report shows stale data; team cannot make same-day shipping decisions" |
| Data Freshness Impact | Quantify staleness, e.g., "Data is 28 hours stale instead of the contracted 4-hour SLA" |
| Financial Impact | Estimate financial impact if quantifiable, e.g., "No direct revenue impact; operational efficiency reduced for the sales team" |
| SLA Breach | State whether any SLA was breached, e.g., "Freshness SLA of 4 hours breached — actual staleness is 28 hours" |

---

## Timeline

Record every significant event from detection through resolution in chronological order. Each entry must have a timestamp, action, and actor.

| Timestamp (UTC) | Action | Actor | Notes |
|-----------------|--------|-------|-------|
| 2026-03-20T03:00:00Z | Pipeline `pl_sales_ingest_orders` triggered by schedule | Scheduler | Normal scheduled execution |
| 2026-03-20T03:12:00Z | Notebook `nb_silver_sales_orders` failed with AnalysisException | Spark runtime | Error: "Cannot resolve column 'customer_status_v2' — column not found in source DataFrame" |
| 2026-03-20T03:12:05Z | Pipeline marked as Failed | Pipeline orchestrator | Downstream activities skipped |
| 2026-03-20T03:15:00Z | Alert fired to #data-ops-alerts Teams channel | Monitoring system | "Pipeline failure: pl_sales_ingest_orders" |
| 2026-03-20T03:30:00Z | On-call engineer acknowledged the alert | K. Lee (Data Engineer) | Began investigation |
| 2026-03-20T04:00:00Z | Root cause identified: source system added new column `customer_status_v2` not in the data contract | K. Lee | Source system was upgraded overnight without notification |
| 2026-03-20T04:30:00Z | Hotfix applied: updated silver notebook to handle the new column (ignore it in the select statement) | K. Lee | Change deployed to dev; tested successfully |
| 2026-03-20T05:00:00Z | Hotfix promoted to prod | K. Lee (approved by A. Chen) | Emergency change approval obtained verbally; formal approval logged retroactively |
| 2026-03-20T05:15:00Z | Pipeline manually re-triggered | K. Lee | Full pipeline execution |
| 2026-03-20T05:45:00Z | Pipeline completed successfully; data freshness restored | Pipeline orchestrator | All downstream artifacts refreshed |
| 2026-03-20T06:00:00Z | Incident status changed to Resolved | K. Lee | Stakeholders notified via Teams |

---

## Root Cause Analysis

Provide a structured analysis of why the incident occurred. Use the five-whys technique or a fishbone diagram approach to identify the underlying cause, not just the immediate trigger.

**Five-Whys Analysis:**

| Level | Question | Answer |
|-------|----------|--------|
| Why 1 | Why did the pipeline fail? | The silver notebook threw an AnalysisException because it referenced a column (`customer_status_v2`) that did not exist in the source DataFrame schema. |
| Why 2 | Why was the column missing from the source DataFrame? | The source system (SAP ECC) was upgraded overnight and the column was renamed from `customer_status` to `customer_status_v2`. |
| Why 3 | Why was the source system upgrade not anticipated? | The customer IT team performed the upgrade without notifying the data engineering team. There is no formal change notification process between the customer's IT operations and the data team. |
| Why 4 | Why is there no change notification process? | The data contract for the source entity does not include a communication protocol for upstream schema changes. |
| Why 5 | Why was a communication protocol not included in the data contract? | The source-side data contract (between customer IT and data team) was not established during onboarding. Only consumer-side contracts (within the Fabric solution) were defined. |

**Root Cause Statement:** The root cause is the absence of a source-side data contract and change notification protocol between the customer's IT operations team and the data engineering team. The source system upgrade was a legitimate operational activity, but the data team was not in the notification chain.

---

## Remediation Actions Taken

Document every action taken to resolve the incident, including temporary fixes and permanent solutions.

| # | Action | Type | Implemented By | Implemented At | Notes |
|---|--------|------|---------------|----------------|-------|
| 1 | Updated silver notebook to use explicit column selection instead of `SELECT *`, making it resilient to additive schema changes | Permanent fix | K. Lee | 2026-03-20T04:30:00Z | Notebook now selects only contracted columns; new source columns are ignored automatically |
| 2 | Re-ran pipeline to restore data freshness | Recovery | K. Lee | 2026-03-20T05:15:00Z | Full pipeline execution; data freshness restored to within SLA |
| 3 | Added schema drift detection to the bronze-to-silver transition that logs drift events before notebook execution | Preventive | K. Lee | 2026-03-21T10:00:00Z | Uses environment-scout to snapshot source schema and compare against contract |

---

## Resolution Confirmation

| Field | Value |
|-------|-------|
| Resolved At | ISO-8601 timestamp of resolution, e.g., `2026-03-20T06:00:00Z` |
| Resolution Verified By | Name of the person who confirmed the fix, e.g., "A. Chen, Senior Engineer" |
| Verification Method | How resolution was confirmed, e.g., "Verified pipeline succeeded, row counts match, semantic model refreshed, report shows current-day data" |
| Time to Resolution | Total elapsed time from detection to resolution, e.g., "2 hours 45 minutes" |
| Data Loss | Confirm whether any data was lost, e.g., "No data loss. All source records were re-ingested successfully." |

---

## Linked Requests

| Request ID | Relationship | Description |
|------------|-------------|-------------|
| REQ-2026-0045 | Remediation request | "Establish source-side data contract with Contoso IT for ERP source entities" |
| REQ-2026-0046 | Preventive request | "Add schema drift detection to all bronze-to-silver notebooks across all customer engagements" |
