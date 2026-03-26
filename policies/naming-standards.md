# Naming Standards

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Scope:** All Fabric artifacts across all environments and customers

---

## 1. Purpose

This policy defines mandatory naming conventions for all Microsoft Fabric artifacts. Consistent naming enables automation, reduces ambiguity, and supports governance at scale. All names must follow these conventions unless a customer override is in effect.

---

## 2. Artifact Naming Conventions

### 2.1 Notebooks

| Component | Convention | Description |
|-----------|-----------|-------------|
| Prefix | `nb_` | Identifies the artifact as a notebook |
| Layer | `bronze_`, `silver_`, `gold_` | Medallion architecture layer |
| Entity | `{entity_name}` | Business entity being processed (snake_case) |
| Pattern | `_{pattern}` | Processing pattern suffix |

**Patterns:**
| Pattern | Description |
|---------|-------------|
| `full` | Full load / complete refresh |
| `incremental` | Incremental / delta load |
| `transform` | Transformation logic |
| `validate` | Data validation |
| `utility` | Shared utility functions |

**Examples:**
- `nb_bronze_customers_full`
- `nb_silver_orders_incremental`
- `nb_gold_sales_summary_transform`
- `nb_bronze_products_validate`

### 2.2 Pipelines

| Component | Convention | Description |
|-----------|-----------|-------------|
| Prefix | `pl_` | Identifies the artifact as a pipeline |
| Purpose | `{purpose}` | Functional purpose (snake_case) |
| Scope | `_{scope}` | Scope of the pipeline |

**Common purposes:**
| Purpose | Description |
|---------|-------------|
| `master` | Top-level orchestration pipeline |
| `ingest` | Data ingestion from source |
| `transform` | Data transformation |
| `export` | Data export to external system |
| `validate` | Data validation |
| `maintain` | Maintenance operations |

**Examples:**
- `pl_master_orchestration`
- `pl_ingest_crm_daily`
- `pl_transform_silver_orders`
- `pl_export_reporting_weekly`

### 2.3 Lakehouses

| Component | Convention | Description |
|-----------|-----------|-------------|
| Prefix | `lh_` | Identifies the artifact as a lakehouse |
| Layer | `bronze_`, `silver_`, `gold_` | Medallion architecture layer |
| Domain | `{domain}` | Business domain (snake_case) |

**Examples:**
- `lh_bronze_sales`
- `lh_silver_sales`
- `lh_gold_enterprise`
- `lh_bronze_hr`

### 2.4 Warehouses

| Component | Convention | Description |
|-----------|-----------|-------------|
| Prefix | `wh_` | Identifies the artifact as a warehouse |
| Domain | `{domain}` | Business domain (snake_case) |
| Purpose | `_{purpose}` | Functional purpose |

**Examples:**
- `wh_sales_reporting`
- `wh_finance_analytics`
- `wh_hr_operational`

### 2.5 Semantic Models

| Component | Convention | Description |
|-----------|-----------|-------------|
| Prefix | `sm_` | Identifies the artifact as a semantic model |
| Domain | `{domain}` | Business domain (snake_case) |
| Scope | `_{scope}` | Scope of the model |

**Scopes:**
| Scope | Description |
|-------|-------------|
| `enterprise` | Organization-wide model |
| `departmental` | Department-specific model |
| `project` | Project-specific model |
| `exploration` | Exploratory / ad-hoc model |

**Examples:**
- `sm_sales_enterprise`
- `sm_finance_departmental`
- `sm_marketing_project`

---

## 3. Table Naming Conventions

### 3.1 Lakehouse Tables

| Context | Convention | Examples |
|---------|-----------|----------|
| Bronze layer | `bronze_{entity}` | `bronze_customers`, `bronze_orders` |
| Silver layer | `silver_{entity}` | `silver_customers`, `silver_orders` |
| Gold layer | `gold_{entity}` | `gold_sales_summary`, `gold_customer_360` |
| Staging | `stg_{entity}` | `stg_customers_raw`, `stg_orders_import` |

### 3.2 Warehouse Tables

| Type | Prefix | Examples |
|------|--------|----------|
| Dimension | `dim_` | `dim_customer`, `dim_product`, `dim_date` |
| Fact | `fact_` | `fact_sales`, `fact_inventory`, `fact_orders` |
| Bridge | `bridge_` | `bridge_customer_product`, `bridge_order_promotion` |
| Staging | `stg_` | `stg_customer_import` |
| Aggregate | `agg_` | `agg_daily_sales`, `agg_monthly_revenue` |

### 3.3 View Naming

| Type | Prefix | Examples |
|------|--------|----------|
| Standard view | `vw_` | `vw_active_customers`, `vw_recent_orders` |
| Materialized view | `mvw_` | `mvw_daily_sales_summary` |
| Security view (RLS) | `vw_rls_` | `vw_rls_regional_sales` |

---

## 4. Column Naming Conventions

### 4.1 General Rules

- All column names use `snake_case`.
- Column names must be descriptive and unambiguous.
- Abbreviations are avoided unless universally understood (e.g., `id`, `qty`, `amt`).

### 4.2 Suffix Conventions

| Suffix | Meaning | Examples |
|--------|---------|----------|
| `_key` | Surrogate key (integer) | `customer_key`, `product_key` |
| `_id` | Business/natural identifier | `customer_id`, `order_id` |
| `_date` | Date value (DATE type) | `order_date`, `ship_date` |
| `_datetime` | Timestamp value (TIMESTAMP type) | `created_datetime`, `modified_datetime` |
| `_flag` | Boolean indicator | `is_active_flag`, `is_deleted_flag` |
| `_amount` | Monetary amount | `sale_amount`, `discount_amount` |
| `_qty` | Quantity (count) | `order_qty`, `stock_qty` |
| `_pct` | Percentage | `tax_pct`, `discount_pct` |
| `_code` | Short code value | `status_code`, `country_code` |
| `_name` | Descriptive name | `customer_name`, `product_name` |
| `_desc` | Description text | `product_desc`, `category_desc` |

### 4.3 Standard Metadata Columns

Every table must include these metadata columns:

| Column | Type | Description |
|--------|------|-------------|
| `_loaded_datetime` | TIMESTAMP | When the record was loaded into the current layer |
| `_source_system` | STRING | Originating source system identifier |
| `_source_file` | STRING | Source file or table name (bronze layer) |
| `_is_current_flag` | BOOLEAN | Current record indicator (SCD Type 2) |
| `_valid_from_datetime` | TIMESTAMP | Record validity start (SCD Type 2) |
| `_valid_to_datetime` | TIMESTAMP | Record validity end (SCD Type 2) |

Metadata columns are prefixed with `_` to distinguish them from business columns.

---

## 5. Environment Suffixes

When artifacts exist across multiple environments, apply environment suffixes:

| Environment | Suffix | Example |
|-------------|--------|---------|
| Development | `_dev` | `lh_bronze_sales_dev` |
| Test | `_test` | `lh_bronze_sales_test` |
| Production | (no suffix) | `lh_bronze_sales` |

Production is the default and does not receive a suffix. This ensures production names are clean and that dev/test artifacts are clearly identified.

---

## 6. Workspace Naming

| Component | Convention | Example |
|-----------|-----------|---------|
| Pattern | `ws_{customer}_{project}_{environment}` | `ws_acme_sales_analytics_dev` |
| Customer | Customer short name (snake_case) | `acme`, `contoso` |
| Project | Project short name (snake_case) | `sales_analytics` |
| Environment | `dev`, `test`, `prod` | `dev` |

---

## 7. Customer Override Mechanism

### 7.1 Override Scope

Customers may define naming convention overrides for their projects. Overrides are stored in the customer context file at: `/customers/{customer_id}/context/naming-overrides.json`

### 7.2 Override Format

```json
{
  "customer_id": "acme",
  "overrides": [
    {
      "artifact_type": "notebook",
      "convention": "{custom_prefix}_{layer}_{entity}_{pattern}",
      "custom_prefix": "etl",
      "reason": "Customer standard requires 'etl' prefix for notebooks",
      "approved_by": "operator",
      "approved_date": "2026-03-24"
    }
  ]
}
```

### 7.3 Override Rules

- Overrides must be approved by the operator and recorded in the decision log.
- Overrides apply only to the specific customer; they do not affect system defaults.
- Overrides must still produce unique, descriptive, snake_case names.
- When an override is in effect, the agent uses the customer convention and notes the override in documentation.

---

## 8. Validation Rules

| Rule | Description |
|------|-------------|
| Character set | Lowercase alphanumeric and underscores only (`[a-z0-9_]`) |
| Maximum length | 128 characters for artifact names; 64 characters for column names |
| No leading/trailing underscores | Except for metadata columns prefixed with `_` |
| No double underscores | `__` is not permitted |
| No reserved words | SQL reserved words must not be used as standalone names |
| Uniqueness | All artifact names must be unique within their scope (workspace for artifacts, table for columns) |

---

## 9. Integration Points

| Policy | Integration |
|--------|-------------|
| `/policies/quality-gates.md` | G1 and G2 naming compliance checks |
| `/policies/documentation-standards.md` | All documentation must reference artifacts by their standard names |
| `/policies/asset-management.md` | Asset registry entries use standard names |
| `/policies/customer-isolation.md` | Namespace structure aligns with naming conventions |

---

## 10. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
