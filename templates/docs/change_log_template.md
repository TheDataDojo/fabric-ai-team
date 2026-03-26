# Change Log

## Project Information

| Field         | Value                                  |
|---------------|----------------------------------------|
| Customer      | Customer or project name               |
| Project       | Project or workstream name             |
| Maintained By | Name or team responsible for updates   |
| Repository    | Git repository or artifact location    |
| Created       | Date this change log was started (YYYY-MM-DD) |

---

## How to Maintain This Log

Follow these conventions when recording changes:

- **Chronological Order**: Add new entries at the top of the table so the most recent change appears first.
- **One Row Per Change**: Each distinct change gets its own row, even if multiple changes are deployed together. Group them by version number to show they were part of the same release.
- **Change Types**: Use one of the following standardized labels:
  - **Added** -- A new feature, table, report, or artifact that did not exist before.
  - **Changed** -- A modification to existing functionality (e.g., updated business logic, revised DAX measure, changed pipeline schedule).
  - **Fixed** -- A defect correction (e.g., bug fix, data quality fix, performance fix).
  - **Removed** -- An artifact, feature, or configuration that was intentionally deleted or decommissioned.

---

## Versioning Conventions

This project follows **semantic versioning** (major.minor.patch):

- **Major (X.0.0)**: Breaking changes that alter the data model structure, remove existing measures or columns, or change the grain of fact tables. Consumers of reports or downstream systems may need to adapt. Example: restructuring the dimensional model from a single fact table to multiple conformed facts.
- **Minor (0.X.0)**: New features or non-breaking enhancements that add capability without disrupting existing functionality. Example: adding a new dimension table, introducing new DAX measures, adding a new report page.
- **Patch (0.0.X)**: Bug fixes, data corrections, and minor adjustments that do not alter the interface or data contract. Example: fixing a filter condition in a notebook, correcting a column data type, adjusting an alert threshold.

When multiple changes are released together, assign them all the same version number and list each change as a separate row in the log.

---

## Cross-Reference to Release Manifests

For each major or minor version release, create or reference a release manifest that lists all artifacts included in the deployment. The manifest should document:

- The version number and release date
- All artifacts deployed (pipelines, notebooks, semantic models, reports) with their individual versions
- The deployment method used (e.g., Fabric deployment pipeline, Git sync, manual publish)
- Pre-deployment and post-deployment validation steps performed
- Rollback instructions specific to that release

Store release manifests alongside this change log (e.g., in a `releases/` folder or in the project SharePoint).

---

## Change Log Entries

| Date | Version | Change Type | Component | Description | Request ID | Author |
|------|---------|------------|-----------|-------------|------------|--------|
| e.g., 2025-03-28 | 1.2.1 | Fixed | nb_silver_transactions | Resolved duplicate intercompany rows in EMEA region by adding ic_flag filter | REQ-2025-042 | J. Smith |
| e.g., 2025-03-20 | 1.2.0 | Added | dim_product_category | New product category dimension sourced from MDM system | REQ-2025-039 | J. Doe |
| e.g., 2025-03-20 | 1.2.0 | Changed | sm_sales | Added product category hierarchy to semantic model relationships | REQ-2025-039 | J. Doe |
| e.g., 2025-03-15 | 1.1.0 | Added | rpt_regional_drillthrough | New drill-through report page for regional sales managers | REQ-2025-035 | A. Lee |
| e.g., 2025-03-10 | 1.0.1 | Fixed | pl_daily_sales | Fixed pipeline timeout by increasing Spark executor memory from 8GB to 16GB | REQ-2025-033 | J. Smith |
| e.g., 2025-03-01 | 1.0.0 | Added | Full solution | Initial production deployment of sales analytics solution | -- | Delivery Team |

Add new entries above the oldest entry to maintain reverse-chronological order. Every entry must reference a Request ID where applicable (use "--" for initial deployments or internal changes with no formal request).
