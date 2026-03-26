# Business Glossary

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the document author    |
| Date         | Date of last revision (YYYY-MM-DD) |
| Status       | Draft / In Review / Approved        |

---

## Glossary Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Project        | Project or engagement name, e.g., "Contoso Sales Analytics" |
| Customer       | Customer name |
| Domain         | Primary business domain, e.g., "Sales" or "Cross-domain" for enterprise glossaries |
| Version        | Glossary version; increment when terms are added, modified, or retired |
| Prepared By    | Author name |
| Domain Steward | Business owner responsible for term accuracy and currency |

---

## Term Register

Each term represents a business concept that has a specific, agreed-upon meaning within the customer's organization. Terms are linked to their data representations to enable traceability from business language to physical data assets.

| Term | Definition | Synonyms | Related Terms | Data Entity | Data Column | Owner | Approved |
|------|-----------|----------|---------------|-------------|-------------|-------|----------|
| Net Revenue | The total revenue from product sales after deducting returns, allowances, and trade discounts, but before deducting operating expenses, interest, and taxes. Calculated at the invoice line level. | Net Sales, Net Turnover | Gross Revenue, Returns, Discount | `gold.fact_sales` | `net_revenue` | Finance Manager — P. Garcia | Yes |
| Gross Revenue | The total revenue from product sales before any deductions. Includes all invoiced amounts regardless of subsequent returns or discounts. | Gross Sales, Top-Line Revenue | Net Revenue, Returns | `gold.fact_sales` | `gross_revenue` | Finance Manager — P. Garcia | Yes |
| Active Customer | A customer who has placed at least one order within the trailing 12 months from the reporting date. Customers who have only returned products without new orders are not considered active. | Current Customer | Churned Customer, Customer Lifetime | `gold.dim_customer` | `is_active` | Sales Director — T. Williams | Yes |
| Churned Customer | A customer who was previously active but has not placed any order in the trailing 12 months. Churn is evaluated monthly on the first business day. | Lapsed Customer, Inactive Customer | Active Customer, Reactivated Customer | `gold.dim_customer` | `is_churned` | Sales Director — T. Williams | Yes |
| Order Date | The date on which a sales order was created in the source system. This is the date used for revenue recognition and period allocation. It is not the ship date or delivery date. | Creation Date, Booking Date | Ship Date, Delivery Date, Invoice Date | `silver.orders`, `gold.fact_sales` | `order_date` | Operations Manager — D. Brown | Yes |
| Fiscal Quarter | A three-month period within the fiscal year. Contoso's fiscal year begins April 1, so Q1 = Apr–Jun, Q2 = Jul–Sep, Q3 = Oct–Dec, Q4 = Jan–Mar. This differs from the calendar quarter. | FQ, Financial Quarter | Fiscal Year, Calendar Quarter | `gold.dim_date` | `fiscal_quarter` | CFO — S. Chen | Yes |
| Premium Customer | A customer classification tier assigned to customers with trailing-12-month net revenue of $100,000 or more. Classification is recalculated monthly. See BR-002 for the full derivation logic. | Tier 1 Customer, Key Account | Standard Customer, Basic Customer | `gold.dim_customer` | `customer_tier` | Sales Director — T. Williams | Yes |

---

## Domain Taxonomy

Organize terms into a hierarchical domain structure to show how concepts relate within the business context. This taxonomy helps users navigate the glossary by business area.

**Sales Domain**
- Revenue
  - Gross Revenue
  - Net Revenue
  - Returns (deduction from gross to net)
  - Discounts (deduction from gross to net)
- Orders
  - Order Date
  - Order Status
  - Late Delivery (derived flag)

**Customer Domain**
- Customer Identity
  - Customer ID
  - Customer Name
- Customer Classification
  - Premium Customer
  - Standard Customer
  - Basic Customer
- Customer Lifecycle
  - Active Customer
  - Churned Customer
  - Reactivated Customer

**Time Domain**
- Calendar
  - Calendar Year
  - Calendar Quarter
  - Calendar Month
- Fiscal
  - Fiscal Year
  - Fiscal Quarter
  - Fiscal Period

---

## Cross-Reference to Data Dictionary

Map glossary terms to their physical data dictionary entries to maintain traceability between business language and technical implementation.

| Term | Data Dictionary Reference | Entity | Column | Data Type | Notes |
|------|--------------------------|--------|--------|-----------|-------|
| Net Revenue | See Control Metadata Data Dictionary, Domain 4 — Data Quality Rules for validation rules on this column | `gold.fact_sales` | `net_revenue` | DECIMAL(15,2) | Validated by DQ-contoso-fact_sales-001 |
| Active Customer | See Data Contract DC-contoso-dim_customer-v2, quality expectations section | `gold.dim_customer` | `is_active` | BOOLEAN | Derived monthly per business rule BR-002 |
| Fiscal Quarter | See SDD Appendix B for fiscal calendar mapping logic | `gold.dim_date` | `fiscal_quarter` | STRING | Values: Q1, Q2, Q3, Q4 per fiscal year starting April 1 |
