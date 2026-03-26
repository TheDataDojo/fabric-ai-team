# Exit Pack Manifest

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the preparer           |
| Date         | Date of preparation (YYYY-MM-DD)   |
| Status       | Draft / In Review / Complete        |

---

## Manifest Header

| Field               | Value                              |
|---------------------|-------------------------------------|
| Customer ID          | Customer identifier, e.g., "contoso" |
| Project ID           | Project identifier, e.g., `PRJ-2026-001` |
| Prepared By          | Name and role of the preparer, e.g., "A. Chen, Senior Engineer" |
| Date                 | Preparation date (YYYY-MM-DD) |
| Delivery Target Date | Date by which the exit pack must be delivered to the customer, e.g., 2026-04-15 |
| Engagement End Date  | Last day of the active engagement, e.g., 2026-04-30 |

---

## Package Inventory

The exit pack is organized into 7 packages. Each package groups related artifacts for transfer to the customer. Track completeness at the package level to identify gaps.

| # | Package Name | Items Count | Completeness % | Status |
|---|-------------|-------------|-----------------|--------|
| 1 | Source Code & Notebooks | Total number of notebook files, e.g., 7 | Percentage of items included and verified, e.g., 100% | Complete / Partial / Not Started |
| 2 | Pipeline Definitions | Total number of pipeline JSON definitions, e.g., 3 | e.g., 100% | Complete |
| 3 | Semantic Model Definitions | Total number of semantic model specs, e.g., 2 | e.g., 100% | Complete |
| 4 | Data Contracts & Schemas | Total number of data contracts and schema documents, e.g., 10 | e.g., 90% | Partial |
| 5 | Documentation | Total number of documentation artifacts (SDD, runbooks, glossaries, etc.), e.g., 12 | e.g., 83% | Partial |
| 6 | Configuration & Environment | Total number of environment configurations, connection specs, access specs, e.g., 4 | e.g., 100% | Complete |
| 7 | Control Metadata Export | Total number of metadata domain exports, e.g., 14 | e.g., 100% | Complete |

---

## Detailed Inventory per Package

### Package 1: Source Code & Notebooks

| # | Item Name | Type | Version | Location | Checksum (SHA-256) | Included |
|---|-----------|------|---------|----------|--------------------|----------|
| 1 | `nb_bronze_ingest_full.py` | Notebook | 1.2.0 | `templates/notebooks/` | `a1b2c3d4...` | Yes |
| 2 | `nb_silver_sales_orders.py` | Notebook | 2.1.0 | `customers/contoso/notebooks/` | `e5f6a7b8...` | Yes |
| 3 | `nb_silver_scd2_customer.py` | Notebook | 1.0.0 | `customers/contoso/notebooks/` | `c9d0e1f2...` | Yes |
| 4 | `nb_gold_fact_sales.py` | Notebook | 1.3.0 | `customers/contoso/notebooks/` | `a3b4c5d6...` | Yes |
| 5 | `nb_gold_dim_customer.py` | Notebook | 1.1.0 | `customers/contoso/notebooks/` | `e7f8a9b0...` | Yes |
| 6 | `nb_data_profiling.py` | Notebook | 1.0.0 | `templates/notebooks/` | `c1d2e3f4...` | Yes |
| 7 | `nb_regression_runner.py` | Notebook | 1.0.0 | `templates/notebooks/` | `a5b6c7d8...` | Yes |

### Package 2: Pipeline Definitions

| # | Item Name | Type | Version | Location | Checksum (SHA-256) | Included |
|---|-----------|------|---------|----------|--------------------|----------|
| 1 | `pl_sales_ingest_orders.json` | Pipeline | 1.1.0 | `customers/contoso/pipelines/` | `e9f0a1b2...` | Yes |
| 2 | `pl_sales_transform_orders.json` | Pipeline | 1.0.0 | `customers/contoso/pipelines/` | `c3d4e5f6...` | Yes |
| 3 | `pl_sales_refresh_model.json` | Pipeline | 1.0.0 | `customers/contoso/pipelines/` | `a7b8c9d0...` | Yes |

### Package 3: Semantic Model Definitions

| # | Item Name | Type | Version | Location | Checksum (SHA-256) | Included |
|---|-----------|------|---------|----------|--------------------|----------|
| 1 | `sm_contoso_sales.bim` | Semantic Model | 2.0.0 | `customers/contoso/models/` | `e1f2a3b4...` | Yes |
| 2 | `sm_contoso_ops.bim` | Semantic Model | 1.0.0 | `customers/contoso/models/` | `c5d6e7f8...` | Yes |

### Package 4: Data Contracts & Schemas

| # | Item Name | Type | Version | Location | Checksum (SHA-256) | Included |
|---|-----------|------|---------|----------|--------------------|----------|
| 1 | `DC-contoso-orders-v2.md` | Data Contract | 2.0 | `customers/contoso/contracts/` | `a9b0c1d2...` | Yes |
| 2 | `DC-contoso-dim_customer-v2.md` | Data Contract | 2.0 | `customers/contoso/contracts/` | `e3f4a5b6...` | Yes |

Add all data contracts and schema documents. Flag any that are missing or outdated.

### Package 5: Documentation

| # | Item Name | Type | Version | Location | Checksum (SHA-256) | Included |
|---|-----------|------|---------|----------|--------------------|----------|
| 1 | `SDD - Sales Analytics.md` | Solution Design Document | 2.0 | `customers/contoso/docs/` | `c7d8e9f0...` | Yes |
| 2 | `Runbook - Sales Pipeline.md` | Operational Runbook | 1.0 | `customers/contoso/docs/` | `a1b2c3d4...` | Yes |
| 3 | `Business Glossary - Sales.md` | Business Glossary | 1.0 | `customers/contoso/docs/` | `e5f6a7b8...` | Yes |
| 4 | `Data Dictionary - Control Metadata.md` | Data Dictionary | 1.0 | `customers/contoso/docs/` | `c9d0e1f2...` | No — in progress, target completion 2026-04-10 |

### Package 6: Configuration & Environment

| # | Item Name | Type | Version | Location | Checksum (SHA-256) | Included |
|---|-----------|------|---------|----------|--------------------|----------|
| 1 | `Access Bootstrap Spec.md` | Access Spec | 1.0 | `customers/contoso/docs/` | `a3b4c5d6...` | Yes |
| 2 | `Environment Config - Prod.yaml` | Environment Config | 1.0 | `customers/contoso/config/` | `e7f8a9b0...` | Yes |
| 3 | `Rehydration Runbook.md` | Runbook | 1.0 | `customers/contoso/docs/` | `c1d2e3f4...` | Yes |

### Package 7: Control Metadata Export

| # | Item Name | Type | Version | Location | Checksum (SHA-256) | Included |
|---|-----------|------|---------|----------|--------------------|----------|
| 1 | `pipeline_execution_log.parquet` | Domain Export | N/A | `customers/contoso/exports/control_metadata/` | `a5b6c7d8...` | Yes |
| 2 | `quality_gate_results.parquet` | Domain Export | N/A | `customers/contoso/exports/control_metadata/` | `e9f0a1b2...` | Yes |

Add all 14 domain table exports per the Control Metadata Data Dictionary.

---

## Completeness Score

| Metric | Value |
|--------|-------|
| Total Items Across All Packages | Sum of all items, e.g., 52 |
| Items Included (Yes) | Count of items marked as included, e.g., 48 |
| Items Missing (No) | Count of items not yet included, e.g., 4 |
| Overall Completeness % | `(included / total) * 100`, e.g., 92.3% |
| Target Completeness | 100% — all items must be included before customer handoff |

---

## Missing Items

List all items not yet included in the exit pack with the reason for absence and the plan to resolve.

| # | Item Name | Package | Reason for Absence | Resolution Plan | Target Date |
|---|-----------|---------|--------------------|-----------------|--------------|
| 1 | Data Dictionary — Control Metadata | Documentation | Document is in progress; 10 of 14 domain tables documented | Complete remaining 4 domain tables | 2026-04-10 |
| 2 | DC-contoso-fact_sales-v1.md | Data Contracts | Data contract not yet created for gold.fact_sales | Create contract using data_contract_template.md | 2026-04-05 |
| 3 | DC-contoso-dim_date-v1.md | Data Contracts | Data contract not yet created for gold.dim_date | Create contract | 2026-04-05 |
| 4 | ADR Log — Full Export | Documentation | ADR log exists but has not been exported for the exit pack | Export from the engagement records | 2026-04-08 |

---

## Rehydration Test Reference

| Field | Value |
|-------|-------|
| Test ID | Reference to the rehydration test evidence document, e.g., `RHT-contoso-2026-001` |
| Test Date | Date the rehydration test was executed, e.g., 2026-04-12 |
| Test Result | Pass / Fail |
| Test Evidence Location | Path to the rehydration test evidence document, e.g., `customers/contoso/docs/rehydration_test_evidence.md` |
| Notes | Any observations from the rehydration test, e.g., "Full environment rebuild completed successfully in 4.5 hours from exit pack artifacts." |

---

## Customer Acknowledgment

The customer confirms receipt of the exit pack and acknowledges that the delivered artifacts are sufficient for independent operation and environment rebuilds.

| Field | Value |
|-------|-------|
| Customer Representative | Name and title of the customer representative, e.g., "J. Martinez, IT Director" |
| Acknowledgment Date | Date of acknowledgment (YYYY-MM-DD) |
| Acknowledgment Statement | "I confirm receipt of the exit pack for project `PRJ-2026-001`. I have reviewed the package inventory and completeness score. I acknowledge that the delivered artifacts, combined with the rehydration runbook, are sufficient for independent operation and environment rebuild." |
| Conditions | Any conditions attached to the acknowledgment, e.g., "Acknowledged pending completion of 4 missing items by 2026-04-15." |
| Signature | (Customer representative signature or electronic approval reference) |
