
"""Tests for safe workflow recovery and escalation."""

import pytest

from hitl_assessment.recovery import (
    determine_recovery,
    RecoveryAction,
)
from hitl_assessment.idempotency import ExecutionStatus


@pytest.mark.parametrize(
    "approval_status,execution_status,expected_action",
    [
        (
            "pending",
            "pending",
            RecoveryAction.WAIT_FOR_REVIEWER,
        ),
        (
            "expired",
            "pending",
            RecoveryAction.ESCALATE_TO_HUMAN,
        ),
        (
            "rejected",
            "pending",
            RecoveryAction.NO_ACTION_REQUIRED,
        ),
        (
            "approved",
            "failed",
            RecoveryAction.RECONCILE_BEFORE_RETRY,
        ),
        (
            "approved",
            "partial",
            RecoveryAction.MANUAL_REVIEW_REQUIRED,
        ),
        (
            "approved",
            "pending",
            RecoveryAction.MANUAL_REVIEW_REQUIRED,
        ),
        (
            "approved",
            "completed",
            RecoveryAction.NO_ACTION_REQUIRED,
        ),
        (
            "unknown",
            "completed",
            RecoveryAction.MANUAL_REVIEW_REQUIRED,
        ),
    ],
)
def test_recovery_action_for_workflow_state(
    approval_status,
    execution_status,
    expected_action,
):
    decision = determine_recovery(
        approval_status,
        execution_status,
    )

    assert decision.action == expected_action


@pytest.mark.parametrize(
    "approval_status,execution_status",
    [
        ("pending", "pending"),
        ("expired", "pending"),
        ("rejected", "pending"),
        ("approved", "failed"),
        ("approved", "partial"),
        ("approved", "pending"),
        ("approved", "completed"),
        ("unknown", "unknown"),
    ],
)
def test_automatic_retry_is_never_allowed(
    approval_status,
    execution_status,
):
    decision = determine_recovery(
        approval_status,
        execution_status,
    )

    assert decision.automatic_retry_allowed is False


def test_failed_execution_requires_reconciliation():
    decision = determine_recovery(
        "approved",
        ExecutionStatus.FAILED.value,
    )

    assert decision.action == RecoveryAction.RECONCILE_BEFORE_RETRY
    assert "reconcile" in decision.reason.lower()
    assert decision.automatic_retry_allowed is False


def test_partial_execution_requires_manual_review():
    decision = determine_recovery(
        "approved",
        ExecutionStatus.PARTIAL.value,
    )

    assert decision.action == RecoveryAction.MANUAL_REVIEW_REQUIRED
    assert decision.automatic_retry_allowed is False
