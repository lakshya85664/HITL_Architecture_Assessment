
"""Validated data contracts for the HITL architecture assessment."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictModel(BaseModel):
    """Base model that rejects unknown fields."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class FindingStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    ACCEPTED_RISK = "accepted_risk"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"
    FAILED = "failed"


class ActionStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    PARTIAL = "partial"
    FAILED = "failed"
    CANCELLED = "cancelled"


class AgentAction(StrictModel):
    action_id: str = Field(min_length=1)
    action_type: str = Field(min_length=1)
    description: str = Field(min_length=1)
    external_effect: bool = False
    requires_human_approval: bool = True
    payload_version: str = Field(default="1", min_length=1)


class HumanApprovalGate(StrictModel):
    gate_id: str = Field(min_length=1)
    action_types: list[str] = Field(default_factory=list)
    reviewer_role: str = Field(min_length=1)
    backend_authorization: bool = False
    payload_binding: bool = False
    timeout_seconds: int = Field(default=300, gt=0)
    missing_response_behavior: ApprovalStatus = ApprovalStatus.EXPIRED


class ArchitectureInventory(StrictModel):
    architecture_id: str = Field(min_length=1)
    architecture_name: str = Field(min_length=1)
    version: str = Field(min_length=1)
    description: str = ""
    agent_actions: list[AgentAction] = Field(default_factory=list)
    approval_gates: list[HumanApprovalGate] = Field(default_factory=list)

    # Explicitly declared execution states supported by the architecture.
    execution_states: list[str] = Field(default_factory=list)

    audit_logging_enabled: bool = False
    idempotency_enabled: bool = False
    credential_redaction_enabled: bool = False
    personal_data_minimization_enabled: bool = False


class EvidenceReference(StrictModel):
    evidence_id: str = Field(min_length=1)
    evidence_type: str = Field(min_length=1)
    location: str = Field(min_length=1)
    description: str = ""


class Remediation(StrictModel):
    remediation_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    priority: Severity
    owner_role: str = "Engineering"
    target_days: int = Field(default=30, gt=0)


class AssessmentFinding(StrictModel):
    finding_id: str = Field(min_length=1)
    control_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    severity: Severity
    status: FindingStatus = FindingStatus.OPEN
    evidence: list[EvidenceReference] = Field(default_factory=list)
    remediation: Optional[Remediation] = None

    @model_validator(mode="after")
    def require_evidence_for_resolved_finding(self):
        if self.status == FindingStatus.RESOLVED and not self.evidence:
            raise ValueError("A resolved finding must include evidence.")
        return self


class AssessmentResult(StrictModel):
    assessment_id: str = Field(min_length=1)
    architecture_id: str = Field(min_length=1)
    rubric_version: str = Field(min_length=1)
    score: float = Field(ge=0, le=100)
    readiness_status: str = Field(min_length=1)
    critical_blockers: list[str] = Field(default_factory=list)
    findings: list[AssessmentFinding] = Field(default_factory=list)
    assessed_at: str = Field(min_length=1)
