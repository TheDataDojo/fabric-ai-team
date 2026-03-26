# Fabric Notebook: Gold Layer Views (Pre-Aggregated)
# ============================================================================
# Description : Creates Delta views in the gold lakehouse that serve common
#               aggregate queries. These views REPLACE the need for separate
#               materialised agg_ fact tables, keeping the gold layer at a
#               single fact table (fact_sales) plus views.
#
# Optimisation: Instead of creating agg_daily_sales, agg_monthly_product,
#               agg_customer_rfm as separate fact tables (each requiring its
#               own notebook, contract, pipeline activity, and metadata),
#               we create lightweight SQL views that read from fact_sales
#               and its dimensions.
#
# Layer       : Gold (presentation / consumption)
# Pattern     : Aggregate views (not materialised tables)
# policy_ref  : policies/naming-standards.md (vw_ prefix for views)
# policy_ref  : policies/approval-matrix.md Section 2.1
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------
gold_lakehouse = "lh_{customer}_gold"
control_lakehouse = "lh_control_{project_id}"
customer_id = ""
environment = "dev"
approval_token = ""                             # MANDATORY in test/prod — passed by orchestrator

# ---------------------------------------------------------------------------
# Execution Guard — HARD GATE (policies/execution-gating.md)
# Views are medium impact — gated in test/prod, soft in dev.
# ---------------------------------------------------------------------------
from lib_execution_guard import ExecutionGuard

_guard = ExecutionGuard(
    control_lakehouse=control_lakehouse,
    operation="gold_view_create",
    artifact_name="nb_gold_views",
    environment=environment,
    customer_id=customer_id,
    approval_token=approval_token,
)
_guard.enforce()

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
import uuid
from datetime import datetime, timezone

from pyspark.sql import SparkSession

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("gold_views")

spark = SparkSession.builder.getOrCreate()
run_id = str(uuid.uuid4())
created_at = datetime.now(timezone.utc).isoformat()

logger.info("Gold views creation | lakehouse=%s | run=%s", gold_lakehouse, run_id)

# ---------------------------------------------------------------------------
# View definitions
# ---------------------------------------------------------------------------
# Each view replaces what would otherwise be a separate materialised fact table.
# Views are zero-storage-cost and always reflect the latest fact_sales data.
# ---------------------------------------------------------------------------

VIEWS = [
    {
        "name": "vw_daily_sales_summary",
        "replaces": "agg_daily_sales (materialised fact table)",
        "description": "Daily sales aggregation by store. Grain: date_key + store_key.",
        "sql": """
            CREATE OR REPLACE VIEW {gold}.vw_daily_sales_summary AS
            SELECT
                f.date_key,
                f.store_key,
                d.calendar_date,
                d.day_name,
                d.year_month,
                s.store_name,
                s.region,
                COUNT(*)                                                    AS line_count,
                COUNT(DISTINCT f.order_number)                              AS order_count,
                SUM(f.quantity)                                             AS total_quantity,
                SUM(f.quantity * f.unit_price - f.discount_amount)          AS net_amount,
                SUM(f.tax_amount)                                          AS total_tax,
                SUM(f.quantity * f.unit_price - f.discount_amount + f.tax_amount) AS gross_amount,
                SUM(f.discount_amount)                                     AS total_discount,
                COUNT(DISTINCT f.customer_key)                             AS unique_customers,
                COUNT(DISTINCT f.product_key)                              AS unique_products
            FROM {gold}.fact_sales f
            INNER JOIN {gold}.dim_date d      ON f.date_key = d.date_key
            INNER JOIN {gold}.dim_store s     ON f.store_key = s.store_key
            GROUP BY f.date_key, f.store_key, d.calendar_date, d.day_name,
                     d.year_month, s.store_name, s.region
        """,
    },
    {
        "name": "vw_monthly_product_performance",
        "replaces": "agg_monthly_product (materialised fact table)",
        "description": "Monthly product performance. Grain: year_month + product_key.",
        "sql": """
            CREATE OR REPLACE VIEW {gold}.vw_monthly_product_performance AS
            SELECT
                d.year_month,
                d.year_number,
                d.month_number,
                d.month_name,
                f.product_key,
                p.product_id,
                p.name                                                      AS product_name,
                p.category,
                p.subcategory,
                p.brand,
                COUNT(*)                                                    AS line_count,
                COUNT(DISTINCT f.order_number)                              AS order_count,
                SUM(f.quantity)                                             AS total_quantity,
                SUM(f.quantity * f.unit_price - f.discount_amount)          AS net_amount,
                SUM(f.quantity * f.unit_price - f.discount_amount + f.tax_amount) AS gross_amount,
                SUM(f.discount_amount)                                     AS total_discount,
                COUNT(DISTINCT f.customer_key)                             AS unique_customers,
                COUNT(DISTINCT f.store_key)                                AS unique_stores,
                AVG(f.unit_price)                                          AS avg_unit_price
            FROM {gold}.fact_sales f
            INNER JOIN {gold}.dim_date d      ON f.date_key = d.date_key
            INNER JOIN {gold}.dim_product p   ON f.product_key = p.product_key
            GROUP BY d.year_month, d.year_number, d.month_number, d.month_name,
                     f.product_key, p.product_id, p.name, p.category,
                     p.subcategory, p.brand
        """,
    },
    {
        "name": "vw_customer_rfm_snapshot",
        "replaces": "agg_customer_rfm (materialised fact table)",
        "description": "RFM (Recency, Frequency, Monetary) snapshot per customer. Grain: customer_key.",
        "sql": """
            CREATE OR REPLACE VIEW {gold}.vw_customer_rfm_snapshot AS
            WITH customer_metrics AS (
                SELECT
                    f.customer_key,
                    c.customer_id,
                    c.name                                                  AS customer_name,
                    c.segment,
                    c.region,
                    MAX(d.calendar_date)                                    AS last_purchase_date,
                    DATEDIFF(current_date(), MAX(d.calendar_date))          AS recency_days,
                    COUNT(DISTINCT f.order_number)                          AS frequency,
                    SUM(f.quantity * f.unit_price - f.discount_amount)      AS monetary_value,
                    MIN(d.calendar_date)                                    AS first_purchase_date,
                    COUNT(DISTINCT d.year_month)                            AS active_months,
                    AVG(f.quantity * f.unit_price - f.discount_amount)      AS avg_line_value
                FROM {gold}.fact_sales f
                INNER JOIN {gold}.dim_date d      ON f.date_key = d.date_key
                INNER JOIN {gold}.dim_customer c  ON f.customer_key = c.customer_key
                WHERE f.customer_key != -1
                  AND c._is_current_flag = true
                GROUP BY f.customer_key, c.customer_id, c.name, c.segment, c.region
            )
            SELECT
                *,
                NTILE(5) OVER (ORDER BY recency_days ASC)      AS recency_score,
                NTILE(5) OVER (ORDER BY frequency DESC)         AS frequency_score,
                NTILE(5) OVER (ORDER BY monetary_value DESC)    AS monetary_score
            FROM customer_metrics
        """,
    },
    {
        "name": "vw_employee_sales_summary",
        "replaces": "agg_employee_sales (materialised fact table)",
        "description": "Employee sales performance. Grain: employee_key + year_month.",
        "sql": """
            CREATE OR REPLACE VIEW {gold}.vw_employee_sales_summary AS
            SELECT
                f.employee_key,
                e.employee_id,
                e.name                                                      AS employee_name,
                e.role,
                e.department,
                d.year_month,
                COUNT(DISTINCT f.order_number)                              AS order_count,
                SUM(f.quantity)                                             AS total_quantity,
                SUM(f.quantity * f.unit_price - f.discount_amount)          AS net_amount,
                COUNT(DISTINCT f.customer_key)                             AS unique_customers,
                COUNT(DISTINCT f.product_key)                              AS unique_products
            FROM {gold}.fact_sales f
            INNER JOIN {gold}.dim_date d         ON f.date_key = d.date_key
            INNER JOIN {gold}.dim_employee e     ON f.employee_key = e.employee_key
            WHERE f.employee_key != -1
            GROUP BY f.employee_key, e.employee_id, e.name, e.role,
                     e.department, d.year_month
        """,
    },
]

# ---------------------------------------------------------------------------
# Create views
# ---------------------------------------------------------------------------

def create_views() -> dict:
    results = {"created": [], "failed": []}
    for view_def in VIEWS:
        view_name = view_def["name"]
        sql = view_def["sql"].replace("{gold}", gold_lakehouse)
        try:
            spark.sql(sql)
            logger.info("Created view: %s (replaces %s)", view_name, view_def["replaces"])
            results["created"].append(view_name)
        except Exception as exc:
            logger.error("Failed to create view %s: %s", view_name, exc)
            results["failed"].append({"view": view_name, "error": str(exc)})
    return results

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    result = {"status": "success", "run_id": run_id}

    try:
        view_results = create_views()
        result["views_created"] = view_results["created"]
        result["views_failed"] = view_results["failed"]

        if view_results["failed"]:
            result["status"] = "partial_failure"

        logger.info("Views created: %d | Failed: %d",
                     len(view_results["created"]), len(view_results["failed"]))

    except Exception as exc:
        logger.error("Gold views creation failed: %s", exc)
        result["status"] = "failed"
        result["error"] = str(exc)
        raise

    finally:
        # Journal
        try:
            journal = {
                "run_id": run_id,
                "artifact_name": "nb_gold_views",
                "artifact_type": "notebook",
                "customer_id": customer_id,
                "environment": environment,
                "start_timestamp": created_at,
                "end_timestamp": datetime.now(timezone.utc).isoformat(),
                "status": result.get("status"),
                "output_summary": json.dumps(result, default=str),
                "policy_references": "policies/naming-standards.md,policies/approval-matrix.md",
            }
            spark.createDataFrame([journal]).write.format("delta").mode("append").saveAsTable(
                f"{control_lakehouse}.journal_execution_log"
            )
        except Exception:
            pass
        logger.info("Result: %s", json.dumps(result, indent=2, default=str))


main()
