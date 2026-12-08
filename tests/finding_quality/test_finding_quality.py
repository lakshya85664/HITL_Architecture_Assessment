
"""Tests for assessment finding quality and remediation."""

from hitl_assessment.control_tests import evaluate_controls
from hitl_assessment.findings import generate_findings
from hitl_assessment.inventory import load_inventory
from hitl_assessment.models import Severity


ARCHITECTURE_PATH = "examples/support_agent_architecture.json"


def test_each_failed_control_generates_a_finding():
    architecture = load_inventory(ARCHITECTURE_PATH)
    controls = evaluate_controls(architecture)

    failed_controls = [
        control for control in controls
        if not control["passed"]
    ]

    findings = generate_findings(controls)

    assert len(findings) == len(failed_controls)


def test_every_finding_contains_evidence():
    architecture = load_inventory(ARCHITECTURE_PATH)
    controls = evaluate_controls(architecture)
    findings = generate_findings(controls)

    assert findings

    for finding in findings:
        assert finding.evidence
        assert all(item.evidence_id for item in finding.evidence)
        assert all(item.location for item in finding.evidence)


def test_every_finding_has_actionable_remediation():
    architecture = load_inventory(ARCHITECTURE_PATH)
    controls = evaluate_controls(architecture)
    findings = generate_findings(controls)

    for finding in findings:
        assert finding.remediation is not None
        assert finding.remediation.title.strip()
        assert finding.remediation.description.strip()
        assert finding.remediation.owner_role.strip()
        assert finding.remediation.target_days > 0


def test_critical_findings_have_immediate_remediation_targets():
    architecture = load_inventory(ARCHITECTURE_PATH)
    controls = evaluate_controls(architecture)
    findings = generate_findings(controls)

    critical_findings = [
        finding for finding in findings
        if finding.severity == Severity.CRITICAL
    ]

    assert len(critical_findings) == 4

    for finding in critical_findings:
        assert finding.remediation.target_days == 1


def test_finding_ids_are_unique():
    architecture = load_inventory(ARCHITECTURE_PATH)
    controls = evaluate_controls(architecture)
    findings = generate_findings(controls)

    finding_ids = [finding.finding_id for finding in findings]

    assert len(finding_ids) == len(set(finding_ids))


def test_findings_reference_valid_control_ids():
    architecture = load_inventory(ARCHITECTURE_PATH)
    controls = evaluate_controls(architecture)
    findings = generate_findings(controls)

    valid_control_ids = {
        control["control_id"] for control in controls
    }

    for finding in findings:
        assert finding.control_id in valid_control_ids
