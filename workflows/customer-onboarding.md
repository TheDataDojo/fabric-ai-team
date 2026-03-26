# Workflow: Customer Onboarding

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Workload Type:** Administrative (not a standard workload type; does not follow DoD matrix)
**Typical Tier:** N/A (administrative workflow)
**Quality Gates:** G0 (intake validation only)

---

## 1. Purpose

This workflow governs the setup of a new customer in the system. It establishes the customer namespace, context files, workspace mapping, and naming overrides required before any project work can begin. This workflow enforces the isolation boundaries defined in `/policies/customer-isolation.md` and must be completed before any implementation workflow is initiated for the customer.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Request type | New customer engagement; no existing customer context in `/customers/` |
| Customer identifier | A unique `customer_id` has been determined (lowercase alphanumeric and hyphens only) |
| Workspace information | At least one target Fabric workspace is identified |
| Operator authorization | Operator has authorized the new customer engagement |
| Permission level | May require Workspace-Admin permission tier for initial workspace mapping verification |

---

## 3. Required Inputs

- Customer name and unique `customer_id`
- Primary Fabric workspace identifier(s)
- Workspace-to-environment mapping (which workspace is dev, test, prod)
- Naming override preferences (if the customer has specific naming conventions)
- Initial contact or operator assignment
- Any customer-specific configuration requirements

---

## 4. Step Table

| Step | Capability | Activity | Quality Gate |
|------|-----------|----------|-------------|
| 1 | `request-analyst` | Validate onboarding request completeness; confirm `customer_id` uniqueness | G0 |
| 2 | `orchestrator` | Create customer namespace: `/customers/{customer_id}/` directory structure | -- |
| 3 | `orchestrator` | Create customer context file: `/customers/{customer_id}/context/customer-context.yaml` with customer metadata, workspace mappings, naming overrides | -- |
| 4 | `environment-scout` | Configure workspace mapping: verify workspace access, validate permissions, confirm environment assignments (dev/test/prod) | -- |
| 5 | `orchestrator` | Set naming overrides: apply customer-specific naming conventions to the context file (if any); validate against `/policies/naming-standards.md` | -- |
| 6 | `orchestrator` | Create onboarding artifacts directory: `/customers/{customer_id}/onboarding/` with initial assumption register | -- |
| 7 | `orchestrator` | Verify isolation: confirm namespace is correctly isolated; validate no cross-customer path references exist | -- |
| 8 | `orchestrator` | Delivery: present customer context summary to operator for confirmation | -- |

---

## 5. State Progression

```
received -> triaged -> executing -> delivered -> closed
```

Onboarding follows a simplified state flow:

1. **received -> triaged**: G0 validates request completeness and `customer_id` uniqueness.
2. **triaged -> executing**: No design review needed. Proceeds directly to execution.
3. **executing**: Steps 2-7 execute sequentially. All steps auto-progress (administrative workflow).
4. **executing -> delivered**: Customer namespace and context are created and verified.
5. **delivered -> closed**: Operator confirms customer setup is correct.

---

## 6. Approval Points

| Point | Condition | Behavior |
|-------|-----------|----------|
| Workspace-Admin elevation | Required when verifying workspace access requires elevated permissions | Operator must grant Workspace-Admin permission per `/policies/approval-matrix.md` |
| Customer context confirmation | Always required | Operator reviews and confirms the customer context file before closure |

Onboarding does not follow the standard G1-G5 gate progression. The primary control is operator confirmation of the customer context.

---

## 7. Expected Outputs

| Output | Description |
|--------|-------------|
| Customer namespace | Directory structure at `/customers/{customer_id}/` |
| Customer context file | YAML file at `/customers/{customer_id}/context/customer-context.yaml` |
| Context subdirectory | `/customers/{customer_id}/context/` for customer-level configuration |
| Onboarding directory | `/customers/{customer_id}/onboarding/` with initial assumption register |
| Workspace mapping | Verified mapping of workspace IDs to environments (dev/test/prod) |
| Naming overrides | Customer-specific naming conventions recorded in context file |
| Isolation verification | Confirmation that namespace isolation is enforced |

---

## 8. Customer Context File Structure

The customer context file contains all customer-specific configuration:

```yaml
customer:
  id: "{customer_id}"
  name: "Customer Display Name"
  created: "2026-03-24T00:00:00Z"
  status: "active"

workspaces:
  dev:
    workspace_id: "workspace-guid-dev"
    workspace_name: "Customer Dev Workspace"
  test:
    workspace_id: "workspace-guid-test"
    workspace_name: "Customer Test Workspace"
  prod:
    workspace_id: "workspace-guid-prod"
    workspace_name: "Customer Prod Workspace"

naming_overrides:
  prefix: ""          # Optional prefix override
  lakehouse_pattern: ""  # Optional lakehouse naming override
  notebook_pattern: ""   # Optional notebook naming override

operator:
  primary: "operator-name"
  backup: ""
```

---

## 9. Namespace Structure Created

```
/customers/{customer_id}/
  context/
    customer-context.yaml
  onboarding/
    assumption-register.yaml
```

Project-level directories are created by the `project-setup` workflow, not during onboarding.

---

## 10. Isolation Verification Checklist

| Check | Validation |
|-------|-----------|
| Namespace uniqueness | No other customer has the same `customer_id` |
| Directory structure | All required directories exist with correct paths |
| Context file validity | Context file parses correctly and contains all required fields |
| Workspace isolation | Workspace IDs are not shared with another customer (unless explicitly authorized) |
| Path references | No file references within the namespace point outside `/customers/{customer_id}/` |
| Naming override safety | Custom naming overrides do not conflict with system-reserved patterns |

---

## 11. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Duplicate `customer_id` | `received` | `waiting_for_context` | Request alternative `customer_id` from operator |
| Workspace access denied | `executing` | `blocked` | Request Workspace-Admin elevation or correct workspace ID |
| Invalid naming overrides | `executing` | `waiting_for_context` | Request corrected naming preferences from operator |
| Incomplete workspace mapping | `executing` | `waiting_for_context` | Request missing workspace details from operator |
| Operator rejects context | `delivered` | `executing` | Revise context file based on operator feedback |

---

## 12. Post-Onboarding Next Steps

After customer onboarding is complete, the following workflows become available:

| Next Workflow | When to Use |
|---------------|-------------|
| `/workflows/project-setup.md` | Create the first project for this customer |
| `/workflows/full-implementation.md` | Begin a full end-to-end implementation |
| `/workflows/model-design-only.md` | Start with a model design before implementation |

---

## 13. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/customer-isolation.md` | Namespace rules, isolation controls, cross-customer prohibition |
| `/policies/control-plane.md` | Canonical state machine (simplified for onboarding) |
| `/policies/naming-standards.md` | Naming conventions and override validation |
| `/policies/security-and-governance.md` | Permission tiers and elevation rules |
| `/policies/approval-matrix.md` | Permission elevation approval requirements |
| `/workflows/project-setup.md` | Follow-on workflow for project creation |
| `/skills/orchestrator.md` | Namespace and context creation |
| `/skills/request-analyst.md` | Onboarding request validation |
| `/skills/environment-scout.md` | Workspace access verification |

---

## 14. Access Bootstrap (v3.3)

> Mandatory step — must complete before any workspace item creation.

Per `/policies/access-bootstrap-identity.md`, the following substeps execute during onboarding:

1. **Enumerate required identities** — list all service principals, managed identities, and user accounts that will interact with the customer workspace.
2. **Provision identity registrations** — create or verify each identity in the tenant identity provider; record object IDs in the customer context file.
3. **Assign baseline RBAC roles** — grant each identity the minimum Fabric workspace role (Viewer, Contributor, Member, or Admin) required for its function using least-privilege assignment.
4. **Configure conditional access policies** — apply MFA, device-compliance, and location-based conditions as defined by the customer's security posture.
5. **Record access evidence** — capture a timestamped snapshot of all role assignments and conditional access bindings in `/customers/{customer_id}/onboarding/access-bootstrap-evidence.yaml`.

---

## 15. Exit-Pack Definition at Onboarding (v3.3)

Per `/policies/customer-portability-exit.md`, the exit pack is defined at onboarding time so that portability obligations are clear from day one. The following seven packages are declared and registered in the customer context:

1. **Data Export Package** — full Delta/Parquet extract of all lakehouse tables owned by the customer.
2. **Schema Package** — DDL scripts, data dictionary exports, and schema version history.
3. **Pipeline Package** — JSON definitions of all pipelines with parameterised connection references.
4. **Notebook Package** — exported notebook files (.ipynb/.py) with dependency manifests.
5. **Semantic Model Package** — TMDL/BIM exports of all semantic models, including DAX measures.
6. **Documentation Package** — all SDDs, runbooks, ADRs, data dictionaries, and ERDs.
7. **Access and Governance Package** — role assignment snapshots, conditional access records, and data classification registers.

Each package is assigned an owner and a refresh cadence (at minimum, refreshed at every release).

---

## 16. Control Metadata Lakehouse Standard (v3.3)

Per `/policies/control-metadata-lakehouse.md`, a control metadata lakehouse is created and initialised during onboarding:

- **Create** `lh_control_{customer_id}` in the customer's dev workspace.
- **Initialise** with the standard control schema (14 domain tables covering state transitions, gate results, assumption registers, decision logs, execution journals, naming validations, clarification records, incident reports, release manifests, quality reports, environment snapshots, access evidence, classification registers, and regression baselines).
- **Seed** reference data (state enum, gate enum, tier enum, severity enum).
- **Verify** all 14 tables are queryable and contain seed rows where applicable.
- **Register** the lakehouse in the customer context file under `control_lakehouse.id`.

---

## 17. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
