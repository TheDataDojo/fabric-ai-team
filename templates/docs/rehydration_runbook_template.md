# Rehydration Runbook

> Step-by-step procedure for rebuilding a customer's Microsoft Fabric environment from exit pack artifacts. Designed to be executable by an engineer who was not involved in the original build.

---

## Document Control

| Field | Value |
|---|---|
| Version | e.g., 1.0 |
| Author | Full name of the runbook author |
| Date | Date of last revision (YYYY-MM-DD) |
| Status | Draft / Tested / Approved |

---

## Runbook Header

| Field | Value |
|---|---|
| Customer | Customer name, e.g., "Contoso" |
| Exit Pack Version | Version of the exit pack this runbook accompanies, e.g., "1.0" |
| Target Environment | Environment being rebuilt, e.g., "ws_contoso_prod" |
| Estimated Duration | Total estimated time for a complete rebuild, e.g., "6-8 hours including data loading" |
| Last Tested | Date of most recent rehydration test, with reference to test evidence document |

---

## Prerequisites

All prerequisites must be confirmed before beginning the rebuild procedure.

| # | Prerequisite | Verification Method | Status |
|---|---|---|---|
| 1 | Microsoft Fabric capacity is provisioned and active for the target tenant | Confirm via Fabric admin portal: capacity is listed, status is Active, SKU meets minimum requirements (e.g., F64 or higher) | Verified / Not Verified |
| 2 | Workspace creator has Workspace Admin or Contributor role on the target capacity | Confirm via capacity settings: user is listed in the capacity contributors or admins | Verified / Not Verified |
| 3 | Service principal credentials are available for automated pipeline connections | Confirm with customer IT: SP client ID and secret are provided via secure channel (not email); SP has required API permissions | Verified / Not Verified |
| 4 | Source system connectivity is established (VPN, gateway, or public endpoint) | Test network connectivity from the Fabric workspace to each source system endpoint; confirm firewall rules are in place | Verified / Not Verified |
| 5 | Exit pack artifacts are downloaded and accessible to the rebuild engineer | Confirm all packages from the exit pack manifest are present and file integrity verified (checksums match if provided) | Verified / Not Verified |
| 6 | Naming standards document is available for reference | Confirm `/policies/naming-standards.md` is accessible and the customer has no customer-specific naming overrides | Verified / Not Verified |
| 7 | Data classification register is available to guide access controls | Confirm the classification register from the exit pack identifies sensitivity tiers for all entities | Verified / Not Verified |

---

## Step-by-Step Procedure

### Phase 1: Workspace and Infrastructure Setup (Estimated: 30 minutes)

**Step 1.1: Create Workspace**

Create the target workspace following the naming convention `ws_{customer}_{stage}`.

- Navigate to Fabric portal > Workspaces > New Workspace
- Name: e.g., `ws_contoso_prod`
- Assign to the provisioned capacity
- Set workspace access: add the rebuild engineer as Admin; add the service principal as Contributor
- Reference: SDD section on workspace architecture

**Step 1.2: Create Lakehouses**

Create lakehouses for each medallion layer following `lh_{customer}_{layer}`.

| Lakehouse Name | Purpose |
|---|---|
| `lh_contoso_bronze` | Raw ingested data from source systems |
| `lh_contoso_silver` | Cleansed, conformed, business-ready entities |
| `lh_contoso_gold` | Aggregated, reporting-ready facts and dimensions |
| `lh_contoso_control` | Operational metadata, logs, and quality results |

**Step 1.3: Create Warehouse (if applicable)**

If the solution includes a warehouse, create it following `wh_{customer}_{purpose}`.

### Phase 2: Code Deployment (Estimated: 1-2 hours)

**Step 2.1: Deploy Notebooks**

Import each notebook from the Code Package into the workspace. Notebooks are organized by layer.

| Order | Notebook | Layer | Dependencies |
|---|---|---|---|
| 1 | `nb_bronze_sales_orders` | Bronze | Requires source system connectivity and `lh_contoso_bronze` |
| 2 | `nb_bronze_sales_customers` | Bronze | Requires source system connectivity and `lh_contoso_bronze` |
| 3 | `nb_silver_sales_orders` | Silver | Requires `lh_contoso_bronze` populated and `lh_contoso_silver` |
| 4 | `nb_silver_sales_customers` | Silver | Requires `lh_contoso_bronze` populated and `lh_contoso_silver` |
| 5 | `nb_gold_sales_facts` | Gold | Requires `lh_contoso_silver` populated and `lh_contoso_gold` |
| 6 | `nb_gold_sales_dimensions` | Gold | Requires `lh_contoso_silver` populated and `lh_contoso_gold` |

After import, verify each notebook's default lakehouse attachment is set correctly.

**Step 2.2: Deploy Pipeline Definitions**

Import pipeline JSON definitions from the Code Package. Configure connection parameters.

| Pipeline | Configuration Required |
|---|---|
| `pl_sales_ingest_orders` | Set source connection parameters (server, database, credentials via SP); set target lakehouse reference to `lh_contoso_bronze` |
| `pl_sales_transform_daily` | Set notebook activity references to silver-layer notebooks; set lakehouse references |
| `pl_sales_aggregate_daily` | Set notebook activity references to gold-layer notebooks; set lakehouse references |
| `pl_sales_orchestrate_full` | Verify all child pipeline references resolve correctly |

**Step 2.3: Deploy Semantic Model**

Import the semantic model definition from the Code Package.

- Create semantic model `sm_contoso_sales` in the workspace
- Import table definitions and relationships from the model spec
- Import all DAX measures from the DAX package
- Set data source to `lh_contoso_gold`
- Configure RLS roles if specified in the data classification register

### Phase 3: Data Loading (Estimated: 2-4 hours)

**Step 3.1: Execute Bronze Ingestion**

Run each bronze pipeline or notebook in the order specified in Step 2.1. Monitor for connection errors, timeout issues, or schema mismatches.

**Step 3.2: Execute Silver Transformations**

Run silver-layer notebooks after bronze is fully loaded. Verify row counts against data contract expectations.

**Step 3.3: Execute Gold Aggregations**

Run gold-layer notebooks after silver is complete. Verify aggregated measures against business rule workbook calculations.

**Step 3.4: Refresh Semantic Model**

Trigger a full refresh of the semantic model. Verify all measures return values and DAX calculations are correct.

### Phase 4: Validation (Estimated: 1 hour)

**Step 4.1: Run DQ Validation Suite**

Execute all DQ rules from the DQ Rule Workbook against the rebuilt data. All rules must pass.

**Step 4.2: Verify Data Contracts**

Check each entity against its data contract: schema matches, row counts within tolerance, null rates within thresholds.

**Step 4.3: End-to-End Pipeline Test**

Run the full orchestration pipeline (`pl_sales_orchestrate_full`) to confirm automated execution works correctly.

---

## Post-Rebuild Verification

After completing all steps, verify the rebuild meets acceptance criteria.

| # | Verification Check | Expected | Actual | Result |
|---|---|---|---|---|
| 1 | All workspace items created with correct naming | Item count and names match the exit pack manifest | List actual items | Pass / Fail |
| 2 | All pipelines execute without error | Zero pipeline failures on full orchestration run | Actual pipeline status | Pass / Fail |
| 3 | Data volumes match contract expectations | Row counts within tolerance for all entities | Actual vs. expected counts | Pass / Fail |
| 4 | Semantic model refreshes and all measures calculate | Zero refresh errors; all measures return non-null values | Refresh status and measure check | Pass / Fail |
| 5 | DQ validation suite passes | All DQ rules pass | Count of passing vs. failing | Pass / Fail |
| 6 | Access controls applied per classification register | Workspace roles, RLS, and column masking match the classification register | Audit of applied controls | Pass / Fail |

---

## Rollback Procedure

If the rebuild fails at any phase and cannot be recovered, follow this rollback procedure.

| Step | Action | Notes |
|---|---|---|
| 1 | Stop all running pipelines and notebook executions | Prevent partial data from propagating |
| 2 | Delete all lakehouse tables created during the rebuild | Tables can be dropped without affecting the lakehouse container |
| 3 | If the workspace was newly created for this rebuild, delete the entire workspace | Only if the workspace did not contain pre-existing assets |
| 4 | Document the failure point and root cause in the rehydration test evidence | Capture which step failed, the error message, and the likely cause |
| 5 | Address the root cause before re-attempting the rebuild | Do not retry without fixing the underlying issue |

---

## Contact Information

| Role | Name | Contact | Availability |
|---|---|---|---|
| Exit Pack Author | Name of the engineer who built the original solution | Email / Teams | Business hours in their timezone |
| Customer IT Contact | Customer-side IT administrator for source system access | Email / Teams | Per customer SLA |
| Fabric Platform Admin | Platform team member for capacity and tenant issues | Email / Teams | Per platform support SLA |
| Engagement Lead | Delivery team lead for escalation | Email / Teams | Business hours |
