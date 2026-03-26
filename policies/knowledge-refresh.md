# Knowledge Refresh Policy

**Version:** 1.0.0
**Effective:** 2026-03-25
**Owner:** Fabric AI Dev Team
**Scope:** Lifecycle management of all knowledge assets including patterns, templates, instructions, business rules, and reference data used across customer engagements.

---

## 1. Purpose

This policy defines the knowledge refresh lifecycle and governance. It ensures that all knowledge consumed by the system — platform capabilities, best practices, patterns, and documentation — remains current, validated, and safe for customer delivery. No unvalidated knowledge may enter any customer-facing artefact.

---

## 2. Definitions

| Term | Meaning |
|---|---|
| Knowledge Asset | Any reusable artefact that informs agent behaviour: templates, patterns, policies, schemas, business rules, reference mappings |
| Staleness Signal | An indicator that a knowledge asset may no longer be accurate or optimal |
| Refresh Cycle | A single pass through the six-phase lifecycle for one or more assets |
| Knowledge Owner | The team member or role accountable for a specific knowledge domain |
| Detection Record | Structured log entry capturing a staleness signal with source, summary, and timestamp |

---

## 3. Six-Phase Lifecycle

Every knowledge update follows six sequential phases. No phase may be skipped. Each phase must complete before the next begins.

### 3.1 Phase 1 — Detect

Staleness signals are captured from the following sources:

| Source | Monitoring Method | Frequency |
|---|---|---|
| Microsoft Fabric release notes | Official release blog and changelog review | Weekly |
| Official Microsoft documentation | Documentation delta comparison | Monthly |
| Quality gate failures | Automated G2/G3 failure pattern analysis | Continuous |
| Customer feedback | Customer reports outdated API usage or incorrect pattern | Continuous |
| Post-delivery reviews | Learning captures per `/policies/post-delivery-learning.md` | Per delivery |
| Dependency monitoring | Referenced library version end-of-life tracking | Monthly |
| Cross-engagement comparison | Inconsistency detection across customer deliveries | Quarterly |
| Regression harness results | Benchmark drift detection per `/policies/regression-benchmark-harness.md` | Per execution |

Detection is continuous. Any team member or automated process may raise a staleness signal by logging a detection record. Each detection record must include the source identifier, a summary of the observed change, the affected asset references, and a timestamp.

### 3.2 Phase 2 — Assess

Each detected signal is assessed against the following criteria:

| Criterion | Question | Scale |
|---|---|---|
| Accuracy | Is the current asset factually incorrect? | Critical / Minor / None |
| Relevance | Does the asset still apply to current platform capabilities? | High / Medium / Low / Not Applicable |
| Impact scope | How many customers or engagements does this asset affect? | System-wide / Cross-domain / Contained / Isolated |
| Breaking potential | Could this invalidate existing deliveries or patterns? | Critical / High / Medium / Low / None |
| Risk if unchanged | What happens if we do not refresh? | High / Medium / Low |
| Validation complexity | How much effort is required to validate? | Extensive / Complex / Standard / Trivial |

Items assessed as Not Applicable for relevance are archived without further processing. Items assessed as Critical for breaking potential are automatically assigned the Urgent cadence. Assessment produces a priority score that determines which cadence the refresh enters.

### 3.3 Phase 3 — Validate

The proposed update is validated through:

1. **Isolated testing** — The knowledge update is applied in an isolated dev environment with no customer data exposure. At least one representative customer scenario is tested.
2. **Regression comparison** — The regression harness per `/policies/regression-benchmark-harness.md` is executed. Existing outputs produced by the old asset are re-evaluated against the new version to confirm no unintended changes.
3. **Cross-customer impact check** — Confirm the update does not break customer-specific overrides or nested CLAUDE.md configurations.
4. **Schema compliance** — Updated asset passes all relevant schema validations in `/schemas/`.
5. **Peer review** — At least one operator reviews the validation results and confirms accuracy and completeness.

Validation failure routes the knowledge item back to the Assess phase for re-evaluation with documented failure reasons.

### 3.4 Phase 4 — Approve

Approval follows the standard approval matrix defined in `/policies/approval-matrix.md`:

| Cadence | Approval Requirement |
|---|---|
| Urgent | Senior engineer approval within 24 hours; retrospective review within 5 business days |
| Standard | Knowledge owner approval before next monthly cycle closes |
| Strategic | Team lead approval with documented rationale and full impact assessment |

The approval record must include: knowledge item identifier, validation report reference, impact assessment, and the specific assets being modified.

### 3.5 Phase 5 — Promote

Promotion moves the validated, approved asset into the active knowledge base:

1. Old version is archived with a timestamp and reason for replacement.
2. New version is committed with a version increment following semantic versioning.
3. All dependent assets are identified and tested for compatibility.
4. Changelog entry is created documenting the change, rationale, and affected scope.
5. Notification is sent to all active engagements that reference the changed asset.
6. The promoted asset enters active retrieval and is available for all subsequent deliveries.

### 3.6 Phase 6 — Deprecate

When an asset is superseded or no longer applicable:

1. Asset is marked as `deprecated` with an effective date and successor reference.
2. A deprecation notice period of one standard cadence cycle (30 days) is observed.
3. During the notice period, the deprecated asset remains available but is flagged in retrieval results.
4. Any engagement still referencing the deprecated asset receives a migration notice.
5. After the notice period, the deprecated asset is archived and excluded from active retrieval.
6. References in documentation and cross-references are updated to point to the successor.

Deprecation follows the lifecycle defined in `/policies/asset-management.md`.

---

## 4. Three Cadences

### 4.1 Urgent Cadence — 48 Hours

**Trigger conditions:**
- Security vulnerability discovered in a pattern or template
- Platform breaking change that causes runtime failures in active engagements
- Data integrity risk identified in an active engagement
- Regulatory or compliance requirement with immediate effect
- API removals, breaking SDK changes, security advisories

**Process:**
1. Staleness signal is flagged as urgent within 4 hours of detection.
2. Assessment is completed within 8 hours.
3. Validation uses a fast-track process with minimum one scenario test.
4. Approval is obtained from a senior engineer within 24 hours.
5. Promotion is completed within 48 hours of initial detection.
6. Post-promotion review occurs within 5 business days to confirm no regressions.

**Constraints:**
- No more than 3 urgent refreshes may be in flight simultaneously.
- Each urgent refresh must have a documented justification.
- If validation cannot be completed within the 48-hour window, the asset is temporarily suspended and the cadence escalates to a blocking incident per `/policies/incident-sre-mode.md`.
- Urgent cadence items may use the expedited approval path defined in `/policies/incident-sre-mode.md`, but post-action audit is mandatory.

### 4.2 Standard Cadence — Monthly

**Trigger conditions:**
- Accumulated minor improvements identified through post-delivery reviews
- Platform updates that are non-breaking but offer improved approaches
- New connector availability, updated best practices, documentation corrections
- Template optimizations identified through cross-engagement analysis
- Documentation corrections or clarifications

**Process:**
1. All standard-priority signals are collected into a monthly refresh batch.
2. Batch assessment is completed in the first week of each month.
3. Validation runs during the second week.
4. Approvals are collected during the third week.
5. Promotions are executed in the fourth week.
6. Monthly refresh report is published summarizing all changes.

**Constraints:**
- Maximum 20 assets per monthly cycle.
- Assets that fail validation are deferred to the next cycle with documented reasons.
- Monthly cycle does not run during declared freeze periods (see `/policies/change-windows-freeze.md`).

### 4.3 Strategic Cadence — Quarterly

**Trigger conditions:**
- Major platform version upgrades requiring architectural pattern changes
- New service offering introduction requiring new template families
- Cross-cutting policy changes affecting multiple knowledge domains
- Maturity model advancement requiring updated standards (see `/policies/capability-maturity-matrix.md`)
- New workload types, capacity model changes, governance framework updates

**Process:**
1. Strategic refresh topics are proposed at least 4 weeks before the quarterly window.
2. Full impact assessment including blast radius analysis (see `/policies/change-impact-blast-radius.md`).
3. Dedicated validation sprint with comprehensive regression testing.
4. Team lead approval with documented design rationale.
5. Staged promotion with rollback plan.
6. Quarterly knowledge health report published.

**Constraints:**
- Maximum 5 strategic refreshes per quarter.
- Each must have a rollback plan documented before promotion.
- Strategic refreshes are not permitted during active customer go-lives.

---

## 5. Governance Rules

### 5.1 Absolute Rule

No unvalidated knowledge enters customer delivery. Knowledge that has not completed the Validate and Approve phases must not be referenced in any customer-facing artefact.

- Knowledge currently in the Detect or Assess phase is flagged as `under_review` and excluded from pattern retrieval and template selection.
- Knowledge in the Validate phase is flagged as `validating` and available only in dev environments for testing purposes.

### 5.2 Ownership

Every knowledge asset must have a designated owner. Ownership is recorded in the asset metadata. If an owner leaves the team or changes roles, ownership must be reassigned within 5 business days.

### 5.3 Audit Trail

All refresh activities are logged with:
- Asset identifier and version
- Phase transitions with timestamps
- Assessment scores and rationale
- Validation results (pass/fail with details)
- Approval records (approver, date, conditions)
- Promotion confirmation and rollback readiness

### 5.4 Conflict Resolution

When a refresh conflicts with an active engagement:
1. The engagement takes priority — no disruptive changes mid-delivery.
2. The refreshed asset is staged but not promoted until the engagement reaches `delivered` or `closed` state.
3. If the conflict involves a security or data integrity issue, the urgent cadence overrides and the engagement is notified immediately.

### 5.5 Quality Standards

Refreshed assets must pass all applicable quality gates:
- G1 (Design review) for structural changes
- G2 (Code review) for template and pattern changes
- G4 (Documentation review) for all changes

### 5.6 Metrics

The following metrics are tracked quarterly:

| Metric | Target |
|---|---|
| Mean time to detect staleness | Less than 14 days |
| Urgent refresh completion rate within 48 hours | 95% or higher |
| Monthly cycle completion rate | 90% of planned assets refreshed |
| Regression rate post-refresh | Less than 5% |
| Assets with current ownership assignment | 100% |

### 5.7 Escalation

If a refresh is blocked for more than one full cycle beyond its target cadence:
1. The block is escalated to the team lead.
2. A mitigation plan is documented within 3 business days.
3. If the block persists for two full cycles, the asset is flagged for strategic review regardless of its original cadence.

---

## 6. Integration Points

| Integration | Direction | Purpose |
|---|---|---|
| `/policies/control-plane.md` | Reference | Refresh activities tracked as work items using the canonical state model |
| `/policies/quality-gates.md` | Reference | Refreshed assets must pass G1, G2, and G4 gates |
| `/policies/approval-matrix.md` | Reference | Approval requirements for promotion |
| `/policies/regression-benchmark-harness.md` | Reference | Validation via regression comparison |
| `/policies/post-delivery-learning.md` | Inbound | Learning records as detection source |
| `/policies/change-impact-blast-radius.md` | Reference | Strategic refreshes require blast radius analysis |
| `/policies/change-windows-freeze.md` | Reference | Monthly cycles respect declared freeze periods |
| `/policies/capability-maturity-matrix.md` | Reference | Maturity advancement triggers strategic refresh |
| `/policies/incident-sre-mode.md` | Reference | Expedited approval path for urgent cadence |
| `/policies/asset-management.md` | Reference | Deprecation lifecycle rules |
| `/skills/*.md` | Outbound | Updated skills as promotion target |

---

## 7. Relationship to Core Blueprint

This policy extends the **Asset Management** principle of the core blueprint. The core blueprint establishes that reusable assets (templates, patterns, instructions) are first-class managed artefacts. This policy provides the operational lifecycle that ensures those assets remain current, accurate, and trustworthy throughout their useful life.

The six-phase lifecycle (detect, assess, validate, approve, promote, deprecate) maps directly to the core blueprint's expectation that all assets have defined creation, maintenance, and retirement procedures. Skill files, policy files, templates, and patterns are all governed by this refresh lifecycle.

---

## 8. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-03-25 | Fabric AI Dev Team | Initial release |
