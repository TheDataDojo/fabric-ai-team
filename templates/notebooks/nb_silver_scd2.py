# Databricks/Fabric Notebook: Silver SCD Type 2
# ============================================================================
# Description : Implements Slowly Changing Dimension Type 2 in the silver layer.
#               Tracks full history by versioning rows with valid_from / valid_to
#               windows and an is_current flag.
# Layer       : Silver
# Pattern     : SCD Type 2 via Delta Lake MERGE
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
bronze_lakehouse = "bronze"
silver_lakehouse = "silver"
entity_name = "customers"
business_key_columns = "customer_id"           # comma-separated
tracked_columns = "name,email,phone,address"   # columns that trigger a new version

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from delta.tables import DeltaTable

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("silver_scd2")

spark = SparkSession.builder.getOrCreate()
run_ts = datetime.now(timezone.utc).isoformat()

bk_cols = [c.strip() for c in business_key_columns.split(",")]
track_cols = [c.strip() for c in tracked_columns.split(",")]

logger.info("SCD2 start | entity=%s | bk=%s | tracked=%s", entity_name, bk_cols, track_cols)

# ---------------------------------------------------------------------------
# Surrogate key generation (deterministic hash)
# ---------------------------------------------------------------------------

def add_surrogate_key(df: DataFrame, key_col: str = "_surrogate_key") -> DataFrame:
    """Generate a surrogate key as an SHA-256 hash of business key + valid_from."""
    hash_input = F.concat_ws("||", *[F.col(c).cast("string") for c in bk_cols], F.col("_valid_from").cast("string"))
    return df.withColumn(key_col, F.sha2(hash_input, 256))

# ---------------------------------------------------------------------------
# Change detection hash over tracked columns
# ---------------------------------------------------------------------------

def add_change_hash(df: DataFrame, alias: str = "_change_hash") -> DataFrame:
    hash_input = F.concat_ws("||", *[F.coalesce(F.col(c).cast("string"), F.lit("__NULL__")) for c in track_cols])
    return df.withColumn(alias, F.sha2(hash_input, 256))

# ---------------------------------------------------------------------------
# Prepare incoming (bronze) records
# ---------------------------------------------------------------------------

def prepare_incoming(spark: SparkSession) -> DataFrame:
    bronze_table = f"{bronze_lakehouse}.{entity_name}"
    logger.info("Reading bronze table %s", bronze_table)
    df = spark.table(bronze_table)

    # Deduplicate incoming: keep latest per business key
    win = Window.partitionBy(*bk_cols).orderBy(F.col("_ingested_at").desc())
    df = (
        df.withColumn("_rn", F.row_number().over(win))
        .filter(F.col("_rn") == 1)
        .drop("_rn")
    )
    return add_change_hash(df)

# ---------------------------------------------------------------------------
# Main SCD2 merge logic
# ---------------------------------------------------------------------------

def main() -> None:
    silver_table = f"{silver_lakehouse}.{entity_name}_scd2"
    result = {"status": "success", "entity": entity_name, "target": silver_table}

    try:
        incoming = prepare_incoming(spark)
        incoming_count = incoming.count()
        logger.info("Incoming distinct business keys: %d", incoming_count)

        # ---- First run: seed the dimension table ----
        try:
            existing_dt = DeltaTable.forName(spark, silver_table)
        except Exception:
            logger.info("Silver SCD2 table does not exist; seeding with initial load")
            seed = (
                incoming
                .withColumn("_valid_from", F.lit(run_ts).cast("timestamp"))
                .withColumn("_valid_to", F.lit("9999-12-31T23:59:59").cast("timestamp"))
                .withColumn("_is_current", F.lit(True))
            )
            seed = add_surrogate_key(seed)
            seed.write.format("delta").mode("overwrite").saveAsTable(silver_table)
            result["seeded_rows"] = incoming_count
            logger.info("Seeded %d rows into %s", incoming_count, silver_table)
            return

        # ---- Subsequent runs: detect changes ----
        existing = existing_dt.toDF().filter(F.col("_is_current") == True)
        existing = add_change_hash(existing, "_existing_hash")

        # Join incoming to existing on business keys
        join_cond = [incoming[c] == existing[c] for c in bk_cols]
        comparison = incoming.alias("inc").join(existing.alias("cur"), join_cond, "left")

        # New records: no match in existing
        new_records = comparison.filter(F.col("cur._existing_hash").isNull()).select("inc.*")

        # Changed records: hash differs
        changed_records = (
            comparison
            .filter(
                F.col("cur._existing_hash").isNotNull()
                & (F.col("inc._change_hash") != F.col("cur._existing_hash"))
            )
            .select("inc.*")
        )

        new_count = new_records.count()
        changed_count = changed_records.count()
        logger.info("New records: %d | Changed records: %d", new_count, changed_count)

        if new_count == 0 and changed_count == 0:
            logger.info("No changes detected; skipping merge")
            result["new_rows"] = 0
            result["changed_rows"] = 0
            return

        # Build rows to insert (new + changed) with SCD2 metadata
        rows_to_insert = new_records.unionByName(changed_records)
        rows_to_insert = (
            rows_to_insert
            .withColumn("_valid_from", F.lit(run_ts).cast("timestamp"))
            .withColumn("_valid_to", F.lit("9999-12-31T23:59:59").cast("timestamp"))
            .withColumn("_is_current", F.lit(True))
        )
        rows_to_insert = add_surrogate_key(rows_to_insert)

        # Build a key set of changed business keys to expire existing rows
        changed_keys = changed_records.select(*bk_cols).distinct()
        expire_condition = " AND ".join([f"t.{c} = s.{c}" for c in bk_cols])

        # Expire old current rows for changed keys
        (
            existing_dt.alias("t")
            .merge(
                changed_keys.alias("s"),
                f"{expire_condition} AND t._is_current = true",
            )
            .whenMatchedUpdate(set={
                "_is_current": F.lit(False),
                "_valid_to": F.lit(run_ts).cast("timestamp"),
            })
            .execute()
        )
        logger.info("Expired %d existing rows", changed_count)

        # Append new versions
        rows_to_insert.write.format("delta").mode("append").saveAsTable(silver_table)
        logger.info("Inserted %d new version rows", new_count + changed_count)

        # ---- Validation: no duplicate active records per business key ----
        dup_active = (
            spark.table(silver_table)
            .filter(F.col("_is_current") == True)
            .groupBy(*bk_cols)
            .count()
            .filter(F.col("count") > 1)
            .count()
        )
        if dup_active > 0:
            raise ValueError(f"SCD2 integrity violation: {dup_active} business keys have multiple active rows")
        logger.info("Validation passed: no duplicate active records")

        result["new_rows"] = new_count
        result["changed_rows"] = changed_count

    except Exception as exc:
        logger.error("SCD2 processing failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
