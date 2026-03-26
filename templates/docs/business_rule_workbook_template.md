# Business Rule Workbook

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the document author    |
| Date         | Date of last revision (YYYY-MM-DD) |
| Status       | Draft / In Review / Approved        |

---

## Workbook Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Project        | Project or engagement name, e.g., "Contoso Sales Analytics" |
| Customer       | Customer name, e.g., "Contoso" |
| Domain         | Business domain this workbook covers, e.g., "Sales", "Finance", "HR" |
| Version        | Workbook version; increment on each revision |
| Prepared By    | Author name |
| Approved By    | Business owner who validated the rules |
| Approval Date  | Date of business approval (YYYY-MM-DD) |

---

## Rule Register

Each business rule must be uniquely identified, categorized, and traceable to a business owner. Rules govern how data is validated, derived, classified, or aggregated throughout the solution.

| Rule ID | Rule Name | Description | Rule Type | Affected Entities | Logic Expression | Priority | Owner | Approval Status | Effective Date |
|---------|-----------|-------------|-----------|-------------------|-----------------|----------|-------|-----------------|----------------|
| BR-001 | Order value must be non-negative | All order line values must be zero or positive; negative values indicate data quality issues at source | Validation | `silver.orders`, `gold.fact_sales` | `net_value >= 0` | High | Finance Manager | Approved | 2026-01-15 |
| BR-002 | Customer classification derivation | Customers are classified as Premium, Standard, or Basic based on trailing-12-month revenue | Classification | `gold.dim_customer` | `CASE WHEN t12m_revenue >= 100000 THEN 'Premium' WHEN t12m_revenue >= 10000 THEN 'Standard' ELSE 'Basic' END` | Medium | Sales Director | Approved | 2026-02-01 |
| BR-003 | Quarterly revenue aggregation | Revenue is aggregated by fiscal quarter, not calendar quarter; fiscal year starts April 1 | Aggregation | `gold.fact_sales_quarterly` | `fiscal_quarter = CASE WHEN month IN (4,5,6) THEN 'Q1' WHEN month IN (7,8,9) THEN 'Q2' WHEN month IN (10,11,12) THEN 'Q3' ELSE 'Q4' END` | High | CFO | Approved | 2026-01-15 |
| BR-004 | Late delivery flag derivation | Orders delivered more than 3 business days after the promised date are flagged as late | Derivation | `silver.orders`, `gold.fact_sales` | `is_late = (actual_delivery_date - promised_delivery_date > 3 business days)` | Medium | Operations Manager | Pending | 2026-03-20 |

**Rule Type Legend:**
- **Validation**: A constraint that must be true for data to be considered correct. Produces pass/fail outcomes during data quality checks.
- **Derivation**: A formula that produces a new column value from existing columns. Implemented in transformation notebooks.
- **Classification**: A categorization rule that assigns records to groups based on criteria. Subset of derivation with enumerated output values.
- **Aggregation**: A rule governing how detail-level data is summarized. Defines the grain, grouping columns, and measure calculations.

---

## Rule Dependencies

Document rules that depend on the output of other rules. This ensures correct execution order and identifies cascading impact when a rule changes.

| Dependent Rule | Depends On | Dependency Type | Notes |
|----------------|-----------|-----------------|-------|
| BR-003 (Quarterly revenue aggregation) | BR-001 (Order value non-negative) | Data quality prerequisite — BR-001 must pass before BR-003 aggregation is meaningful | Negative values would distort quarterly totals; BR-001 must be enforced at silver layer before gold aggregation |
| BR-002 (Customer classification) | BR-003 (Quarterly revenue aggregation) | Input dependency — BR-002 uses trailing-12-month revenue which is derived from quarterly aggregations | Customer classification refresh must run after quarterly aggregation completes |

---

## Approval Tracker

Track the approval lifecycle for each rule, including who requested it, who reviewed it, and any conditions attached to the approval.

| Rule ID | Requested By | Requested Date | Reviewer | Review Date | Decision | Conditions | Notes |
|---------|-------------|----------------|----------|-------------|----------|------------|-------|
| BR-001 | Data Engineer — K. Lee | 2026-01-10 | Finance Manager — P. Garcia | 2026-01-15 | Approved | None | Straightforward validation; no conditions |
| BR-002 | Business Analyst — R. Patel | 2026-01-25 | Sales Director — T. Williams | 2026-02-01 | Approved | Revenue thresholds to be reviewed quarterly | Thresholds may change based on market conditions |
| BR-003 | Data Engineer — K. Lee | 2026-01-10 | CFO — S. Chen | 2026-01-15 | Approved | Must align with statutory reporting calendar | Verified against published fiscal calendar |
| BR-004 | Operations Analyst — M. Nguyen | 2026-03-18 | Operations Manager — D. Brown | Pending | Pending | N/A | Awaiting definition of "business days" — does it exclude public holidays? |
