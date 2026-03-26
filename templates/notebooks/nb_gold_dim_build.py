# Databricks/Fabric Notebook: Gold Dimension Table Build
# ============================================================================
# Description : Constructs a gold-layer dimension table from silver. Adds
#               business enrichments, ensures surrogate key integrity, and
#               inserts an unknown-member row (key = -1).
# Layer       : Gold (presentation / consumption)
# Pattern     : Dimension build with unknown-member handling
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
silver_lakehouse = "silver"
gold_lakehouse = "gold"
dim_name = "dim_customer"
entity_name = "customers_scd2"                 # silver source table
business_key_columns = "customer_id"           # comma-separated
surrogate_key_column = "_surrogate_key"

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import StringType

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("gold_dim_build")

spark = SparkSession.builder.getOrCreate()
loaded_at = datetime.now(timezone.utc).isoformat()
bk_cols = [c.strip() for c in business_key_columns.split(",")]

logger.info("Dimension build start | dim=%s | source=%s", dim_name, entity_name)

# ---------------------------------------------------------------------------
# Read from silver
# ---------------------------------------------------------------------------

def read_silver(spark: SparkSession) -> DataFrame:
    silver_table = f"{silver_lakehouse}.{entity_name}"
    logger.info("Reading silver table %s", silver_table)
    return spark.table(silver_table)

# ---------------------------------------------------------------------------
# Business enrichments (extend per dimension)
# ---------------------------------------------------------------------------

def apply_enrichments(df: DataFrame) -> DataFrame:
    """Add gold-layer business enrichments. Customise per dimension."""
    # Example: derive a display name or categorisation
    if "first_name" in df.columns and "last_name" in df.columns:
        df = df.withColumn("full_name", F.concat_ws(" ", F.col("first_name"), F.col("last_name")))

    # Standardise country codes to uppercase
    if "country_code" in df.columns:
        df = df.withColumn("country_code", F.upper(F.trim(F.col("country_code"))))

    # Add load timestamp
    df = df.withColumn("_gold_loaded_at", F.lit(loaded_at).cast("timestamp"))
    return df

# ---------------------------------------------------------------------------
# Surrogate key validation / generation
# ---------------------------------------------------------------------------

def ensure_surrogate_key(df: DataFrame) -> DataFrame:
    """Generate surrogate key if not already present from SCD2 processing."""
    if surrogate_key_column not in df.columns:
        logger.info("Generating surrogate key via SHA-256 hash of business keys + _valid_from")
        hash_input = F.concat_ws(
            "||",
            *[F.col(c).cast("string") for c in bk_cols],
            F.coalesce(F.col("_valid_from").cast("string"), F.lit("SEED")),
        )
        df = df.withColumn(surrogate_key_column, F.sha2(hash_input, 256))
    return df

# ---------------------------------------------------------------------------
# Unknown-member row
# ---------------------------------------------------------------------------

def build_unknown_member(df: DataFrame) -> DataFrame:
    """Create an unknown-member row (surrogate key = '-1') with safe defaults."""
    cols = df.columns
    values = {}
    for field in df.schema.fields:
        if field.name == surrogate_key_column:
            values[field.name] = "-1"
        elif field.name in bk_cols:
            values[field.name] = "UNKNOWN"
        elif field.name == "_is_current":
            values[field.name] = True
        elif isinstance(field.dataType, StringType):
            values[field.name] = "Unknown"
        else:
            values[field.name] = None

    unknown_row = spark.createDataFrame([values], schema=df.schema)
    logger.info("Built unknown-member row with key = -1")
    return df.unionByName(unknown_row)

# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_dimension(df: DataFrame) -> dict:
    checks = {}

    # Unique surrogate keys
    total = df.count()
    distinct_sk = df.select(surrogate_key_column).distinct().count()
    checks["total_rows"] = total
    checks["distinct_surrogate_keys"] = distinct_sk
    if distinct_sk != total:
        raise ValueError(
            f"Surrogate key uniqueness violation: {total} rows but {distinct_sk} distinct keys"
        )
    logger.info("Surrogate key uniqueness validated: %d/%d", distinct_sk, total)

    # No null business keys (excluding unknown member)
    non_unknown = df.filter(F.col(surrogate_key_column) != "-1")
    for bk in bk_cols:
        null_count = non_unknown.filter(F.col(bk).isNull()).count()
        checks[f"null_{bk}"] = null_count
        if null_count > 0:
            raise ValueError(f"Null business key detected in column '{bk}': {null_count} rows")
    logger.info("Business key null check passed")

    # Verify unknown member exists
    unknown_exists = df.filter(F.col(surrogate_key_column) == "-1").count()
    checks["unknown_member_present"] = unknown_exists == 1
    if unknown_exists != 1:
        raise ValueError("Unknown member row (key=-1) is missing or duplicated")
    logger.info("Unknown member row verified")

    return checks

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    target_table = f"{gold_lakehouse}.{dim_name}"
    result = {"status": "success", "dimension": dim_name}

    try:
        raw_df = read_silver(spark)
        logger.info("Silver row count: %d", raw_df.count())

        enriched_df = apply_enrichments(raw_df)
        enriched_df = ensure_surrogate_key(enriched_df)
        enriched_df = build_unknown_member(enriched_df)

        checks = validate_dimension(enriched_df)

        logger.info("Writing dimension to %s (overwrite)", target_table)
        enriched_df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(target_table)

        landed = spark.table(target_table).count()
        logger.info("Landed row count: %d", landed)

        result["validations"] = checks
        result["landed_rows"] = landed

    except Exception as exc:
        logger.error("Dimension build failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
