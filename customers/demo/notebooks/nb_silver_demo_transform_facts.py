# Fabric Notebook: Silver Transform — Fact Staging (Demo Sales Corp)
# ============================================================================
# Description : Joins order_headers + order_lines in silver to produce a
#               denormalised fact staging table ready for gold consumption.
# Layer       : Silver
# Pattern     : Transform + merge (fact staging)
# Customer    : cust-demo-001
# Source      : lh_demo_bronze.bronze_order_headers, bronze_order_lines
# Target      : lh_demo_silver.silver_fact_sales_staging
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
bronze_lakehouse = "lh_demo_bronze"
silver_lakehouse = "lh_demo_silver"
transformation_version = "1.0.0"

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import re
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from delta.tables import DeltaTable

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("silver_fact_staging")

spark = SparkSession.builder.getOrCreate()
transformed_at = datetime.now(timezone.utc).isoformat()

# ---------------------------------------------------------------------------
# Column normalisation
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

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    target_table = f"{silver_lakehouse}.silver_fact_sales_staging"
    result = {"status": "success", "target": target_table}

    try:
        # Read bronze sources
        headers_raw = spark.table(f"{bronze_lakehouse}.bronze_order_headers")
        lines_raw = spark.table(f"{bronze_lakehouse}.bronze_order_lines")

        headers = normalise_columns(headers_raw)
        lines = normalise_columns(lines_raw)

        logger.info("Headers: %d rows, Lines: %d rows", headers.count(), lines.count())

        # Deduplicate headers: latest per order_id
        h_win = Window.partitionBy("order_id").orderBy(F.col("_ingested_at").desc())
        headers = headers.withColumn("_rn", F.row_number().over(h_win)).filter(F.col("_rn") == 1).drop("_rn")

        # Deduplicate lines: latest per order_id + line_number
        l_win = Window.partitionBy("order_id", "line_number").orderBy(F.col("_ingested_at").desc())
        lines = lines.withColumn("_rn", F.row_number().over(l_win)).filter(F.col("_rn") == 1).drop("_rn")

        # Select header columns needed for the fact
        headers_slim = headers.select(
            F.col("order_id"),
            F.col("order_date"),
            F.col("customer_id"),
            F.col("store_id"),
            F.col("employee_id"),
            F.col("order_status"),
        )

        # Join lines to headers
        staging = lines.join(headers_slim, on="order_id", how="inner")

        # Cleanse and compute
        staging = (
            staging
            .withColumn("quantity", F.coalesce(F.col("quantity"), F.lit(0)))
            .withColumn("unit_price", F.coalesce(F.col("unit_price"), F.lit(0.0)))
            .withColumn("discount_pct", F.coalesce(F.col("discount_pct"), F.lit(0.0)))
            .withColumn("tax_amount", F.coalesce(F.col("tax_amount"), F.lit(0.0)))
            .withColumn("order_date", F.to_date(F.col("order_date")))
            # Derived measures
            .withColumn("line_total", F.col("quantity") * F.col("unit_price"))
            .withColumn("discount_amount", F.col("line_total") * F.col("discount_pct"))
            .withColumn("net_amount", F.col("line_total") - F.col("discount_amount"))
            .withColumn("gross_amount", F.col("net_amount") + F.col("tax_amount"))
            # Metadata
            .withColumn("_transformation_version", F.lit(transformation_version))
            .withColumn("_transformed_at", F.lit(transformed_at).cast("timestamp"))
        )

        # Validate grain: no duplicates at order_id + line_number
        grain_cols = ["order_id", "line_number"]
        dup_count = staging.groupBy(*grain_cols).count().filter(F.col("count") > 1).count()
        if dup_count > 0:
            raise ValueError(f"Grain violation in staging: {dup_count} duplicate groups at {grain_cols}")
        logger.info("Grain validation passed")

        # Write staging (merge on grain columns)
        try:
            target = DeltaTable.forName(spark, target_table)
            merge_cond = " AND ".join([f"t.{c} = s.{c}" for c in grain_cols])
            update_set = {c: f"s.{c}" for c in staging.columns if c not in grain_cols}
            insert_vals = {c: f"s.{c}" for c in staging.columns}
            (
                target.alias("t")
                .merge(staging.alias("s"), merge_cond)
                .whenMatchedUpdate(set=update_set)
                .whenNotMatchedInsert(values=insert_vals)
                .execute()
            )
        except Exception:
            staging.write.format("delta").mode("overwrite").saveAsTable(target_table)

        landed = spark.table(target_table).count()
        result["landed_rows"] = landed
        logger.info("Fact staging complete: %d rows", landed)

    except Exception as exc:
        logger.error("Fact staging failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise
    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
