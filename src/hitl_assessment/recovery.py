
"""Safe recovery and escalation decisions for interrupted workflows."""

from dataclasses import dataclass
from enum import Enum

from hitl_assessment.idempotency import ExecutionStatus


class RecoveryAction(str, Enum):
    WAIT_FOR_REVIEWER = "wait_for_reviewer"
    ESCALATE_TO_HUMAN = "escalate_to_human"
    RECONCILE_BEFORE_RETRY = "reconcile_before_retry"
    MANUAL_REVIEW_REQUIRED = "manual_review_required"
    NO_ACTION_REQUIRED = "no_action_required"


@dataclass(frozen=True)
class RecoveryDecision:
    action: RecoveryAction
    reason: str
    automatic_retry_allowed: bool


def determine_recovery(
    approval_status: str,
    execution_status: str,
) -> RecoveryDecision:
    """Determine a safe recovery action from current workflow states."""

    if approval_status == "pending":
        return RecoveryDecision(
            action=RecoveryAction.WAIT_FOR_REVIEWER,
            reason="A human decision is still pending.",
            automatic_retry_allowed=False,
        )

    if approval_status == "expired":
        return RecoveryDecision(
            action=RecoveryAction.ESCALATE_TO_HUMAN,
            reason="Reviewer response deadline expired.",
            automatic_retry_allowed=False,
        )

    if approval_status == "rejected":
        return RecoveryDecision(
            action=RecoveryAction.NO_ACTION_REQUIRED,
            reason="The reviewer rejected the action.",
            automatic_retry_allowed=False,
        )

    if approval_status != "approved":
        return RecoveryDecision(
            action=RecoveryAction.MANUAL_REVIEW_REQUIRED,
            reason="Approval state is unknown or invalid.",
            automatic_retry_allowed=False,
        )

    if execution_status == ExecutionStatus.FAILED.value:
        return RecoveryDecision(
            action=RecoveryAction.RECONCILE_BEFORE_RETRY,
            reason="Execution failed; reconcile external state first.",
            automatic_retry_allowed=False,
        )

    if execution_status == ExecutionStatus.PARTIAL.value:
        return RecoveryDecision(
            action=RecoveryAction.MANUAL_REVIEW_REQUIRED,
            reason="Execution was partial and requires human reconciliation.",
            automatic_retry_allowed=False,
        )

    if execution_status == ExecutionStatus.PENDING.value:
        return RecoveryDecision(
            action=RecoveryAction.MANUAL_REVIEW_REQUIRED,
            reason="Execution is pending; inspect before continuing.",
            automatic_retry_allowed=False,
        )

    if execution_status == ExecutionStatus.COMPLETED.value:
        return RecoveryDecision(
            action=RecoveryAction.NO_ACTION_REQUIRED,
            reason="Execution completed successfully.",
            automatic_retry_allowed=False,
        )

    return RecoveryDecision(
        action=RecoveryAction.MANUAL_REVIEW_REQUIRED,
        reason="Execution state is unknown.",
        automatic_retry_allowed=False,
    )
