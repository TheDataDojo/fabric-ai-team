# Fabric Notebook: Gold Dimension Builder (Parameterised)
# ============================================================================
# Description : Constructs gold-layer dimension tables from silver. Generates
#               bigint surrogate keys, inserts unknown-member rows, validates
#               key integrity. Handles SCD1 and SCD2 source dimensions.
# Layer       : Gold (presentation / consumption)
# Pattern     : Dimension build with SK generation + unknown member
# policy_ref  : policies/surrogate-key-strategy.md (R1-R6)
# policy_ref  : policies/naming-standards.md
# policy_ref  : policies/approval-matrix.md Section 2.1 (gold = mandatory approval)
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
silver_lakehouse = "lh_{customer}_silver"
gold_lakehouse = "lh_{customer}_gold"
control_lakehouse = "lh_control_{project_id}"
dim_name = "dim_customer"                       # target dimension name
customer_id = ""
environment = "dev"
approval_token = ""                             # MANDATORY — passed by orchestrator

# ---------------------------------------------------------------------------
# Execution Guard — HARD GATE (policies/execution-gating.md)
# ---------------------------------------------------------------------------
from lib_execution_guard import ExecutionGuard

# Conformed dimensions are critical; non-conformed are high
_conformed_dims = {"dim_customer", "dim_product", "dim_store", "dim_date"}
_operation = "gold_conformed_dim_write" if dim_name in _conformed_dims else "gold_dim_write"

_guard = ExecutionGuard(
    control_lakehouse=control_lakehouse,
    operation=_operation,
    artifact_name=f"nb_gold_{dim_name}_build",
    environment=environment,
    customer_id=customer_id,
    approval_token=approval_token,
)
_guard.enforce()

# ---------------------------------------------------------------------------
# Dimension registry — one entry per dimension
# ---------------------------------------------------------------------------
DIM_REGISTRY = {
    "dim_customer": {
        "silver_source": "customers_scd2",
        "natural_key": ["customer_id"],
        "surrogate_key": "customer_key",
        "scd_type": 2,
        "select_columns": [
            "customer_id", "name", "email", "segment", "region",
            "city", "state", "country", "created_date",
            "_valid_from", "_valid_to", "_is_current", "_change_hash",
        ],
        "enrichments": {
            "full_name_from": None,  # already has 'name'
        },
        "unknown_member_overrides": {
            "customer_id": "UNKNOWN",
            "name": "Unknown Customer",
            "segment": "Unknown",
            "region": "Unknown",
            "city": "Unknown",
            "state": "Unknown",
            "country": "ZZ",
            "_is_current": True,
        },
    },
    "dim_product": {
        "silver_source": "products",
        "natural_key": ["product_id"],
        "surrogate_key": "product_key",
        "scd_type": 1,
        "select_columns": [
            "product_id", "name", "category", "subcategory",
            "brand", "unit_cost", "list_price", "status",
        ],
        "unknown_member_overrides": {
            "product_id": "UNKNOWN",
            "name": "Unknown Product",
            "category": "Unknown",
            "subcategory": "Unknown",
            "brand": "Unknown",
            "status": "Unknown",
        },
    },
    "dim_store": {
        "silver_source": "stores",
        "natural_key": ["store_id"],
        "surrogate_key": "store_key",
        "scd_type": 1,
        "select_columns": [
            "store_id", "store_name", "store_type", "address",
            "city", "state", "country", "region", "open_date",
        ],
        "unknown_member_overrides": {
            "store_id": "UNKNOWN",
            "store_name": "Unknown Store",
            "store_type": "Unknown",
            "city": "Unknown",
            "state": "Unknown",
            "country": "ZZ",
            "region": "Unknown",
        },
    },
    "dim_employee": {
        "silver_source": "employees",
        "natural_key": ["employee_id"],
        "surrogate_key": "employee_key",
        "scd_type": 1,
        "select_columns": [
            "employee_id", "name", "role", "department",
            "hire_date", "manager_id", "status",
        ],
        "unknown_member_overrides": {
            "employee_id": "UNKNOWN",
            "name": "Unknown Employee",
            "role": "Unknown",
            "department": "Unknown",
            "status": "Unknown",
        },
    },
}

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
import uuid
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from pyspark.sql.types import StringType, LongType

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("gold_dim_builder")

spark = SparkSession.builder.getOrCreate()
run_id = str(uuid.uuid4())
loaded_at = datetime.now(timezone.utc).isoformat()

dim_config = DIM_REGISTRY[dim_name]
bk_cols = dim_config["natural_key"]
sk_col = dim_config["surrogate_key"]

logger.info("Gold dim build | dim=%s | source=%s | sk=%s | run=%s",
            dim_name, dim_config["silver_source"], sk_col, run_id)

# ---------------------------------------------------------------------------
# Read silver
# ---------------------------------------------------------------------------

def read_silver() -> DataFrame:
    silver_table = f"{silver_lakehouse}.{dim_config['silver_source']}"
    logger.info("Reading %s", silver_table)
    df = spark.table(silver_table)

    # Select contracted columns (ignore extra)
    available = [c for c in dim_config["select_columns"] if c in df.columns]
    df = df.select(*available)

    # For SCD2 dimensions, keep ALL versions (current + historical)
    # For SCD1 dimensions, keep current only (or all if no _is_current)
    if dim_config["scd_type"] == 1 and "_is_current" in df.columns:
        df = df.filter(F.col("_is_current") == True)

    return df

# ---------------------------------------------------------------------------
# Business enrichments
# ---------------------------------------------------------------------------

def apply_enrichments(df: DataFrame) -> DataFrame:
    # Country codes to uppercase
    if "country" in df.columns:
        df = df.withColumn("country", F.upper(F.trim(F.col("country"))))

    # Full name concatenation if needed
    if "first_name" in df.columns and "last_name" in df.columns:
        df = df.withColumn("full_name", F.concat_ws(" ", F.col("first_name"), F.col("last_name")))

    # Audit columns per naming standards
    df = df.withColumn("_loaded_datetime", F.lit(loaded_at).cast("timestamp"))
    df = df.withColumn("_source_system", F.lit("silver"))
    return df

# ---------------------------------------------------------------------------
# Surrogate key generation — bigint via row_number (SK policy R1, R2)
# ---------------------------------------------------------------------------

def generate_surrogate_key(df: DataFrame) -> DataFrame:
    """Generate bigint surrogate key via deterministic row_number.
    Hash columns are NOT used as keys (SK policy R3, R4)."""
    order_cols = bk_cols.copy()
    if "_valid_from" in df.columns:
        order_cols.append("_valid_from")
    w = Window.orderBy(*[F.col(c) for c in order_cols])
    df = df.withColumn(sk_col, F.row_number().over(w).cast("bigint"))
    logger.info("Generated bigint SK '%s' for %d rows", sk_col, df.count())
    return df

# ---------------------------------------------------------------------------
# Unknown member row (SK policy R5: key = -1)
# ---------------------------------------------------------------------------

def build_unknown_member(df: DataFrame) -> DataFrame:
    overrides = dim_config.get("unknown_member_overrides", {})
    values = {}
    for field in df.schema.fields:
        if field.name == sk_col:
            values[field.name] = -1
        elif field.name in overrides:
            values[field.name] = overrides[field.name]
        elif isinstance(field.dataType, StringType):
            values[field.name] = "Unknown"
        else:
            values[field.name] = None

    unknown_row = spark.createDataFrame([values], schema=df.schema)
    logger.info("Built unknown member row (key = -1)")
    return df.unionByName(unknown_row)

# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate(df: DataFrame) -> dict:
    checks = {}
    total = df.count()
    distinct_sk = df.select(sk_col).distinct().count()
    checks["total_rows"] = total
    checks["distinct_sk"] = distinct_sk

    if distinct_sk != total:
        raise ValueError(f"SK uniqueness violation: {total} rows, {distinct_sk} distinct keys")
    logger.info("SK uniqueness validated: %d/%d", distinct_sk, total)

    # Null business keys (excluding unknown member)
    non_unknown = df.filter(F.col(sk_col) != -1)
    for bk in bk_cols:
        null_count = non_unknown.filter(F.col(bk).isNull()).count()
        checks[f"null_{bk}"] = null_count
        if null_count > 0:
            raise ValueError(f"Null business key in '{bk}': {null_count} rows")

    # Unknown member exists
    unknown_count = df.filter(F.col(sk_col) == -1).count()
    if unknown_count != 1:
        raise ValueError(f"Unknown member missing or duplicated: found {unknown_count}")
    checks["unknown_member"] = True

    logger.info("All dimension validations passed")
    return checks

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    target_table = f"{gold_lakehouse}.{dim_name}"
    result = {"status": "success", "dimension": dim_name, "run_id": run_id}

    try:
        df = read_silver()
        logger.info("Silver rows: %d", df.count())

        df = apply_enrichments(df)
        df = generate_surrogate_key(df)
        df = build_unknown_member(df)

        checks = validate(df)

        logger.info("Writing %s (overwrite)", target_table)
        df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(target_table)

        landed = spark.table(target_table).count()
        logger.info("Landed: %d rows", landed)
        result["validations"] = checks
        result["landed_rows"] = landed

    except Exception as exc:
        logger.error("Dimension build failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        # Journal
        try:
            journal = {
                "run_id": run_id,
                "artifact_name": f"nb_gold_{dim_name}_build",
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
