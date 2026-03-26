# Databricks/Fabric Notebook: Data Profiling and Quality Assessment
# ============================================================================
# Description : Computes column-level and table-level statistics for any delta
#               table and outputs a structured profiling report as JSON plus a
#               summary DataFrame.
# Layer       : Cross-cutting utility
# Pattern     : Profiling / data quality assessment
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
lakehouse = "bronze"
table_name = "dbo_customers"
profile_output_path = "abfss://profiling@storage.dfs.core.windows.net/reports"

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
import re
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame, Row
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StringType, IntegerType, LongType, DoubleType, FloatType,
    DecimalType, TimestampType, DateType, BooleanType,
)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("data_profiling")

spark = SparkSession.builder.getOrCreate()
profiled_at = datetime.now(timezone.utc).isoformat()

fq_table = f"{lakehouse}.{table_name}"
logger.info("Profiling start | table=%s", fq_table)

# ---------------------------------------------------------------------------
# Type classification helpers
# ---------------------------------------------------------------------------
NUMERIC_TYPES = (IntegerType, LongType, DoubleType, FloatType, DecimalType)
STRING_TYPES = (StringType,)
DATE_TYPES = (TimestampType, DateType)

def is_numeric(field):
    return isinstance(field.dataType, NUMERIC_TYPES)

def is_string(field):
    return isinstance(field.dataType, STRING_TYPES)

# ---------------------------------------------------------------------------
# Table-level statistics
# ---------------------------------------------------------------------------

def table_stats(df: DataFrame) -> dict:
    row_count = df.count()
    col_count = len(df.columns)
    # Approximate size via Spark's logical plan size estimate
    size_bytes = spark.sessionState.executePlan(df._jdf.queryExecution().logical()).optimizedPlan().stats().sizeInBytes() if hasattr(spark, "sessionState") else -1
    stats = {
        "table": fq_table,
        "row_count": row_count,
        "column_count": col_count,
        "profiled_at": profiled_at,
    }
    logger.info("Table stats: rows=%d, cols=%d", row_count, col_count)
    return stats

# ---------------------------------------------------------------------------
# Column-level statistics
# ---------------------------------------------------------------------------

def profile_columns(df: DataFrame) -> list:
    """Compute per-column statistics in a single pass where possible."""
    row_count = df.count()
    results = []

    for field in df.schema.fields:
        col_name = field.name
        logger.info("Profiling column: %s (%s)", col_name, field.dataType.simpleString())
        col_ref = F.col(col_name)

        # Base aggregations every column gets
        agg_exprs = [
            F.count(col_ref).alias("non_null_count"),
            F.sum(F.when(col_ref.isNull(), 1).otherwise(0)).alias("null_count"),
            F.countDistinct(col_ref).alias("distinct_count"),
        ]

        if is_numeric(field):
            agg_exprs.extend([
                F.min(col_ref).alias("min_val"),
                F.max(col_ref).alias("max_val"),
                F.mean(col_ref.cast("double")).alias("mean_val"),
                F.stddev(col_ref.cast("double")).alias("stddev_val"),
            ])

        if is_string(field):
            agg_exprs.extend([
                F.min(F.length(col_ref)).alias("min_length"),
                F.max(F.length(col_ref)).alias("max_length"),
                F.mean(F.length(col_ref).cast("double")).alias("avg_length"),
            ])

        if isinstance(field.dataType, (TimestampType, DateType)):
            agg_exprs.extend([
                F.min(col_ref).alias("min_val"),
                F.max(col_ref).alias("max_val"),
            ])

        agg_row = df.agg(*agg_exprs).collect()[0]

        entry = {
            "column": col_name,
            "data_type": field.dataType.simpleString(),
            "non_null_count": int(agg_row["non_null_count"]),
            "null_count": int(agg_row["null_count"]),
            "null_pct": round(int(agg_row["null_count"]) / row_count * 100, 2) if row_count > 0 else 0.0,
            "distinct_count": int(agg_row["distinct_count"]),
        }

        if is_numeric(field):
            entry["min"] = agg_row["min_val"]
            entry["max"] = agg_row["max_val"]
            entry["mean"] = round(float(agg_row["mean_val"]), 4) if agg_row["mean_val"] is not None else None
            entry["stddev"] = round(float(agg_row["stddev_val"]), 4) if agg_row["stddev_val"] is not None else None

        if is_string(field):
            entry["min_length"] = agg_row["min_length"]
            entry["max_length"] = agg_row["max_length"]
            entry["avg_length"] = round(float(agg_row["avg_length"]), 1) if agg_row["avg_length"] is not None else None
            # Top 5 values by frequency
            top_values = (
                df.filter(col_ref.isNotNull())
                .groupBy(col_name)
                .count()
                .orderBy(F.desc("count"))
                .limit(5)
                .collect()
            )
            entry["top_values"] = [{"value": str(r[col_name]), "count": r["count"]} for r in top_values]
            # Pattern detection
            entry["patterns"] = detect_patterns(df, col_name)

        if isinstance(field.dataType, (TimestampType, DateType)):
            entry["min"] = str(agg_row["min_val"]) if agg_row["min_val"] else None
            entry["max"] = str(agg_row["max_val"]) if agg_row["max_val"] else None

        # Data type inference suggestion
        entry["suggested_type"] = suggest_type(df, field, entry)

        results.append(entry)

    return results

# ---------------------------------------------------------------------------
# Pattern detection for string columns
# ---------------------------------------------------------------------------

def detect_patterns(df: DataFrame, col_name: str, sample_size: int = 1000) -> list:
    """Detect common patterns (email, phone, UUID, date-like) in a sample."""
    sample_values = [
        str(r[col_name])
        for r in df.filter(F.col(col_name).isNotNull()).select(col_name).limit(sample_size).collect()
    ]
    if not sample_values:
        return []

    patterns_found = []
    pattern_checks = {
        "email": r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z]{2,}$",
        "uuid": r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$",
        "phone": r"^\+?[\d\s\-().]{7,20}$",
        "date_iso": r"^\d{4}-\d{2}-\d{2}",
        "numeric_string": r"^-?\d+\.?\d*$",
        "url": r"^https?://",
    }

    for pattern_name, regex in pattern_checks.items():
        match_count = sum(1 for v in sample_values if re.match(regex, v))
        match_pct = round(match_count / len(sample_values) * 100, 1)
        if match_pct > 50:
            patterns_found.append({"pattern": pattern_name, "match_pct": match_pct})

    return patterns_found

# ---------------------------------------------------------------------------
# Data type inference suggestion
# ---------------------------------------------------------------------------

def suggest_type(df: DataFrame, field, entry: dict) -> str:
    """Suggest a potentially better data type based on observed values."""
    if is_string(field):
        if entry.get("patterns"):
            dominant = entry["patterns"][0]["pattern"]
            if dominant == "date_iso":
                return "timestamp"
            if dominant == "numeric_string":
                return "double"
        if entry["distinct_count"] == 2:
            return "boolean"
        if entry.get("max_length") and entry["max_length"] <= 5 and entry["distinct_count"] < 20:
            return "string (consider category/enum)"
    if isinstance(field.dataType, DoubleType) and entry.get("stddev") == 0:
        return "integer"
    return field.dataType.simpleString()

# ---------------------------------------------------------------------------
# Output report
# ---------------------------------------------------------------------------

def write_report(table_info: dict, column_profiles: list) -> None:
    report = {
        "table": table_info,
        "columns": column_profiles,
    }
    report_json = json.dumps(report, indent=2, default=str)

    # Write JSON report
    json_path = f"{profile_output_path}/{table_name}_profile.json"
    logger.info("Writing JSON profile report to %s", json_path)
    spark.sparkContext.parallelize([report_json]).coalesce(1).saveAsTextFile(json_path)

    # Write summary as a delta table
    summary_rows = []
    for col_prof in column_profiles:
        summary_rows.append({
            "table_name": fq_table,
            "column_name": col_prof["column"],
            "data_type": col_prof["data_type"],
            "non_null_count": col_prof["non_null_count"],
            "null_count": col_prof["null_count"],
            "null_pct": col_prof["null_pct"],
            "distinct_count": col_prof["distinct_count"],
            "suggested_type": col_prof["suggested_type"],
            "profiled_at": profiled_at,
        })
    summary_df = spark.createDataFrame(summary_rows)
    summary_table = f"{lakehouse}._profiling_summary"
    logger.info("Writing summary table to %s", summary_table)
    summary_df.write.format("delta").mode("append").saveAsTable(summary_table)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    result = {"status": "success", "table": fq_table}

    try:
        df = spark.table(fq_table)
        logger.info("Loaded table %s with %d columns", fq_table, len(df.columns))

        tbl_stats = table_stats(df)
        col_profiles = profile_columns(df)

        logger.info("Profiling complete: %d columns profiled", len(col_profiles))
        write_report(tbl_stats, col_profiles)

        result["row_count"] = tbl_stats["row_count"]
        result["columns_profiled"] = len(col_profiles)

    except Exception as exc:
        logger.error("Profiling failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2, default=str))


main()
