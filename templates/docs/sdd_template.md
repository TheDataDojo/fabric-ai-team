# Solution Design Document

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the document author    |
| Date         | Date of last revision (YYYY-MM-DD) |
| Status       | Draft / In Review / Approved        |
| Customer     | Customer or project name            |
| Reviewers    | Names of technical and business reviewers |

---

## Executive Summary

Summarize the business problem being solved, the solution approach chosen, and the key design decisions made. This should be readable by a non-technical stakeholder and convey the value of the solution in 3-5 sentences.

Example: "Contoso requires consolidated sales reporting across three regional ERP systems. This solution ingests daily extracts into a Fabric Lakehouse, applies medallion-layer transformations, and surfaces a star-schema semantic model for Power BI. Key decisions include SCD Type 2 for customer dimensions and incremental refresh for the 18-month fact window."

---

## Business Context

Describe the business process this solution supports. Include the following:

- **Business Process**: The operational workflow being measured or reported on (e.g., order-to-cash, patient intake).
- **Key Stakeholders**: List the business owners, analysts, and decision-makers who will consume the output.
- **Success Criteria**: Define measurable outcomes that indicate the solution is working (e.g., "Finance team can close monthly reporting within 2 business days instead of 5").
- **Scope Boundaries**: State what is explicitly included and excluded from this engagement.

---

## Source Systems

List every source system that feeds this solution. For each source, provide:

| Source Name | System Type | Connection Method | Data Format | Estimated Volume | Refresh Cadence | Owner |
|-------------|------------|-------------------|-------------|-----------------|----------------|-------|
| e.g., SAP ECC | ERP | ABAP CDS View via gateway | Parquet | ~2M rows/day | Daily 02:00 UTC | IT Operations |
| e.g., Salesforce | CRM | REST API | JSON | ~50K records/sync | Every 6 hours | Sales Ops |

For each source, note any known data quality issues, access constraints, or dependencies on upstream jobs.

---

## Data Architecture

Describe the medallion layer strategy used in this solution. For each layer, explain what processing occurs and why.

- **Bronze (Raw)**: Describe what lands here (raw ingestion, no transformations). State the file format, partitioning strategy, and retention policy. Example: "Raw Parquet files partitioned by ingestion date, retained for 90 days."
- **Silver (Cleansed)**: Describe the cleansing and conforming rules applied (deduplication, type casting, null handling, column renaming). State how data quality is enforced at this layer.
- **Gold (Curated)**: Describe the business-level aggregations, dimensional modeling, and semantic preparation performed. State which tables are exposed to the semantic model.

Include a high-level data flow diagram reference if available (e.g., "See Appendix A for the data flow diagram").

---

## Dimensional Model

Describe the dimensional model that supports reporting and analytics.

- **Grain Definition**: State the grain of each fact table (e.g., "One row per order line item per day").
- **Fact Tables**: For each fact, list the measures it contains and the granularity.
- **Dimension Tables**: For each dimension, describe its purpose, the SCD type applied (Type 1, Type 2, or none), and key attributes.
- **ER Diagram**: Reference or embed the entity-relationship diagram showing fact-to-dimension relationships.

| Table Name | Type | Grain / Purpose | SCD Type | Key Columns |
|-----------|------|----------------|----------|-------------|
| e.g., fact_sales | Fact | One row per invoice line | N/A | invoice_id, line_number |
| e.g., dim_customer | Dimension | One row per customer version | Type 2 | customer_key, customer_id |

---

## Pipeline Design

Describe how data moves through the system end to end.

- **Orchestration Tool**: State the orchestration mechanism (e.g., Fabric Data Pipeline, Azure Data Factory).
- **Dependency Chain**: Describe the order of execution and dependencies between pipeline activities (e.g., "Bronze ingestion must complete before Silver notebook triggers").
- **Error Handling**: Describe retry policies, failure notifications, and dead-letter handling.
- **Idempotency**: Explain how re-runs are handled without duplicating data (e.g., merge/upsert patterns, watermark columns).
- **Performance Targets**: State expected pipeline duration and data freshness SLAs.

---

## Security and Access

Describe the security model for the solution.

- **Data Sensitivity Classification**: Classify the data (e.g., Public, Internal, Confidential, Restricted) and note any PII/PHI columns.
- **Row-Level Security (RLS)**: Describe RLS rules applied in the semantic model, including which roles map to which filters.
- **Workspace Permissions**: List workspace roles (Admin, Member, Contributor, Viewer) and who holds each.
- **Data Access Controls**: Describe Lakehouse/Warehouse-level permissions, including any service principal access.

---

## Deployment Plan

Describe how the solution moves from development to production.

- **Environments**: List environments used (Dev, Test/UAT, Prod) and their workspace names.
- **Promotion Process**: Describe how artifacts are promoted (e.g., Fabric deployment pipelines, Git-based CI/CD).
- **Rollback Approach**: Describe how to revert to a previous version if a deployment causes issues.
- **Go-Live Checklist**: List pre-go-live validation steps (data reconciliation, user acceptance, monitoring setup).

---

## Assumptions and Decisions

- **Assumptions**: Reference the assumptions register maintained during the engagement. List the top 3-5 assumptions that most influence the design (e.g., "Source system refreshes complete by 03:00 UTC daily").
- **Decisions**: Reference the ADR log. List the key architecture decisions with their ADR numbers (e.g., "ADR-003: Use incremental refresh instead of full reload for fact_sales").

---

## Appendices

List supplementary materials attached to or referenced by this document:

- **Appendix A**: Data flow diagram
- **Appendix B**: Full ER diagram
- **Appendix C**: Source-to-target mapping spreadsheet
- **Appendix D**: Pipeline dependency diagram
