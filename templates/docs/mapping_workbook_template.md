# Source-to-Target Mapping Workbook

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
| Entity         | The specific entity this mapping covers, e.g., "Orders" |
| Source System   | Name of the source system, e.g., "SAP ECC" |
| Target Layer    | Medallion layer: bronze, silver, or gold |
| Version        | Mapping version; increment on each revision, e.g., 2.1 |
| Mapping Status | Draft / Under Review / Approved / Superseded |
| Prepared By    | Author name |
| Reviewed By    | Reviewer name and date |

---

## Source Entity Description

Describe the source entity in full detail so that developers can implement the extraction without needing access to the source system documentation.

| Field          | Value                              |
|----------------|-------------------------------------|
| Source System   | e.g., SAP ECC                      |
| Schema/Database | e.g., SAPDB01.dbo                  |
| Entity Name     | e.g., VBAK (Sales Document Header) |
| Access Method   | JDBC / REST API / File Drop / Dataflow |
| Refresh Cadence | e.g., Daily at 02:00 UTC           |

**Source Columns:**

| # | Column Name | Data Type | Nullable | Description | Sample Value |
|---|-------------|-----------|----------|-------------|-------------|
| 1 | VBELN | VARCHAR(10) | No | Sales document number (primary key) | `0000012345` |
| 2 | ERDAT | DATE | No | Document creation date | `2026-03-15` |
| 3 | ERZET | TIME | No | Document creation time | `14:30:00` |
| 4 | KUNNR | VARCHAR(10) | No | Customer number (foreign key to KNA1) | `0000001234` |
| 5 | NETWR | DECIMAL(15,2) | Yes | Net order value in document currency | `15250.00` |

Add all source columns with their complete metadata. Omit nothing — every column must be listed even if it is not mapped.

---

## Target Entity Description

Describe the target entity as it will exist in the Fabric Lakehouse after transformation.

| Field          | Value                              |
|----------------|-------------------------------------|
| Lakehouse      | e.g., lh_contoso_silver             |
| Layer          | e.g., silver                       |
| Entity Name    | e.g., orders                       |
| Table Format   | Delta                              |
| Load Strategy  | Full overwrite / Incremental merge / Append |

**Target Columns:**

| # | Column Name | Data Type | Nullable | Description | Sample Value |
|---|-------------|-----------|----------|-------------|-------------|
| 1 | order_id | STRING | No | Sales document number, trimmed and standardized | `12345` |
| 2 | order_date | DATE | No | Order creation date (combined from ERDAT) | `2026-03-15` |
| 3 | order_time | STRING | No | Order creation time as HH:MM:SS string | `14:30:00` |
| 4 | customer_id | STRING | No | Customer identifier, trimmed of leading zeros | `1234` |
| 5 | net_value | DECIMAL(15,2) | Yes | Net order value in document currency | `15250.00` |
| 6 | _source_system | STRING | No | Metadata: source system identifier | `sap_ecc` |
| 7 | _loaded_at | TIMESTAMP | No | Metadata: ingestion timestamp in UTC | `2026-03-25T02:15:00Z` |

---

## Column Mapping Table

Map every target column to its source. Each row must specify the transformation applied and any data quality rule that governs the mapping.

| # | Source Column | Target Column | Transformation Type | Transformation Logic | DQ Rule Ref | Signoff Status |
|---|---------------|---------------|--------------------|--------------------|-------------|----------------|
| 1 | VBELN | order_id | Derived | `trim(VBELN).lstrip('0')` — remove leading zeros and whitespace | DQ-contoso-orders-001 (not_null, unique) | Approved |
| 2 | ERDAT | order_date | Direct | Direct cast from source DATE to target DATE; no transformation needed | DQ-contoso-orders-002 (not_null, range: 2020-01-01 to current_date+1) | Approved |
| 3 | ERZET | order_time | Cast | Cast TIME to STRING in HH:MM:SS format | DQ-contoso-orders-003 (format: HH:MM:SS) | Approved |
| 4 | KUNNR | customer_id | Derived | `trim(KUNNR).lstrip('0')` — remove leading zeros | DQ-contoso-orders-004 (referential: must exist in dim_customer) | Approved |
| 5 | NETWR | net_value | Direct | Direct mapping; retain source precision | DQ-contoso-orders-005 (range: >= 0) | Pending Review |
| 6 | (none) | _source_system | Constant | Literal value: `"sap_ecc"` | N/A | Approved |
| 7 | (none) | _loaded_at | Derived | `current_timestamp()` at execution time | DQ-contoso-orders-006 (not_null) | Approved |

**Transformation Type Legend:**
- **Direct**: Column value is copied without modification (though data type may be cast).
- **Derived**: Value is computed from one or more source columns using an expression.
- **Lookup**: Value is resolved by joining to a reference table.
- **Aggregate**: Value is computed by aggregating multiple source rows.
- **Constant**: Value is a fixed literal not sourced from the data.
- **Cast**: Value is the same data but converted to a different data type.

---

## Unmapped Source Columns

List source columns that are intentionally excluded from the target. Document the reason for exclusion.

| Source Column | Reason for Exclusion |
|---------------|---------------------|
| MANDT | SAP client number; not relevant to analytics; same value for all rows |
| VBTYP | Sales document category; not required for current reporting scope; may be added in a future iteration |

---

## Unmapped Target Columns

List target columns that have no direct source counterpart. These are typically derived, aggregated, or generated columns.

| Target Column | Derivation Source | Notes |
|---------------|-------------------|-------|
| _source_system | Constant | Set by the ingestion notebook parameter |
| _loaded_at | Runtime | Generated at notebook execution time |

---

## Notes and Assumptions

Document any assumptions made during the mapping exercise and any open questions that require customer clarification.

| # | Type | Description | Status |
|---|------|-------------|--------|
| 1 | Assumption | Leading zeros in VBELN and KUNNR are not business-meaningful and can be safely removed. Registered as CLR-2026-0042-001. | Confirmed by customer 2026-03-10 |
| 2 | Assumption | NETWR values are always in the document currency; multi-currency conversion is out of scope for this mapping. | Pending confirmation |
| 3 | Open Question | Should ERZET (time) be combined with ERDAT (date) into a single TIMESTAMP column in silver? Currently mapped separately. | Awaiting customer response |
