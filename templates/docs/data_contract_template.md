# Data Contract

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 2.0                          |
| Author       | Full name of the document author    |
| Date         | Date of last revision (YYYY-MM-DD) |
| Status       | Draft / In Review / Active / Superseded / Retired |

---

## Contract Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Contract ID    | Unique contract identifier following the pattern `DC-{customer}-{entity}-v{version}`, e.g., `DC-contoso-orders-v2` |
| Entity Name    | Fully qualified entity name in the Lakehouse, e.g., `lh_contoso_silver.orders` |
| Layer          | Medallion layer: bronze, silver, or gold |
| Customer       | Customer name, e.g., "Contoso" |
| Domain         | Business domain, e.g., "Sales" |
| Version        | Contract version; increment on any schema, volume, or quality expectation change |
| Status         | Active — currently enforced; Superseded — replaced by a newer version; Retired — entity decommissioned |
| Supersedes     | Contract ID of the prior version, if applicable, e.g., `DC-contoso-orders-v1` |

---

## Schema Definition

Define the exact column schema that consumers of this entity can depend on. Any deviation from this schema constitutes a contract breach and triggers the drift classification process.

| # | Column Name | Data Type | Nullable | Constraints | Description |
|---|-------------|-----------|----------|-------------|-------------|
| 1 | order_id | STRING | No | Unique, primary key | Sales document number with leading zeros removed. Uniquely identifies each order. |
| 2 | order_date | DATE | No | Range: 2020-01-01 to current_date + 1 day | Date the order was created in the source system. Used for period allocation and reporting. |
| 3 | order_timestamp | TIMESTAMP | No | Range: 2020-01-01T00:00:00Z to current_timestamp + 1 day | Combined date and time of order creation in UTC. |
| 4 | customer_id | STRING | No | Foreign key to dim_customer.customer_id | Customer identifier with leading zeros removed. Must resolve to an existing customer record or the unknown member. |
| 5 | net_value | DECIMAL(15,2) | Yes | Range: >= 0 | Net order value in document currency. Null only when source value is null. |
| 6 | net_value_usd | DECIMAL(15,2) | Yes | Range: >= 0 | Net order value converted to USD using the exchange rate on order_date. Null when source net_value is null. |
| 7 | _source_system | STRING | No | Constant value per source | Source system identifier, e.g., `sap_ecc`. |
| 8 | _loaded_at | TIMESTAMP | No | Must reflect current execution window | Ingestion timestamp in UTC. Updated on each pipeline run for affected rows. |

---

## Volume Expectations

Define the expected data volumes so that monitoring can detect anomalies. Deviations beyond the stated tolerances trigger alerting.

| Metric | Expected Value | Tolerance | Alert Threshold |
|--------|---------------|-----------|-----------------|
| Expected Row Count (total) | 1,500,000 rows as of contract signing date | +/- 5% for daily checks | Alert if count drops below 1,425,000 or exceeds 1,575,000 without a known load event |
| Daily Incremental Volume | ~2,000 new or modified rows per day | +/- 25% for daily variation | Alert if daily delta is 0 (no new data) or exceeds 5,000 without a known batch event |
| Growth Rate | ~2.5% month-over-month row growth | Re-assess quarterly | If growth exceeds 10% MoM, review capacity impact and contract volume expectations |
| Freshness SLA | Data must be no older than 4 hours from source system refresh | Hard SLA — breach triggers incident | Monitor `_loaded_at` column; alert if most recent value is older than 4 hours during business hours |

---

## Quality Expectations

Define the data quality standards that this entity must maintain. These expectations are enforced by the data quality rules referenced in the DQ Rule Workbook.

| Quality Dimension | Specification | DQ Rule Reference |
|-------------------|---------------|-------------------|
| Null Rate — order_id | 0% null (absolute; no nulls permitted) | DQ-contoso-orders-001 |
| Null Rate — order_date | 0% null | DQ-contoso-orders-002 |
| Null Rate — net_value | Up to 0.5% null permitted (source occasionally has missing values) | DQ-contoso-orders-005 |
| Uniqueness — order_id | 100% unique (primary key) | DQ-contoso-orders-002 |
| Referential Integrity — customer_id | 99% must resolve to dim_customer; unresolved mapped to unknown member | DQ-contoso-orders-004 |
| Format — order_time | 99% must conform to HH:MM:SS pattern | DQ-contoso-orders-006 |
| Range — net_value | 100% must be >= 0 | DQ-contoso-orders-005 |
| Range — order_date | 100% must be between 2020-01-01 and current_date + 1 | DQ-contoso-orders-003 |

---

## Breaking Change Definition

Define what constitutes a breaking change for this entity. Breaking changes require operator approval per `/policies/approval-matrix.md` and trigger the schema drift classification process.

| Change Category | Breaking? | Example | Required Action |
|-----------------|-----------|---------|-----------------|
| New column added (nullable) | No — additive non-breaking | Adding `loyalty_tier STRING` as a new nullable column | Auto-accept; log drift event; update contract schema in next version |
| Column data type changed | Yes — modification breaking | Changing `customer_id` from STRING to INT | Block execution; require operator approval; assess downstream impact on all consumers |
| Column removed | Yes — destructive breaking | Removing `order_time` column | Block execution; mandatory operator approval; rollback assessment required |
| Constraint tightened | Yes — modification breaking | Changing `net_value` from nullable to non-nullable | Block execution; require operator approval; verify all upstream sources can satisfy the constraint |
| Constraint relaxed | No — modification non-breaking | Changing `order_date` range to start from 2019-01-01 instead of 2020-01-01 | Review required; log drift event; update contract |
| Column renamed | Yes — destructive breaking | Renaming `net_value` to `net_amount` | Block execution; mandatory operator approval; coordinate with all downstream consumers |

---

## Signoff Record

| Field          | Value                              |
|----------------|-------------------------------------|
| Signed By      | Name and role of the person who approved this contract, e.g., "K. Patel, Data Steward" |
| Signed At      | Signature timestamp (YYYY-MM-DD HH:MM UTC), e.g., "2026-02-01 10:00 UTC" |
| Valid Until     | Contract expiry date, or "Indefinite — valid until superseded" |
| Review Schedule | How often this contract should be reviewed, e.g., "Quarterly or upon any schema change" |

---

## Revision History

| Version | Date | Author | Change Summary |
|---------|------|--------|----------------|
| 1.0 | 2026-01-15 | Data Engineer — K. Lee | Initial contract creation with 6 columns |
| 2.0 | 2026-02-01 | Data Engineer — K. Lee | Added `net_value_usd` and `_loaded_at` columns; updated volume expectations based on first month actuals; tightened order_date range from 2019 to 2020 start date |
