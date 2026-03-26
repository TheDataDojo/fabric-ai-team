# Operational Runbook

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the document author    |
| Date         | Date of last revision (YYYY-MM-DD) |
| Status       | Draft / In Review / Approved        |
| Customer     | Customer or project name            |

---

## System Overview

Describe the system this runbook covers, including the end-to-end data flow and the key components involved. The reader should understand the topology after reading this section.

Include:
- **Solution Name**: The name of the project or analytics solution.
- **Purpose**: What business capability this system supports (e.g., "Daily sales reporting for EMEA region").
- **Components**: List the Fabric artifacts involved (Lakehouses, Warehouses, Notebooks, Pipelines, Semantic Models, Reports) and the workspace(s) they reside in.
- **Data Flow Summary**: Describe the high-level path from source to report (e.g., "ERP extract -> Bronze Lakehouse -> Silver Notebook -> Gold Lakehouse -> Semantic Model -> Power BI Report").
- **Schedule**: State the normal operational schedule (e.g., "Pipeline runs daily at 02:00 UTC, semantic model refreshes at 04:00 UTC").

---

## Prerequisites

List everything an operator needs before they can perform the procedures in this runbook.

- **Access Requirements**: Workspace roles, Lakehouse/Warehouse permissions, and any gateway or on-premises access needed.
- **Tools**: Software or portals required (e.g., Fabric portal, Azure portal, SQL client, Power BI Desktop).
- **Credentials**: Reference where credentials are stored (e.g., Azure Key Vault name, credential scope). Never include actual secrets in this document.
- **Knowledge**: Familiarity with specific technologies or internal processes (e.g., "Operator should understand Fabric pipeline monitoring and Spark notebook debugging").

---

## Normal Operations

Describe what a normal day looks like for this system so the operator knows when things are working correctly.

- **Scheduled Runs**: List each scheduled pipeline or refresh with its trigger time, expected duration, and expected completion time.
- **Expected Behavior**: Describe what successful execution looks like in the monitoring dashboard (e.g., "All 4 pipeline activities show green, semantic model refresh completes within 15 minutes").
- **Daily Checks**: List the checks an operator should perform each business day (e.g., "Verify pipeline succeeded in Monitor Hub, check row counts in DQ audit table, confirm report data freshness badge").
- **Weekly/Monthly Tasks**: List any periodic maintenance tasks (e.g., "Review Lakehouse storage consumption on the first Monday of each month").

---

## Monitoring and Alerting

Describe the monitoring and alerting setup for this system.

- **Monitoring Dashboard**: State where the monitoring dashboard lives (URL or workspace path) and what metrics it tracks.
- **Key Metrics to Watch**: List the metrics that indicate system health (e.g., pipeline duration, row counts, error rates, semantic model refresh time).
- **Alert Configuration**: Describe each alert, its threshold, and the notification channel.

| Alert Name | Condition | Threshold | Notification Channel | Recipient |
|-----------|-----------|-----------|---------------------|-----------|
| e.g., Pipeline Failure | Pipeline status = Failed | Any failure | Email + Teams channel | ops-team@customer.com |
| e.g., Refresh Duration | Semantic model refresh time | > 30 minutes | Email | data-engineering@customer.com |
| e.g., Row Count Anomaly | Daily row count deviation | > 25% from 7-day average | Teams channel | analytics-team@customer.com |

---

## Common Issues and Resolution

Document frequently encountered issues, their root causes, and step-by-step resolution procedures.

| Symptom | Likely Cause | Resolution Steps | Escalation |
|---------|-------------|-----------------|------------|
| e.g., Pipeline fails at Bronze ingestion | Source system unavailable or credentials expired | 1. Check source system status page. 2. Verify gateway connectivity. 3. Test credentials in Key Vault. 4. Re-run pipeline manually. | If source system is down, contact source system owner per Contact Information below |
| e.g., Semantic model refresh timeout | Large data volume or Fabric capacity throttling | 1. Check capacity utilization in Admin portal. 2. Review incremental refresh configuration. 3. Consider scaling capacity temporarily. | Contact Fabric admin if capacity is consistently maxed |
| e.g., Report shows stale data | Pipeline succeeded but semantic model refresh failed or was skipped | 1. Check semantic model refresh history. 2. Trigger manual refresh. 3. Verify pipeline-to-refresh dependency is intact. | If refresh repeatedly fails, review semantic model error logs |

Add rows for each known issue encountered during development and testing.

---

## Refresh Procedures

Describe how to trigger a manual refresh at each layer when needed (e.g., after a hotfix or data correction).

- **Bronze Layer Refresh**: Describe how to re-ingest data from source (e.g., "Open pipeline X in workspace Y, set the parameter `start_date` to the target date, and trigger a manual run").
- **Silver Layer Refresh**: Describe how to re-process Bronze data (e.g., "Run notebook Z with the `reprocess_date` parameter set to the target date").
- **Gold Layer Refresh**: Describe how to rebuild curated tables (e.g., "Run the Gold pipeline; it will merge/upsert changed records from Silver").
- **Semantic Model Refresh**: Describe how to manually refresh the semantic model (e.g., "In the Fabric portal, navigate to the semantic model and click Refresh Now, or use the REST API endpoint").
- **Full Backfill**: Describe the procedure for a complete historical reload if needed, including estimated duration and any coordination required.

---

## Incident Response

Describe the process for handling incidents that cannot be resolved with the common issues table above.

- **Severity Levels**:
  - **Sev 1 (Critical)**: Production reporting is down, business decisions are blocked. Response within 1 hour.
  - **Sev 2 (High)**: Data is delayed or partially incorrect, workaround exists. Response within 4 hours.
  - **Sev 3 (Medium)**: Non-critical issue, no immediate business impact. Response within 1 business day.
- **Escalation Path**: Describe who to contact at each level (L1 operations, L2 data engineering, L3 platform/vendor support).
- **Communication Plan**: Describe how stakeholders are notified during an incident (e.g., "Post status updates to the #data-incidents Teams channel every 30 minutes during Sev 1 events").
- **Post-Incident Review**: After resolution, document root cause, timeline, and preventive measures in the incident log.

---

## Rollback Procedures

Describe how to revert changes per artifact type.

- **Pipeline Rollback**: Describe how to redeploy the previous pipeline version (e.g., "Revert to the previous commit in the Git branch and sync the workspace").
- **Notebook Rollback**: Describe how to restore a previous notebook version from Git history or Fabric version history.
- **Semantic Model Rollback**: Describe how to redeploy a previous semantic model definition (e.g., "Redeploy from the deployment pipeline's previous stage").
- **Data Rollback**: Describe how to restore data to a prior state (e.g., "Bronze data is retained for 90 days in date-partitioned folders; reprocess from the target date partition").

---

## Contact Information

| Role | Name | Email | Phone | Availability |
|------|------|-------|-------|-------------|
| e.g., Operations Lead | Contact name | ops-lead@customer.com | +1-555-0100 | Business hours (EST) |
| e.g., Data Engineer | Contact name | data-eng@customer.com | +1-555-0101 | Business hours (EST) |
| e.g., Fabric Admin | Contact name | fabric-admin@customer.com | +1-555-0102 | On-call rotation |
| e.g., Business Owner | Contact name | business-owner@customer.com | +1-555-0103 | Business hours (EST) |
