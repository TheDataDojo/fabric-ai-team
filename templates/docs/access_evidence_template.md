# Access Evidence Record

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the verifier           |
| Date         | Date of verification (YYYY-MM-DD)  |
| Status       | Draft / Verified / Approved         |

---

## Evidence Header

| Field          | Value                              |
|----------------|-------------------------------------|
| Release ID     | The release manifest this evidence supports, e.g., `RM-2026-0042` |
| Request ID     | The parent request, e.g., `REQ-2026-0042` |
| Customer       | Customer name, e.g., "Contoso" |
| Environment    | Target environment (this template is primarily for prod deployments), e.g., `prod` |
| Verification Date | Date the access verification was performed (YYYY-MM-DD) |
| Verified By    | Name and role of the person who performed the verification, e.g., "A. Chen, Senior Engineer" |

---

## Access Verification

For each identity (user, service principal, or group) that will interact with the target environment during or after deployment, verify that the permissions granted are correct and minimal.

| # | Identity | Permission Tier | Workspace | Roles Granted | Verified By | Verified At | Method |
|---|----------|----------------|-----------|---------------|-------------|-------------|--------|
| 1 | `sp-contoso-data-pipeline` (Service Principal) | Delivery | `ws_contoso_prod` | Contributor | A. Chen | 2026-03-25T10:00:00Z | Automated — verified via Fabric REST API `GET /v1/workspaces/{id}/users` |
| 2 | `data-engineering-team` (Security Group) | Delivery | `ws_contoso_prod` | Contributor | A. Chen | 2026-03-25T10:05:00Z | Manual — verified in Fabric Portal > Workspace Settings > Access |
| 3 | `contoso-analytics-users` (Security Group) | Delivery (read-only) | `ws_contoso_prod` | Viewer | A. Chen | 2026-03-25T10:10:00Z | Manual — verified in Fabric Portal > Workspace Settings > Access |
| 4 | `a.chen@team.com` (Individual) | Workspace-Admin | `ws_contoso_prod` | Admin | A. Chen | 2026-03-25T10:15:00Z | Manual — verified in Fabric Portal; admin access required for deployment only, to be reviewed post-deployment |
| 5 | `k.lee@team.com` (Individual) | Delivery | `ws_contoso_prod` | Contributor | A. Chen | 2026-03-25T10:20:00Z | Automated — verified via Fabric REST API |

**Permission Tier Reference:**

| Tier | Scope | Typical Identities |
|------|-------|-------------------|
| Delivery (default) | Read/write within assigned workspace items | Service principals, data engineers, AI agent |
| Workspace-Admin | Workspace settings, capacity management, access control | Senior engineers, leads — granted only during deployment windows |
| Tenant-Admin | Cross-workspace, tenant-level configuration | Platform team only — never granted to delivery agents |

**Verification Method Legend:**
- **Automated**: Verified programmatically via Fabric REST API or PowerShell. Include the API endpoint used.
- **Manual**: Verified by visual inspection in the Fabric Portal. Include the navigation path.

---

## Least-Privilege Confirmation

Confirm that every identity listed above has the minimum permissions required to perform its function. No identity has been granted broader access than necessary.

**Statement:** "I have reviewed all access grants for the `ws_contoso_prod` workspace and confirm that each identity has been assigned the minimum role required for its function. No identity has Admin access except `a.chen@team.com`, who requires it for the deployment activity only. Admin access for `a.chen@team.com` will be reviewed and potentially downgraded to Contributor within 5 business days of deployment completion."

**Exceptions:** List any cases where broader-than-minimum access was granted and the justification.

| Identity | Granted Role | Minimum Required Role | Justification for Excess |
|----------|-------------|----------------------|-------------------------|
| `a.chen@team.com` | Admin | Contributor (post-deployment) | Admin required during deployment for workspace configuration changes. Will be downgraded to Contributor after deployment window closes. Tracked as action item. |

---

## Service Principal Verification

For each service principal used in the deployment, verify its scope is limited to the target workspace and does not have cross-workspace or tenant-level permissions.

| Service Principal | Client ID | Workspace Scope | Tenant-Level Permissions | Scope Confirmation |
|-------------------|-----------|-----------------|--------------------------|-------------------|
| `sp-contoso-data-pipeline` | `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx` (redacted in this template) | `ws_contoso_prod` only | None — no tenant-level admin roles assigned | Verified via Azure AD > Enterprise Applications > Permissions tab. SP has no Microsoft Graph admin consents. Fabric permissions scoped to single workspace. |

**Credential Storage:** State where the service principal credentials are stored. Credentials must never appear in code, notebooks, or pipeline parameters.

| Service Principal | Credential Store | Secret/Certificate | Rotation Schedule |
|-------------------|-----------------|--------------------|--------------------|
| `sp-contoso-data-pipeline` | Azure Key Vault `kv-contoso-prod` | Client certificate (thumbprint: `ABC123...`, redacted) | Certificate rotated every 12 months; next rotation: 2027-01-15 |

---

## Approval Reference

| Field | Value |
|-------|-------|
| Approval Record | Link to the approval decision that authorized this deployment, e.g., `APR-2026-0042-001 / APD-2026-0042-001` |
| Approved By | Name of the approver, e.g., "J. Smith, Operator" |
| Approval Date | Approval timestamp, e.g., `2026-03-25T15:30:00Z` |
| Access Review Commitment | Statement confirming when post-deployment access review will occur, e.g., "Access review scheduled for 2026-03-30 to downgrade temporary admin access" |
