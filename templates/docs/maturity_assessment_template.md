# Quarterly Maturity Assessment

> Periodic assessment of a customer engagement's data platform maturity across nine capability dimensions. Results inform service-level recommendations, identify improvement opportunities, and track progress over time.

---

## Document Control

| Field | Value |
|---|---|
| Version | e.g., 1.0 |
| Assessor | Full name of the person conducting the assessment |
| Date | Date of assessment (YYYY-MM-DD) |
| Status | Draft / In Review / Final |

---

## Assessment Header

| Field | Value |
|---|---|
| Customer | Customer name, e.g., "Contoso" |
| Assessment Period | Quarter being assessed, e.g., "Q1 2026 (January - March)" |
| Previous Assessment | Reference to the prior assessment, e.g., "Q4 2025 assessment, dated 2025-12-20" |
| Engagement Duration | Total engagement duration at time of assessment, e.g., "6 months" |
| Assessed By | Name and role of the assessor |
| Review Date | Date the assessment was reviewed with the customer |

---

## Capability Assessment

Each capability is rated on a 1-5 maturity scale. The rating is based on observable evidence, not aspiration.

**Maturity Scale:**
- **1 -- Initial**: Ad hoc, undocumented, dependent on individual knowledge. No repeatable processes.
- **2 -- Developing**: Basic processes in place but inconsistently applied. Some documentation exists.
- **3 -- Defined**: Standardized processes documented and followed. Roles assigned. Metrics collected.
- **4 -- Managed**: Processes measured and controlled. Proactive issue detection. Continuous improvement cycle active.
- **5 -- Optimizing**: Automated governance. Self-healing pipelines. Predictive quality management. Industry-leading practices.

| # | Capability | Current Level | Previous Level | Change | Key Metrics | Evidence |
|---|---|---|---|---|---|---|
| 1 | Data Ingestion | Rate 1-5 based on reliability, coverage, and automation of source-to-bronze data flows | Prior quarter rating for trend | +1 / 0 / -1 | Pipeline success rate (target: >99%); mean time to detect ingestion failure (target: <15 min); source entity coverage (% of contracted sources actively ingested) | Cite specific pipeline logs, success rates, and failure counts for the assessment period |
| 2 | Data Transformation | Rate 1-5 based on correctness, performance, and maintainability of bronze-to-silver-to-gold logic | Prior rating | Change | Business rule implementation completeness (% of approved rules coded and tested); transformation error rate; silver-to-gold processing time | Cite DQ results, business rule workbook completion, and processing time trends |
| 3 | Data Quality | Rate 1-5 based on DQ rule coverage, monitoring, and remediation processes | Prior rating | Change | DQ rule count per entity (target: >= 3 rules per silver entity); DQ pass rate (target: >98%); mean time to remediate DQ failures | Cite DQ rule workbook, quality report results, and incident records |
| 4 | Data Governance | Rate 1-5 based on classification, stewardship, glossary, and contract completeness | Prior rating | Change | % of entities with assigned stewards; % of entities with approved data contracts; % of glossary terms approved; classification register completeness | Cite stewardship register, contract signoff tracker, glossary approval status |
| 5 | Semantic Modeling | Rate 1-5 based on model design quality, DAX performance, and user adoption | Prior rating | Change | Semantic model refresh success rate; average DAX query response time (target: <3 sec for 95th percentile); report user count and engagement frequency | Cite model refresh logs, performance traces, and usage analytics |
| 6 | Security and Access Control | Rate 1-5 based on access governance, classification enforcement, and audit compliance | Prior rating | Change | % of Confidential/Restricted entities with RLS applied; access review completion rate; days since last access recertification | Cite access evidence documents, classification register, audit logs |
| 7 | Change Management | Rate 1-5 based on change control processes, impact analysis discipline, and rollback readiness | Prior rating | Change | % of changes with impact analysis completed before deployment; rollback success rate; change-related incident count | Cite impact analysis reports, change request history, incident records |
| 8 | Observability | Rate 1-5 based on logging, monitoring, alerting, and operational visibility | Prior rating | Change | % of pipelines with automated failure alerting; mean time to detect operational issues; control metadata completeness | Cite alert configurations, monitoring dashboard coverage, control lakehouse data |
| 9 | Documentation | Rate 1-5 based on documentation completeness, currency, and accessibility | Prior rating | Change | % of artifacts with up-to-date documentation per complexity tier; documentation review cycle adherence; gap count from G4 gate results | Cite G4 gate results, documentation inventory, last review dates |

---

## Level Change Recommendations

For each capability where a level change is recommended (either because the current level has been sustainably achieved and the next level is attainable, or because a regression has occurred), provide a specific recommendation.

| Capability | Current | Target | Recommendation | Investment Required | Timeline |
|---|---|---|---|---|---|
| Data Quality | e.g., 2 | 3 | Implement automated DQ monitoring dashboard; establish monthly DQ review cadence with domain stewards; add DQ rules for all gold-layer entities (currently only silver is covered) | Medium -- 2-3 weeks of engineering effort plus steward training | Next quarter |
| Observability | e.g., 2 | 3 | Deploy automated alerting for all production pipelines (currently only 60% covered); add semantic model refresh monitoring; implement daily control metadata freshness checks | Small -- 1 week of engineering effort | Current quarter |

---

## Service Implications

Based on the assessment results, describe how the maturity levels affect the service delivery model.

| Maturity Band | Service Model | Applies To This Customer? |
|---|---|---|
| Mostly Level 1-2 | Active build and remediation: high-touch delivery with frequent check-ins; agent operates in Bootstrap Mode for new capability areas; significant hands-on effort required | Yes / No -- list which capabilities fall in this band |
| Mostly Level 3 | Steady-state operations: standardized delivery; agent operates in Live Delivery Mode; focus shifts from building to optimizing and monitoring | Yes / No -- list which capabilities |
| Mostly Level 4-5 | Advisory and optimization: light-touch engagement; focus on advanced analytics, self-service enablement, and continuous improvement coaching | Yes / No -- list which capabilities |

---

## Action Items

Concrete actions resulting from this assessment. Each item must have an owner, due date, and link to the capability it addresses.

| # | Action | Capability | Owner | Due Date | Priority | Status |
|---|---|---|---|---|---|---|
| 1 | Implement automated DQ monitoring dashboard for the sales domain | Data Quality | K. Lee | 2026-04-30 | High | Planned |
| 2 | Complete stewardship assignments for finance domain (currently unassigned) | Data Governance | A. Chen | 2026-04-15 | High | In Progress |
| 3 | Add pipeline failure alerting for the 4 unmonitored pipelines | Observability | K. Lee | 2026-04-10 | Medium | Planned |
| 4 | Conduct first access recertification review with customer IT | Security | A. Chen | 2026-04-20 | Medium | Planned |
| 5 | Update SDD to reflect Q1 architecture changes (3 new notebooks, 1 new pipeline) | Documentation | K. Lee | 2026-04-05 | Low | Planned |

---

## Trend Analysis

Compare capability levels across assessment periods to identify trajectories and areas of concern.

| Capability | Q3 2025 | Q4 2025 | Q1 2026 | Trend | Commentary |
|---|---|---|---|---|---|
| Data Ingestion | 1 | 2 | 3 | Improving | Pipeline reliability has improved significantly since automated alerting was added in Q4 |
| Data Transformation | 1 | 2 | 2 | Stable | Business rule implementation is on track but not yet complete enough to justify Level 3 |
| Data Quality | 1 | 1 | 2 | Improving | DQ rules were added for silver-layer entities in Q1; gold-layer coverage still needed |
| Data Governance | N/A | 1 | 2 | Improving | Stewardship assignments and data contracts established in Q1; glossary in progress |
| Semantic Modeling | N/A | 1 | 2 | Improving | First semantic model deployed in Q4; DAX performance optimized in Q1 |
| Security | 1 | 2 | 2 | Stable | Classification register complete; access recertification not yet established |
| Change Management | N/A | 1 | 2 | Improving | Impact analysis process introduced in Q1; not yet consistently applied |
| Observability | 1 | 1 | 2 | Improving | Control metadata lakehouse operational; alerting coverage still incomplete |
| Documentation | 1 | 2 | 2 | Stable | Documentation exists for most artifacts; currency and review cycle not yet established |

**Overall Maturity Score**: Sum of all capability levels divided by number of capabilities (maximum 5.0). Example: 19/9 = 2.1 -- Developing stage overall.
