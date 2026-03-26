# Fabric Notebook: Gold Fact Sales Build — Demo Sales Corp
# ============================================================================
# Description : Builds fact_sales from silver staging by resolving dimension
#               surrogate keys, computing derived measures, and validating
#               grain integrity.
# Layer       : Gold
# Pattern     : Fact build with surrogate-key lookups
# Customer    : cust-demo-001
# Grain       : One row per order line item (order_id + line_number)
# Target      : lh_demo_gold.fact_sales
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
silver_lakehouse = "lh_demo_silver"
gold_lakehouse = "lh_demo_gold"
fact_name = "fact_sales"
grain_columns = "order_id,line_number"

# Dimension lookup configuration: natural_key -> dim_table
DIM_LOOKUPS = [
    {"natural_key": "customer_id", "dim_table": "dim_customer", "key_col": "customer_key"},
    {"natural_key": "product_id",  "dim_table": "dim_product",  "key_col": "product_key"},
    {"natural_key": "store_id",    "dim_table": "dim_store",    "key_col": "store_key"},
    {"natural_key": "employee_id", "dim_table": "dim_employee", "key_col": "employee_key"},
]

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import uuid
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("gold_fact_sales")

spark = SparkSession.builder.getOrCreate()
load_batch_id = str(uuid.uuid4())
loaded_at = datetime.now(timezone.utc).isoformat()
grain_cols = [c.strip() for c in grain_columns.split(",")]

logger.info("Fact build start | fact=%s | grain=%s | batch=%s", fact_name, grain_cols, load_batch_id)

# ---------------------------------------------------------------------------
# Read silver staging
# ---------------------------------------------------------------------------
def read_staging() -> DataFrame:
    staging_table = f"{silver_lakehouse}.silver_fact_sales_staging"
    logger.info("Reading staging from %s", staging_table)
    return spark.table(staging_table)

# ---------------------------------------------------------------------------
# Resolve date_key (integer YYYYMMDD from order_date)
# ---------------------------------------------------------------------------
def resolve_date_key(df: DataFrame) -> DataFrame:
    df = df.withColumn(
        "date_key",
        F.coalesce(
            F.date_format(F.col("order_date"), "yyyyMMdd").cast("int"),
            F.lit(19000101)
        )
    )
    logger.info("date_key resolved from order_date")
    return df

# ---------------------------------------------------------------------------
# Resolve dimension surrogate keys
# ---------------------------------------------------------------------------
def resolve_dimension_keys(df: DataFrame) -> DataFrame:
    for lookup in DIM_LOOKUPS:
        nk = lookup["natural_key"]
        dim_table = lookup["dim_table"]
        key_col = lookup["key_col"]
        dim_fq = f"{gold_lakehouse}.{dim_table}"

        logger.info("Resolving %s -> %s via %s", nk, key_col, dim_fq)

        # Resolve bigint surrogate key per /policies/surrogate-key-strategy.md
        dim_df = (
            spark.table(dim_fq)
            .filter(F.col("_is_current") == True)
            .select(
                F.col(nk).alias(f"_dim_{nk}"),
                F.col(key_col),  # bigint SK column
            )
        )

        df = df.join(dim_df, df[nk] == dim_df[f"_dim_{nk}"], "left").drop(f"_dim_{nk}")

        # Default to -1 (unknown member bigint) when lookup fails
        df = df.withColumn(key_col, F.coalesce(F.col(key_col), F.lit(-1)).cast("bigint"))

    return df

# ---------------------------------------------------------------------------
# Select final fact columns
# ---------------------------------------------------------------------------
def select_fact_columns(df: DataFrame) -> DataFrame:
    return df.select(
        # Dimension keys
        F.col("date_key"),
        F.col("customer_key"),
        F.col("product_key"),
        F.col("store_key"),
        F.col("employee_key"),
        # Degenerate dimensions
        F.col("order_id").alias("order_number"),
        F.col("line_number"),
        # Measures
        F.col("quantity"),
        F.col("unit_price"),
        F.col("discount_amount"),
        F.col("net_amount"),
        F.col("tax_amount"),
        F.col("gross_amount"),
        # Audit
        F.lit(loaded_at).cast("timestamp").alias("_loaded_at"),
        F.lit(load_batch_id).alias("_load_batch_id"),
    )

# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def validate_grain(df: DataFrame) -> None:
    dup_count = df.groupBy(*["order_number", "line_number"]).count().filter(F.col("count") > 1).count()
    if dup_count > 0:
        raise ValueError(f"Grain violation: {dup_count} duplicate groups at grain level")
    logger.info("Grain validation passed")


def validate_keys(df: DataFrame) -> dict:
    checks = {}
    for lookup in DIM_LOOKUPS:
        key_col = lookup["key_col"]
        null_count = df.filter(F.col(key_col).isNull()).count()
        unknown_count = df.filter(F.col(key_col) == "-1").count()
        checks[key_col] = {"null": null_count, "unknown_member": unknown_count}
        if unknown_count > 0:
            logger.info("Unresolved lookups in %s: %d rows defaulted to unknown member", key_col, unknown_count)
    return checks


def validate_referential_integrity(df: DataFrame) -> None:
    for lookup in DIM_LOOKUPS:
        key_col = lookup["key_col"]
        dim_fq = f"{gold_lakehouse}.{lookup['dim_table']}"
        sample_keys = [
            row[key_col] for row in
            df.select(key_col).filter(F.col(key_col) != "-1").limit(100).collect()
        ]
        if not sample_keys:
            continue
        matched = spark.table(dim_fq).filter(F.col("_surrogate_key").isin(sample_keys)).count()
        logger.info("RI spot-check %s: %d/%d found in %s", key_col, matched, len(sample_keys), dim_fq)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    target_table = f"{gold_lakehouse}.{fact_name}"
    result = {"status": "success", "fact": fact_name, "batch_id": load_batch_id}

    try:
        staging_df = read_staging()
        staging_count = staging_df.count()
        logger.info("Staging rows: %d", staging_count)

        # Resolve keys
        enriched = resolve_date_key(staging_df)
        enriched = resolve_dimension_keys(enriched)

        # Select final columns
        fact_df = select_fact_columns(enriched)

        # Validate
        validate_grain(fact_df)
        key_checks = validate_keys(fact_df)

        # Write
        logger.info("Writing fact to %s (overwrite)", target_table)
        fact_df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(target_table)

        landed = spark.table(target_table).count()
        logger.info("Landed: %d rows", landed)

        validate_referential_integrity(fact_df)

        result["staging_rows"] = staging_count
        result["landed_rows"] = landed
        result["key_checks"] = key_checks

    except Exception as exc:
        logger.error("Fact build failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise
    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
