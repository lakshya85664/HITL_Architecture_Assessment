
"""Tests for approval payload integrity."""

import pytest

from hitl_assessment.payload_binding import (
    calculate_payload_hash,
    verify_approved_payload,
    PayloadBindingError,
)


def test_same_payload_and_version_are_accepted():
    payload = {"amount": 500, "currency": "INR"}

    approved_hash = calculate_payload_hash(payload, "1")

    assert verify_approved_payload(
        approved_hash,
        payload,
        "1",
    ) is True


def test_modified_payload_is_rejected():
    original = {"amount": 500, "currency": "INR"}
    modified = {"amount": 5000, "currency": "INR"}

    approved_hash = calculate_payload_hash(original, "1")

    with pytest.raises(PayloadBindingError):
        verify_approved_payload(
            approved_hash,
            modified,
            "1",
        )


def test_modified_payload_version_is_rejected():
    payload = {"amount": 500, "currency": "INR"}

    approved_hash = calculate_payload_hash(payload, "1")

    with pytest.raises(PayloadBindingError):
        verify_approved_payload(
            approved_hash,
            payload,
            "2",
        )


def test_payload_hash_is_deterministic():
    first = {"amount": 500, "currency": "INR"}
    second = {"currency": "INR", "amount": 500}

    assert calculate_payload_hash(first, "1") == (
        calculate_payload_hash(second, "1")
    )


def test_blank_payload_version_is_rejected():
    with pytest.raises(PayloadBindingError):
        calculate_payload_hash({"amount": 500}, " ")


def test_invalid_approval_hash_is_rejected():
    with pytest.raises(PayloadBindingError):
        verify_approved_payload(
            "invalid",
            {"amount": 500},
            "1",
        )
