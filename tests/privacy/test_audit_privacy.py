
"""Tests for audit privacy and hash-chain security."""

import json

import pytest

from hitl_assessment.audit import (
    AuditError,
    AuditLogger,
    validate_metadata,
    GENESIS_HASH,
)


@pytest.mark.parametrize(
    "sensitive_key",
    [
        "password",
        "passwd",
        "secret",
        "token",
        "api_key",
        "access_token",
        "refresh_token",
        "auth_token",
        "customer_id",
        "email",
        "phone",
        "address",
    ],
)
def test_sensitive_metadata_keys_are_rejected(sensitive_key):
    with pytest.raises(AuditError):
        validate_metadata({sensitive_key: "sensitive-value"})


def test_nested_sensitive_metadata_is_rejected():
    metadata = {
        "assessment": {
            "review": {
                "customer_id": "12345"
            }
        }
    }

    with pytest.raises(AuditError):
        validate_metadata(metadata)


def test_sensitive_metadata_inside_list_is_rejected():
    metadata = {
        "reviewers": [
            {"reviewer_role": "refund_reviewer"},
            {"email": "private@example.com"},
        ]
    }

    with pytest.raises(AuditError):
        validate_metadata(metadata)


def test_legitimate_security_configuration_is_accepted():
    metadata = {
        "credential_redaction_enabled": True,
        "personal_data_minimization_enabled": True,
        "audit_logging_enabled": True,
    }

    validate_metadata(metadata)


def test_unsupported_metadata_value_is_rejected():
    with pytest.raises(AuditError):
        validate_metadata({"unsupported": object()})


def test_audit_logger_creates_hash_chained_events(tmp_path):
    logger = AuditLogger(tmp_path / "audit.jsonl")

    first = logger.append(
        "assessment_started",
        {"architecture_id": "TEST-001"},
    )

    second = logger.append(
        "assessment_completed",
        {"readiness_status": "not_ready"},
    )

    assert first["previous_hash"] == GENESIS_HASH
    assert second["previous_hash"] == first["event_hash"]
    assert len(first["event_hash"]) == 64
    assert logger.verify_integrity() is True


def test_audit_logger_rejects_sensitive_metadata(tmp_path):
    logger = AuditLogger(tmp_path / "audit.jsonl")

    with pytest.raises(AuditError):
        logger.append(
            "unsafe_event",
            {"api_key": "secret-value"},
        )

    assert logger.read_events() == []


def test_modified_audit_event_fails_integrity_check(tmp_path):
    path = tmp_path / "audit.jsonl"
    logger = AuditLogger(path)

    logger.append(
        "assessment_started",
        {"architecture_id": "TEST-002"},
    )

    event = json.loads(path.read_text(encoding="utf-8"))
    event["metadata"]["architecture_id"] = "MODIFIED"

    path.write_text(
        json.dumps(event) + "\n",
        encoding="utf-8",
    )

    with pytest.raises(AuditError, match="hash mismatch"):
        logger.verify_integrity()
