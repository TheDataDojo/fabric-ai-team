# Compliance and Governance Controls Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All data handled within customer engagements, including classification, sensitivity controls, stewardship assignments, and access evidence requirements.

---

## 1. Purpose

This policy defines the four-tier data classification model, the sensitivity controls applied at each tier, the data stewardship framework, and the access evidence requirements. It ensures that all data handled by the AI Fabric Dev Team is classified, protected, and governed according to its sensitivity and the customer's regulatory obligations.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Data Classification | The process of categorising data based on its sensitivity and the impact of unauthorised disclosure |
| Sensitivity Tier | One of four levels (public, internal, confidential, restricted) assigned to data based on classification |
| Data Steward | The person accountable for the classification, quality, and governance of a specific data domain |
| Access Evidence | Documentation proving that access to data was appropriately authorised, granted, and reviewed |
| Governance Control | A policy, procedure, or technical mechanism that enforces data protection requirements |
| Data Lineage | The traceable path of data from source through transformation to consumption |

---

## 3. Four-Tier Classification Model

### 3.1 Tier 1 — Public

**Definition:** Data that is intentionally made available to the general public or whose disclosure would have no adverse impact.

**Examples:**
- Published product catalogues
- Public pricing information
- Marketing content
- Publicly available reference data

**Controls:**
| Control Area | Requirement |
|---|---|
| Storage | Standard lakehouse storage; no additional encryption beyond platform default |
| Access | No access restrictions beyond workspace membership |
| Logging | Standard activity logging |
| Retention | Per customer retention policy; default 12 months |
| Transmission | No restrictions on transmission method |
| Development use | May be used freely in dev and test environments |

### 3.2 Tier 2 — Internal

**Definition:** Data intended for use within the customer's organisation that is not meant for public disclosure. Unauthorised disclosure could cause minor business impact.

**Examples:**
- Internal operational reports
- Non-sensitive business metrics
- Organisational structure data
- Internal process documentation

**Controls:**
| Control Area | Requirement |
|---|---|
| Storage | Standard lakehouse storage with platform encryption at rest |
| Access | Workspace membership required; role-based access within workspace |
| Logging | Standard activity logging with access audit trail |
| Retention | Per customer retention policy; default 24 months |
| Transmission | Encrypted in transit (platform default) |
| Development use | May use representative samples in dev/test; full datasets restricted to test/prod |

### 3.3 Tier 3 — Confidential

**Definition:** Sensitive business data whose unauthorised disclosure could cause significant business, financial, or reputational impact.

**Examples:**
- Financial records and forecasts
- Customer transaction data
- Employee compensation data
- Contractual terms and pricing
- Strategic planning data

**Controls:**
| Control Area | Requirement |
|---|---|
| Storage | Dedicated lakehouse with customer isolation enforced per `/policies/security-and-governance.md` |
| Access | Named user access only; no group-based access for write operations |
| Logging | Enhanced logging with user identity, action, timestamp, and data scope |
| Retention | Per customer retention policy with mandatory minimum; default 36 months |
| Transmission | Encrypted in transit; no email transmission of raw data |
| Development use | Synthetic or anonymised data only in dev; masked data in test; full data only in prod |
| Additional | Data masking required in all non-production environments |

### 3.4 Tier 4 — Restricted

**Definition:** Highly sensitive data subject to regulatory requirements (GDPR, HIPAA, PCI-DSS, etc.) or whose unauthorised disclosure could cause severe legal, financial, or safety consequences.

**Examples:**
- Personally identifiable information (PII)
- Protected health information (PHI)
- Payment card data
- Authentication credentials
- Government-issued identifiers

**Controls:**
| Control Area | Requirement |
|---|---|
| Storage | Isolated lakehouse with additional encryption; column-level sensitivity labels applied |
| Access | Named user access with explicit justification; time-limited access grants |
| Logging | Full audit logging with tamper-evident storage; access alerts for unusual patterns |
| Retention | Per regulatory requirement; mandatory data purge procedures documented |
| Transmission | Encrypted end-to-end; no transmission outside approved channels |
| Development use | Synthetic data only in dev and test; no production data in non-production environments |
| Additional | Data loss prevention (DLP) policies applied; tokenisation or pseudonymisation required where feasible |
| Regulatory | Compliance with applicable regulations documented in customer context file |

---

## 4. Classification Procedure

### 4.1 Initial Classification

1. During customer onboarding per `/policies/customer-onboarding.md`, all data sources are inventoried.
2. Each data source is assessed against the four-tier definitions.
3. Classification is assigned at the column level for mixed-sensitivity tables.
4. The classification is recorded in the customer context file under `data_classification`.
5. The data steward reviews and approves the classification.

### 4.2 Column-Level Tagging

For tables containing columns at different sensitivity tiers:

| Approach | When Used |
|---|---|
| Column masking | Confidential columns in an otherwise internal table |
| Table splitting | Restricted columns separated into a dedicated restricted-access table |
| View-based access | Views created to expose only the columns appropriate for the consumer's access level |

### 4.3 Reclassification

Classification may change when:
- Business context changes (e.g., data becomes publicly available).
- Regulatory requirements change.
- Customer requests reclassification with documented justification.
- Post-delivery review identifies incorrect initial classification.

Reclassification follows the change request workflow per `/workflows/change-request.md` and requires data steward approval.

---

## 5. Sensitivity Controls Matrix

| Control | Public | Internal | Confidential | Restricted |
|---|---|---|---|---|
| Platform encryption at rest | Yes | Yes | Yes | Yes |
| Additional encryption | No | No | Recommended | Mandatory |
| Column-level labels | No | No | Yes | Yes |
| Access audit trail | Basic | Standard | Enhanced | Full |
| Data masking in non-prod | No | No | Yes | Yes (synthetic only) |
| DLP policies | No | No | No | Yes |
| Retention enforcement | Default | Default | Mandatory minimum | Regulatory |
| Purge procedures | Standard | Standard | Documented | Documented and tested |
| Access review frequency | Annual | Semi-annual | Quarterly | Monthly |
| Incident escalation | SEV-4 | SEV-3 | SEV-2 | SEV-1 |

---

## 6. Data Stewardship

### 6.1 Steward Assignment

Every data domain within a customer engagement must have an assigned data steward:

| Role | Responsibility |
|---|---|
| Customer Data Steward | Accountable for classification accuracy, access decisions, and retention requirements |
| Delivery Data Steward | Responsible for implementing controls, monitoring compliance, and reporting |

Steward assignments are recorded in the customer context file.

### 6.2 Steward Responsibilities

| Activity | Frequency | Documentation |
|---|---|---|
| Review and approve data classifications | At onboarding and on change | Classification record in context file |
| Approve access requests for confidential and restricted data | Per request | Access evidence record |
| Review access logs for restricted data | Monthly | Access review report |
| Validate data quality thresholds | Per delivery | Quality report |
| Approve data retention and purge actions | Per policy schedule | Retention action record |
| Participate in post-incident review for data-related incidents | Per incident | PIR record |

### 6.3 Steward Escalation

If a data steward is unavailable for a time-sensitive decision:
1. The request is escalated to the customer's designated backup steward.
2. If no backup is available, the decision is escalated per `/policies/approval-matrix.md`.
3. The original steward is notified upon return and must ratify the decision within 5 business days.

---

## 7. Access Evidence

### 7.1 Evidence Requirements

All access to confidential and restricted data must be supported by documented evidence:

| Evidence Type | Description | Retention |
|---|---|---|
| Access request | Documented request with justification, requested scope, and duration | Duration of access plus 12 months |
| Approval record | Steward approval with date, conditions, and expiry | Duration of access plus 12 months |
| Access grant | Technical record of permission assignment | Duration of access plus 12 months |
| Access review | Periodic review confirming continued need and appropriate scope | 24 months |
| Access revocation | Record of permission removal with date and reason | 24 months |

### 7.2 Access Review Cadence

| Classification | Review Frequency | Reviewer |
|---|---|---|
| Internal | Annual | Workspace administrator |
| Confidential | Quarterly | Data steward |
| Restricted | Monthly | Data steward with customer sign-off |

### 7.3 Access Anomaly Response

If an access review or monitoring identifies anomalous access:
1. The access is suspended pending investigation.
2. An incident is raised per `/policies/incident-sre-mode.md` at the severity level matching the data classification tier.
3. The data steward is notified immediately.
4. Investigation determines whether the access was authorised but unusual, or unauthorised.
5. Findings are documented and corrective actions implemented.

---

## 8. Cross-Customer Isolation

Data classification controls reinforce the customer isolation requirements in `/policies/security-and-governance.md`:

- No data from one customer may be accessible in another customer's workspace regardless of classification tier.
- Shared patterns and templates must never contain customer-specific data or metadata.
- Cross-customer data analysis is prohibited even for internal operational purposes.
- Pattern abstraction per `/policies/provenance-enforcement.md` ensures no customer data leaks into shared assets.

---

## 9. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/security-and-governance.md` | Reference | Three-tier permissions model and customer isolation |
| `/policies/approval-matrix.md` | Reference | Approval for access requests and reclassification |
| `/policies/incident-sre-mode.md` | Reference | Severity mapping for data-related incidents |
| `/policies/customer-onboarding.md` | Reference | Initial classification during onboarding |
| `/policies/provenance-enforcement.md` | Reference | Pattern abstraction to prevent data leakage |
| `/policies/observability.md` | Reference | Monitoring and audit logging |
| `/workflows/change-request.md` | Reference | Reclassification follows change request workflow |
| `/policies/quality-gates.md` | Reference | Classification compliance checked at G2 and G5 |

---

## 10. Relationship to Core Blueprint

This policy extends the **Security** principle of the core blueprint. The core blueprint establishes that secrets never appear in code or logs, customer isolation is absolute, and a three-tier permissions model governs access. This policy provides the data classification framework that determines what level of protection is applied to each data element, the stewardship model that assigns accountability, and the access evidence requirements that provide auditability.

The four-tier classification model ensures that protection is proportional to sensitivity — lightweight for public data, rigorous for restricted data — while maintaining a consistent governance framework across all tiers.

---

## 11. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
