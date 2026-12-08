
import json

import pytest

from dashboard import app


@pytest.fixture
def assessment_files(tmp_path, monkeypatch):
    """Create an isolated report and evidence snapshot for testing."""

    reports_dir = tmp_path / "reports"
    snapshots_dir = tmp_path / "evidence" / "snapshots"

    reports_dir.mkdir(parents=True)
    snapshots_dir.mkdir(parents=True)

    report = {
        "assessment_id": "ASSESS-TEST-001",
        "architecture_id": "TEST-AGENT",
        "score": 75.0,
        "readiness_status": "conditionally_ready",
        "critical_blockers": [],
        "control_evidence": ["EVID-CONTROL-001"],
        "finding_evidence": ["EVID-FINDING-001"],
        "snapshot_evidence": "EVID-SNAPSHOT-001",
    }

    snapshot = {
        "evidence_id": "EVID-SNAPSHOT-001",
        "evidence_type": "assessment_snapshot",
        "content": {
            "assessment": {
                "assessment_id": "ASSESS-TEST-001",
                "architecture_id": "TEST-AGENT",
                "score": 75.0,
                "readiness_status": "conditionally_ready",
                "controls": [
                    {
                        "control_id": "HITL-01",
                        "title": "Human approval",
                        "description": "Approval is required.",
                        "severity": "critical",
                        "passed": True,
                        "evidence": {},
                    }
                ],
                "findings": [
                    {
                        "finding_id": "F-HITL-01",
                        "control_id": "HITL-02",
                        "title": "Missing response safety",
                        "description": "Timeout must fail closed.",
                        "severity": "high",
                        "status": "open",
                        "evidence": [],
                        "remediation": {
                            "title": "Fix timeout handling",
                            "description": "Never approve on timeout.",
                            "owner_role": "Platform Engineering",
                            "priority": "high",
                            "target_days": 7,
                            "remediation_id": "REM-HITL-02",
                        },
                    }
                ],
            }
        },
    }

    control_evidence = {
        "evidence_id": "EVID-CONTROL-001",
        "evidence_type": "control_assessment",
        "content": {"control_id": "HITL-01"},
    }

    finding_evidence = {
        "evidence_id": "EVID-FINDING-001",
        "evidence_type": "assessment_finding",
        "content": {"finding_id": "F-HITL-01"},
    }

    (reports_dir / "assessment_report.json").write_text(
        json.dumps(report),
        encoding="utf-8",
    )

    records = [
        ("EVID-SNAPSHOT-001", snapshot),
        ("EVID-CONTROL-001", control_evidence),
        ("EVID-FINDING-001", finding_evidence),
    ]

    for evidence_id, record in records:
        (snapshots_dir / f"{evidence_id}.json").write_text(
            json.dumps(record),
            encoding="utf-8",
        )

    monkeypatch.setattr(
        app,
        "REPORT_PATH",
        reports_dir / "assessment_report.json",
    )
    monkeypatch.setattr(app, "SNAPSHOT_DIR", snapshots_dir)

    return {
        "report": report,
        "snapshot": snapshot,
        "reports_dir": reports_dir,
        "snapshots_dir": snapshots_dir,
    }


def test_load_json_reads_valid_json(assessment_files):
    result = app.load_json(
        assessment_files["reports_dir"] / "assessment_report.json"
    )

    assert result["assessment_id"] == "ASSESS-TEST-001"


def test_load_json_raises_for_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        app.load_json(tmp_path / "missing.json")


def test_load_evidence_reads_existing_record(assessment_files):
    record = app.load_evidence("EVID-CONTROL-001")

    assert record is not None
    assert record["evidence_type"] == "control_assessment"
    assert record["content"]["control_id"] == "HITL-01"


def test_load_evidence_returns_none_for_missing_record(assessment_files):
    record = app.load_evidence("EVID-DOES-NOT-EXIST")

    assert record is None


def test_load_assessment_data_returns_controls_and_findings(
    assessment_files,
):
    result = app.load_assessment_data()

    assert result["assessment"]["assessment_id"] == "ASSESS-TEST-001"
    assert len(result["controls"]) == 1
    assert len(result["findings"]) == 1

    assert result["controls"][0]["control_id"] == "HITL-01"
    assert result["findings"][0]["finding_id"] == "F-HITL-01"


def test_load_assessment_data_fails_when_snapshot_is_missing(
    tmp_path,
    monkeypatch,
):
    reports_dir = tmp_path / "reports"
    snapshots_dir = tmp_path / "snapshots"

    reports_dir.mkdir()
    snapshots_dir.mkdir()

    report = {
        "snapshot_evidence": "EVID-MISSING",
    }

    (reports_dir / "assessment_report.json").write_text(
        json.dumps(report),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        app,
        "REPORT_PATH",
        reports_dir / "assessment_report.json",
    )
    monkeypatch.setattr(app, "SNAPSHOT_DIR", snapshots_dir)

    with pytest.raises(FileNotFoundError):
        app.load_assessment_data()
