# Pattern Library and Retrieval Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All pattern retrieval, candidate identification, and template selection activities during artefact construction across customer engagements.

---

## 1. Purpose

This policy defines the six pattern categories, the retrieval logic for identifying applicable patterns, and the candidate flagging process for proposing new patterns. It ensures that every artefact built by the AI Fabric Dev Team leverages existing proven patterns where applicable, and that novel solutions are captured for potential reuse.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Pattern | A reusable, tested implementation approach for a common data engineering task |
| Pattern Category | One of six functional groupings that organise patterns by purpose |
| Retrieval | The process of searching the pattern registry and template library for patterns matching a given requirement |
| Candidate | A novel implementation approach identified during delivery that may be suitable for promotion to the pattern registry |
| Template | A concrete implementation of a pattern, ready for instantiation with customer-specific parameters |
| Match Score | A numeric assessment of how well a pattern fits a given requirement |

---

## 3. Six Pattern Categories

### 3.1 Ingestion Patterns

**Purpose:** Patterns for extracting data from source systems and landing it in the bronze layer.

**Scope:** Source connectivity, extraction modes, landing formats, error handling during extraction.

| Pattern | Description | When to Use |
|---|---|---|
| Full extract | Complete table extraction on each run | Small tables, no change tracking available, reference data |
| Incremental watermark | Extract rows modified since last high-water mark timestamp | Large transactional tables with reliable last-modified column |
| Incremental CDC | Extract changes using Change Data Capture or Change Tracking | Sources with native CDC support (SQL Server CT, Debezium) |
| API pagination | Paginated REST API extraction with rate limiting and retry | REST API data sources with pagination support |
| File landing | Process files dropped in a landing zone | File-based integrations (CSV, Parquet, Excel, JSON) |
| Streaming | Near-real-time ingestion from event streams | Event Hub, Kafka, or similar streaming sources |

**Template location:** `templates/notebooks/bronze/`

### 3.2 Transformation Patterns

**Purpose:** Patterns for processing data from bronze through silver to gold layers.

**Scope:** Cleansing, conforming, enrichment, aggregation, historisation.

| Pattern | Description | When to Use |
|---|---|---|
| Cleanse and conform | Standardise data types, trim strings, apply naming conventions | All bronze-to-silver processing |
| SCD Type 1 | Overwrite dimension attributes with current values | Dimensions where history is not required |
| SCD Type 2 | Track historical changes with effective dating | Dimensions requiring full change history |
| Deduplication | Remove duplicate records using defined business keys and ranking | Sources with potential duplicate deliveries |
| Pivot/unpivot | Reshape data between wide and narrow formats | Cross-tab source data or denormalised sources |
| Aggregation | Summarise detail data to a defined grain | Silver-to-gold processing for analytical tables |
| Merge/upsert | Insert new records, update existing using Delta merge | Incremental target table updates |
| Derived calculation | Compute new columns from existing data using business rules | Enrichment during silver or gold processing |

**Template location:** `templates/notebooks/silver/` and `templates/notebooks/gold/`

### 3.3 Orchestration Patterns

**Purpose:** Patterns for coordinating the execution of multiple artefacts in the correct order.

**Scope:** Pipeline design, dependency management, parallelisation, error handling.

| Pattern | Description | When to Use |
|---|---|---|
| Sequential chain | Activities execute one after another in fixed order | Simple linear dependencies |
| Parallel fan-out | Independent activities execute simultaneously | Multiple independent entities at the same layer |
| Dependency DAG | Activities execute based on declared dependencies | Complex multi-step processing with shared dependencies |
| Retry with backoff | Failed activities retry with increasing delay | Transient failure scenarios (API timeouts, throttling) |
| Checkpoint resume | Pipeline resumes from last successful checkpoint after failure | Long-running pipelines with multiple stages |
| Conditional branch | Pipeline path determined by runtime conditions | Different processing based on data characteristics |
| Master pipeline | Top-level orchestration coordinating dependent sub-pipelines | End-to-end data flow orchestration |

**Template location:** `templates/pipelines/`

### 3.4 Modeling Patterns

**Purpose:** Patterns for designing semantic layer structures.

**Scope:** Star schema design, relationship definition, hierarchy management, role-playing dimensions.

| Pattern | Description | When to Use |
|---|---|---|
| Standard star | Fact table surrounded by dimension tables with foreign keys | Standard analytical reporting |
| Snowflake | Normalised dimension tables with sub-dimensions | Complex hierarchical dimensions |
| Bridge table | Many-to-many relationship resolution via bridge | Multi-valued dimensions |
| Role-playing dimension | Single dimension used in multiple roles | Facts with multiple references to the same dimension |
| Junk dimension | Low-cardinality flags and indicators consolidated | Reducing dimension table proliferation |
| Degenerate dimension | Dimension attributes stored directly on the fact table | Transaction identifiers with no separate dimension |

**Template location:** `templates/models/`

### 3.5 DAX Patterns

**Purpose:** Patterns for writing DAX measures and calculations in semantic models.

**Scope:** Time intelligence, conditional aggregation, ranking, filtering, semi-additive measures.

| Pattern | Description | When to Use |
|---|---|---|
| Time intelligence | YTD, QTD, MTD, prior period, rolling calculations | Any temporal analysis |
| Conditional aggregation | CALCULATE with filters for segmented metrics | Filtered measures (revenue by category) |
| Ranking | RANKX for top-N analysis | Leaderboard or top/bottom analysis |
| Semi-additive | LASTNONBLANK, FIRSTNONBLANK for balance-type measures | Financial balances, inventory counts |
| Percentage of total | DIVIDE with ALL for contribution analysis | Market share, category contribution |
| Dynamic segmentation | SWITCH and SELECTEDVALUE for user-driven grouping | Interactive reports with dynamic grouping |
| Parent-child hierarchy | PATH functions for ragged hierarchy navigation | Organisational charts, account hierarchies |
| KPI measures | Target vs. actual with conditional formatting | Performance dashboards |
| Running totals | Cumulative aggregations with optional reset | Financial reporting, inventory tracking |
| Calculation groups | Reusable calculation modifiers | Time intelligence variations, currency conversion |

**Template location:** `templates/dax/`

### 3.6 Testing Patterns

**Purpose:** Patterns for validating data quality, artefact correctness, and regression detection.

**Scope:** Unit tests, integration tests, data quality checks, regression comparisons.

| Pattern | Description | When to Use |
|---|---|---|
| Row count validation | Compare actual row count against expected range | Every data load |
| Null check | Verify non-null constraints on required columns | Every entity with required columns |
| Uniqueness check | Verify primary key uniqueness | Every entity with a defined primary key |
| Referential integrity | Verify foreign key references resolve | Every relationship in the model |
| Distribution check | Compare column value distribution against baseline | Detecting subtle data drift |
| Business rule assertion | Validate specific business conditions in the data | After applying business rules |
| Freshness check | Verify data age against SLA | Every scheduled refresh |
| Regression comparison | Compare current output to baseline per `/policies/regression-benchmark-harness.md` | Enhancement and bug-fix validation |
| Profiling | Statistical analysis of data characteristics | Source data assessment, quality baseline |

**Template location:** `templates/validation/`

---

## 4. Retrieval Logic

### 4.1 Retrieval Trigger

Pattern retrieval is triggered when:
- A new artefact is being built (notebook, pipeline, semantic model).
- An existing artefact is being modified with new functionality.
- A design review (G1) identifies an opportunity for pattern reuse.
- The request analyst routes a request to a build workflow.

### 4.2 Retrieval Process

1. **Extract requirements** — From the work item, identify the functional requirements: data source type, processing mode, target layer, transformation type, model structure.
2. **Determine category** — Map requirements to one or more of the six pattern categories.
3. **Query registry** — Search the pattern registry per `/policies/model-pattern-registry.md` for active entries matching the category and requirements.
4. **Filter** — Include only entries with lifecycle state `Active`.
5. **Score matches** — Evaluate each candidate pattern against the requirements using the match scoring in Section 4.3.
6. **Rank results** — Order matches by score, prioritising patterns with higher usage counts and more recent successful instantiations.
7. **Present candidates** — Return the top matching patterns with their descriptions, prerequisites, and limitations.
8. **Select or escalate** — Select the best-fit pattern, or flag the requirement as a candidate for a new pattern (Section 5).

### 4.3 Match Scoring

| Factor | Weight | Description |
|---|---|---|
| Category match | 30% | Pattern category matches the requirement category |
| Input compatibility | 25% | Pattern's expected inputs match the available data characteristics |
| Output alignment | 20% | Pattern's outputs match the required target structure |
| Prerequisite satisfaction | 15% | All pattern prerequisites are met in the target environment |
| Usage track record | 10% | Higher usage count and success rate indicates proven reliability |

A match score above 70% indicates a strong candidate. Scores between 40-70% indicate a partial match that may require customisation. Scores below 40% indicate a poor fit.

### 4.4 No-Match Handling

When no pattern scores above 40%:
1. The requirement is flagged as a potential new pattern candidate.
2. The artefact is built using a custom approach.
3. The custom approach is documented with sufficient detail for future pattern extraction.
4. A candidate entry is created per Section 5.

---

## 5. Candidate Flagging

### 5.1 When to Flag

A novel implementation is flagged as a pattern candidate when:

| Criterion | Threshold |
|---|---|
| Reuse potential | The approach is likely applicable to at least 2 other customer scenarios |
| Generality | The approach can be parameterised to work across different domains |
| Quality | The implementation has passed quality gates G2 and G3 per `/policies/quality-gates.md` |
| Novelty | No existing pattern with a match score above 70% covers this requirement |

Every from-scratch solution that passes all quality gates (G0-G5) is automatically flagged as a pattern candidate.

### 5.2 Candidate Capture

When flagging a candidate:

| Field | Description |
|---|---|
| candidate_id | Temporary identifier following pattern `cand_{category}_{name}` |
| source_engagement | Customer engagement where the approach was developed |
| description | Description of the approach and its purpose |
| requirements_addressed | The functional requirements this approach satisfies |
| implementation_reference | Reference to the artefact(s) implementing this approach |
| generalisation_notes | Notes on how this approach could be generalised for reuse |
| customer_data_references | List of customer-specific elements that must be abstracted per `/policies/provenance-enforcement.md` |

### 5.3 Candidate Promotion

Candidates are promoted to the pattern registry through the following process:

1. The candidate is reviewed during the post-delivery learning cycle per `/policies/post-delivery-learning.md`.
2. Review criteria: generalisability (can it serve other customers?), quality (first-pass gate success?), novelty (unsolved problem?), complexity (simple enough to reuse?).
3. If confirmed as viable, the candidate enters the registry lifecycle at Draft state per `/policies/model-pattern-registry.md`.
4. Customer-specific elements are abstracted per `/policies/provenance-enforcement.md`.
5. The entry passes the evaluation framework before becoming Active.
6. Templates are created and stored in the appropriate template directory.

---

## 6. Quality Gate Integration

G2 (code review) checklist includes pattern compliance check:

| Check | Description | Failure Action |
|---|---|---|
| Pattern search performed | Evidence that the pattern registry was queried | G2 failure; must perform search |
| Pattern used or justified | If a matching pattern exists, it was used; if not used, justification is documented | G2 advisory warning; justification logged |
| From-scratch flagged | If no pattern was used, the solution is flagged for candidate review | Automatic; no manual action required |

---

## 7. Template Management

### 7.1 Template Structure

Each template corresponding to a registry pattern contains:

| Component | Description |
|---|---|
| Template file | The notebook, pipeline JSON, or model definition file |
| Parameter file | YAML file defining all configurable parameters with defaults |
| Documentation | Inline documentation within the template explaining each section |
| Test fixture | Sample input data and expected output for validation |

### 7.2 Template Instantiation

When instantiating a template for a customer engagement:

1. Copy the template to the customer's workspace.
2. Apply customer-specific parameters from the parameter file.
3. Validate naming compliance per `/policies/naming-standards.md`.
4. Run the template with test fixture data to confirm correct behaviour.
5. Record the instantiation per `/policies/model-pattern-registry.md` tracking requirements.

---

## 8. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/model-pattern-registry.md` | Reference | Registry queries during retrieval; candidate promotion |
| `/policies/provenance-enforcement.md` | Reference | Customer data abstraction during candidate capture |
| `/policies/post-delivery-learning.md` | Reference | Candidate review during learning cycles |
| `/policies/quality-gates.md` | Reference | G1 design review triggers retrieval; G2 pattern compliance check |
| `/policies/naming-standards.md` | Reference | Template instantiation naming compliance |
| `/skills/request-analyst.md` | Inbound | Request classification informs pattern category selection |
| `/skills/notebook-builder.md` | Outbound | Retrieved patterns guide notebook construction |
| `/skills/pipeline-builder.md` | Outbound | Retrieved patterns guide pipeline construction |
| `/skills/semantic-modeler.md` | Outbound | Retrieved patterns guide model construction |
| `/templates/` | Storage | Template files for all pattern categories |

---

## 9. Relationship to Core Blueprint

This policy extends the **Templates** principle of the core blueprint. The core blueprint establishes that templates exist for notebooks, pipelines, models, DAX, documentation, and validation. This policy provides the retrieval logic that connects incoming requirements to the most appropriate template, and the candidate flagging process that ensures the template library grows from delivery experience.

The six pattern categories map directly to the template directories defined in the core blueprint, providing a structured taxonomy for organising and finding reusable assets.

---

## 10. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
