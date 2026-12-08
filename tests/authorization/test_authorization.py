
"""Tests for backend reviewer authorization."""

import pytest

from hitl_assessment.authorization import (
    Reviewer,
    AuthorizationError,
    authorize_reviewer,
)


def test_authorized_reviewer_is_accepted():
    reviewer = Reviewer(
        reviewer_id="reviewer-001",
        roles=frozenset({"refund_reviewer"}),
        authenticated=True,
    )

    assert authorize_reviewer(
        reviewer,
        "refund_reviewer",
    ) is True


def test_unauthenticated_reviewer_is_rejected():
    reviewer = Reviewer(
        reviewer_id="reviewer-002",
        roles=frozenset({"refund_reviewer"}),
        authenticated=False,
    )

    with pytest.raises(AuthorizationError):
        authorize_reviewer(reviewer, "refund_reviewer")


def test_reviewer_without_required_role_is_rejected():
    reviewer = Reviewer(
        reviewer_id="reviewer-003",
        roles=frozenset({"support_agent"}),
        authenticated=True,
    )

    with pytest.raises(AuthorizationError):
        authorize_reviewer(reviewer, "refund_reviewer")


def test_blank_reviewer_identity_is_rejected():
    reviewer = Reviewer(
        reviewer_id="",
        roles=frozenset({"refund_reviewer"}),
        authenticated=True,
    )

    with pytest.raises(AuthorizationError):
        authorize_reviewer(reviewer, "refund_reviewer")


def test_reviewer_with_multiple_roles_can_be_authorized():
    reviewer = Reviewer(
        reviewer_id="reviewer-004",
        roles=frozenset({
            "support_agent",
            "refund_reviewer",
        }),
        authenticated=True,
    )

    assert authorize_reviewer(
        reviewer,
        "refund_reviewer",
    ) is True
