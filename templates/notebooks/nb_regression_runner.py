# Databricks/Fabric Notebook: Regression Test Runner
# ============================================================================
# Description : Parameterized regression runner that compares current data
#               against stored baselines for a list of entities. Produces a
#               summary DataFrame with per-metric deviation classifications
#               and writes results to the Control Metadata Lakehouse.
# Layer       : Validation (cross-layer)
# Pattern     : Baseline comparison / regression detection
# Version     : 2.0.0
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters (set by orchestrator or notebook widgets)
# ---------------------------------------------------------------------------
project_id = "PRJ-2026-001"                    # project identifier
customer_id = "contoso"                         # customer identifier for isolation
baseline_ref = ""                               # path or table prefix for baseline data
entities = ""                                   # comma-separated entity list, e.g. "silver.orders,silver.dim_customer,gold.fact_sales"
comparison_mode = "full"                        # "full" = compare all rows; "sample" = compare a random sample
sample_fraction = 0.1                           # fraction of rows to sample when comparison_mode = "sample"
deviation_tolerance_pct = 5.0                   # default tolerance percentage for classifying deviations
control_lakehouse = ""                          # control metadata lakehouse; empty = derived from customer_id

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import uuid
import json
import hashlib
import time
from datetime import datetime, timezone
from typing import Dict, List, Tuple

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, DoubleType
)
from pyspark.sql.utils import AnalysisException

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("regression_runner")

# ---------------------------------------------------------------------------
# Spark session
# ---------------------------------------------------------------------------
spark = SparkSession.builder.getOrCreate()

# ---------------------------------------------------------------------------
# Resolve runtime values
# ---------------------------------------------------------------------------
run_id = str(uuid.uuid4())
run_timestamp = datetime.now(timezone.utc).isoformat()
resolved_control = control_lakehouse if control_lakehouse else f"lh_{customer_id}_control"
tolerance = float(deviation_tolerance_pct)

entity_list = [e.strip() for e in entities.split(",") if e.strip()]
if not entity_list:
    raise ValueError("Parameter 'entities' must contain at least one entity name")

if not baseline_ref:
    raise ValueError("Parameter 'baseline_ref' must specify the baseline path or table prefix")

logger.info(
    "Starting regression runner | run_id=%s | project=%s | customer=%s | entities=%d | mode=%s",
    run_id, project_id, customer_id, len(entity_list), comparison_mode,
)

# ---------------------------------------------------------------------------
# Result accumulator
# ---------------------------------------------------------------------------
summary_rows: List[Dict] = []
performance_rows: List[Dict] = []


# ---------------------------------------------------------------------------
# Helper: classify a deviation
# ---------------------------------------------------------------------------
def classify_deviation(
    baseline_val: float,
    current_val: float,
    metric_name: str,
) -> Tuple[float, str]:
    """Classify the deviation between baseline and current values.

    Returns a tuple of (deviation_percent, classification) where
    classification is one of: match, acceptable_deviation, regression,
    improvement.

    For metrics where a higher value is worse (e.g., null rates),
    an increase is a regression and a decrease is an improvement.
    For metrics where a higher value is better or neutral (e.g., row counts),
    both directions outside tolerance are classified based on direction.
    """
    if baseline_val == 0.0 and current_val == 0.0:
        return 0.0, "match"

    if baseline_val == 0.0:
        deviation_pct = 100.0
    else:
        deviation_pct = ((current_val - baseline_val) / abs(baseline_val)) * 100.0

    abs_deviation = abs(deviation_pct)

    if abs_deviation <= tolerance:
        return round(deviation_pct, 4), "match"

    worse_when_higher = {"null_rate", "error_rate", "duplicate_rate"}
    is_worse_metric = any(tag in metric_name.lower() for tag in worse_when_higher)

    if is_worse_metric:
        if deviation_pct > 0:
            return round(deviation_pct, 4), "regression"
        else:
            return round(deviation_pct, 4), "improvement"
    else:
        if deviation_pct < -tolerance:
            return round(deviation_pct, 4), "regression"
        elif deviation_pct > tolerance:
            return round(deviation_pct, 4), "improvement"
        else:
            return round(deviation_pct, 4), "acceptable_deviation"


def add_summary_row(entity: str, metric: str, baseline_val: float, current_val: float) -> None:
    """Classify and append a summary row to the accumulator."""
    deviation_pct, classification = classify_deviation(baseline_val, current_val, metric)
    summary_rows.append({
        "entity": entity,
        "metric": metric,
        "baseline_value": round(baseline_val, 6),
        "current_value": round(current_val, 6),
        "deviation_percent": round(deviation_pct, 4),
        "classification": classification,
    })


# ---------------------------------------------------------------------------
# Helper: load entity data
# ---------------------------------------------------------------------------
def load_baseline(entity_name: str) -> DataFrame:
    """Load baseline data from the specified reference location."""
    table_ref = f"{baseline_ref}.{entity_name.replace('.', '_')}"
    logger.info("Loading baseline from: %s", table_ref)
    return spark.table(table_ref)


def load_current(entity_name: str) -> DataFrame:
    """Load current data from the active lakehouse."""
    logger.info("Loading current data from: %s", entity_name)
    return spark.table(entity_name)


def maybe_sample(df: DataFrame) -> DataFrame:
    """Apply sampling if comparison_mode is 'sample'."""
    if comparison_mode == "sample":
        fraction = float(sample_fraction)
        logger.info("Sampling %.1f%% of data for comparison", fraction * 100)
        return df.sample(withReplacement=False, fraction=fraction, seed=42)
    return df


# ---------------------------------------------------------------------------
# Comparison: row counts
# ---------------------------------------------------------------------------
def compare_row_counts(entity: str, current_df: DataFrame, baseline_df: DataFrame) -> None:
    """Compare row counts between current and baseline."""
    current_count = float(current_df.count())
    baseline_count = float(baseline_df.count())
    add_summary_row(entity, "row_count", baseline_count, current_count)


# ---------------------------------------------------------------------------
# Comparison: column schemas
# ---------------------------------------------------------------------------
def compare_column_schemas(entity: str, current_df: DataFrame, baseline_df: DataFrame) -> None:
    """Compare column counts and detect schema differences."""
    current_col_count = float(len(current_df.columns))
    baseline_col_count = float(len(baseline_df.columns))
    add_summary_row(entity, "column_count", baseline_col_count, current_col_count)

    current_cols = set(current_df.columns)
    baseline_cols = set(baseline_df.columns)
    added = current_cols - baseline_cols
    removed = baseline_cols - current_cols

    added_count = float(len(added))
    removed_count = float(len(removed))

    if added_count > 0:
        add_summary_row(entity, "columns_added", 0.0, added_count)
    if removed_count > 0:
        add_summary_row(entity, "columns_removed", 0.0, removed_count)


# ---------------------------------------------------------------------------
# Comparison: null rates
# ---------------------------------------------------------------------------
def compare_null_rates(entity: str, current_df: DataFrame, baseline_df: DataFrame) -> None:
    """Compare per-column null rates between current and baseline."""
    common_columns = sorted(set(current_df.columns) & set(baseline_df.columns))
    current_count = current_df.count()
    baseline_count = baseline_df.count()

    if current_count == 0 or baseline_count == 0:
        return

    for col_name in common_columns:
        current_nulls = current_df.where(F.col(col_name).isNull()).count()
        baseline_nulls = baseline_df.where(F.col(col_name).isNull()).count()

        current_rate = (current_nulls / current_count) * 100.0
        baseline_rate = (baseline_nulls / baseline_count) * 100.0

        add_summary_row(entity, f"null_rate_{col_name}", baseline_rate, current_rate)


# ---------------------------------------------------------------------------
# Comparison: key distributions
# ---------------------------------------------------------------------------
def compare_key_distributions(entity: str, current_df: DataFrame, baseline_df: DataFrame) -> None:
    """Compare the distribution of values in the first column (assumed primary key)
    by checking distinct counts and top-N frequency distributions."""
    common_columns = sorted(set(current_df.columns) & set(baseline_df.columns))
    if not common_columns:
        return

    key_col = common_columns[0]

    current_distinct = float(current_df.select(key_col).distinct().count())
    baseline_distinct = float(baseline_df.select(key_col).distinct().count())
    add_summary_row(entity, f"distinct_count_{key_col}", baseline_distinct, current_distinct)

    current_dup_count = float(
        current_df.groupBy(key_col).count().where(F.col("count") > 1).count()
    )
    baseline_dup_count = float(
        baseline_df.groupBy(key_col).count().where(F.col("count") > 1).count()
    )
    add_summary_row(entity, f"duplicate_keys_{key_col}", baseline_dup_count, current_dup_count)


# ---------------------------------------------------------------------------
# Comparison: checksums
# ---------------------------------------------------------------------------
def compare_checksums(entity: str, current_df: DataFrame, baseline_df: DataFrame) -> None:
    """Compute a row-order-independent checksum for each DataFrame by hashing
    all column values concatenated, then summing the hash values."""
    common_columns = sorted(set(current_df.columns) & set(baseline_df.columns))
    if not common_columns:
        return

    def compute_checksum(df: DataFrame, cols: List[str]) -> float:
        concat_expr = F.concat_ws("|", *[F.coalesce(F.col(c).cast("string"), F.lit("__NULL__")) for c in cols])
        hash_df = df.withColumn("_row_hash", F.abs(F.hash(concat_expr)))
        result = hash_df.agg(F.sum("_row_hash").alias("checksum")).collect()[0]["checksum"]
        return float(result) if result is not None else 0.0

    current_checksum = compute_checksum(current_df, common_columns)
    baseline_checksum = compute_checksum(baseline_df, common_columns)
    add_summary_row(entity, "data_checksum", baseline_checksum, current_checksum)


# ---------------------------------------------------------------------------
# Run all comparisons for a single entity
# ---------------------------------------------------------------------------
def run_entity_regression(entity_name: str) -> None:
    """Execute all regression comparisons for one entity."""
    logger.info("=" * 60)
    logger.info("Processing entity: %s", entity_name)

    start_time = time.time()

    try:
        baseline_df = load_baseline(entity_name)
        current_df = load_current(entity_name)

        baseline_df = maybe_sample(baseline_df)
        current_df_sampled = maybe_sample(current_df) if comparison_mode == "sample" else current_df

        load_time = time.time()
        performance_rows.append({
            "entity": entity_name,
            "operation": "data_load",
            "duration_seconds": round(load_time - start_time, 2),
        })

        compare_row_counts(entity_name, current_df, baseline_df)
        row_count_time = time.time()
        performance_rows.append({
            "entity": entity_name,
            "operation": "row_count_comparison",
            "duration_seconds": round(row_count_time - load_time, 2),
        })

        compare_column_schemas(entity_name, current_df, baseline_df)

        compare_null_rates(entity_name, current_df_sampled, baseline_df)
        null_rate_time = time.time()
        performance_rows.append({
            "entity": entity_name,
            "operation": "null_rate_comparison",
            "duration_seconds": round(null_rate_time - row_count_time, 2),
        })

        compare_key_distributions(entity_name, current_df_sampled, baseline_df)
        key_dist_time = time.time()
        performance_rows.append({
            "entity": entity_name,
            "operation": "key_distribution_comparison",
            "duration_seconds": round(key_dist_time - null_rate_time, 2),
        })

        compare_checksums(entity_name, current_df_sampled, baseline_df)
        checksum_time = time.time()
        performance_rows.append({
            "entity": entity_name,
            "operation": "checksum_comparison",
            "duration_seconds": round(checksum_time - key_dist_time, 2),
        })

        total_time = time.time() - start_time
        performance_rows.append({
            "entity": entity_name,
            "operation": "total_entity_comparison",
            "duration_seconds": round(total_time, 2),
        })

        logger.info("Entity %s completed in %.2f seconds", entity_name, total_time)

    except AnalysisException as exc:
        logger.error("Failed to compare entity %s: %s", entity_name, exc)
        add_summary_row(entity_name, "availability", 1.0, 0.0)

    except Exception as exc:
        logger.error("Unexpected error comparing entity %s: %s", entity_name, exc)
        add_summary_row(entity_name, "availability", 1.0, 0.0)


# ---------------------------------------------------------------------------
# Build summary DataFrame
# ---------------------------------------------------------------------------
def build_summary_dataframe() -> DataFrame:
    """Build the summary DataFrame from accumulated results."""
    schema = StructType([
        StructField("entity", StringType(), False),
        StructField("metric", StringType(), False),
        StructField("baseline_value", DoubleType(), False),
        StructField("current_value", DoubleType(), False),
        StructField("deviation_percent", DoubleType(), False),
        StructField("classification", StringType(), False),
    ])
    return spark.createDataFrame(summary_rows, schema)


# ---------------------------------------------------------------------------
# Write results to Control Metadata Lakehouse
# ---------------------------------------------------------------------------
def write_regression_results(summary_df: DataFrame) -> None:
    """Write the regression summary to the control metadata lakehouse."""
    results_table = f"{resolved_control}.regression_comparison_results"

    output_df = (
        summary_df
        .withColumn("run_id", F.lit(run_id))
        .withColumn("request_id", F.lit(project_id))
        .withColumn("customer_id", F.lit(customer_id))
        .withColumn("baseline_ref", F.lit(baseline_ref))
        .withColumn("executed_at", F.lit(run_timestamp).cast("timestamp"))
        .withColumn("comparison_mode", F.lit(comparison_mode))
    )

    logger.info("Writing %d comparison rows to %s", output_df.count(), results_table)
    (
        output_df.write.format("delta")
        .mode("append")
        .saveAsTable(results_table)
    )

    run_log_table = f"{resolved_control}.regression_run_log"
    match_count = summary_df.where(F.col("classification") == "match").count()
    acceptable_count = summary_df.where(F.col("classification") == "acceptable_deviation").count()
    regression_count = summary_df.where(F.col("classification") == "regression").count()
    improvement_count = summary_df.where(F.col("classification") == "improvement").count()
    total_metrics = summary_df.count()

    if regression_count > 0:
        overall_result = "fail"
    elif acceptable_count > 0 or improvement_count > 0:
        overall_result = "pass_with_deviations"
    else:
        overall_result = "pass"

    total_duration = sum(
        p["duration_seconds"]
        for p in performance_rows
        if p["operation"] == "total_entity_comparison"
    )

    run_log_data = [{
        "run_id": run_id,
        "request_id": project_id,
        "customer_id": customer_id,
        "baseline_ref": baseline_ref,
        "executed_at": run_timestamp,
        "entities_compared": len(entity_list),
        "overall_result": overall_result,
        "duration_seconds": int(total_duration),
        "total_metrics": int(total_metrics),
        "match_count": int(match_count),
        "acceptable_deviation_count": int(acceptable_count),
        "regression_count": int(regression_count),
        "improvement_count": int(improvement_count),
    }]

    run_log_df = spark.createDataFrame(run_log_data)
    logger.info("Writing run log to %s", run_log_table)
    (
        run_log_df.write.format("delta")
        .mode("append")
        .saveAsTable(run_log_table)
    )

    return overall_result


# ---------------------------------------------------------------------------
# Print summary report
# ---------------------------------------------------------------------------
def print_summary_report(summary_df: DataFrame, overall_result: str) -> None:
    """Print a human-readable summary report to the notebook output."""
    total = summary_df.count()
    match_count = summary_df.where(F.col("classification") == "match").count()
    acceptable_count = summary_df.where(F.col("classification") == "acceptable_deviation").count()
    regression_count = summary_df.where(F.col("classification") == "regression").count()
    improvement_count = summary_df.where(F.col("classification") == "improvement").count()

    print("=" * 70)
    print("REGRESSION TEST SUMMARY")
    print("=" * 70)
    print(f"Run ID:            {run_id}")
    print(f"Project:           {project_id}")
    print(f"Customer:          {customer_id}")
    print(f"Baseline:          {baseline_ref}")
    print(f"Comparison Mode:   {comparison_mode}")
    print(f"Tolerance:         {tolerance}%")
    print(f"Entities Compared: {len(entity_list)}")
    print(f"Total Metrics:     {total}")
    print("-" * 70)
    print(f"  Match:                 {match_count:>6} ({match_count/total*100:.1f}%)" if total > 0 else "  Match: 0")
    print(f"  Acceptable Deviation:  {acceptable_count:>6} ({acceptable_count/total*100:.1f}%)" if total > 0 else "  Acceptable Deviation: 0")
    print(f"  Regression:            {regression_count:>6} ({regression_count/total*100:.1f}%)" if total > 0 else "  Regression: 0")
    print(f"  Improvement:           {improvement_count:>6} ({improvement_count/total*100:.1f}%)" if total > 0 else "  Improvement: 0")
    print("-" * 70)
    print(f"OVERALL RESULT: {overall_result.upper()}")
    print("=" * 70)

    if regression_count > 0:
        print("\nREGRESSIONS DETECTED:")
        print("-" * 70)
        regressions = (
            summary_df
            .where(F.col("classification") == "regression")
            .orderBy("entity", "metric")
            .collect()
        )
        for row in regressions:
            print(
                f"  {row['entity']:>30} | {row['metric']:<30} | "
                f"baseline={row['baseline_value']:.4f} -> current={row['current_value']:.4f} "
                f"({row['deviation_percent']:+.2f}%)"
            )
        print()

    if improvement_count > 0:
        print("\nIMPROVEMENTS DETECTED:")
        print("-" * 70)
        improvements = (
            summary_df
            .where(F.col("classification") == "improvement")
            .orderBy("entity", "metric")
            .collect()
        )
        for row in improvements:
            print(
                f"  {row['entity']:>30} | {row['metric']:<30} | "
                f"baseline={row['baseline_value']:.4f} -> current={row['current_value']:.4f} "
                f"({row['deviation_percent']:+.2f}%)"
            )
        print()

    print("\nPERFORMANCE SUMMARY:")
    print("-" * 70)
    for perf in performance_rows:
        if perf["operation"] == "total_entity_comparison":
            print(f"  {perf['entity']:>30} | total: {perf['duration_seconds']:.2f}s")

    total_duration = sum(
        p["duration_seconds"]
        for p in performance_rows
        if p["operation"] == "total_entity_comparison"
    )
    print(f"  {'TOTAL':>30} | {total_duration:.2f}s")
    print("=" * 70)


# ---------------------------------------------------------------------------
# Main execution
# ---------------------------------------------------------------------------
def main() -> None:
    result = {
        "status": "success",
        "run_id": run_id,
        "project_id": project_id,
        "customer_id": customer_id,
    }

    try:
        for entity_name in entity_list:
            run_entity_regression(entity_name)

        summary_df = build_summary_dataframe()

        overall_result = write_regression_results(summary_df)

        print_summary_report(summary_df, overall_result)

        result["overall_result"] = overall_result
        result["total_metrics"] = len(summary_rows)
        result["entities_compared"] = len(entity_list)

        regression_count = sum(1 for r in summary_rows if r["classification"] == "regression")
        if regression_count > 0:
            result["status"] = "regressions_detected"
            logger.warning(
                "Regression run completed with %d regression(s) detected", regression_count
            )
        else:
            logger.info("Regression run completed successfully with no regressions")

    except AnalysisException as exc:
        logger.error("Spark analysis error during regression run: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    except Exception as exc:
        logger.error("Unexpected error during regression run: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
