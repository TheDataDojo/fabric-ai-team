# Fabric Notebook: Gold dim_date Generation — Demo Sales Corp
# ============================================================================
# Description : Generates the conformed date dimension (dim_date) with calendar
#               and fiscal attributes. Range: 2016-01-01 to 2029-12-31.
# Layer       : Gold
# Pattern     : Dimension generation (SCD Type 0 — immutable)
# Customer    : cust-demo-001
# Target      : lh_demo_gold.dim_date
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
gold_lakehouse = "lh_demo_gold"
fiscal_year_start_month = 3     # March year-end (FY starts April)
start_date_str = "2016-01-01"
end_date_str = "2029-12-31"

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import datetime
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("gold_dim_date")

spark = SparkSession.builder.getOrCreate()

FISCAL_YS = fiscal_year_start_month
START_DATE = datetime.date.fromisoformat(start_date_str)
END_DATE = datetime.date.fromisoformat(end_date_str)

logger.info("Generating dim_date | range=%s to %s | fiscal_ye_month=%d", START_DATE, END_DATE, FISCAL_YS)

# ---------------------------------------------------------------------------
# Generate
# ---------------------------------------------------------------------------
def main() -> None:
    target_table = f"{gold_lakehouse}.dim_date"
    num_days = (END_DATE - START_DATE).days + 1

    df = spark.range(num_days).select(
        F.date_add(F.lit(START_DATE), F.col("id").cast("int")).alias("full_date")
    )

    df = (
        df
        .withColumn("date_key", F.date_format("full_date", "yyyyMMdd").cast("int"))
        # Day attributes
        .withColumn("day_of_week", F.dayofweek("full_date"))
        .withColumn("day_of_week",
            F.when(F.col("day_of_week") == 1, 7).otherwise(F.col("day_of_week") - 1))
        .withColumn("day_of_week_name", F.date_format("full_date", "EEEE"))
        .withColumn("day_of_month", F.dayofmonth("full_date"))
        .withColumn("day_of_year", F.dayofyear("full_date"))
        # Week
        .withColumn("week_of_year", F.weekofyear("full_date"))
        .withColumn("iso_week", F.weekofyear("full_date"))
        .withColumn("week_start_date", F.date_sub(F.next_day("full_date", "Mon"), 7))
        .withColumn("week_end_date", F.date_add("week_start_date", 6))
        # Month
        .withColumn("month_number", F.month("full_date"))
        .withColumn("month_name", F.date_format("full_date", "MMMM"))
        .withColumn("month_short_name", F.date_format("full_date", "MMM"))
        .withColumn("month_start_date", F.trunc("full_date", "month"))
        .withColumn("month_end_date", F.last_day("full_date"))
        # Quarter
        .withColumn("quarter_number", F.quarter("full_date"))
        .withColumn("quarter_name", F.concat(F.lit("Q"), F.quarter("full_date")))
        .withColumn("quarter_start_date", F.trunc("full_date", "quarter"))
        .withColumn("quarter_end_date",
            F.date_sub(F.add_months(F.trunc("full_date", "quarter"), 3), 1))
        # Year
        .withColumn("year", F.year("full_date"))
        # Fiscal (March year-end: FY starts April)
        .withColumn("fiscal_year",
            F.when(F.col("month_number") > FISCAL_YS, F.col("year") + 1)
            .otherwise(F.col("year")))
        .withColumn("fiscal_month",
            F.when(F.col("month_number") > FISCAL_YS, F.col("month_number") - FISCAL_YS)
            .otherwise(F.col("month_number") + 12 - FISCAL_YS))
        .withColumn("fiscal_quarter", F.ceil(F.col("fiscal_month") / 3))
        .withColumn("fiscal_year_start_date",
            F.when(F.col("month_number") > FISCAL_YS,
                   F.to_date(F.concat(F.col("year"), F.lit("-04-01"))))
            .otherwise(F.to_date(F.concat(F.col("year") - 1, F.lit("-04-01")))))
        # Flags
        .withColumn("is_weekend", F.col("day_of_week").isin(6, 7))
        .withColumn("is_holiday", F.lit(False))
        .withColumn("holiday_name", F.lit(None).cast("string"))
        # Current period flags
        .withColumn("is_current_day", F.col("full_date") == F.current_date())
        .withColumn("is_current_week",
            F.weekofyear("full_date") == F.weekofyear(F.current_date()))
        .withColumn("is_current_month",
            F.trunc("full_date", "month") == F.trunc(F.current_date(), "month"))
        .withColumn("is_current_quarter",
            F.trunc("full_date", "quarter") == F.trunc(F.current_date(), "quarter"))
        .withColumn("is_current_year",
            F.year("full_date") == F.year(F.current_date()))
        # Relative
        .withColumn("days_from_today", F.datediff("full_date", F.current_date()))
        .withColumn("months_from_today",
            F.months_between("full_date", F.current_date()).cast("int"))
        .withColumn("years_from_today",
            (F.months_between("full_date", F.current_date()) / 12).cast("int"))
    )

    logger.info("Generated %d date rows", df.count())

    df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(target_table)

    landed = spark.table(target_table).count()
    logger.info("dim_date written to %s: %d rows", target_table, landed)


main()
