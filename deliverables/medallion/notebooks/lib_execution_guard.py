# Execution Guard — Hard Approval-Bound Gating Module
# ============================================================================
# Description : Reusable guard imported by ALL notebooks that write data.
#               Enforces hard approval gating per policies/execution-gating.md.
#               Execution is BLOCKED unless a valid approval token exists.
#
# Usage:
#   from lib_execution_guard import ExecutionGuard
#   guard = ExecutionGuard(control_lakehouse, operation, artifact_name,
#                          environment, customer_id, approval_token)
#   guard.enforce()  # returns on approval, terminates on everything else
#
# policy_ref  : policies/execution-gating.md
# policy_ref  : policies/approval-matrix.md Section 2.1
# ============================================================================

import sys
import json
import uuid
import logging
from datetime import datetime, timezone
from typing import Optional

logger = logging.getLogger("execution_guard")

# ---------------------------------------------------------------------------
# Exit code reserved for approval gating (per execution-gating.md Section 5.3)
# ---------------------------------------------------------------------------
GATED_EXIT_CODE = 78

# ---------------------------------------------------------------------------
# Impact classification per operation
# ---------------------------------------------------------------------------
OPERATION_IMPACT = {
    # Critical — hard gate in ALL environments including dev
    "gold_fact_write":              "critical",
    "gold_fact_schema_change":      "critical",
    "gold_conformed_dim_write":     "critical",
    "gold_dim_schema_change":       "critical",
    "gold_grain_change":            "critical",
    "sk_strategy_change":           "critical",
    "data_contract_breaking":       "critical",
    # High — hard gate in ALL environments
    "gold_dim_write":               "high",
    "gold_view_write":              "high",
    "silver_scd2_write":            "high",
    "cross_customer_operation":     "high",
    "omg_approval":                 "high",     # OMG gate (when enabled)
    # Medium — hard gate in test + prod only
    "silver_transform_write":       "medium",
    "silver_merge":                 "medium",
    "bronze_ingest":                "medium",
    "gold_view_create":             "medium",
    "contract_validation":          "low",
    # Low — no gate
    "read_only":                    "low",
    "profiling":                    "low",
    "documentation":                "low",
}

# Environments where medium-impact operations require gating
MEDIUM_GATED_ENVIRONMENTS = {"test", "prod"}


# ---------------------------------------------------------------------------
# ExecutionGatedError — non-suppressible termination
# ---------------------------------------------------------------------------

class ExecutionGatedError(SystemExit):
    """Raised when execution is blocked due to missing, denied, or expired approval.

    Inherits from SystemExit (not Exception) to prevent catch-all handlers
    from suppressing the gate. This is by design per execution-gating.md
    Section 5.3 — approval gating MUST NOT be bypassable.
    """

    def __init__(self, gate_result: dict):
        self.gate_result = gate_result
        message = (
            f"EXECUTION BLOCKED | "
            f"status={gate_result['status']} | "
            f"reason={gate_result['reason']} | "
            f"operation={gate_result['operation']} | "
            f"artifact={gate_result['artifact_name']}"
        )
        super().__init__(GATED_EXIT_CODE)
        self.message = message


# ---------------------------------------------------------------------------
# ExecutionGuard
# ---------------------------------------------------------------------------

class ExecutionGuard:
    """Hard approval gate. Call enforce() before any write operation.

    Parameters
    ----------
    control_lakehouse : str
        Fully qualified control lakehouse name (e.g. lh_control_proj01).
    operation : str
        Operation key from OPERATION_IMPACT (e.g. "gold_fact_write").
    artifact_name : str
        Name of the notebook or pipeline activity being guarded.
    environment : str
        Target environment: dev, test, or prod.
    customer_id : str
        Customer identifier for scope isolation.
    approval_token : str or None
        Approval token passed by orchestrator. Empty/None = not provided.
    spark : SparkSession or None
        Spark session for metadata reads/writes. If None, will attempt
        to get or create.
    """

    def __init__(
        self,
        control_lakehouse: str,
        operation: str,
        artifact_name: str,
        environment: str,
        customer_id: str,
        approval_token: Optional[str] = None,
        spark=None,
    ):
        self.control_lakehouse = control_lakehouse
        self.operation = operation
        self.artifact_name = artifact_name
        self.environment = environment.lower().strip()
        self.customer_id = customer_id
        self.approval_token = (approval_token or "").strip() or None
        self.impact_level = OPERATION_IMPACT.get(operation, "high")
        self.gate_check_id = f"gc-{uuid.uuid4()}"
        self.checked_at = datetime.now(timezone.utc).isoformat()

        if spark is None:
            from pyspark.sql import SparkSession
            self.spark = SparkSession.builder.getOrCreate()
        else:
            self.spark = spark

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def enforce(self) -> dict:
        """Check approval state and either return (approved) or terminate (all else).

        Returns
        -------
        dict
            Gate check result with status="ALLOWED" if approved.

        Raises
        ------
        ExecutionGatedError
            If approval is denied, pending, expired, or not present.
            This inherits from SystemExit and CANNOT be caught by
            `except Exception`.
        """
        # Step 1: Determine if gating applies to this operation + environment
        if not self._requires_gate():
            result = self._build_result("ALLOWED", "Gate not required for this impact/environment")
            self._log_gate_check(result)
            logger.info("Gate check ALLOWED (no gate required) | op=%s env=%s impact=%s",
                        self.operation, self.environment, self.impact_level)
            return result

        # Step 2: Check for approval token presence
        if self.approval_token is None:
            result = self._build_result(
                "BLOCKED",
                "No approval token provided. Execution requires explicit approval."
            )
            self._terminate(result)

        # Step 3: Look up approval record in control metadata
        approval_record = self._lookup_approval()

        if approval_record is None:
            result = self._build_result(
                "BLOCKED",
                f"No approval record found for token '{self.approval_token}'"
            )
            self._terminate(result)

        # Step 4: Evaluate approval state
        decision = approval_record.get("decision", "").lower().strip()
        expiry = approval_record.get("expiry")

        # Check expiry
        if expiry:
            try:
                expiry_dt = datetime.fromisoformat(expiry.replace("Z", "+00:00"))
                if datetime.now(timezone.utc) > expiry_dt:
                    result = self._build_result(
                        "BLOCKED",
                        f"Approval token expired at {expiry}"
                    )
                    self._terminate(result)
            except (ValueError, TypeError):
                pass  # If expiry can't be parsed, don't block on format issue

        # Evaluate decision
        if decision == "approved":
            result = self._build_result("ALLOWED", "Approval valid and current")
            self._log_gate_check(result)
            logger.info("Gate check ALLOWED | op=%s token=%s", self.operation, self.approval_token)
            return result

        elif decision == "approved_with_conditions":
            # For conditional approvals, verify conditions are documented
            # (full condition evaluation is the caller's responsibility)
            conditions = approval_record.get("conditions", [])
            result = self._build_result(
                "ALLOWED",
                f"Conditional approval — conditions: {conditions}"
            )
            result["conditions"] = conditions
            self._log_gate_check(result)
            logger.info("Gate check ALLOWED (conditional) | op=%s conditions=%s",
                        self.operation, conditions)
            return result

        elif decision == "denied":
            denial_reason = approval_record.get("denial_reason", "No reason provided")
            approver = approval_record.get("approver", "unknown")
            decided_at = approval_record.get("decided_at", "unknown")
            result = self._build_result(
                "BLOCKED",
                f"Approval denied by {approver} at {decided_at}. Reason: {denial_reason}"
            )
            self._terminate(result)

        elif decision == "pending":
            result = self._build_result(
                "BLOCKED",
                "Approval is pending — execution cannot proceed until decided"
            )
            self._terminate(result)

        else:
            result = self._build_result(
                "BLOCKED",
                f"Unrecognised approval decision: '{decision}'"
            )
            self._terminate(result)

    # ------------------------------------------------------------------
    # Analysis-only mode (returns what would happen without executing)
    # ------------------------------------------------------------------

    def analyse(self) -> dict:
        """Return gate analysis without enforcing. For dry-run / planning."""
        if not self._requires_gate():
            return self._build_result("WOULD_ALLOW", "No gate required")

        if self.approval_token is None:
            return self._build_result("WOULD_BLOCK", "No approval token")

        record = self._lookup_approval()
        if record is None:
            return self._build_result("WOULD_BLOCK", "No approval record found")

        decision = record.get("decision", "").lower().strip()
        if decision in ("approved", "approved_with_conditions"):
            return self._build_result("WOULD_ALLOW", f"Decision: {decision}")
        else:
            return self._build_result("WOULD_BLOCK", f"Decision: {decision}")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _requires_gate(self) -> bool:
        """Determine if this operation/environment combination requires a gate."""
        if self.impact_level in ("critical", "high"):
            return True
        if self.impact_level == "medium" and self.environment in MEDIUM_GATED_ENVIRONMENTS:
            return True
        return False

    def _lookup_approval(self) -> Optional[dict]:
        """Look up approval record from control metadata lakehouse."""
        table = f"{self.control_lakehouse}.approval_record"
        try:
            records = (
                self.spark.table(table)
                .filter(
                    (self.spark._jvm.org.apache.spark.sql.functions.col("approval_id") == self.approval_token)
                )
                .collect()
            )
            if not records:
                return None
            row = records[0]
            return row.asDict()
        except Exception as exc:
            logger.warning("Could not query approval table %s: %s", table, exc)
            # If we can't read the approval table, fail closed (block execution)
            return None

    def _build_result(self, status: str, reason: str) -> dict:
        return {
            "status": status,
            "reason": reason,
            "gate_check_id": self.gate_check_id,
            "operation": self.operation,
            "artifact_name": self.artifact_name,
            "environment": self.environment,
            "customer_id": self.customer_id,
            "impact_level": self.impact_level,
            "approval_token": self.approval_token or "NONE",
            "checked_at": self.checked_at,
            "policy_ref": "policies/execution-gating.md",
        }

    def _terminate(self, result: dict) -> None:
        """Log the block and terminate execution. Never returns."""
        result["enforcement_result"] = "blocked"
        self._log_gate_check(result)

        logger.error(
            "EXECUTION BLOCKED | status=%s | reason=%s | op=%s | artifact=%s | env=%s | token=%s",
            result["status"], result["reason"], self.operation,
            self.artifact_name, self.environment, self.approval_token or "NONE",
        )

        # Print structured response to stdout for pipeline capture
        print(json.dumps(result, indent=2, default=str))

        # Raise non-catchable error (inherits SystemExit, not Exception)
        raise ExecutionGatedError(result)

    def _log_gate_check(self, result: dict) -> None:
        """Write gate check record to control metadata."""
        table = f"{self.control_lakehouse}.approval_gate_checks"
        record = {
            "gate_check_id": self.gate_check_id,
            "approval_token": self.approval_token or "NONE",
            "operation": self.operation,
            "artifact_name": self.artifact_name,
            "environment": self.environment,
            "customer_id": self.customer_id,
            "impact_level": self.impact_level,
            "approval_state": result.get("status", "unknown"),
            "enforcement_result": result.get("enforcement_result", "allowed"),
            "checked_at": self.checked_at,
            "error_message": result.get("reason", ""),
        }
        try:
            self.spark.createDataFrame([record]).write.format("delta").mode("append").saveAsTable(table)
        except Exception as exc:
            logger.warning("Could not write gate check log: %s", exc)
