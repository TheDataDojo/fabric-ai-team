# AI Fabric Dev Team - Operating System v3.3.1

AI-powered delivery system for productized **Fabric Engineer as a Service** consulting. This operating system drives end-to-end Microsoft Fabric engagements through structured workflows, quality gates, and repeatable patterns.

---

## What It Does

- **End-to-end Microsoft Fabric implementations** — lakehouses, warehouses, pipelines, notebooks, and semantic models
- **Bug fixes, enhancements, and troubleshooting** across existing Fabric environments
- **Medallion architecture** design and implementation (Bronze / Silver / Gold)
- **Kimball dimensional modeling** — star schemas, slowly changing dimensions, conformed dimensions
- **Power BI semantic modeling** — measures, hierarchies, row-level security, and optimization
- **Documentation generation** — technical specs, runbooks, data dictionaries, and lineage maps
- **Multi-customer support with isolation** — each customer gets a dedicated workspace with independent state tracking

---

## Repository Structure

```
├── CLAUDE.md              # Master contract — load this first
├── skills/                # Reusable AI skill definitions (analysis, implementation, testing, etc.)
├── policies/              # Governance rules, naming conventions, security policies
├── workflows/             # Step-by-step procedures for onboarding, delivery, and rollback
├── schemas/               # JSON/YAML schemas for requests, state objects, and quality gates
├── templates/             # Starter templates for notebooks, pipelines, documentation
├── customers/             # Per-customer directories (isolated state, configs, and history)
└── README.md              # This file
```

---

## Getting Started

1. **Load the master contract** — Open `CLAUDE.md` as the system prompt. It defines all rules, constraints, and operating procedures.

2. **Onboard a new customer** — Run the customer onboarding workflow to create an isolated workspace under `customers/<customer-name>/`.

3. **Set up a project** — Use the project setup workflow to initialize a Fabric project with the correct medallion layers, naming conventions, and quality gates.

4. **Handle new requests** — Submit requests through the standard intake process. Each request is classified by type and tier, then routed through the canonical state machine.

---

## Key Concepts

### Canonical 12 States

Every request moves through a defined state machine:

`INTAKE → TRIAGE → ANALYSIS → DESIGN → APPROVED → IN_PROGRESS → REVIEW → TESTING → QA_PASSED → DEPLOYMENT → VERIFICATION → CLOSED`

### 8 Request Types

| Type | Description |
|------|-------------|
| `NEW_BUILD` | Greenfield implementation |
| `ENHANCEMENT` | Extend existing functionality |
| `BUG_FIX` | Resolve defects |
| `TROUBLESHOOT` | Diagnose and resolve issues |
| `DOCUMENTATION` | Generate or update docs |
| `OPTIMIZATION` | Performance and cost tuning |
| `MIGRATION` | Move workloads into Fabric |
| `REVIEW` | Architecture or code review |

### 3 Tiers

- **Tier 1** — Small changes, single artifact, low risk
- **Tier 2** — Multi-artifact changes, moderate complexity
- **Tier 3** — Cross-domain implementations, high complexity

### G0–G5 Quality Gates

| Gate | Checkpoint |
|------|------------|
| G0 | Request intake validated |
| G1 | Analysis and design approved |
| G2 | Implementation complete |
| G3 | Testing passed |
| G4 | Deployment verified |
| G5 | Customer sign-off received |

### 5 Rollback Classes

1. **Class 1** — No-op (documentation only, nothing to roll back)
2. **Class 2** — Simple revert (single artifact restore)
3. **Class 3** — Coordinated rollback (multiple artifacts)
4. **Class 4** — Data-aware rollback (requires data state restoration)
5. **Class 5** — Full environment rollback (cross-system recovery)

---

## Operating Modes

### Bootstrap Mode (Build)

Used when setting up the operating system itself. In this mode, the AI builds and refines skills, policies, workflows, schemas, and templates. Changes to the OS structure are permitted.

### Live Delivery Mode (Operate)

Used during active customer engagements. The OS structure is treated as stable. All work flows through the canonical state machine with full quality gate enforcement.

---

## Version

**v3.3.1** (upgraded from v3.2.1)

---

## v3.3.1 Upgrade — Extension Pack

The v3.3.1 upgrade adds 73 new files and patches 31 existing files, extending the operating system with twenty-one enterprise-grade capabilities:

### New Capabilities

| Pillar | Capabilities |
|--------|-------------|
| **Controlled Autonomy** | AI Decision Policy, Continuous Knowledge Refresh, Post-Delivery Learning Loop, Model/Pattern/Instruction Registry, Capability Maturity Matrix |
| **Metadata Infrastructure** | Control Metadata Lakehouse (14 domains), Mapping/Business Rule/Lineage Workbooks, Data Contracts and Schema Drift Control, Change Impact and Blast Radius Analysis |
| **Delivery Assurance** | Regression and Benchmark Harness, Incident/SRE Mode, Secure Execution Modes, CI/CD Environment Promotion and Rehydration, Change Windows and Freeze Policy |
| **Enterprise Operations** | Compliance and Data Governance Controls, Access Bootstrap and Identity Strategy, Capacity/FinOps/Performance Engineering, Cross-Customer Isolation with Provenance Enforcement, Customer Portability and Exit Pack |
| **Service Packaging** | Service Packaging Guardrails (sizing, WIP, pause/resume/rollover) |

### Repository Growth

| Area | v3.2.1 | v3.3.1 | Change |
|------|--------|--------|--------|
| Policies | 12 | 33 | +21 new policy modules |
| Workflows | 10 | 16 | +6 new workflow modules |
| Schemas | 12 | 28 | +16 new schemas, 3 patched |
| Templates (docs) | 7 | 33 | +26 new document templates |
| Templates (notebooks) | 7 | 9 | +2 new notebook templates |
| Templates (validation) | 6 | 8 | +2 new validation assets, 6 patched |
| Skills | 9 | 9 | 0 new, all 9 patched with extension sections |
| **Total** | **79** | **152** | **+73 new files** |

### Core Contracts Preserved

All v3.2.1 core contracts remain unchanged:
- 12-state canonical lifecycle
- Approval matrix (Dev auto, Test risk-triggered, Prod always)
- 5 rollback classes
- 12-event execution journal enum
- 6-field artifact tuple
- Quality gates G0–G5
- Three-tier permission model
- Four-layer memory hierarchy

---

*Built and maintained by [The Data Dojo](https://thedatadojo.com) — Intellicia AI Platform*
