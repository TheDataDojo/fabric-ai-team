# Data Quality Rule Workbook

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
| Customer       | Customer name |
| Domain         | Business domain covered, e.g., "Sales" |
| Layer Scope    | Which medallion layers these rules cover: bronze, silver, gold, or all |
| Version        | Workbook version; increment on each revision |
| Prepared By    | Author name |
| Reviewed By    | Reviewer name and date |

---

## Rule Register

Each data quality rule defines a specific check applied to a column or table during pipeline execution. Rules are evaluated by the data-validator skill and results are written to the Control Metadata Lakehouse `dq_rule_results` table.

| Rule ID | Entity | Column | Check Type | Threshold | Severity | Remediation Action | Last Execution Result | Last Execution Date |
|---------|--------|--------|------------|-----------|----------|-------------------|----------------------|---------------------|
| DQ-contoso-orders-001 | silver.orders | order_id | not_null | 1.00 (100% must be non-null) | Critical | Halt pipeline; order_id is the primary key and cannot contain nulls. Investigate source extraction for missing records. | PASS | 2026-03-24 |
| DQ-contoso-orders-002 | silver.orders | order_id | unique | 1.00 (100% unique) | Critical | Halt pipeline; duplicate order_ids indicate a deduplication failure in the silver notebook. Re-run dedup step and verify merge key logic. | PASS | 2026-03-24 |
| DQ-contoso-orders-003 | silver.orders | order_date | range | 1.00 (all values within range 2020-01-01 to current_date + 1 day) | Error | Quarantine out-of-range records to an error table. Values before 2020 predate the system go-live. Future dates beyond tomorrow indicate data corruption. | PASS | 2026-03-24 |
| DQ-contoso-orders-004 | silver.orders | customer_id | referential | 0.99 (99% must resolve to dim_customer) | Error | Log unresolved customer_ids. Map unresolved records to the unknown member row (customer_key = -1). If unresolved rate exceeds 1%, investigate source system for new customers not yet in the dimension. | PASS (99.7%) | 2026-03-24 |
| DQ-contoso-orders-005 | silver.orders | net_value | range | 1.00 (all values >= 0) | Error | Reject negative values per BR-001. Log rejected records to the DQ exception table with the original source values for investigation. | PASS | 2026-03-24 |
| DQ-contoso-orders-006 | silver.orders | order_time | format | 0.99 (99% must match HH:MM:SS pattern) | Warning | Log non-conforming values. Non-matching formats may indicate source encoding issues; do not halt pipeline but flag for review. | PASS (100%) | 2026-03-24 |
| DQ-contoso-orders-007 | silver.orders | net_value_usd | custom | 0.95 (95% must have a non-fallback exchange rate) | Warning | Log records where the fallback rate (1.0) was applied. These records have unconverted currency values. Alert the data steward for manual exchange rate entry. | PASS (97.2%) | 2026-03-24 |
| DQ-contoso-orders-008 | silver.orders | (table-level) | not_null | 0.98 (98% of rows must have zero null columns across all required fields) | Error | Investigate which required columns have nulls. Cross-reference with source extraction logs to identify truncation or encoding failures. | PASS (99.1%) | 2026-03-24 |

**Check Type Legend:**
- **not_null**: Column must not contain null values. Threshold defines the minimum non-null rate.
- **unique**: Column values must be unique across all rows. Threshold defines the minimum uniqueness rate.
- **range**: Column values must fall within a specified numeric or date range. Threshold defines the minimum in-range rate.
- **referential**: Column values must exist in a reference table (foreign key check). Threshold defines the minimum resolution rate.
- **format**: Column values must match a regex or format pattern. Threshold defines the minimum conformance rate.
- **custom**: A bespoke rule with a PySpark or SQL expression. Threshold defines the minimum pass rate.

**Severity Legend:**
- **Critical**: Pipeline must halt immediately. Data integrity is compromised. Requires immediate investigation.
- **Error**: Pipeline should complete but the quality gate (G3) will fail. Rework is required before delivery.
- **Warning**: Pipeline completes and G3 may still pass, but the issue is logged for review. No immediate rework required.

---

## Summary Metrics

Track aggregate data quality health across all rules in this workbook. Update after each execution cycle.

| Metric | Value | Prior Period | Trend |
|--------|-------|-------------|-------|
| Total Rules Defined | Total count of rules in the register, e.g., 8 | Prior count, e.g., 6 | Increasing (2 new rules added) |
| Rules Executed (Last Run) | Count of rules evaluated in the most recent execution, e.g., 8 | Prior execution count, e.g., 6 | — |
| Overall Pass Rate | Percentage of rules that passed in the last execution, e.g., 100% (8/8) | Prior pass rate, e.g., 100% | Stable |
| Critical Failures | Count of critical-severity rules that failed, e.g., 0 | Prior count, e.g., 0 | Stable |
| Error Failures | Count of error-severity rules that failed, e.g., 0 | Prior count, e.g., 0 | Stable |
| Warning Flags | Count of warning-severity rules that flagged but did not fail, e.g., 0 | Prior count, e.g., 1 | Improving |
| Rules Pending Definition | Count of entities or columns that lack DQ rules and should have them, e.g., 2 (gold layer tables not yet covered) | Prior count, e.g., 4 | Improving |
