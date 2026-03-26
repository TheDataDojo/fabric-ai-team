# Databricks/Fabric Notebook: Silver Layer Transformation
# ============================================================================
# Description : Reads raw data from bronze, applies standard cleansing and
#               business transformations, then writes to silver via merge/upsert.
# Layer       : Silver (cleansed / conformed)
# Pattern     : Transform + merge
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
bronze_lakehouse = "bronze"
silver_lakehouse = "silver"
entity_name = "customers"                      # logical entity name
transformation_type = "standard"               # "standard" | "custom"
primary_key_columns = "customer_id"            # comma-separated business keys
transformation_version = "1.0.0"

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import re
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import StringType, DoubleType, IntegerType, TimestampType
from delta.tables import DeltaTable

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("silver_transform")

spark = SparkSession.builder.getOrCreate()
transformed_at = datetime.now(timezone.utc).isoformat()
pk_cols = [c.strip() for c in primary_key_columns.split(",")]

logger.info("Silver transform start | entity=%s | keys=%s", entity_name, pk_cols)

# ---------------------------------------------------------------------------
# Column-name normalisation: convert to snake_case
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
    """Keep the latest record per business key based on _ingested_at."""
    from pyspark.sql.window import Window
    win = Window.partitionBy(*pk_cols).orderBy(F.col("_ingested_at").desc())
    return (
        df.withColumn("_row_num", F.row_number().over(win))
        .filter(F.col("_row_num") == 1)
        .drop("_row_num")
    )


def handle_nulls(df: DataFrame) -> DataFrame:
    """Replace nulls with safe defaults by data type."""
    for field in df.schema.fields:
        if field.name.startswith("_"):
            continue
        if isinstance(field.dataType, StringType):
            df = df.withColumn(field.name, F.coalesce(F.col(field.name), F.lit("UNKNOWN")))
        elif isinstance(field.dataType, (DoubleType, IntegerType)):
            df = df.withColumn(field.name, F.coalesce(F.col(field.name), F.lit(0)))
    return df


def cast_types(df: DataFrame) -> DataFrame:
    """Ensure date-like string columns are cast to timestamps."""
    date_patterns = ["_date", "_at", "_timestamp", "_dt"]
    for field in df.schema.fields:
        if isinstance(field.dataType, StringType) and any(field.name.endswith(p) for p in date_patterns):
            df = df.withColumn(field.name, F.to_timestamp(F.col(field.name)))
    return df


def apply_standard_transforms(df: DataFrame) -> DataFrame:
    df = normalise_columns(df)
    df = deduplicate(df)
    df = handle_nulls(df)
    df = cast_types(df)
    return df

# ---------------------------------------------------------------------------
# Business-rule section (extend per entity)
# ---------------------------------------------------------------------------

def apply_business_rules(df: DataFrame) -> DataFrame:
    """Entity-specific business rules. Extend this function per use case."""
    df = df.withColumn("_transformation_version", F.lit(transformation_version))
    df = df.withColumn("_transformed_at", F.lit(transformed_at).cast("timestamp"))
    return df

# ---------------------------------------------------------------------------
# Merge / upsert into silver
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
        logger.info("Target table %s not found; creating via initial write", target_table)
        df.write.format("delta").mode("overwrite").saveAsTable(target_table)

# ---------------------------------------------------------------------------
# Data-quality checks
# ---------------------------------------------------------------------------

def run_quality_checks(df: DataFrame, label: str) -> dict:
    total = df.count()
    null_key_count = df.filter(
        F.greatest(*[F.col(c).isNull().cast("int") for c in pk_cols]) == 1
    ).count()
    dup_count = df.groupBy(*pk_cols).count().filter(F.col("count") > 1).count()
    checks = {"label": label, "total_rows": total, "null_key_rows": null_key_count, "duplicate_keys": dup_count}
    logger.info("Quality checks [%s]: %s", label, json.dumps(checks))
    if null_key_count > 0:
        logger.warning("Null business keys detected in %s", label)
    if dup_count > 0:
        logger.warning("Duplicate business keys detected in %s", label)
    return checks

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    bronze_table = f"{bronze_lakehouse}.{entity_name}"
    silver_table = f"{silver_lakehouse}.{entity_name}"
    result = {"status": "success", "entity": entity_name}

    try:
        # Read bronze
        logger.info("Reading bronze table %s", bronze_table)
        raw_df = spark.table(bronze_table)
        pre_checks = run_quality_checks(raw_df, "pre_transform")

        # Transform
        clean_df = apply_standard_transforms(raw_df)
        clean_df = apply_business_rules(clean_df)
        post_checks = run_quality_checks(clean_df, "post_transform")

        # Write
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
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
