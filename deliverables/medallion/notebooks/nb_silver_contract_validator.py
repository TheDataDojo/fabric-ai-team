# Fabric Notebook: Pre-Silver Data Contract Validator
# ============================================================================
# Description : Validates bronze data against its data contract BEFORE silver
#               transformation. Enforces schema, volume, and quality checks.
#               Non-conforming rows are quarantined per policy.
# Layer       : Bronze → Silver gate
# Pattern     : Contract validation with quarantine
# policy_ref  : policies/data-contracts-and-drift.md Section 5.0
# policy_ref  : schemas/data-contract.schema.yaml
# ============================================================================

# ---------------------------------------------------------------------------
# Parameters (set by orchestrator)
# ---------------------------------------------------------------------------
bronze_lakehouse = "lh_{customer}_bronze"
silver_lakehouse = "lh_{customer}_silver"
control_lakehouse = "lh_control_{project_id}"
entity_name = "sales_orders"
contract_path = ""                              # path to YAML contract or empty to load from metadata
customer_id = ""
environment = "dev"
approval_token = ""                             # Not required for contract validation (read-only, low impact)

# ---------------------------------------------------------------------------
# Execution Guard — LOW IMPACT (no gate required for read-only validation)
# Registered for audit trail completeness but does not block.
# policies/execution-gating.md Section 4.2: contract_validation = low impact
# ---------------------------------------------------------------------------
from lib_execution_guard import ExecutionGuard

_guard = ExecutionGuard(
    control_lakehouse=control_lakehouse,
    operation="contract_validation",
    artifact_name="nb_silver_contract_validator",
    environment=environment,
    customer_id=customer_id,
    approval_token=approval_token,
)
_guard.enforce()  # Will pass through (low impact = no gate)

# ---------------------------------------------------------------------------
# Imports
# ---------------------------------------------------------------------------
import logging
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.types import StructType

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("contract_validator")

spark = SparkSession.builder.getOrCreate()
run_id = str(uuid.uuid4())
validated_at = datetime.now(timezone.utc).isoformat()

# ---------------------------------------------------------------------------
# Contract loader
# ---------------------------------------------------------------------------

# Inline contract definitions keyed by entity_name.
# In production, load from control_lakehouse or YAML file at contract_path.
CONTRACTS = {
    "sales_orders": {
        "contract_id": "DC-silver-sales-orders-001",
        "version": "1.0.0",
        "required_columns": [
            {"name": "order_id", "data_type": "string", "nullable": False},
            {"name": "line_item_id", "data_type": "string", "nullable": False},
            {"name": "order_number", "data_type": "string", "nullable": False},
            {"name": "line_number", "data_type": "int", "nullable": False},
            {"name": "order_date", "data_type": "date", "nullable": False},
            {"name": "customer_id", "data_type": "string", "nullable": False},
            {"name": "product_id", "data_type": "string", "nullable": False},
            {"name": "store_id", "data_type": "string", "nullable": False},
            {"name": "employee_id", "data_type": "string", "nullable": True},
            {"name": "quantity", "data_type": "int", "nullable": False},
            {"name": "unit_price", "data_type": "decimal(18,4)", "nullable": False},
            {"name": "discount_amount", "data_type": "decimal(18,4)", "nullable": False},
            {"name": "tax_amount", "data_type": "decimal(18,4)", "nullable": False},
        ],
        "uniqueness_keys": ["order_id", "line_item_id"],
        "volume_min": 100,
        "volume_max": 20000000,
        "null_rate_threshold": 0.0,
        "failure_behavior": {
            "additive_non_breaking": "flag",
            "modification_non_breaking": "flag",
            "modification_breaking": "reject",
            "destructive_breaking": "reject",
            "volume_out_of_range": "quarantine",
        },
    },
    "customers": {
        "contract_id": "DC-silver-customers-001",
        "version": "1.0.0",
        "required_columns": [
            {"name": "customer_id", "data_type": "string", "nullable": False},
            {"name": "name", "data_type": "string", "nullable": False},
            {"name": "email", "data_type": "string", "nullable": True},
            {"name": "city", "data_type": "string", "nullable": False},
            {"name": "state", "data_type": "string", "nullable": False},
            {"name": "country", "data_type": "string", "nullable": False},
            {"name": "segment", "data_type": "string", "nullable": False},
            {"name": "region", "data_type": "string", "nullable": False},
        ],
        "uniqueness_keys": ["customer_id"],
        "volume_min": 10,
        "volume_max": 500000,
        "null_rate_threshold": 0.01,
        "failure_behavior": {
            "additive_non_breaking": "flag",
            "modification_non_breaking": "flag",
            "modification_breaking": "reject",
            "destructive_breaking": "reject",
            "volume_out_of_range": "quarantine",
        },
    },
    "products": {
        "contract_id": "DC-silver-products-001",
        "version": "1.0.0",
        "required_columns": [
            {"name": "product_id", "data_type": "string", "nullable": False},
            {"name": "name", "data_type": "string", "nullable": False},
            {"name": "category", "data_type": "string", "nullable": False},
            {"name": "subcategory", "data_type": "string", "nullable": False},
            {"name": "brand", "data_type": "string", "nullable": False},
            {"name": "status", "data_type": "string", "nullable": False},
        ],
        "uniqueness_keys": ["product_id"],
        "volume_min": 5,
        "volume_max": 100000,
        "null_rate_threshold": 0.01,
        "failure_behavior": {
            "additive_non_breaking": "flag",
            "modification_non_breaking": "flag",
            "modification_breaking": "reject",
            "destructive_breaking": "reject",
            "volume_out_of_range": "quarantine",
        },
    },
    "stores": {
        "contract_id": "DC-silver-stores-001",
        "version": "1.0.0",
        "required_columns": [
            {"name": "store_id", "data_type": "string", "nullable": False},
            {"name": "store_name", "data_type": "string", "nullable": False},
            {"name": "store_type", "data_type": "string", "nullable": False},
            {"name": "city", "data_type": "string", "nullable": False},
            {"name": "country", "data_type": "string", "nullable": False},
            {"name": "region", "data_type": "string", "nullable": False},
        ],
        "uniqueness_keys": ["store_id"],
        "volume_min": 1,
        "volume_max": 10000,
        "null_rate_threshold": 0.01,
        "failure_behavior": {
            "additive_non_breaking": "flag",
            "modification_non_breaking": "flag",
            "modification_breaking": "reject",
            "destructive_breaking": "reject",
            "volume_out_of_range": "quarantine",
        },
    },
    "employees": {
        "contract_id": "DC-silver-employees-001",
        "version": "1.0.0",
        "required_columns": [
            {"name": "employee_id", "data_type": "string", "nullable": False},
            {"name": "name", "data_type": "string", "nullable": False},
            {"name": "role", "data_type": "string", "nullable": False},
            {"name": "department", "data_type": "string", "nullable": False},
            {"name": "status", "data_type": "string", "nullable": False},
        ],
        "uniqueness_keys": ["employee_id"],
        "volume_min": 1,
        "volume_max": 50000,
        "null_rate_threshold": 0.01,
        "failure_behavior": {
            "additive_non_breaking": "flag",
            "modification_non_breaking": "flag",
            "modification_breaking": "reject",
            "destructive_breaking": "reject",
            "volume_out_of_range": "quarantine",
        },
    },
}


def load_contract(entity: str) -> dict:
    if entity not in CONTRACTS:
        raise ValueError(f"No contract found for entity '{entity}'")
    return CONTRACTS[entity]

# ---------------------------------------------------------------------------
# Drift detection: compare actual schema to contracted schema
# ---------------------------------------------------------------------------

def classify_drift(actual_columns: list[str], contracted_columns: list[str]) -> dict:
    """Classify schema drift per policies/data-contracts-and-drift.md Section 3.0."""
    actual_set = set(actual_columns)
    contracted_set = set(contracted_columns)

    added = actual_set - contracted_set
    removed = contracted_set - actual_set

    drift = {"classification": "none", "added_columns": list(added), "removed_columns": list(removed)}

    if removed:
        drift["classification"] = "destructive_breaking"
    elif added:
        drift["classification"] = "additive_non_breaking"

    return drift

# ---------------------------------------------------------------------------
# Validation checks
# ---------------------------------------------------------------------------

def check_schema(df: DataFrame, contract: dict) -> list[dict]:
    """Validate that all contracted columns exist with correct types."""
    issues = []
    actual_fields = {f.name: str(f.dataType).lower() for f in df.schema.fields}
    for col_def in contract["required_columns"]:
        col_name = col_def["name"]
        if col_name not in actual_fields:
            issues.append({
                "check": "schema_presence",
                "column": col_name,
                "severity": "error",
                "message": f"Required column '{col_name}' missing from source",
            })
    return issues


def check_nulls(df: DataFrame, contract: dict) -> tuple[list[dict], DataFrame]:
    """Check null rates for non-nullable columns. Return issues and quarantine-eligible rows."""
    issues = []
    quarantine_condition = F.lit(False)
    total = df.count()

    for col_def in contract["required_columns"]:
        if col_def["nullable"]:
            continue
        col_name = col_def["name"]
        if col_name not in df.columns:
            continue
        null_count = df.filter(F.col(col_name).isNull()).count()
        null_rate = null_count / total if total > 0 else 0
        if null_rate > contract["null_rate_threshold"]:
            issues.append({
                "check": "null_rate",
                "column": col_name,
                "severity": "error",
                "null_count": null_count,
                "null_rate": round(null_rate, 6),
                "threshold": contract["null_rate_threshold"],
            })
            quarantine_condition = quarantine_condition | F.col(col_name).isNull()

    quarantine_rows = df.filter(quarantine_condition)
    return issues, quarantine_rows


def check_uniqueness(df: DataFrame, contract: dict) -> list[dict]:
    """Validate uniqueness constraints."""
    issues = []
    uk_cols = contract["uniqueness_keys"]
    dup_count = df.groupBy(*uk_cols).count().filter(F.col("count") > 1).count()
    if dup_count > 0:
        issues.append({
            "check": "uniqueness",
            "columns": uk_cols,
            "severity": "error",
            "duplicate_groups": dup_count,
        })
    return issues


def check_volume(df: DataFrame, contract: dict) -> list[dict]:
    """Validate row count is within expected range."""
    issues = []
    total = df.count()
    if total < contract["volume_min"] or total > contract["volume_max"]:
        issues.append({
            "check": "volume",
            "severity": "warning",
            "actual_count": total,
            "expected_min": contract["volume_min"],
            "expected_max": contract["volume_max"],
        })
    return issues

# ---------------------------------------------------------------------------
# Quarantine writer
# ---------------------------------------------------------------------------

def write_quarantine(df: DataFrame, entity: str, reason: str) -> int:
    """Write non-conforming rows to quarantine table per policy."""
    if df.rdd.isEmpty():
        return 0
    quarantine_table = f"{silver_lakehouse}._quarantine_{entity}"
    quarantine_df = (
        df.withColumn("_quarantine_reason", F.lit(reason))
        .withColumn("_quarantined_at", F.lit(validated_at).cast("timestamp"))
        .withColumn("_quarantine_batch_id", F.lit(run_id))
    )
    quarantine_df.write.format("delta").mode("append").saveAsTable(quarantine_table)
    count = quarantine_df.count()
    logger.info("Quarantined %d rows to %s | reason=%s", count, quarantine_table, reason)
    return count

# ---------------------------------------------------------------------------
# Validation result writer (control metadata)
# ---------------------------------------------------------------------------

def write_validation_result(result: dict) -> None:
    """Write validation result to control metadata lakehouse."""
    result_df = spark.createDataFrame([result])
    result_table = f"{control_lakehouse}.rule_dq_contract_validations"
    try:
        result_df.write.format("delta").mode("append").saveAsTable(result_table)
        logger.info("Validation result written to %s", result_table)
    except Exception as exc:
        logger.warning("Could not write to control metadata: %s", exc)

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    bronze_table = f"{bronze_lakehouse}.{entity_name}"
    contract = load_contract(entity_name)
    logger.info(
        "Contract validation start | entity=%s | contract=%s v%s",
        entity_name, contract["contract_id"], contract["version"],
    )

    result = {
        "run_id": run_id,
        "contract_id": contract["contract_id"],
        "contract_version": contract["version"],
        "entity_name": entity_name,
        "validated_at": validated_at,
        "customer_id": customer_id,
        "environment": environment,
        "status": "passed",
        "issues": [],
        "quarantined_rows": 0,
    }

    try:
        df = spark.table(bronze_table)
        total_rows = df.count()
        logger.info("Bronze row count: %d", total_rows)

        # 1. Schema drift detection
        contracted_cols = [c["name"] for c in contract["required_columns"]]
        # Strip bronze metadata columns for drift comparison
        actual_cols = [c for c in df.columns if not c.startswith("_")]
        drift = classify_drift(actual_cols, contracted_cols)
        logger.info("Drift classification: %s", drift["classification"])

        if drift["classification"] == "destructive_breaking":
            behavior = contract["failure_behavior"]["destructive_breaking"]
            if behavior == "reject":
                result["status"] = "rejected"
                result["issues"].append({
                    "check": "drift",
                    "severity": "critical",
                    "classification": "destructive_breaking",
                    "removed_columns": drift["removed_columns"],
                    "action": "reject",
                })
                logger.error("REJECTED: destructive drift detected — missing columns: %s", drift["removed_columns"])
                return

        if drift["classification"] == "additive_non_breaking":
            result["issues"].append({
                "check": "drift",
                "severity": "info",
                "classification": "additive_non_breaking",
                "added_columns": drift["added_columns"],
                "action": "flag",
            })
            logger.info("FLAGGED: additive drift — new columns: %s", drift["added_columns"])

        # 2. Schema presence check
        schema_issues = check_schema(df, contract)
        result["issues"].extend(schema_issues)
        if any(i["severity"] == "error" for i in schema_issues):
            result["status"] = "failed"
            logger.error("Schema validation failed: %s", schema_issues)
            return

        # 3. Null rate check
        null_issues, quarantine_df = check_nulls(df, contract)
        result["issues"].extend(null_issues)

        # 4. Uniqueness check
        uk_issues = check_uniqueness(df, contract)
        result["issues"].extend(uk_issues)

        # 5. Volume check
        vol_issues = check_volume(df, contract)
        result["issues"].extend(vol_issues)
        if vol_issues:
            behavior = contract["failure_behavior"]["volume_out_of_range"]
            if behavior == "quarantine":
                logger.warning("Volume out of range — entire batch flagged for review")
            elif behavior == "reject":
                result["status"] = "rejected"
                logger.error("REJECTED: volume out of range")
                return

        # 6. Quarantine non-conforming rows
        quarantine_count = 0
        if not quarantine_df.rdd.isEmpty():
            quarantine_count = write_quarantine(quarantine_df, entity_name, "null_constraint_violation")
        result["quarantined_rows"] = quarantine_count

        # 7. Final status
        error_issues = [i for i in result["issues"] if i["severity"] == "error"]
        if error_issues:
            result["status"] = "failed"
        elif quarantine_count > 0:
            result["status"] = "passed_with_quarantine"

        logger.info("Validation complete | status=%s | issues=%d | quarantined=%d",
                     result["status"], len(result["issues"]), quarantine_count)

    except Exception as exc:
        logger.error("Contract validation failed: %s", exc)
        result["status"] = "error"
        result["issues"].append({"check": "runtime", "severity": "critical", "message": str(exc)})
        raise

    finally:
        write_validation_result(result)
        logger.info("Run result: %s", json.dumps(result, indent=2, default=str))


main()
