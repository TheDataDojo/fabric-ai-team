# Databricks/Fabric Notebook: Bronze Full Load Ingestion
# ============================================================================
# Description : Full load ingestion from source system into bronze delta table.
#               Overwrites the target table with a complete snapshot each run.
# Layer       : Bronze (raw)
# Pattern     : Full extract / overwrite
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters (set by orchestrator or notebook widgets)
# ---------------------------------------------------------------------------
source_system = "erp"                          # e.g. "erp", "crm", "pos"
source_table = "dbo.customers"                 # fully-qualified source table
bronze_lakehouse = "bronze"                    # target lakehouse / catalog.schema
load_timestamp = ""                            # ISO-8601; empty = use current UTC
jdbc_url = ""                                  # JDBC connection string
jdbc_user = ""                                 # credential reference (Key Vault)
jdbc_password = ""                             # credential reference (Key Vault)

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
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("bronze_full_ingest")

# ---------------------------------------------------------------------------
# Spark session
# ---------------------------------------------------------------------------
spark = SparkSession.builder.getOrCreate()

# ---------------------------------------------------------------------------
# Resolve runtime values
# ---------------------------------------------------------------------------
batch_id = str(uuid.uuid4())
ingested_at = load_timestamp if load_timestamp else datetime.now(timezone.utc).isoformat()

logger.info("Starting bronze full ingest  | source=%s.%s | batch=%s", source_system, source_table, batch_id)

# ---------------------------------------------------------------------------
# Helper: read from source via JDBC
# ---------------------------------------------------------------------------

def read_source(spark: SparkSession) -> DataFrame:
    """Read the full source table over JDBC."""
    logger.info("Reading source table %s via JDBC", source_table)
    df = (
        spark.read.format("jdbc")
        .option("url", jdbc_url)
        .option("dbtable", source_table)
        .option("user", jdbc_user)
        .option("password", jdbc_password)
        .option("fetchsize", "10000")
        .load()
    )
    return df

# ---------------------------------------------------------------------------
# Helper: add metadata columns
# ---------------------------------------------------------------------------

def add_metadata(df: DataFrame) -> DataFrame:
    """Append standard bronze metadata columns."""
    return (
        df.withColumn("_source_system", F.lit(source_system))
        .withColumn("_source_table", F.lit(source_table))
        .withColumn("_ingested_at", F.lit(ingested_at).cast("timestamp"))
        .withColumn("_batch_id", F.lit(batch_id))
    )

# ---------------------------------------------------------------------------
# Helper: write to bronze delta
# ---------------------------------------------------------------------------

def write_bronze(df: DataFrame, target_table: str) -> None:
    """Overwrite the bronze delta table with the full snapshot."""
    logger.info("Writing to bronze table %s (overwrite)", target_table)
    (
        df.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .saveAsTable(target_table)
    )

# ---------------------------------------------------------------------------
# Main execution
# ---------------------------------------------------------------------------

def main() -> None:
    target_table = f"{bronze_lakehouse}.{source_table.replace('.', '_')}"
    result = {"status": "success", "batch_id": batch_id, "target_table": target_table}

    try:
        # Step 1 -- extract
        raw_df = read_source(spark)
        source_count = raw_df.count()
        logger.info("Source row count: %d", source_count)

        if source_count == 0:
            logger.warning("Source returned zero rows; writing empty frame to preserve schema")

        # Step 2 -- enrich with metadata
        enriched_df = add_metadata(raw_df)

        # Step 3 -- load
        write_bronze(enriched_df, target_table)

        # Step 4 -- validate
        landed_count = spark.table(target_table).count()
        logger.info("Landed row count: %d", landed_count)

        if landed_count != source_count:
            raise ValueError(
                f"Row count mismatch: source={source_count}, landed={landed_count}"
            )

        result["source_row_count"] = source_count
        result["landed_row_count"] = landed_count

    except AnalysisException as exc:
        logger.error("Spark analysis error: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    except Exception as exc:
        logger.error("Unexpected error during bronze full ingest: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
