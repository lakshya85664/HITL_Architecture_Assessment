
"""Tests for assessment report generation."""

import json

from hitl_assessment.report import generate_assessment_report


ARCHITECTURE = "examples/support_agent_architecture.json"
RUBRIC = "rubric/hitl_readiness_v1.yaml"


def test_report_is_generated_with_expected_summary(tmp_path):
    report = generate_assessment_report(
        ARCHITECTURE,
        RUBRIC,
        str(tmp_path),
    )

    assert report["architecture_id"] == "SUPPORT-AGENT-001"
    assert report["total_controls"] == 10
    assert report["passed_controls"] == 0
    assert report["failed_controls"] == 10
    assert report["total_findings"] == 10
    assert len(report["critical_blockers"]) == 4
    assert report["readiness_status"] == "not_ready"


def test_report_json_is_valid_and_recoverable(tmp_path):
    generate_assessment_report(
        ARCHITECTURE,
        RUBRIC,
        str(tmp_path),
    )

    report_path = tmp_path / "assessment_report.json"

    assert report_path.exists()

    saved_report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert saved_report["score"] == 22.0
    assert saved_report["readiness_status"] == "not_ready"


def test_report_contains_all_evidence_references(tmp_path):
    report = generate_assessment_report(
        ARCHITECTURE,
        RUBRIC,
        str(tmp_path),
    )

    assert len(report["control_evidence"]) == 10
    assert len(report["finding_evidence"]) == 10
    assert report["snapshot_evidence"].startswith("EVID-")
