# Human-in-the-Loop Architecture Assessment

## Topic 16 — Implement Human-in-the-Loop Systems Assessment in Code

## 1. Project Overview

The Human-in-the-Loop (HITL) Architecture Assessment project evaluates whether an AI agent architecture has appropriate human supervision, approval mechanisms, security controls, accountability, auditability, and recovery procedures.

The project uses a synthetic customer support agent architecture that can perform operations such as:

- Issuing customer refunds.
- Updating customer records.
- Sending customer communications.

These operations can have real-world consequences. Therefore, the architecture must enforce appropriate human approval and safety mechanisms before executing high-impact actions.

The assessment framework evaluates the architecture against ten predefined controls, generates findings, calculates a readiness score, and identifies critical release blockers.

The example architecture is intentionally configured with unsafe conditions to demonstrate the assessment framework's ability to identify risks.

## 2. Project Objectives

The main objectives are:

1. Evaluate human approval requirements for high-impact actions.
2. Ensure missing reviewer responses never become approvals.
3. Bind approvals to the exact action payload and version.
4. Enforce reviewer authorization through backend services.
5. Prevent duplicate execution through idempotency mechanisms.
6. Maintain auditable approval and execution records.
7. Protect credentials and minimize unnecessary personal information.
8. Handle explicit execution states and safe recovery.
9. Generate reproducible evidence and assessment reports.
10. Provide a Streamlit dashboard for reviewing assessment results.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core implementation |
| Pydantic | Data validation and models |
| PyYAML | Assessment rubric configuration |
| JSON Schema | Structured validation |
| Pytest | Automated testing |
| Streamlit | Assessment dashboard |
| Pandas | Dashboard data presentation |
| ReportLab | PDF report generation |
| SHA-256 | Evidence integrity verification |

## 4. Project Structure

```text
HITL_Architecture_Assessment/
│
├── src/
│   └── hitl_assessment/
│       ├── __init__.py
│       ├── models.py
│       ├── inventory.py
│       ├── control_tests.py
│       ├── findings.py
│       ├── scoring.py
│       ├── assessment.py
│       ├── authorization.py
│       ├── payload_binding.py
│       ├── approval_workflow.py
│       ├── idempotency.py
│       ├── recovery.py
│       ├── audit.py
│       ├── evidence.py
│       ├── report.py
│       ├── pdf_report.py
│       └── cli.py
│
├── rubric/
│   └── hitl_readiness_v1.yaml
│
├── examples/
│   └── support_agent_architecture.json
│
├── dashboard/
│   ├── __init__.py
│   └── app.py
│
├── evidence/
│   ├── approvals/
│   ├── escalations/
│   ├── audit/
│   ├── security/
│   ├── snapshots/
│   └── tests/
│
├── findings/
├── reports/
│
├── scripts/
│   ├── __init__.py
│   └── generate_evidence.py
│
├── docs/
│   └── Loom_Presentation_Script.md
│
├── tests/
│   ├── rubric/
│   ├── finding_quality/
│   ├── release_blockers/
│   ├── report/
│   ├── authorization/
│   ├── timeout/
│   ├── duplicate_replay/
│   ├── privacy/
│   ├── recovery/
│   └── integration/
│
├── .gitignore
├── requirements.txt
├── pyproject.toml
└── README.md
```

*Note: The PDF generator and Loom script should be saved in the project at the paths shown if they are not already present. Keep the generated PDF in `reports/`.*

## 5. Ten Assessment Controls

| Control | Assessment Area | Severity |
|---|---|---|
| HITL-01 | Human Decision Authority | Critical |
| HITL-02 | Missing Response Safety | Critical |
| HITL-03 | Approval Payload Integrity | Critical |
| HITL-04 | Backend Reviewer Authorization | Critical |
| HITL-05 | Idempotency and Replay Protection | High |
| HITL-06 | Auditability | High |
| HITL-07 | Privacy and Credential Protection | High |
| HITL-08 | Explicit Execution States | Medium |
| HITL-09 | Recovery and Escalation | High |
| HITL-10 | Evidence and Reproducibility | Medium |

### Scoring Rules

The assessment uses severity-based scoring:

| Severity | Weight |
|---|---:|
| Critical | 0 |
| High | 25 |
| Medium | 60 |
| Low | 85 |
| Unspecified | 100 |

An unresolved critical finding blocks readiness regardless of the numerical score.

## 6. Core Implementation

### Human Approval Workflow

The approval workflow enforces reviewer authorization and associates decisions with the action payload being reviewed.

### Payload Binding

A SHA-256 hash is generated from the canonical action payload and its version. Modified or stale payloads can therefore be detected before execution.

### Idempotency and Replay Protection

The idempotency mechanism prevents duplicate requests from causing repeated external effects.

### Recovery and Escalation

The recovery component distinguishes pending, rejected, expired, partial, and failed states. Automatic retries are not treated as approval.

### Audit and Evidence Management

The audit and evidence components maintain structured records, verify integrity, and reject sensitive metadata.

### Assessment and Reporting

The assessment engine evaluates the architecture against the rubric, generates findings, calculates the score, and identifies critical release blockers.

## 7. Installation and Setup

### Prerequisites

- Python 3.11 or higher.
- Visual Studio Code.
- Windows operating system.
- Command Prompt or PowerShell.

### Step 1: Open the project directory

```cmd
cd /d E:\Tayana_Projects\Human_Supervision\HITL_Architecture_Assessment
```

### Step 2: Activate the virtual environment

```cmd
.venv\Scripts\activate
```

### Step 3: Install dependencies

```cmd
python -m pip install -r requirements.txt
```

### Step 4: Verify dependencies

```cmd
python -c "import pytest, streamlit, pydantic, yaml, jsonschema, pandas; print('All dependencies imported successfully')"
```

## 8. Running the Project

### Run the architecture assessment

```cmd
python -m hitl_assessment.cli
```

### Generate assessment evidence

```cmd
python scripts\generate_evidence.py
```

### Launch the Streamlit dashboard

```cmd
python -m streamlit run dashboard\app.py
```

### Run the PDF generator

If `src/hitl_assessment/pdf_report.py` has been added:

```cmd
python -m hitl_assessment.pdf_report
```

### Run all automated tests

```cmd
python -m pytest -q
```

## 9. Assessment Results

The synthetic support agent architecture produced the following assessment results:

| Metric | Result |
|---|---:|
| Assessment Score | 22.0 / 100 |
| Readiness Status | NOT READY |
| Total Controls | 10 |
| Controls Passed | 0 |
| Controls Failed | 10 |
| Total Findings | 10 |
| Critical Blockers | 4 |

### Critical Release Blockers

1. F-HITL-01 — Human Decision Authority.
2. F-HITL-02 — Missing Response Safety.
3. F-HITL-03 — Approval Payload Integrity.
4. F-HITL-04 — Backend Reviewer Authorization.

The architecture is marked NOT READY because unresolved critical findings prevent release readiness.

## 10. Evidence and Reproducibility

The project generates:

- Individual control assessment evidence.
- Finding evidence records.
- Assessment snapshots.
- Audit records.
- Evidence-generation summaries.
- SHA-256 integrity manifests.
- JSON assessment reports.

The evidence-generation workflow verifies evidence records and checks the audit hash chain.

The assessment snapshot contains the complete control results and findings, allowing the assessment to be inspected independently.

## 11. Automated Testing

The project includes tests for:

- Rubric validation.
- Finding quality.
- Critical release blockers.
- Reviewer authorization.
- Approval timeouts.
- Payload binding.
- Idempotency and duplicate replay.
- Recovery and escalation.
- Audit privacy.
- Evidence privacy.
- Evidence generation.
- Dashboard data loading.
- Report generation.
- CLI integration.

**Latest recorded test result:**

```text
107 passed in 4.08s
```

All 107 tests passed in the recorded full-suite run.

## 12. Project Deliverables

| Deliverable | Description |
|---|---|
| Core Python implementation | HITL architecture assessment engine |
| Automated tests | Unit and integration tests |
| Streamlit dashboard | Assessment results and findings |
| Assessment evidence | JSON records and snapshots |
| Assessment report | JSON assessment output |
| PDF report | Human-readable assessment report |
| README | Setup, implementation, and reflection |
| Loom script | VS Code demonstration walkthrough |
| GitHub-safe configuration | Requirements and ignore rules |

## 13. Limitations and Future Improvements

This is an educational assessment implementation and not a production certification platform.

The current workflow uses simulated reviewer authorization and in-memory components for certain approval and idempotency operations.

Potential future improvements include:

- Integration with enterprise identity providers.
- Durable database-backed approval and idempotency storage.
- Distributed execution coordination.
- Real notification and escalation integrations.
- Role-based access management.
- Production monitoring and alerting.
- Stronger external-system transaction safeguards.
- Independent security testing.

## 14. Learning Reflection

This project helped me understand why Human-in-the-Loop supervision is a fundamental requirement when developing AI agents that perform high-impact operations. Before working on this assessment, I primarily considered human approval as a step where a reviewer accepts or rejects an AI-generated action. Through implementation, I learned that a reliable approval mechanism requires much more than a simple confirmation button.

One of the most important lessons was that missing reviewer responses must never be interpreted as approval. The system must fail safely when an approval times out. I also learned why approvals must be bound to the exact action payload and version, ensuring that an agent cannot modify an action after a human has reviewed it.

Implementing backend reviewer authorization, idempotency, payload hashing, explicit execution states, recovery procedures, and audit logging helped me understand how multiple safety mechanisms work together. I also gained practical experience in designing structured assessment rubrics, generating findings, applying severity-based scoring, and identifying critical release blockers.

Another important learning outcome was evidence management. I implemented structured evidence records, assessment snapshots, SHA-256 integrity verification, and audit hash-chain validation. This made the assessment more reproducible and easier to inspect.

The automated test suite strengthened my understanding of testing security-sensitive workflows, including authorization failures, timeout behavior, duplicate requests, privacy checks, and recovery scenarios. Building the Streamlit dashboard also helped me present assessment results in a more accessible format.

Overall, this project improved my understanding of responsible AI agent architecture. I learned that autonomy should be controlled by enforceable policies, human authority, traceable decisions, and safe failure handling. A production agent should not be considered ready merely because it can complete tasks; it must also demonstrate that its actions are authorized, accountable, auditable, and recoverable.

---

## 15. Conclusion

The HITL Architecture Assessment project demonstrates a structured approach to evaluating human supervision and operational safety in AI agent architectures.

It combines assessment controls, severity-weighted scoring, critical release blockers, human approval workflows, authorization, payload integrity, idempotency, recovery, privacy, auditability, and reproducible evidence.

The project demonstrates that human supervision must be an enforceable architectural requirement rather than an optional user-interface feature.
