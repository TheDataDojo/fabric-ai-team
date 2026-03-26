# Workflow: Project Setup

**Version:** 1.0.0
**Effective:** 2026-03-24
**Owner:** Fabric AI Dev Team
**Workload Type:** Administrative (not a standard workload type; does not follow DoD matrix)
**Typical Tier:** N/A (administrative workflow)
**Quality Gates:** G0 (intake validation only)

---

## 1. Purpose

This workflow governs the creation of a new project within an existing customer namespace. It establishes the project directory structure, project context file, workspace access verification, and execution journal. This workflow must be completed before any implementation, feature, enhancement, or design workflow can execute against the project.

---

## 2. Entry Conditions

| Condition | Description |
|-----------|-------------|
| Request type | New project for an existing customer |
| Customer context | Customer context file exists at `/customers/{customer_id}/context/customer-context.yaml` |
| Customer onboarding | Customer onboarding workflow has been completed (customer namespace exists) |
| Project identifier | A unique `project_id` has been determined (unique within the customer; lowercase alphanumeric and hyphens only) |
| Workspace access | Target workspace(s) are mapped in the customer context |

---

## 3. Required Inputs

- Customer identifier (`customer_id`)
- Project name and unique `project_id`
- Project description and business objective
- Target workspace environment(s) (dev, test, prod -- as mapped in customer context)
- Project-specific configuration (if any)
- Assigned operator

---

## 4. Step Table

| Step | Capability | Activity | Quality Gate |
|------|-----------|----------|-------------|
| 1 | `request-analyst` | Validate project setup request; confirm `project_id` uniqueness within customer; verify customer context exists | G0 |
| 2 | `orchestrator` | Create project context file: `/customers/{customer_id}/{project_id}/project-context.yaml` with project metadata and settings | -- |
| 3 | `environment-scout` | Verify workspace access: confirm the agent can reach the target workspace(s) at Delivery permission tier | -- |
| 4 | `orchestrator` | Configure project settings: apply any project-specific naming overrides, refresh schedules, or environment configuration | -- |
| 5 | `orchestrator` | Create project directory structure: docs, checkpoints, artifacts, journals subdirectories | -- |
| 6 | `orchestrator` | Initialize execution journal: create the first journal entry recording project creation | -- |
| 7 | `orchestrator` | Delivery: present project context summary to operator for confirmation | -- |

---

## 5. State Progression

```
received -> triaged -> executing -> delivered -> closed
```

Project setup follows a simplified state flow:

1. **received -> triaged**: G0 validates request completeness, `project_id` uniqueness, and customer context existence.
2. **triaged -> executing**: No design review needed. Proceeds directly to execution.
3. **executing**: Steps 2-6 execute sequentially. All steps auto-progress (administrative workflow).
4. **executing -> delivered**: Project namespace and context are created and verified.
5. **delivered -> closed**: Operator confirms project setup is correct.

---

## 6. Approval Points

| Point | Condition | Behavior |
|-------|-----------|----------|
| Workspace access verification | If workspace access requires elevation | Operator must grant appropriate permission per `/policies/approval-matrix.md` |
| Project context confirmation | Always required | Operator reviews and confirms the project context file before closure |

Project setup does not follow the standard G1-G5 gate progression. The primary control is operator confirmation of the project context.

---

## 7. Expected Outputs

| Output | Description |
|--------|-------------|
| Project context file | YAML file at `/customers/{customer_id}/{project_id}/project-context.yaml` |
| Docs directory | `/customers/{customer_id}/{project_id}/docs/` for project documentation |
| Checkpoints directory | `/customers/{customer_id}/{project_id}/checkpoints/` for execution checkpoints |
| Artifacts directory | `/customers/{customer_id}/{project_id}/artifacts/` for artifact definitions |
| Journals directory | `/customers/{customer_id}/{project_id}/journals/` for execution journal entries |
| Initial journal entry | First execution journal entry recording project creation |
| Access verification | Confirmed workspace access at Delivery permission tier |

---

## 8. Project Context File Structure

```yaml
project:
  id: "{project_id}"
  customer_id: "{customer_id}"
  name: "Project Display Name"
  description: "Business objective and scope description"
  created: "2026-03-24T00:00:00Z"
  status: "active"

environment:
  primary: "dev"          # Default working environment
  workspaces:             # Inherited from customer context; may override
    dev: "workspace-guid-dev"
    test: "workspace-guid-test"
    prod: "workspace-guid-prod"

settings:
  naming_overrides: {}    # Project-level naming overrides (layered on customer overrides)
  default_tier: 2         # Default complexity tier for requests in this project
  refresh_schedule: ""    # Default refresh schedule for project artifacts

operator:
  assigned: "operator-name"

metadata:
  request_count: 0
  last_request_id: ""
  last_activity: "2026-03-24T00:00:00Z"
```

---

## 9. Directory Structure Created

```
/customers/{customer_id}/{project_id}/
  project-context.yaml
  docs/
  checkpoints/
  artifacts/
  journals/
    journal-001.yaml
```

---

## 10. Verification Checklist

| Check | Validation |
|-------|-----------|
| Project ID uniqueness | No other project under this customer has the same `project_id` |
| Customer context exists | `/customers/{customer_id}/context/customer-context.yaml` is present and valid |
| Directory structure | All required subdirectories exist with correct paths |
| Project context validity | Context file parses correctly and contains all required fields |
| Workspace access | Agent can reach the target workspace(s) at Delivery permission tier |
| Namespace isolation | All paths are within `/customers/{customer_id}/{project_id}/` |
| Journal initialized | First journal entry exists and is well-formed |

---

## 11. Failure and Recovery Paths

| Scenario | From State | To State | Action |
|----------|-----------|----------|--------|
| Customer context missing | `received` | `waiting_for_context` | Direct operator to complete `customer-onboarding` workflow first |
| Duplicate `project_id` | `received` | `waiting_for_context` | Request alternative `project_id` from operator |
| Workspace access denied | `executing` | `blocked` | Request permission elevation or correct workspace mapping |
| Incomplete project details | `received` | `waiting_for_context` | Request missing project details from operator |
| Operator rejects context | `delivered` | `executing` | Revise project context file based on operator feedback |

---

## 12. Post-Setup Next Steps

After project setup is complete, the following workflows become available for this project:

| Next Workflow | When to Use |
|---------------|-------------|
| `/workflows/full-implementation.md` | End-to-end Fabric implementation |
| `/workflows/phase-implementation.md` | Scoped phase implementation |
| `/workflows/model-design-only.md` | Model design before implementation |
| `/workflows/feature-addition.md` | Add new entities to existing implementation |
| `/workflows/enhancement.md` | Improve existing artifacts |
| `/workflows/documentation-only.md` | Create standalone documentation |

---

## 13. Cross-References

| Reference | Purpose |
|-----------|---------|
| `/policies/customer-isolation.md` | Namespace rules and directory structure standards |
| `/policies/control-plane.md` | Canonical state machine (simplified for setup) |
| `/policies/naming-standards.md` | Naming conventions for project identifiers |
| `/policies/observability-and-metrics.md` | Execution journal format and events |
| `/workflows/customer-onboarding.md` | Prerequisite workflow for customer namespace creation |
| `/skills/orchestrator.md` | Namespace and context creation |
| `/skills/request-analyst.md` | Setup request validation |
| `/skills/environment-scout.md` | Workspace access verification |

---

## 14. Control Metadata Lakehouse Creation (v3.3)

Per `/policies/control-metadata-lakehouse.md`, a project-level control metadata lakehouse is created during project setup. This lakehouse stores all operational metadata for the project and is a prerequisite for G0 validation.

1. **Create lakehouse** — provision `lh_control_{project_id}` in the project's primary workspace. Apply standard naming per `/policies/naming-standards.md`.
2. **Execute init notebook** — run the control-lakehouse initialisation notebook (`nb_control_init_{project_id}`) which creates all domain tables with correct schemas, partitioning, and seed data.
3. **Verify 14 domain tables** — confirm that all 14 domain tables exist and are queryable: `state_transitions`, `gate_results`, `assumption_registers`, `decision_logs`, `execution_journals`, `naming_validations`, `clarification_records`, `incident_reports`, `release_manifests`, `quality_reports`, `environment_snapshots`, `access_evidence`, `classification_registers`, `regression_baselines`.
4. **Trigger backfill if needed** — if the project inherits historical context from a prior engagement or migration, execute the backfill notebook to populate domain tables with legacy records.
5. **Block G0 until validated** — no request may pass G0 for this project until the control metadata lakehouse passes its own verification checklist (all 14 tables present, seed data loaded, lakehouse registered in project context).

---

## 15. Revision History

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-24 | Initial release |
