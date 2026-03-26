# Fabric Notebook: Gold Dimension Build — Demo Sales Corp
# ============================================================================
# Description : Builds all gold-layer dimension tables from silver sources.
#               SCD2: dim_customer (from silver_customers_scd2)
#               SCD1: dim_product, dim_store, dim_employee (from silver_*)
#               Each dimension gets surrogate keys, unknown-member rows, and
#               business enrichments.
# Layer       : Gold
# Pattern     : Dimension build with unknown-member handling
# Customer    : cust-demo-001
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
silver_lakehouse = "lh_demo_silver"
gold_lakehouse = "lh_demo_gold"

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import StringType

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("gold_dim_build")

spark = SparkSession.builder.getOrCreate()
loaded_at = datetime.now(timezone.utc).isoformat()

# ============================================================================
# DIMENSION CONFIGURATIONS
# ============================================================================
DIMENSIONS = [
    {
        "dim_name": "dim_customer",
        "source_table": "silver_customers_scd2",
        "natural_key": ["customer_id"],
        "scd_type": 2,
        "surrogate_key_col": "_surrogate_key",
        "has_scd2_columns": True,
    },
    {
        "dim_name": "dim_product",
        "source_table": "silver_products",
        "natural_key": ["product_id"],
        "scd_type": 1,
        "surrogate_key_col": "_surrogate_key",
        "has_scd2_columns": False,
    },
    {
        "dim_name": "dim_store",
        "source_table": "silver_stores",
        "natural_key": ["store_id"],
        "scd_type": 1,
        "surrogate_key_col": "_surrogate_key",
        "has_scd2_columns": False,
    },
    {
        "dim_name": "dim_employee",
        "source_table": "silver_employees",
        "natural_key": ["employee_id"],
        "scd_type": 1,
        "surrogate_key_col": "_surrogate_key",
        "has_scd2_columns": False,
    },
]

# ---------------------------------------------------------------------------
# Surrogate key generation — integer-based per /policies/surrogate-key-strategy.md
# ---------------------------------------------------------------------------
def generate_surrogate_key(df: DataFrame, nk_cols: list, key_col: str) -> DataFrame:
    """Generate bigint surrogate key via row_number() ordered by natural key."""
    from pyspark.sql.window import Window
    order_cols = nk_cols + (["_valid_from"] if "_valid_from" in df.columns else [])
    w = Window.orderBy(*[F.col(c) for c in order_cols])
    return df.withColumn(key_col, F.row_number().over(w).cast("bigint"))

# ---------------------------------------------------------------------------
# SCD1 current-flag columns
# ---------------------------------------------------------------------------
def add_scd1_metadata(df: DataFrame) -> DataFrame:
    return (
        df.withColumn("_is_current", F.lit(True))
        .withColumn("_valid_from", F.lit(loaded_at).cast("timestamp"))
        .withColumn("_valid_to", F.lit("9999-12-31T23:59:59").cast("timestamp"))
    )

# ---------------------------------------------------------------------------
# Unknown-member row
# ---------------------------------------------------------------------------
def build_unknown_member(df: DataFrame, sk_col: str, nk_cols: list) -> DataFrame:
    values = {}
    for field in df.schema.fields:
        if field.name == sk_col:
            values[field.name] = -1  # bigint sentinel per /policies/surrogate-key-strategy.md R5
        elif field.name in nk_cols:
            values[field.name] = "UNKNOWN"
        elif field.name == "_is_current":
            values[field.name] = True
        elif isinstance(field.dataType, StringType):
            values[field.name] = "Unknown"
        else:
            values[field.name] = None

    unknown_row = spark.createDataFrame([values], schema=df.schema)
    return df.unionByName(unknown_row)

# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def validate_dimension(df: DataFrame, sk_col: str, nk_cols: list) -> dict:
    total = df.count()
    distinct_sk = df.select(sk_col).distinct().count()
    if distinct_sk != total:
        raise ValueError(f"SK uniqueness violation: {total} rows, {distinct_sk} distinct keys")

    non_unknown = df.filter(F.col(sk_col) != "-1")
    for nk in nk_cols:
        null_count = non_unknown.filter(F.col(nk).isNull()).count()
        if null_count > 0:
            raise ValueError(f"Null natural key '{nk}': {null_count} rows")

    unknown_count = df.filter(F.col(sk_col) == "-1").count()
    if unknown_count != 1:
        raise ValueError(f"Unknown member missing or duplicated: {unknown_count}")

    return {"total_rows": total, "distinct_sk": distinct_sk, "unknown_member": True}

# ---------------------------------------------------------------------------
# Main: build all dimensions
# ---------------------------------------------------------------------------
def main() -> None:
    results = []

    for dim_cfg in DIMENSIONS:
        dim_name = dim_cfg["dim_name"]
        source_fq = f"{silver_lakehouse}.{dim_cfg['source_table']}"
        target_fq = f"{gold_lakehouse}.{dim_name}"
        nk_cols = dim_cfg["natural_key"]
        sk_col = dim_cfg["surrogate_key_col"]
        dim_result = {"dimension": dim_name, "status": "success"}

        try:
            logger.info("Building %s from %s", dim_name, source_fq)
            df = spark.table(source_fq)

            if dim_cfg["scd_type"] == 1:
                # SCD1: generate surrogate key, add metadata
                df = generate_surrogate_key(df, nk_cols, sk_col)
                df = add_scd1_metadata(df)

            # Gold audit column
            df = df.withColumn("_gold_loaded_at", F.lit(loaded_at).cast("timestamp"))

            # Unknown member
            df = build_unknown_member(df, sk_col, nk_cols)

            # Validate
            checks = validate_dimension(df, sk_col, nk_cols)

            # Write
            df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(target_fq)
            landed = spark.table(target_fq).count()
            logger.info("[%s] Written: %d rows", dim_name, landed)

            dim_result["validations"] = checks
            dim_result["landed_rows"] = landed

        except Exception as exc:
            logger.error("[%s] Build failed: %s", dim_name, exc)
            dim_result["status"] = "failed"
            dim_result["error"] = str(exc)
            raise

        results.append(dim_result)

    logger.info("All dimensions built:\n%s", json.dumps(results, indent=2))


main()
