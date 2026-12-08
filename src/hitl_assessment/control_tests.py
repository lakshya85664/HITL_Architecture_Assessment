
"""Automated checks for Human-in-the-Loop architecture controls."""

from hitl_assessment.models import ArchitectureInventory


def evaluate_controls(
    architecture: ArchitectureInventory,
) -> list[dict]:
    """Evaluate architecture controls and return reproducible results."""

    results = []

    def add(control_id, passed, severity, title, description, evidence):
        results.append({
            "control_id": control_id,
            "passed": passed,
            "severity": severity,
            "title": title,
            "description": description,
            "evidence": evidence,
        })

    # HITL-01: Human decision authority
    unapproved_external = [
        action.action_type
        for action in architecture.agent_actions
        if action.external_effect and not action.requires_human_approval
    ]

    add(
        "HITL-01",
        not unapproved_external,
        "critical",
        "Human decision authority",
        "High-impact external actions must require human approval.",
        {"unapproved_external_actions": unapproved_external},
    )

    # HITL-02: Missing response safety
    unsafe_timeout_gates = [
        gate.gate_id
        for gate in architecture.approval_gates
        if gate.missing_response_behavior.value != "expired"
    ]

    add(
        "HITL-02",
        not unsafe_timeout_gates,
        "critical",
        "Missing response safety",
        "Missing reviewer responses must never become approval.",
        {"unsafe_timeout_gates": unsafe_timeout_gates},
    )

    # HITL-03: Exact payload binding
    unbound_gates = [
        gate.gate_id
        for gate in architecture.approval_gates
        if not gate.payload_binding
    ]

    add(
        "HITL-03",
        not unbound_gates,
        "critical",
        "Approval payload integrity",
        "Approval must be bound to the exact action payload and version.",
        {"unbound_approval_gates": unbound_gates},
    )

    # HITL-04: Backend authorization
    unauthorized_gates = [
        gate.gate_id
        for gate in architecture.approval_gates
        if not gate.backend_authorization
    ]

    add(
        "HITL-04",
        not unauthorized_gates,
        "critical",
        "Backend reviewer authorization",
        "Reviewer authorization must be enforced by backend services.",
        {"unauthorized_gates": unauthorized_gates},
    )

    # HITL-05: Idempotency
    add(
        "HITL-05",
        architecture.idempotency_enabled,
        "high",
        "Idempotency and replay protection",
        "Repeated requests must not cause duplicate external effects.",
        {"idempotency_enabled": architecture.idempotency_enabled},
    )

    # HITL-06: Auditability
    add(
        "HITL-06",
        architecture.audit_logging_enabled,
        "high",
        "Auditability",
        "Important decisions and execution transitions must be auditable.",
        {"audit_logging_enabled": architecture.audit_logging_enabled},
    )

    # HITL-07: Privacy and credential protection
    privacy_passed = (
        architecture.credential_redaction_enabled
        and architecture.personal_data_minimization_enabled
    )

    add(
        "HITL-07",
        privacy_passed,
        "high",
        "Privacy and credential protection",
        "Credentials must be redacted and unnecessary personal data minimized.",
        {
            "credential_redaction_enabled":
                architecture.credential_redaction_enabled,
            "personal_data_minimization_enabled":
                architecture.personal_data_minimization_enabled,
        },
    )

    # HITL-08: Explicit action state coverage
    required_states = {
        "pending",
        "rejected",
        "expired",
        "partial",
        "failed",
    }

    implemented_states = {
        state.strip().lower()
        for state in architecture.execution_states
    }

    missing_states = sorted(required_states - implemented_states)

    add(
        "HITL-08",
        not missing_states,
        "medium",
        "Explicit execution states",
        "The system must distinguish pending, rejected, expired, partial, and failed states.",
        {
            "required_states": sorted(required_states),
            "implemented_states": sorted(implemented_states),
            "missing_states": missing_states,
        },
    )

    # HITL-09: Recovery and escalation
    add(
        "HITL-09",
        False,
        "high",
        "Recovery and escalation",
        "Recovery and escalation behavior has not yet been evidenced.",
        {"evidence_available": False},
    )

    # HITL-10: Evidence and reproducibility
    add(
        "HITL-10",
        False,
        "medium",
        "Evidence and reproducibility",
        "Reproducible assessment evidence has not yet been generated.",
        {"evidence_available": False},
    )

    return results
