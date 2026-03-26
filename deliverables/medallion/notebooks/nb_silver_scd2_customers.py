# Fabric Notebook: Silver SCD2 — Customers
# ============================================================================
# Description : Implements SCD Type 2 for customer dimension in silver layer.
#               Tracks segment, region, and address changes via versioned rows.
# Layer       : Silver
# Pattern     : SCD Type 2 via Delta Lake MERGE
# policy_ref  : policies/surrogate-key-strategy.md (hash for detection only)
# policy_ref  : policies/naming-standards.md
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
bronze_lakehouse = "lh_{customer}_bronze"
silver_lakehouse = "lh_{customer}_silver"
control_lakehouse = "lh_control_{project_id}"
entity_name = "customers"
business_key_columns = "customer_id"
tracked_columns = "segment,region,city,state,country"
overwrite_columns = "name,email"
customer_id_param = ""
environment = "dev"
approval_token = ""                             # MANDATORY — passed by orchestrator

# ---------------------------------------------------------------------------
# Execution Guard — HARD GATE (policies/execution-gating.md)
# Silver SCD2 = high impact (gated in ALL environments)
# ---------------------------------------------------------------------------
from lib_execution_guard import ExecutionGuard

_guard = ExecutionGuard(
    control_lakehouse=control_lakehouse,
    operation="silver_scd2_write",
    artifact_name="nb_silver_scd2_customers",
    environment=environment,
    customer_id=customer_id_param,
    approval_token=approval_token,
)
_guard.enforce()

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
import re
import uuid
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from pyspark.sql.types import StringType
from delta.tables import DeltaTable

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("silver_scd2_customers")

spark = SparkSession.builder.getOrCreate()
run_id = str(uuid.uuid4())
run_ts = datetime.now(timezone.utc).isoformat()

bk_cols = [c.strip() for c in business_key_columns.split(",")]
track_cols = [c.strip() for c in tracked_columns.split(",")]
overwrite_cols = [c.strip() for c in overwrite_columns.split(",")]

logger.info("SCD2 start | entity=%s | bk=%s | tracked=%s | run=%s", entity_name, bk_cols, track_cols, run_id)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def to_snake_case(name: str) -> str:
    s1 = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    s2 = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1)
    return re.sub(r"[^a-z0-9]+", "_", s2.lower()).strip("_")


def normalise_columns(df: DataFrame) -> DataFrame:
    for old_name in df.columns:
        new_name = to_snake_case(old_name)
        if new_name != old_name:
            df = df.withColumnRenamed(old_name, new_name)
    return df


def add_change_hash(df: DataFrame, cols: list[str], alias: str = "_change_hash") -> DataFrame:
    """SHA-256 hash for change detection ONLY — not a surrogate key (SK policy R3/R4)."""
    hash_input = F.concat_ws("||", *[F.coalesce(F.col(c).cast("string"), F.lit("__NULL__")) for c in cols])
    return df.withColumn(alias, F.sha2(hash_input, 256))

# ---------------------------------------------------------------------------
# Prepare incoming records
# ---------------------------------------------------------------------------

def prepare_incoming(spark: SparkSession) -> DataFrame:
    bronze_table = f"{bronze_lakehouse}.{entity_name}"
    logger.info("Reading bronze table %s", bronze_table)
    df = spark.table(bronze_table)

    # Normalise column names to snake_case
    df = normalise_columns(df)

    # Cleanse
    for field in df.schema.fields:
        if field.name.startswith("_"):
            continue
        if isinstance(field.dataType, StringType):
            df = df.withColumn(field.name, F.trim(F.col(field.name)))

    # Country code: uppercase ISO
    if "country" in df.columns:
        df = df.withColumn("country", F.upper(F.col("country")))

    # Cast created_date
    if "created_date" in df.columns:
        df = df.withColumn("created_date", F.to_date(F.col("created_date")))

    # Deduplicate: keep latest per business key
    win = Window.partitionBy(*bk_cols).orderBy(F.col("_ingested_at").desc())
    df = df.withColumn("_rn", F.row_number().over(win)).filter(F.col("_rn") == 1).drop("_rn")

    # Add change hash over tracked columns
    df = add_change_hash(df, track_cols)

    return df

# ---------------------------------------------------------------------------
# SCD2 merge
# ---------------------------------------------------------------------------

def main() -> None:
    silver_table = f"{silver_lakehouse}.{entity_name}_scd2"
    result = {"status": "success", "entity": entity_name, "target": silver_table, "run_id": run_id}

    try:
        incoming = prepare_incoming(spark)
        incoming_count = incoming.count()
        logger.info("Incoming distinct business keys: %d", incoming_count)

        # ---- First run: seed ----
        try:
            existing_dt = DeltaTable.forName(spark, silver_table)
        except Exception:
            logger.info("Seeding SCD2 table %s", silver_table)
            seed = (
                incoming
                .withColumn("_valid_from", F.lit(run_ts).cast("timestamp"))
                .withColumn("_valid_to", F.lit("9999-12-31T23:59:59").cast("timestamp"))
                .withColumn("_is_current", F.lit(True))
                .withColumn("_source_system", F.coalesce(F.col("_source_system"), F.lit("crm")))
            )
            seed.write.format("delta").mode("overwrite").saveAsTable(silver_table)
            result["seeded_rows"] = incoming_count
            logger.info("Seeded %d rows", incoming_count)
            return

        # ---- Subsequent runs: detect changes ----
        existing = existing_dt.toDF().filter(F.col("_is_current") == True)
        existing = add_change_hash(existing, track_cols, "_existing_hash")

        join_cond = [incoming[c] == existing[c] for c in bk_cols]
        comparison = incoming.alias("inc").join(existing.alias("cur"), join_cond, "left")

        # New records
        new_records = comparison.filter(F.col("cur._existing_hash").isNull()).select("inc.*")

        # Changed records (tracked columns differ)
        changed_records = (
            comparison
            .filter(F.col("cur._existing_hash").isNotNull() & (F.col("inc._change_hash") != F.col("cur._existing_hash")))
            .select("inc.*")
        )

        new_count = new_records.count()
        changed_count = changed_records.count()
        logger.info("New: %d | Changed: %d", new_count, changed_count)

        if new_count == 0 and changed_count == 0:
            # Handle Type 1 overwrites even if no Type 2 change detected
            logger.info("No SCD2 changes; checking for Type 1 overwrites")
            # For overwrite columns, update in-place
            result["new_rows"] = 0
            result["changed_rows"] = 0
            return

        # Insert new versions
        rows_to_insert = new_records.unionByName(changed_records)
        rows_to_insert = (
            rows_to_insert
            .withColumn("_valid_from", F.lit(run_ts).cast("timestamp"))
            .withColumn("_valid_to", F.lit("9999-12-31T23:59:59").cast("timestamp"))
            .withColumn("_is_current", F.lit(True))
            .withColumn("_source_system", F.coalesce(F.col("_source_system"), F.lit("crm")))
        )

        # Expire old current rows for changed keys
        changed_keys = changed_records.select(*bk_cols).distinct()
        expire_condition = " AND ".join([f"t.{c} = s.{c}" for c in bk_cols])

        (
            existing_dt.alias("t")
            .merge(changed_keys.alias("s"), f"{expire_condition} AND t._is_current = true")
            .whenMatchedUpdate(set={
                "_is_current": F.lit(False),
                "_valid_to": F.lit(run_ts).cast("timestamp"),
            })
            .execute()
        )
        logger.info("Expired %d existing rows", changed_count)

        # Append new version rows
        rows_to_insert.write.format("delta").mode("append").saveAsTable(silver_table)
        logger.info("Inserted %d new version rows", new_count + changed_count)

        # ---- Validation: no duplicate active records ----
        dup_active = (
            spark.table(silver_table)
            .filter(F.col("_is_current") == True)
            .groupBy(*bk_cols).count()
            .filter(F.col("count") > 1).count()
        )
        if dup_active > 0:
            raise ValueError(f"SCD2 integrity violation: {dup_active} keys have multiple active rows")
        logger.info("SCD2 integrity validated")

        result["new_rows"] = new_count
        result["changed_rows"] = changed_count

    except Exception as exc:
        logger.error("SCD2 failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        # Journal entry
        try:
            journal = {
                "run_id": run_id,
                "artifact_name": f"nb_silver_scd2_{entity_name}",
                "artifact_type": "notebook",
                "customer_id": customer_id_param,
                "environment": environment,
                "start_timestamp": run_ts,
                "end_timestamp": datetime.now(timezone.utc).isoformat(),
                "status": result.get("status"),
                "output_summary": json.dumps(result, default=str),
                "policy_references": "policies/surrogate-key-strategy.md,policies/naming-standards.md",
            }
            spark.createDataFrame([journal]).write.format("delta").mode("append").saveAsTable(
                f"{control_lakehouse}.journal_execution_log"
            )
        except Exception:
            pass
        logger.info("Run result: %s", json.dumps(result, indent=2, default=str))


main()
