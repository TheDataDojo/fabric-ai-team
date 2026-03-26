# Data Domain Stewardship Register

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the document author    |
| Date         | Date of last revision (YYYY-MM-DD) |
| Status       | Draft / In Review / Approved        |

---

## Register Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Project        | Project or engagement name, e.g., "Contoso Sales Analytics" |
| Customer       | Customer name, e.g., "Contoso" |
| Effective Date | Date stewardship assignments become active (YYYY-MM-DD) |
| Review Cadence | How often assignments are reviewed, e.g., "Quarterly" |
| Next Review Date | Next scheduled review date (YYYY-MM-DD) |

---

## Stewardship Assignments

Each data domain in the solution must have an assigned steward who is accountable for the accuracy, completeness, and governance of the data within that domain. Stewards are business-side roles — they own the data definition and quality expectations, not the technical implementation.

| # | Data Domain | Steward Name | Steward Role | Steward Contact | Assigned Date | Review Date | Scope Description |
|---|-------------|-------------|-------------|-----------------|---------------|-------------|-------------------|
| 1 | Sales — Orders | K. Patel | Data Steward, Sales Operations | k.patel@contoso.com | 2026-01-15 | 2026-04-15 | All order-related entities across bronze, silver, and gold layers, including `orders`, `order_lines`, `fact_sales`. Responsible for validating business rules BR-001 through BR-004, approving data contracts for order entities, and reviewing DQ rule thresholds. |
| 2 | Sales — Customers | T. Williams | Sales Director | t.williams@contoso.com | 2026-01-15 | 2026-04-15 | All customer-related entities including `dim_customer` and customer classification logic. Responsible for approving customer tier definitions (BR-002), validating business glossary terms for customer domain, and reviewing PII handling controls. |
| 3 | Finance — Revenue | P. Garcia | Finance Manager | p.garcia@contoso.com | 2026-01-15 | 2026-04-15 | Revenue-related measures and aggregations, including `fact_sales_quarterly`, fiscal period logic, and currency conversion rules. Responsible for approving revenue calculation business rules and validating reconciliation against source GL. |
| 4 | Reference Data — Time | S. Chen | CFO | s.chen@contoso.com | 2026-01-15 | 2026-04-15 | Time dimension (`dim_date`) including fiscal calendar definitions. Responsible for approving fiscal year structure and any changes to period boundaries. |
| 5 | Operational Metadata | A. Chen | Senior Engineer, Data Team | a.chen@team.com | 2026-01-15 | 2026-04-15 | Control Metadata Lakehouse domain tables. Responsible for ensuring operational metadata is complete, accurate, and retained per policy. This is a technical stewardship role, not a business stewardship role. |

---

## Responsibilities

Stewards are expected to fulfill the following responsibilities for their assigned domain:

| # | Responsibility | Description | Frequency |
|---|---------------|-------------|-----------|
| 1 | Business Rule Validation | Review and approve all business rules (BR-xxx) that govern data within the steward's domain. Confirm that rule logic, thresholds, and priority settings are correct. | On creation and at each quarterly review |
| 2 | Data Contract Signoff | Review and sign off on data contracts for entities in the steward's domain. Confirm that schema definitions, volume expectations, and quality expectations are accurate. | On creation and on any contract revision |
| 3 | Glossary Term Ownership | Ensure that business glossary terms within the domain are defined, current, and approved. Propose new terms when business language evolves. | At each quarterly review |
| 4 | Data Quality Threshold Review | Review DQ rule thresholds for entities in the domain. Confirm that pass/fail thresholds are appropriate for the business context. | At each quarterly review or after incidents |
| 5 | Classification Review | Confirm that the data classification tier for entities in the domain is correct. Escalate if sensitivity changes (e.g., new PII column added). | At each quarterly review |
| 6 | Incident Response Participation | Participate in post-incident reviews when incidents affect data within the steward's domain. Validate that remediation actions address the business impact. | As needed, per incident |
| 7 | Change Approval | Review and approve or reject changes that affect the schema, business rules, or quality expectations for entities in the steward's domain. | As needed, per change request |

---

## Escalation Path

Define who to contact when stewardship disputes arise, when a steward is unavailable, or when cross-domain issues require resolution.

| Situation | Escalation Contact | Contact Method | Expected Response Time |
|-----------|-------------------|----------------|----------------------|
| Steward is unavailable (vacation, leave) | The steward's designated backup, identified below, or the steward's direct manager | Email + Teams message | Within 1 business day |
| Disagreement between stewards on domain boundaries | Engagement lead (A. Chen) facilitates a resolution meeting between the affected stewards | Meeting — scheduled within 3 business days | Resolution within 1 week |
| Business rule conflict across domains | Customer project sponsor | Email + escalation meeting | Within 3 business days |
| PII or security classification dispute | Customer's Data Protection Officer (DPO) or equivalent | Formal email via compliance channel | Within 5 business days |
| Steward role vacancy (resignation, role change) | Customer project sponsor to assign a replacement | Formal communication | Replacement assigned within 2 weeks |

**Designated Backups:**

| Steward | Backup Contact | Backup Name |
|---------|---------------|-------------|
| K. Patel (Sales — Orders) | k.backup@contoso.com | L. Rivera, Sales Operations Analyst |
| T. Williams (Sales — Customers) | t.backup@contoso.com | R. Kumar, Regional Sales Manager |
| P. Garcia (Finance — Revenue) | p.backup@contoso.com | J. Martinez, Senior Accountant |
| S. Chen (Reference Data — Time) | s.backup@contoso.com | P. Garcia, Finance Manager (dual backup) |
| A. Chen (Operational Metadata) | k.lee@team.com | K. Lee, Data Engineer |
