# Fabric Notebook: Silver SCD2 — Customers (Demo Sales Corp)
# ============================================================================
# Description : SCD Type 2 processing for customers. Tracks changes in segment,
#               region, city, state, country with full row versioning.
# Layer       : Silver
# Pattern     : SCD Type 2 via Delta MERGE
# Customer    : cust-demo-001
# Source      : lh_demo_bronze.bronze_customers
# Target      : lh_demo_silver.silver_customers_scd2
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
bronze_lakehouse = "lh_demo_bronze"
silver_lakehouse = "lh_demo_silver"
entity_name = "customers"
business_key_columns = "customer_id"
tracked_columns = "segment,region,city,state,country"

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
import re
from datetime import datetime, timezone

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from delta.tables import DeltaTable

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("silver_scd2_customers")

spark = SparkSession.builder.getOrCreate()
run_ts = datetime.now(timezone.utc).isoformat()

bk_cols = [c.strip() for c in business_key_columns.split(",")]
track_cols = [c.strip() for c in tracked_columns.split(",")]

logger.info("SCD2 start | entity=%s | bk=%s | tracked=%s", entity_name, bk_cols, track_cols)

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
# Change detection hash — per /policies/surrogate-key-strategy.md
# Surrogate keys are NOT generated at silver layer (generated as bigint at gold layer).
# ---------------------------------------------------------------------------
def add_change_hash(df: DataFrame, alias: str = "_change_hash") -> DataFrame:
    hash_input = F.concat_ws("||", *[F.coalesce(F.col(c).cast("string"), F.lit("__NULL__")) for c in track_cols])
    return df.withColumn(alias, F.sha2(hash_input, 256))

# ---------------------------------------------------------------------------
# Prepare incoming bronze records
# ---------------------------------------------------------------------------
def prepare_incoming() -> DataFrame:
    bronze_table = f"{bronze_lakehouse}.bronze_{entity_name}"
    logger.info("Reading bronze table %s", bronze_table)
    df = spark.table(bronze_table)
    df = normalise_columns(df)

    # Cleanse
    df = df.withColumn("customer_name", F.initcap(F.trim(F.col("customer_name"))))
    df = df.withColumn("email", F.lower(F.trim(F.col("email"))))
    df = df.withColumn("segment", F.upper(F.trim(F.coalesce(F.col("segment"), F.lit("UNKNOWN")))))
    df = df.withColumn("region", F.trim(F.coalesce(F.col("region"), F.lit("UNKNOWN"))))
    df = df.withColumn("city", F.trim(F.coalesce(F.col("city"), F.lit("UNKNOWN"))))
    df = df.withColumn("state", F.trim(F.coalesce(F.col("state"), F.lit("UNKNOWN"))))
    df = df.withColumn("country", F.upper(F.trim(F.coalesce(F.col("country"), F.lit("ZZ")))))

    # Deduplicate: keep latest per business key
    win = Window.partitionBy(*bk_cols).orderBy(F.col("_ingested_at").desc())
    df = df.withColumn("_rn", F.row_number().over(win)).filter(F.col("_rn") == 1).drop("_rn")

    return add_change_hash(df)

# ---------------------------------------------------------------------------
# Main SCD2 merge
# ---------------------------------------------------------------------------
def main() -> None:
    silver_table = f"{silver_lakehouse}.silver_{entity_name}_scd2"
    result = {"status": "success", "entity": entity_name, "target": silver_table}

    try:
        incoming = prepare_incoming()
        incoming_count = incoming.count()
        logger.info("Incoming distinct business keys: %d", incoming_count)

        # First run: seed
        try:
            existing_dt = DeltaTable.forName(spark, silver_table)
        except Exception:
            logger.info("Seeding SCD2 table with initial load")
            seed = (
                incoming
                .withColumn("_valid_from", F.lit(run_ts).cast("timestamp"))
                .withColumn("_valid_to", F.lit("9999-12-31T23:59:59").cast("timestamp"))
                .withColumn("_is_current", F.lit(True))
            )
            seed.write.format("delta").mode("overwrite").saveAsTable(silver_table)
            result["seeded_rows"] = incoming_count
            logger.info("Seeded %d rows", incoming_count)
            return

        # Subsequent runs: detect changes
        existing = existing_dt.toDF().filter(F.col("_is_current") == True)
        existing = add_change_hash(existing, "_existing_hash")

        join_cond = [incoming[c] == existing[c] for c in bk_cols]
        comparison = incoming.alias("inc").join(existing.alias("cur"), join_cond, "left")

        new_records = comparison.filter(F.col("cur._existing_hash").isNull()).select("inc.*")
        changed_records = (
            comparison
            .filter(F.col("cur._existing_hash").isNotNull() & (F.col("inc._change_hash") != F.col("cur._existing_hash")))
            .select("inc.*")
        )

        new_count = new_records.count()
        changed_count = changed_records.count()
        logger.info("New: %d | Changed: %d", new_count, changed_count)

        if new_count == 0 and changed_count == 0:
            logger.info("No changes detected; skipping merge")
            result["new_rows"] = 0
            result["changed_rows"] = 0
            return

        rows_to_insert = new_records.unionByName(changed_records)
        rows_to_insert = (
            rows_to_insert
            .withColumn("_valid_from", F.lit(run_ts).cast("timestamp"))
            .withColumn("_valid_to", F.lit("9999-12-31T23:59:59").cast("timestamp"))
            .withColumn("_is_current", F.lit(True))
        )

        # Expire changed keys
        changed_keys = changed_records.select(*bk_cols).distinct()
        expire_condition = " AND ".join([f"t.{c} = s.{c}" for c in bk_cols])

        (
            existing_dt.alias("t")
            .merge(changed_keys.alias("s"), f"{expire_condition} AND t._is_current = true")
            .whenMatchedUpdate(set={
                "_is_current": F.lit(False),
                "_valid_to": F.lit(run_ts).cast("timestamp"),
            })
            .execute()
        )

        rows_to_insert.write.format("delta").mode("append").saveAsTable(silver_table)

        # Validate: no duplicate active records
        dup_active = (
            spark.table(silver_table)
            .filter(F.col("_is_current") == True)
            .groupBy(*bk_cols).count()
            .filter(F.col("count") > 1).count()
        )
        if dup_active > 0:
            raise ValueError(f"SCD2 integrity violation: {dup_active} keys have multiple active rows")

        result["new_rows"] = new_count
        result["changed_rows"] = changed_count

    except Exception as exc:
        logger.error("SCD2 failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise
    finally:
        logger.info("Run result: %s", json.dumps(result, indent=2))


main()
