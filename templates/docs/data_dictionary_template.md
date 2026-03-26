# Data Dictionary

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the document author    |
| Date         | Date of last revision (YYYY-MM-DD) |
| Status       | Draft / In Review / Approved        |
| Customer     | Customer or project name            |

---

## Scope

Identify which tables and entities this data dictionary covers. State the medallion layer(s) documented (typically Gold/curated layer for business consumption, but include Silver if analysts access it directly).

Example: "This dictionary covers all Gold-layer tables in the `sales_analytics` Lakehouse, including 3 fact tables and 7 dimension tables that feed the Sales Performance semantic model."

State any tables or columns explicitly excluded from this dictionary and the reason (e.g., staging tables, system-generated audit columns).

---

## Table Inventory

List all tables covered by this dictionary. This provides a quick-reference before diving into column details.

| Table Name | Layer | Purpose | Estimated Row Count | Refresh Cadence | Primary Key |
|-----------|-------|---------|--------------------|-----------------| ------------|
| e.g., fact_sales | Gold | Sales transaction measures | ~12M | Daily | sales_key |
| e.g., dim_customer | Gold | Customer attributes (SCD2) | ~250K | Daily | customer_key |
| e.g., dim_date | Gold | Calendar and fiscal date attributes | ~10K | Static | date_key |

---

## Column Definitions

Document every column for each table listed above. Use one section per table or maintain a single consolidated table sorted by table name.

| table_name | column_name | data_type | nullable | description | source | transformation_rule | example_value | business_rule |
|-----------|-------------|-----------|----------|-------------|--------|--------------------|--------------|--------------:|
| fact_sales | sales_key | BIGINT | No | Surrogate key generated during load | System-generated | ROW_NUMBER() partitioned by load batch | 1048576 | Unique per row, not reused |
| fact_sales | order_date_key | INT | No | Foreign key to dim_date | source_erp.orders.order_date | CAST(FORMAT(order_date, 'yyyyMMdd') AS INT) | 20250115 | Must exist in dim_date |
| fact_sales | revenue_amount | DECIMAL(18,2) | No | Net revenue after discounts | source_erp.order_lines.net_amount | SUM of line-level amounts per order | 1249.99 | Excludes tax; negative values indicate returns |
| dim_customer | customer_key | BIGINT | No | Surrogate key for SCD2 versioning | System-generated | Monotonically increasing integer | 30042 | New key assigned on each version change |
| dim_customer | is_current | BOOLEAN | No | Indicates the active version of the customer record | System-generated | Set to TRUE on insert, FALSE when superseded | TRUE | Only one row per customer_id should be TRUE |

Add rows for every column in every table. The description should be understandable by a business analyst without referring to source system documentation.

---

## Relationships

Document the foreign key relationships between tables. For each relationship, state the join type expected in the semantic model.

| Parent Table | Parent Column | Child Table | Child Column | Relationship Type | Semantic Model Join |
|-------------|--------------|-------------|-------------|-------------------|-------------------|
| dim_date | date_key | fact_sales | order_date_key | 1:Many | Active, single-direction |
| dim_customer | customer_key | fact_sales | customer_key | 1:Many | Active, single-direction |

Note any role-playing dimensions (e.g., dim_date used for both order_date and ship_date) and how they are handled.

---

## Business Rules

Document derived columns, calculated measures, and business logic applied during transformation.

| Rule ID | Rule Name | Applies To | Logic | Rationale |
|---------|-----------|-----------|-------|-----------|
| e.g., BR-001 | Revenue Classification | fact_sales.revenue_tier | CASE WHEN revenue_amount >= 10000 THEN 'Enterprise' WHEN >= 1000 THEN 'Mid-Market' ELSE 'SMB' END | Aligns with sales team segmentation thresholds |
| e.g., BR-002 | Active Customer Flag | dim_customer.is_active | TRUE if any order in the last 12 months | Definition agreed with Sales VP on 2025-01-10 |

Include the stakeholder who approved each business rule and the date of agreement where available.

---

## Data Quality Rules

Document validation rules applied per column or per table to ensure data integrity.

| Rule ID | Table | Column | Rule Type | Rule Description | Failure Action |
|---------|-------|--------|-----------|-----------------|---------------|
| e.g., DQ-001 | fact_sales | revenue_amount | Range check | Must be between -100000 and 10000000 | Log warning, quarantine row |
| e.g., DQ-002 | fact_sales | order_date_key | Referential integrity | Must exist in dim_date.date_key | Reject row, raise alert |
| e.g., DQ-003 | dim_customer | email_address | Format validation | Must match standard email regex pattern | Nullify field, log warning |

State where data quality results are logged (e.g., a DQ audit table, monitoring dashboard).

---

## Glossary of Business Terms

Define business terms used in column descriptions and business rules so that technical and business stakeholders share a common vocabulary.

| Term | Definition | Synonyms |
|------|-----------|----------|
| e.g., Net Revenue | Total invoiced amount minus discounts, excluding tax and shipping | Net Sales, Revenue |
| e.g., Active Customer | A customer with at least one order in the trailing 12-month window | Current Customer |
| e.g., Churn Date | The date a customer is reclassified as inactive per the Active Customer rule | Lapse Date |

Add terms as they arise during the engagement. Cross-reference with the customer's existing glossary if one exists.
