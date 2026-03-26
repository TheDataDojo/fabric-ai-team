# Fabric Notebook: Gold Fact Table — Sales
# ============================================================================
# Description : Constructs fact_sales from silver sales_orders by resolving
#               dimension surrogate keys, computing derived measures, and
#               validating grain integrity.
# Layer       : Gold (presentation / consumption)
# Pattern     : Fact build with surrogate-key lookups
# policy_ref  : policies/surrogate-key-strategy.md (bigint FK, -1 unknown)
# policy_ref  : policies/naming-standards.md
# policy_ref  : policies/approval-matrix.md Section 2.1 (fact = mandatory approval)
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
silver_lakehouse = "lh_{customer}_silver"
gold_lakehouse = "lh_{customer}_gold"
control_lakehouse = "lh_control_{project_id}"
fact_name = "fact_sales"
grain_columns = "order_id,line_item_id"
customer_id = ""
environment = "dev"
approval_token = ""                             # MANDATORY — passed by orchestrator

# ---------------------------------------------------------------------------
# Execution Guard — HARD GATE (policies/execution-gating.md)
# This block MUST execute before any business logic. It cannot be moved,
# removed, or wrapped in a try/except. Doing so is a policy violation.
# ---------------------------------------------------------------------------
from lib_execution_guard import ExecutionGuard

_guard = ExecutionGuard(
    control_lakehouse=control_lakehouse,
    operation="gold_fact_write",
    artifact_name="nb_gold_fact_sales",
    environment=environment,
    customer_id=customer_id,
    approval_token=approval_token,
)
_guard.enforce()  # Returns on approval. Terminates on denial/missing/expired.

# ---------------------------------------------------------------------------
# Dimension lookup configuration
# ---------------------------------------------------------------------------
DIM_LOOKUPS = [
    {
        "natural_key": "customer_id",
        "dim_table": "dim_customer",
        "sk_column": "customer_key",
        "filter_current": True,       # SCD2: join on _is_current = true
    },
    {
        "natural_key": "product_id",
        "dim_table": "dim_product",
        "sk_column": "product_key",
        "filter_current": False,      # SCD1: no version filter needed
    },
    {
        "natural_key": "store_id",
        "dim_table": "dim_store",
        "sk_column": "store_key",
        "filter_current": False,
    },
    {
        "natural_key": "employee_id",
        "dim_table": "dim_employee",
        "sk_column": "employee_key",
        "filter_current": False,
    },
]

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
import uuid
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("gold_fact_sales")

spark = SparkSession.builder.getOrCreate()
run_id = str(uuid.uuid4())
loaded_at = datetime.now(timezone.utc).isoformat()
grain_cols = [c.strip() for c in grain_columns.split(",")]

logger.info("Fact build | fact=%s | grain=%s | run=%s", fact_name, grain_cols, run_id)

# ---------------------------------------------------------------------------
# Read silver staging
# ---------------------------------------------------------------------------

def read_silver_staging() -> DataFrame:
    staging_table = f"{silver_lakehouse}.sales_orders"
    logger.info("Reading %s", staging_table)
    return spark.table(staging_table)

# ---------------------------------------------------------------------------
# Date key resolution (YYYYMMDD int per SK policy R6)
# ---------------------------------------------------------------------------

def resolve_date_key(df: DataFrame) -> DataFrame:
    """Convert order_date to int YYYYMMDD date_key."""
    df = df.withColumn(
        "date_key",
        F.date_format(F.col("order_date"), "yyyyMMdd").cast("int")
    )
    # Default to unknown date (19000101) if null
    df = df.withColumn(
        "date_key",
        F.coalesce(F.col("date_key"), F.lit(19000101))
    )
    logger.info("Resolved date_key from order_date")
    return df

# ---------------------------------------------------------------------------
# Dimension surrogate key lookups
# ---------------------------------------------------------------------------

def resolve_dimension_keys(df: DataFrame) -> DataFrame:
    """Join each dimension to replace natural keys with bigint surrogate keys."""
    for lookup in DIM_LOOKUPS:
        nk = lookup["natural_key"]
        dim_table = lookup["dim_table"]
        sk_col = lookup["sk_column"]
        dim_fq = f"{gold_lakehouse}.{dim_table}"

        logger.info("Resolving %s -> %s.%s", nk, dim_fq, sk_col)

        dim_df = spark.table(dim_fq)

        # Filter to current version for SCD2 dimensions
        if lookup["filter_current"] and "_is_current" in dim_df.columns:
            dim_df = dim_df.filter(F.col("_is_current") == True)

        # Select only the natural key and surrogate key
        dim_df = dim_df.select(
            F.col(nk).alias(f"_dim_{nk}"),
            F.col(sk_col),
        )

        # Left join
        df = df.join(
            dim_df,
            df[nk] == dim_df[f"_dim_{nk}"],
            "left",
        ).drop(f"_dim_{nk}")

        # Default to -1 (unknown member) when lookup fails (SK policy R5)
        df = df.withColumn(
            sk_col,
            F.coalesce(F.col(sk_col), F.lit(-1)).cast("bigint"),
        )

    return df

# ---------------------------------------------------------------------------
# Derived measures
# ---------------------------------------------------------------------------

def cast_measures(df: DataFrame) -> DataFrame:
    """Cast and default source-captured measures. Derived measures (net_amount,
    gross_amount) are computed in the semantic model (DAX), NOT materialised
    on the fact table. This keeps the fact narrow and avoids double-storage."""
    df = df.withColumn("quantity", F.col("quantity").cast("int"))
    df = df.withColumn("unit_price", F.col("unit_price").cast("decimal(18,4)"))
    df = df.withColumn("discount_amount", F.coalesce(F.col("discount_amount"), F.lit(0)).cast("decimal(18,4)"))
    df = df.withColumn("tax_amount", F.coalesce(F.col("tax_amount"), F.lit(0)).cast("decimal(18,4)"))
    return df

# ---------------------------------------------------------------------------
# Select final columns
# ---------------------------------------------------------------------------

def select_fact_columns(df: DataFrame) -> DataFrame:
    """Select only the columns that belong in the fact table."""
    fact_cols = [
        # Dimension keys
        "date_key", "customer_key", "product_key", "store_key", "employee_key",
        # Degenerate dimensions
        "order_number", "line_number",
        # Source-captured measures only (derived measures live in DAX)
        "quantity", "unit_price", "discount_amount", "tax_amount",
    ]
    # Select available columns
    available = [c for c in fact_cols if c in df.columns]
    df = df.select(*available)

    # Add audit columns
    df = df.withColumn("_loaded_datetime", F.lit(loaded_at).cast("timestamp"))
    df = df.withColumn("_source_system", F.lit("silver"))
    df = df.withColumn("_load_batch_id", F.lit(run_id))

    return df

# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_grain(df: DataFrame) -> None:
    """Ensure no duplicate rows at the declared grain."""
    dup_count = df.groupBy(*grain_cols).count().filter(F.col("count") > 1).count()
    if dup_count > 0:
        raise ValueError(f"Grain violation: {dup_count} duplicate groups at ({grain_cols})")
    logger.info("Grain validation passed")


def validate_keys(df: DataFrame) -> dict:
    """Check for null and unknown-member surrogate keys."""
    checks = {}
    for lookup in DIM_LOOKUPS:
        sk = lookup["sk_column"]
        null_count = df.filter(F.col(sk).isNull()).count()
        unknown_count = df.filter(F.col(sk) == -1).count()
        checks[sk] = {"null": null_count, "unknown": unknown_count}
        if null_count > 0:
            logger.warning("Null SKs in %s: %d", sk, null_count)
        if unknown_count > 0:
            logger.info("Unresolved lookups in %s: %d (defaulted to unknown member)", sk, unknown_count)
    # date_key check
    null_dates = df.filter(F.col("date_key").isNull() | (F.col("date_key") == 19000101)).count()
    checks["date_key"] = {"null_or_unknown": null_dates}
    return checks


def validate_referential_integrity(df: DataFrame) -> None:
    """Spot-check a sample of SKs against dimension tables."""
    for lookup in DIM_LOOKUPS:
        sk = lookup["sk_column"]
        dim_fq = f"{gold_lakehouse}.{lookup['dim_table']}"
        sample_keys = [row[sk] for row in df.select(sk).filter(F.col(sk) != -1).limit(100).collect()]
        if not sample_keys:
            continue
        matched = spark.table(dim_fq).filter(F.col(sk).isin(sample_keys)).count()
        logger.info("RI check %s: %d/%d found in %s", sk, matched, len(sample_keys), dim_fq)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    target_table = f"{gold_lakehouse}.{fact_name}"
    result = {"status": "success", "fact": fact_name, "run_id": run_id}

    try:
        staging_df = read_silver_staging()
        staging_count = staging_df.count()
        logger.info("Staging rows: %d", staging_count)

        # Build fact
        df = resolve_date_key(staging_df)
        df = resolve_dimension_keys(df)
        df = cast_measures(df)
        df = select_fact_columns(df)

        # Validate
        validate_grain(df)
        key_checks = validate_keys(df)

        # Write
        logger.info("Writing %s (overwrite)", target_table)
        df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(target_table)

        landed = spark.table(target_table).count()
        logger.info("Landed: %d rows", landed)

        validate_referential_integrity(df)

        result["staging_rows"] = staging_count
        result["landed_rows"] = landed
        result["key_checks"] = key_checks

    except Exception as exc:
        logger.error("Fact build failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        # Journal
        try:
            journal = {
                "run_id": run_id,
                "artifact_name": f"nb_gold_{fact_name}_build",
                "artifact_type": "notebook",
                "customer_id": customer_id,
                "environment": environment,
                "start_timestamp": loaded_at,
                "end_timestamp": datetime.now(timezone.utc).isoformat(),
                "status": result.get("status"),
                "output_summary": json.dumps(result, default=str),
                "policy_references": "policies/surrogate-key-strategy.md,policies/naming-standards.md,policies/approval-matrix.md",
            }
            spark.createDataFrame([journal]).write.format("delta").mode("append").saveAsTable(
                f"{control_lakehouse}.journal_execution_log"
            )
        except Exception:
            pass
        logger.info("Result: %s", json.dumps(result, indent=2, default=str))


main()
