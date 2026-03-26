# Surrogate Key Strategy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All dimension and fact tables across all medallion layers

---

## 1. Purpose

This policy standardises surrogate key generation across the platform. It mandates integer-based surrogate keys for all dimension and fact lookup keys, and restricts hash-based columns to change-detection use only. This ensures optimal join performance, predictable key ordering, compact storage, and compatibility with Power BI and DAX aggregation patterns.

---

## 2. Core Rules

| # | Rule | Rationale |
|---|---|---|
| R1 | Surrogate keys on dimension tables MUST be `bigint` (64-bit integer). | Integer keys compress better, join faster, and are natively supported by Power BI relationships. |
| R2 | Surrogate keys MUST be generated using `monotonically_increasing_id()` seeded with a deterministic offset, or via a dedicated key-generation service. | Deterministic integer generation ensures reproducibility across re-runs when combined with natural key ordering. |
| R3 | Hash columns (SHA-256) are permitted ONLY for change detection (`_change_hash`) in SCD Type 2 processing. | Hashes are non-sequential, non-sortable, and waste 64 bytes per row when used as primary keys. |
| R4 | Hash columns MUST NOT appear in fact table foreign keys or dimension primary keys. | Fact-dimension joins on hash strings degrade scan/merge performance by 3-10x vs. integer joins. |
| R5 | Unknown-member dimension rows MUST use surrogate key value `-1` (bigint). | Consistent sentinel value across all dimensions. |
| R6 | The conformed `dim_date` uses `date_key` as an integer in `YYYYMMDD` format. This is the only dimension where the surrogate key has embedded business meaning. | Industry standard; enables partition pruning by date range. |

---

## 3. Key Generation Strategy

### 3.1 Silver Layer (SCD2)

| Component | Implementation |
|---|---|
| Business key | Natural key from source (e.g., `customer_id`) — unchanged |
| Change detection hash | `_change_hash = sha2(concat_ws('||', tracked_col_1, ..., tracked_col_n), 256)` |
| Row version identifier | `_valid_from` timestamp — marks when this version became effective |
| Surrogate key | NOT generated at silver layer. Silver retains the natural key + SCD2 metadata. |

### 3.2 Gold Layer (Dimensions)

| Component | Implementation |
|---|---|
| Surrogate key column | `{entity}_key` (e.g., `customer_key`) — `bigint` |
| Generation method | `monotonically_increasing_id()` applied after final enrichment, ordered by natural key + `_valid_from` |
| Unknown member | Row with `{entity}_key = -1`, natural key = `'UNKNOWN'` |
| Current-row filter | `_is_current = true` for SCD2 dimensions |

### 3.3 Gold Layer (Facts)

| Component | Implementation |
|---|---|
| Dimension foreign keys | `bigint` columns resolved via lookup join to `dim_*.{entity}_key WHERE _is_current = true` |
| Unresolved lookups | Default to `-1` (unknown member key) |
| Date key | `int` in YYYYMMDD format, resolved from date column via `date_format()` |

---

## 4. Migration from Hash-Based Keys

For existing implementations using SHA-256 surrogate keys:

1. Generate new `bigint` key column alongside existing hash column.
2. Update all fact tables to use the new integer key.
3. Drop the hash column from dimension primary key role.
4. Retain `_change_hash` for SCD2 change detection only.
5. Re-run gold build to propagate new keys.
6. This is a **breaking change** — triggers approval per `/policies/approval-matrix.md`.

---

## 5. Column Naming Convention

| Column | Data Type | Where | Purpose |
|---|---|---|---|
| `{entity}_key` | `bigint` | Gold dimensions, fact FK | Surrogate primary/foreign key |
| `{entity}_id` | `string` | All layers | Natural/business key |
| `_change_hash` | `string` | Silver SCD2 | Change detection only |
| `date_key` | `int` | Gold fact, dim_date | YYYYMMDD date surrogate key |

---

## 6. Integration Points

| Policy | Integration |
|---|---|
| `/policies/naming-standards.md` | `_key` suffix reserved for integer surrogate keys |
| `/policies/data-contracts-and-drift.md` | Key column type changes are classified as `modification_breaking` |
| `/policies/quality-gates.md` | G3 validates surrogate key uniqueness and referential integrity |
| `/templates/notebooks/nb_silver_scd2.py` | Uses `_change_hash` for detection; does not generate surrogate key |
| `/templates/notebooks/nb_gold_dim_build.py` | Generates `bigint` surrogate key via `monotonically_increasing_id()` |
| `/templates/notebooks/nb_gold_fact_build.py` | Resolves `bigint` dimension keys via lookup joins |
| `/templates/models/starter_sales_star.yaml` | All dimension keys defined as `bigint` |

---

## 7. Revision History

| Version | Date | Change |
|---|---|---|
| 1.0.0 | 2026-03-25 | Initial release — integer-based SK mandate |
