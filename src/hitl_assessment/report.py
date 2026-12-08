
"""Assessment report and evidence generation."""

import json
from pathlib import Path

from hitl_assessment.assessment import run_assessment
from hitl_assessment.control_tests import evaluate_controls
from hitl_assessment.evidence import EvidenceManager
from hitl_assessment.inventory import load_inventory
from hitl_assessment.scoring import load_rubric


def generate_assessment_report(
    architecture_path: str,
    rubric_path: str,
    output_directory: str = "reports",
) -> dict:
    """Generate a complete assessment report and evidence records."""

    architecture = load_inventory(architecture_path)
    rubric = load_rubric(rubric_path)

    assessment = run_assessment(
        architecture_path,
        rubric_path,
    )

    controls = evaluate_controls(architecture)

    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)

    evidence = EvidenceManager("evidence/snapshots")

    control_records = []

    for control in controls:
        record = evidence.create(
            "control_assessment",
            control,
        )
        control_records.append(record["evidence_id"])

    finding_records = []

    for finding in assessment.findings:
        record = evidence.create(
            "assessment_finding",
            finding.model_dump(mode="json"),
        )
        finding_records.append(record["evidence_id"])

    snapshot = {
        "assessment": assessment.model_dump(mode="json"),
        "controls": controls,
        "control_evidence": control_records,
        "finding_evidence": finding_records,
        "rubric_name": rubric["rubric"]["name"],
    }

    snapshot_record = evidence.create(
        "assessment_snapshot",
        snapshot,
    )

    report = {
        "assessment_id": assessment.assessment_id,
        "architecture_id": assessment.architecture_id,
        "score": assessment.score,
        "readiness_status": assessment.readiness_status,
        "total_controls": len(controls),
        "passed_controls": sum(c["passed"] for c in controls),
        "failed_controls": sum(not c["passed"] for c in controls),
        "total_findings": len(assessment.findings),
        "critical_blockers": assessment.critical_blockers,
        "control_evidence": control_records,
        "finding_evidence": finding_records,
        "snapshot_evidence": snapshot_record["evidence_id"],
    }

    report_path = output / "assessment_report.json"

    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )

    return report
