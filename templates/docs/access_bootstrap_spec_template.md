# Access Bootstrap Specification

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the preparer           |
| Date         | Date of preparation (YYYY-MM-DD)   |
| Status       | Draft / Sent to Customer IT / Provisioned / Verified |

---

## Specification Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Customer ID    | Customer identifier, e.g., "contoso" |
| Project ID     | Project identifier, e.g., `PRJ-2026-001` |
| Prepared By    | Name and role of the preparer, e.g., "A. Chen, Senior Engineer" |
| Date           | Preparation date (YYYY-MM-DD) |
| Target Environment | Which environment this specification covers: dev, test, prod, or all |
| Workspace Name(s) | Fabric workspace name(s) following naming standards, e.g., `ws_contoso_dev`, `ws_contoso_prod` |

---

## Identity Requirements

List every identity that the customer's IT team needs to provision or grant access to. Each identity maps to a permission tier as defined in `/policies/security-and-governance.md`.

| # | Identity Type | Identity Name | Workspace Scope | Required Roles | Permissions List |
|---|---------------|---------------|-----------------|----------------|-----------------|
| 1 | Service Principal (Delivery) | `sp-contoso-data-pipeline` | `ws_contoso_dev`, `ws_contoso_prod` | Contributor | Read and write Lakehouse tables; execute notebooks and pipelines; read workspace items list; write to semantic model (for refresh triggering). No workspace settings access. No capacity management. |
| 2 | Security Group (Delivery) | `sg-contoso-data-engineering` | `ws_contoso_dev`, `ws_contoso_prod` | Contributor (dev), Contributor (prod) | Read and write Lakehouse tables; create, edit, and run notebooks and pipelines; view and edit semantic models. Members: data engineers assigned to the Contoso engagement. |
| 3 | Security Group (Viewers) | `sg-contoso-analytics-users` | `ws_contoso_prod` | Viewer | Read-only access to semantic models and reports. No access to Lakehouse tables, notebooks, or pipelines. Members: business analysts and report consumers. |
| 4 | Individual (Workspace-Admin) | `a.chen@team.com` | `ws_contoso_dev`, `ws_contoso_prod` | Admin (dev), Admin (prod — deployment windows only) | Full workspace administration including access management, capacity settings, and Git integration configuration. This role is required during initial setup and deployment events. In prod, admin access is temporary and reviewed after each deployment. |
| 5 | Service Principal (Monitoring) | `sp-contoso-monitoring` | `ws_contoso_dev`, `ws_contoso_prod` | Viewer | Read-only access for monitoring purposes. Used by the observability framework to query pipeline run histories and semantic model refresh statuses via Fabric REST API. |

**Identity Type Guidance:**
- **Service Principal**: Use for automated processes (pipelines, scheduled notebooks, monitoring). Never use personal accounts for automated workloads.
- **Security Group**: Use for human users. Assign permissions to groups, not individuals, to simplify access management.
- **Individual**: Use only when a specific person needs elevated access (e.g., workspace admin). Document the justification and review schedule.

---

## Credential Management

Describe how credentials for service principals and any other automated identities will be stored, accessed, and rotated.

| Aspect | Specification |
|--------|---------------|
| Credential Store | Azure Key Vault. Vault name follows the pattern `kv-{customer}-{environment}`, e.g., `kv-contoso-prod`. Customer IT provisions the vault; data team stores credentials. |
| Secret Type | Client certificates are preferred over client secrets for service principals. Certificates provide stronger authentication and cannot be intercepted from logs. |
| Access to Key Vault | Only the service principals and authorized human identities listed above should have access to the Key Vault. Use Azure RBAC role `Key Vault Secrets User` for service principals and `Key Vault Administrator` for the workspace admin. |
| Rotation Schedule | Client certificates: rotate every 12 months. Client secrets (if certificates are not feasible): rotate every 6 months. |
| Rotation Procedure | 1. Generate new certificate in Azure AD app registration. 2. Upload new certificate to Key Vault. 3. Update any Fabric linked services or notebook configurations that reference the credential. 4. Verify pipeline execution succeeds with new credential. 5. Remove old certificate from app registration after 7-day overlap period. |
| Prohibited Practices | Never hardcode credentials in notebooks, pipeline parameters, or configuration files. Never share credentials via email, chat, or documents. Never use personal account credentials for automated processes. |

---

## Review Schedule

| Review Type | Frequency | Responsible Party | Description |
|------------|-----------|-------------------|-------------|
| Access Recertification | Quarterly | Customer IT + Data Engineering Lead | Review all access grants against the identity requirements table above. Remove any access that is no longer needed. Confirm that no identity has more permissions than required. |
| Service Principal Scope Audit | Quarterly | Data Engineering Lead | Verify that service principals have not acquired additional permissions beyond those specified (e.g., through Azure AD admin consent grants or role changes). |
| Credential Rotation Check | Monthly | Data Engineering Lead | Verify that all credentials are within their rotation window. Flag any credential approaching its rotation deadline (within 30 days). |
| Post-Deployment Access Review | After each production deployment | Data Engineering Lead | Review any temporary elevated access (e.g., admin roles) granted during deployment and downgrade to standing permissions. |

---

## Customer IT Actions Required

Step-by-step instructions for the customer's IT team to provision the required access. Written in clear, actionable language that IT administrators can follow without additional context.

| Step | Action | Details | Verification |
|------|--------|---------|-------------|
| 1 | Create Azure AD App Registration for data pipeline service principal | App name: `sp-contoso-data-pipeline`. No redirect URIs required. Generate a client certificate and download the public key. | Confirm app registration appears in Azure AD > App Registrations with the correct name. |
| 2 | Create Azure AD App Registration for monitoring service principal | App name: `sp-contoso-monitoring`. Read-only scope; no write permissions needed. | Confirm app registration appears in Azure AD > App Registrations. |
| 3 | Create Azure AD Security Groups | Create groups: `sg-contoso-data-engineering`, `sg-contoso-analytics-users`. Add the appropriate members per the Identity Requirements table above. | Confirm groups appear in Azure AD > Groups with correct membership. |
| 4 | Provision Azure Key Vault | Vault name: `kv-contoso-prod` (and `kv-contoso-dev` if separate environments). Enable Azure RBAC for access control. Grant `Key Vault Secrets User` to `sp-contoso-data-pipeline`. Grant `Key Vault Administrator` to the workspace admin identity. | Confirm vault exists and access policies are set. Test secret read from the pipeline SP. |
| 5 | Store service principal credentials in Key Vault | Upload the client certificate for `sp-contoso-data-pipeline` as a Key Vault certificate. Store any additional credentials (API keys for source systems) as Key Vault secrets. | Confirm credentials are retrievable by the pipeline SP identity. |
| 6 | Grant Fabric workspace access | In the Fabric Portal, navigate to each workspace listed in the Identity Requirements table. Add each identity with the specified role (Admin, Contributor, or Viewer). | Confirm each identity appears in Workspace Settings > Access with the correct role. |
| 7 | Configure network access (if applicable) | If the customer uses private endpoints or IP allowlisting, add the Fabric service IPs and any gateway IPs to the allowlist for source systems and Key Vault. | Test connectivity from a Fabric notebook to each source system and to Key Vault. |

---

## Validation Steps

After the customer IT team completes provisioning, the data engineering team performs these validation steps to confirm access is correctly configured before any deployment begins.

| Step | Validation | Expected Result | Actual Result |
|------|-----------|-----------------|---------------|
| 1 | Run a test notebook in the dev workspace using the pipeline service principal | Notebook executes successfully; can read from and write to Lakehouse tables | (Record actual result after testing) |
| 2 | Query the Fabric REST API as the monitoring service principal | API returns workspace items list (200 OK); no write operations permitted (403 Forbidden on write attempts) | (Record actual result) |
| 3 | Retrieve a test secret from Key Vault using the pipeline service principal | Secret value retrieved successfully; no access errors | (Record actual result) |
| 4 | Verify viewer-only access for the analytics users group | A member of `sg-contoso-analytics-users` can view reports and semantic models but cannot edit notebooks or pipelines (edit buttons are disabled/hidden) | (Record actual result) |
| 5 | Verify workspace admin can manage access settings | The workspace admin can add/remove users, modify roles, and configure Git integration | (Record actual result) |
| 6 | Cross-workspace isolation check | The pipeline service principal for Contoso cannot access workspaces belonging to other customers (403 Forbidden) | (Record actual result) |
