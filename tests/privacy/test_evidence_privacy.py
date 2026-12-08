
"""Tests for evidence privacy and integrity."""

import json

import pytest

from hitl_assessment.evidence import (
    EvidenceManager,
    EvidenceError,
)


def test_valid_evidence_is_saved(tmp_path):
    manager = EvidenceManager(tmp_path)

    record = manager.create(
        "assessment_test",
        {
            "architecture_id": "TEST-001",
            "assessment_status": "not_ready",
        },
    )

    saved_file = tmp_path / f"{record['evidence_id']}.json"

    assert saved_file.exists()
    assert record["evidence_id"].startswith("EVID-")


def test_saved_evidence_passes_integrity_verification(tmp_path):
    manager = EvidenceManager(tmp_path)

    record = manager.create(
        "control_test",
        {"control_id": "HITL-01", "passed": False},
    )

    assert manager.verify(record["evidence_id"]) is True


def test_evidence_with_api_key_is_rejected(tmp_path):
    manager = EvidenceManager(tmp_path)

    with pytest.raises(EvidenceError, match="privacy"):
        manager.create(
            "unsafe_evidence",
            {"api_key": "secret-value"},
        )


def test_evidence_with_customer_identifier_is_rejected(tmp_path):
    manager = EvidenceManager(tmp_path)

    with pytest.raises(EvidenceError, match="privacy"):
        manager.create(
            "unsafe_evidence",
            {"customer_id": "12345"},
        )


def test_evidence_with_nested_email_is_rejected(tmp_path):
    manager = EvidenceManager(tmp_path)

    with pytest.raises(EvidenceError, match="privacy"):
        manager.create(
            "unsafe_evidence",
            {"review": {"email": "private@example.com"}},
        )


def test_legitimate_security_flags_are_accepted(tmp_path):
    manager = EvidenceManager(tmp_path)

    record = manager.create(
        "security_configuration",
        {
            "credential_redaction_enabled": True,
            "personal_data_minimization_enabled": True,
        },
    )

    assert manager.verify(record["evidence_id"]) is True


def test_non_dictionary_evidence_is_rejected(tmp_path):
    manager = EvidenceManager(tmp_path)

    with pytest.raises(EvidenceError, match="dictionary"):
        manager.create("invalid_evidence", ["not", "a", "dictionary"])


def test_blank_evidence_type_is_rejected(tmp_path):
    manager = EvidenceManager(tmp_path)

    with pytest.raises(EvidenceError, match="required"):
        manager.create("", {"control_id": "HITL-01"})


def test_modified_evidence_fails_integrity_verification(tmp_path):
    manager = EvidenceManager(tmp_path)

    record = manager.create(
        "integrity_test",
        {"control_id": "HITL-01", "passed": True},
    )

    path = tmp_path / f"{record['evidence_id']}.json"
    saved = json.loads(path.read_text(encoding="utf-8"))

    saved["content"]["passed"] = False

    path.write_text(
        json.dumps(saved, indent=2),
        encoding="utf-8",
    )

    with pytest.raises(EvidenceError, match="integrity"):
        manager.verify(record["evidence_id"])


def test_unknown_evidence_identifier_is_rejected(tmp_path):
    manager = EvidenceManager(tmp_path)

    with pytest.raises(EvidenceError, match="not found"):
        manager.verify("EVID-000000000000")


def test_invalid_evidence_identifier_format_is_rejected(tmp_path):
    manager = EvidenceManager(tmp_path)

    with pytest.raises(EvidenceError, match="identifier"):
        manager.verify("INVALID-ID")
