# Fabric Notebook: Silver Transform — Sales Orders
# ============================================================================
# Description : Reads raw sales order data from bronze, applies cleansing,
#               standardisation, and business rules, then merges to silver.
# Layer       : Silver (cleansed / conformed)
# Pattern     : Standard transform + merge (non-SCD)
# policy_ref  : policies/naming-standards.md
# policy_ref  : policies/data-contracts-and-drift.md Section 5.0
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
bronze_lakehouse = "lh_{customer}_bronze"
silver_lakehouse = "lh_{customer}_silver"
control_lakehouse = "lh_control_{project_id}"
entity_name = "sales_orders"
primary_key_columns = "order_id,line_item_id"
transformation_version = "1.0.0"
customer_id = ""
environment = "dev"
approval_token = ""                             # MANDATORY in test/prod — passed by orchestrator

# ---------------------------------------------------------------------------
# Execution Guard — HARD GATE (policies/execution-gating.md)
# Silver standard transform = medium impact (gated in test/prod)
# ---------------------------------------------------------------------------
from lib_execution_guard import ExecutionGuard

_guard = ExecutionGuard(
    control_lakehouse=control_lakehouse,
    operation="silver_transform_write",
    artifact_name="nb_silver_sales_transform",
    environment=environment,
    customer_id=customer_id,
    approval_token=approval_token,
)
_guard.enforce()

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import re
import json
import uuid
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import StringType, DoubleType, IntegerType, DecimalType
from pyspark.sql.window import Window
from delta.tables import DeltaTable

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("silver_sales_transform")

spark = SparkSession.builder.getOrCreate()
run_id = str(uuid.uuid4())
transformed_at = datetime.now(timezone.utc).isoformat()
pk_cols = [c.strip() for c in primary_key_columns.split(",")]

logger.info("Silver transform start | entity=%s | keys=%s | run=%s", entity_name, pk_cols, run_id)

# ---------------------------------------------------------------------------
# Column normalisation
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

# ---------------------------------------------------------------------------
# Standard transformations
# ---------------------------------------------------------------------------

def deduplicate(df: DataFrame) -> DataFrame:
    win = Window.partitionBy(*pk_cols).orderBy(F.col("_ingested_at").desc())
    return df.withColumn("_rn", F.row_number().over(win)).filter(F.col("_rn") == 1).drop("_rn")


def handle_nulls(df: DataFrame) -> DataFrame:
    for field in df.schema.fields:
        if field.name.startswith("_"):
            continue
        if isinstance(field.dataType, StringType):
            df = df.withColumn(field.name, F.coalesce(F.col(field.name), F.lit("UNKNOWN")))
        elif isinstance(field.dataType, (DoubleType, IntegerType, DecimalType)):
            df = df.withColumn(field.name, F.coalesce(F.col(field.name), F.lit(0)))
    return df


def cast_types(df: DataFrame) -> DataFrame:
    date_patterns = ["_date", "_at", "_timestamp", "_dt"]
    for field in df.schema.fields:
        if isinstance(field.dataType, StringType) and any(field.name.endswith(p) for p in date_patterns):
            df = df.withColumn(field.name, F.to_timestamp(F.col(field.name)))
    return df

# ---------------------------------------------------------------------------
# Sales-specific business rules
# ---------------------------------------------------------------------------

def apply_sales_rules(df: DataFrame) -> DataFrame:
    """Entity-specific transformations for sales_orders."""
    # Cast order_date to date type
    if "order_date" in df.columns:
        df = df.withColumn("order_date", F.to_date(F.col("order_date")))

    # Ensure numeric types for measures
    df = df.withColumn("quantity", F.col("quantity").cast("int"))
    df = df.withColumn("unit_price", F.col("unit_price").cast("decimal(18,4)"))
    df = df.withColumn("discount_amount", F.coalesce(F.col("discount_amount").cast("decimal(18,4)"), F.lit(0).cast("decimal(18,4)")))
    df = df.withColumn("tax_amount", F.coalesce(F.col("tax_amount").cast("decimal(18,4)"), F.lit(0).cast("decimal(18,4)")))

    # OPTIMISED: net_amount and gross_amount are NOT computed here.
    # They are derived in the semantic model (DAX) to avoid double-storage
    # and keep silver as a clean, additive-only staging layer.
    # See: deliverables/medallion/dax/sm_sales_derived_measures.dax

    # Reject negative quantities
    df = df.filter(F.col("quantity") > 0)

    # Add metadata
    df = df.withColumn("_transformation_version", F.lit(transformation_version))
    df = df.withColumn("_transformed_at", F.lit(transformed_at).cast("timestamp"))
    df = df.withColumn("_source_system", F.coalesce(F.col("_source_system"), F.lit("pos")))

    return df

# ---------------------------------------------------------------------------
# Merge to silver
# ---------------------------------------------------------------------------

def merge_to_silver(df: DataFrame, target_table: str) -> None:
    merge_condition = " AND ".join([f"t.{c} = s.{c}" for c in pk_cols])
    update_set = {c: f"s.{c}" for c in df.columns if c not in pk_cols}
    insert_values = {c: f"s.{c}" for c in df.columns}

    try:
        target = DeltaTable.forName(spark, target_table)
        logger.info("Merging into existing table %s", target_table)
        (
            target.alias("t")
            .merge(df.alias("s"), merge_condition)
            .whenMatchedUpdate(set=update_set)
            .whenNotMatchedInsert(values=insert_values)
            .execute()
        )
    except Exception:
        logger.info("Target %s not found; seeding via initial write", target_table)
        df.write.format("delta").mode("overwrite").saveAsTable(target_table)

# ---------------------------------------------------------------------------
# Quality checks
# ---------------------------------------------------------------------------

def run_quality_checks(df: DataFrame, label: str) -> dict:
    total = df.count()
    null_key_count = df.filter(
        F.greatest(*[F.col(c).isNull().cast("int") for c in pk_cols]) == 1
    ).count()
    dup_count = df.groupBy(*pk_cols).count().filter(F.col("count") > 1).count()
    checks = {"label": label, "total_rows": total, "null_key_rows": null_key_count, "duplicate_keys": dup_count}
    logger.info("Quality checks [%s]: %s", label, json.dumps(checks))
    return checks

# ---------------------------------------------------------------------------
# Metadata journal entry
# ---------------------------------------------------------------------------

def write_journal(result: dict) -> None:
    journal_table = f"{control_lakehouse}.journal_execution_log"
    entry = {
        "run_id": run_id,
        "artifact_name": f"nb_silver_{entity_name}_transform",
        "artifact_type": "notebook",
        "customer_id": customer_id,
        "environment": environment,
        "start_timestamp": transformed_at,
        "end_timestamp": datetime.now(timezone.utc).isoformat(),
        "status": result.get("status", "unknown"),
        "input_parameters": json.dumps({
            "entity_name": entity_name,
            "primary_key_columns": primary_key_columns,
            "transformation_version": transformation_version,
        }),
        "output_summary": json.dumps(result, default=str),
        "policy_references": "policies/naming-standards.md,policies/data-contracts-and-drift.md",
    }
    try:
        spark.createDataFrame([entry]).write.format("delta").mode("append").saveAsTable(journal_table)
    except Exception as exc:
        logger.warning("Could not write journal: %s", exc)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    bronze_table = f"{bronze_lakehouse}.{entity_name}"
    silver_table = f"{silver_lakehouse}.{entity_name}"
    result = {"status": "success", "entity": entity_name, "run_id": run_id}

    try:
        logger.info("Reading bronze table %s", bronze_table)
        raw_df = spark.table(bronze_table)
        pre_checks = run_quality_checks(raw_df, "pre_transform")

        # Standard pipeline
        clean_df = normalise_columns(raw_df)
        clean_df = deduplicate(clean_df)
        clean_df = handle_nulls(clean_df)
        clean_df = cast_types(clean_df)

        # Entity-specific rules
        clean_df = apply_sales_rules(clean_df)

        post_checks = run_quality_checks(clean_df, "post_transform")

        # Merge
        merge_to_silver(clean_df, silver_table)
        logger.info("Silver merge complete for %s", silver_table)

        result["pre_transform"] = pre_checks
        result["post_transform"] = post_checks

    except Exception as exc:
        logger.error("Silver transform failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        write_journal(result)
        logger.info("Run result: %s", json.dumps(result, indent=2, default=str))


main()
