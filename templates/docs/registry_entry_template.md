# Registry Asset Entry

> Defines a single reusable asset in the pattern registry. Registry entries describe proven solutions that can be applied across customer engagements with documented customization points.

---

## Asset Header

| Field | Value |
|---|---|
| Registry ID | Unique identifier following the pattern `REG-{type}-NNN`, e.g., `REG-NB-012` for a notebook pattern, `REG-DX-005` for a DAX pattern |
| Asset Type | Notebook Template / Pipeline Template / DAX Pattern / DQ Rule Set / Transformation Pattern / Integration Pattern / Semantic Model Pattern |
| Name | Descriptive name, e.g., "SCD Type 2 Merge Pattern for Silver Layer" |
| Version | Semantic version, e.g., 2.1.0 |
| Status | Draft / Validated / Active / Deprecated / Retired |
| Created | ISO 8601 date of initial creation |
| Last Updated | ISO 8601 date of most recent revision |
| Author | Original author, e.g., "K. Lee, Data Engineer" |
| Maintainer | Current maintainer responsible for updates, e.g., "A. Chen, Senior Engineer" |

---

## Description

Provide a clear explanation of what this asset does, what problem it solves, and when it should be used. Write for an engineer who has not seen this pattern before.

Example: "This notebook template implements Slowly Changing Dimension Type 2 (SCD2) merge logic for silver-layer dimension tables. It reads the current state of the target dimension from the silver lakehouse, compares it against incoming records from the bronze layer using a configurable business key, and applies insert/update/close logic to maintain a full history of changes. The template handles effective dating, surrogate key generation, and current-record flagging."

---

## Applicable Scenarios

Describe the specific situations where this asset should be used, and equally important, where it should NOT be used.

**Use When:**
- The target entity is a dimension table that requires change history tracking
- The business requires point-in-time reporting against historical dimension values
- The source system does not natively track change history (most ERP and CRM systems)

**Do Not Use When:**
- The entity is a fact table (use the append or upsert pattern instead)
- The dimension is Type 1 (overwrite only, no history needed) -- use the simpler merge pattern `REG-NB-008`
- The entity has more than 10 million rows and change frequency exceeds 5% per load -- performance degrades; consider the partitioned SCD2 variant `REG-NB-015`

---

## Known Limitations

Document limitations, edge cases, and constraints that users of this asset should be aware of.

| # | Limitation | Impact | Workaround |
|---|---|---|---|
| 1 | Does not handle late-arriving dimension records (records that arrive after fact records referencing them) | Fact-to-dimension joins may produce nulls for late-arriving dimensions until the next dimension load | Run a separate late-arriving dimension reconciliation process after each load cycle |
| 2 | Surrogate key generation uses monotonically increasing integers, which may conflict if multiple notebooks write to the same table concurrently | Duplicate surrogate keys and merge failures | Ensure only one notebook writes to a given dimension table at a time; enforce via pipeline sequencing |
| 3 | Maximum supported column count for change detection is 50 | Change detection comparison becomes slow and memory-intensive beyond 50 columns | For wide tables, select only business-relevant columns for change detection and pass through remaining columns unchanged |

---

## Validation Evidence

Document the testing and validation that confirms this asset works correctly.

| # | Validation | Date | Result | Evidence |
|---|---|---|---|---|
| 1 | Unit test: insert new records when target is empty | 2026-02-10 | Pass | 100 records inserted; all marked `is_current = true`; effective_from set to load date; effective_to set to `9999-12-31` |
| 2 | Unit test: update existing records (attribute change detected) | 2026-02-10 | Pass | Old record closed (`is_current = false`, `effective_to = load_date - 1`); new record inserted with updated attributes and `is_current = true` |
| 3 | Unit test: no change detected (identical records) | 2026-02-10 | Pass | No inserts or updates; target table unchanged; load counted as zero-change run |
| 4 | Integration test: full load cycle with 50,000 records across 3 consecutive loads | 2026-02-12 | Pass | Row counts correct at each stage; point-in-time queries return correct historical values |
| 5 | Production use: deployed at Contoso for `dim_customer` (12,000 records, daily loads) | 2026-03-01 | Pass (90 days) | Zero failures in 90 days of production operation; DQ checks pass on every load |

---

## Customization Points

Identify the specific parameters and configuration points that must be set when applying this asset to a new engagement.

| # | Parameter | Type | Required | Default | Description |
|---|---|---|---|---|---|
| 1 | `business_key_columns` | List[str] | Yes | None | Column(s) that uniquely identify a business entity, e.g., `["customer_id"]` |
| 2 | `change_detect_columns` | List[str] | Yes | None | Column(s) to compare for detecting attribute changes, e.g., `["customer_name", "customer_tier", "email"]` |
| 3 | `target_table` | str | Yes | None | Fully qualified target table name, e.g., `lh_contoso_silver.dim_customer` |
| 4 | `source_table` | str | Yes | None | Fully qualified source table name, e.g., `lh_contoso_bronze.sap_kna1` |
| 5 | `surrogate_key_column` | str | No | `sk_{entity}` | Name of the surrogate key column in the target table |
| 6 | `effective_from_column` | str | No | `effective_from` | Name of the effective-from date column |
| 7 | `effective_to_column` | str | No | `effective_to` | Name of the effective-to date column |
| 8 | `is_current_column` | str | No | `is_current` | Name of the current-record flag column |

---

## Dependencies

List other registry assets, policies, or external components that this asset depends on.

| # | Dependency | Type | Relationship |
|---|---|---|---|
| 1 | `REG-NB-001` — Bronze-to-Silver Column Selection Pattern | Registry Asset | This pattern expects bronze data to be pre-filtered to contracted columns; uses `REG-NB-001` for column selection |
| 2 | `/policies/naming-standards.md` | Policy | Target table and column names must follow naming conventions |
| 3 | Delta Lake / Lakehouse Tables | Infrastructure | Relies on Delta Lake merge capabilities; will not work with non-Delta table formats |
| 4 | PySpark 3.x runtime | Infrastructure | Uses PySpark DataFrame API and Delta Lake merge syntax |

---

## Usage History

Track where this asset has been deployed to build confidence in its reliability.

| # | Customer | Entity | Deployed | Status | Notes |
|---|---|---|---|---|---|
| 1 | Contoso | `dim_customer` | 2026-03-01 | Active | 12,000 records, daily loads, zero failures in 90 days |
| 2 | Contoso | `dim_product` | 2026-03-15 | Active | 8,500 records, daily loads, zero failures in 10 days |
| 3 | Fabrikam | `dim_employee` | 2026-04-01 | Active | 3,200 records, weekly loads, zero failures in 30 days |

---

## Deprecation Information

Complete this section only when the asset is being deprecated or retired.

| Field | Value |
|---|---|
| Deprecation Date | ISO 8601 date when the asset was marked as deprecated, e.g., not yet deprecated |
| Reason | Why the asset is being deprecated, e.g., "Superseded by partitioned SCD2 variant `REG-NB-015` which handles higher volumes" |
| Replacement | Registry ID of the replacement asset, e.g., `REG-NB-015` |
| Migration Guide | Instructions for migrating from this asset to the replacement, or reference to a migration document |
| Retirement Date | ISO 8601 date when the asset will be fully retired and removed from the active registry |
| Active Deployments at Deprecation | Count of engagements still using this asset that need migration, e.g., "3 engagements (Contoso, Fabrikam, Northwind)" |
