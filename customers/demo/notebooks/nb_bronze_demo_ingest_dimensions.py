# Fabric Notebook: Bronze Dimension Ingestion — Demo Sales Corp
# ============================================================================
# Description : Full-load ingestion for all 4 dimension source tables from ERP.
#               Overwrites bronze tables with complete snapshot each run.
# Layer       : Bronze (raw)
# Pattern     : Full extract / overwrite (metadata-driven, multi-entity)
# Customer    : cust-demo-001
# Lakehouse   : lh_demo_bronze
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters (set by orchestrator or pipeline activity)
# ---------------------------------------------------------------------------
source_system = "erp"
bronze_lakehouse = "lh_demo_bronze"
jdbc_url = ""           # Set via pipeline parameter or Key Vault reference
jdbc_user = ""          # Key Vault reference
jdbc_password = ""      # Key Vault reference
load_timestamp = ""     # ISO-8601; empty = current UTC

# Dimension entities to ingest (full load)
DIMENSION_ENTITIES = [
    {"source_table": "dbo.customers",  "bronze_table": "bronze_customers"},
    {"source_table": "dbo.products",   "bronze_table": "bronze_products"},
    {"source_table": "dbo.stores",     "bronze_table": "bronze_stores"},
    {"source_table": "dbo.employees",  "bronze_table": "bronze_employees"},
]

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

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("bronze_dim_ingest")

spark = SparkSession.builder.getOrCreate()
batch_id = str(uuid.uuid4())
ingested_at = load_timestamp if load_timestamp else datetime.now(timezone.utc).isoformat()

logger.info("Bronze dimension ingest start | batch=%s | entities=%d", batch_id, len(DIMENSION_ENTITIES))

# ---------------------------------------------------------------------------
# Helper: read source via JDBC
# ---------------------------------------------------------------------------
def read_source(source_table: str) -> DataFrame:
    logger.info("Reading source table %s via JDBC", source_table)
    return (
        spark.read.format("jdbc")
        .option("url", jdbc_url)
        .option("dbtable", source_table)
        .option("user", jdbc_user)
        .option("password", jdbc_password)
        .option("fetchsize", "10000")
        .load()
    )

# ---------------------------------------------------------------------------
# Helper: add metadata columns
# ---------------------------------------------------------------------------
def add_metadata(df: DataFrame, source_table: str) -> DataFrame:
    return (
        df.withColumn("_source_system", F.lit(source_system))
        .withColumn("_source_table", F.lit(source_table))
        .withColumn("_ingested_at", F.lit(ingested_at).cast("timestamp"))
        .withColumn("_batch_id", F.lit(batch_id))
    )

# ---------------------------------------------------------------------------
# Helper: write to bronze delta (overwrite)
# ---------------------------------------------------------------------------
def write_bronze(df: DataFrame, target_table: str) -> None:
    logger.info("Writing to %s (overwrite)", target_table)
    (
        df.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .saveAsTable(target_table)
    )

# ---------------------------------------------------------------------------
# Main: iterate over all dimension entities
# ---------------------------------------------------------------------------
def main() -> None:
    results = []

    for entity in DIMENSION_ENTITIES:
        source_table = entity["source_table"]
        target_fq = f"{bronze_lakehouse}.{entity['bronze_table']}"
        entity_result = {"entity": entity["bronze_table"], "status": "success", "batch_id": batch_id}

        try:
            raw_df = read_source(source_table)
            source_count = raw_df.count()
            logger.info("[%s] Source row count: %d", entity["bronze_table"], source_count)

            enriched_df = add_metadata(raw_df, source_table)
            write_bronze(enriched_df, target_fq)

            landed_count = spark.table(target_fq).count()
            if landed_count != source_count:
                raise ValueError(f"Row count mismatch: source={source_count}, landed={landed_count}")

            entity_result["source_rows"] = source_count
            entity_result["landed_rows"] = landed_count
            logger.info("[%s] Ingestion complete: %d rows", entity["bronze_table"], landed_count)

        except Exception as exc:
            logger.error("[%s] Ingestion failed: %s", entity["bronze_table"], exc)
            entity_result["status"] = "failed"
            entity_result["error"] = str(exc)
            raise

        results.append(entity_result)

    logger.info("All dimension ingestions complete:\n%s", json.dumps(results, indent=2))


main()
