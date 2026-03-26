# Transformation Specification Workbook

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
| Domain         | Business domain, e.g., "Sales" |
| Prepared By    | Author name |
| Reviewed By    | Technical reviewer name and date |
| Approved By    | Business approver name and date |

---

## Entity Overview

Describe the transformation scope for this specification. One workbook covers the transformation of a single source entity into a single target entity.

| Field          | Value                              |
|----------------|-------------------------------------|
| Source Entity  | Fully qualified source table name, e.g., `lh_contoso_bronze.sap_vbak` |
| Target Entity  | Fully qualified target table name, e.g., `lh_contoso_silver.orders` |
| Source Layer   | bronze |
| Target Layer   | silver (or gold, depending on the transformation) |
| Load Strategy  | Full overwrite / Incremental merge (upsert) / Append-only / SCD Type 2 |
| Merge Key      | Column(s) used for merge/upsert operations, e.g., `order_id` |
| Watermark Column | Column used for incremental detection, e.g., `_ingested_at` or `modified_date` |
| Expected Input Volume | Approximate row count per execution, e.g., ~50,000 rows/day |
| Expected Output Volume | Approximate output row count, e.g., ~48,500 rows/day (after filtering) |
| Notebook Reference | Notebook that implements this spec, e.g., `nb_silver_sales_orders` |

---

## Transformation Steps

List every transformation operation in execution order. Each step should be implementable as a discrete operation in a PySpark notebook.

| Step # | Source Column(s) | Operation | Logic | Output Column | Notes |
|--------|-----------------|-----------|-------|---------------|-------|
| 1 | MANDT | Filter | `WHERE MANDT = '100'` — retain only production client rows | (row filter, no output column) | Removes test and sandbox data; typically reduces volume by <1% |
| 2 | VBELN | Rename + Derive | `trim(VBELN).lstrip('0')` — remove whitespace and leading zeros, rename to `order_id` | order_id | Leading zeros are system-generated padding; business users reference orders without them |
| 3 | ERDAT | Cast | `cast(ERDAT as DATE)` — ensure proper date type | order_date | Source is VARCHAR in some extracts; explicit cast ensures consistency |
| 4 | KUNNR | Derive | `trim(KUNNR).lstrip('0')` — standardize customer key | customer_id | Same leading-zero treatment as order_id |
| 5 | NETWR, WAERK | Derive | `CASE WHEN WAERK != 'USD' THEN NETWR * exchange_rate ELSE NETWR END` — convert to base currency using lookup join (see Join Specifications) | net_value_usd | Requires exchange rate lookup; see join step below |
| 6 | ERDAT, ERZET | Derive | `to_timestamp(concat(ERDAT, ' ', ERZET), 'yyyy-MM-dd HH:mm:ss')` — combine date and time | order_timestamp | Creates a single timestamp for time-series analysis |
| 7 | (all) | Derive | Add metadata columns: `_source_system = lit('sap_ecc')`, `_loaded_at = current_timestamp()` | _source_system, _loaded_at | Standard bronze/silver metadata enrichment |
| 8 | order_id | Deduplicate | `dropDuplicates(['order_id'])` — keep first occurrence by `order_timestamp` ascending | (dedup, no new column) | Source may contain retransmitted records; dedup ensures grain integrity |

**Operation Legend:**
- **Filter**: Remove rows based on a condition.
- **Rename**: Change column name without modifying values.
- **Cast**: Convert data type without changing semantic meaning.
- **Derive**: Compute a new value from one or more source columns.
- **Aggregate**: Summarize multiple rows into fewer rows using grouping.
- **Join**: Combine with another entity (see Join Specifications).
- **Deduplicate**: Remove duplicate rows based on key columns.

---

## Join Specifications

Document every join operation required by the transformation. Each join must specify the type, entities, keys, and expected cardinality to enable correct implementation and testing.

| Join ID | Join Type | Left Entity | Right Entity | Join Keys (Left = Right) | Expected Cardinality | Purpose |
|---------|-----------|-------------|-------------|--------------------------|---------------------|---------|
| J1 | Left Outer | `lh_contoso_bronze.sap_vbak` (orders) | `lh_contoso_silver.dim_exchange_rate` (exchange rates) | `WAERK = currency_code AND ERDAT = rate_date` | Many-to-one (many orders per exchange rate) | Resolve exchange rate for currency conversion in Step 5 |
| J2 | Inner | `lh_contoso_bronze.sap_vbak` (orders) | `lh_contoso_silver.dim_customer` (customers) | `trim(KUNNR).lstrip('0') = customer_id` | Many-to-one (many orders per customer) | Validate customer exists; enrich with customer attributes if needed |

**Join Type Guidance:**
- **Inner**: Use when both sides must have a matching row; unmatched rows are dropped.
- **Left Outer**: Use when the left (driving) entity must be preserved even if no match exists on the right; right-side columns will be null for unmatched rows.
- **Right Outer**: Rarely used; prefer restructuring as a left outer with swapped entities.
- **Full Outer**: Use only when both sides may have unmatched rows that must be preserved (e.g., reconciliation queries).

---

## Filter Conditions

Document all row-level filter conditions applied during transformation. Filters reduce the dataset and must be traceable to a business rule or data quality requirement.

| Filter ID | Condition | Applied At Step | Business Justification | Expected Rejection Rate |
|-----------|-----------|----------------|------------------------|------------------------|
| F1 | `MANDT = '100'` | Step 1 | Retain only production client data; exclude SAP test clients 200 and 300 | <1% of source rows |
| F2 | `NETWR IS NOT NULL AND NETWR >= 0` | Between Step 5 and Step 6 | Remove records with null or negative values per BR-001 | <0.1% of source rows |

---

## Aggregation Specifications

Document any aggregation operations. If the transformation does not aggregate (e.g., silver-layer transformations that preserve grain), state "No aggregation — grain is preserved from source."

| Aggregation ID | Grouping Columns | Measure Columns | Aggregation Function | Output Column | Notes |
|----------------|-----------------|-----------------|---------------------|---------------|-------|
| A1 | customer_id, fiscal_quarter | net_value_usd | SUM | quarterly_revenue | Used in gold-layer fact table; aggregates order-level detail to customer-quarter grain |

---

## Error Handling Rules

Define how the transformation should respond to data issues encountered during execution.

| Scenario | Response | Severity | Notes |
|----------|----------|----------|-------|
| Source table is empty (zero rows after extraction) | Log warning; write empty DataFrame to preserve target schema; do not delete existing target data | Warning | An empty source may indicate an upstream issue; the pipeline should alert but not destroy existing data |
| Join J1 produces null exchange rate (no rate found for currency/date) | Use fallback rate of 1.0 (assume base currency); log the affected rows to the DQ results table | Warning | Fallback ensures pipeline completes; DQ rule DQ-contoso-orders-007 flags these rows for review |
| Duplicate business keys remain after dedup step | Fail the notebook; raise an error and halt pipeline execution | Error | Duplicate keys at this layer would violate the data contract and corrupt downstream joins |
| Schema drift detected (source has new or removed columns) | Log drift event to `schema_drift_events`; proceed if additive (new columns ignored); halt if destructive (column removal) | Error (destructive) / Warning (additive) | Follows drift classification policy in `/policies/change-management.md` |
