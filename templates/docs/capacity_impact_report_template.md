# Capacity Impact Report

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the assessor           |
| Date         | Date of assessment (YYYY-MM-DD)    |
| Status       | Draft / In Review / Approved        |

---

## Report Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Release ID     | The release manifest being assessed, e.g., `RM-2026-0042` |
| Request ID     | The parent request, e.g., `REQ-2026-0042` |
| Customer       | Customer name, e.g., "Contoso" |
| Assessed By    | Name of the engineer or analyst who performed the assessment |
| Assessment Date | Date of assessment (YYYY-MM-DD) |
| Environment    | Target environment: dev, test, or prod |

---

## Baseline Metrics

Capture the current capacity state before the release is deployed. These values serve as the comparison point for projected impact.

| Metric | Current Value | Source | Captured At |
|--------|---------------|--------|-------------|
| Fabric SKU | Current capacity SKU, e.g., F64 | Fabric Admin Portal — Capacity Settings | 2026-03-25 |
| Average CU Utilization (7-day) | Average compute unit utilization over the past 7 days, e.g., 42.5% | Capacity Metrics App — CU Utilization chart | 2026-03-25 |
| Peak CU Utilization (7-day) | Highest CU utilization in the past 7 days, e.g., 78.3% | Capacity Metrics App — CU Utilization chart | 2026-03-25 |
| Total Storage Consumed | Total Lakehouse and Warehouse storage, e.g., 128.7 GB | Fabric Admin Portal — Storage metrics | 2026-03-25 |
| Storage Allocation | Total storage quota for the capacity, e.g., 1 TB | Fabric Admin Portal — Capacity Settings | 2026-03-25 |
| Active Pipeline Count | Number of pipelines currently scheduled, e.g., 12 | Workspace — Pipeline list | 2026-03-25 |
| Active Semantic Model Refreshes | Number of scheduled semantic model refreshes, e.g., 3 | Workspace — Semantic model refresh schedules | 2026-03-25 |

---

## Projected Impact

Estimate the resource impact of deploying this release based on the artifacts included in the manifest.

| Impact Dimension | Estimated Change | Calculation Basis | Confidence |
|-----------------|------------------|-------------------|------------|
| CU Increase (steady state) | Estimated increase in average CU utilization, e.g., +5.2 percentage points (42.5% -> 47.7%) | Based on 2 new notebooks processing ~50K rows each daily, benchmarked against existing similar notebooks | Medium — based on analogy with existing workloads; actual may vary |
| CU Increase (peak) | Estimated peak CU increase if new workloads overlap with existing peaks, e.g., +8.1 percentage points (78.3% -> 86.4%) | Worst case: new pipeline window overlaps with existing nightly batch | Medium |
| Storage Delta | Estimated additional storage, e.g., +12.3 GB | 2 new Delta tables at estimated 5 GB each + 2.3 GB for version history and checkpoint files | High — based on source data volume analysis |
| Semantic Model Impact | Estimated refresh time increase, e.g., +3 minutes per refresh | New model has 2 additional tables totaling ~500K rows | Medium |
| Pipeline Duration Impact | Estimated increase in total pipeline wall-clock time, e.g., +8 minutes per daily run | 2 new notebook activities in sequence, each estimated at 4 minutes based on data volume | Medium |

---

## Risk Assessment

Evaluate the capacity risks introduced by this release across performance and cost dimensions.

| Risk Dimension | Risk Level | Assessment | Mitigation |
|----------------|-----------|------------|------------|
| Performance — CU headroom | Rate as low / medium / high / critical based on projected peak CU vs. available capacity. Example: Low — projected peak of 86.4% leaves 13.6% headroom, above the 10% minimum threshold. | Projected peak CU utilization remains below the 90% warning threshold. | Schedule new workloads outside the existing peak window (02:00–03:00 UTC) to avoid overlap. |
| Performance — Throttling risk | Rate based on whether projected utilization could trigger Fabric smoothing/throttling. Example: Low — no sustained >100% CU utilization expected. | Fabric smoothing activates at sustained >100% CU utilization over a 5-minute window. Current projection stays well below this. | Monitor actual CU utilization for the first 3 days post-deployment; alert if any 5-minute window exceeds 95%. |
| Cost — Storage | Rate based on storage consumption relative to allocation. Example: Low — 141 GB of 1 TB (14.1% utilized after release). | Storage remains well within allocation. No cost increase expected. | Review storage monthly; consider data retention policies if growth rate exceeds projections. |
| Cost — SKU adequacy | Rate based on whether the current SKU can sustain the new workload long-term. Example: Low — F64 has sufficient capacity for the next 6 months at projected growth rates. | Current SKU can absorb this release and estimated 2.5% monthly growth for at least 6 months before reassessment is needed. | Re-assess SKU adequacy at the next quarterly review or if monthly growth exceeds 5%. |
| Capacity Headroom | Available headroom after deployment expressed as a percentage. Example: 13.6% CU headroom, 85.9% storage headroom. | Sufficient headroom for additional workloads if needed. | Maintain minimum 10% CU headroom and 20% storage headroom as operating thresholds. |

---

## Recommendations

Provide actionable recommendations based on the assessment. Address both immediate deployment decisions and longer-term capacity planning.

| # | Category | Recommendation | Priority | Timeline |
|---|----------|----------------|----------|----------|
| 1 | Scheduling | Schedule new notebook activities to run at 04:00 UTC, after the existing nightly batch completes at 03:00 UTC, to avoid peak overlap | High | Before deployment |
| 2 | Monitoring | Set up a 3-day post-deployment CU utilization watch with alerts at 90% peak threshold | High | During deployment |
| 3 | Optimization | Consider enabling V-Order on the new Delta tables to reduce read-time CU consumption by an estimated 15–20% | Medium | Within 2 weeks post-deployment |
| 4 | Scaling | No SKU scaling required at this time. Re-assess at the quarterly review on 2026-06-01 or if two additional releases of similar size are planned within the next quarter. | Low | Next quarterly review |

---

## Approval Record

| Field          | Value                              |
|----------------|-------------------------------------|
| Assessment Approved By | Name and role of the approver, e.g., "A. Chen, Senior Engineer" |
| Approved At    | Approval timestamp (YYYY-MM-DD HH:MM UTC) |
| Decision       | Approved for deployment / Approved with conditions / Deferred pending capacity change |
| Conditions     | Any conditions attached to approval, e.g., "Deploy only after scheduling adjustment in Recommendation #1 is implemented" |
| Notes          | Additional approver comments |
