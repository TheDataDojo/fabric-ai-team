# Fabric Notebook: Silver Transform — SCD1 Dimensions (Demo Sales Corp)
# ============================================================================
# Description : Standard cleansing + merge for SCD Type 1 dimensions:
#               products, stores, employees.
# Layer       : Silver
# Pattern     : Transform + merge (SCD1 overwrite)
# Customer    : cust-demo-001
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
bronze_lakehouse = "lh_demo_bronze"
silver_lakehouse = "lh_demo_silver"
transformation_version = "1.0.0"

SCD1_ENTITIES = [
    {"entity": "products",  "pk": "product_id"},
    {"entity": "stores",    "pk": "store_id"},
    {"entity": "employees", "pk": "employee_id"},
]

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import re
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import StringType, DoubleType, IntegerType
from pyspark.sql.window import Window
from delta.tables import DeltaTable

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("silver_scd1_dims")

spark = SparkSession.builder.getOrCreate()
transformed_at = datetime.now(timezone.utc).isoformat()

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
# Standard transforms
# ---------------------------------------------------------------------------
def deduplicate(df: DataFrame, pk_cols: list) -> DataFrame:
    win = Window.partitionBy(*pk_cols).orderBy(F.col("_ingested_at").desc())
    return df.withColumn("_rn", F.row_number().over(win)).filter(F.col("_rn") == 1).drop("_rn")


def handle_nulls(df: DataFrame) -> DataFrame:
    for field in df.schema.fields:
        if field.name.startswith("_"):
            continue
        if isinstance(field.dataType, StringType):
            df = df.withColumn(field.name, F.coalesce(F.col(field.name), F.lit("UNKNOWN")))
        elif isinstance(field.dataType, (DoubleType, IntegerType)):
            df = df.withColumn(field.name, F.coalesce(F.col(field.name), F.lit(0)))
    return df


def cast_types(df: DataFrame) -> DataFrame:
    date_patterns = ["_date", "_at", "_timestamp", "_dt"]
    for field in df.schema.fields:
        if isinstance(field.dataType, StringType) and any(field.name.endswith(p) for p in date_patterns):
            df = df.withColumn(field.name, F.to_timestamp(F.col(field.name)))
    return df


def add_metadata(df: DataFrame) -> DataFrame:
    return (
        df.withColumn("_transformation_version", F.lit(transformation_version))
        .withColumn("_transformed_at", F.lit(transformed_at).cast("timestamp"))
    )

# ---------------------------------------------------------------------------
# Merge into silver
# ---------------------------------------------------------------------------
def merge_to_silver(df: DataFrame, target_table: str, pk_cols: list) -> None:
    merge_cond = " AND ".join([f"t.{c} = s.{c}" for c in pk_cols])
    update_set = {c: f"s.{c}" for c in df.columns if c not in pk_cols}
    insert_vals = {c: f"s.{c}" for c in df.columns}

    try:
        target = DeltaTable.forName(spark, target_table)
        logger.info("Merging into %s", target_table)
        (
            target.alias("t")
            .merge(df.alias("s"), merge_cond)
            .whenMatchedUpdate(set=update_set)
            .whenNotMatchedInsert(values=insert_vals)
            .execute()
        )
    except Exception:
        logger.info("Table %s not found; creating", target_table)
        df.write.format("delta").mode("overwrite").saveAsTable(target_table)

# ---------------------------------------------------------------------------
# Quality checks
# ---------------------------------------------------------------------------
def run_quality_checks(df: DataFrame, pk_cols: list, label: str) -> dict:
    total = df.count()
    null_keys = df.filter(F.greatest(*[F.col(c).isNull().cast("int") for c in pk_cols]) == 1).count()
    dup_keys = df.groupBy(*pk_cols).count().filter(F.col("count") > 1).count()
    checks = {"label": label, "total_rows": total, "null_key_rows": null_keys, "duplicate_keys": dup_keys}
    logger.info("Quality [%s]: %s", label, json.dumps(checks))
    return checks

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    results = []

    for entity_cfg in SCD1_ENTITIES:
        entity = entity_cfg["entity"]
        pk_cols = [entity_cfg["pk"]]
        bronze_table = f"{bronze_lakehouse}.bronze_{entity}"
        silver_table = f"{silver_lakehouse}.silver_{entity}"
        entity_result = {"entity": entity, "status": "success"}

        try:
            logger.info("Processing %s", entity)
            raw_df = spark.table(bronze_table)
            run_quality_checks(raw_df, pk_cols, f"{entity}_pre")

            clean_df = normalise_columns(raw_df)
            clean_df = deduplicate(clean_df, pk_cols)
            clean_df = handle_nulls(clean_df)
            clean_df = cast_types(clean_df)
            clean_df = add_metadata(clean_df)

            run_quality_checks(clean_df, pk_cols, f"{entity}_post")
            merge_to_silver(clean_df, silver_table, pk_cols)

            entity_result["landed_rows"] = spark.table(silver_table).count()
            logger.info("[%s] Complete: %d rows", entity, entity_result["landed_rows"])

        except Exception as exc:
            logger.error("[%s] Failed: %s", entity, exc)
            entity_result["status"] = "failed"
            entity_result["error"] = str(exc)
            raise

        results.append(entity_result)

    logger.info("All SCD1 transforms complete:\n%s", json.dumps(results, indent=2))


main()
