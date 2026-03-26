# Regression and Benchmark Harness Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** All regression testing, benchmark capture, and output comparison procedures for notebooks, pipelines, semantic models, and data quality checks across customer engagements.

---

## 1. Purpose

This policy defines the baseline capture methodology, expected output specifications, regression runner execution, comparison classifications, and report format for regression testing. It ensures that changes to artefacts, patterns, or platform capabilities do not introduce unintended side effects or quality degradation.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Baseline | A captured snapshot of expected artefact outputs under known-good conditions |
| Expected Output | The documented, approved result that a correctly functioning artefact should produce for a given input |
| Regression | An unintended change in artefact behaviour or output compared to the established baseline |
| Regression Runner | The automated process that executes artefacts against test inputs and compares outputs to baselines |
| Benchmark | A performance and resource consumption measurement captured alongside functional output |
| Comparison | The evaluation of current output against baseline output, producing a classification |

---

## 3. Baseline Capture

### 3.1 When Baselines Are Captured

| Event | Baseline Type | Scope |
|---|---|---|
| Initial artefact delivery to test | Full baseline | All outputs of the artefact |
| Promotion to production | Production baseline | Production-scale outputs |
| After approved change (enhancement or bug fix) | Updated baseline | Changed outputs only; unchanged outputs retain prior baseline |
| Knowledge refresh promotion | Pattern baseline | Outputs of artefacts using the refreshed pattern |
| Quarterly review | Trend baseline | Full scope for trend analysis |

### 3.2 Baseline Contents

Each baseline captures the following components:

| Component | Description |
|---|---|
| Input dataset | Identifier and hash of the input data used |
| Input parameters | All configuration parameters and environment variables |
| Output schema | Column names, data types, nullable flags, and ordering |
| Output row count | Exact number of rows produced |
| Output sample | First 100 rows and last 100 rows of output (or full output if fewer than 200 rows) |
| Output hash | Deterministic hash of the complete output dataset (MD5 or SHA256) |
| Column statistics | Min, max, mean, null count, distinct count for each numeric and string column |
| Key distributions | Value distribution for key columns (top N values, cardinality) |
| Execution duration | Wall-clock time from start to completion |
| Resource consumption | CU consumption, peak memory, shuffle bytes per `/policies/capacity-finops-performance.md` |
| Artefact version | Version identifier of the artefact that produced the output |
| Capture timestamp | Date and time of baseline capture |
| Capture environment | Environment stage (dev, test, prod) and configuration snapshot |

### 3.3 Baseline Storage

Baselines are stored in the customer's context directory:

```
customers/{customer}/baselines/
  ├── {artefact_name}/
  │   ├── baseline_{version}_{date}.yaml    (metadata)
  │   ├── baseline_{version}_{date}.parquet (output sample)
  │   └── ...
  └── ...
```

### 3.4 Baseline Versioning

- Each baseline is immutable once captured; updates create new baseline versions.
- The active baseline is the most recently approved version.
- Previous baselines are retained for trend analysis and audit purposes.
- Baselines are never modified — only superseded by new captures.

---

## 4. Expected Outputs

### 4.1 Expected Output Specification

For each artefact under regression testing, the expected output is defined as:

| Element | Specification |
|---|---|
| Schema contract | Column definitions per the active data contract in `/policies/data-contracts-and-drift.md` |
| Row count range | Minimum and maximum acceptable row count (absolute or percentage of input) |
| Column value ranges | Acceptable min/max for numeric columns; acceptable patterns for string columns |
| Null thresholds | Maximum percentage of null values per column |
| Uniqueness constraints | Columns that must contain unique values |
| Referential integrity | Foreign key relationships that must resolve |
| Aggregate invariants | Sum, count, or average values that must remain within tolerance |
| Business rule assertions | Specific business conditions that must hold in the output |

### 4.2 Expected Output Sources

Expected outputs are derived from:

1. **Data contracts** — Schema and quality thresholds from active contracts.
2. **Business rule workbooks** — Test scenarios with defined expected outputs per `/policies/workbook-standards.md`.
3. **Previous approved baselines** — Outputs from the last known-good execution.
4. **Manual specification** — Expert-defined assertions for complex business logic.

---

## 5. Regression Runner

### 5.1 Execution Process

The regression runner executes the following sequence:

1. **Prepare environment** — Ensure test environment is in a known state; load test input data.
2. **Load baseline** — Retrieve the active baseline for the artefact being tested.
3. **Execute artefact** — Run the notebook, pipeline, or query against the test input data.
4. **Capture output** — Record the complete output including schema, data, and execution metrics.
5. **Compare** — Evaluate current output against baseline using the comparison rules in Section 6.
6. **Classify** — Assign a comparison classification to each deviation found.
7. **Generate report** — Produce a structured regression report per Section 7.
8. **Determine verdict** — Pass if no deviations exceed acceptable thresholds; fail otherwise.

### 5.2 Runner Parameters

| Parameter | Description | Required |
|---|---|---|
| baseline_id | The baseline to compare against | Yes |
| target_lakehouse | The lakehouse containing current outputs | Yes |
| tolerance_config | Tolerance thresholds for non-exact comparisons | No (defaults apply) |
| include_performance | Whether to include performance comparison | No (default: true) |
| output_report_path | Where to write the regression report | Yes |

### 5.3 Default Tolerances

| Metric | Default Tolerance | Override Allowed |
|---|---|---|
| Row count | Plus or minus 1% | Yes, per entity |
| Checksum | Exact match (0% tolerance) | No |
| Key distribution cardinality | Plus or minus 5% | Yes, per column |
| Numeric column statistics | Plus or minus 2% relative difference | Yes, per column |
| Query performance | 150% of baseline | Yes, per query |
| Pipeline performance | 200% of baseline | Yes, per pipeline |
| CU consumption | 125% of baseline per `/policies/capacity-finops-performance.md` | Yes, per artefact |

### 5.4 Execution Triggers

| Trigger | Scope | Mandatory |
|---|---|---|
| Pre-promotion (dev to test) | All artefacts in the promotion manifest | Yes |
| Pre-promotion (test to prod) | All artefacts in the promotion manifest | Yes |
| Knowledge refresh validation | All artefacts using the refreshed knowledge asset | Yes |
| Post-incident fix verification | Affected artefacts | Yes |
| Scheduled quarterly review | All active artefacts | Yes |
| On-demand | Specified artefacts | No |

### 5.5 Test Data Management

- Test input data is versioned and stored alongside baselines.
- Test data must be representative of production data characteristics (distribution, volume, edge cases) without containing actual production data for confidential or restricted classifications per `/policies/compliance-governance-controls.md`.
- Test data sets are refreshed when source system changes affect data characteristics.
- Synthetic data generation follows documented rules to ensure consistency across test runs.

---

## 6. Comparison Classifications

Each deviation between current output and baseline is classified into one of five categories:

### 6.1 Match

**Definition:** Current output matches baseline exactly — schema, row count, data values, and hash all match within defined tolerances.

**Action:** No action required. Test passes. Result logged.

### 6.2 Equivalent

**Definition:** Current output differs from baseline in non-material ways — row ordering changed but content identical, floating-point values differ within acceptable precision, timestamps differ by expected environment offset.

**Criteria:**
- Row content matches after sorting by primary key.
- Numeric differences are within defined precision tolerance (default: 0.0001% relative difference).
- Timestamp differences match expected environment offset.
- Output hash differs but content-based comparison confirms equivalence.

**Action:** Test passes. Deviation logged for awareness. No baseline update required.

### 6.3 Acceptable Deviation

**Definition:** Current output differs from baseline in ways that are expected and documented — new rows due to data growth, changed values due to approved business rule update, additional columns from an approved schema change.

**Criteria:**
- Row count is within the expected range defined in the expected output specification.
- Changed values are attributable to a documented, approved change (referenced by change ID).
- Column statistics remain within defined tolerances.
- All business rule assertions still pass.

**Action:** Test passes with noted deviations. Baseline update is scheduled. Deviations are documented in the regression report with the associated change reference.

### 6.4 Unexpected Deviation (Regression)

**Definition:** Current output differs from baseline in ways that are not expected or documented — missing rows, unexpected value changes, schema changes without an approved contract update.

**Criteria:**
- Row count is outside the expected range.
- Column values differ without a documented change reference.
- Schema changes are detected that are not covered by an approved data contract update.
- Business rule assertions fail.
- Column statistics exceed defined tolerances.

**Action:** Test fails. The artefact is blocked from promotion. The work item transitions to `qa_failed` state. Investigation is required to determine root cause. Resolution follows the procedures in `/policies/data-contracts-and-drift.md` for drift or `/policies/incident-sre-mode.md` if the deviation indicates a defect.

### 6.5 Critical Deviation

**Definition:** Current output indicates data loss, corruption, or security violation — zero rows returned, null primary keys, cross-customer data leakage, restricted data exposure.

**Criteria:**
- Output is empty or near-empty (less than 10% of expected row count without documented reason).
- Primary key columns contain null values.
- Data from another customer's namespace is detected.
- Restricted or confidential data appears in an inappropriate context.

**Action:** Test fails immediately. An incident is raised per `/policies/incident-sre-mode.md` at SEV-1 or SEV-2. All processing for the affected artefact is halted. The work item transitions to `blocked` state.

### 6.6 Improvement

**Definition:** Current output is outside tolerance but better than baseline — fewer nulls, faster execution, lower CU consumption.

**Action:** Test passes. Result logged. Baseline update recommended if the improvement is intentional and approved.

---

## 7. Report Format

### 7.1 Report Structure

Each regression report contains:

| Section | Contents |
|---|---|
| Header | Report ID, artefact name, artefact version, baseline version, execution timestamp, environment |
| Summary | Overall verdict (pass/fail), total comparisons, classification breakdown (match/equivalent/acceptable/regression/critical/improvement) |
| Schema Comparison | Column-by-column comparison of current vs. baseline schema |
| Row Count Comparison | Current row count vs. baseline, percentage difference, within/outside tolerance |
| Value Comparison | Statistical comparison of column values — deviations flagged with classification |
| Business Rule Results | Pass/fail for each business rule assertion |
| Performance Comparison | Execution duration and CU consumption vs. baseline with deviation percentage |
| Deviation Detail | For each deviation: classification, affected columns/rows, expected vs. actual, root cause (if known) |
| Recommendation | Suggested action: proceed, investigate, block, update baseline |

### 7.2 Report Storage

Reports are stored at:

```
customers/{customer}/regression-reports/
  ├── {artefact_name}/
  │   ├── regression_{date}_{run_id}.yaml
  │   └── ...
  └── ...
```

### 7.3 Report Retention

- Active engagements: all reports retained.
- Completed engagements: reports retained for 12 months after `closed` state.
- Reports associated with incidents: retained per incident record retention policy.

---

## 8. Quality Gate Integration

Regression testing is a component of quality gate G3 per `/policies/quality-gates.md`:

| Gate Point | Regression Requirement |
|---|---|
| G3 pre-promotion to test | All artefacts in the manifest pass regression with no unexpected or critical deviations |
| G3 pre-promotion to prod | All artefacts pass regression; acceptable deviations must reference approved changes |
| G3 post-incident | Affected artefacts pass regression confirming fix effectiveness |

| Request Type | Regression Requirement |
|---|---|
| New feature (initial delivery) | Baseline capture required; no regression comparison (no prior baseline exists) |
| Enhancement | Regression comparison against the most recent baseline; all results must be Match, Equivalent, or Acceptable Deviation |
| Bug fix | Regression comparison against the pre-bug baseline; the fixed behaviour must be classified as Improvement; all other results must be Match or Equivalent |
| Change request | Regression comparison against the most recent baseline; regressions in unchanged areas block progression |

A G3 failure due to regression blocks promotion and triggers the work item transition to `qa_failed` state.

---

## 9. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/quality-gates.md` | Reference | Regression testing is part of G3 gate |
| `/policies/data-contracts-and-drift.md` | Reference | Schema comparison uses active data contracts |
| `/policies/workbook-standards.md` | Reference | Business rule test scenarios from workbooks |
| `/policies/incident-sre-mode.md` | Reference | Critical deviations raise incidents |
| `/policies/knowledge-refresh.md` | Reference | Knowledge refresh triggers regression validation |
| `/policies/cicd-promotion-rehydration.md` | Reference | Regression must pass before promotion |
| `/policies/capacity-finops-performance.md` | Reference | Performance benchmarks compared alongside functional output |
| `/policies/compliance-governance-controls.md` | Reference | Test data classification and handling |
| `/policies/control-plane.md` | Reference | State transitions on regression failure |
| `/policies/customer-portability-exit.md` | Reference | Baselines included in exit packages |

---

## 10. Relationship to Core Blueprint

This policy extends the **Quality Gates G3** principle of the core blueprint. The core blueprint establishes that data validation — including row counts, nulls, schema drift, and business rules — must pass before delivery. This policy provides the structured regression testing framework that makes G3 validation repeatable, auditable, and comprehensive.

The baseline-comparison approach ensures that quality is measured against a known-good reference point, not just against absolute thresholds. This catches subtle regressions that absolute checks might miss, such as gradual drift in data distributions or performance characteristics.

---

## 11. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
