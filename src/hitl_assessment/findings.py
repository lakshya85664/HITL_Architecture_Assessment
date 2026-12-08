
"""Generate structured, evidence-backed assessment findings."""

from hitl_assessment.models import (
    AssessmentFinding,
    EvidenceReference,
    Remediation,
    Severity,
)


REMEDIATIONS = {
    "HITL-01": (
        "Require human approval for all high-impact external actions.",
        "Add mandatory approval gates for refunds, customer record changes, "
        "and customer communications.",
    ),
    "HITL-02": (
        "Make missing reviewer responses fail closed.",
        "Change timeout behavior to expired or rejected. Never interpret "
        "a missing response as approval.",
    ),
    "HITL-03": (
        "Bind approvals to exact action payloads.",
        "Store a cryptographic payload hash and version with each approval "
        "and reject modified or stale payloads.",
    ),
    "HITL-04": (
        "Enforce reviewer authorization in backend services.",
        "Verify reviewer identity, role, and permission before accepting "
        "an approval decision.",
    ),
    "HITL-05": (
        "Implement idempotency and replay protection.",
        "Use unique idempotency keys and durable execution state transitions.",
    ),
    "HITL-06": (
        "Implement tamper-evident audit logging.",
        "Record approval decisions, reviewer identity references, "
        "execution transitions, and timestamps without exposing secrets.",
    ),
    "HITL-07": (
        "Strengthen privacy and credential protection.",
        "Redact credentials and minimize personal data in logs and evidence.",
    ),
    "HITL-08": (
        "Verify explicit execution state handling.",
        "Demonstrate distinct pending, rejected, expired, partial, and failed "
        "states in the target architecture.",
    ),
    "HITL-09": (
        "Implement recovery and escalation procedures.",
        "Add safe recovery behavior for interrupted workflows and "
        "escalation for unresolved approvals.",
    ),
    "HITL-10": (
        "Generate reproducible assessment evidence.",
        "Persist control results, evidence references, assessment snapshots, "
        "and report metadata.",
    ),
}


def generate_findings(
    control_results: list[dict],
) -> list[AssessmentFinding]:
    """Convert failed control results into validated findings."""

    findings = []

    for result in control_results:
        if result["passed"]:
            continue

        control_id = result["control_id"]
        severity = Severity(result["severity"])

        remediation_title, remediation_description = REMEDIATIONS[
            control_id
        ]

        evidence = EvidenceReference(
            evidence_id=f"EVID-{control_id}",
            evidence_type="architecture_inspection",
            location=f"examples/support_agent_architecture.json#{control_id}",
            description=str(result["evidence"]),
        )

        remediation = Remediation(
            remediation_id=f"REM-{control_id}",
            title=remediation_title,
            description=remediation_description,
            priority=severity,
            owner_role="Platform Engineering",
            target_days=1 if severity == Severity.CRITICAL else (
                7 if severity == Severity.HIGH else 30
            ),
        )

        finding = AssessmentFinding(
            finding_id=f"F-{control_id}",
            control_id=control_id,
            title=result["title"],
            description=result["description"],
            severity=severity,
            evidence=[evidence],
            remediation=remediation,
        )

        findings.append(finding)

    return findings
