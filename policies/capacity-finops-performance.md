# Capacity, FinOps, and Performance Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All Microsoft Fabric capacity consumption, cost management, and performance optimization across customer engagements.

---

## 1. Purpose

This policy defines the standards for capacity baseline capture, budget-aware delivery, performance gate enforcement, optimization practices, and cost reporting. It ensures that every delivery is economically responsible, performance-aware, and transparent in its resource consumption.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Capacity Unit (CU) | The standard billing unit for Microsoft Fabric compute consumption |
| Baseline | A documented measurement of resource consumption and execution time for a defined workload under normal conditions |
| Performance Gate | A threshold that must be met before an artefact can be promoted to a higher environment |
| FinOps | The practice of bringing financial accountability to cloud resource consumption |
| Burst | Temporary consumption exceeding the allocated capacity, subject to throttling or surcharge |
| Cost Envelope | The maximum acceptable cost for a defined scope of work within a billing period |

---

## 3. Baseline Capture

### 3.1 When Baselines Are Captured

Baselines must be captured at the following points:

| Event | Baseline Type |
|---|---|
| Initial deployment to test | First execution baseline |
| Promotion to production | Production baseline |
| After any schema change | Updated baseline |
| After any transformation logic change | Updated baseline |
| Quarterly performance review | Trend baseline |

### 3.2 Baseline Metrics

Each baseline captures the following metrics:

| Metric | Unit | Capture Method |
|---|---|---|
| Execution duration | Seconds | Pipeline/notebook activity duration |
| CU consumption | Capacity units | Fabric capacity metrics API |
| Peak memory usage | Gigabytes | Spark session metrics |
| Data volume processed | Rows and bytes | Read/write counters in notebook output |
| Shuffle data volume | Bytes | Spark stage metrics |
| Stage count and duration | Count and seconds | Spark job DAG analysis |
| Output row count | Rows | Target table row count delta |

### 3.3 Baseline Storage

Baselines are stored in the customer's context directory:

```
customers/{customer}/baselines/
  ├── {artefact_name}_baseline_{date}.yaml
  └── ...
```

Each baseline file includes the metrics above plus the artefact version, environment stage, data volume at time of capture, and any relevant environmental factors (capacity SKU, concurrent workloads).

### 3.4 Baseline Comparison

When a new baseline is captured, it is compared against the previous baseline:

| Deviation | Classification | Action |
|---|---|---|
| Less than 10% increase | Normal variance | Log only |
| 10-25% increase | Warning | Investigate root cause; document finding |
| 25-50% increase | Performance regression | Mandatory optimization review before promotion |
| Greater than 50% increase | Critical regression | Block promotion; require remediation |

Decreases in resource consumption are logged as improvements and noted in the delivery report.

---

## 4. Budget Awareness

### 4.1 Cost Envelope Definition

Every customer engagement defines a cost envelope in the customer context file:

```yaml
capacity:
  sku: F64
  monthly_cu_budget: 50000
  burst_allowance_percent: 15
  alert_threshold_percent: 80
```

### 4.2 Budget Monitoring

The system monitors capacity consumption against the cost envelope:

| Threshold | Action |
|---|---|
| 60% of monthly budget consumed | Informational log entry |
| 80% of monthly budget consumed | Warning notification to delivery lead |
| 90% of monthly budget consumed | Alert to delivery lead and customer stakeholder |
| 100% of monthly budget consumed | Escalation per `/policies/approval-matrix.md`; non-essential workloads paused |
| Burst allowance exceeded | Critical alert; all non-critical processing suspended |

### 4.3 Cost Attribution

All capacity consumption is attributed to specific artefacts and customers:

| Attribution Level | Granularity |
|---|---|
| Customer | Total CU consumption per customer per billing period |
| Workspace | CU consumption per workspace |
| Artefact | CU consumption per notebook, pipeline, or dataflow |
| Layer | CU consumption per processing layer (bronze, silver, gold) |

Cost attribution data is used for reporting, optimization targeting, and customer billing reconciliation.

### 4.4 Budget Overrun Procedure

If a customer engagement exceeds its cost envelope:

1. All non-essential workloads are paused immediately.
2. The delivery lead is notified within 1 hour.
3. A cost analysis report is generated identifying the top consumers.
4. Optimization recommendations are prepared within 2 business days.
5. Customer stakeholder is notified with the analysis and recommendations.
6. A revised cost envelope is agreed upon or optimization is implemented before workloads resume.
7. The overrun event is recorded and reviewed in the next post-delivery learning cycle per `/policies/post-delivery-learning.md`.

---

## 5. Performance Gates

### 5.1 Gate Definitions

Performance gates are enforced at quality gate G3 per `/policies/quality-gates.md`:

| Gate | Threshold | Measurement |
|---|---|---|
| Notebook execution time | Must not exceed 2x the established baseline | Wall-clock duration from start to completion |
| Pipeline end-to-end duration | Must not exceed 1.5x the established baseline | Total pipeline duration including all activities |
| CU consumption per run | Must not exceed 1.25x the established baseline | Total CU consumed during execution |
| Memory utilisation | Must not exceed 85% of available memory | Peak memory during Spark session |
| Data freshness SLA | Must meet the SLA defined in the data contract | Time from source extraction to target availability |

### 5.2 Gate Failure Response

When a performance gate fails:

1. The work item transitions to `qa_failed` state.
2. The failure is logged with the observed value, threshold, and baseline reference.
3. Optimization review is mandatory before re-attempting promotion.
4. The root cause must be documented (data volume growth, inefficient transformation, resource contention).
5. After optimization, a new baseline is captured and the gate is re-evaluated.

### 5.3 Baseline Exemptions

In limited cases, a baseline may be updated without triggering a failure:

| Exemption | Condition | Approval |
|---|---|---|
| Expected data growth | Data volume has grown as planned; consumption scales linearly | Delivery lead approval |
| Platform change | Fabric platform update changes resource consumption characteristics | Knowledge refresh confirms expected behaviour |
| Capacity SKU change | Customer upgrades or downgrades capacity | Cost envelope updated accordingly |

All exemptions must be documented with justification and approved per `/policies/approval-matrix.md`.

---

## 6. Optimization Practices

### 6.1 Optimization Targets

Optimization efforts are prioritised by impact:

| Priority | Target | Typical Actions |
|---|---|---|
| 1 | Highest CU consumers | Partition optimization, predicate pushdown, broadcast join tuning |
| 2 | Longest-running artefacts | Step elimination, parallelisation, incremental processing |
| 3 | Most frequently executed | Schedule consolidation, caching, materialised views |
| 4 | Memory-intensive operations | Spill reduction, partition sizing, column pruning |

### 6.2 Optimization Techniques

| Technique | When to Apply | Expected Impact |
|---|---|---|
| Partition pruning | Large tables scanned with date/region filters | 30-70% CU reduction |
| V-Order optimization | Delta tables with frequent analytical queries | 10-30% read performance improvement |
| Broadcast join | Small dimension tables joined with large fact tables | 20-50% shuffle reduction |
| Incremental processing | Full-load notebooks processing growing datasets | 50-90% CU reduction after initial load |
| Column pruning | Notebooks selecting all columns when only subset needed | 10-40% I/O reduction |
| Cache utilisation | Repeatedly accessed reference data | 20-60% CU reduction for repeat queries |

### 6.3 Optimization Review Cadence

| Cadence | Scope | Trigger |
|---|---|---|
| Per promotion | Artefacts being promoted | Performance gate evaluation |
| Monthly | Top 5 consumers per customer | Budget monitoring report |
| Quarterly | All active customer engagements | Quarterly performance review |

---

## 7. Cost Reporting

### 7.1 Report Contents

Monthly cost reports include:

| Section | Contents |
|---|---|
| Summary | Total CU consumption, budget utilisation percentage, trend vs. prior month |
| Customer breakdown | CU consumption per customer with budget comparison |
| Artefact detail | Top 10 consumers per customer with baseline comparison |
| Optimization recommendations | Identified opportunities with estimated savings |
| Anomaly detection | Unusual consumption patterns with investigation status |
| Forecast | Projected consumption for next month based on trends |

### 7.2 Report Distribution

| Audience | Report Level | Frequency |
|---|---|---|
| Delivery team | Full detail | Monthly |
| Customer stakeholder | Customer summary | Monthly |
| Platform team | Cross-customer summary | Monthly |
| Finance | Billing reconciliation | Monthly |

### 7.3 Report Retention

Cost reports are retained for the duration of the customer engagement plus 12 months for audit purposes.

---

## 8. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/quality-gates.md` | Reference | Performance gates enforced at G3 |
| `/policies/approval-matrix.md` | Reference | Budget overrun escalation and baseline exemption approval |
| `/policies/data-contracts-and-drift.md` | Reference | Freshness SLA from data contracts |
| `/policies/post-delivery-learning.md` | Reference | Overrun events feed learning loop |
| `/policies/cicd-promotion-rehydration.md` | Reference | Baseline capture at promotion points |
| `/policies/observability.md` | Reference | Monitoring instrumentation for metrics capture |
| `/policies/change-impact-blast-radius.md` | Reference | Schema changes trigger baseline recapture |

---

## 9. Relationship to Core Blueprint

This policy extends the **Quality Gates G3** principle of the core blueprint. The core blueprint establishes that data validation includes performance and resource consumption checks. This policy provides the baseline capture methodology, performance gate thresholds, budget awareness framework, and optimization practices that make performance validation concrete and actionable.

FinOps practices ensure that the AI Fabric Dev Team delivers solutions that are not only technically correct but economically sustainable. Every CU consumed is attributed, monitored, and optimised.

---

## 10. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
