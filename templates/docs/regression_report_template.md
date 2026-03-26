# Regression Report

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the analyst            |
| Date         | Date of report generation (YYYY-MM-DD) |
| Status       | Draft / In Review / Final           |

---

## Report Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Report ID      | Unique regression report identifier, e.g., `REG-RPT-2026-0042-001` |
| Request ID     | The parent request being validated, e.g., `REQ-2026-0042` |
| Customer       | Customer name, e.g., "Contoso" |
| Baseline Ref   | Path or table reference to the baseline dataset, e.g., `lh_contoso_control.regression_baseline_20260320` |
| Executed At    | ISO-8601 timestamp of regression run, e.g., `2026-03-25T11:00:00Z` |
| Executed By    | Who or what ran the regression, e.g., "nb_regression_runner (automated)" |
| Comparison Mode | Whether all data was compared or a sample: `full` or `sample` (with sample size) |

---

## Baseline Summary

Describe when and how the baseline was captured to establish the point of comparison.

| Field | Value |
|-------|-------|
| Baseline Captured At | ISO-8601 timestamp of baseline capture, e.g., `2026-03-20T02:30:00Z` |
| Baseline Source | How the baseline was created, e.g., "Snapshot of production data after successful G3 gate pass for release RM-2026-0038" |
| Entities Covered | Number of entities included in the baseline, e.g., 8 |
| Entity List | List of entities: `silver.orders`, `silver.order_lines`, `silver.dim_customer`, `silver.dim_product`, `gold.fact_sales`, `gold.dim_customer`, `gold.dim_date`, `gold.fact_sales_quarterly` |
| Metrics Per Entity | Types of metrics captured per entity, e.g., "row_count, column_count, null_rate per column, key_distribution_top10, row_checksum" |
| Total Metric Count | Total number of individual metric values in the baseline, e.g., 156 (8 entities x ~20 metrics each) |

---

## Comparison Results

The regression runner compares each metric from the baseline against the current state. Deviations are classified using configurable tolerance thresholds (default: 5%).

| Entity | Metric | Baseline Value | Current Value | Deviation % | Classification |
|--------|--------|---------------|---------------|-------------|----------------|
| silver.orders | row_count | 1,500,000 | 1,512,000 | +0.8% | Match (within tolerance) |
| silver.orders | column_count | 8 | 8 | 0.0% | Match |
| silver.orders | null_rate_net_value | 0.003 | 0.0028 | -6.7% | Improvement (null rate decreased) |
| silver.orders | null_rate_order_date | 0.0 | 0.0 | 0.0% | Match |
| silver.orders | checksum | `a1b2c3...` | `d4e5f6...` | N/A (different) | Acceptable Deviation (row count changed, checksum expected to differ) |
| silver.dim_customer | row_count | 45,000 | 45,120 | +0.27% | Match |
| silver.dim_customer | null_rate_email | 0.05 | 0.12 | +140% | Regression (null rate more than doubled) |
| gold.fact_sales | row_count | 1,480,000 | 1,492,500 | +0.84% | Match |
| gold.fact_sales | null_rate_net_value_usd | 0.002 | 0.002 | 0.0% | Match |

**Classification Legend:**
- **Match**: Deviation is 0% or within the configured tolerance (default +/- 5%). No action required.
- **Acceptable Deviation**: Deviation is outside tolerance but is expected and explainable (e.g., row count increased due to new data, checksum differs because data changed). Document the explanation.
- **Regression**: Deviation is outside tolerance and represents a degradation (e.g., higher null rates, fewer rows than expected, missing columns). Requires investigation and resolution.
- **Improvement**: Deviation is outside tolerance but represents a positive change (e.g., lower null rates, better data completeness). Document but no corrective action required.

---

## Regression Details

For each metric classified as **Regression**, provide a detailed analysis and recommended action.

| Entity | Metric | Baseline | Current | Deviation | Analysis | Recommended Action |
|--------|--------|----------|---------|-----------|----------|-------------------|
| silver.dim_customer | null_rate_email | 0.05 (5%) | 0.12 (12%) | +140% | Email null rate has more than doubled. Investigation shows that the new batch of customer records from the CRM source system (synced on 2026-03-24) contained 3,200 records with null email addresses. These appear to be B2B accounts where individual email is not collected. | Confirm with the data steward (T. Williams) whether null emails for B2B accounts are expected. If expected, update the data contract null threshold for `email` from 5% to 15% and reclassify as Acceptable Deviation. If unexpected, investigate the CRM sync process. |

---

## Performance Comparison

Compare execution durations between the baseline capture and the current regression run to detect performance regressions.

| Operation | Baseline Duration (seconds) | Current Duration (seconds) | Change | Classification |
|-----------|---------------------------|---------------------------|--------|----------------|
| silver.orders — full table read | 12.3 | 13.1 | +6.5% | Acceptable Deviation — within normal variance for Spark job scheduling |
| silver.dim_customer — full table read | 2.1 | 2.0 | -4.8% | Match |
| gold.fact_sales — full table read | 18.7 | 19.2 | +2.7% | Match |
| Total regression run duration | 180 | 195 | +8.3% | Acceptable Deviation — additional data volume contributes to longer reads |

---

## Overall Result

| Field | Value |
|-------|-------|
| Overall Result | **Pass** / **Pass with Deviations** / **Fail** |
| Result Justification | State the basis for the overall result. Example: "Pass with Deviations — 1 regression detected (dim_customer.null_rate_email) which is under investigation. All other metrics are within tolerance. The regression is a data quality issue, not a code regression, and does not block the release." |
| Total Metrics Compared | e.g., 156 |
| Matches | e.g., 148 (94.9%) |
| Acceptable Deviations | e.g., 6 (3.8%) |
| Regressions | e.g., 1 (0.6%) |
| Improvements | e.g., 1 (0.6%) |
| Blocking Regressions | Count of regressions that block the release, e.g., 0 |

---

## Notes

Record any observations, context, or follow-up actions related to this regression run.

| # | Note |
|---|------|
| 1 | Baseline was captured 5 days ago. A newer baseline should be captured after the dim_customer null rate issue is resolved. |
| 2 | Performance metrics show no significant degradation; all duration changes are within normal Spark scheduling variance. |
| 3 | Next regression run should be executed after the data steward confirms the expected null rate threshold for dim_customer.email. |
