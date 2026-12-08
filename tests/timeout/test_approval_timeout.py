
"""Tests for approval timeout and fail-closed behavior."""

from datetime import timedelta, timezone, datetime

import pytest

from hitl_assessment.approval_workflow import (
    ApprovalWorkflow,
    ApprovalWorkflowError,
)
from hitl_assessment.authorization import Reviewer
from hitl_assessment.models import ApprovalStatus


def create_workflow_request(workflow, timeout_seconds=300):
    return workflow.create_request(
        action_type="issue_refund",
        payload={"amount": 500, "currency": "INR"},
        payload_version="1",
        required_role="refund_reviewer",
        timeout_seconds=timeout_seconds,
    )


def test_missing_reviewer_response_expires():
    workflow = ApprovalWorkflow()
    request = create_workflow_request(workflow)

    # Simulate the timeout having elapsed.
    request.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)

    result = workflow.expire_pending(request.request_id)

    assert result.status == ApprovalStatus.EXPIRED
    assert result.status != ApprovalStatus.APPROVED


def test_late_approval_is_rejected():
    workflow = ApprovalWorkflow()
    request = create_workflow_request(workflow)

    reviewer = Reviewer(
        reviewer_id="reviewer-001",
        roles=frozenset({"refund_reviewer"}),
        authenticated=True,
    )

    request.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)

    with pytest.raises(ApprovalWorkflowError, match="expired"):
        workflow.decide(
            request.request_id,
            reviewer,
            approved=True,
        )

    assert request.status == ApprovalStatus.EXPIRED


def test_unexpired_request_remains_pending_without_decision():
    workflow = ApprovalWorkflow()
    request = create_workflow_request(workflow)

    result = workflow.expire_pending(request.request_id)

    assert result.status == ApprovalStatus.PENDING


def test_zero_timeout_is_rejected():
    workflow = ApprovalWorkflow()

    with pytest.raises(ApprovalWorkflowError):
        create_workflow_request(workflow, timeout_seconds=0)


def test_expired_request_cannot_be_approved():
    workflow = ApprovalWorkflow()
    request = create_workflow_request(workflow)

    reviewer = Reviewer(
        reviewer_id="reviewer-002",
        roles=frozenset({"refund_reviewer"}),
        authenticated=True,
    )

    request.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)

    with pytest.raises(ApprovalWorkflowError):
        workflow.decide(
            request.request_id,
            reviewer,
            approved=True,
        )

    assert request.status == ApprovalStatus.EXPIRED
