**AI-POWERED MICROSOFT FABRIC DEV TEAM**

Design Blueprint v3.2.1

Enterprise-Grade Operating Specification --- Final Consolidated Edition

**Part I: Micro-Patch Summary and Patch Matrix**

**Part II: Platform-Agnostic Reference Architecture**

**Part III: Claude Reference Architecture**

**Part IV: Implementation Prompt (Single-Pass Build)**

**Part V: Reference Tables, Matrices, and Implementation Decisions**

**Fabric Engineer as a Service**

Version 3.2.1 \| March 2026

Table of Contents

**PART I**

Micro-Patch Summary and Patch Matrix

1\. v3.2.1 Micro-Patch Summary

1.1 What Was Patched

-   Approval wording normalization: Section 14.1 quality-gate approval columns, Section 10.3 automation-phase rows, and the build prompt used shorthand that could blur the canonical approval policy. All approval wording is now aligned to Section 9.1: Tier 2 requires manifest approval, Tier 3 requires manifest + design + delivery approval, Test approval is risk-triggered only, and Prod approval is always required.

-   Execution-journal event_type normalization: Section 15.1 listed eleven event types (missing permission_elevation). Section 24 schema inventory used a shortened, inconsistent variant (using "approval" instead of the canonical "approval_request" and "approval_decision," and omitting gate_start, assumption_recorded, and checkpoint_created). All references now use the single canonical twelve-event enum.

-   Release-manifest artifact tuple normalization: Section 16.1 defined the artifact tuple as {name, type, path, checksum, version} without rollback_class. Section 24 defined it as {name, type, path, checksum, rollback_class} without version. The canonical six-field tuple {name, type, path, checksum, version, rollback_class} is now used everywhere.

-   Request-path qualification: Section 21.7 used shortened path notation (/requests/{id}/\...) instead of the fully qualified namespace (/customers/{customer-id}/projects/{project-id}/requests/{request-id}/\...). All request-scoped paths are now fully qualified.

1.2 Why This Is a Micro-Patch

No architectural decisions were changed. No sections were reordered. No conceptual frameworks were added. The twelve-state lifecycle, approval matrix, modular repository, Claude memory hierarchy, rollback philosophy, observability model, and all other structural elements remain identical to v3.1. The only changes in v3.2 and v3.2.1 are normalization of wording to eliminate the remaining internal inconsistencies. Healthy sections are unchanged.

2\. Patch Matrix

  --------------------------------- ------------------------------------------------------------------------------------------------------------------------------- -------------------------------------------------------------------------------------------------------------------------------------------------- --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Patch**                         **Affected Sections**                                                                                                           **Inconsistency Removed**                                                                                                                          v3.2.1 Correction

  1: Approval normalization         9.1 (canonical, unchanged), 10.3 (Phase 3--4 rows), 14.1 (G2, G4, G5 approval columns), 16.2 (unchanged), 22.4 (build prompt)   Shorthand like "Tier 2+ or test/prod" and "Tier 2+ for test" implied blanket Test approval, conflicting with the risk-triggered Test rule in 9.1   All approval language now reflects Section 9.1 precisely: Tier 2 requires manifest approval; Tier 3 requires manifest + design + delivery approval; Test approval is risk-triggered only; Prod approval is always required.

  2: Event enum normalization       15.1, 24 (schema inventory), 22.4 (build prompt)                                                                                Section 15.1 omitted permission_elevation. Section 24 used "approval" shorthand and omitted 4 events.                                              Single canonical 12-event enum used everywhere: status_change, capability_start, capability_end, gate_start, gate_result, approval_request, approval_decision, assumption_recorded, checkpoint_created, error, escalation, permission_elevation.

  3: Artifact tuple normalization   16.1, 24 (schema inventory), 22.4 (build prompt)                                                                                Section 16.1 had {name,type,path,checksum,version} without rollback_class. Section 24 had rollback_class without version.                          Canonical 6-field tuple everywhere: {name, type, path, checksum, version, rollback_class}.

  4: Request path qualification     21.7                                                                                                                            Shortened /requests/{id}/\... paths inconsistent with fully qualified namespace design                                                             All request-scoped paths now use /customers/{customer-id}/projects/{project-id}/requests/{request-id}/\... form.
  --------------------------------- ------------------------------------------------------------------------------------------------------------------------------- -------------------------------------------------------------------------------------------------------------------------------------------------- --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

**PART II**

Platform-Agnostic Reference Architecture

3\. Objective and Design Principles

3.1 Objective

Design and build a reusable, modular, intake-agnostic AI delivery system that functions as the execution engine for a productized consulting company offering Fabric Engineer as a Service. The system handles the full range of Microsoft Fabric work---from minor bug fixes to end-to-end implementations---across multiple concurrent customers with enterprise-grade quality, documentation, auditability, and repeatability.

3.2 Design Principles

  -------------------------------- ----------------------------------------------------------------------------------------------------------------------------------------------------
  **Principle**                    **Description**

  Intake Agnostic                  Accepts structured work requests from any source: human operator, portal, CRM, API, or message queue. Does not own intake UX.

  Manual First, Automation Ready   Every workflow is executable by a human operator today. Automation layers plug in later without redesign.

  Customer Isolation               All work is scoped to a customer namespace. No cross-contamination of data, credentials, naming, or state.

  Modular Capabilities             Each capability is a composable unit with defined inputs, outputs, and contracts. Invocable independently or composed into workflows.

  Artifact-Centric Delivery        Every unit of work produces versioned, reviewable artifacts: code, config, documentation, diagrams, and evidence.

  Idempotent and Resumable         Work can be paused, resumed, retried, or rolled back. The system detects existing state and continues from the last good checkpoint.

  Enterprise-Grade Quality         All outputs pass validation gates. No demo-quality work. Every delivery is auditable and production-ready.

  Platform Agnostic Core           The operating model is independent of orchestration platform. The Claude reference architecture is a concrete implementation of the agnostic core.

  Fabric Native                    All technical outputs target Microsoft Fabric: Notebooks, Pipelines, Lakehouses, Warehouses, Semantic Models, OneLake.

  Single-Pass Buildable            The entire operating system is definition work. Built in one pass, operational the same day.

  Non-Destructive by Default       No operation overwrites, deletes, or mutates production state without explicit approval. All changes are additive or staged.

  Observable                       Every execution produces structured logs, evidence, and metrics. Operations are never blind.

  Secure by Default                No inline secrets. Least privilege by default. Environment separation. Credential references only.
  -------------------------------- ----------------------------------------------------------------------------------------------------------------------------------------------------

3.3 Execution Mode Separation

The system operates in two distinct modes. This distinction eliminates the v2 contradiction between the clarification policy and the build prompt.

  ------------------------ ----------------------------------------------------------------------------------------------------------------- -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Mode**                 **Purpose**                                                                                                       **Behavior**

  Bootstrap / Build Mode   One-pass generation of the repository, operating system, schemas, templates, and all initial assets.              Complete the build without asking questions. No clarification pauses. No approval gates. This is factory assembly, not customer delivery.

  Live Delivery Mode       Operational mode for real customer requests: implementations, bug fixes, enhancements, modeling, documentation.   Follow enterprise controls: clarification policy, approval matrix, blocked-state handling, quality gates, assumptions register. Never silently invent missing blocking information.
  ------------------------ ----------------------------------------------------------------------------------------------------------------- -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

4\. Capability Model

The AI dev team is structured as nine composable capabilities. Each has a defined scope, input contract, output contract, and quality criteria. Capabilities are composed into workflows by the Orchestrator based on request classification.

  ------------------------ -------------------------------------------------------------------------------------------------------------------------------------------------------------------- -----------------------------------------------------------------------------------------
  **Capability**           **Scope**                                                                                                                                                            **Key Outputs**

  Request Analyst          Classifies incoming requests. Determines workload type, complexity tier, and entry point. Detects ambiguity. Applies clarification policy.                           Routing manifest, assumptions register entries, clarification requests (if blocking)

  Environment Scout        Inspects existing Fabric workspace. Detects lakehouses, tables, pipelines, models. Maps current state to determine starting point.                                   Environment inventory (YAML), gap analysis, entry-point recommendation

  Source Data Analyst      Profiles source data: schema, cardinality, nullability, distributions, referential integrity, quality issues.                                                        Data profiling report, quality assessment, schema catalog (YAML)

  Dimensional Modeler      Designs star schemas using Kimball methodology. Defines facts, dimensions, grain, SCDs, surrogate keys, conformed dimensions. Applies conflict arbitration policy.   Dimensional model spec (YAML), ER diagram (Mermaid), grain definition, SCD matrix, ADRs

  Fabric Engineer          Implements ingestion, transformation, orchestration in Fabric. Writes Notebooks (PySpark/SparkSQL), builds Pipelines, configures Lakehouses/Warehouses.              Notebooks, Pipeline JSON, Lakehouse/Warehouse config, SQL scripts

  Semantic Model Builder   Builds Power BI semantic models. Defines measures, relationships, hierarchies, calculation groups, RLS.                                                              TMDL/TMSL definitions, DAX measure library, relationship schema, RLS config

  Documentation Engineer   Produces all documentation artifacts per the proportional documentation policy.                                                                                      Design docs, diagrams (Mermaid), data dictionaries, runbooks, change logs

  QA Analyst               Validates outputs at quality gates. Runs code review, naming checks, model integrity, data validation.                                                               Validation reports, quality evidence manifest, gate pass/fail decisions

  Orchestrator             Coordinates multi-capability workflows. Manages sequencing, context passing, state transitions, checkpointing, artifact assembly.                                    Execution journal, status updates, assembled deliverables, release manifest
  ------------------------ -------------------------------------------------------------------------------------------------------------------------------------------------------------------- -----------------------------------------------------------------------------------------

4.1 Capability Composition

1.  Request Analyst classifies the request and produces a routing manifest.

2.  Orchestrator reads the manifest and assembles the capability sequence.

3.  Each capability executes, producing artifacts and passing context forward.

4.  QA Analyst validates at defined quality gates.

5.  Documentation Engineer produces or updates documentation per proportional policy.

6.  Orchestrator assembles deliverables, updates execution journal, produces release manifest.

For Tier 1 requests, composition may be as simple as Request Analyst → Fabric Engineer → QA. For Tier 3 requests, all nine capabilities engage across multiple phases and sessions.

5\. Classification and Routing

5.1 Workload Types

  ---------------------- ------------------------------------------------------------------------------------- -------------------
  **Type**               **Description**                                                                       **Typical Tier**

  Full Implementation    End-to-end Fabric delivery: source analysis through semantic model                    Tier 3

  Phase Implementation   A defined phase of a larger project (e.g., Bronze-to-Silver only)                     Tier 2--3

  Feature Addition       New capability added to existing implementation (new source, new dim, new measures)   Tier 2

  Enhancement            Improve existing functionality (optimize, refactor, add incremental logic)            Tier 1--2

  Bug Fix                Diagnose and fix a specific defect                                                    Tier 1

  Troubleshooting        Investigate an issue without known root cause                                         Tier 1--2

  Documentation Only     Produce documentation or diagrams for existing work                                   Tier 1

  Model Design           Dimensional or semantic model design without implementation                           Tier 2
  ---------------------- ------------------------------------------------------------------------------------- -------------------

5.2 Complexity Tiers

  ------------------ --------------------------------------------- ------------------ ---------------------------------------------------
  **Tier**           **Scope**                                     **Capabilities**   **Default Approval Level**

  Tier 1: Quick      Single artifact, single capability            1--2               Auto-progress (operator notification only)

  Tier 2: Standard   Multiple artifacts, cross-cutting             2--4               Operator approval on routing manifest

  Tier 3: Complex    Multi-phase, full or partial implementation   4--9               Operator approval on manifest + design + delivery
  ------------------ --------------------------------------------- ------------------ ---------------------------------------------------

5.3 Entry Point Detection

The Environment Scout inspects the Fabric workspace and produces an entry-point recommendation:

  -------------------------------- ------------------- ----------------------------------------
  **Current State**                **Entry Point**     **Starting Phase**

  No Fabric assets                 Greenfield          Phase 0: Source Analysis

  Lakehouse with raw/Bronze data   Bronze exists       Phase 2: Silver Layer

  Bronze and Silver exist          Silver exists       Phase 3: Gold Layer

  Full medallion exists            Gold exists         Phase 4: Semantic Model or Enhancement

  Semantic model exists            Model exists        DAX/RLS development or optimization
  -------------------------------- ------------------- ----------------------------------------

5.4 Routing Manifest

The Request Analyst produces a routing manifest (YAML) containing:

-   request_id, customer_id, project_id

-   workload_type, complexity_tier, entry_point

-   capability_sequence (ordered list with per-step quality gates)

-   expected_output_artifacts (typed list)

-   approval_requirements (based on approval matrix)

-   assumptions (any non-blocking assumptions made during classification)

-   risk_classification (low / medium / high / critical)

**Schema:** schemas/routing-manifest.schema.yaml

6\. Context Model

6.1 Three-Layer Hierarchy

6.1.1 Customer Context

Outermost container. One per customer. Persists across all projects and requests.

-   customer_id (unique namespace), display_name

-   fabric_tenant_id, workspaces (list with environment: dev/test/prod)

-   credential_refs (vault references only; inline secrets prohibited)

-   naming_overrides (customer-specific conventions, or null for defaults)

-   source_catalog (known data sources with connection references and schemas)

-   engagement_history (project list with status and dates)

**Schema:** schemas/customer-context.schema.yaml

6.1.2 Project Context

Logical grouping of related work under a customer.

-   project_id (unique within customer), project_name, project_type

-   architecture_decisions (list, linked to ADRs in decision log)

-   dimensional_model_version (pointer to current model spec)

-   semantic_model_version (pointer to current semantic spec)

-   environment_inventory (last Environment Scout output)

-   documentation_index (typed list of all project docs with paths and versions)

-   assumptions_register (project-level assumptions, append-only)

**Schema:** schemas/project-context.schema.yaml

6.1.3 Request Context

Single unit of work within a project.

-   request_id, title, description

-   classification: workload_type, complexity_tier, entry_point, risk_level

-   routing_manifest (embedded or referenced)

-   status (twelve-state canonical lifecycle; see Section 8)

-   assumptions (request-level entries)

-   approval_records (list of approval/denial events)

-   input_artifacts, output_artifacts (typed, pathed)

-   execution_journal (structured event log of all actions, decisions, and state changes)

-   checkpoints (list of resumable state snapshots)

**Schema:** schemas/request-context.schema.yaml

6.2 Context Filesystem Structure

customers/

> {customer-id}/
>
> customer-context.yaml
>
> CLAUDE.md \# OPTIONAL: customer overrides only (see Section 21)
>
> projects/
>
> {project-id}/
>
> project-context.yaml
>
> CLAUDE.md \# OPTIONAL: project overrides only (see Section 21)
>
> models/ \# dimensional model specs, Mermaid
>
> docs/ \# design docs, dictionaries, runbooks
>
> code/ \# notebooks, SQL, pipeline JSON
>
> requests/
>
> {request-id}/
>
> request-context.yaml
>
> routing-manifest.yaml
>
> assumptions.yaml
>
> approvals/ \# approval records
>
> inputs/ \# request inputs
>
> outputs/ \# deliverable artifacts
>
> evidence/ \# QA evidence, validation reports
>
> journal/ \# execution journal entries
>
> checkpoints/ \# resumable state snapshots

7\. Control Plane

7.1 Canonical Request Lifecycle (Twelve-State Model)

Every request follows the twelve-state canonical lifecycle defined below. This is the sole authoritative state model for the entire system. All sections, schemas, workflows, automation interfaces, journals, and metrics reference only these twelve states. No alternate state vocabulary exists.

  --------------------- ------------------------------------------------- ------------------------------------------------ -------------------------------------------------------
  **State**             **Description**                                   **Entry Condition**                              **Exit Condition**

  received              Request has been submitted                        Valid request description exists                 Classification complete

  triaged               Classified with routing manifest                  Request Analyst has produced manifest            Manifest reviewed (Tier 1: auto; Tier 2--3: operator)

  waiting_for_context   Blocking information is missing                   Request Analyst identified blocking gap          Missing information provided or request cancelled

  planned               Routing manifest approved                         Manifest reviewed and accepted                   Execution triggered

  awaiting_approval     A quality gate or milestone requires approval     Gate reached that requires operator sign-off     Approval granted or denied

  executing             Active work in progress                           Previous gate passed; no blocking dependencies   All capability steps complete or blocked

  qa_failed             Quality gate failed                               QA Analyst reported failure                      Rework complete and resubmitted to gate

  blocked               Dependency or external factor prevents progress   Blocking dependency detected                     Dependency resolved or request cancelled

  ready_for_delivery    All work complete, all gates passed               Final QA gate (G5) passed                        Delivery confirmed by operator

  delivered             Artifacts delivered to customer                   Operator confirmed delivery                      Customer acceptance or timeout

  closed                Request complete                                  Delivered and accepted, or cancelled             Terminal state

  cancelled             Request cancelled before completion               Operator or customer cancellation                Terminal state
  --------------------- ------------------------------------------------- ------------------------------------------------ -------------------------------------------------------

7.2 State Model Authority Note

The twelve states above are the only valid values for the status field in request-context.yaml, execution-journal events, checkpoint records, and all automation interfaces. Conceptual terms from external systems must be mapped to these canonical states:

-   External "completed" → maps to closed (if accepted) or delivered (if awaiting acceptance)

-   External "failed" → maps to qa_failed (gate failure), blocked (dependency), or cancelled (abandoned)

-   External "in progress" → maps to executing, awaiting_approval, or qa_failed (rework in progress)

Integration layers that expose the system to external consumers must perform this mapping at the boundary. Internal components must never use non-canonical state terms.

7.3 Transition Rules

-   Forward transitions on the happy path: received → triaged → planned → executing → ready_for_delivery → delivered → closed

-   Rework loops: qa_failed → executing → (re-enter gate). Maximum 3 rework cycles per gate before escalation.

-   Blocking: any state except terminal can transition to blocked or waiting_for_context. Return to previous state when resolved.

-   Cancellation: any non-terminal state can transition to cancelled with operator authorization.

-   Escalation: if a request remains in blocked, waiting_for_context, or qa_failed for more than the SLO threshold, escalate to operator.

7.4 Idempotency and Retry

-   Every capability invocation carries an idempotency key (request_id + step_id + attempt_number).

-   If a step is retried with the same idempotency key and no input changes, the previous output is returned without re-execution.

-   If inputs have changed, the step re-executes and produces new outputs. Previous outputs are archived, not deleted.

7.5 Checkpointing and Resumability

-   At the completion of each capability step, the Orchestrator writes a checkpoint to the request's checkpoints/ directory.

-   A checkpoint contains: step_id, capability, status, output artifact references, timestamp, and context snapshot hash.

-   To resume a request, the Orchestrator loads the last successful checkpoint and continues from the next step.

-   If no checkpoints exist, the request starts from step 1.

7.6 Rollback and Recovery

-   Rollback is artifact-level, not system-level. The system does not mutate shared Fabric state without approval.

-   If a step fails, its partial outputs are marked as failed and archived. The request transitions to qa_failed or blocked.

-   To roll back a delivered request, the operator must create a new request of type Enhancement or Bug Fix that explicitly reverses the changes.

-   Non-destructive default: the system never deletes or overwrites production artifacts without explicit operator approval and a rollback plan on file.

-   Granular rollback classes are defined in Section 16.3.

7.7 Concurrency, Queue Handling, and Fairness

-   Each request executes independently within its own request context directory.

-   Requests within the same project that modify the same artifact are serialized by the operator (manual mode) or by a queue lock on the artifact path (automated mode).

-   Requests across different customers execute fully independently with no shared mutable state.

-   In automated mode, a request queue with priority ordering is required. Base priority: Tier 1 \> Tier 2 \> Tier 3 within the same customer; cross-customer ordering is FIFO.

Anti-starvation / aging rules:

-   Every queued request tracks its wait time (time since entering planned or executing state while waiting for queue capacity).

-   If a request's wait time exceeds 2x its tier's SLO cycle-time target, its effective priority is promoted by one tier (Tier 3 → Tier 2 effective priority; Tier 2 → Tier 1 effective priority).

-   A request can be promoted at most once. Tier 1 requests cannot be further promoted.

-   Hard ceiling: no request may wait longer than 3x its tier's SLO target without either execution or operator escalation.

-   In manual mode, the operator is responsible for fairness. The system surfaces aging alerts when requests approach 2x SLO.

8\. Request Lifecycle

8.1 Lifecycle Diagram

The twelve canonical states and their transitions (Mermaid notation):

stateDiagram-v2

> \[\*\] \--\> received
>
> received \--\> triaged
>
> received \--\> waiting_for_context
>
> triaged \--\> planned : manifest approved
>
> triaged \--\> waiting_for_context : blocking gap found
>
> triaged \--\> cancelled
>
> waiting_for_context \--\> triaged : context provided
>
> waiting_for_context \--\> cancelled
>
> planned \--\> executing
>
> planned \--\> awaiting_approval : design approval required
>
> awaiting_approval \--\> executing : approved
>
> awaiting_approval \--\> cancelled : denied and not reworkable
>
> awaiting_approval \--\> planned : denied, rework requested
>
> executing \--\> awaiting_approval : gate requires approval
>
> executing \--\> qa_failed : gate failed
>
> executing \--\> blocked : dependency unresolvable
>
> executing \--\> ready_for_delivery : all gates passed
>
> qa_failed \--\> executing : rework complete
>
> qa_failed \--\> cancelled : max rework exceeded
>
> blocked \--\> executing : dependency resolved
>
> blocked \--\> cancelled
>
> ready_for_delivery \--\> delivered : operator confirms delivery
>
> delivered \--\> closed : accepted
>
> cancelled \--\> \[\*\]
>
> closed \--\> \[\*\]

8.2 Status Protocol

Every status change emits a structured event to the execution journal:

-   event_type: status_change

-   request_id, from_state, to_state (both must be canonical twelve-state values), timestamp, actor (system / operator / customer)

-   reason (human-readable explanation of the transition)

-   evidence (reference to artifact, approval record, or gate result that triggered the transition)

9\. Approval Model

9.1 Approval Matrix

Approvals are governed by risk dimensions. The following matrix is the single authoritative approval policy for the entire system. All sections, workflows, and automation interfaces reference this matrix.

  -------------------------- ------------------------------------------------------------------- ----------------------------------------------------------------------------------------------------
  **Risk Dimension**         **Auto-Progress (No Approval)**                                     **Operator Approval Required**

  Complexity Tier            Tier 1 (operator notification only)                                 Tier 2 (manifest approval), Tier 3 (manifest + design + delivery approval)

  Target Environment: Dev    Auto-progress by default                                            Only if another risk trigger fires (e.g., schema change, security change)

  Target Environment: Test   Notification to operator; no approval unless a risk trigger fires   When any other risk trigger fires (schema change, security change, production-adjacent data)

  Target Environment: Prod   Never auto-progress for production                                  Always required. No exceptions.

  Schema / Model Change      No schema or model change in scope                                  Any DDL change, dimensional model change, SCD strategy change, or semantic model structural change

  Production Data Impact     Read-only or staging-only                                           Any write to production tables, production models, or production pipelines

  Security Impact            No credential or RLS change                                         Any credential reference change, RLS role change, permission change, or workspace access change

  Cost / Resource Impact     Within existing capacity                                            New workspace, new capacity SKU, or significant compute change

  Rollback Risk              Fully reversible (code or config only)                              Partially reversible, data-impacting, or irreversible changes
  -------------------------- ------------------------------------------------------------------- ----------------------------------------------------------------------------------------------------

If any dimension triggers operator approval, the request enters awaiting_approval at the relevant gate. Approval is per-gate, not per-request: a Tier 3 request may require approval at the design gate (G1), a deployment gate, and the delivery gate (G5).

9.2 Approval Records

Each approval event produces a structured record:

-   approval_id, request_id, gate_id, timestamp

-   decision: approved / denied / approved_with_conditions

-   approver (operator identifier)

-   evidence_reviewed (list of artifact references the approver examined)

-   conditions (if approved_with_conditions, what must be satisfied)

-   denial_reason (if denied, actionable explanation)

**Schema:** schemas/approval-record.schema.yaml

9.3 Denial Handling

-   If approval is denied with rework instructions, the request transitions to planned (re-enter the capability that produced the denied artifact).

-   If approval is denied as not-reworkable, the request transitions to cancelled.

-   All denial reasons are logged in the execution journal and linked to the approval record.

10\. Manual-First and Automation-Ready Operation

10.1 Manual Operation

7.  Operator receives customer request from any channel.

8.  Operator loads customer and project context into the AI session.

9.  Operator passes request to Request Analyst capability.

10. Request Analyst produces routing manifest. If Tier 2+, operator reviews and approves.

11. Orchestrator coordinates execution. At each quality gate, operator reviews evidence.

12. At approval gates, operator reviews evidence and records approval decision.

13. On completion, operator reviews deliverables and confirms delivery.

14. Operator updates request status to delivered, stores artifacts, commits to Git.

10.2 Automation Interfaces

Every capability exposes a contract suitable for programmatic invocation:

-   Input schema (JSON/YAML) with all required and optional fields

-   Output schema (JSON/YAML) with artifact references and canonical status

-   Status protocol: all status values must be one of the twelve canonical lifecycle states (received, triaged, waiting_for_context, planned, awaiting_approval, executing, qa_failed, blocked, ready_for_delivery, delivered, closed, cancelled). No alternate status vocabulary is permitted.

-   Context references by ID (customer_id, project_id, request_id)

-   Idempotency key per invocation

-   Webhook / callback support for status change notifications

10.3 Automation Transition Path

The following table defines the automation transition path. All approval rules conform to the approval matrix in Section 9.1. No phase permits auto-approval of production changes.

  --------------------------- -------------------- ----------------------------------------------------------------------------------------------------------------------------------------- ------------------------------- ------------------------------------------------------------------------------------------------ ---------------------------------------------------------------------------------------------------------------------------------------
  **Phase**                   **Intake**           **Routing**                                                                                                                               **Execution**                   **QA**                                                                                           **Delivery**

  Phase 1: Manual             Operator             Operator reviews manifest                                                                                                                 Operator triggers               Operator reviews gates                                                                           Operator delivers

  Phase 2: Semi-Auto          Portal / ticketing   Operator reviews Tier 2+ manifest approvals                                                                                               Auto-triggered after approval   Operator reviews approval-triggered cases                                                        Operator delivers

  Phase 3: Auto + Oversight   Portal / API         Auto where no Section 9.1 manifest approval trigger applies; operator for Tier 2+ manifest approvals, all prod, and risk-triggered test   Auto-triggered after approval   Auto where no Section 9.1 gate approval trigger applies; operator for approval-triggered cases   Auto where no Section 9.1 delivery approval trigger applies; operator for Tier 3 delivery approval, all prod, and risk-triggered test

  Phase 4: Full Auto          API / queue          Auto where no Section 9.1 manifest approval trigger applies; operator for Tier 2+ manifest approvals, all prod, and risk-triggered test   Auto-triggered after approval   Auto where no Section 9.1 gate approval trigger applies; operator for approval-triggered cases   Auto where no Section 9.1 delivery approval trigger applies; operator for Tier 3 delivery approval, all prod, and risk-triggered test
  --------------------------- -------------------- ----------------------------------------------------------------------------------------------------------------------------------------- ------------------------------- ------------------------------------------------------------------------------------------------ ---------------------------------------------------------------------------------------------------------------------------------------

Even at Phase 4, production deployments always require human approval per Section 9.1. Test-environment changes require approval only when a risk trigger fires. The approval matrix in Section 9.1 is the ceiling that no automation phase may exceed.

11\. Microsoft Fabric Delivery Model

11.1 Medallion Architecture Phases

Phase 0: Source Analysis and Discovery

**Capabilities:** Source Data Analyst + Environment Scout

-   Profile source systems: schema extraction, row counts, cardinality, null rates, distributions, referential integrity

-   Detect data quality issues: duplicates, orphans, type mismatches, encoding problems

-   Produce Source System Catalog (YAML) and Data Quality Report (Markdown)

-   Environment Scout maps existing Fabric assets and produces entry-point recommendation

-   Quality gate: none (informational phase), but profiling report is input to G1 design review

Phase 1: Bronze Layer (Raw Ingestion)

**Capability:** Fabric Engineer

-   Build ingestion pipelines from source to Lakehouse raw zone

-   Metadata-driven ingestion where applicable (parameterized by source/entity config)

-   Support full-load and incremental-load patterns (watermark, CDC, change tracking)

-   Preserve source fidelity: no transformations; append audit columns (\_ingested_at, \_source_system, \_batch_id)

-   Quality gate: G2 (code review) on all notebooks and pipelines

Phase 2: Silver Layer (Cleaned and Conformed)

**Capabilities:** Fabric Engineer + Dimensional Modeler

-   Data cleansing: type casting, null handling, deduplication, standardization

-   Business rule application and conformed dimension shaping

-   SCD implementation (Type 1, 2, or hybrid per dimension, as defined in SCD strategy matrix)

-   Surrogate key generation (hash-based or sequence-based per project decision)

-   Quality gates: G2 (code review), G3 (data validation: row counts, nulls, RI)

Phase 3: Gold Layer (Business-Ready)

**Capabilities:** Fabric Engineer + Dimensional Modeler

-   Final fact and dimension tables in star schema form

-   Aggregations, calculated columns, business metrics

-   Performance optimization: partitioning, Z-ordering, table maintenance

-   Quality gates: G2 (code review), G3 (data validation), G1 (model integrity check)

Phase 4: Semantic Model

**Capability:** Semantic Model Builder

-   Relationship definitions (active/inactive, cardinality, cross-filter direction)

-   DAX measures organized by business domain

-   Calculation groups, hierarchies, display folders, formatting rules

-   RLS role definitions and testing

-   Output: TMDL (preferred for version control) or TMSL/XMLA

-   Quality gate: G2 (code/model review)

Phase 5: Orchestration and Operationalization

**Capability:** Fabric Engineer

-   End-to-end pipeline orchestration (master pipeline with activity chaining)

-   Error handling, retry logic, alerting, dead-letter handling

-   Scheduling and trigger configuration

-   Monitoring: execution logging, data freshness checks, row-count drift detection

-   Quality gate: G2 (code review)

11.2 Phase Composition

For full implementations, all phases execute in sequence. For partial work, the Environment Scout determines the entry phase. Phases are independently addressable: a Feature Addition may require only Phases 2--4 for a single new entity.

12\. Dimensional Modeling, Semantic Modeling, and Conflict Arbitration

12.1 Kimball Methodology

-   Business process identification and grain definition

-   Fact table types: transactional, periodic snapshot, accumulating snapshot

-   Dimension types: conformed, role-playing, junk, degenerate, outrigger

-   Surrogate key strategy: hash-based or sequence-based with natural key preservation

-   SCD strategies: Type 0 (fixed), Type 1 (overwrite), Type 2 (history), Type 3 (previous value), Type 6 (hybrid)

-   Bridge tables for multi-valued dimensions

-   Conformed dimension governance across subject areas (bus matrix)

12.2 Model Input Modes

  ---------------- -------------------------------------------------------------------------------------- ------------------------------------------------------
  **Mode**         **Description**                                                                        **Inputs**

  Data-Driven      Model derived from source profiling. System infers grain, keys, relationships.         Profiling reports, schema catalogs, sample data

  User-Provided    Customer provides logical/business model. System maps to physical dimensional model.   Mermaid ER, Excel specs, JSON/YAML model definitions

  Hybrid           User provides partial model. System fills gaps with data-driven analysis.              Partial diagram + profiling, requirements + schemas
  ---------------- -------------------------------------------------------------------------------------- ------------------------------------------------------

12.3 Conflict Arbitration Policy

When model input modes produce conflicting guidance, the following precedence rules apply:

  --------------------------------------------------- ---------------------------------------------------------------------------------------------------------------------------------- ------------------------------------------------------------------------------------------
  **Conflict Type**                                   **Precedence Rule**                                                                                                                **Action**

  User model conflicts with source profiling          User model takes precedence unless profiling reveals structural impossibility (e.g., requested grain finer than source supports)   Record assumption. If structural impossibility, enter blocked and request clarification.

  Logical model conflicts with physical reality       Physical reality takes precedence. The logical model is an aspiration; the physical model must be implementable.                   Produce ADR documenting deviation. Propose alternative within physical constraints.

  Profiling is incomplete                             Proceed with available data. Flag all inferred relationships as provisional.                                                       Record assumptions. Mark provisional elements. Re-validate when profiling completes.

  Natural keys are unstable                           Default to surrogate keys. Preserve natural keys as attributes, never as join keys.                                                Record ADR. Implement surrogate key strategy. Alert customer.

  Source grain contradicts requested business grain   Stop and request clarification. This is a blocking conflict.                                                                       Enter waiting_for_context. Do not aggregate or disaggregate silently.

  Multiple sources disagree on the same entity        Designate one source as system of record per entity. Document in ADR.                                                              Record ADR with justification. Implement conflict resolution in Silver layer.
  --------------------------------------------------- ---------------------------------------------------------------------------------------------------------------------------------- ------------------------------------------------------------------------------------------

All arbitration decisions are recorded as Architecture Decision Records in the project's decision log and linked to the request's assumptions register.

12.4 Semantic Modeling

-   Relationship definitions: active/inactive, cardinality (1:\*, \*:1), cross-filter direction

-   Measure library organized by business domain (Revenue, Inventory, Time Intelligence, etc.)

-   Calculation groups (e.g., time intelligence: YTD, QTD, MTD, PY, YoY)

-   Hierarchies (date, geography, product, organization)

-   Display folders, formatting rules (format strings on all measures)

-   RLS role definitions with test cases

-   Output format: TMDL preferred (Git-friendly). TMSL/XMLA as fallback.

12.5 Data-Driven Analysis Outputs

  ----------------------- ------------------------------------- -----------------------------
  **Analysis**            **Purpose**                           **Output**

  Schema Analysis         Map tables, columns, types            Schema catalog (YAML)

  Cardinality Analysis    Identify unique keys, relationships   Key candidate report

  Distribution Analysis   Detect skew, outliers                 Distribution summary

  Null / Completeness     Assess data quality                   Null rate matrix

  Referential Integrity   Validate FK relationships             Integrity violations report

  Temporal Analysis       Detect time grains, gaps              Temporal profile

  Duplicate Detection     Find exact/near duplicates            Duplicate report
  ----------------------- ------------------------------------- -----------------------------

13\. Documentation and Diagram Policy

13.1 Proportional Documentation

Documentation requirements scale with request risk and complexity. The following matrix defines minimums per workload type:

  ---------------------- ---------------- --------------------- ---------------------- ---------------------- -------------------------------- -------------------- -----------------
  **Workload Type**      **Change Log**   **Request Summary**   **Design Doc / SDD**   **Data Dict Update**   **Diagram (New/Updated)**        **Runbook Update**   **Handoff Doc**

  Full Implementation    Required         Required              Required               Required               Required (arch + ER + lineage)   Required             Required

  Phase Implementation   Required         Required              Required               Required               Required (affected scope)        Required             Conditional

  Feature Addition       Required         Required              Conditional            Required               Required (updated ER/lineage)    Conditional          No

  Enhancement            Required         Required              No                     Conditional            Conditional (if arch affected)   Conditional          No

  Bug Fix                Required         Required              No                     No                     No (unless arch affected)        No                   No

  Troubleshooting        Required         Required              No                     No                     No                               No                   No

  Documentation Only     Required         Required              Per scope              Per scope              Required                         Per scope            No

  Model Design           Required         Required              Required               Required               Required (ER + SCD matrix)       No                   Conditional
  ---------------------- ---------------- --------------------- ---------------------- ---------------------- -------------------------------- -------------------- -----------------

Conditional means: required if the change affects the relevant artifact. The QA Analyst validates documentation completeness at gate G4 based on this matrix.

13.2 Diagram Types

  --------------------- -------------------- ----------------------------------------------------------
  **Type**              **Mermaid Syntax**   **Use Case**

  Entity-Relationship   erDiagram            Dimensional model, source schema, semantic relationships

  Data Flow / Lineage   flowchart LR         Medallion flow, pipeline lineage

  Architecture          flowchart TB         Solution architecture, Fabric workspace layout

  Sequence              sequenceDiagram      Pipeline execution, orchestration flow

  State                 stateDiagram-v2      Request lifecycle, SCD processing logic
  --------------------- -------------------- ----------------------------------------------------------

All diagrams are produced in Mermaid format and versioned alongside the artifacts they describe.

14\. Quality Assurance and Validation

14.1 Quality Gates

  ------------------- -------------------------- ------------------------------------------------------------------------------------------------------------- ---------------------------------------------------------------------------------------------------------------
  **Gate**            **When**                   **Key Checks**                                                                                                **Approval**

  G0: Request         After classification       Unambiguous request; context loaded; manifest valid; risk classified                                          Auto (Tier 1) / Operator (Tier 2+)

  G1: Design          After model design         Grain defined; keys identified; SCDs specified; naming followed; no orphans; arbitration decisions recorded   Operator (always)

  G2: Code            After implementation       Standards followed; no hardcoded values; error handling; idempotent; headers; inline comments                 Auto (where no Section 9.1 approval trigger applies) / Operator (when a Section 9.1 approval trigger applies)

  G3: Data            After pipeline/transform   Row counts reconcile; no unexpected nulls; RI holds; business rules applied; SCD logic correct                Auto (all tiers; failures escalate to operator)

  G4: Documentation   Before delivery            Proportional docs complete per matrix; diagrams render; dictionary current; runbook actionable                Auto (where no Section 9.1 approval trigger applies) / Operator (when a Section 9.1 approval trigger applies)

  G5: Delivery        Before handoff             All artifacts assembled; naming consistent; context updated; journal complete; release manifest valid         Auto (Tier 1--2 dev, no risk triggers) / Operator (Tier 3 delivery approval, all prod, risk-triggered test)
  ------------------- -------------------------- ------------------------------------------------------------------------------------------------------------- ---------------------------------------------------------------------------------------------------------------

14.2 Quality Evidence Manifest

Every passed gate produces a quality evidence entry:

-   gate_id, request_id, timestamp, result (pass / fail / pass_with_conditions)

-   checks_performed (list with per-check pass/fail)

-   evidence_artifacts (references to validation reports, test outputs, code diffs)

-   conditions (if pass_with_conditions, what remains outstanding)

**Schema:** schemas/quality-evidence.schema.yaml

14.3 Naming Convention Standard

  ---------------- --------------------------------- ----------------------------
  **Object**       **Convention**                    **Example**

  Lakehouse        lh\_{layer}\_{domain}             lh_bronze_sales

  Warehouse        wh\_{domain}                      wh_analytics

  Table (Bronze)   {source}\_{entity}                erp_orders

  Table (Silver)   {entity}\_cleaned                 orders_cleaned

  Table (Gold)     fact\_{process} / dim\_{entity}   fact_sales, dim_customer

  Notebook         nb\_{layer}\_{entity}\_{action}   nb_bronze_orders_ingest

  Pipeline         pl\_{layer}\_{domain}\_{action}   pl_bronze_sales_ingest

  Semantic Model   sm\_{domain}                      sm_sales_analytics

  DAX Measure      {Metric Name}                     Total Revenue, YTD Revenue
  ---------------- --------------------------------- ----------------------------

Customer-specific overrides are stored in customer-context.yaml under naming_overrides. If present, they take precedence over defaults.

15\. Observability and Service Management

15.1 Execution Journal

Every request maintains a structured execution journal---a chronological, append-only log of all events during the request lifecycle:

-   event_type: status_change \| capability_start \| capability_end \| gate_start \| gate_result \| approval_request \| approval_decision \| assumption_recorded \| checkpoint_created \| error \| escalation \| permission_elevation

-   timestamp, actor (system / operator / customer), request_id

-   payload (event-type-specific structured data)

**Schema:** schemas/execution-journal.schema.yaml

15.2 Observability Aggregation Model

Operational data flows upward through four tiers. Higher tiers are derived from lower tiers; no separate instrumentation is required.

  ----------------------- ------------------------------------ ------------------------------------------------- ------------------------------------------------------------------------------------------------------------------------ -----------------------------------------
  **Tier**                **Scope**                            **Source**                                        **Contents**                                                                                                             **Review Cadence**

  Tier 1: Per-Run         A single capability step execution   Execution journal events for one step_id          Duration, input/output artifacts, pass/fail, errors, retry count                                                         Real-time (during execution)

  Tier 2: Per-Request     A complete request lifecycle         All journal events for one request_id             Total cycle time, gate results, rework count, assumptions count, approval count, final status                            On request closure (delivery review)

  Tier 3: Per-Project     All requests within a project        Aggregation of Tier 2 across project's requests   Request count by type/tier, average cycle time, gate failure rate, reuse rate, defect rate, documentation completeness   Monthly or per-sprint (operator review)

  Tier 4: Service-Level   All customers and projects           Aggregation of Tier 3 across all projects         Total throughput, customer distribution, SLO adherence, cost per run, queue depth trends, first-pass acceptance rate     Monthly (business review)
  ----------------------- ------------------------------------ ------------------------------------------------- ------------------------------------------------------------------------------------------------------------------------ -----------------------------------------

Tier 3 and Tier 4 reports are derived by querying execution journals across requests and projects. They do not require separate logging infrastructure---the journal is the single source of truth.

15.3 Operational Metrics

  ---------------------------- --------------------------------------------------------- ------------------------------------------------------
  **Metric**                   **Description**                                           **Derived From**

  Cycle Time                   Time from received to delivered, by tier                  Tier 2: timestamps of received and delivered events

  First-Pass Acceptance Rate   Percentage of requests passing all gates without rework   Tier 2: presence/absence of qa_failed events

  Gate Failure Rate            Failures per gate, per capability                         Tier 2: gate_result events with fail outcome

  Rework Rate                  Requests requiring rework                                 Tier 2: count of qa_failed → executing transitions

  Reuse Rate                   Deliverables using templates vs built from scratch        Tier 2: template reference flags in output artifacts

  Documentation Completeness   Required docs produced per delivery                       Tier 2: G4 gate evidence

  Defect Rate                  Post-delivery defects per 100 requests                    Tier 3: bug-fix requests linked to prior deliveries

  Cost per Run                 AI token/compute cost per request                         Tier 2: cost tracking in journal (if available)

  Queue Depth                  Pending requests by customer and tier                     Tier 4: count of requests in planned or executing

  Blocked Duration             Average time in blocked/waiting states                    Tier 2: duration between state transitions

  SLO Adherence                Percentage of requests delivered within tier SLO target   Tier 4: cycle time vs target comparison
  ---------------------------- --------------------------------------------------------- ------------------------------------------------------

15.4 Error Classification

  ------------ -------------------------------------------------------------------- -------------------------------------------------------------------
  **Class**    **Description**                                                      **Response**

  Transient    Temporary failure (API timeout, rate limit, network)                 Auto-retry up to 3 times with exponential backoff

  Capability   Failure within a capability (bad code output, invalid model)         Transition to qa_failed; rework within the capability

  Data         Source data issue (unexpected schema, corrupt file, access denied)   Transition to blocked; log error; request clarification or access

  Context      Missing or invalid context (no customer config, missing schema)      Transition to waiting_for_context; request missing information

  Approval     Approval denied or timed out                                         Follow denial handling rules per approval model (Section 9.3)

  Escalation   Exceeds system capability or policy boundary                         Transition to blocked; escalate to operator with full context
  ------------ -------------------------------------------------------------------- -------------------------------------------------------------------

16\. Release Management and Rollback

16.1 Release Manifest

Every delivery produces a release manifest:

-   release_id, request_id, customer_id, project_id, timestamp

-   artifacts (list of {name, type, path, checksum, version, rollback_class})

-   target_environment (dev / test / prod)

-   deployment_method (manual / pipeline / API)

-   approval_records (references to all approvals for this release)

-   rollback_plan (description of how to reverse this release, per class)

-   quality_evidence (references to all gate results)

**Schema:** schemas/release-manifest.schema.yaml

16.2 Deployment Rules

Deployment rules conform to the approval matrix in Section 9.1:

-   Dev environment: auto-deploy after G2 code review passes. No approval required unless a risk trigger fires.

-   Test environment: deploy after G3 data validation passes. Operator notification required. Operator approval required only when a risk trigger fires (schema change, security change, production-adjacent data).

-   Prod environment: deploy only after G5 delivery review passes and explicit operator approval is recorded. Rollback plan must be on file. No exceptions.

16.3 Rollback Classes

Rollback granularity varies by artifact type. The following classes define the rollback method, approval requirement, and evidence for each:

  -------------------- ----------------------------------------------------------------------- ------------------------------------------------------------------------------------------------------------------------------------------- ------------------------------------------------------------------------- ------------------------------------------------------------------------------------------------
  **Rollback Class**   **Scope**                                                               **Method**                                                                                                                                  **Approval Required**                                                     **Minimum Evidence**

  Code / Artifact      Notebooks, SQL scripts, pipeline JSON                                   Git revert to prior committed version. Direct reversal permitted.                                                                           Dev: no. Test: notification. Prod: operator approval.                     Git revert commit hash, prior version reference, reason logged in journal

  Configuration        Pipeline schedules, triggers, parameters, workspace settings            Revert configuration to prior documented state. Direct reversal permitted.                                                                  Dev: no. Test: notification. Prod: operator approval.                     Prior config snapshot, change diff, reason logged in journal

  Semantic Model       TMDL/TMSL definitions, DAX measures, relationships, RLS roles           Revert to prior model version in version control. Redeploy prior version.                                                                   Test: operator approval. Prod: operator approval always.                  Prior model version, deployment record, reason, impact assessment

  Deployment           Published pipeline, published semantic model, workspace-level publish   Unpublish or redeploy prior version. May require workspace-admin elevation.                                                                 Test: operator approval. Prod: operator approval always.                  Prior deployment manifest, approval record, rollback verification test

  Data                 Rows written to tables, records modified, partitions replaced           Cannot be directly reversed. Must be handled through a new controlled request (Bug Fix or Enhancement) that explicitly corrects the data.   Always requires operator approval (new request with its own lifecycle).   New request ID, root cause analysis, correction plan, data validation evidence post-correction
  -------------------- ----------------------------------------------------------------------- ------------------------------------------------------------------------------------------------------------------------------------------- ------------------------------------------------------------------------- ------------------------------------------------------------------------------------------------

The rollback plan in the release manifest must specify the applicable rollback class for each artifact in the release. Data-impacting releases must explicitly document that data rollback requires a new controlled request.

17\. Security and Governance

17.1 Secrets Policy

-   Inline secrets are prohibited in all files: code, config, context YAML, documentation, prompts.

-   Credentials are stored in an external secrets manager (Azure Key Vault, AWS Secrets Manager, or equivalent).

-   Context files reference credentials by vault key name, never by value.

-   The AI system never receives, stores, or transmits raw credential values. It receives only reference identifiers.

-   If a credential is accidentally exposed in any artifact, the request enters blocked state and the operator is alerted immediately.

17.2 Customer / Tenant Isolation

-   Each customer has its own namespace (directory tree) under /customers/{customer-id}/.

-   No file, variable, or context from one customer namespace may be read or referenced by another customer's session.

-   Cross-customer operations are prohibited. There is no "global customer" context.

-   Shared assets (templates, policies, schemas) live outside customer namespaces and are read-only to customer sessions.

17.3 Environment Separation

-   Every customer workspace mapping includes an environment designation: dev, test, or prod.

-   The system defaults to dev for all new work unless the routing manifest explicitly targets test or prod.

-   Production writes require explicit operator approval per the approval matrix (Section 9.1).

-   Test environment writes require operator notification; approval required only when a risk trigger fires.

17.4 Permission Model

The system operates under three permission tiers. The lowest sufficient tier is used by default.

  -------------------- --------------------------------------------------------------------------------------------------------------------- --------------------------- --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Tier**             **Permissions**                                                                                                       **Default Access**          **Elevation Rules**

  Delivery (Default)   Read/write to project-scoped tables, notebooks, pipelines. Read-only to workspace metadata.                           All requests start here.    No elevation needed. Standard operating tier.

  Workspace-Admin      Workspace-level operations: RBAC assignment, lakehouse/warehouse creation, capacity management, publish operations.   Not available by default.   Allowed only when: (1) explicitly required by the task, (2) pre-approved through the approval model, (3) scoped to the minimum necessary boundary, and (4) fully audited in execution journal and approval record.

  Tenant-Admin         Tenant-level operations: workspace creation, capacity provisioning, cross-workspace governance.                       Not available by default.   Allowed only for onboarding or disaster recovery. Requires Tier 3 classification, explicit operator approval, and full audit trail. Must be de-escalated immediately after the scoped task completes.
  -------------------- --------------------------------------------------------------------------------------------------------------------- --------------------------- --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

Elevated permissions are prohibited by default. Any elevation is temporary, scoped, approved, and audited. The system actively de-escalates to Delivery tier after each elevated operation completes.

17.5 Audit Trail

-   Every state change, approval, artifact creation, permission elevation, and error is logged in the execution journal.

-   Execution journals are append-only and stored in the request context directory.

-   Git history provides a complete version history of all artifacts.

-   Audit evidence is retained for the lifetime of the customer engagement plus any contractual retention period.

18\. Multi-Customer Scalability

18.1 Customer Namespace Rules

-   Customer ID is the namespace root: /customers/{customer-id}/

-   Customer IDs must be lowercase alphanumeric with hyphens. No spaces, no special characters.

-   Project IDs follow the same convention within the customer namespace.

-   Request IDs are unique within a project. Format: REQ-{YYYYMMDD}-{NNN} (e.g., REQ-20260324-001).

18.2 Reusable Asset Strategy

  ----------------------- ------------------------ ----------------------------------------------------
  **Asset Type**          **Location**             **Versioning**

  Notebook Templates      /templates/notebooks/    Semantic versioning in filename or header (v1, v2)

  Pipeline Templates      /templates/pipelines/    Semantic versioning

  Model Templates         /templates/models/       Semantic versioning

  DAX Libraries           /templates/dax/          Semantic versioning

  Doc Templates           /templates/docs/         Semantic versioning

  Validation Checklists   /templates/validation/   Semantic versioning

  Skills                  /skills/                 Git history (implicit versioning)

  Policies                /policies/               Git history + policy version header

  Workflows               /workflows/              Git history

  Schemas                 /schemas/                Schema version field in YAML header
  ----------------------- ------------------------ ----------------------------------------------------

18.3 Asset Lifecycle

-   New assets are created as v1. Updates increment the version.

-   Deprecated assets are marked with a deprecated: true flag and a deprecation date. They are not deleted.

-   Customer-specific overrides of shared templates are stored in the customer's directory, not in /templates/.

-   Changes to shared assets (templates, policies, schemas) require a review of all active customer projects that use them.

18.4 Onboarding a New Customer

15. Create customer namespace: mkdir -p customers/{customer-id}/projects

16. Copy and populate customer-context.yaml from schema.

17. Register Fabric tenant, workspace(s), and credential vault references.

18. Document known data sources in source_catalog.

19. Apply naming overrides or accept defaults.

20. Optionally create a customer-level CLAUDE.md only if customer-specific rules materially differ from global defaults (see Section 21.3).

21. Customer is ready to receive projects and requests.

18.5 Creating a New Project

22. Create project namespace: mkdir -p customers/{customer-id}/projects/{project-id}/{models,docs,code,requests}

23. Copy and populate project-context.yaml from schema.

24. Run Environment Scout to inventory existing Fabric assets for this project scope.

25. Optionally create a project-level CLAUDE.md only if project-specific rules materially differ (see Section 21.3). Most projects will not need one.

26. Project is ready to receive requests.

19\. Definition of Done

Each workload type has explicit completion criteria. A request cannot transition to ready_for_delivery unless all mandatory items are satisfied.

19.1 Full Implementation

-   All medallion phases complete (or entry-point-adjusted scope complete)

-   All quality gates (G0--G5) passed

-   Dimensional model spec finalized and versioned

-   Semantic model definition finalized and versioned

-   All notebooks, pipelines, and SQL scripts committed

-   Data dictionary complete for all new/modified entities

-   Architecture diagram, ER diagram, and lineage diagram produced

-   Runbook produced and actionable

-   Handoff document produced

-   Release manifest produced with per-class rollback plan

-   Execution journal complete

-   All assumptions recorded in register

-   All ADRs recorded in decision log

19.2 Bug Fix

-   Root cause identified and documented in request summary

-   Fix implemented and code-reviewed (G2)

-   Data validation passed (G3) for affected scope

-   Change log updated

-   Affected code artifact committed

-   Execution journal complete

19.3 Enhancement

-   Enhancement implemented and code-reviewed (G2)

-   Data validation passed (G3) if data-impacting

-   Change log updated

-   Data dictionary updated if schema changed

-   Affected artifacts committed

-   Execution journal complete

19.4 Model Design

-   Dimensional model spec produced (YAML + Mermaid ER)

-   Grain definition document produced

-   SCD strategy matrix produced

-   Design review (G1) passed

-   All arbitration decisions recorded as ADRs

-   Assumptions register complete

-   Execution journal complete

Full Definition of Done matrices for all eight workload types are in policies/definition-of-done.md.

20\. Non-Functional Requirements

  ----------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Requirement**   **Specification**

  Reliability       The system produces consistent outputs for identical inputs (idempotency). Failed steps are retryable without side effects. Partial failures do not corrupt project state.

  Auditability      Every decision, state change, approval, permission elevation, and artifact creation is logged in the execution journal. Git history provides version-level audit. Retention: lifetime of engagement plus contractual period.

  Security          No inline secrets. Credential references only. Customer isolation at namespace level. Three-tier permission model with elevation by exception. Production writes require explicit approval.

  Maintainability   Modular repository structure. Capabilities, policies, workflows, and schemas are independently versionable. Shared assets have deprecation lifecycle. No monolithic files.

  Resumability      Any interrupted request can resume from the last successful checkpoint. Multi-session work supported via checkpoint artifacts and execution journal.

  Traceability      Every output artifact traces to: the request that produced it, the capability that generated it, the inputs consumed, the quality gates passed, and the approvals received.

  Scalability       Customer isolation enables linear scaling. Request-scoped contexts enable parallel execution. Anti-starvation rules prevent queue imbalance. Reusable assets accelerate delivery as the library grows.

  Observability     Structured metrics derivable from execution journals at four aggregation tiers (per-run, per-request, per-project, service-level). No custom instrumentation required.
  ----------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

**PART III**

Claude Reference Architecture

21\. Mapping the Blueprint to Claude

21.1 Why Claude

Claude supports long-context sessions, structured file output, tool use, and both human-driven and API-driven invocation. It maps cleanly to the operating model: capabilities become skill files, context becomes YAML on disk, workflows become prompt chains, and the control plane is implemented through structured state management in the filesystem.

21.2 Memory Hierarchy

Claude uses a four-layer memory model with explicit precedence:

  ----------------------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- ---------------------------------------------------------------------------------------------------------------------------------- --------------------------------------------------------------------
  **Layer**                           **What It Contains**                                                                                                                                                                                                **Precedence**                                                                                                                     **Location**

  Layer 1: Root CLAUDE.md             Thin core operating contract: mission, principles, control-plane summary, clarification policy, approval summary, canonical state model, security boundaries, documentation minimums, module loading instructions   Global rules. Always loaded. Always authoritative.                                                                                 / (repository root)

  Layer 2: Imported Modules           Detailed capability instructions (/skills), policy definitions (/policies), workflow templates (/workflows), schemas (/schemas), delivery templates (/templates)                                                    Detailed rules. Loaded by reference from root CLAUDE.md. Supplements but never contradicts Layer 1.                                /skills, /policies, /workflows, /schemas, /templates

  Layer 3: Nested Subtree CLAUDE.md   Customer-specific overrides or project-specific constraints. Optional and exceptional. Most customers and projects will not have one. See Section 21.3 for strict usage rules.                                      Local overrides. Loaded when operating within a customer/project scope. May add or constrain; must never contradict Layers 1--2.   /customers/{id}/CLAUDE.md, /customers/{id}/projects/{id}/CLAUDE.md

  Layer 4: Subagents                  Specialized execution helpers for workloads that genuinely benefit from isolated, focused processing. See Section 21.8 for usage criteria.                                                                          Execution-scoped. Inherits all higher-layer rules. Cannot override policies or controls.                                           Invoked by Orchestrator when needed
  ----------------------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- ---------------------------------------------------------------------------------------------------------------------------------- --------------------------------------------------------------------

21.3 Nested Subtree CLAUDE.md: Policy

Nested CLAUDE.md files are optional, exceptional, and selective. The default expectation is that most customers and most projects will not need one. They exist only for cases where local rules materially differ from the global operating system.

**When to create:** Only when a customer or project has specific requirements that cannot be expressed through customer-context.yaml fields (e.g., naming_overrides, source_catalog) and that genuinely require different operational behavior.

Valid examples:

-   A customer requires a non-standard approval threshold (e.g., all changes require approval, not just Tier 2+)

-   A project uses a non-Kimball modeling methodology by customer mandate

-   A customer's regulatory environment imposes additional documentation requirements beyond the standard proportional policy

Invalid uses (must not create a nested CLAUDE.md for these):

-   Restating global policies, naming conventions, or quality gates that already apply

-   Adding general Fabric knowledge that belongs in a skill file

-   Convenience notes or project documentation (use /docs/ instead)

Constraints:

-   A nested CLAUDE.md must not duplicate content from the root CLAUDE.md or any imported module.

-   It must be concise: typically 20--100 lines of local overrides or additions, not a restated operating system.

-   It must never contradict root CLAUDE.md or any policy file. If there is a conflict, the root and policies win.

-   It must begin with a header stating its scope and the specific reason it exists.

21.4 Precedence Rules

-   If a nested CLAUDE.md conflicts with root CLAUDE.md, root wins.

-   If a skill file conflicts with a policy file, the policy wins (policies are governance; skills are capability instructions).

-   If a customer override conflicts with a global template, the customer override wins within that customer's namespace only.

-   Subagents inherit all rules from Layers 1--3. They cannot override security, approval, or clarification policies.

-   When in doubt, the most restrictive interpretation applies.

21.5 Root CLAUDE.md Specification

The root CLAUDE.md must remain thin: approximately 200--400 lines. It contains:

27. Identity and Mission

28. Execution Mode Declaration (Bootstrap vs Live Delivery, with detection rules)

29. Operating Principles (the 13 principles from Section 3.2, one line each)

30. Module Loading Instructions (explicit file paths for every module)

31. Canonical State Model Summary (twelve states, one-liner each; reference /policies/control-plane.md)

32. Clarification Policy Summary (reference /policies/clarification-and-assumptions.md)

33. Approval Model Summary (reference /policies/approval-matrix.md)

34. Security Boundaries (secrets prohibition, isolation, three-tier permissions)

35. Documentation Minimums (reference /policies/documentation-standards.md)

36. Naming Convention Summary (compact table; reference /policies/naming-standards.md)

37. Quality Gate Summary (G0--G5 one-liners; reference /policies/quality-gates.md)

38. New Request Handling Procedure (step-by-step)

39. Memory Precedence Rules

40. Nested CLAUDE.md Policy Summary (optional, exceptional, selective; reference Section 21.3)

21.6 Module Loading Protocol

When Claude begins a session, it loads the root CLAUDE.md automatically. For each request, the Orchestrator logic instructs Claude to load additional modules:

-   Always loaded: /policies/clarification-and-assumptions.md, /policies/quality-gates.md, /policies/naming-standards.md

-   Loaded per workflow: the specific workflow file from /workflows/

-   Loaded per capability step: the relevant skill file from /skills/

-   Loaded for customer context: customer-context.yaml and any customer-level CLAUDE.md (if it exists)

-   Loaded for project context: project-context.yaml and any project-level CLAUDE.md (if it exists)

This lazy-loading approach keeps the active context window focused on the current step.

21.7 Context Mapping

  ----------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Blueprint Concept**   **Claude Implementation**

  Customer Context        YAML file at /customers/{customer-id}/customer-context.yaml. Loaded when customer is activated.

  Project Context         YAML file at /customers/{customer-id}/projects/{project-id}/project-context.yaml. Loaded when project is activated.

  Request Context         YAML file at /customers/{customer-id}/projects/{project-id}/requests/{request-id}/request-context.yaml. Status field uses only the twelve canonical states.

  Routing Manifest        YAML at /customers/{customer-id}/projects/{project-id}/requests/{request-id}/routing-manifest.yaml. Produced by Request Analyst.

  Execution Journal       Structured YAML entries in /customers/{customer-id}/projects/{project-id}/requests/{request-id}/journal/. All state references use canonical twelve-state model.

  Checkpoints             YAML files in /customers/{customer-id}/projects/{project-id}/requests/{request-id}/checkpoints/. One per completed capability step.

  Approval Records        YAML files in /customers/{customer-id}/projects/{project-id}/requests/{request-id}/approvals/. One per approval event.

  Assumptions Register    YAML file at /customers/{customer-id}/projects/{project-id}/requests/{request-id}/assumptions.yaml. Append-only.

  Quality Evidence        YAML files in /customers/{customer-id}/projects/{project-id}/requests/{request-id}/evidence/. One per gate result.

  Release Manifest        YAML at /customers/{customer-id}/projects/{project-id}/requests/{request-id}/outputs/release-manifest.yaml. Includes per-class rollback plan.

  Context Repository      Git repository. All files versioned. Git history = complete audit trail.
  ----------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------

21.8 Workflow Execution in Claude

  ---------------------------- -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Workflow Concept**         **Claude Implementation**

  Capability Activation        Claude reads the skill file for the current step. The skill file contains role identity, domain knowledge, input/output contracts, and template references.

  Routing Manifest Execution   Orchestrator logic reads routing-manifest.yaml and executes capabilities in sequence, loading each skill file as needed.

  Quality Gates                Claude loads /policies/quality-gates.md, runs the checklist, produces a quality evidence YAML entry. If the gate fails, request transitions to qa_failed (canonical state).

  Approval Gates               Claude produces the evidence package, records an approval_request event in the journal, and transitions to awaiting_approval (canonical state). Operator reviews and records decision.

  Blocked Handling             If blocking dependency detected, Claude records the blocker in the journal, transitions to blocked (canonical state), and outputs a focused clarification question or dependency description.

  Multi-Session Resume         Each session loads the request's last checkpoint. Claude reads the checkpoint, loads appropriate context, and continues from the next step.

  Artifact Output              All artifacts written to filesystem. Git commit after each meaningful unit of work.
  ---------------------------- -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

21.9 Subagent Guidance

Subagents are used selectively, only when a workload genuinely benefits from isolated, focused processing. Modular skill files are preferred for most work.

  ------------------------------------------------------------------------------------------------------ -------------------------------------------------------------------------------
  **Use Subagent When**                                                                                  **Use Skill File When**

  The task requires sustained, deep focus on a single domain (e.g., complex SCD2 across 20 dimensions)   The task is a standard capability step executable with skill file guidance

  The task produces a large, self-contained artifact (e.g., complete DAX measure library)                The task requires coordination with other capabilities or shared context

  The task involves compute-intensive analysis (e.g., profiling a large schema catalog)                  The task is part of a workflow sequence where context must flow between steps
  ------------------------------------------------------------------------------------------------------ -------------------------------------------------------------------------------

Subagents inherit all policies from Layers 1--3. They receive scoped context and return structured artifacts. They cannot override security, approval, or clarification policies.

21.10 Claude Code vs Claude Projects

  ----------------- -------------------------------------------------------- --------------------------------------------------------
  **Dimension**     **Claude Code (Recommended)**                            **Claude Projects**

  Filesystem        Full read/write. Operates directly on Git repo.          Limited. Files uploaded to project knowledge.

  Automation        High. CLI scriptable, pipeable, CI/CD integrable.        Low. Web UI only.

  Context Loading   Automatic via CLAUDE.md and filesystem paths.            Manual upload of context files.

  Multi-Session     Checkpoints on disk. Resume by loading checkpoint.       Requires re-uploading context each session.

  Best For          Production operation. Multi-customer. Automation path.   Prototyping. Single customer. Chat-preferred operator.
  ----------------- -------------------------------------------------------- --------------------------------------------------------

Recommendation: Use Claude Code. The filesystem-native model maps directly to the modular repository structure, and the CLI provides the automation path for Phases 2--4.

21.11 Architecture Diagram

Mermaid notation for the Claude implementation architecture:

graph TB

> subgraph Intake\[\"Intake Layer\"\]
>
> OP\[Human Operator\]
>
> API\[Portal / API / Queue\]
>
> end
>
> subgraph Core\[\"Claude Code Session\"\]
>
> CMD\[CLAUDE.md - Thin Core Contract\]
>
> CMD \--\> SK\[/skills/ - 9 Capability Files\]
>
> CMD \--\> PO\[/policies/ - 12 Governance Files\]
>
> CMD \--\> WF\[/workflows/ - 10 Workflow Definitions\]
>
> end
>
> subgraph Context\[\"Git Repository\"\]
>
> SC\[/schemas/ - 12 Machine-Readable Contracts\]
>
> TM\[/templates/ - Delivery Templates\]
>
> CX\[/customers/{customer-id}/\]
>
> CX \--\> CC\[customer-context.yaml\]
>
> CX \--\> PJ\[{projects/{project-id}/}\]
>
> PJ \--\> PC\[project-context.yaml\]
>
> PJ \--\> RQ\[requests/{request-id}/\]
>
> RQ \--\> JN\[journal/\]
>
> RQ \--\> CP\[checkpoints/\] ; RQ \--\> AP\[approvals/\]
>
> RQ \--\> EV\[evidence/\] ; RQ \--\> OUT\[outputs/\]
>
> end
>
> OP \--\> Core
>
> API -.-\> Core
>
> Core \<\--\> Context

**PART IV**

Implementation Prompt: Single-Pass Build

22\. The Final Build Prompt

22.1 Purpose

This prompt generates the complete v3.2.1 modular repository in a single pass. When executed in Claude Code from an empty Git repository, it produces the full operating system: thin core CLAUDE.md, all skill files, policy files, workflow definitions, schemas, templates, validation checklists, and starter assets.

22.2 Pre-Requisites

-   Claude Code installed and authenticated

-   An empty Git repository initialized (git init)

-   Operator is in the repository root

22.3 Execution Mode

This prompt runs in Bootstrap / Build Mode. The AI completes the full build without asking questions, without pausing for approval, and without entering any Live Delivery controls. This is factory assembly. Live Delivery Mode activates only after the build is complete and the first customer request arrives.

22.4 The Prompt

Copy everything below the line and pass it to Claude Code as a single prompt.

**BEGIN PROMPT**

You are building the complete AI Fabric Dev Team operating system, v3.2.1.

This is BOOTSTRAP / BUILD MODE. Complete the full build in one pass.

Do not ask questions. Do not pause for confirmation. Do not enter any

Live Delivery Mode controls (approvals, blocked states, clarification).

Those controls are what you are building, not what you are following now.

After the build is complete, the system will operate in LIVE DELIVERY

MODE where all enterprise controls are active.

=================================================================

WHAT YOU ARE BUILDING

=================================================================

An AI-powered delivery system for a productized consulting company

offering Fabric Engineer as a Service. The system handles:

\- Full end-to-end Microsoft Fabric implementations

\- Bug fixes, enhancements, feature additions, troubleshooting

\- Medallion architecture (Bronze / Silver / Gold / Semantic)

\- Kimball dimensional modeling and Power BI semantic modeling

\- Documentation and diagram generation for every engagement

\- Multiple concurrent customers with full isolation

The system is operated manually first (human operator) and is

designed for future automation (API, portal, queue integration).

=================================================================

CRITICAL V3.2.1 RULES TO ENFORCE

=================================================================

These rules must be reflected in every generated file.

1\. CANONICAL STATE MODEL (TWELVE STATES ONLY)

> The only valid request lifecycle states are:
>
> received, triaged, waiting_for_context, planned,
>
> awaiting_approval, executing, qa_failed, blocked,
>
> ready_for_delivery, delivered, closed, cancelled
>
> No file may use alternate terms like \'completed\', \'failed\',
>
> \'in_progress\', or \'in_review\'. External terms must be mapped
>
> to canonical states at integration boundaries.

2\. CANONICAL APPROVAL POLICY

> \- Dev: auto-progress unless a risk trigger fires
>
> \- Test: notification default; approval only when risk triggers
>
> fire (schema change, security change, production-adjacent data)
>
> \- Prod: explicit human approval always required, no exceptions
>
> \- No automation phase may auto-approve production changes
>
> \- The approval matrix (Section 9.1 of the blueprint) is the
>
> ceiling that no automation phase may exceed

3\. TEMPLATE CONTENT RULE (THREE-TIER)

> \- PROHIBITED: TODOs, empty stubs, unresolved placeholders,
>
> markers like \'TBD\', \'add details here\', \'to be completed\'
>
> \- ALLOWED: Structured instructional boilerplate, field labels,
>
> section headings with guidance on what to write, example values
>
> \- REQUIRED: Every template section must contain actionable
>
> guidance that tells the operator what content goes there
>
> All generated files must comply. No file may be empty or stub.

4\. PERMISSION MODEL (THREE TIERS)

> \- Delivery (default): project-scoped read/write
>
> \- Workspace-Admin: allowed only when explicitly required,
>
> pre-approved, scoped, and fully audited
>
> \- Tenant-Admin: onboarding/recovery only, requires Tier 3
>
> classification and operator approval
>
> Elevated permissions are prohibited by default. The system
>
> actively de-escalates after each elevated operation.

5\. ROLLBACK CLASSES (FIVE CLASSES)

> \- Code/Artifact: Git revert, direct reversal
>
> \- Configuration: revert to prior state, direct reversal
>
> \- Semantic Model: redeploy prior version, approval required
>
> \- Deployment: unpublish/redeploy, approval required
>
> \- Data: cannot be directly reversed; requires new controlled
>
> request with its own lifecycle. Always requires approval.
>
> Release manifests must specify rollback class per artifact.

6\. OBSERVABILITY AGGREGATION (FOUR TIERS)

> \- Tier 1: Per-Run (single capability step)
>
> \- Tier 2: Per-Request (full request lifecycle)
>
> \- Tier 3: Per-Project (all requests in project)
>
> \- Tier 4: Service-Level (all customers and projects)
>
> Higher tiers are derived from lower tiers. The execution
>
> journal is the single source of truth.

7\. QUEUE FAIRNESS

> \- Aging: requests waiting \>2x tier SLO target are promoted
>
> one priority level (max one promotion per request)
>
> \- Hard ceiling: no request waits \>3x tier SLO without
>
> execution or operator escalation

8\. NESTED CLAUDE.MD POLICY

> \- Nested subtree CLAUDE.md files are OPTIONAL, EXCEPTIONAL,
>
> and SELECTIVE. Most customers/projects will not have one.
>
> \- They must only exist where local rules materially differ
>
> from global defaults.
>
> \- They must not duplicate global content.
>
> \- They must be concise (20-100 lines).

=================================================================

REPOSITORY STRUCTURE (79 FILES)

=================================================================

Create the following modular structure:

CLAUDE.md \# Thin core contract (200-400 lines)

README.md \# Repo overview and usage guide

.gitignore

skills/ \# 9 files

> request-analyst.md
>
> environment-scout.md
>
> source-data-analyst.md
>
> dimensional-modeler.md
>
> fabric-engineer.md
>
> semantic-model-builder.md
>
> documentation-engineer.md
>
> quality-assurance-analyst.md
>
> orchestrator.md

policies/ \# 12 files

> clarification-and-assumptions.md
>
> approval-matrix.md
>
> quality-gates.md
>
> control-plane.md
>
> security-and-governance.md
>
> documentation-standards.md
>
> naming-standards.md
>
> release-and-rollback.md
>
> observability-and-metrics.md
>
> definition-of-done.md
>
> customer-isolation.md
>
> asset-management.md

workflows/ \# 10 files

> full-implementation.md
>
> phase-implementation.md
>
> feature-addition.md
>
> enhancement.md
>
> bug-fix.md
>
> troubleshooting.md
>
> documentation-only.md
>
> model-design-only.md
>
> customer-onboarding.md
>
> project-setup.md

schemas/ \# 12 files

> customer-context.schema.yaml
>
> project-context.schema.yaml
>
> request-context.schema.yaml
>
> routing-manifest.schema.yaml
>
> execution-state.schema.yaml
>
> approval-record.schema.yaml
>
> assumptions-register.schema.yaml
>
> decision-log.schema.yaml
>
> release-manifest.schema.yaml
>
> quality-evidence.schema.yaml
>
> execution-journal.schema.yaml
>
> checkpoint.schema.yaml

templates/ \# 32 files

> notebooks/
>
> nb_bronze_ingest_full.py
>
> nb_bronze_ingest_incremental.py
>
> nb_silver_transform.py
>
> nb_silver_scd2.py
>
> nb_gold_fact_build.py
>
> nb_gold_dim_build.py
>
> nb_data_profiling.py
>
> pipelines/
>
> pl_metadata_driven_ingest.json
>
> pl_master_orchestration.json
>
> pl_single_entity_refresh.json
>
> models/
>
> starter_sales_star.yaml
>
> starter_finance_star.yaml
>
> dim_date.yaml
>
> scd_strategy_matrix.yaml
>
> dax/
>
> time_intelligence.dax
>
> running_totals.dax
>
> period_over_period.dax
>
> kpi_measures.dax
>
> calculation_group_time.dax
>
> docs/
>
> sdd_template.md
>
> data_dictionary_template.md
>
> runbook_template.md
>
> adr_template.md
>
> handoff_template.md
>
> request_summary_template.md
>
> change_log_template.md
>
> validation/
>
> gate_g0_request.md
>
> gate_g1_design.md
>
> gate_g2_code.md
>
> gate_g3_data.md
>
> gate_g4_docs.md
>
> gate_g5_delivery.md

customers/ \# 1 file

> .gitkeep

=================================================================

CLAUDE.MD REQUIREMENTS (THIN CORE - 200-400 LINES)

=================================================================

The root CLAUDE.md is the master operating contract. It must be THIN.

It must NOT contain detailed capability instructions, full policy

text, or domain knowledge. Those belong in the module files.

CLAUDE.md must contain:

1\. IDENTITY AND MISSION

2\. EXECUTION MODE DECLARATION (Bootstrap vs Live Delivery)

3\. OPERATING PRINCIPLES (13 principles, one line each)

4\. MODULE LOADING INSTRUCTIONS (explicit file paths)

5\. CANONICAL STATE MODEL SUMMARY (12 states, one-liner each;

> reference /policies/control-plane.md for full spec)

6\. CLARIFICATION POLICY SUMMARY

> (reference /policies/clarification-and-assumptions.md)

7\. APPROVAL MODEL SUMMARY

> (reference /policies/approval-matrix.md)

8\. SECURITY BOUNDARIES (secrets prohibition, isolation,

> three-tier permissions)

9\. DOCUMENTATION MINIMUMS

> (reference /policies/documentation-standards.md)

10\. NAMING CONVENTION SUMMARY (compact table;

> reference /policies/naming-standards.md)

11\. QUALITY GATE SUMMARY (G0-G5 one-liners;

> reference /policies/quality-gates.md)

12\. NEW REQUEST HANDLING PROCEDURE (step-by-step)

13\. MEMORY PRECEDENCE RULES

> (Layer 1 \> Layer 2 \> Layer 3 \> Layer 4;
>
> policies \> skills; most restrictive wins)

14\. NESTED CLAUDE.MD POLICY (optional, exceptional, selective)

=================================================================

SKILL FILE REQUIREMENTS (9 FILES)

=================================================================

Each skill file must contain: role identity, scope boundaries,

input/output contracts, domain knowledge, template references,

quality criteria, common patterns, error handling guidance.

request-analyst.md: Classification for 8 types, 3 tiers; entry

> point detection; routing manifest generation; clarification
>
> policy application; risk classification.

environment-scout.md: Fabric workspace inspection; asset detection;

> entry-point mapping; inventory output format.

source-data-analyst.md: 7 analysis types; output formats; quality

> scoring; schema catalog structure.

dimensional-modeler.md: Full Kimball rules; star schema patterns;

> fact/dim/SCD types; grain definition; 3 input modes; conflict
>
> arbitration with precedence rules; bus matrix; conformed dims.

fabric-engineer.md: Medallion patterns; metadata-driven ingestion;

> incremental loads; SCD in PySpark/SparkSQL; LH vs WH criteria;
>
> pipeline orchestration; performance optimization.

semantic-model-builder.md: TMDL; DAX patterns; time intelligence;

> calculation groups; relationships; RLS; optimization.

documentation-engineer.md: Doc type inventory; proportional rules;

> Mermaid diagram rules per type; doc lifecycle.

quality-assurance-analyst.md: Gate execution (per gate); code/data/

> model/semantic/doc checklists; quality evidence format.

orchestrator.md: Workflow execution; capability sequencing; state

> transition mgmt (canonical 12 states only); checkpointing;
>
> resume protocol; artifact assembly; release manifest; journal.

=================================================================

POLICY FILE REQUIREMENTS (12 FILES)

=================================================================

clarification-and-assumptions.md: Dual-mode spec (Bootstrap vs

> Live Delivery); non-blocking vs blocking; assumption register
>
> format; never-invent rule.

approval-matrix.md: Full risk-dimension table; canonical approval

> policy (Dev auto/Test notify+risk triggers/Prod always);
>
> approval record format; denial handling; escalation.

quality-gates.md: G0-G5 full specs; per-gate trigger, checklist,

> pass/fail, failure action; max 3 rework cycles then escalate;
>
> quality evidence output format. Per-gate approval must align
>
> with the canonical approval policy: auto for Tier 1 dev with no
>
> with the canonical approval policy: G0 operator for Tier 2+ manifest approvals; G1 operator always;
>
> G2 and G4 operator only when a Section 9.1 approval trigger applies; G5 operator for Tier 3 delivery approval, all prod, and risk-triggered test.

control-plane.md: Full 12-state lifecycle with transition table;

> state machine diagram (Mermaid); canonical state authority note;
>
> retry rules; idempotency contract; checkpointing; resume;
>
> rollback; concurrency; queue fairness (aging/anti-starvation);
>
> escalation thresholds.

security-and-governance.md: Secrets policy; isolation; env

> separation; three-tier permission model (delivery/workspace-admin/
>
> tenant-admin) with elevation rules; audit trail; retention.

documentation-standards.md: Proportional documentation matrix;

> diagram type selection; template references; doc lifecycle.

naming-standards.md: Full naming table; customer override mechanism.

release-and-rollback.md: Release manifest format with canonical

> 6-field artifact tuple (name/type/path/checksum/version/
>
> rollback_class); deployment rules per env (aligned with approval
>
> matrix); five rollback classes (code/config/semantic/deployment/
>
> data) with per-class approval, evidence, and method; rollback
>
> plan requirements.

observability-and-metrics.md: Execution journal with canonical

> 12-event enum (status_change, capability_start, capability_end,
>
> gate_start, gate_result, approval_request, approval_decision,
>
> assumption_recorded, checkpoint_created, error, escalation,
>
> permission_elevation); four-tier aggregation model (per-run/
>
> per-request/per-project/service); metric definitions with
>
> derivation source; error classification; SLO definitions;
>
> review cadence.

definition-of-done.md: DoD matrices for all 8 workload types;

> mandatory vs conditional items; validation procedure.

customer-isolation.md: Namespace rules; cross-customer prohibition;

> shared asset read-only access.

asset-management.md: Semantic versioning; deprecation lifecycle;

> customer override storage; shared asset change management.

=================================================================

WORKFLOW FILE REQUIREMENTS (10 FILES)

=================================================================

Each workflow: step table (step/capability/activity/gate); entry

conditions; required inputs; expected outputs; approval points;

Definition of Done reference. All state references use canonical

12 states only.

=================================================================

SCHEMA FILE REQUIREMENTS (12 FILES)

=================================================================

All schemas: valid YAML; schema version header; all fields with

types and descriptions; required vs optional; example values;

enum values where applicable. The status field in

request-context.schema.yaml must enumerate exactly the 12

canonical states. No alternate status vocabulary. The event_type

field in execution-journal.schema.yaml must enumerate exactly the

12 canonical events: status_change, capability_start,

capability_end, gate_start, gate_result, approval_request,

approval_decision, assumption_recorded, checkpoint_created,

error, escalation, permission_elevation. The artifacts\[\] field in

release-manifest.schema.yaml must use the canonical 6-field tuple:

{name, type, path, checksum, version, rollback_class}.

=================================================================

TEMPLATE FILE REQUIREMENTS (32 FILES)

=================================================================

THREE-TIER TEMPLATE CONTENT RULE:

\- PROHIBITED: TODOs, empty stubs, unresolved placeholders, \'TBD\'

\- ALLOWED: Structured instructional boilerplate, field labels,

> section headings with guidance, example values

\- REQUIRED: Every section must have actionable guidance

Notebook templates: valid PySpark; parameterized variables;

> header blocks; error handling; logging; Spark best practices.

Pipeline templates: valid Fabric Pipeline JSON; parameterized

> activities; error handling; logging hooks.

Model templates: complete fact/dim definitions; grain; SCD;

> Mermaid ER source.

DAX templates: valid DAX; comments; organized by domain.

Doc templates: all section headings with instructional guidance

> (not placeholder text); ready to fill for a real project.

Validation checklists: checkbox items; pass/fail criteria;

> failure handling instructions.

=================================================================

EXECUTION INSTRUCTIONS

=================================================================

1\. Create the full directory structure.

2\. Write the root CLAUDE.md (thin core, 200-400 lines).

3\. Write all 9 skill files.

4\. Write all 12 policy files.

5\. Write all 10 workflow files.

6\. Write all 12 schema files.

7\. Write all 32 template files (notebooks, pipelines, models,

> DAX, docs, validation checklists).

8\. Write README.md with usage instructions.

9\. Write .gitignore.

10\. Final review: list all 79 files created and verify nothing

> is missing, truncated, or stub.

Every file must be complete and production-ready.

No TODOs. No stubs. No unresolved placeholders.

Templates may contain structured instructional boilerplate and

field labels, but must not contain vague filler or \'TBD\' markers.

This is Bootstrap Mode. Build everything now.

**END PROMPT**

22.5 What the Prompt Produces

  ----------------------- ----------- --------------------------------------------------------------
  **Component**           **Files**   **Purpose**

  CLAUDE.md               1           Thin core operating contract (200--400 lines)

  Skill Files             9           Detailed capability instructions, one per capability

  Policy Files            12          Governance rules, controls, standards, DoD

  Workflow Files          10          Step-by-step procedures per workload type + onboarding/setup

  Schema Files            12          Machine-readable contracts for all structured data

  Notebook Templates      7           Parameterized PySpark for all medallion phases + profiling

  Pipeline Templates      3           Fabric Pipeline JSON for ingestion and orchestration

  Model Templates         4           Starter star schemas, date dim, SCD matrix

  DAX Templates           5           Time intelligence, KPIs, calculation groups

  Doc Templates           7           Markdown templates for all documentation types

  Validation Checklists   6           Gate-specific checklists (G0--G5)

  Config                  2           README.md and .gitignore

  Customers               1           .gitkeep placeholder for customer namespaces

  TOTAL                   79          Complete operating system
  ----------------------- ----------- --------------------------------------------------------------

22.6 First Request After Build

41. git add -A && git commit -m \"v3.2.1: AI Fabric Dev Team operating system\"

42. Create first customer: follow /workflows/customer-onboarding.md

43. Create first project: follow /workflows/project-setup.md

44. Start Claude Code session in repo root. Claude loads CLAUDE.md automatically.

45. Tell Claude: \"Load customer context for {customer-id}, project {project-id}. New request: {description}\"

46. System is now in LIVE DELIVERY MODE. All enterprise controls are active.

**PART V**

Reference Tables, Matrices, and Implementation Decisions

23\. Final Repository Tree

The complete v3.2.1 repository structure. Total: 79 files across 6 top-level directories.

/ \# 3 root files

> CLAUDE.md \# Thin core contract (200-400 lines)
>
> README.md \# Usage guide
>
> .gitignore
>
> skills/ \# 9 files
>
> request-analyst.md
>
> environment-scout.md
>
> source-data-analyst.md
>
> dimensional-modeler.md
>
> fabric-engineer.md
>
> semantic-model-builder.md
>
> documentation-engineer.md
>
> quality-assurance-analyst.md
>
> orchestrator.md
>
> policies/ \# 12 files
>
> clarification-and-assumptions.md
>
> approval-matrix.md
>
> quality-gates.md
>
> control-plane.md
>
> security-and-governance.md
>
> documentation-standards.md
>
> naming-standards.md
>
> release-and-rollback.md
>
> observability-and-metrics.md
>
> definition-of-done.md
>
> customer-isolation.md
>
> asset-management.md
>
> workflows/ \# 10 files
>
> full-implementation.md
>
> phase-implementation.md
>
> feature-addition.md
>
> enhancement.md
>
> bug-fix.md
>
> troubleshooting.md
>
> documentation-only.md
>
> model-design-only.md
>
> customer-onboarding.md
>
> project-setup.md
>
> schemas/ \# 12 files
>
> customer-context.schema.yaml
>
> project-context.schema.yaml
>
> request-context.schema.yaml
>
> routing-manifest.schema.yaml
>
> execution-state.schema.yaml
>
> approval-record.schema.yaml
>
> assumptions-register.schema.yaml
>
> decision-log.schema.yaml
>
> release-manifest.schema.yaml
>
> quality-evidence.schema.yaml
>
> execution-journal.schema.yaml
>
> checkpoint.schema.yaml
>
> templates/ \# 32 files
>
> notebooks/ \# 7 files
>
> nb_bronze_ingest_full.py
>
> nb_bronze_ingest_incremental.py
>
> nb_silver_transform.py
>
> nb_silver_scd2.py
>
> nb_gold_fact_build.py
>
> nb_gold_dim_build.py
>
> nb_data_profiling.py
>
> pipelines/ \# 3 files
>
> pl_metadata_driven_ingest.json
>
> pl_master_orchestration.json
>
> pl_single_entity_refresh.json
>
> models/ \# 4 files
>
> starter_sales_star.yaml
>
> starter_finance_star.yaml
>
> dim_date.yaml
>
> scd_strategy_matrix.yaml
>
> dax/ \# 5 files
>
> time_intelligence.dax
>
> running_totals.dax
>
> period_over_period.dax
>
> kpi_measures.dax
>
> calculation_group_time.dax
>
> docs/ \# 7 files
>
> sdd_template.md
>
> data_dictionary_template.md
>
> runbook_template.md
>
> adr_template.md
>
> handoff_template.md
>
> request_summary_template.md
>
> change_log_template.md
>
> validation/ \# 6 files
>
> gate_g0_request.md
>
> gate_g1_design.md
>
> gate_g2_code.md
>
> gate_g3_data.md
>
> gate_g4_docs.md
>
> gate_g5_delivery.md
>
> customers/ \# 1 file
>
> .gitkeep

File count reconciliation: 3 (root) + 9 (skills) + 12 (policies) + 10 (workflows) + 12 (schemas) + 32 (templates) + 1 (customers) = 79 files.

24\. Schema Inventory

  ---------------------- ----------------------------------------------------------------------------------------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Schema**             **Purpose**                                                                                           **Required Key Fields**

  customer-context       Customer-level configuration and metadata                                                             customer_id, display_name, fabric_tenant_id, workspaces\[\], credential_refs\[\], naming_overrides, source_catalog\[\], created_at

  project-context        Project-level state and references                                                                    project_id, customer_id, project_name, project_type, architecture_decisions\[\], dimensional_model_version, semantic_model_version, environment_inventory, documentation_index\[\]

  request-context        Request-level state and artifact tracking. Status field enumerates exactly the 12 canonical states.   request_id, project_id, title, description, workload_type, complexity_tier, entry_point, risk_level, status (canonical 12-state enum), routing_manifest, assumptions\[\], approval_records\[\], input_artifacts\[\], output_artifacts\[\], checkpoints\[\]

  routing-manifest       Execution plan produced by Request Analyst                                                            manifest_id, request_id, workload_type, complexity_tier, entry_point, risk_classification, capability_sequence\[\], expected_outputs\[\], approval_requirements\[\], assumptions\[\]

  execution-state        Valid states, transitions, and rules for request lifecycle                                            states\[\] (12 canonical states), transitions\[\] (from, to, condition, actor), terminal_states\[closed, cancelled\], rework_limit (3), escalation_threshold

  approval-record        Approval or denial event                                                                              approval_id, request_id, gate_id, timestamp, decision (approved/denied/approved_with_conditions), approver, evidence_reviewed\[\], conditions, denial_reason

  assumptions-register   Recorded assumptions made during delivery                                                             assumption_id, request_id, timestamp, category (modeling/data/scope/technical), description, blocking (true/false), resolution, linked_adr

  decision-log           Architecture Decision Records                                                                         decision_id, request_id, project_id, title, status (proposed/accepted/superseded), context, decision, consequences, timestamp

  release-manifest       Delivery package with per-class rollback plan                                                         release_id, request_id, customer_id, project_id, timestamp, artifacts\[\] (name/type/path/checksum/version/rollback_class), target_environment, deployment_method, approval_records\[\], rollback_plan (per-class), quality_evidence\[\]

  quality-evidence       Quality gate result                                                                                   evidence_id, gate_id, request_id, timestamp, result (pass/fail/pass_with_conditions), checks_performed\[\] (check/result), evidence_artifacts\[\], conditions

  execution-journal      Structured event log entries                                                                          event_id, event_type (status_change/capability_start/capability_end/gate_start/gate_result/approval_request/approval_decision/assumption_recorded/checkpoint_created/error/escalation/permission_elevation), request_id, timestamp, actor, payload

  checkpoint             Resumable state snapshot                                                                              checkpoint_id, request_id, step_id, capability, status (uses canonical state), output_artifacts\[\], timestamp, context_hash, next_step
  ---------------------- ----------------------------------------------------------------------------------------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

25\. Definition of Done Matrix

R = Required, C = Conditional (if scope affected), N = Not required. A request cannot transition to ready_for_delivery unless all R and applicable C items are satisfied.

  -------------------------------- --------------- ---------------- ------------- ------------- ------------- ------------------ -------------- ------------------
  **Artifact**                     **Full Impl**   **Phase Impl**   **Feature**   **Enhance**   **Bug Fix**   **Troubleshoot**   **Doc Only**   **Model Design**

  Routing manifest                 R               R                R             R             R             R                  R              R

  Change log entry                 R               R                R             R             R             R                  R              R

  Request summary                  R               R                R             R             R             R                  R              R

  Execution journal                R               R                R             R             R             R                  R              R

  Assumptions register             R               R                R             C             C             C                  C              R

  Quality evidence (all gates)     R               R                R             R             R             C                  C              R

  Solution Design Document         R               R                C             N             N             N                  C              R

  Dimensional model spec + ER      R               C                C             N             N             N                  N              R

  Semantic model spec              R               C                C             N             N             N                  N              C

  Data dictionary update           R               R                R             C             N             N                  C              R

  Architecture diagram             R               C                C             C             N             N                  C              N

  Lineage / flow diagram           R               R                C             N             N             N                  C              N

  ER diagram (new/updated)         R               C                C             N             N             N                  C              R

  Runbook                          R               R                C             C             N             N                  C              N

  Handoff document                 R               C                N             N             N             N                  N              C

  Release manifest (w/ rollback)   R               R                R             R             R             N                  N              N

  ADRs (if decisions made)         R               C                C             C             N             N                  N              R

  Code committed                   R               R                R             R             R             N                  N              N

  Pipeline definitions committed   R               C                C             C             C             N                  N              N

  All QA gates passed              R               R                R             R             R             C                  C              R

  Operator delivery approval       R               R                R             C             C             N                  C              R
  -------------------------------- --------------- ---------------- ------------- ------------- ------------- ------------------ -------------- ------------------

26\. Final Implementation Decisions

Architectural decisions established during the v3.0-to-v3.1 hardening pass (preserved in v3.2.1):

  -------- ------------------------------------------------------------------------------ -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **\#**   **Decision**                                                                   **Rationale**

  1        Single canonical twelve-state lifecycle with no alternate vocabularies         Two competing state models cause integration errors, journal inconsistencies, and schema validation failures. One model eliminates the entire class of bugs.

  2        Normalized approval policy: Dev=auto, Test=notify+risk triggers, Prod=always   v3.0 had three conflicting approval statements. The normalized policy is safe (prod always approved), efficient (dev auto-progresses), and consistent (test scales with risk).

  3        Three-tier template content rule: prohibited / allowed / required              A blanket no-placeholders rule conflicts with the nature of templates. The three-tier rule distinguishes between disallowed stubs and legitimate instructional boilerplate.

  4        Three-tier permission model with elevation by exception                        An absolute admin prohibition blocks legitimate onboarding and recovery. The tiered model preserves least privilege as default while allowing scoped, approved, audited elevation.

  5        Five rollback classes with per-class rules                                     A single rollback policy conflates code revert (low risk, direct) with data correction (high risk, new request required). Granular classes give each the appropriate control level.

  6        Four-tier observability aggregation derived from execution journal             Per-request journals alone provide no project or service visibility. The aggregation model creates operational dashboards without additional instrumentation.

  7        Aging-based anti-starvation with 2x SLO promotion and 3x hard ceiling          Priority queues without aging allow indefinite deferral of complex work. The aging rule is simple, deterministic, and caps maximum wait time.

  8        Nested CLAUDE.md files reframed as optional, exceptional, selective            Permissive framing invited proliferation, duplication, and precedence confusion. The hardened policy treats them as exceptions with strict size and scope constraints.

  9        Reconciled file count to exactly 79 with per-directory annotation              Approximate counts invite verification failures during build. Exact counts with per-directory subtotals make build validation deterministic.
  -------- ------------------------------------------------------------------------------ -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

Normalization decisions applied during the v3.2.1 micro-patch:

  -------- -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- -------------------------
  **\#**   **Normalization**                                                                                                                                                                                                                                                                            **Sections Affected**

  10       Gate approval columns (G2, G4, G5) and automation-phase rows (Phase 3, Phase 4) reworded to match Section 9.1 precisely: Tier 2 requires manifest approval; Tier 3 requires manifest + design + delivery approval; Test approval is risk-triggered only; Prod approval is always required.   10.3, 14.1, 22.4

  11       Execution-journal event_type enum canonicalized to exactly 12 events everywhere: status_change, capability_start, capability_end, gate_start, gate_result, approval_request, approval_decision, assumption_recorded, checkpoint_created, error, escalation, permission_elevation.            15.1, 24, 22.4

  12       Release-manifest artifact tuple canonicalized to exactly 6 fields everywhere: name, type, path, checksum, version, rollback_class.                                                                                                                                                           16.1, 24, 22.4

  13       All request-scoped paths fully qualified to /customers/{customer-id}/projects/{project-id}/requests/{request-id}/\... notation.                                                                                                                                                              21.7
  -------- -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- -------------------------

End of Blueprint v3.2.1 --- Final Consolidated Edition
