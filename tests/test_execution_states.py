
"""Tests for explicit execution-state coverage (HITL-08)."""

from hitl_assessment.control_tests import evaluate_controls
from hitl_assessment.models import ArchitectureInventory


REQUIRED_STATES = {
    "pending",
    "rejected",
    "expired",
    "partial",
    "failed",
}


def make_architecture(execution_states):
    """Build a minimal architecture inventory for control testing."""

    return ArchitectureInventory(
        architecture_id="TEST-ARCH-001",
        architecture_name="Test Architecture",
        version="1.0",
        execution_states=execution_states,
    )


def get_hitl_08(architecture):
    """Return the HITL-08 control result."""

    results = evaluate_controls(architecture)
    return next(
        result
        for result in results
        if result["control_id"] == "HITL-08"
    )


def test_missing_execution_states_are_detected():
    architecture = make_architecture(
        ["pending", "rejected", "expired"]
    )

    result = get_hitl_08(architecture)

    assert result["passed"] is False
    assert result["evidence"]["missing_states"] == [
        "failed",
        "partial",
    ]


def test_all_required_execution_states_pass():
    architecture = make_architecture(sorted(REQUIRED_STATES))

    result = get_hitl_08(architecture)

    assert result["passed"] is True
    assert result["evidence"]["missing_states"] == []
    assert set(result["evidence"]["implemented_states"]) == REQUIRED_STATES


def test_execution_state_names_are_normalized():
    architecture = make_architecture([
        " PENDING ",
        "REJECTED",
        "Expired",
        " Partial ",
        "FAILED",
    ])

    result = get_hitl_08(architecture)

    assert result["passed"] is True
    assert result["evidence"]["missing_states"] == []
