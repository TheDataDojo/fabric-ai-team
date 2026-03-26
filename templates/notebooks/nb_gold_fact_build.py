# Databricks/Fabric Notebook: Gold Fact Table Build
# ============================================================================
# Description : Constructs a gold-layer fact table by resolving dimension
#               surrogate keys, computing derived measures, and validating
#               grain integrity.
# Layer       : Gold (presentation / consumption)
# Pattern     : Fact build with surrogate-key lookups
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
silver_lakehouse = "silver"
gold_lakehouse = "gold"
fact_name = "fact_sales"
grain_description = "one row per order line item"
grain_columns = "order_id,line_item_id"        # comma-separated grain columns
dim_lookups = "customer_id:dim_customer,product_id:dim_product"  # source_col:dim_table pairs

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import uuid
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.utils import AnalysisException

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("gold_fact_build")

spark = SparkSession.builder.getOrCreate()
load_batch_id = str(uuid.uuid4())
loaded_at = datetime.now(timezone.utc).isoformat()

grain_cols = [c.strip() for c in grain_columns.split(",")]
lookup_pairs = [
    (pair.split(":")[0].strip(), pair.split(":")[1].strip())
    for pair in dim_lookups.split(",")
]

logger.info("Fact build start | fact=%s | grain=%s | batch=%s", fact_name, grain_cols, load_batch_id)

# ---------------------------------------------------------------------------
# Read silver staging data for the fact
# ---------------------------------------------------------------------------

def read_fact_staging(spark: SparkSession) -> DataFrame:
    staging_table = f"{silver_lakehouse}.{fact_name}_staging"
    logger.info("Reading fact staging from %s", staging_table)
    return spark.table(staging_table)

# ---------------------------------------------------------------------------
# Surrogate key lookups
# ---------------------------------------------------------------------------

def resolve_dimension_keys(df: DataFrame, spark: SparkSession) -> DataFrame:
    """Join each dimension to replace natural keys with surrogate keys."""
    for natural_key, dim_table in lookup_pairs:
        dim_fq = f"{gold_lakehouse}.{dim_table}"
        # Resolve bigint surrogate key per /policies/surrogate-key-strategy.md
        sk_col_name = f"{dim_table.replace('dim_', '')}_key"  # e.g. dim_customer -> customer_key
        logger.info("Resolving surrogate key: %s -> %s.%s", natural_key, dim_fq, sk_col_name)
        dim_df = (
            spark.table(dim_fq)
            .filter(F.col("_is_current") == True)
            .select(
                F.col(natural_key).alias(f"_dim_{natural_key}"),
                F.col(sk_col_name).alias(f"{dim_table}_key"),
            )
        )
        df = df.join(
            dim_df,
            df[natural_key] == dim_df[f"_dim_{natural_key}"],
            "left",
        ).drop(f"_dim_{natural_key}")

        # Default to -1 (unknown member bigint) when lookup fails
        df = df.withColumn(
            f"{dim_table}_key",
            F.coalesce(F.col(f"{dim_table}_key"), F.lit(-1)).cast("bigint"),
        )
    return df

# ---------------------------------------------------------------------------
# Business calculations and derived measures
# ---------------------------------------------------------------------------

def apply_calculations(df: DataFrame) -> DataFrame:
    """Compute derived measures. Extend per fact table."""
    if "quantity" in df.columns and "unit_price" in df.columns:
        df = df.withColumn("line_total", F.col("quantity") * F.col("unit_price"))
    if "discount_pct" in df.columns and "line_total" in df.columns:
        df = df.withColumn(
            "net_amount",
            F.col("line_total") * (F.lit(1) - F.coalesce(F.col("discount_pct"), F.lit(0))),
        )
    return df

# ---------------------------------------------------------------------------
# Add audit columns
# ---------------------------------------------------------------------------

def add_audit_columns(df: DataFrame) -> DataFrame:
    return (
        df.withColumn("_loaded_at", F.lit(loaded_at).cast("timestamp"))
        .withColumn("_load_batch_id", F.lit(load_batch_id))
    )

# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def validate_grain(df: DataFrame) -> int:
    dup_count = df.groupBy(*grain_cols).count().filter(F.col("count") > 1).count()
    if dup_count > 0:
        raise ValueError(f"Grain violation: {dup_count} duplicate groups at grain level ({grain_cols})")
    logger.info("Grain validation passed (no duplicates)")
    return 0


def validate_keys(df: DataFrame) -> dict:
    checks = {}
    for _, dim_table in lookup_pairs:
        key_col = f"{dim_table}_key"
        null_count = df.filter(F.col(key_col).isNull()).count()
        unknown_count = df.filter(F.col(key_col) == -1).count()  # bigint sentinel
        checks[key_col] = {"null": null_count, "unknown_member": unknown_count}
        if null_count > 0:
            logger.warning("Null surrogate keys found in %s: %d", key_col, null_count)
        if unknown_count > 0:
            logger.info("Unresolved lookups defaulted to unknown member in %s: %d", key_col, unknown_count)
    return checks


def validate_referential_integrity(spark: SparkSession, df: DataFrame) -> None:
    """Spot-check a sample of surrogate keys against dimension tables."""
    for natural_key, dim_table in lookup_pairs:
        key_col = f"{dim_table}_key"
        sample_keys = [row[key_col] for row in df.select(key_col).filter(F.col(key_col) != -1).limit(100).collect()]
        if not sample_keys:
            continue
        dim_fq = f"{gold_lakehouse}.{dim_table}"
        sk_name = f"{dim_table.replace('dim_', '')}_key"
        matched = spark.table(dim_fq).filter(F.col(sk_name).isin(sample_keys)).count()
        logger.info("Referential integrity spot-check %s: %d/%d keys found in %s", key_col, matched, len(sample_keys), dim_fq)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    target_table = f"{gold_lakehouse}.{fact_name}"
    result = {"status": "success", "fact": fact_name, "batch_id": load_batch_id}

    try:
        staging_df = read_fact_staging(spark)
        staging_count = staging_df.count()
        logger.info("Staging row count: %d", staging_count)

        enriched_df = resolve_dimension_keys(staging_df, spark)
        enriched_df = apply_calculations(enriched_df)
        enriched_df = add_audit_columns(enriched_df)

        validate_grain(enriched_df)
        key_checks = validate_keys(enriched_df)

        # Write to gold
        logger.info("Writing fact table to %s (overwrite)", target_table)
        enriched_df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(target_table)

        landed_count = spark.table(target_table).count()
        logger.info("Landed row count: %d", landed_count)

        validate_referential_integrity(spark, enriched_df)

        result["staging_rows"] = staging_count
        result["landed_rows"] = landed_count
        result["key_checks"] = key_checks

    except Exception as exc:
        logger.error("Fact build failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
