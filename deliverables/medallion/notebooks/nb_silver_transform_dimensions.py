# Fabric Notebook: Silver Transform — Parameterised Dimension Entities
# ============================================================================
# Description : Reads raw dimension data from bronze, applies standard
#               cleansing, and merges to silver. Handles products, stores,
#               employees via parameter switch.
# Layer       : Silver (cleansed / conformed)
# Pattern     : Standard transform + merge (SCD1 entities)
# policy_ref  : policies/naming-standards.md
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
bronze_lakehouse = "lh_{customer}_bronze"
silver_lakehouse = "lh_{customer}_silver"
control_lakehouse = "lh_control_{project_id}"
entity_name = "products"                        # "products" | "stores" | "employees"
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
    artifact_name=f"nb_silver_transform_{entity_name}",
    environment=environment,
    customer_id=customer_id,
    approval_token=approval_token,
)
_guard.enforce()

# ---------------------------------------------------------------------------
# Entity config registry
# ---------------------------------------------------------------------------
ENTITY_CONFIG = {
    "products": {
        "primary_key": ["product_id"],
        "string_trim_cols": ["name", "category", "subcategory", "brand", "status"],
        "title_case_cols": ["category", "subcategory"],
        "decimal_cols": {"unit_cost": "decimal(18,4)", "list_price": "decimal(18,4)"},
    },
    "stores": {
        "primary_key": ["store_id"],
        "string_trim_cols": ["store_name", "store_type", "address", "city", "state", "country", "region"],
        "title_case_cols": ["city", "state"],
        "upper_cols": ["country"],
        "date_cols": ["open_date"],
    },
    "employees": {
        "primary_key": ["employee_id"],
        "string_trim_cols": ["name", "role", "department", "status"],
        "title_case_cols": ["name"],
        "date_cols": ["hire_date"],
    },
}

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
logger = logging.getLogger("silver_dim_transform")

spark = SparkSession.builder.getOrCreate()
run_id = str(uuid.uuid4())
transformed_at = datetime.now(timezone.utc).isoformat()

config = ENTITY_CONFIG[entity_name]
pk_cols = config["primary_key"]

logger.info("Silver dim transform | entity=%s | pk=%s | run=%s", entity_name, pk_cols, run_id)

# ---------------------------------------------------------------------------
# Standard transforms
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

# ---------------------------------------------------------------------------
# Entity-specific transforms driven by config
# ---------------------------------------------------------------------------

def apply_entity_rules(df: DataFrame) -> DataFrame:
    # Trim strings
    for col_name in config.get("string_trim_cols", []):
        if col_name in df.columns:
            df = df.withColumn(col_name, F.trim(F.col(col_name)))

    # Title case
    for col_name in config.get("title_case_cols", []):
        if col_name in df.columns:
            df = df.withColumn(col_name, F.initcap(F.col(col_name)))

    # Upper case (country codes)
    for col_name in config.get("upper_cols", []):
        if col_name in df.columns:
            df = df.withColumn(col_name, F.upper(F.trim(F.col(col_name))))

    # Date casts
    for col_name in config.get("date_cols", []):
        if col_name in df.columns:
            df = df.withColumn(col_name, F.to_date(F.col(col_name)))

    # Decimal casts
    for col_name, dtype in config.get("decimal_cols", {}).items():
        if col_name in df.columns:
            df = df.withColumn(col_name, F.col(col_name).cast(dtype))

    # Metadata
    df = df.withColumn("_transformation_version", F.lit("1.0.0"))
    df = df.withColumn("_transformed_at", F.lit(transformed_at).cast("timestamp"))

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
        logger.info("Merging into %s", target_table)
        (
            target.alias("t")
            .merge(df.alias("s"), merge_condition)
            .whenMatchedUpdate(set=update_set)
            .whenNotMatchedInsert(values=insert_values)
            .execute()
        )
    except Exception:
        logger.info("Seeding %s", target_table)
        df.write.format("delta").mode("overwrite").saveAsTable(target_table)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    bronze_table = f"{bronze_lakehouse}.{entity_name}"
    silver_table = f"{silver_lakehouse}.{entity_name}"
    result = {"status": "success", "entity": entity_name, "run_id": run_id}

    try:
        raw_df = spark.table(bronze_table)
        logger.info("Bronze row count: %d", raw_df.count())

        clean_df = normalise_columns(raw_df)
        clean_df = deduplicate(clean_df)
        clean_df = handle_nulls(clean_df)
        clean_df = apply_entity_rules(clean_df)

        merge_to_silver(clean_df, silver_table)
        landed = spark.table(silver_table).count()
        logger.info("Silver landed: %d rows in %s", landed, silver_table)
        result["landed_rows"] = landed

    except Exception as exc:
        logger.error("Transform failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        logger.info("Result: %s", json.dumps(result, indent=2, default=str))


main()
