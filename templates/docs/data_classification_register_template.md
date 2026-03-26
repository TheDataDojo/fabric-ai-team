# Data Classification Register

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the assessor           |
| Date         | Date of assessment (YYYY-MM-DD)    |
| Status       | Draft / In Review / Approved        |

---

## Register Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Project        | Project or engagement name, e.g., "Contoso Sales Analytics" |
| Customer       | Customer name, e.g., "Contoso" |
| Assessed By    | Name and role of the person who performed the classification, e.g., "A. Chen, Senior Engineer" |
| Assessment Date | Date of initial assessment or last full review (YYYY-MM-DD) |
| Next Review Date | Scheduled date for the next classification review, e.g., quarterly from assessment date |
| Classification Policy Reference | Link to the governing policy: `/policies/data-classification.md` |

---

## Classification Register

Every data entity in the solution must be classified into one of four sensitivity tiers. The classification determines which handling controls are applied during storage, processing, access, and transmission.

| # | Entity Name | Layer | Classification Tier | Sensitivity Label | Steward Name | Steward Contact | Controls Applied | Review Date |
|---|-------------|-------|--------------------|--------------------|-------------|-----------------|-----------------|-------------|
| 1 | `lh_contoso_bronze.sap_vbak` | Bronze | Internal | Business data — no PII | K. Patel (Data Steward) | k.patel@contoso.com | Standard workspace RBAC; no additional encryption; audit logging enabled | 2026-06-25 |
| 2 | `lh_contoso_silver.orders` | Silver | Internal | Business data — no PII | K. Patel (Data Steward) | k.patel@contoso.com | Standard workspace RBAC; column-level access not required; audit logging enabled | 2026-06-25 |
| 3 | `lh_contoso_silver.dim_customer` | Silver | Confidential | Contains PII (customer name, email, phone) | K. Patel (Data Steward) | k.patel@contoso.com | Workspace RBAC with restricted Contributor role; PII columns masked in non-prod environments; access logged and reviewed monthly | 2026-06-25 |
| 4 | `lh_contoso_gold.fact_sales` | Gold | Internal | Aggregated financial data — no PII | P. Garcia (Finance Manager) | p.garcia@contoso.com | Standard workspace RBAC; semantic model RLS for regional filtering; audit logging enabled | 2026-06-25 |
| 5 | `lh_contoso_gold.dim_customer` | Gold | Confidential | Contains PII (customer name, classification) | K. Patel (Data Steward) | k.patel@contoso.com | Workspace RBAC with restricted Contributor role; RLS applied in semantic model; PII columns masked in non-prod | 2026-06-25 |
| 6 | `lh_contoso_control.pipeline_execution_log` | Control | Internal | Operational metadata — no customer PII | A. Chen (Senior Engineer) | a.chen@team.com | Standard workspace RBAC; retention policy: 12 months | 2026-06-25 |

**Classification Tier Definitions:**

| Tier | Definition | Handling Requirements |
|------|-----------|----------------------|
| Public | Data intended for unrestricted access. No sensitivity constraints. | No special controls beyond standard workspace security. |
| Internal | Business data not intended for external audiences but carrying no regulatory sensitivity. Unauthorized disclosure would cause minor operational inconvenience. | Standard workspace RBAC; audit logging; standard encryption at rest (Fabric default). |
| Confidential | Data containing PII, financial details, or business-sensitive information where unauthorized disclosure could cause material harm. | Restricted access roles; column-level masking in non-production environments; access reviews monthly; data retention policies enforced; incident reporting if breached. |
| Restricted | Highly sensitive data subject to regulatory requirements (GDPR, HIPAA, PCI-DSS) where unauthorized disclosure could cause severe legal or financial consequences. | All Confidential controls plus: encryption at rest and in transit with customer-managed keys; role-based access with explicit approval per user; quarterly access recertification; data loss prevention (DLP) policies applied; mandatory breach notification within 72 hours. |

---

## Classification Criteria Reference

The classification tier for each entity is determined by evaluating the data against the criteria defined in `/policies/data-classification.md`. Key questions used during assessment:

1. Does the entity contain any PII (names, emails, phone numbers, addresses, national IDs)?
2. Does the entity contain financial data subject to regulatory reporting requirements?
3. Does the entity contain health information (PHI)?
4. Could unauthorized disclosure of this data cause material financial, legal, or reputational harm to the customer?
5. Is the data subject to any specific regulatory framework (GDPR, HIPAA, PCI-DSS, SOX)?

If the answer to any of questions 1-5 is yes, the entity must be classified as Confidential or Restricted depending on the regulatory scope.

---

## Summary

| Tier | Entity Count | Percentage |
|------|-------------|-----------|
| Public | Count of entities classified as Public, e.g., 0 | 0% |
| Internal | Count of entities classified as Internal, e.g., 3 | 50% |
| Confidential | Count of entities classified as Confidential, e.g., 2 | 33% |
| Restricted | Count of entities classified as Restricted, e.g., 0 | 0% |
| Control/Operational | Count of control metadata entities, e.g., 1 | 17% |
| **Total** | Total entities assessed, e.g., 6 | 100% |

**Key Observations:**
- State the highest classification tier present in the solution and which entities hold it, e.g., "Highest tier is Confidential, held by `dim_customer` in silver and gold layers due to PII content."
- Note any entities that are candidates for reclassification, e.g., "No reclassification candidates identified in this assessment cycle."
- Note any gaps, e.g., "All entities in scope have been classified. No unclassified entities remain."
