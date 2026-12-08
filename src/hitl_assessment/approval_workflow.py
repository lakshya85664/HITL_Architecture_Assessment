
"""Fail-closed human approval workflow with replay protection."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from threading import RLock
from typing import Any
from uuid import uuid4

from hitl_assessment.authorization import (
    Reviewer,
    authorize_reviewer,
)
from hitl_assessment.models import ApprovalStatus
from hitl_assessment.payload_binding import (
    calculate_payload_hash,
    verify_approved_payload,
)


class ApprovalWorkflowError(Exception):
    """Raised when an approval workflow operation is invalid."""


@dataclass
class ApprovalRequest:
    request_id: str
    action_type: str
    payload: dict[str, Any]
    payload_version: str
    payload_hash: str
    required_role: str
    expires_at: datetime
    status: ApprovalStatus = ApprovalStatus.PENDING
    reviewer_id: str | None = None
    decision_at: datetime | None = None


@dataclass
class ApprovalWorkflow:
    """Thread-safe in-memory approval workflow."""

    _requests: dict[str, ApprovalRequest] = field(default_factory=dict)
    _lock: RLock = field(default_factory=RLock)

    def create_request(
        self,
        action_type: str,
        payload: dict[str, Any],
        payload_version: str,
        required_role: str,
        timeout_seconds: int = 300,
    ) -> ApprovalRequest:
        if timeout_seconds <= 0:
            raise ApprovalWorkflowError(
                "Timeout must be greater than zero."
            )

        payload_hash = calculate_payload_hash(
            payload,
            payload_version,
        )

        request = ApprovalRequest(
            request_id=f"APR-{uuid4().hex[:12].upper()}",
            action_type=action_type,
            payload=payload.copy(),
            payload_version=payload_version,
            payload_hash=payload_hash,
            required_role=required_role,
            expires_at=datetime.now(timezone.utc)
            + timedelta(seconds=timeout_seconds),
        )

        with self._lock:
            self._requests[request.request_id] = request

        return request

    def get_request(self, request_id: str) -> ApprovalRequest:
        with self._lock:
            request = self._requests.get(request_id)

            if request is None:
                raise ApprovalWorkflowError(
                    "Approval request not found."
                )

            return request

    def decide(
        self,
        request_id: str,
        reviewer: Reviewer,
        approved: bool,
    ) -> ApprovalRequest:
        with self._lock:
            request = self.get_request(request_id)

            if request.status != ApprovalStatus.PENDING:
                raise ApprovalWorkflowError(
                    f"Request is already {request.status.value}."
                )

            now = datetime.now(timezone.utc)

            if now >= request.expires_at:
                request.status = ApprovalStatus.EXPIRED
                raise ApprovalWorkflowError(
                    "Approval request has expired."
                )

            authorize_reviewer(
                reviewer,
                request.required_role,
            )

            verify_approved_payload(
                request.payload_hash,
                request.payload,
                request.payload_version,
            )

            request.status = (
                ApprovalStatus.APPROVED
                if approved
                else ApprovalStatus.REJECTED
            )
            request.reviewer_id = reviewer.reviewer_id
            request.decision_at = now

            return request

    def expire_pending(self, request_id: str) -> ApprovalRequest:
        """Expire overdue requests. Missing responses never approve."""

        with self._lock:
            request = self.get_request(request_id)

            if request.status != ApprovalStatus.PENDING:
                return request

            if datetime.now(timezone.utc) >= request.expires_at:
                request.status = ApprovalStatus.EXPIRED

            return request

    def verify_before_execution(
        self,
        request_id: str,
        current_payload: dict[str, Any],
        current_version: str,
    ) -> bool:
        """Require approval and recheck the reviewed payload."""

        with self._lock:
            request = self.get_request(request_id)

            if request.status != ApprovalStatus.APPROVED:
                raise ApprovalWorkflowError(
                    "Execution requires an approved request."
                )

            verify_approved_payload(
                request.payload_hash,
                current_payload,
                current_version,
            )

            return True
    