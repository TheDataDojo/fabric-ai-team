# Databricks/Fabric Notebook: Control Metadata Lakehouse Initialisation
# ============================================================================
# Description : Creates the Control Metadata Lakehouse and initialises all
#               14 domain tables as empty Delta tables with enforced schemas.
#               Safe to re-run — existing tables are preserved (no overwrite).
# Layer       : Control (metadata)
# Pattern     : Idempotent DDL / schema bootstrap
# Version     : 1.0.0
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters (set by orchestrator or notebook widgets)
# ---------------------------------------------------------------------------
customer_code = "contoso"                          # short customer identifier
environment = "dev"                                # dev | test | prod
lakehouse_name = ""                                # override; empty = derived from customer_code
run_mode = "init"                                  # init | reset (reset drops and recreates)

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import uuid
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    IntegerType,
    LongType,
    TimestampType,
    BooleanType,
    DoubleType,
    ArrayType,
    MapType,
)
from pyspark.sql.utils import AnalysisException

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("control_lakehouse_init")

# ---------------------------------------------------------------------------
# Spark session
# ---------------------------------------------------------------------------
spark = SparkSession.builder.getOrCreate()

# ---------------------------------------------------------------------------
# Resolve runtime values
# ---------------------------------------------------------------------------
batch_id = str(uuid.uuid4())
run_timestamp = datetime.now(timezone.utc).isoformat()
resolved_lakehouse = lakehouse_name if lakehouse_name else f"lh_{customer_code}_control"

logger.info(
    "Starting control lakehouse init | lakehouse=%s | env=%s | mode=%s | batch=%s",
    resolved_lakehouse, environment, run_mode, batch_id,
)

# ---------------------------------------------------------------------------
# Domain table definitions (14 tables)
# ---------------------------------------------------------------------------

DOMAIN_TABLES = {
    "request_log": StructType([
        StructField("request_id", StringType(), False),
        StructField("customer_code", StringType(), False),
        StructField("title", StringType(), False),
        StructField("description", StringType(), True),
        StructField("tier", IntegerType(), False),
        StructField("state", StringType(), False),
        StructField("assigned_to", StringType(), True),
        StructField("created_at", TimestampType(), False),
        StructField("updated_at", TimestampType(), False),
    ]),
    "state_transition": StructType([
        StructField("transition_id", StringType(), False),
        StructField("request_id", StringType(), False),
        StructField("from_state", StringType(), True),
        StructField("to_state", StringType(), False),
        StructField("transitioned_by", StringType(), False),
        StructField("transitioned_at", TimestampType(), False),
        StructField("reason", StringType(), True),
    ]),
    # Expanded per policies/execution-gating.md — full approval record for hard gating
    "approval_record": StructType([
        StructField("approval_id", StringType(), False),       # Token ID (apv-{request_id}-{seq})
        StructField("request_id", StringType(), False),        # Parent request
        StructField("gate", StringType(), True),               # G0-G5 or "execution"
        StructField("environment", StringType(), False),       # dev, test, prod
        StructField("operation", StringType(), True),          # Operation being approved
        StructField("impact_level", StringType(), True),       # critical, high, medium, low
        StructField("risk_triggers", StringType(), True),      # JSON array of risk triggers
        StructField("decision", StringType(), False),          # approved, denied, pending, approved_with_conditions
        StructField("approver", StringType(), False),          # Identity of approver
        StructField("requested_at", TimestampType(), True),    # When approval was requested
        StructField("decided_at", TimestampType(), True),      # When decision was made
        StructField("expiry", TimestampType(), True),          # When approval expires
        StructField("denial_reason", StringType(), True),      # Reason for denial
        StructField("conditions", StringType(), True),         # JSON array of conditions
        StructField("comments", StringType(), True),           # Additional context
    ]),
    # Gate check audit log per policies/execution-gating.md Section 9
    "approval_gate_checks": StructType([
        StructField("gate_check_id", StringType(), False),     # gc-{uuid}
        StructField("approval_token", StringType(), False),    # Token evaluated or "NONE"
        StructField("operation", StringType(), False),         # Operation being gated
        StructField("artifact_name", StringType(), False),     # Notebook or pipeline activity
        StructField("environment", StringType(), False),       # Target environment
        StructField("customer_id", StringType(), True),        # Customer scope
        StructField("impact_level", StringType(), False),      # critical, high, medium, low
        StructField("approval_state", StringType(), False),    # ALLOWED, BLOCKED
        StructField("enforcement_result", StringType(), False),# allowed, blocked
        StructField("checked_at", TimestampType(), False),     # UTC check timestamp
        StructField("error_message", StringType(), True),      # Block reason
    ]),
    "clarification_log": StructType([
        StructField("clarification_id", StringType(), False),
        StructField("request_id", StringType(), False),
        StructField("question", StringType(), False),
        StructField("response", StringType(), True),
        StructField("is_assumption", BooleanType(), False),
        StructField("raised_at", TimestampType(), False),
        StructField("resolved_at", TimestampType(), True),
    ]),
    "quality_gate_result": StructType([
        StructField("result_id", StringType(), False),
        StructField("request_id", StringType(), False),
        StructField("gate_code", StringType(), False),
        StructField("gate_name", StringType(), False),
        StructField("passed", BooleanType(), False),
        StructField("details", StringType(), True),
        StructField("evaluated_at", TimestampType(), False),
    ]),
    "release_manifest": StructType([
        StructField("manifest_id", StringType(), False),
        StructField("request_id", StringType(), False),
        StructField("version", StringType(), False),
        StructField("artefacts", StringType(), True),
        StructField("created_at", TimestampType(), False),
        StructField("delivered_at", TimestampType(), True),
    ]),
    "environment_snapshot": StructType([
        StructField("snapshot_id", StringType(), False),
        StructField("customer_code", StringType(), False),
        StructField("workspace_id", StringType(), False),
        StructField("workspace_name", StringType(), False),
        StructField("item_count", IntegerType(), False),
        StructField("snapshot_payload", StringType(), True),
        StructField("captured_at", TimestampType(), False),
    ]),
    "incident_log": StructType([
        StructField("incident_id", StringType(), False),
        StructField("customer_code", StringType(), False),
        StructField("severity", StringType(), False),
        StructField("title", StringType(), False),
        StructField("description", StringType(), True),
        StructField("root_cause", StringType(), True),
        StructField("resolution", StringType(), True),
        StructField("opened_at", TimestampType(), False),
        StructField("resolved_at", TimestampType(), True),
    ]),
    "pipeline_run_log": StructType([
        StructField("run_id", StringType(), False),
        StructField("pipeline_name", StringType(), False),
        StructField("customer_code", StringType(), False),
        StructField("status", StringType(), False),
        StructField("started_at", TimestampType(), False),
        StructField("completed_at", TimestampType(), True),
        StructField("row_count", LongType(), True),
        StructField("error_message", StringType(), True),
    ]),
    "notebook_run_log": StructType([
        StructField("run_id", StringType(), False),
        StructField("notebook_name", StringType(), False),
        StructField("customer_code", StringType(), False),
        StructField("status", StringType(), False),
        StructField("started_at", TimestampType(), False),
        StructField("completed_at", TimestampType(), True),
        StructField("duration_seconds", DoubleType(), True),
        StructField("error_message", StringType(), True),
    ]),
    "data_quality_result": StructType([
        StructField("dq_result_id", StringType(), False),
        StructField("table_name", StringType(), False),
        StructField("rule_name", StringType(), False),
        StructField("passed", BooleanType(), False),
        StructField("expected_value", StringType(), True),
        StructField("actual_value", StringType(), True),
        StructField("evaluated_at", TimestampType(), False),
    ]),
    "schema_registry": StructType([
        StructField("registry_id", StringType(), False),
        StructField("table_name", StringType(), False),
        StructField("column_name", StringType(), False),
        StructField("data_type", StringType(), False),
        StructField("is_nullable", BooleanType(), False),
        StructField("version", IntegerType(), False),
        StructField("registered_at", TimestampType(), False),
    ]),
    "customer_config": StructType([
        StructField("config_id", StringType(), False),
        StructField("customer_code", StringType(), False),
        StructField("config_key", StringType(), False),
        StructField("config_value", StringType(), True),
        StructField("effective_from", TimestampType(), False),
        StructField("effective_to", TimestampType(), True),
        StructField("updated_at", TimestampType(), False),
    ]),
    "change_log": StructType([
        StructField("change_id", StringType(), False),
        StructField("request_id", StringType(), False),
        StructField("item_type", StringType(), False),
        StructField("item_name", StringType(), False),
        StructField("change_type", StringType(), False),
        StructField("previous_version", StringType(), True),
        StructField("new_version", StringType(), False),
        StructField("changed_by", StringType(), False),
        StructField("changed_at", TimestampType(), False),
    ]),
}

# ---------------------------------------------------------------------------
# Helper: check if a table exists
# ---------------------------------------------------------------------------

def table_exists(full_table_name: str) -> bool:
    """Return True if the Delta table already exists in the lakehouse."""
    try:
        spark.table(full_table_name)
        return True
    except AnalysisException:
        return False

# ---------------------------------------------------------------------------
# Helper: create a single domain table
# ---------------------------------------------------------------------------

def create_domain_table(table_name: str, schema: StructType) -> str:
    """Create an empty Delta table with the given schema. Returns status string."""
    full_name = f"{resolved_lakehouse}.{table_name}"

    if run_mode == "reset":
        logger.info("Reset mode: dropping table %s if it exists", full_name)
        spark.sql(f"DROP TABLE IF EXISTS {full_name}")

    if table_exists(full_name):
        logger.info("Table %s already exists — skipping", full_name)
        return "skipped"

    logger.info("Creating table %s with %d columns", full_name, len(schema.fields))
    empty_df = spark.createDataFrame([], schema)
    empty_df.write.format("delta").saveAsTable(full_name)
    logger.info("Table %s created successfully", full_name)
    return "created"

# ---------------------------------------------------------------------------
# Main execution
# ---------------------------------------------------------------------------

def main() -> None:
    result = {
        "status": "success",
        "batch_id": batch_id,
        "lakehouse": resolved_lakehouse,
        "run_mode": run_mode,
        "tables": {},
    }

    try:
        # Step 1 -- create the lakehouse schema if needed
        logger.info("Ensuring lakehouse schema %s exists", resolved_lakehouse)
        spark.sql(f"CREATE SCHEMA IF NOT EXISTS {resolved_lakehouse}")
        logger.info("Lakehouse schema %s is ready", resolved_lakehouse)

        # Step 2 -- iterate through all 14 domain tables
        created_count = 0
        skipped_count = 0

        for table_name, schema in DOMAIN_TABLES.items():
            table_status = create_domain_table(table_name, schema)
            result["tables"][table_name] = table_status
            if table_status == "created":
                created_count += 1
            else:
                skipped_count += 1

        # Step 3 -- verify all tables are accessible
        logger.info("Verifying all 14 domain tables are accessible")
        verification_failures = []
        for table_name in DOMAIN_TABLES:
            full_name = f"{resolved_lakehouse}.{table_name}"
            if not table_exists(full_name):
                verification_failures.append(full_name)

        if verification_failures:
            raise RuntimeError(
                f"Verification failed for tables: {', '.join(verification_failures)}"
            )

        result["created_count"] = created_count
        result["skipped_count"] = skipped_count
        result["total_tables"] = len(DOMAIN_TABLES)
        logger.info(
            "Initialisation complete | created=%d | skipped=%d | total=%d",
            created_count, skipped_count, len(DOMAIN_TABLES),
        )

    except AnalysisException as exc:
        logger.error("Spark analysis error during lakehouse init: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    except Exception as exc:
        logger.error("Unexpected error during lakehouse init: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
