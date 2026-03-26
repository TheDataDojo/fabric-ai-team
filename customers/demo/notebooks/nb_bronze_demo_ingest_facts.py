# Fabric Notebook: Bronze Fact Ingestion — Demo Sales Corp
# ============================================================================
# Description : Incremental ingestion for order_headers and order_lines from
#               ERP via watermark-based pattern. Appends new/changed rows.
# Layer       : Bronze (raw)
# Pattern     : Incremental extract (watermark-based)
# Customer    : cust-demo-001
# Lakehouse   : lh_demo_bronze
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
source_system = "erp"
bronze_lakehouse = "lh_demo_bronze"
jdbc_url = ""
jdbc_user = ""
jdbc_password = ""
load_timestamp = ""

FACT_ENTITIES = [
    {
        "source_table": "dbo.order_headers",
        "bronze_table": "bronze_order_headers",
        "watermark_column": "modified_date",
    },
    {
        "source_table": "dbo.order_lines",
        "bronze_table": "bronze_order_lines",
        "watermark_column": "modified_date",
    },
]

WATERMARK_TRACKING_TABLE = f"{bronze_lakehouse}._watermark_tracker"

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import uuid
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, TimestampType

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("bronze_fact_ingest")

spark = SparkSession.builder.getOrCreate()
batch_id = str(uuid.uuid4())
ingested_at = load_timestamp if load_timestamp else datetime.now(timezone.utc).isoformat()

logger.info("Bronze fact ingest start | batch=%s | entities=%d", batch_id, len(FACT_ENTITIES))

# ---------------------------------------------------------------------------
# Watermark management
# ---------------------------------------------------------------------------
def get_last_watermark(entity_name: str) -> str:
    try:
        wm_df = spark.table(WATERMARK_TRACKING_TABLE)
        row = wm_df.filter(F.col("entity_name") == entity_name).orderBy(F.col("updated_at").desc()).first()
        if row:
            return row["watermark_value"]
    except Exception:
        logger.info("Watermark tracking table does not exist; will create after first load")
    return "1900-01-01T00:00:00"


def save_watermark(entity_name: str, watermark_value: str) -> None:
    schema = StructType([
        StructField("entity_name", StringType(), False),
        StructField("watermark_value", StringType(), False),
        StructField("updated_at", TimestampType(), False),
    ])
    row_df = spark.createDataFrame(
        [(entity_name, watermark_value, datetime.now(timezone.utc))],
        schema=schema,
    )
    row_df.write.format("delta").mode("append").saveAsTable(WATERMARK_TRACKING_TABLE)
    logger.info("Watermark saved: %s = %s", entity_name, watermark_value)

# ---------------------------------------------------------------------------
# Read incremental from source
# ---------------------------------------------------------------------------
def read_incremental(source_table: str, watermark_col: str, last_watermark: str) -> DataFrame:
    query = f"(SELECT * FROM {source_table} WHERE {watermark_col} > '{last_watermark}') AS incremental_extract"
    logger.info("Reading incremental: %s where %s > %s", source_table, watermark_col, last_watermark)
    return (
        spark.read.format("jdbc")
        .option("url", jdbc_url)
        .option("dbtable", query)
        .option("user", jdbc_user)
        .option("password", jdbc_password)
        .option("fetchsize", "10000")
        .load()
    )

# ---------------------------------------------------------------------------
# Add metadata
# ---------------------------------------------------------------------------
def add_metadata(df: DataFrame, source_table: str) -> DataFrame:
    return (
        df.withColumn("_source_system", F.lit(source_system))
        .withColumn("_source_table", F.lit(source_table))
        .withColumn("_ingested_at", F.lit(ingested_at).cast("timestamp"))
        .withColumn("_batch_id", F.lit(batch_id))
    )

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    results = []

    for entity in FACT_ENTITIES:
        source_table = entity["source_table"]
        bronze_table = entity["bronze_table"]
        wm_col = entity["watermark_column"]
        target_fq = f"{bronze_lakehouse}.{bronze_table}"
        entity_result = {"entity": bronze_table, "status": "success", "batch_id": batch_id}

        try:
            last_wm = get_last_watermark(bronze_table)
            logger.info("[%s] Last watermark: %s", bronze_table, last_wm)

            inc_df = read_incremental(source_table, wm_col, last_wm)
            inc_count = inc_df.count()
            logger.info("[%s] Incremental rows: %d", bronze_table, inc_count)

            if inc_count == 0:
                logger.info("[%s] No new rows; skipping", bronze_table)
                entity_result["incremental_rows"] = 0
                results.append(entity_result)
                continue

            enriched_df = add_metadata(inc_df, source_table)

            # Append to existing bronze table (or create on first run)
            try:
                spark.table(target_fq)
                enriched_df.write.format("delta").mode("append").saveAsTable(target_fq)
            except Exception:
                enriched_df.write.format("delta").mode("overwrite").saveAsTable(target_fq)

            # Compute new watermark (max of watermark column in this batch)
            new_wm = inc_df.agg(F.max(F.col(wm_col)).cast("string")).collect()[0][0]
            save_watermark(bronze_table, new_wm)

            entity_result["incremental_rows"] = inc_count
            entity_result["new_watermark"] = new_wm
            logger.info("[%s] Ingestion complete: %d rows, watermark=%s", bronze_table, inc_count, new_wm)

        except Exception as exc:
            logger.error("[%s] Ingestion failed: %s", bronze_table, exc)
            entity_result["status"] = "failed"
            entity_result["error"] = str(exc)
            raise

        results.append(entity_result)

    logger.info("All fact ingestions complete:\n%s", json.dumps(results, indent=2))


main()
