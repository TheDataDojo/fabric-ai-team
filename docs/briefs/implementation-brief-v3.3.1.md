---
title: "Claude Code Implementation Brief — v3.3.1 Upgrade"
subtitle: "Authoritative Implementation Plan for Upgrading the AI Fabric Dev Team Repository from Core v3.2.1 Baseline to Extension Pack v3.3.1"
author: "AI Fabric Dev Team — Architecture Office"
date: "March 2026"
---

\newpage

# 1. Executive Summary

## 1.1 What This Upgrade Does

This implementation brief defines the concrete, additive upgrade path for the existing AI Fabric Dev Team modular repository—currently at Core v3.2.1 baseline—to incorporate all twenty-one capability extensions defined in Extension Pack v3.3.1. The upgrade transforms the repository from a well-governed execution engine into a self-sustaining, continuously improving, enterprise-autonomous delivery platform.

The upgrade adds new policy modules, workflow definitions, schemas, templates, notebook templates, validation assets, and supporting documents. It modifies a targeted set of existing skill files, policy files, and the root CLAUDE.md to wire in the new capabilities. It does not rewrite, replace, or restructure any core v3.2.1 architectural contract.

## 1.2 Why This Upgrade Is Needed

The Core v3.2.1 baseline answers: how does the AI super-team execute a single request correctly? The v3.3.1 upgrade answers the harder operational questions: how does the system decide when AI reasoning is safe, how does it learn from new Fabric releases, how does it prove correctness over time, how does it protect cross-customer isolation at the provenance level, how does it handle incidents, how does a customer exit cleanly, how does it manage cost and capacity, and how does it scale without degrading quality.

## 1.3 How It Changes the Current v3.2.1 Repository

The upgrade adds 73 new files across all module directories. It patches 31 existing files with targeted extensions. It preserves all 79 baseline files. The root CLAUDE.md gains approximately 30–50 lines of new module-loading references and summary entries but remains within the thin-core discipline ceiling of 450 lines. The total repository grows from 79 files to 152 files.

The twelve-state lifecycle, approval matrix, five rollback classes, quality gates G0–G5, four-layer memory hierarchy, naming conventions, and all twelve baseline YAML schemas remain authoritative in their canonical semantics and baseline required fields. Where this brief adds optional fields to existing schemas, it does so without changing core meanings, baseline required fields, or canonical enums. Every new capability plugs into these existing contracts through defined extension points.

\newpage

# 2. Authoritative Sources and Implementation Boundaries

## 2.1 What Is Authoritative in Core v3.2.1

The following elements of Core Blueprint v3.2.1 are the sole authoritative source and are not modified, restated, or superseded by this implementation brief:

- The nine-capability model (Request Analyst through Orchestrator)
- The twelve-state canonical request lifecycle (received through cancelled)
- The canonical approval matrix (Section 9.1) and its risk-dimension table
- The five rollback classes and per-class rules
- The modular repository structure and the 79-file manifest
- The four-layer memory hierarchy and precedence rules
- The quality gate definitions G0 through G5
- The medallion architecture delivery phases (Phase 0 through Phase 5)
- The proportional documentation policy
- The naming convention standard
- All twelve YAML schemas (canonical semantics and baseline required fields)
- Bootstrap versus Live Delivery mode separation
- The twelve-event execution journal enum
- The six-field artifact tuple in the release manifest

## 2.2 What Is Authoritative in Extension Pack v3.3.1

The following elements of Extension Pack v3.3.1 are authoritative for the new capability additions:

- All twenty-one capability extension specifications (Sections 5.1 through 5.21)
- The Control Metadata Lakehouse standard (Section 6)
- The AI Decision and Controlled Learning Model (Section 7)
- The Delivery Assurance and Enterprise Operations consolidation (Section 8)
- The Service Operating Model Extensions (Section 9)
- The Extension-to-Core Traceability Matrix (Section 10)
- The Updated Artifact Model (Section 11)
- The Updated Metrics Model (Section 12)
- The twelve extension design principles (Section 4)

## 2.3 What This Implementation Brief Is Allowed to Decide

This brief makes implementation-level decisions about:

- File naming, placement, and organization within the existing modular repository
- How new capabilities are distributed across policies, workflows, schemas, templates, and skills
- Module loading order and dependency wiring
- Which existing files require patching versus which remain unchanged
- Sequencing of the upgrade implementation
- Acceptance criteria and validation methods
- Root CLAUDE.md change strategy within the thin-core discipline

## 2.4 What This Brief Must Not Redesign

This brief must not:

- Alter the twelve-state lifecycle or introduce alternate state vocabulary
- Modify the canonical approval matrix structure or decision logic
- Change the five rollback classes or their per-class rules
- Restructure the modular repository layout established in v3.2.1
- Add new quality gates beyond G0–G5 (extensions add checks within existing gates)
- Alter the four-layer memory hierarchy or precedence rules
- Contradict any Extension Pack v3.3.1 specification

\newpage

# 3. Baseline Repository Summary

## 3.1 Current Repository Shape

The v3.2.1 baseline repository contains exactly 79 files:

| Directory | File Count | Contents |
|-----------|-----------|----------|
| / (root) | 3 | CLAUDE.md, README.md, .gitignore |
| /skills/ | 9 | One capability file per capability |
| /policies/ | 12 | Governance, controls, standards |
| /workflows/ | 10 | Step-by-step procedures per workload type + onboarding/setup |
| /schemas/ | 12 | Machine-readable YAML contracts |
| /templates/notebooks/ | 7 | Parameterized PySpark templates |
| /templates/pipelines/ | 3 | Fabric Pipeline JSON templates |
| /templates/models/ | 4 | Starter star schemas, date dim, SCD matrix |
| /templates/dax/ | 5 | Time intelligence, KPIs, calculation groups |
| /templates/docs/ | 7 | Markdown doc templates |
| /templates/validation/ | 6 | Gate-specific checklists G0–G5 |
| /customers/ | 1 | .gitkeep placeholder |

## 3.2 Preserved Core Contracts

All of the following remain in force and unchanged:

- Twelve-state canonical lifecycle: received, triaged, waiting_for_context, planned, awaiting_approval, executing, qa_failed, blocked, ready_for_delivery, delivered, closed, cancelled
- Twelve-event execution journal enum: status_change, capability_start, capability_end, gate_start, gate_result, approval_request, approval_decision, assumption_recorded, checkpoint_created, error, escalation, permission_elevation
- Six-field artifact tuple: name, type, path, checksum, version, rollback_class
- Approval matrix risk dimensions and canonical policy (Dev auto, Test notify+risk, Prod always)
- Five rollback classes: Code/Artifact, Configuration, Semantic Model, Deployment, Data
- Quality gates G0–G5 with existing trigger, checklist, pass/fail, and failure action definitions
- Three-tier permission model: Delivery, Workspace-Admin, Tenant-Admin
- Proportional documentation matrix
- Naming convention standard with customer override mechanism

## 3.3 Preserved Modular Structure

The module-loading protocol remains: root CLAUDE.md loads automatically, policies load per session, skills load per capability step, workflows load per workload type, schemas validate data structures, templates provide starter content. Layer 1 (root) > Layer 2 (modules) > Layer 3 (nested overrides) > Layer 4 (subagents).

\newpage

# 4. Implementation Design Principles

The following principles govern how this upgrade is implemented. They supplement the thirteen design principles in Core Blueprint Section 3.2 and the twelve extension design principles in Extension Pack Section 4.

| # | Principle | Description |
|---|-----------|-------------|
| 1 | Additive Only | No existing file is deleted. No existing contract is altered. All changes are additions or targeted extensions to existing files. |
| 2 | Thin Core Preserved | The root CLAUDE.md grows by no more than 50 lines. All new detailed content goes into imported modules. |
| 3 | One Concern Per File | Each new policy, workflow, or schema addresses a single, well-scoped concern. No mega-files that combine multiple extension capabilities. |
| 4 | Dependency-Aware Ordering | Files that other files depend on are created first. Schemas before policies that reference them. Policies before workflows that enforce them. |
| 5 | Extension Not Duplication | New modules reference existing contracts by path, not by restating them. If a new policy extends the approval matrix, it references /policies/approval-matrix.md, not re-specifying the matrix. |
| 6 | Deterministic Enforcement | Critical rules (state vocabulary, approval triggers, provenance checks) are encoded in schemas, checklists, and policy files—not left to implicit model memory. |
| 7 | Upgrade Testable | Every new file and every patch has an acceptance criterion that can be verified by inspecting the file or running a consistency check. |
| 8 | Backwards Compatible | After the upgrade, all existing v3.2.1 workflows, skills, and schemas continue to function without modification for in-flight work. New capabilities activate only when invoked. |

\newpage

# 5. Upgrade Strategy

## 5.1 Additive Strategy

All changes fall into three categories:

- **New files**: Added to existing directories or to new subdirectories under existing top-level directories. No new top-level directories are created.
- **Patched files**: Existing files receive targeted additions (new sections, new references, new checklist items). No existing content is removed or altered.
- **Unchanged files**: The majority of baseline files remain untouched.

## 5.2 Non-Destructive Strategy

- No baseline file is deleted or renamed.
- No canonical contract (state model, approval matrix, rollback classes, event enum, artifact tuple) is modified.
- No existing schema field is removed or retyped.
- Existing quality gate checklists gain new check items appended at the end; existing items are preserved.
- Existing skill files gain new sections appended; existing sections are preserved.

## 5.3 Preservation of Core Contracts

Every new file that references the state model must use only the twelve canonical states. Every new file that references approval requirements must cite the approval matrix in /policies/approval-matrix.md. Every new schema that includes a status field must enumerate exactly the twelve canonical states. These constraints are verified during acceptance testing.

## 5.4 Sequencing Philosophy

The upgrade proceeds in five waves:

1. **Wave 1 — Foundation**: New schemas and foundational policy files that other capabilities depend on.
2. **Wave 2 — Core Extensions**: Patches to existing skills, policies, and workflows to wire in the new extension points.
3. **Wave 3 — New Capabilities**: New workflow files, template files, and notebook templates for the twenty-one extensions.
4. **Wave 4 — Validation and Governance**: New validation assets, updated gate checklists, and governance artifacts.
5. **Wave 5 — Documentation and Finalization**: Updated README, root CLAUDE.md patch, final inventory verification.

## 5.5 Repository Hygiene Rules

- All new files follow existing naming conventions: lowercase with hyphens for policies/workflows/schemas, snake_case for templates/notebooks/pipelines.
- Every new markdown file begins with a title and scope statement.
- Every new YAML schema includes a schema_version header field.
- No file exceeds 500 lines (split into parts if needed).
- Every new policy file ends with a "Relationship to Core Blueprint" section citing the specific core section it extends.

\newpage

# 6. Capability-to-Implementation Translation Matrix

The following matrix maps all twenty-one extension capabilities to concrete repository changes. Column definitions: **Capability** = Extension Pack section; **Core Extended** = Core Blueprint section(s) deepened; **New Files** = new repository files required; **Patched Files** = existing files requiring targeted additions; **Dependencies** = other capabilities that must be implemented first or concurrently; **Acceptance Evidence** = how correct implementation is verified.

## 6.1 AI Decision Policy (Ext 5.1)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Approval Matrix (9.1), Quality Gates (14.1), Execution Journal (15.1) |
| New Files | policies/ai-decision-policy.md, schemas/ai-decision-record.schema.yaml, templates/docs/ai_decision_package_template.md |
| Patched Files | skills/orchestrator.md (add decision-classification protocol), skills/request-analyst.md (add AI-Assisted classification guidance), skills/dimensional-modeler.md (add AI-Preferred grounding requirements), policies/approval-matrix.md (add decision-category cross-reference), templates/validation/gate_g0_request.md through gate_g5_delivery.md (add decision-audit check items) |
| Dependencies | None (foundational capability) |
| Acceptance Evidence | ai-decision-record schema validates; all nine skill files reference the policy; every gate checklist includes decision-audit verification item; confidence thresholds documented with fallback rules |

## 6.2 Continuous Knowledge Refresh (Ext 5.2)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Asset Management (18.3), Skill files (all) |
| New Files | policies/knowledge-refresh.md, workflows/knowledge-refresh.md, schemas/knowledge-refresh-candidate.schema.yaml, templates/docs/knowledge_refresh_report_template.md |
| Patched Files | policies/asset-management.md (add refresh lifecycle cross-reference), skills/orchestrator.md (add refresh-cycle scheduling awareness) |
| Dependencies | AI Decision Policy (5.1), Model/Pattern Registry (5.16) |
| Acceptance Evidence | Refresh workflow defines all six lifecycle phases; three cadences documented; governance gate for promotion requires operator approval; schema validates candidate records |

## 6.3 Control Metadata Lakehouse Standard (Ext 5.3 / Ext 6)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Context Model (6.1–6.2), Environment Scout capability |
| New Files | policies/control-metadata-lakehouse.md, schemas/control-metadata-lakehouse.schema.yaml, templates/notebooks/nb_control_lakehouse_init.py, templates/docs/control_metadata_data_dictionary_template.md, workflows/metadata-backfill.md |
| Patched Files | skills/environment-scout.md (add Lakehouse detection and validation), skills/orchestrator.md (add Lakehouse-existence prerequisite at G0), workflows/project-setup.md (add Lakehouse creation step), workflows/customer-onboarding.md (add Lakehouse standard reference), templates/validation/gate_g0_request.md (add Lakehouse-exists check) |
| Dependencies | None (foundational infrastructure) |
| Acceptance Evidence | Policy defines all 14 metadata domains; init notebook creates all domain tables; metadata-backfill workflow documents existing-environment discovery and backfill procedure; G0 request checklist blocks requests without valid Lakehouse; schema validates Lakehouse metadata structure |

## 6.4 Mapping, Business Rule, and Lineage Workbook Model (Ext 5.4)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Artifact-Centric Delivery (3.2), Source Data Analyst capability |
| New Files | policies/workbook-standards.md, templates/docs/mapping_workbook_template.md, templates/docs/business_rule_workbook_template.md, templates/docs/transformation_spec_workbook_template.md, templates/docs/dq_rule_workbook_template.md, templates/docs/business_glossary_template.md, templates/docs/signoff_tracker_template.md |
| Patched Files | skills/source-data-analyst.md (add workbook pre-population guidance), skills/dimensional-modeler.md (add workbook ingestion as input), skills/documentation-engineer.md (add workbook types to artifact inventory) |
| Dependencies | Control Metadata Lakehouse (5.3) |
| Acceptance Evidence | All six workbook templates contain actionable field guidance (no TODOs); policy defines lifecycle from generation through ingestion; skill files reference workbook inputs/outputs |

## 6.5 Data Contracts and Schema Drift Control (Ext 5.5)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Quality Gates (14.1, G3), Environment Scout capability, Approval Matrix (9.1) |
| New Files | policies/data-contracts-and-drift.md, schemas/data-contract.schema.yaml, schemas/drift-event.schema.yaml, templates/docs/data_contract_template.md, templates/validation/drift_classification_checklist.md |
| Patched Files | skills/environment-scout.md (add contract comparison to inspection), skills/fabric-engineer.md (add pre-execution drift check), templates/validation/gate_g3_data.md (add contract compliance check), policies/approval-matrix.md (add breaking-drift as risk trigger) |
| Dependencies | Control Metadata Lakehouse (5.3), Mapping Workbook Model (5.4) |
| Acceptance Evidence | Data contract schema validates; drift classification table (4 severity levels) implemented in policy; G3 checklist includes contract compliance; breaking drift triggers operator approval |

## 6.6 CI/CD, Environment Promotion, and Rehydration (Ext 5.6)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Release Management (16), Deployment Rules (16.2), Environment Scout |
| New Files | policies/cicd-promotion-rehydration.md, workflows/environment-promotion.md, templates/docs/rehydration_runbook_template.md |
| Patched Files | skills/fabric-engineer.md (add promotion and rehydration patterns), skills/environment-scout.md (add rehydration validation), policies/release-and-rollback.md (add promotion traceability cross-reference) |
| Dependencies | Control Metadata Lakehouse (5.3), Secure Execution Policy (5.15) |
| Acceptance Evidence | Promotion workflow defines dev→test→prod flow with per-environment approval alignment; rehydration runbook template contains step-by-step rebuild procedure; policy requires rehydration test per project |

## 6.7 Capacity, FinOps, and Performance Engineering (Ext 5.7)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Quality Gates (14.1, G3), Routing Manifest (5.4), Release Manifest (16.1) |
| New Files | policies/capacity-finops-performance.md, schemas/capacity-baseline.schema.yaml, templates/docs/capacity_impact_report_template.md |
| Patched Files | skills/fabric-engineer.md (add performance optimization section), skills/environment-scout.md (add capacity baseline capture), templates/validation/gate_g3_data.md (add performance validation checks), schemas/routing-manifest.schema.yaml (add capacity_budget optional field), schemas/release-manifest.schema.yaml (add capacity_impact optional field) |
| Dependencies | Control Metadata Lakehouse (5.3), Regression Harness (5.11) |
| Acceptance Evidence | Policy defines baseline capture, performance gates, and cost reporting; G3 checklist includes performance validation; routing manifest schema accepts capacity metadata; release manifest schema accepts capacity impact |

## 6.8 Incident and SRE Mode (Ext 5.8)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Control Plane (7.1), Approval Model (9.1), Execution Journal (15.1) |
| New Files | policies/incident-sre-mode.md, workflows/incident-response.md, schemas/incident-record.schema.yaml, schemas/known-error-record.schema.yaml, templates/docs/incident_report_template.md, templates/docs/post_incident_review_template.md |
| Patched Files | skills/orchestrator.md (add incident-mode execution context), policies/approval-matrix.md (add expedited approval paths for SEV-1/SEV-2 cross-reference) |
| Dependencies | Secure Execution Policy (5.15), Change Impact Analysis (5.14), Control Metadata Lakehouse (5.3) |
| Acceptance Evidence | Four-severity model defined; five-stage incident lifecycle documented; incident record schema validates; known-error record schema validates; post-incident review template actionable; expedited approval paths defined with post-action audit requirement |

## 6.9 Compliance and Governance Controls (Ext 5.9)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Security (17), Quality Gates (14.1, G1 and G5) |
| New Files | policies/compliance-governance-controls.md, schemas/data-classification-register.schema.yaml, templates/docs/data_classification_register_template.md, templates/docs/stewardship_assignment_template.md, templates/docs/access_evidence_template.md |
| Patched Files | skills/source-data-analyst.md (add data classification during profiling), templates/validation/gate_g1_design.md (add governance review check), templates/validation/gate_g5_delivery.md (add access evidence and classification completeness checks), policies/approval-matrix.md (add restricted-data trigger cross-reference) |
| Dependencies | Control Metadata Lakehouse (5.3), Access Bootstrap (5.10) |
| Acceptance Evidence | Four-tier data classification defined; sensitivity-driven controls documented per tier; G1 and G5 checklists include governance items; restricted-data artifacts always trigger operator approval |

## 6.10 Access Bootstrap and Identity Strategy (Ext 5.10)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Permission Model (17.4), Customer Onboarding (18.4) |
| New Files | policies/access-bootstrap-identity.md, schemas/access-specification.schema.yaml, templates/docs/access_bootstrap_spec_template.md |
| Patched Files | workflows/customer-onboarding.md (add access bootstrap as mandatory step), policies/security-and-governance.md (add identity separation cross-reference) |
| Dependencies | Compliance Controls (5.9) |
| Acceptance Evidence | Three-tier identity model aligned with core permission model; bootstrap procedure defined; access specification schema validates; onboarding workflow includes access bootstrap step |

## 6.11 Regression and Benchmark Harness (Ext 5.11)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Quality Gates (14.1, G3), Evidence Model |
| New Files | policies/regression-benchmark-harness.md, schemas/regression-report.schema.yaml, templates/notebooks/nb_regression_runner.py, templates/docs/regression_report_template.md |
| Patched Files | templates/validation/gate_g3_data.md (add regression comparison check), workflows/enhancement.md (add pre/post regression run steps), workflows/bug-fix.md (add pre/post regression run steps) |
| Dependencies | Control Metadata Lakehouse (5.3), Capacity/FinOps (5.7) |
| Acceptance Evidence | Harness components defined (baseline, expected outputs, runner, comparison, report); regression report schema validates; G3 checklist includes regression check; enhancement and bug-fix workflows include regression steps |

## 6.12 Service Packaging Guardrails (Ext 5.12)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Concurrency/Queue (7.7), Routing Manifest (5.4), Blocked State |
| New Files | policies/service-packaging-guardrails.md |
| Patched Files | policies/control-plane.md (add pause-specific reason codes to blocked state), schemas/routing-manifest.schema.yaml (add size_classification optional field), skills/request-analyst.md (add size classification guidance) |
| Dependencies | Core request lifecycle, Capability Maturity Matrix (5.21) |
| Acceptance Evidence | Four size categories defined with SLO targets; WIP limits documented; expedited work rules defined; pause/resume/rollover rules use canonical blocked state with documented reason codes |

## 6.13 Customer Portability and Exit Pack (Ext 5.13)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Customer Onboarding (18.4), Documentation Policy (13), Release Manifest (16.1) |
| New Files | policies/customer-portability-exit.md, workflows/customer-exit.md, templates/docs/exit_pack_manifest_template.md, templates/docs/rehydration_test_evidence_template.md |
| Patched Files | workflows/customer-onboarding.md (add exit-pack definition step), policies/documentation-standards.md (add exit-readiness cross-reference) |
| Dependencies | Control Metadata Lakehouse (5.3), CI/CD and Rehydration (5.6) |
| Acceptance Evidence | Seven exit packages defined; exit workflow documents full procedure; exit pack defined at onboarding (not at exit); rehydration test requirement documented; portability principles codified |

## 6.14 Change Impact and Blast Radius Analysis (Ext 5.14)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Routing Manifest (5.4), Quality Gates (14.1, G0), Approval Matrix (9.1) |
| New Files | policies/change-impact-blast-radius.md, schemas/impact-analysis-report.schema.yaml, templates/docs/impact_analysis_report_template.md |
| Patched Files | skills/orchestrator.md (add impact analysis pre-execution step), templates/validation/gate_g0_request.md (add impact analysis for Tier 2+ check), schemas/routing-manifest.schema.yaml (add blast_radius optional field), policies/approval-matrix.md (add high-blast-radius trigger cross-reference) |
| Dependencies | Control Metadata Lakehouse (5.3), Data Contracts (5.5) |
| Acceptance Evidence | Analysis process defined (dependency query, impact classification, quantification, approval implication, report); impact report schema validates; G0 checklist includes impact analysis for Tier 2+; high-blast-radius triggers elevated approval |

## 6.15 Secure Execution Policy and Sandbox Modes (Ext 5.15)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Non-Destructive Default (3.2), Permission Model (17.4), Approval Matrix (9.1) |
| New Files | policies/secure-execution-modes.md |
| Patched Files | skills/orchestrator.md (add execution mode selection and transition protocol), skills/environment-scout.md (add read-only as default session mode), policies/security-and-governance.md (add execution mode cross-reference) |
| Dependencies | Access Bootstrap (5.10), Incident Mode (5.8) |
| Acceptance Evidence | Six execution modes defined with permitted actions; mode transitions aligned with approval matrix; destructive action protections documented with enhanced logging requirements; incident mode elevation rules defined |

## 6.16 Model, Pattern, and Instruction Registry (Ext 5.16)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Reusable Assets (18.2), Template system |
| New Files | policies/model-pattern-registry.md, schemas/registry-asset.schema.yaml, schemas/evaluation-record.schema.yaml, templates/docs/registry_entry_template.md |
| Patched Files | policies/asset-management.md (add registry governance cross-reference), skills/orchestrator.md (add registry consultation during capability selection) |
| Dependencies | Continuous Knowledge Refresh (5.2), Regression Harness (5.11), AI Decision Policy (5.1) |
| Acceptance Evidence | Three registry types defined (model, pattern, instruction); evaluation framework documents benchmarking, deprecation, promotion, and fallback; registry asset schema validates; deprecated assets flagged with sunset date |

## 6.17 Reusable Pattern Library and Retrieval Layer (Ext 5.17)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Templates (18.2), Delivery capabilities (Fabric Engineer, Dimensional Modeler, Semantic Model Builder) |
| New Files | policies/pattern-library-retrieval.md, templates/docs/pattern_candidate_template.md |
| Patched Files | skills/fabric-engineer.md (add pattern retrieval protocol), skills/dimensional-modeler.md (add pattern retrieval protocol), skills/semantic-model-builder.md (add pattern retrieval protocol), skills/quality-assurance-analyst.md (add pattern compliance check at G2) |
| Dependencies | Model/Pattern Registry (5.16), AI Decision Policy (5.1) |
| Acceptance Evidence | Six pattern categories defined; retrieval logic documented (identify, query, rank, present, fallback); pattern candidate flagging defined for from-scratch solutions; G2 checklist includes pattern compliance |

## 6.18 Cross-Customer Isolation and Provenance Enforcement (Ext 5.18)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Customer Isolation (17.2), Reusable Assets (18.2), Quality Gates |
| New Files | policies/provenance-enforcement.md, templates/validation/provenance_validation_checklist.md |
| Patched Files | policies/customer-isolation.md (add provenance enforcement cross-reference), skills/quality-assurance-analyst.md (add provenance validation at every gate), templates/validation/gate_g2_code.md through gate_g5_delivery.md (add provenance check items) |
| Dependencies | Pattern Library (5.17), Compliance Controls (5.9) |
| Acceptance Evidence | Provenance metadata requirements defined (customer_id, project_id, request_id, capability, timestamp, version); cross-customer validation documented; pattern abstraction process documented; every gate checklist includes provenance check |

## 6.19 Change Windows and Freeze Policy (Ext 5.19)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Control Plane (7.1), Customer Context (6.1.1), Blocked State |
| New Files | policies/change-windows-freeze.md |
| Patched Files | schemas/customer-context.schema.yaml (add change_windows and freeze_periods optional fields), skills/orchestrator.md (add window-awareness before execution), policies/control-plane.md (add freeze_period as blocked reason code) |
| Dependencies | Incident Mode (5.8), Core control plane |
| Acceptance Evidence | Standard change windows and freeze periods defined; customer context schema accepts window/freeze fields; orchestrator checks window before execution; emergency exception process documented for SEV-1/SEV-2 |

## 6.20 Post-Delivery Learning Loop (Ext 5.20)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Observability (15), Asset Management (18.3), Execution Journal |
| New Files | policies/post-delivery-learning.md, workflows/post-delivery-review.md, schemas/learning-record.schema.yaml, templates/docs/learning_record_template.md |
| Patched Files | skills/orchestrator.md (add post-closure learning capture step), policies/observability-and-metrics.md (add learning metrics cross-reference) |
| Dependencies | Knowledge Refresh (5.2), Pattern Library (5.17), AI Decision Policy (5.1), Regression Harness (5.11), Control Metadata Lakehouse (5.3) |
| Acceptance Evidence | Five learning capture points defined (near-miss, defect, pattern candidate, calibration, efficiency); promotion process routed through knowledge refresh; learning record schema validates; post-delivery review workflow documents full procedure |

## 6.21 Internal Capability Maturity Matrix (Ext 5.21)

| Dimension | Detail |
|-----------|--------|
| Core Extended | Classification (5.2), Routing Manifest (5.4), Approval Matrix (9.1) |
| New Files | policies/capability-maturity-matrix.md, schemas/maturity-assessment.schema.yaml, templates/docs/maturity_assessment_template.md |
| Patched Files | skills/request-analyst.md (add maturity-aware capability selection), schemas/routing-manifest.schema.yaml (add capability_maturity optional field), policies/approval-matrix.md (add M1/M2 always-require-approval cross-reference) |
| Dependencies | Observability (15), Regression Harness (5.11), Pattern Library (5.17), Post-Delivery Learning (5.20) |
| Acceptance Evidence | Four maturity levels defined (M1–M4) with delivery count thresholds; assessment criteria documented; M1/M2 capabilities require operator approval regardless of tier; routing manifest carries maturity metadata; quarterly assessment cadence documented |

\newpage

# 7. Required Repository Delta Plan

This section defines every new file and every patched file, organized by repository area.

## 7.1 New Policy Modules (14 files)

| # | File Path | Purpose | Ext Section |
|---|-----------|---------|-------------|
| 1 | policies/ai-decision-policy.md | Four decision categories, confidence thresholds, grounding requirements, fallback behavior, audit logging | 5.1 |
| 2 | policies/knowledge-refresh.md | Refresh lifecycle (detect→assess→validate→approve→promote→deprecate), three cadences, governance rules | 5.2 |
| 3 | policies/control-metadata-lakehouse.md | Mandatory Lakehouse standard, 14 metadata domains, system-of-record role, greenfield/backfill behavior, governance | 5.3/6 |
| 4 | policies/workbook-standards.md | Six workbook types, lifecycle (generate→review→ingest→update), ingestion into Lakehouse | 5.4 |
| 5 | policies/data-contracts-and-drift.md | Contract structure, four drift classifications, detection integration, remediation rules | 5.5 |
| 6 | policies/cicd-promotion-rehydration.md | Promotion model (dev→test→prod), rehydration principles, rebuild requirements | 5.6 |
| 7 | policies/capacity-finops-performance.md | Baseline capture, budget awareness, performance gates, optimization loops, cost reporting | 5.7 |
| 8 | policies/incident-sre-mode.md | Four-severity model, five-stage incident lifecycle, known-error database, post-incident review | 5.8 |
| 9 | policies/compliance-governance-controls.md | Data classification taxonomy, sensitivity-driven controls, stewardship, access evidence, governance audit | 5.9 |
| 10 | policies/access-bootstrap-identity.md | Three-tier identity model, bootstrap procedure, least-privilege, identity separation | 5.10 |
| 11 | policies/regression-benchmark-harness.md | Baseline capture, expected outputs, regression runner, performance comparison, report format | 5.11 |
| 12 | policies/service-packaging-guardrails.md | Four sizes, WIP limits, expedited rules, pause/resume/rollover | 5.12 |
| 13 | policies/customer-portability-exit.md | Seven exit packages, portability principles, exit-pack-at-onboarding rule, rehydration testing | 5.13 |
| 14 | policies/change-impact-blast-radius.md | Dependency query, impact classification, blast radius quantification, approval implications | 5.14 |

**Additional policy files that consolidate closely related capabilities:**

| # | File Path | Purpose | Ext Section |
|---|-----------|---------|-------------|
| 15 | policies/secure-execution-modes.md | Six execution modes, transitions, destructive action protections | 5.15 |
| 16 | policies/model-pattern-registry.md | Three registry types, evaluation framework, deprecation lifecycle | 5.16 |
| 17 | policies/pattern-library-retrieval.md | Six pattern categories, retrieval logic, candidate flagging | 5.17 |
| 18 | policies/provenance-enforcement.md | Provenance metadata requirements, cross-customer validation, abstraction process | 5.18 |
| 19 | policies/change-windows-freeze.md | Standard windows, freeze periods, emergency exceptions, autonomous scheduling | 5.19 |
| 20 | policies/post-delivery-learning.md | Five capture points, promotion process, controlled improvement | 5.20 |
| 21 | policies/capability-maturity-matrix.md | Four maturity levels, assessment criteria, service implications | 5.21 |

**Total new policy files: 21**

## 7.2 New Workflow Modules (4 files)

| # | File Path | Purpose | Ext Section |
|---|-----------|---------|-------------|
| 1 | workflows/knowledge-refresh.md | Step-by-step knowledge refresh execution per cadence | 5.2 |
| 2 | workflows/incident-response.md | Step-by-step incident response from detection through post-incident review | 5.8 |
| 3 | workflows/customer-exit.md | Step-by-step customer exit and exit-pack assembly | 5.13 |
| 4 | workflows/post-delivery-review.md | Step-by-step post-delivery learning capture and routing | 5.20 |

**Additional workflow that supports the Control Metadata Lakehouse:**

| # | File Path | Purpose | Ext Section |
|---|-----------|---------|-------------|
| 5 | workflows/metadata-backfill.md | Step-by-step metadata backfill for existing environments | 5.3/6.3 |
| 6 | workflows/environment-promotion.md | Step-by-step environment promotion dev→test→prod | 5.6 |

**Total new workflow files: 6**

## 7.3 New Schema Modules (12 files)

| # | File Path | Purpose | Ext Section |
|---|-----------|---------|-------------|
| 1 | schemas/ai-decision-record.schema.yaml | Decision ID, category, evidence refs, confidence, grounding, outcome, actor | 5.1 |
| 2 | schemas/knowledge-refresh-candidate.schema.yaml | Candidate ID, source, classification, assessment, validation status, promotion record | 5.2 |
| 3 | schemas/control-metadata-lakehouse.schema.yaml | Lakehouse name, project ref, domain table inventory, creation status, governance metadata | 5.3/6 |
| 4 | schemas/data-contract.schema.yaml | Entity, columns with types/constraints, volume/freshness/quality expectations, signoff | 5.5 |
| 5 | schemas/drift-event.schema.yaml | Drift type, severity, affected entity, detection point, response action, contract ref | 5.5 |
| 6 | schemas/capacity-baseline.schema.yaml | SKU, utilization baseline, budget constraints, performance thresholds | 5.7 |
| 7 | schemas/incident-record.schema.yaml | Severity, timeline, affected assets, root cause, remediation, resolution, linked requests | 5.8 |
| 8 | schemas/known-error-record.schema.yaml | Error ID, root cause, symptoms, workaround, permanent fix status, linked incident | 5.8 |
| 9 | schemas/data-classification-register.schema.yaml | Entity, classification tier, sensitivity label, steward, controls applied | 5.9 |
| 10 | schemas/access-specification.schema.yaml | Identity type, workspace scope, required roles, permissions, credential refs, review schedule | 5.10 |
| 11 | schemas/regression-report.schema.yaml | Baseline ref, comparison results, deviations, classification (match/acceptable/regression/improvement) | 5.11 |
| 12 | schemas/impact-analysis-report.schema.yaml | Change target, dependency graph results, affected assets by type, risk per asset, approval implication | 5.14 |

**Additional schemas:**

| # | File Path | Purpose | Ext Section |
|---|-----------|---------|-------------|
| 13 | schemas/learning-record.schema.yaml | Record type (near-miss/defect/pattern-candidate/calibration/efficiency), root cause, linked request, promotion status | 5.20 |
| 14 | schemas/registry-asset.schema.yaml | Asset ID, type (model/pattern/instruction), version, validation status, usage count, deprecation info | 5.16 |
| 15 | schemas/evaluation-record.schema.yaml | Asset ref, benchmark results, recommendation (promote/deprecate/retain), evaluator, timestamp | 5.16 |
| 16 | schemas/maturity-assessment.schema.yaml | Capability, level (M1–M4), delivery count, first-pass rate, rework rate, defect rate, assessment date | 5.21 |

**Total new schema files: 16**

## 7.4 New Template Modules

### 7.4.1 New Document Templates (16 files)

| # | File Path | Purpose |
|---|-----------|---------|
| 1 | templates/docs/ai_decision_package_template.md | Structured decision evidence package for operator review |
| 2 | templates/docs/knowledge_refresh_report_template.md | Refresh cycle report (candidates, assessments, promotions) |
| 3 | templates/docs/control_metadata_data_dictionary_template.md | Data dictionary for Control Metadata Lakehouse domain tables |
| 4 | templates/docs/mapping_workbook_template.md | Source-to-target mapping workbook structure |
| 5 | templates/docs/business_rule_workbook_template.md | Business rule register workbook structure |
| 6 | templates/docs/transformation_spec_workbook_template.md | Transformation specification workbook structure |
| 7 | templates/docs/dq_rule_workbook_template.md | Data quality rule register workbook structure |
| 8 | templates/docs/business_glossary_template.md | Business glossary workbook structure |
| 9 | templates/docs/signoff_tracker_template.md | Customer signoff tracker structure |
| 10 | templates/docs/data_contract_template.md | Data contract definition per entity |
| 11 | templates/docs/capacity_impact_report_template.md | Capacity impact assessment per release |
| 12 | templates/docs/incident_report_template.md | Incident record and timeline |
| 13 | templates/docs/post_incident_review_template.md | Post-incident review with root cause analysis |
| 14 | templates/docs/data_classification_register_template.md | Entity classification register |
| 15 | templates/docs/stewardship_assignment_template.md | Data domain stewardship register |
| 16 | templates/docs/access_evidence_template.md | Access evidence per production deployment |

| # | File Path | Purpose |
|---|-----------|---------|
| 17 | templates/docs/access_bootstrap_spec_template.md | Access bootstrap specification for customer IT |
| 18 | templates/docs/regression_report_template.md | Regression run results and comparison |
| 19 | templates/docs/exit_pack_manifest_template.md | Exit pack inventory with completeness scoring |
| 20 | templates/docs/rehydration_test_evidence_template.md | Rehydration test results |
| 21 | templates/docs/rehydration_runbook_template.md | Step-by-step environment rebuild |
| 22 | templates/docs/impact_analysis_report_template.md | Change impact and blast radius report |
| 23 | templates/docs/learning_record_template.md | Post-delivery learning record |
| 24 | templates/docs/registry_entry_template.md | Registry asset entry (model, pattern, instruction) |
| 25 | templates/docs/maturity_assessment_template.md | Quarterly capability maturity assessment |
| 26 | templates/docs/pattern_candidate_template.md | Pattern candidate record for post-delivery review |

**Total new document templates: 26**

### 7.4.2 New Notebook Templates (2 files)

| # | File Path | Purpose |
|---|-----------|---------|
| 1 | templates/notebooks/nb_control_lakehouse_init.py | Creates Control Metadata Lakehouse and initializes all 14 domain table schemas |
| 2 | templates/notebooks/nb_regression_runner.py | Executes regression comparison against baselines and expected outputs |

**Considered but scoped to optional future phase:**

- nb_control_lakehouse_backfill.py — Backfill notebook for existing environments. Implemented as a workflow reference with notebook guidance rather than a standalone template, because backfill requirements vary significantly per customer.

**Total new notebook templates: 2**

### 7.4.3 New Validation Assets (2 files)

| # | File Path | Purpose |
|---|-----------|---------|
| 1 | templates/validation/provenance_validation_checklist.md | Per-gate provenance metadata verification checklist |
| 2 | templates/validation/drift_classification_checklist.md | Schema drift classification and response decision checklist |

**Total new validation assets: 2**

## 7.5 Existing Files That Must Be Patched

### 7.5.1 Skill File Patches (8 of 9 skill files)

| File | Patch Description |
|------|-------------------|
| skills/request-analyst.md | Add: AI-Assisted decision classification guidance, size classification for service packaging, maturity-aware capability selection, impact analysis trigger for Tier 2+ |
| skills/environment-scout.md | Add: Control Metadata Lakehouse detection and validation, contract comparison during inspection, capacity baseline capture, read-only default session mode, rehydration validation |
| skills/source-data-analyst.md | Add: Workbook pre-population guidance, data classification during profiling |
| skills/dimensional-modeler.md | Add: AI-Preferred grounding requirements for model inference, workbook ingestion as input, pattern retrieval protocol |
| skills/fabric-engineer.md | Add: Pre-execution drift check, promotion and rehydration patterns, performance optimization section, pattern retrieval protocol |
| skills/semantic-model-builder.md | Add: Pattern retrieval protocol |
| skills/quality-assurance-analyst.md | Add: Provenance validation at every gate, pattern compliance check at G2, decision-audit verification |
| skills/orchestrator.md | Add: Decision-classification protocol, Lakehouse-existence prerequisite at G0, execution mode selection, window-awareness, incident-mode context, impact analysis pre-execution, post-closure learning capture, registry consultation, refresh-cycle awareness |

**Note:** skills/documentation-engineer.md receives a minor patch to add workbook types to its artifact inventory. This is counted as a ninth patched skill file.

### 7.5.2 Policy File Patches (5 of 12 policy files)

| File | Patch Description |
|------|-------------------|
| policies/approval-matrix.md | Add: Cross-references to breaking-drift trigger, restricted-data trigger, high-blast-radius trigger, M1/M2 always-require-approval, decision-category linkage, expedited incident approval paths |
| policies/control-plane.md | Add: Pause-specific reason codes (paused_by_operator, paused_by_customer, freeze_period) to blocked state documentation |
| policies/security-and-governance.md | Add: Cross-references to execution modes, identity separation, access bootstrap |
| policies/asset-management.md | Add: Cross-references to knowledge refresh lifecycle, registry governance |
| policies/release-and-rollback.md | Add: Cross-reference to promotion traceability |

**Additional patches:**

| File | Patch Description |
|------|-------------------|
| policies/documentation-standards.md | Add: Exit-readiness cross-reference |
| policies/observability-and-metrics.md | Add: Learning metrics cross-reference, new metric definitions from Extension Pack Section 12 |

### 7.5.3 Workflow File Patches (4 of 10 workflow files)

| File | Patch Description |
|------|-------------------|
| workflows/customer-onboarding.md | Add: Access bootstrap as mandatory step, exit-pack definition step, Lakehouse standard reference |
| workflows/project-setup.md | Add: Control Metadata Lakehouse creation step |
| workflows/enhancement.md | Add: Pre/post regression run steps |
| workflows/bug-fix.md | Add: Pre/post regression run steps |

### 7.5.4 Schema File Patches (2 of 12 schema files)

| File | Patch Description |
|------|-------------------|
| schemas/routing-manifest.schema.yaml | Add optional fields: capacity_budget, size_classification, blast_radius, capability_maturity (per-step) |
| schemas/customer-context.schema.yaml | Add optional fields: change_windows, freeze_periods |

**Note:** schemas/release-manifest.schema.yaml receives an optional capacity_impact field addition.

### 7.5.5 Validation Checklist Patches (6 of 6 validation files)

| File | Patch Description |
|------|-------------------|
| templates/validation/gate_g0_request.md | Add: Lakehouse-exists check, impact analysis for Tier 2+, decision-audit verification |
| templates/validation/gate_g1_design.md | Add: Governance review check (classification, stewardship), decision-audit verification |
| templates/validation/gate_g2_code.md | Add: Pattern compliance check, provenance check, decision-audit verification |
| templates/validation/gate_g3_data.md | Add: Contract compliance check, performance validation check, regression comparison check |
| templates/validation/gate_g4_docs.md | Add: Provenance check, decision-audit verification |
| templates/validation/gate_g5_delivery.md | Add: Access evidence check, classification completeness check, provenance check, decision-audit verification |

### 7.5.6 Root-Level File Patches (2 files)

| File | Patch Description |
|------|-------------------|
| CLAUDE.md | Add: Module loading references for all new policy/workflow files; summary entries for AI Decision Policy, Control Metadata Lakehouse, Secure Execution Modes, Incident Mode, and Capability Maturity; updated file count |
| README.md | Add: v3.3.1 upgrade section documenting new capabilities and repo structure changes |

## 7.6 Summary File Count

| Category | New Files | Patched Files | Unchanged Files |
|----------|----------|--------------|----------------|
| Root (CLAUDE.md, README, .gitignore) | 0 | 2 | 1 |
| Skills | 0 | 9 | 0 |
| Policies | 21 | 7 | 5 |
| Workflows | 6 | 4 | 6 |
| Schemas | 16 | 3 | 9 |
| Templates/notebooks | 2 | 0 | 7 |
| Templates/pipelines | 0 | 0 | 3 |
| Templates/models | 0 | 0 | 4 |
| Templates/dax | 0 | 0 | 5 |
| Templates/docs | 26 | 0 | 7 |
| Templates/validation | 2 | 6 | 0 |
| Customers | 0 | 0 | 1 |
| **Totals** | **73** | **31** | **48** |

**Baseline: 79 files. After upgrade: 79 + 73 = 152 files.** (31 of the 79 baseline files are patched; 48 remain unchanged.)

\newpage

# 8. Root CLAUDE.md Change Strategy

## 8.1 What Must Change

The root CLAUDE.md currently contains approximately 200–400 lines. The v3.3.1 upgrade adds the following to it:

**New Module Loading References (approximately 20 lines):** Under the existing Module Loading Instructions section, add explicit file paths for the twenty-one new policy files, six new workflow files, and note the existence of sixteen new schemas and thirty new templates. Group these as "v3.3 Extension Modules" with a one-line description of each group.

**New Summary Entries (approximately 15 lines):** Add concise summary entries for the five highest-impact new capabilities that affect cross-cutting behavior:

1. AI Decision Policy — one-line summary referencing /policies/ai-decision-policy.md
2. Control Metadata Lakehouse — one-line summary referencing /policies/control-metadata-lakehouse.md
3. Secure Execution Modes — one-line summary referencing /policies/secure-execution-modes.md
4. Incident/SRE Mode — one-line summary referencing /policies/incident-sre-mode.md
5. Capability Maturity Matrix — one-line summary referencing /policies/capability-maturity-matrix.md

**Updated New Request Handling Procedure (approximately 5 lines):** Add steps for: (a) verify Control Metadata Lakehouse exists at G0, (b) classify decisions per AI Decision Policy, (c) check change window before execution, (d) capture learning records post-delivery.

**Updated File Count (1 line):** Change the stated file count from 79 to 152.

## 8.2 What Must Remain Out of It

The root CLAUDE.md must not contain:

- Detailed decision category definitions (belong in policies/ai-decision-policy.md)
- Full Lakehouse domain table specifications (belong in policies/control-metadata-lakehouse.md)
- Incident severity definitions (belong in policies/incident-sre-mode.md)
- Data contract structures (belong in policies/data-contracts-and-drift.md)
- Maturity level definitions (belong in policies/capability-maturity-matrix.md)
- Pattern retrieval logic (belong in policies/pattern-library-retrieval.md)
- Any content that restates existing core contracts already summarized in the root

## 8.3 How It Should Reference New Modules

Follow the existing pattern: the root CLAUDE.md contains a Module Loading Instructions section with explicit file paths. New modules are added to this section grouped under a "v3.3 Extension Pack Modules" subsection. Each entry follows the format: `- /policies/{filename}.md — {one-line purpose}`.

## 8.4 Target Size After Patch

The root CLAUDE.md should grow from approximately 200–400 lines to approximately 240–450 lines. This remains within the thin-core discipline. If the result approaches 450 lines, review for any restated content that should be removed and replaced with a module reference.

\newpage

# 9. Skill / Policy / Workflow / Schema / Template Change Plan

## 9.1 Skills Directory Changes

No new skill files are added. The nine-capability model is preserved. All nine existing skill files receive targeted patches that append new sections without modifying existing content. The patches add:

**Cross-cutting additions to all or most skills:**

- AI Decision Policy reference: each skill file gains a "Decision Classification" section that identifies which of its decisions are Deterministic Required, AI-Assisted, AI-Preferred, or Human Approval Required. This section references /policies/ai-decision-policy.md for the full policy.
- Pattern retrieval protocol: skills that produce technical artifacts (fabric-engineer, dimensional-modeler, semantic-model-builder) gain a "Pattern Retrieval" section that instructs the capability to query the pattern library before solving from scratch.
- Provenance metadata: all skills gain a statement that every generated artifact must carry provenance metadata (customer_id, project_id, request_id, capability, timestamp, version).

**Skill-specific additions** are defined in Section 6 (Capability-to-Implementation Translation Matrix) under the Patched Files row for each capability.

## 9.2 Policies Directory Changes

The policies directory grows from 12 files to 33 files (21 new). Existing policy files receive targeted patches as defined in Section 7.5.2. The new policy files are organized by concern domain:

- **AI and Autonomy (4 files):** ai-decision-policy.md, knowledge-refresh.md, post-delivery-learning.md, capability-maturity-matrix.md
- **Metadata and Contracts (3 files):** control-metadata-lakehouse.md, workbook-standards.md, data-contracts-and-drift.md
- **Delivery Assurance (4 files):** cicd-promotion-rehydration.md, regression-benchmark-harness.md, change-impact-blast-radius.md, incident-sre-mode.md
- **Security and Governance (4 files):** secure-execution-modes.md, compliance-governance-controls.md, access-bootstrap-identity.md, provenance-enforcement.md
- **Service Operations (3 files):** service-packaging-guardrails.md, capacity-finops-performance.md, customer-portability-exit.md
- **Scheduling and Assets (3 files):** change-windows-freeze.md, model-pattern-registry.md, pattern-library-retrieval.md

## 9.3 Workflows Directory Changes

The workflows directory grows from 10 files to 16 files (6 new). Existing workflow files receive targeted patches as defined in Section 7.5.3. New workflows:

- knowledge-refresh.md — Covers detection, assessment, validation, approval, promotion, and deprecation phases across three cadences.
- incident-response.md — Covers detection, triage, remediation, resolution, and post-incident review across four severity levels.
- customer-exit.md — Covers exit-pack assembly, rehydration test, customer handoff, and engagement closure.
- post-delivery-review.md — Covers learning capture (five types), promotion routing, and feedback into knowledge refresh.
- metadata-backfill.md — Covers existing-environment metadata discovery, normalization, and loading into Control Metadata Lakehouse.
- environment-promotion.md — Covers artifact promotion dev→test→prod with approval, versioning, and traceability requirements.

## 9.4 Schemas Directory Changes

The schemas directory grows from 12 files to 28 files (16 new). Two existing schemas receive optional field additions (routing-manifest and customer-context) as defined in Section 7.5.4. One additional existing schema (release-manifest) receives an optional field addition.

All new schemas follow the existing conventions: valid YAML, schema_version header, all fields with types and descriptions, required versus optional markers, example values, enum values where applicable. Status fields in any new schema that references request state enumerate exactly the twelve canonical states.

## 9.5 Templates Directory Changes

The templates directory gains 30 new files: 26 document templates, 2 notebook templates, and 2 validation assets. No existing templates are modified in content; the 6 existing validation checklists receive appended check items.

Document templates follow the three-tier content rule: no TODOs, no empty stubs, no TBDs. Each template section contains actionable guidance for what content belongs there. Notebook templates follow existing conventions: valid PySpark, parameterized variables, header blocks, error handling, logging.

\newpage

# 10. Control Metadata Lakehouse Implementation Plan

## 10.1 Required Implementation Assets

The Control Metadata Lakehouse implementation requires the following repository assets:

| Asset Type | File | Purpose |
|------------|------|---------|
| Policy | policies/control-metadata-lakehouse.md | Mandatory Lakehouse standard, all 14 domains, system-of-record rules, governance, naming |
| Schema | schemas/control-metadata-lakehouse.schema.yaml | Machine-readable contract for Lakehouse metadata structure |
| Notebook | templates/notebooks/nb_control_lakehouse_init.py | PySpark notebook that creates the Lakehouse and initializes all domain table schemas |
| Workflow | workflows/metadata-backfill.md | Step-by-step procedure for backfilling metadata from existing environments |
| Workflow patch | workflows/project-setup.md (patched) | Adds Lakehouse creation as a mandatory step during project setup |
| Validation patch | templates/validation/gate_g0_request.md (patched) | Adds Lakehouse-exists check that blocks requests without a valid Control Metadata Lakehouse |
| Doc template | templates/docs/control_metadata_data_dictionary_template.md | Data dictionary for all domain tables |

## 10.2 Metadata Domain Definitions

The policy file must define all fourteen metadata domains with their table prefix, purpose, and key entities:

| Domain | Table Prefix | Key Entities |
|--------|-------------|--------------|
| Environment and Inventory | env_ | Workspaces, Lakehouses, Warehouses, tables, pipelines, notebooks, semantic models |
| Source Catalog | src_ | Source systems, entities, columns, profiling statistics |
| Target Catalog | tgt_ | Target entities by layer, columns, SCD type, surrogate key strategy |
| Source-to-Target Mappings | map_ | Source column, target column, transformation type, signoff status |
| Business Rules | rule_biz_ | Rule ID, description, affected entities, logic, approval status |
| Transformation Rules | rule_transform_ | Entity, transformation type, logic expression, dependencies |
| Data Quality Rules | rule_dq_ | Check type, threshold, severity, remediation, last execution result |
| Lineage and Dependency | lineage_ | Source node, target node, relationship type, impact radius |
| Request and Run Journals | journal_ | Request summaries, run records, timing, errors |
| Approvals and Release Evidence | approval_ | Approval records, release manifests, gate results |
| AI Decision Records | ai_ | Decision ID, category, evidence, confidence, outcome |
| Model and Pattern Registry Refs | registry_ | Asset ID, version, usage context |
| Standards Refresh and Knowledge | knowledge_ | Refresh event, validated change, applied version |
| Generated Artifact Registry | artifact_ | Artifact name, type, version, path, export status |

## 10.3 Generated Outputs

The policy must document that the following outputs are generated from Lakehouse contents:

1. Mapping Workbook — from source-to-target mappings, source and target catalogs
2. Business Rule Workbook — from business rules domain
3. Transformation Specification — from transformation rules and mapping linkages
4. Lineage Report — from lineage and dependency model
5. Data Dictionary — from source catalog, target catalog, business glossary
6. Object Inventory — from environment and inventory domain
7. Impact Analysis Report — from lineage model, data contracts, blast radius queries
8. Release Manifest — from approvals, quality evidence, artifact registry
9. Handoff Package — from all domains combined

## 10.4 Greenfield vs Existing-Environment Support

The policy must define behavior for both scenarios:

**Greenfield:** The nb_control_lakehouse_init.py notebook creates the Lakehouse as lh_control_{project-id} in the development workspace and initializes all fourteen domain tables with empty schemas.

**Existing environment:** The Environment Scout detects whether a Control Metadata Lakehouse exists. If not, it creates one. The metadata-backfill workflow handles discovery, normalization, and loading of existing metadata.

## 10.5 Control and Governance

The policy must establish:

- The Lakehouse is subject to the same governance as production data assets
- Schema changes to the Lakehouse require operator approval
- Access is restricted to the delivery identity
- The Lakehouse is the single source of truth; if a conflict exists between a Lakehouse record and a downstream artifact, the Lakehouse is authoritative
- The Lakehouse naming follows the project naming convention: lh_control_{project-id}

\newpage

# 11. AI Decision, Registry, and Learning Implementation Plan

## 11.1 AI Decision Policy Assets

### 11.1.1 Policy File: policies/ai-decision-policy.md

This file is the authoritative source for the AI decision framework. It must define:

**Four decision categories with explicit decision-routing rules:**

- **Deterministic Required:** Naming conventions, state transitions, schema validation, approval routing. Rule reference only. No reasoning trace needed. No approval needed. Example decisions listed.
- **AI-Assisted:** Complexity tier classification, entry-point detection, clarification assessment. Rule reference plus reasoning trace. Confidence score above 0.8 threshold. Auto-progress with audit trail. Example decisions listed.
- **AI-Preferred with Grounding:** Dimensional model inference, SCD strategy selection, performance optimization, pattern selection. Evidence retrieval required (profiling data, pattern library match, prior project reference, external documentation, or ADR). Confidence score mandatory. Operator review at quality gate. Example decisions listed.
- **Human Approval Required:** Production deployment, schema-breaking changes, security changes, data rollback artifacts, customer-facing deliverables, any below-threshold confidence. Full evidence package for operator. Explicit approval per canonical matrix. Example decisions listed.

**Grounding requirements:** At least one evidence type must be retrieved and cited for AI-Preferred decisions. If no evidence retrievable, escalate to Human Approval Required.

**Confidence handling:** Three bands (High >0.8, Medium 0.5–0.8, Low <0.5) with behavior rules for each.

**Fallback behavior:** Halt autonomous progression, record decision point, present structured decision package to operator, transition to awaiting_approval if decision gates further execution.

**Audit logging:** Every decision produces a structured record per the ai-decision-record schema.

### 11.1.2 Schema File: schemas/ai-decision-record.schema.yaml

Fields: decision_id, request_id, step_id, category (enum: deterministic_required, ai_assisted, ai_preferred_grounded, human_approval_required), description, evidence_references (list), confidence_score (float, nullable for deterministic), grounding_citations (list, nullable), outcome, actor (system/operator), timestamp.

### 11.1.3 Template File: templates/docs/ai_decision_package_template.md

Structured template for the evidence package presented to operators when escalation occurs. Sections: Decision Context, Question, Options Considered (with pros/cons), Available Evidence, Recommended Path, Risk Assessment, Confidence Level, Grounding Citations.

### 11.1.4 Skill File Patches

Each of the nine skill files gains a "Decision Classification" section that identifies which decisions within that capability's scope fall into each category. The orchestrator skill gains the master decision-classification protocol that routes decisions at execution time.

## 11.2 Model/Pattern/Instruction Registry Assets

### 11.2.1 Policy File: policies/model-pattern-registry.md

Defines three registry types (model, pattern, instruction) with lifecycle: creation → validation → promotion → active → evaluation → deprecation/retention. Evaluation framework covers benchmarking (via regression harness), deprecation criteria, promotion criteria, and fallback rules.

### 11.2.2 Policy File: policies/pattern-library-retrieval.md

Defines six pattern categories (ingestion, transformation, orchestration, modeling, DAX, testing). Documents retrieval logic: identify problem type → query registry → filter by approved status → rank by relevance/usage/recency → present recommendation → fallback to from-scratch with pattern-candidate flag.

### 11.2.3 Schema Files

- schemas/registry-asset.schema.yaml: asset_id, type (model/pattern/instruction), name, version, description, validation_status (candidate/approved/deprecated), applicable_scenarios, known_limitations, usage_count, created_at, deprecated_at, sunset_date.
- schemas/evaluation-record.schema.yaml: evaluation_id, asset_id, benchmark_results, recommendation (promote/deprecate/retain/fallback), evaluator, timestamp, evidence_references.

### 11.2.4 Template File: templates/docs/registry_entry_template.md

Structured template for documenting a registry asset entry. Sections: Asset Identity, Description, Applicable Scenarios, Known Limitations, Validation Evidence, Customization Points, Dependencies.

## 11.3 Learning Loop Assets

### 11.3.1 Policy File: policies/post-delivery-learning.md

Defines five learning capture points: near-miss (gate failure then rework success), defect (post-delivery bug linked to prior delivery), pattern candidate (from-scratch solution passes all gates), calibration (confidence vs actual outcome), efficiency (cycle time vs estimate). Promotion process routes all learning records through knowledge refresh for validation and approval before entering the shared system.

### 11.3.2 Workflow File: workflows/post-delivery-review.md

Step-by-step procedure: (1) Compare AI decision confidence to actual outcomes, (2) Identify near-misses from gate failure/rework events, (3) Flag from-scratch solutions as pattern candidates, (4) Record efficiency deviations, (5) Produce learning records, (6) Route candidates to knowledge refresh.

### 11.3.3 Schema File: schemas/learning-record.schema.yaml

Fields: record_id, request_id, record_type (near_miss/defect/pattern_candidate/calibration/efficiency), description, root_cause (nullable), linked_adr (nullable), linked_pattern_candidate (nullable), promotion_status (captured/submitted/validated/promoted/rejected), timestamp.

## 11.4 Knowledge Refresh Assets

### 11.4.1 Policy File: policies/knowledge-refresh.md

Defines six-phase lifecycle (detection → assessment → validation → approval → promotion → deprecation) across three cadences (urgent: 48 hours, standard: monthly, strategic: quarterly). Governance rule: no unvalidated knowledge in customer delivery.

### 11.4.2 Workflow File: workflows/knowledge-refresh.md

Step table per cadence with entry conditions, required inputs, expected outputs, and approval points. All state references use canonical states.

### 11.4.3 Schema File: schemas/knowledge-refresh-candidate.schema.yaml

Fields: candidate_id, source (release_notes/documentation/community/operator/learning_loop), classification (critical/standard/informational/not_applicable), description, affected_assets, assessment_status, validation_evidence, approval_record, promotion_record, timestamp.

## 11.5 Capability Maturity Assets

### 11.5.1 Policy File: policies/capability-maturity-matrix.md

Defines four levels: M1 (experimental, <3 deliveries, full human review), M2 (controlled beta, 3+ deliveries, human review at critical points), M3 (launch ready, 10+ deliveries, >85% first-pass rate, standard controls), M4 (optimized, <10% rework, active baselines, full autonomous within governed boundaries). Assessment criteria: delivery count, first-pass rate, rework rate, defect rate, pattern coverage, baseline availability. Quarterly assessment cadence.

### 11.5.2 Schema File: schemas/maturity-assessment.schema.yaml

Fields: assessment_id, capability, level (M1/M2/M3/M4), delivery_count, first_pass_rate, rework_rate, defect_rate, pattern_coverage, baseline_availability, assessment_date, assessor, evidence_references.

### 11.5.3 Template File: templates/docs/maturity_assessment_template.md

Quarterly assessment template with per-capability rows, metric columns, level determination, and promotion/demotion recommendations.

\newpage

# 12. Delivery Assurance Implementation Plan

## 12.1 Data Contracts and Drift Control

**Policy:** policies/data-contracts-and-drift.md defines contract structure (entity, columns, types, constraints, volume, freshness, quality, signoff), four drift classifications (additive non-breaking, modification non-breaking, modification breaking, destructive breaking), detection integration (pre-execution and post-ingestion), and remediation rules per classification.

**Schemas:** schemas/data-contract.schema.yaml and schemas/drift-event.schema.yaml provide machine-readable contracts.

**Template:** templates/docs/data_contract_template.md provides the per-entity contract document structure.

**Validation:** templates/validation/drift_classification_checklist.md provides the decision procedure for classifying detected drift.

**Patches:** G3 checklist gains contract compliance check. Approval matrix gains breaking-drift as risk trigger. Environment Scout gains contract comparison. Fabric Engineer gains pre-execution drift check.

## 12.2 Secure Execution Modes

**Policy:** policies/secure-execution-modes.md defines six modes (read-only, dry-run, approved-write-dev, approved-write-test, approved-write-prod, incident) with permitted actions, use context, and transition approval rules. Destructive action protections: table drop/truncate requires explicit approval, schema modification on production requires contract review, credential changes require security review, workspace deletion requires tenant-admin and Tier 3 approval.

**Patches:** Orchestrator skill gains mode selection and transition protocol. Environment Scout gains read-only as default. Security policy gains execution mode cross-reference.

## 12.3 Regression and Benchmarking

**Policy:** policies/regression-benchmark-harness.md defines harness components: baseline capture at milestones, expected output repository for critical pipelines, regression runner process, performance comparison against baselines, and report format.

**Schema:** schemas/regression-report.schema.yaml provides structured report contract.

**Notebook:** templates/notebooks/nb_regression_runner.py provides parameterized PySpark regression execution template.

**Template:** templates/docs/regression_report_template.md provides report structure.

**Patches:** G3 checklist gains regression comparison check. Enhancement and bug-fix workflows gain pre/post regression steps.

## 12.4 Incident Mode

**Policy:** policies/incident-sre-mode.md defines four-severity model (SEV-1 through SEV-4 with response targets), five-stage lifecycle (detection → triage → remediation → resolution → post-incident review), known-error database, and post-incident review requirements.

**Schemas:** schemas/incident-record.schema.yaml and schemas/known-error-record.schema.yaml.

**Workflow:** workflows/incident-response.md provides step-by-step procedure per severity.

**Templates:** templates/docs/incident_report_template.md and templates/docs/post_incident_review_template.md.

**Patches:** Orchestrator skill gains incident-mode execution context. Approval matrix gains expedited approval path cross-reference.

## 12.5 Compliance and Governance

**Policy:** policies/compliance-governance-controls.md defines four-tier classification taxonomy (public, internal, confidential, restricted), sensitivity-driven controls per tier, stewardship assignment, access evidence requirements, and governance audit trail.

**Schema:** schemas/data-classification-register.schema.yaml.

**Templates:** templates/docs/data_classification_register_template.md, stewardship_assignment_template.md, access_evidence_template.md.

**Patches:** Source Data Analyst gains classification during profiling. G1 gains governance review. G5 gains access evidence and classification completeness. Restricted data always triggers operator approval.

## 12.6 Access Bootstrap

**Policy:** policies/access-bootstrap-identity.md defines three-tier identity model (delivery, workspace-admin, tenant-admin) aligned with core permission model. Bootstrap procedure produces machine-readable access specification.

**Schema:** schemas/access-specification.schema.yaml.

**Template:** templates/docs/access_bootstrap_spec_template.md.

**Patches:** Customer onboarding workflow gains access bootstrap as mandatory step. Security policy gains identity separation cross-reference.

## 12.7 CI/CD and Rehydration

**Policy:** policies/cicd-promotion-rehydration.md defines promotion model, rehydration principles, and rebuild requirements.

**Workflow:** workflows/environment-promotion.md provides step-by-step promotion procedure.

**Template:** templates/docs/rehydration_runbook_template.md.

**Patches:** Fabric Engineer gains promotion and rehydration patterns. Environment Scout gains rehydration validation. Release policy gains promotion traceability cross-reference.

## 12.8 Change Impact and Blast Radius

**Policy:** policies/change-impact-blast-radius.md defines analysis process (dependency graph query → impact classification → blast radius quantification → approval implication → report).

**Schema:** schemas/impact-analysis-report.schema.yaml.

**Template:** templates/docs/impact_analysis_report_template.md.

**Patches:** Orchestrator gains impact analysis pre-execution step. G0 gains impact analysis for Tier 2+. Routing manifest gains blast_radius field. High blast radius triggers elevated approval.

## 12.9 Change Windows and Freeze

**Policy:** policies/change-windows-freeze.md defines standard windows, freeze periods, emergency exceptions for SEV-1/SEV-2, and autonomous scheduling behavior.

**Patches:** Customer context schema gains change_windows and freeze_periods fields. Orchestrator gains window-awareness. Control plane gains freeze_period as blocked reason.

\newpage

# 13. Service Operating Control Implementation Plan

## 13.1 Service Packaging Guardrails

**Policy:** policies/service-packaging-guardrails.md defines four sizes (small/medium/large/extra-large) aligned with complexity tiers, WIP limits (3 per customer default, 15 total default), expedited work rules (one per customer, 1.5x WIP cost), and pause/resume/rollover rules using canonical blocked state.

**Patches:** Control plane gains pause-specific reason codes. Routing manifest gains size_classification field. Request Analyst gains size classification guidance.

## 13.2 Capacity, FinOps, and Performance

**Policy:** policies/capacity-finops-performance.md defines baseline capture at onboarding, budget awareness in routing manifest, performance gates in G3, optimization loops, and cost reporting in release manifests.

**Schema:** schemas/capacity-baseline.schema.yaml.

**Template:** templates/docs/capacity_impact_report_template.md.

**Patches:** Environment Scout gains capacity baseline capture. G3 gains performance validation. Routing manifest gains capacity_budget. Release manifest gains capacity_impact.

## 13.3 Customer Portability and Exit

**Policy:** policies/customer-portability-exit.md defines seven packages (code, configuration, metadata, documentation, model, knowledge transfer, rebuild), portability principles (defined at onboarding, maintained continuously, tested via rehydration), and 10-business-day exit delivery target.

**Workflow:** workflows/customer-exit.md provides step-by-step exit procedure.

**Templates:** templates/docs/exit_pack_manifest_template.md and templates/docs/rehydration_test_evidence_template.md.

**Patches:** Customer onboarding workflow gains exit-pack definition step. Documentation standards gain exit-readiness cross-reference.

## 13.4 Customer Isolation and Provenance

**Policy:** policies/provenance-enforcement.md defines provenance metadata requirements on all generated artifacts, cross-customer validation at quality gates, and customer-agnostic abstraction process for pattern promotion.

**Validation:** templates/validation/provenance_validation_checklist.md.

**Patches:** Customer isolation policy gains provenance cross-reference. QA Analyst gains provenance validation. Gate checklists G2–G5 gain provenance check items.

## 13.5 Operator-Facing Control Assets

The following operator-facing assets are produced by the upgrade:

- Updated gate checklists (G0–G5) with all new check items
- Provenance validation checklist for per-gate use
- Drift classification checklist for schema change assessment
- AI decision package template for escalation review
- Impact analysis report template for change assessment
- Incident report and post-incident review templates
- Maturity assessment template for quarterly capability review
- Exit pack manifest template for engagement management

These assets collectively give the operator the tools needed to govern the extended system.

\newpage

# 14. Implementation Sequence

## 14.1 Wave 1 — Foundation (Schemas, Core Policies, Lakehouse)

**Objective:** Establish the data contracts and foundational policies that all other capabilities depend on.

**Order:**

1. Create all 16 new schema files (dependency-free; schemas depend on nothing else)
2. Patch the 3 existing schema files (routing-manifest, customer-context, release-manifest)
3. Create policies/control-metadata-lakehouse.md (foundational for most capabilities)
4. Create policies/ai-decision-policy.md (foundational for autonomy capabilities)
5. Create policies/secure-execution-modes.md (foundational for delivery assurance)
6. Create templates/notebooks/nb_control_lakehouse_init.py

**Validation checkpoint:** All 16 new schemas validate as syntactically correct YAML with required fields. Foundational policies define all required sections. Lakehouse init notebook contains parameterized creation logic.

## 14.2 Wave 2 — Core Extensions (Skill and Policy Patches)

**Objective:** Wire the new extension points into existing skills, policies, and workflows.

**Order:**

1. Patch all 9 skill files with new sections (decision classification, pattern retrieval, provenance)
2. Patch the 7 existing policy files (approval-matrix, control-plane, security, asset-management, release-and-rollback, documentation-standards, observability-and-metrics)
3. Patch the 4 existing workflow files (customer-onboarding, project-setup, enhancement, bug-fix)
4. Patch all 6 existing validation checklists (G0–G5)

**Validation checkpoint:** All patched files contain the new sections/items. No existing content removed. Cross-references to new policy files use correct paths. Canonical state vocabulary preserved in all patched content.

## 14.3 Wave 3 — New Capability Modules (Policies, Workflows, Templates)

**Objective:** Create all remaining new files for the twenty-one capabilities.

**Order:**

1. Create remaining 18 new policy files (after the 3 created in Wave 1)
2. Create all 6 new workflow files
3. Create all 26 new document templates
4. Create the remaining notebook template (nb_regression_runner.py)
5. Create 2 new validation assets (provenance checklist, drift classification checklist)

**Validation checkpoint:** All new files follow naming conventions. All new policy files end with "Relationship to Core Blueprint" section. All templates comply with three-tier content rule (no TODOs, no stubs). All workflows reference canonical states only.

## 14.4 Wave 4 — Documentation and Root Updates

**Objective:** Update root-level documents and perform final wiring.

**Order:**

1. Patch CLAUDE.md with new module-loading references, summary entries, and procedure updates
2. Patch README.md with v3.3.1 upgrade section
3. Verify CLAUDE.md line count (target: 240–450 lines)

**Validation checkpoint:** Root CLAUDE.md references all new modules. README documents the upgrade. Thin-core discipline preserved.

## 14.5 Wave 5 — Final Validation

**Objective:** Comprehensive consistency and completeness verification.

**Order:**

1. Run file inventory check (target: 152 files)
2. Run cross-reference check (every file path referenced in CLAUDE.md exists)
3. Run state-vocabulary check (no file uses non-canonical state terms)
4. Run approval-matrix alignment check (all new approval triggers cite the canonical matrix)
5. Run schema field check (no schema uses non-canonical status enums)
6. Produce implementation changelog

\newpage

# 15. Acceptance Criteria and Validation Model

## 15.1 Structural Acceptance

| Criterion | Verification Method |
|-----------|-------------------|
| Total file count equals 152 | Directory listing with count |
| All 73 new files exist at specified paths | File existence check per Section 7 inventory |
| All 48 unchanged baseline files are unmodified | Checksum comparison against pre-upgrade baseline |
| All 31 patched files contain new content while preserving existing content | Diff review showing additions only, no deletions |
| Root CLAUDE.md is between 240 and 450 lines | Line count |
| No new top-level directories created | Directory listing of repo root |

## 15.2 Contract Preservation Acceptance

| Criterion | Verification Method |
|-----------|-------------------|
| No file uses non-canonical state terms (completed, failed, in_progress, in_review) | Text search across all files |
| All new schemas with status fields enumerate exactly the 12 canonical states | Schema inspection |
| All new policies that reference approvals cite /policies/approval-matrix.md | Text search for approval references |
| No new policy contradicts the canonical approval policy (Dev auto, Test notify+risk, Prod always) | Manual review of approval-related content |
| All new files that reference rollback cite the five canonical rollback classes | Text search for rollback references |
| The twelve-event execution journal enum is preserved in all new journal-related content | Enum comparison in journal-related schemas and policies |

## 15.3 Content Quality Acceptance

| Criterion | Verification Method |
|-----------|-------------------|
| No new file contains TODO, TBD, or empty stub sections | Text search for prohibited markers |
| All new templates contain actionable guidance per three-tier content rule | Manual review of template sections |
| All new policy files end with "Relationship to Core Blueprint" section | Structural check on policy files |
| All new workflow files contain step tables with step/capability/activity/gate columns | Structural check on workflow files |
| All new schemas contain schema_version header, types, descriptions, and example values | Schema structural check |
| All new notebook templates contain valid PySpark with parameterized variables and error handling | Code review of notebook templates |

## 15.4 Cross-Reference Acceptance

| Criterion | Verification Method |
|-----------|-------------------|
| Every file path in CLAUDE.md's module loading section resolves to an existing file | Path resolution check |
| Every cross-reference in a policy file resolves to an existing target | Cross-reference resolution check |
| Every schema referenced in a policy or workflow exists in /schemas/ | Schema reference check |
| Every template referenced in a skill or workflow exists in /templates/ | Template reference check |
| Every new capability's acceptance evidence (from Section 6) is satisfiable | Review per-capability acceptance criteria against implemented files |

## 15.5 Extension Pack Completeness Acceptance

| Criterion | Verification Method |
|-----------|-------------------|
| All 21 extension capabilities have corresponding repository assets | Cross-check against Section 6 matrix |
| All 14 Control Metadata Lakehouse domains are defined in the policy and schema | Domain inventory check |
| All 4 AI decision categories are defined with evidence and approval requirements | Policy content check |
| All 6 execution modes are defined with permitted actions and transition rules | Policy content check |
| All 4 maturity levels are defined with thresholds and service implications | Policy content check |
| All 4 incident severity levels are defined with response targets and approval paths | Policy content check |

\newpage

# 16. Expected Final Outputs from Claude Code

After executing the upgrade, Claude Code must return the following:

## 16.1 Updated Repository Tree

A complete directory listing showing all 152 files with their paths, organized by directory. This listing must match the file inventory defined in this implementation brief.

## 16.2 Inventory of Added Files

A numbered list of all 73 new files with their full paths and one-line purpose descriptions.

## 16.3 Inventory of Modified Files

A numbered list of all 31 patched files with their full paths and a summary of what was added to each.

## 16.4 Summary of Preserved Files

A numbered list of all 48 unchanged baseline files confirming they were not modified.

## 16.5 Validation Summary

A table reporting pass/fail for each acceptance criterion in Section 15, covering structural, contract preservation, content quality, cross-reference, and extension pack completeness checks.

## 16.6 Implementation Changelog

A structured changelog entry for v3.3 documenting: date, summary of changes, list of new capabilities added, list of existing files patched, number of new files, number of patched files, number of unchanged files, and any implementation notes.

## 16.7 Unresolved Issues List

A list of any issues that could not be resolved during implementation. The target is zero unresolved issues. If any exist, each must include: issue description, affected files, recommended resolution, and severity.

## 16.8 Ready-State Declaration

A formal declaration stating:

- The v3.3.1 upgrade is complete
- All 152 files are present and accounted for
- All acceptance criteria pass
- The repository is ready for Live Delivery Mode operation with the extended capabilities
- The first post-upgrade action should be a validation session using an existing customer project to confirm end-to-end functionality

\newpage

# 17. Definition of Implementation Brief Complete

This implementation brief is considered complete and ready to drive the actual repository upgrade when all of the following conditions are met:

1. **All 21 capabilities translated:** Every Extension Pack v3.3.1 capability has a corresponding entry in the Capability-to-Implementation Translation Matrix (Section 6) with concrete file changes, dependencies, and acceptance evidence.

2. **All new files named:** Every new file has a proposed path, purpose, and content scope defined. No unnamed or vague "add a file for this" references exist.

3. **All patches identified:** Every existing file that requires modification is identified with a description of what content is added.

4. **Control Metadata Lakehouse fully specified:** All 14 metadata domains, 9 generated outputs, greenfield/backfill behavior, and governance rules are defined.

5. **AI Decision Policy fully specified:** All 4 categories, grounding requirements, confidence handling, fallback behavior, and audit logging are defined.

6. **Learning and refresh fully specified:** Knowledge refresh, post-delivery learning, registry, and maturity tracking are defined with lifecycle, schemas, and templates.

7. **Enterprise autonomy fully specified:** Execution modes, incident mode, compliance, access, provenance, change windows, blast radius, regression, and CI/CD are defined with policies, schemas, and workflows.

8. **Implementation sequence defined:** A practical, dependency-aware upgrade sequence is documented.

9. **Acceptance criteria defined:** Structural, contract preservation, content quality, cross-reference, and completeness criteria are documented with verification methods.

10. **Root CLAUDE.md strategy defined:** Changes, exclusions, referencing approach, and size target are documented.

11. **No contradictions:** The brief contradicts neither the Core Blueprint v3.2.1 nor the Extension Pack v3.3.1.

12. **No placeholders:** The brief contains no TODOs, TBDs, or "consider adding" language.

All conditions are met. This implementation brief is ready to drive the v3.3.1 repository upgrade execution.

---

*End of Claude Code Implementation Brief — v3.3.1 Upgrade*

*Authoritative inputs: Core Blueprint v3.2.1, Extension Pack v3.3.1*

*Target: AI Fabric Dev Team modular Claude Code repository*

*Status: Complete — Ready for execution approval*
