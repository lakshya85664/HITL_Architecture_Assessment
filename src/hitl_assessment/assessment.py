
"""Orchestrate the complete HITL architecture assessment."""

from datetime import datetime, timezone
from uuid import uuid4

from hitl_assessment.control_tests import evaluate_controls
from hitl_assessment.findings import generate_findings
from hitl_assessment.inventory import load_inventory
from hitl_assessment.models import AssessmentResult
from hitl_assessment.scoring import calculate_score, load_rubric


def run_assessment(
    architecture_path: str,
    rubric_path: str,
) -> AssessmentResult:
    """Run all assessment stages and return a validated result."""

    architecture = load_inventory(architecture_path)
    rubric = load_rubric(rubric_path)

    control_results = evaluate_controls(architecture)
    findings = generate_findings(control_results)

    scoring = calculate_score(
        control_results,
        rubric,
        findings,
    )

    return AssessmentResult(
        assessment_id=f"ASSESS-{uuid4().hex[:12].upper()}",
        architecture_id=architecture.architecture_id,
        rubric_version=str(rubric["rubric"]["version"]),
        score=scoring["score"],
        readiness_status=scoring["readiness_status"],
        critical_blockers=scoring["critical_blockers"],
        findings=findings,
        assessed_at=datetime.now(timezone.utc).isoformat(),
    )
