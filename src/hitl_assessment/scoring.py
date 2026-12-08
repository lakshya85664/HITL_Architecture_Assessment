
"""Reproducible readiness scoring and release-blocker evaluation."""

from pathlib import Path

import yaml

from hitl_assessment.models import AssessmentFinding, Severity


class RubricError(Exception):
    """Raised when the assessment rubric is invalid."""


def load_rubric(path: str | Path) -> dict:
    """Load and validate the assessment rubric."""

    rubric_path = Path(path)

    if not rubric_path.is_file():
        raise RubricError(f"Rubric file not found: {rubric_path}")

    try:
        data = yaml.safe_load(
            rubric_path.read_text(encoding="utf-8")
        )
    except (OSError, yaml.YAMLError) as exc:
        raise RubricError(f"Unable to load rubric: {exc}") from exc

    if not isinstance(data, dict):
        raise RubricError("Rubric must contain a YAML mapping.")

    try:
        weights = data["scoring"]["severity_weights"]
        controls = data["controls"]
        blockers = data["release_blockers"]

        for severity in ("critical", "high", "medium", "low", "unspecified"):
            value = weights[severity]
            if not isinstance(value, (int, float)) or not 0 <= value <= 100:
                raise RubricError(f"Invalid severity weight: {severity}")

        control_ids = [control["id"] for control in controls]

        if len(control_ids) != len(set(control_ids)):
            raise RubricError("Duplicate control IDs in rubric.")

        if not set(blockers).issubset(set(control_ids)):
            raise RubricError("Release blockers reference unknown controls.")

    except (KeyError, TypeError) as exc:
        raise RubricError(f"Rubric structure is incomplete: {exc}") from exc

    return data


def calculate_score(
    control_results: list[dict],
    rubric: dict,
    findings: list[AssessmentFinding],
) -> dict:
    """Calculate score and determine readiness."""

    if not control_results:
        raise ValueError("At least one control result is required.")

    weights = rubric["scoring"]["severity_weights"]
    control_ids = [result["control_id"] for result in control_results]

    if len(control_ids) != len(set(control_ids)):
        raise ValueError("Duplicate control results are not allowed.")

    total_points = 0

    for result in control_results:
        if result["passed"]:
            total_points += 100
        else:
            severity = result["severity"]
            total_points += weights.get(
                severity,
                weights["unspecified"],
            )

    score = round(total_points / len(control_results), 2)

    blocker_controls = set(rubric["release_blockers"])

    critical_blockers = [
        finding.finding_id
        for finding in findings
        if finding.severity == Severity.CRITICAL
        and finding.status.value != "resolved"
        and finding.control_id in blocker_controls
    ]

    thresholds = rubric["scoring"]["readiness_thresholds"]

    if critical_blockers:
        readiness = "not_ready"
    elif score >= thresholds["ready"]:
        readiness = "ready"
    elif score >= thresholds["conditionally_ready"]:
        readiness = "conditionally_ready"
    else:
        readiness = "not_ready"

    return {
        "score": score,
        "readiness_status": readiness,
        "critical_blockers": critical_blockers,
        "total_controls": len(control_results),
    }
