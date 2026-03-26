# Impact Analysis Report

> Structured assessment of how a proposed change affects existing assets, data contracts, and downstream consumers. Must be completed before any schema-breaking change, cross-domain modification, or security-scoped update is approved.

---

## Document Control

| Field | Value |
|---|---|
| Version | e.g., 1.0 |
| Author | Full name of the analyst who performed the assessment |
| Date | Date of analysis (YYYY-MM-DD) |
| Status | Draft / In Review / Approved |

---

## Report Header

| Field | Value |
|---|---|
| Request ID | The request that triggered this analysis, e.g., `REQ-2026-0055` |
| Customer | Customer name, e.g., "Contoso" |
| Change Title | Short description of the proposed change, e.g., "Add fiscal quarter column to silver.orders and propagate to gold and semantic model" |
| Change Type | Schema Change / Business Rule Change / Pipeline Modification / Security Change / Decommission / New Feature |
| Requested By | Person or system that requested the change |
| Analysis Date | ISO 8601 date of analysis |

---

## Change Description

Describe the proposed change in precise technical terms. Include what is changing, why it is changing, and the intended outcome.

Example: "Add a new column `fiscal_quarter` (STRING, non-nullable) to `lh_contoso_silver.orders`. The column value is derived from the `order_date` column using the customer's fiscal calendar (April fiscal year start). The column must propagate to `lh_contoso_gold.fact_sales` and be available as a slicer in `sm_contoso_sales`. This change was requested by the finance team to enable quarterly revenue reporting without requiring DAX-level fiscal logic."

---

## Dependency Graph -- Upstream

Assets that feed into the entity or component being changed. A change to how these upstream assets produce data could affect the proposed modification.

| # | Upstream Asset | Asset Type | Relationship | Impact if Upstream Changes |
|---|---|---|---|---|
| 1 | `sap_vbak` (SAP ECC) | Source System Table | Provides `order_date` used to derive `fiscal_quarter` | If `order_date` format or timezone changes, `fiscal_quarter` derivation may produce incorrect values |
| 2 | `lh_contoso_bronze.sap_vbak` | Bronze Table | Raw copy of source; `order_date` is ingested as-is | Bronze schema change would break silver notebook if column is renamed or removed |
| 3 | Fiscal calendar configuration | Business Rule (BR-005) | Defines fiscal year start month (April) and quarter boundaries | If fiscal calendar changes, all historical `fiscal_quarter` values may need recalculation |

---

## Dependency Graph -- Downstream

Assets that consume the entity or component being changed. These are the assets at risk of breakage or incorrect output.

| # | Downstream Asset | Asset Type | Dependency Type | Impact of Proposed Change |
|---|---|---|---|---|
| 1 | `nb_gold_sales_facts` | Notebook | Reads `silver.orders` to produce `gold.fact_sales` | Must be updated to include `fiscal_quarter` in the SELECT and GROUP BY clauses |
| 2 | `lh_contoso_gold.fact_sales` | Gold Table | Receives output from `nb_gold_sales_facts` | Schema will gain a new column `fiscal_quarter`; existing consumers must handle the additive change |
| 3 | `sm_contoso_sales` | Semantic Model | Reads `gold.fact_sales` | Must add `fiscal_quarter` as a dimension column; existing measures are unaffected (additive change) |
| 4 | `data_contract_silver_orders` | Data Contract | Defines schema for `silver.orders` | Must be updated to include the new column with type, nullability, and description |
| 5 | `data_contract_gold_fact_sales` | Data Contract | Defines schema for `gold.fact_sales` | Must be updated to include the new column |

---

## Affected Assets by Type

Summary of all assets affected, grouped by type, with the nature of the required change.

**Notebooks:**

| Notebook | Change Required | Effort |
|---|---|---|
| `nb_silver_sales_orders` | Add `fiscal_quarter` derivation logic using fiscal calendar business rule | Small -- single column addition with deterministic logic |
| `nb_gold_sales_facts` | Add `fiscal_quarter` to SELECT list and pass through to gold table | Small -- column pass-through only |

**Tables:**

| Table | Change Required | Breaking? |
|---|---|---|
| `lh_contoso_silver.orders` | Add column `fiscal_quarter` (STRING, NOT NULL) | Non-breaking -- additive column; existing consumers unaffected unless they use `SELECT *` with strict schema validation |
| `lh_contoso_gold.fact_sales` | Add column `fiscal_quarter` (STRING, NOT NULL) | Non-breaking -- additive column |

**Semantic Models:**

| Model | Change Required | User Impact |
|---|---|---|
| `sm_contoso_sales` | Add `fiscal_quarter` as dimension column; no measure changes | Positive -- new slicing capability available to report users |

**Data Contracts:**

| Contract | Change Required |
|---|---|
| `data_contract_silver_orders` | Add `fiscal_quarter` column definition |
| `data_contract_gold_fact_sales` | Add `fiscal_quarter` column definition |

**Pipelines:**

| Pipeline | Change Required |
|---|---|
| No pipeline changes required | The existing pipeline orchestration (`pl_sales_orchestrate_full`) will execute the updated notebooks without modification |

---

## Risk Assessment

| # | Risk | Likelihood (Low/Med/High) | Impact (Low/Med/High) | Mitigation |
|---|---|---|---|---|
| 1 | Fiscal calendar business rule is incorrect, producing wrong quarter assignments | Low -- rule was provided and validated by finance steward | High -- incorrect fiscal quarters would cause wrong reporting | Validate fiscal quarter derivation against a sample of 100 orders with known fiscal quarters before deploying to production |
| 2 | Historical data does not get backfilled, creating null `fiscal_quarter` values for pre-change records | Medium -- backfill step could be missed during deployment | Medium -- reports filtering on fiscal quarter would exclude historical data | Include a backfill step in the deployment plan; verify zero nulls via DQ rule after backfill |
| 3 | Downstream reports using `SELECT *` break due to unexpected column | Low -- semantic model uses explicit column binding | Low -- additive change; breakage limited to unmanaged ad-hoc queries | Communicate the schema change to all report developers via the change notification |

---

## Blast Radius Classification

| Classification | Definition | This Change |
|---|---|---|
| Isolated | Affects a single artifact with no downstream dependencies | No |
| Contained | Affects multiple artifacts within a single domain | **Yes -- affects 2 notebooks, 2 tables, 1 semantic model, 2 contracts, all within the sales domain** |
| Widespread | Affects artifacts across multiple domains | No |
| Critical | Affects multiple customers or tenant-level configuration | No |

**Blast Radius: Contained** -- all affected assets are within the sales domain for a single customer.

---

## Approval Implication

Based on the blast radius and change type, determine the approval requirements per `/policies/approval-matrix.md`.

| Factor | Assessment |
|---|---|
| Schema-breaking change? | No -- this is an additive column change |
| Security-scoped change? | No -- no permission or classification changes required |
| Data deletion involved? | No -- no data is removed |
| Cross-customer impact? | No -- single customer scope |
| Risk triggers fired? | No risk triggers -- standard approval path applies |
| Required Approval Level | Dev: auto-progress / Test: notification only / Prod: explicit human approval |

---

## Recommendations

Summarize the recommended approach based on the analysis.

1. **Proceed with the change** -- blast radius is contained, no breaking changes, and the risk profile is manageable with the stated mitigations.
2. **Deploy sequence**: Update silver notebook > update gold notebook > update data contracts > update semantic model > run backfill > verify via DQ rules > update documentation.
3. **Pre-deployment validation**: Validate fiscal quarter derivation on sample data before production deployment.
4. **Post-deployment verification**: Run G3 data validation gate on both `silver.orders` and `gold.fact_sales` to confirm schema correctness and zero null values on `fiscal_quarter`.
