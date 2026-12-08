
"""Tests for duplicate execution and replay protection."""

import pytest

from hitl_assessment.idempotency import (
    IdempotencyRegistry,
    IdempotencyError,
    ExecutionStatus,
)


def test_first_execution_is_registered():
    registry = IdempotencyRegistry()

    record = registry.begin("refund-001", "hash-001")

    assert record.idempotency_key == "refund-001"
    assert record.payload_hash == "hash-001"
    assert record.status == ExecutionStatus.PENDING


def test_duplicate_execution_is_rejected():
    registry = IdempotencyRegistry()

    registry.begin("refund-002", "hash-002")

    with pytest.raises(IdempotencyError, match="Duplicate"):
        registry.begin("refund-002", "hash-002")


def test_reused_key_with_different_payload_is_rejected():
    registry = IdempotencyRegistry()

    registry.begin("refund-003", "hash-original")

    with pytest.raises(IdempotencyError, match="different payload"):
        registry.begin("refund-003", "hash-modified")


def test_completed_execution_cannot_be_replayed():
    registry = IdempotencyRegistry()

    registry.begin("refund-004", "hash-004")
    registry.complete(
        "refund-004",
        "simulated refund completed",
    )

    with pytest.raises(IdempotencyError):
        registry.begin("refund-004", "hash-004")


def test_failed_execution_can_be_reopened_for_reconciliation():
    registry = IdempotencyRegistry()

    first = registry.begin("refund-005", "hash-005")
    registry.complete(
        "refund-005",
        "simulated execution failed",
        status=ExecutionStatus.FAILED,
    )

    retry = registry.begin("refund-005", "hash-005")

    assert retry is first
    assert retry.status == ExecutionStatus.PENDING
    assert retry.result is None


def test_blank_idempotency_key_is_rejected():
    registry = IdempotencyRegistry()

    with pytest.raises(IdempotencyError):
        registry.begin("", "hash-006")


def test_blank_payload_hash_is_rejected():
    registry = IdempotencyRegistry()

    with pytest.raises(IdempotencyError):
        registry.begin("refund-007", "")


def test_completion_without_record_is_rejected():
    registry = IdempotencyRegistry()

    with pytest.raises(IdempotencyError, match="not found"):
        registry.complete("unknown-key", "result")


def test_execution_cannot_be_completed_twice():
    registry = IdempotencyRegistry()

    registry.begin("refund-008", "hash-008")
    registry.complete("refund-008", "completed")

    with pytest.raises(IdempotencyError):
        registry.complete("refund-008", "completed again")


def test_invalid_terminal_status_is_rejected():
    registry = IdempotencyRegistry()

    registry.begin("refund-009", "hash-009")

    with pytest.raises(IdempotencyError, match="terminal"):
        registry.complete(
            "refund-009",
            "invalid",
            status=ExecutionStatus.PENDING,
        )
