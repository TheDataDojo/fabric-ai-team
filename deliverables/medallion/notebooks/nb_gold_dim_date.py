# Fabric Notebook: Gold Dimension — Date (Generated)
# ============================================================================
# Description : Generates a conformed date dimension covering a configurable
#               date range. No bronze/silver source — purely computed.
# Layer       : Gold (presentation / consumption)
# Pattern     : Generated conformed dimension
# policy_ref  : policies/surrogate-key-strategy.md R6 (date_key = int YYYYMMDD)
# policy_ref  : templates/models/dim_date.yaml
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
gold_lakehouse = "lh_{customer}_gold"
control_lakehouse = "lh_control_{project_id}"
start_date = "2020-01-01"
end_date = "2030-12-31"
fiscal_year_start_month = 7                     # July = start of fiscal year
customer_id = ""
environment = "dev"
approval_token = ""                             # MANDATORY — passed by orchestrator

# ---------------------------------------------------------------------------
# Execution Guard — HARD GATE (policies/execution-gating.md)
# dim_date is a conformed dimension → critical impact
# ---------------------------------------------------------------------------
from lib_execution_guard import ExecutionGuard

_guard = ExecutionGuard(
    control_lakehouse=control_lakehouse,
    operation="gold_conformed_dim_write",
    artifact_name="nb_gold_dim_date",
    environment=environment,
    customer_id=customer_id,
    approval_token=approval_token,
)
_guard.enforce()

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
import uuid
from datetime import datetime, timezone

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, DateType

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("gold_dim_date")

spark = SparkSession.builder.getOrCreate()
run_id = str(uuid.uuid4())
loaded_at = datetime.now(timezone.utc).isoformat()

logger.info("dim_date generation | range=%s to %s | fiscal_start_month=%d", start_date, end_date, fiscal_year_start_month)

# ---------------------------------------------------------------------------
# Generate date spine
# ---------------------------------------------------------------------------

def generate_date_spine() -> "DataFrame":
    """Generate one row per day between start_date and end_date."""
    return (
        spark.sql(f"""
            SELECT explode(sequence(
                to_date('{start_date}'),
                to_date('{end_date}'),
                interval 1 day
            )) AS calendar_date
        """)
    )

# ---------------------------------------------------------------------------
# Add calendar attributes
# ---------------------------------------------------------------------------

def add_calendar_columns(df) -> "DataFrame":
    df = df.withColumn("date_key", F.date_format(F.col("calendar_date"), "yyyyMMdd").cast("int"))
    df = df.withColumn("day_of_week", F.dayofweek(F.col("calendar_date")))
    df = df.withColumn("day_name", F.date_format(F.col("calendar_date"), "EEEE"))
    df = df.withColumn("day_of_month", F.dayofmonth(F.col("calendar_date")))
    df = df.withColumn("day_of_year", F.dayofyear(F.col("calendar_date")))
    df = df.withColumn("week_of_year", F.weekofyear(F.col("calendar_date")))
    df = df.withColumn("month_number", F.month(F.col("calendar_date")))
    df = df.withColumn("month_name", F.date_format(F.col("calendar_date"), "MMMM"))
    df = df.withColumn("month_short", F.date_format(F.col("calendar_date"), "MMM"))
    df = df.withColumn("quarter_number", F.quarter(F.col("calendar_date")))
    df = df.withColumn("quarter_name", F.concat(F.lit("Q"), F.quarter(F.col("calendar_date")).cast("string")))
    df = df.withColumn("year_number", F.year(F.col("calendar_date")))
    df = df.withColumn("year_month", F.date_format(F.col("calendar_date"), "yyyy-MM"))
    df = df.withColumn("year_quarter",
        F.concat(F.year(F.col("calendar_date")).cast("string"), F.lit("-Q"), F.quarter(F.col("calendar_date")).cast("string"))
    )
    df = df.withColumn("is_weekend", F.dayofweek(F.col("calendar_date")).isin([1, 7]))
    df = df.withColumn("is_holiday", F.lit(False))  # placeholder — populate from holiday calendar
    return df

# ---------------------------------------------------------------------------
# Add fiscal calendar
# ---------------------------------------------------------------------------

def add_fiscal_columns(df) -> "DataFrame":
    fy_start = fiscal_year_start_month
    df = df.withColumn(
        "fiscal_year",
        F.when(F.month(F.col("calendar_date")) >= fy_start, F.year(F.col("calendar_date")) + 1)
        .otherwise(F.year(F.col("calendar_date")))
    )
    df = df.withColumn(
        "fiscal_month",
        F.when(F.month(F.col("calendar_date")) >= fy_start, F.month(F.col("calendar_date")) - fy_start + 1)
        .otherwise(F.month(F.col("calendar_date")) + 12 - fy_start + 1)
    )
    df = df.withColumn("fiscal_quarter", ((F.col("fiscal_month") - 1) / 3 + 1).cast("int"))
    return df

# ---------------------------------------------------------------------------
# Unknown member row (date_key = 19000101 per convention)
# ---------------------------------------------------------------------------

def add_unknown_member(df) -> "DataFrame":
    unknown = spark.sql("""
        SELECT
            to_date('1900-01-01') as calendar_date,
            19000101 as date_key,
            0 as day_of_week,
            'Unknown' as day_name,
            0 as day_of_month,
            0 as day_of_year,
            0 as week_of_year,
            0 as month_number,
            'Unknown' as month_name,
            'Unk' as month_short,
            0 as quarter_number,
            'Q0' as quarter_name,
            1900 as year_number,
            '1900-00' as year_month,
            '1900-Q0' as year_quarter,
            false as is_weekend,
            false as is_holiday,
            1900 as fiscal_year,
            0 as fiscal_month,
            0 as fiscal_quarter
    """)
    return df.unionByName(unknown)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    target_table = f"{gold_lakehouse}.dim_date"
    result = {"status": "success", "dimension": "dim_date", "run_id": run_id}

    try:
        df = generate_date_spine()
        df = add_calendar_columns(df)
        df = add_fiscal_columns(df)
        df = add_unknown_member(df)

        # Add audit columns
        df = df.withColumn("_loaded_datetime", F.lit(loaded_at).cast("timestamp"))
        df = df.withColumn("_source_system", F.lit("generated"))

        row_count = df.count()
        logger.info("Generated %d date rows (including unknown member)", row_count)

        # Validate date_key uniqueness
        distinct_keys = df.select("date_key").distinct().count()
        if distinct_keys != row_count:
            raise ValueError(f"date_key uniqueness violation: {row_count} rows, {distinct_keys} distinct")

        # Write
        df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(target_table)
        logger.info("Written to %s", target_table)
        result["row_count"] = row_count

    except Exception as exc:
        logger.error("dim_date build failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        logger.info("Result: %s", json.dumps(result, indent=2, default=str))


main()
