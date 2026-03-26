# Databricks/Fabric Notebook: Bronze Incremental (Watermark) Ingestion
# ============================================================================
# Description : Incremental ingestion using a high-watermark column. Only new
#               or updated rows (watermark > last known value) are appended to
#               the bronze delta table.
# Layer       : Bronze (raw)
# Pattern     : Incremental append with watermark tracking
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
source_system = "erp"
source_table = "dbo.orders"
bronze_lakehouse = "bronze"
watermark_column = "modified_date"             # column used for change detection
last_watermark_value = "1900-01-01T00:00:00"   # seed value on first run
jdbc_url = ""
jdbc_user = ""
jdbc_password = ""
watermark_tracking_table = "bronze._watermark_tracking"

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
from delta.tables import DeltaTable

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("bronze_incremental_ingest")

# ---------------------------------------------------------------------------
# Spark session
# ---------------------------------------------------------------------------
spark = SparkSession.builder.getOrCreate()

batch_id = str(uuid.uuid4())
ingested_at = datetime.now(timezone.utc).isoformat()

logger.info(
    "Starting incremental ingest | source=%s.%s | watermark_col=%s | last_value=%s | batch=%s",
    source_system, source_table, watermark_column, last_watermark_value, batch_id,
)

# ---------------------------------------------------------------------------
# Resolve last watermark from tracking table (if available)
# ---------------------------------------------------------------------------

def resolve_watermark(spark: SparkSession) -> str:
    """Return the most recent watermark from the tracking table, falling back to the parameter."""
    try:
        row = (
            spark.table(watermark_tracking_table)
            .filter(
                (F.col("source_system") == source_system)
                & (F.col("source_table") == source_table)
            )
            .orderBy(F.col("watermark_value").desc())
            .limit(1)
            .collect()
        )
        if row:
            tracked = str(row[0]["watermark_value"])
            logger.info("Resolved watermark from tracking table: %s", tracked)
            return tracked
    except AnalysisException:
        logger.info("Watermark tracking table does not exist yet; using parameter value")
    return last_watermark_value

# ---------------------------------------------------------------------------
# Read incremental slice from source
# ---------------------------------------------------------------------------

def read_incremental(spark: SparkSession, effective_watermark: str) -> DataFrame:
    predicate = f"{watermark_column} > '{effective_watermark}'"
    logger.info("Reading source with predicate: %s", predicate)
    df = (
        spark.read.format("jdbc")
        .option("url", jdbc_url)
        .option("dbtable", f"(SELECT * FROM {source_table} WHERE {predicate}) sub")
        .option("user", jdbc_user)
        .option("password", jdbc_password)
        .option("fetchsize", "10000")
        .load()
    )
    return df

# ---------------------------------------------------------------------------
# Add metadata
# ---------------------------------------------------------------------------

def add_metadata(df: DataFrame) -> DataFrame:
    return (
        df.withColumn("_source_system", F.lit(source_system))
        .withColumn("_source_table", F.lit(source_table))
        .withColumn("_ingested_at", F.lit(ingested_at).cast("timestamp"))
        .withColumn("_batch_id", F.lit(batch_id))
    )

# ---------------------------------------------------------------------------
# Update watermark tracking
# ---------------------------------------------------------------------------

def update_watermark(spark: SparkSession, new_watermark: str) -> None:
    """Upsert the new high-watermark value into the tracking table."""
    logger.info("Updating watermark to %s", new_watermark)
    tracking_row = spark.createDataFrame(
        [(source_system, source_table, watermark_column, new_watermark, ingested_at, batch_id)],
        ["source_system", "source_table", "watermark_column", "watermark_value", "updated_at", "batch_id"],
    )
    try:
        target = DeltaTable.forName(spark, watermark_tracking_table)
        (
            target.alias("t")
            .merge(
                tracking_row.alias("s"),
                "t.source_system = s.source_system AND t.source_table = s.source_table",
            )
            .whenMatchedUpdateAll()
            .whenNotMatchedInsertAll()
            .execute()
        )
    except AnalysisException:
        logger.info("Creating watermark tracking table %s", watermark_tracking_table)
        tracking_row.write.format("delta").mode("overwrite").saveAsTable(watermark_tracking_table)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    target_table = f"{bronze_lakehouse}.{source_table.replace('.', '_')}"
    result = {"status": "success", "batch_id": batch_id, "target_table": target_table}

    try:
        effective_watermark = resolve_watermark(spark)

        # Extract
        inc_df = read_incremental(spark, effective_watermark)
        inc_count = inc_df.count()
        logger.info("Incremental row count: %d", inc_count)

        if inc_count == 0:
            logger.info("No new rows detected; skipping write")
            result["rows_ingested"] = 0
            return

        # Compute new watermark before enrichment
        new_watermark = str(inc_df.agg(F.max(F.col(watermark_column))).collect()[0][0])

        # Enrich and append
        enriched_df = add_metadata(inc_df)
        logger.info("Appending %d rows to %s", inc_count, target_table)
        enriched_df.write.format("delta").mode("append").saveAsTable(target_table)

        # Validate
        landed_count = (
            spark.table(target_table)
            .filter(F.col("_batch_id") == batch_id)
            .count()
        )
        if landed_count != inc_count:
            raise ValueError(f"Row count mismatch: expected={inc_count}, landed={landed_count}")
        logger.info("Validation passed: %d rows landed", landed_count)

        # Update watermark
        update_watermark(spark, new_watermark)

        result["rows_ingested"] = landed_count
        result["new_watermark"] = new_watermark

    except Exception as exc:
        logger.error("Incremental ingest failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
