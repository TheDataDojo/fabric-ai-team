# Knowledge Refresh Report

## Document Control

| Field        | Value                              |
|--------------|-------------------------------------|
| Version      | e.g., 1.0                          |
| Author       | Full name of the assessor           |
| Date         | Date of report generation (YYYY-MM-DD) |
| Status       | Draft / In Review / Approved        |

---

## Report Period

| Field        | Value                              |
|--------------|-------------------------------------|
| Period Start | Start date of the refresh cycle (YYYY-MM-DD) |
| Period End   | End date of the refresh cycle (YYYY-MM-DD) |
| Cadence      | The refresh cadence that triggered this cycle: **Urgent** (security advisory, breaking API change — within 24 hours), **Standard** (platform updates, best practice revisions — weekly), or **Strategic** (capability expansions, architecture pattern updates — monthly) |
| Trigger      | What initiated this refresh cycle, e.g., "Scheduled weekly review" or "Microsoft Fabric November 2026 release announcement" |

---

## Candidates Detected

List every knowledge update candidate identified during this cycle's scanning phase. Candidates are sourced from platform release notes, vendor advisories, internal incident learnings, and community best practices.

| Candidate ID | Source | Classification | Description |
|--------------|--------|----------------|-------------|
| KC-2026-047 | Microsoft Fabric release notes, March 2026 | Platform Update | New Lakehouse shortcut API supports cross-workspace references without data duplication |
| KC-2026-048 | Internal incident IR-2026-012 post-mortem | Defect Learning | SCD2 merge pattern fails silently when source key contains trailing whitespace |
| KC-2026-049 | Fabric Community Blog | Best Practice | Recommended partition strategy for tables exceeding 500M rows changed from date-based to hash-based |

---

## Assessments Completed

For each candidate, document the assessment of relevance, impact, and whether the update introduces breaking changes to existing patterns or instructions.

| Candidate ID | Relevance | Impact | Breaking Potential | Recommendation |
|--------------|-----------|--------|--------------------|----------------|
| KC-2026-047 | High — directly affects cross-workspace pipeline patterns | Medium — enables simpler architectures but existing patterns still function | Non-breaking — additive capability | Promote: update pipeline-builder skill with new shortcut pattern as an alternative option |
| KC-2026-048 | Critical — affects active SCD2 template used across 4 customers | High — silent data corruption risk | Non-breaking to fix — adding trim() to key columns | Promote immediately: patch `nb_silver_scd2.py` template and issue advisory to active engagements |
| KC-2026-049 | Low — no current customer has tables at this scale | Low — no immediate action needed | Non-breaking | Defer: log as future consideration; re-assess when a customer approaches 500M row threshold |

---

## Promotions Applied

List updates that were promoted into the shared system (skills, templates, policies, or patterns) during this cycle.

| Candidate ID | Asset Affected | Change Summary | Approved By |
|--------------|----------------|----------------|-------------|
| KC-2026-048 | `templates/notebooks/nb_silver_scd2.py` | Added `F.trim()` to all business key columns before merge comparison; added key-whitespace validation step | Senior Engineer — J. Smith, 2026-03-22 |
| KC-2026-047 | `skills/pipeline-builder.md` | Added Section 4.7 documenting Lakehouse shortcut pattern as alternative to data copy for cross-workspace references | Lead Engineer — A. Chen, 2026-03-23 |

---

## Deprecations

List any knowledge assets, patterns, or instructions that were deprecated during this cycle.

| Candidate ID | Deprecated Asset | Reason | Sunset Date |
|--------------|-----------------|--------|-------------|
| KC-2026-039 (prior cycle) | `templates/notebooks/nb_bronze_csv_ingest.py` | Replaced by unified `nb_bronze_ingest_full.py` which handles CSV via format parameter | 2026-06-01 — remove after all active engagements have migrated |

---

## Pending Items

List candidates that require further investigation, external input, or deferred assessment.

| Candidate ID | Reason for Pending Status | Next Action | Target Date |
|--------------|--------------------------|-------------|-------------|
| KC-2026-049 | No current customer at scale threshold; assessment is speculative | Re-assess during next strategic cycle or when a customer onboards with >200M row tables | 2026-04-25 |

---

## Metrics

Track the health and velocity of the knowledge refresh process across cycles.

| Metric | Value | Prior Period | Trend |
|--------|-------|-------------|-------|
| Candidates Detected | Total number of candidates identified this cycle, e.g., 3 | Prior cycle count, e.g., 5 | Increasing / Stable / Decreasing |
| Assessments Completed | Number of candidates fully assessed, e.g., 3 | Prior cycle count, e.g., 5 | — |
| Detection-to-Promotion Cycle Time (avg) | Average elapsed time from candidate detection to promotion into shared system, e.g., 2.3 days | Prior cycle average, e.g., 3.1 days | Improving |
| Acceptance Rate | Percentage of assessed candidates promoted, e.g., 67% (2 of 3) | Prior cycle rate, e.g., 60% | Stable |
| Urgent Promotions | Count of candidates promoted under urgent cadence, e.g., 1 | Prior cycle count, e.g., 0 | — |
| Deprecations Issued | Count of assets deprecated this cycle, e.g., 1 | Prior cycle count, e.g., 0 | — |
