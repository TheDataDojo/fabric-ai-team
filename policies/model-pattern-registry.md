# Model, Pattern, and Instruction Registry Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All reusable models, patterns, and instructions managed as shared assets across customer engagements.

---

## 1. Purpose

This policy defines the three registry types (model registry, pattern registry, instruction registry), their lifecycle management, evaluation framework, and deprecation procedures. It ensures that reusable assets are catalogued, versioned, evaluated, and governed as first-class managed artefacts.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Model | A reusable data model structure (star schema definition, dimensional model, entity framework) that can be instantiated for specific customer domains |
| Pattern | A reusable implementation approach (ingestion pattern, transformation pattern, orchestration pattern) with defined inputs, outputs, and behaviour |
| Instruction | A reusable procedural specification (DAX calculation pattern, naming convention, error handling approach) that guides artefact construction |
| Registry | A versioned catalogue of managed assets with metadata, lifecycle state, and usage tracking |
| Registry Entry | A single asset record in a registry with all associated metadata |
| Instantiation | The process of applying a registry asset to a specific customer engagement, adapting it to the customer's context |

---

## 3. Three Registry Types

### 3.1 Model Registry

**Purpose:** Catalogues reusable data model structures that can be instantiated across customer engagements.

**Entry structure:**

| Field | Description | Required |
|---|---|---|
| model_id | Unique identifier following pattern `mdl_{domain}_{name}` | Yes |
| version | Semantic version of the model definition | Yes |
| name | Human-readable name | Yes |
| domain | Business domain (sales, finance, hr, supply_chain, marketing, operations) | Yes |
| model_type | Star schema, snowflake, flat, SCD Type 1, SCD Type 2, bridge | Yes |
| description | Detailed description of the model's purpose and structure | Yes |
| entities | List of tables with columns, types, and relationships | Yes |
| relationships | Foreign key and logical relationships between entities | Yes |
| grain | The level of detail represented by the fact table | Yes |
| known_measures | Standard DAX measures applicable to this model | No |
| prerequisites | Required source data characteristics | Yes |
| limitations | Known constraints or scenarios where this model is not appropriate | Yes |
| usage_count | Number of customer engagements using this model | Auto |
| last_instantiated | Date of most recent customer instantiation | Auto |

**Storage:** `templates/models/{domain}/{model_id}/`

**Examples:**
- `mdl_sales_orders_star` — Standard sales order star schema with customer, product, date, and order fact
- `mdl_finance_gl_star` — General ledger star schema with account, cost centre, and journal fact
- `mdl_hr_headcount_scd2` — Employee headcount model with SCD Type 2 history tracking

### 3.2 Pattern Registry

**Purpose:** Catalogues reusable implementation approaches for common data engineering tasks.

**Entry structure:**

| Field | Description | Required |
|---|---|---|
| pattern_id | Unique identifier following pattern `pat_{category}_{name}` | Yes |
| version | Semantic version of the pattern | Yes |
| name | Human-readable name | Yes |
| category | Ingestion, transformation, orchestration, modeling, DAX, testing | Yes |
| description | Detailed description of the pattern's approach and behaviour | Yes |
| inputs | Expected input parameters and data characteristics | Yes |
| outputs | Produced output characteristics and guarantees | Yes |
| implementation | Reference to template files implementing this pattern | Yes |
| configuration | Configurable parameters with defaults and valid ranges | Yes |
| error_handling | How the pattern handles errors and edge cases | Yes |
| performance_profile | Expected resource consumption characteristics | Yes |
| prerequisites | Required platform features, capacity, or configuration | Yes |
| limitations | Known constraints or scenarios where this pattern is not appropriate | Yes |
| alternatives | Other patterns that address similar requirements with trade-off comparison | No |
| usage_count | Number of instantiations across customer engagements | Auto |
| last_instantiated | Date of most recent instantiation | Auto |
| success_rate | Percentage of uses that passed all quality gates | Auto |

**Storage:** `templates/{category}/{pattern_id}/`

**Examples:**
- `pat_ingestion_delta_incremental` — Incremental ingestion using Delta change tracking
- `pat_transformation_scd2_merge` — SCD Type 2 merge pattern for slowly changing dimensions
- `pat_orchestration_dependency_chain` — Pipeline orchestration with dependency-based activity sequencing

### 3.3 Instruction Registry

**Purpose:** Catalogues reusable procedural specifications that guide how artefacts are constructed and configured.

**Entry structure:**

| Field | Description | Required |
|---|---|---|
| instruction_id | Unique identifier following pattern `ins_{category}_{name}` | Yes |
| version | Semantic version of the instruction | Yes |
| name | Human-readable name | Yes |
| category | Naming, error_handling, logging, security, documentation, testing | Yes |
| description | Detailed description of the instruction's guidance | Yes |
| rules | Specific rules or constraints defined by this instruction | Yes |
| examples | Concrete examples demonstrating correct application | Yes |
| counter_examples | Examples demonstrating incorrect application | Yes |
| enforcement | How compliance with this instruction is verified (automated/manual/review) | Yes |
| exceptions | Documented exceptions where this instruction may be relaxed | No |
| usage_count | Number of artefacts governed by this instruction | Auto |

**Storage:** Referenced within policy and skill files; instruction definitions in `templates/docs/instructions/`

**Examples:**
- `ins_naming_lakehouse` — Lakehouse naming convention rules per `/policies/naming-standards.md`
- `ins_error_handling_notebook` — Standard error handling pattern for Fabric notebooks
- `ins_logging_structured` — Structured logging format for all notebook output

---

## 4. Lifecycle

### 4.1 Lifecycle States

Every registry entry passes through the following states:

| State | Description |
|---|---|
| Draft | Entry is being authored; not available for instantiation |
| Review | Entry is undergoing peer review and evaluation |
| Active | Entry is approved and available for instantiation |
| Deprecated | Entry is superseded; available for reference but not for new instantiations |
| Archived | Entry is removed from active catalogue; retained for audit and historical reference |

### 4.2 State Transitions

| From | To | Trigger | Approval |
|---|---|---|---|
| Draft | Review | Author submits for review | None |
| Review | Active | Evaluation passes (Section 5) | Senior engineer per `/policies/approval-matrix.md` |
| Review | Draft | Evaluation fails; returned for revision | Reviewer |
| Active | Deprecated | Successor entry is promoted to Active | Knowledge owner |
| Deprecated | Archived | Deprecation notice period (90 days) expires and no active instantiations remain | Knowledge owner |
| Active | Draft | Critical issue discovered; emergency pull-back | Senior engineer |

### 4.3 Versioning

Registry entries follow semantic versioning:

| Change Type | Version Impact |
|---|---|
| Documentation clarification, example addition | Patch (1.0.0 to 1.0.1) |
| New optional configuration parameter, performance improvement | Minor (1.0.0 to 1.1.0) |
| Breaking interface change, input/output contract change | Major (1.0.0 to 2.0.0) |

Major version changes create a new registry entry rather than updating the existing one. The old entry is deprecated with a reference to the new version.

---

## 5. Evaluation Framework

### 5.1 Evaluation Criteria

Every registry entry must pass evaluation before transitioning from Review to Active:

| Criterion | Assessment | Pass Threshold |
|---|---|---|
| Completeness | All required fields populated with substantive content | 100% of required fields |
| Clarity | Description, rules, and examples are unambiguous | Reviewer confirms no ambiguity |
| Correctness | Implementation produces expected outputs for defined inputs | All test scenarios pass |
| Generality | Asset is applicable to at least 2 distinct customer scenarios | Reviewer confirms applicability |
| Isolation | Asset contains no customer-specific data or configuration | Zero customer references per `/policies/provenance-enforcement.md` |
| Documentation | Sufficient documentation for a competent engineer to instantiate | Reviewer confirms sufficiency |
| Performance | Resource consumption is within acceptable bounds | Baseline captured per `/policies/capacity-finops-performance.md` |
| Quality | Implementation passes G2 quality gate checks | Lint, secrets check, error handling all pass per `/policies/quality-gates.md` |

### 5.2 Evaluation Process

1. The author submits the entry for review with all required fields completed.
2. A reviewer (different from the author) evaluates against each criterion.
3. The reviewer documents pass/fail for each criterion with justification.
4. If any criterion fails, the entry returns to Draft with specific feedback.
5. If all criteria pass, the reviewer recommends promotion to Active.
6. A senior engineer approves the promotion per `/policies/approval-matrix.md`.

### 5.3 Promotion Criteria (From Delivery)

A customer-specific solution is eligible for registry entry when:
- It has been used successfully in 3 or more deliveries.
- It passes all benchmark tests per `/policies/regression-benchmark-harness.md`.
- It has completed peer review.
- Customer-specific elements have been abstracted per `/policies/provenance-enforcement.md`.

### 5.4 Re-Evaluation

Active entries are re-evaluated when:
- The knowledge refresh process identifies potential staleness per `/policies/knowledge-refresh.md`.
- Usage count has not increased in 6 months (potential irrelevance).
- A post-delivery learning capture identifies an issue per `/policies/post-delivery-learning.md`.
- A platform change affects the entry's prerequisites or limitations.
- Success rate falls below 70%.
- Quarterly benchmarks against current platform versions fail.

### 5.5 Usage Tracking

| Metric | Tracking Method |
|---|---|
| Usage count | Incremented each time the entry is used in a delivery |
| Last used date | Updated on each use |
| Customer breadth | Number of distinct customers using the entry |
| Success rate | Percentage of uses that passed all quality gates |

---

## 6. Deprecation

### 6.1 Deprecation Triggers

| Trigger | Description |
|---|---|
| Successor available | A new version or alternative entry provides superior capability |
| Platform obsolescence | The platform feature the entry depends on is deprecated or removed |
| Quality concerns | Repeated issues identified across multiple instantiations; success rate below 70% |
| Irrelevance | No instantiations in the last 12 months and no foreseeable use |
| Benchmark failure | Entry fails benchmark testing against current platform versions |

### 6.2 Deprecation Process

1. The knowledge owner marks the entry as Deprecated with an effective date.
2. A successor reference is added (if applicable).
3. All active instantiations are identified and their owners notified.
4. A 90-day deprecation notice period begins.
5. During the notice period, the entry remains available but flagged in retrieval results.
6. New instantiations are discouraged; the successor is recommended instead.
7. After the notice period, if no active instantiations remain, the entry transitions to Archived.
8. If active instantiations remain, the notice period extends until they are migrated or the migration timeline is agreed.

### 6.3 Emergency Deprecation

If a critical issue (security vulnerability, data integrity risk) is discovered:
1. The entry is immediately pulled back to Draft state.
2. All active instantiations are notified with the issue details.
3. A remediation plan is developed per `/policies/incident-sre-mode.md`.
4. The entry is either fixed and re-evaluated or deprecated with immediate effect.

### 6.4 Fallback Rules

When a registered asset is needed but unavailable:

| Scenario | Action |
|---|---|
| Active entry exists | Use the active entry; no fallback needed |
| Entry is deprecated with replacement | Use the replacement entry |
| Entry is deprecated without replacement | Build from scratch with enhanced oversight; flag the solution as a pattern candidate |
| No entry exists | Build from scratch; flag the solution as a pattern candidate per `/policies/pattern-library-retrieval.md` |

Enhanced oversight for from-scratch builds includes: mandatory peer review at G2, operator review at G4, and automatic pattern candidate flagging.

---

## 7. Instantiation Tracking

When a registry entry is instantiated for a customer engagement:

| Data Point | Description |
|---|---|
| customer | Customer short code |
| artefact_name | Name of the artefact created from the registry entry |
| registry_entry_id | ID and version of the registry entry used |
| instantiation_date | Date of instantiation |
| customisations | List of customer-specific modifications made during instantiation |
| status | Active, modified, replaced |

Customisations must not alter the core behaviour of the registry entry. If customisations are extensive enough to constitute a new pattern, a new registry entry should be proposed. Customisations are reviewed during post-delivery learning for potential generalisation back to the registry.

---

## 8. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/knowledge-refresh.md` | Reference | Registry entries follow the knowledge refresh lifecycle for updates |
| `/policies/provenance-enforcement.md` | Reference | Customer isolation verified during entry creation and instantiation |
| `/policies/quality-gates.md` | Reference | G2 gate checks during evaluation |
| `/policies/capacity-finops-performance.md` | Reference | Performance baseline during evaluation |
| `/policies/regression-benchmark-harness.md` | Reference | Benchmark testing for evaluation and re-evaluation |
| `/policies/post-delivery-learning.md` | Inbound | Learning captures feed re-evaluation and new entry proposals |
| `/policies/pattern-library-retrieval.md` | Outbound | Retrieval logic queries the registry for matching entries |
| `/policies/customer-portability-exit.md` | Reference | Instantiated entries included in exit packages |
| `/policies/approval-matrix.md` | Reference | Approval for promotion and deprecation |
| `/templates/` | Storage | Registry entry implementations stored in templates directory |

---

## 9. Relationship to Core Blueprint

This policy extends the **Reusable Assets** principle of the core blueprint. The core blueprint establishes that templates, patterns, and shared assets are managed artefacts. This policy provides the three-registry structure, lifecycle management, evaluation framework, and deprecation procedures that ensure reusable assets are high-quality, well-governed, and continuously improved.

The separation into model, pattern, and instruction registries reflects the three distinct types of reuse in data engineering: structural reuse (models), behavioural reuse (patterns), and procedural reuse (instructions).

---

## 10. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
