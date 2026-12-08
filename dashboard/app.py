
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st


# ---------------------------------------------------------
# Project paths
# ---------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

REPORT_PATH = ROOT / "reports" / "assessment_report.json"
SNAPSHOT_DIR = ROOT / "evidence" / "snapshots"


# ---------------------------------------------------------
# Data loading
# ---------------------------------------------------------

def load_json(path: Path) -> dict[str, Any]:
    """Load a JSON file and return its dictionary content."""
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in: {path}")

    return data


def load_evidence(evidence_id: str) -> dict[str, Any] | None:
    """Load one evidence record by its evidence ID."""
    if not evidence_id:
        return None

    path = SNAPSHOT_DIR / f"{evidence_id}.json"

    if not path.exists():
        return None

    try:
        return load_json(path)
    except (OSError, json.JSONDecodeError, ValueError):
        return None


def load_assessment_data() -> dict[str, Any]:
    """
    Load the report and its referenced assessment snapshot.

    The snapshot is the source for complete control and finding details.
    """
    report = load_json(REPORT_PATH)

    snapshot_id = report.get("snapshot_evidence")
    snapshot_record = load_evidence(snapshot_id)

    if snapshot_record is None:
        raise FileNotFoundError(
            f"Assessment snapshot is missing: {snapshot_id}"
        )

    snapshot_content = snapshot_record.get("content", {})
    assessment = snapshot_content.get("assessment", {})

    if not isinstance(assessment, dict):
        raise ValueError("Assessment snapshot has an invalid structure.")

    controls = assessment.get("controls", [])
    findings = assessment.get("findings", [])

    if not isinstance(controls, list) or not isinstance(findings, list):
        raise ValueError("Controls or findings are not valid lists.")

    return {
        "report": report,
        "snapshot": snapshot_record,
        "assessment": assessment,
        "controls": controls,
        "findings": findings,
    }


# ---------------------------------------------------------
# Display helpers
# ---------------------------------------------------------

def severity_color(severity: str) -> str:
    """Return a visual status color for a finding severity."""
    colors = {
        "critical": "🔴",
        "high": "🟠",
        "medium": "🟡",
        "low": "🟢",
    }
    return colors.get(str(severity).lower(), "⚪")


def display_evidence_references(
    evidence_items: list[dict[str, Any]]
) -> None:
    """Display evidence references attached to a finding."""
    if not evidence_items:
        st.caption("No evidence references recorded.")
        return

    for item in evidence_items:
        st.markdown(
            f"**Evidence ID:** `{item.get('evidence_id', 'N/A')}`"
        )
        st.markdown(
            f"**Type:** {item.get('evidence_type', 'N/A')}"
        )
        st.markdown(
            f"**Location:** `{item.get('location', 'N/A')}`"
        )
        st.markdown(
            f"**Description:** {item.get('description', 'N/A')}"
        )


# ---------------------------------------------------------
# Dashboard layout
# ---------------------------------------------------------

st.set_page_config(
    page_title="HITL Architecture Assessment",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ Human-in-the-Loop Architecture Assessment")
st.caption(
    "Architecture readiness, human approval controls, findings, "
    "remediation, and evidence review."
)

try:
    data = load_assessment_data()

except (FileNotFoundError, ValueError, json.JSONDecodeError) as error:
    st.error(f"Unable to load assessment data: {error}")
    st.info(
        "Run the evidence generation script from the project root, "
        "then refresh this dashboard."
    )
    st.stop()


report = data["report"]
assessment = data["assessment"]
controls = data["controls"]
findings = data["findings"]


# ---------------------------------------------------------
# Assessment overview
# ---------------------------------------------------------

st.header("1. Assessment Overview")

score = assessment.get("score", report.get("score", 0))
readiness = assessment.get(
    "readiness_status",
    report.get("readiness_status", "unknown"),
)

assessment_id = assessment.get(
    "assessment_id",
    report.get("assessment_id", "N/A"),
)

architecture_id = assessment.get(
    "architecture_id",
    report.get("architecture_id", "N/A"),
)

assessed_at = assessment.get("assessed_at", "N/A")

total_controls = len(controls)
passed_controls = sum(
    1 for control in controls if control.get("passed") is True
)
failed_controls = total_controls - passed_controls

total_findings = len(findings)

critical_blockers = assessment.get(
    "critical_blockers",
    report.get("critical_blockers", []),
)

metric1, metric2, metric3, metric4 = st.columns(4)

metric1.metric("Assessment Score", f"{float(score):.1f}/100")
metric2.metric("Controls Passed", passed_controls)
metric3.metric("Controls Failed", failed_controls)
metric4.metric("Total Findings", total_findings)

if readiness == "ready":
    st.success(f"Readiness Status: {readiness.upper()}")
elif readiness == "conditionally_ready":
    st.warning(f"Readiness Status: {readiness.upper()}")
else:
    st.error(f"Readiness Status: {str(readiness).upper()}")

st.markdown(f"**Assessment ID:** `{assessment_id}`")
st.markdown(f"**Architecture ID:** `{architecture_id}`")
st.markdown(f"**Assessment Date:** `{assessed_at}`")
st.markdown(f"**Rubric Version:** {assessment.get('rubric_version', 'N/A')}")

if critical_blockers:
    st.error(
        f"Critical release blockers: {len(critical_blockers)}"
    )
    for blocker in critical_blockers:
        st.markdown(f"- `{blocker}`")
else:
    st.success("No critical release blockers recorded.")


# ---------------------------------------------------------
# Control assessment
# ---------------------------------------------------------

st.divider()
st.header("2. Control Assessment")

control_rows = []

for control in controls:
    control_rows.append({
        "Control ID": control.get("control_id", "N/A"),
        "Control": control.get("title", "Untitled"),
        "Severity": str(control.get("severity", "unknown")).upper(),
        "Result": (
            "PASSED" if control.get("passed") is True else "FAILED"
        ),
    })

if control_rows:
    control_df = pd.DataFrame(control_rows)

    status_filter = st.selectbox(
        "Filter controls by result",
        ["All", "PASSED", "FAILED"],
        key="control_status_filter",
    )

    filtered_controls = control_df

    if status_filter != "All":
        filtered_controls = control_df[
            control_df["Result"] == status_filter
        ]

    st.dataframe(
        filtered_controls,
        use_container_width=True,
        hide_index=True,
    )

    for control in controls:
        passed = control.get("passed") is True
        status_label = "PASSED" if passed else "FAILED"
        control_id = control.get("control_id", "N/A")
        title = control.get("title", "Untitled control")

        with st.expander(
            f"{'✅' if passed else '❌'} {control_id} — {title} "
            f"({status_label})"
        ):
            st.markdown(
                f"**Description:** {control.get('description', 'N/A')}"
            )
            st.markdown(
                f"**Severity:** "
                f"{str(control.get('severity', 'unknown')).upper()}"
            )

            st.markdown("**Observed Evidence**")
            st.json(control.get("evidence", {}))

            evidence_id = None
            for candidate in data["snapshot"].get(
                "content", {}
            ).get("control_evidence", []):
                if not isinstance(candidate, str):
                    continue

                record = load_evidence(candidate)
                content = record.get("content", {}) if record else {}

                if content.get("control_id") == control_id:
                    evidence_id = candidate
                    break

            if evidence_id:
                st.markdown(
                    f"**Evidence Record:** `{evidence_id}`"
                )
            else:
                st.caption("Separate control evidence record not found.")


# ---------------------------------------------------------
# Findings and remediation backlog
# ---------------------------------------------------------

st.divider()
st.header("3. Findings and Remediation Backlog")

if findings:
    severity_options = sorted({
        str(finding.get("severity", "unknown")).lower()
        for finding in findings
    })

    selected_severities = st.multiselect(
        "Filter findings by severity",
        options=severity_options,
        default=severity_options,
    )

    search_text = st.text_input(
        "Search findings",
        placeholder="Search by finding ID, title, or description...",
    )

    filtered_findings = []

    for finding in findings:
        severity = str(
            finding.get("severity", "unknown")
        ).lower()

        searchable_text = " ".join([
            str(finding.get("finding_id", "")),
            str(finding.get("title", "")),
            str(finding.get("description", "")),
        ]).lower()

        if severity not in selected_severities:
            continue

        if search_text and search_text.lower() not in searchable_text:
            continue

        filtered_findings.append(finding)

    st.caption(
        f"Showing {len(filtered_findings)} of {len(findings)} findings."
    )

    for finding in filtered_findings:
        finding_id = finding.get("finding_id", "N/A")
        title = finding.get("title", "Untitled finding")
        severity = str(
            finding.get("severity", "unknown")
        ).lower()

        remediation = finding.get("remediation", {})
        if not isinstance(remediation, dict):
            remediation = {}

        with st.expander(
            f"{severity_color(severity)} "
            f"{finding_id} — {title} "
            f"({severity.upper()})"
        ):
            st.markdown(
                f"**Control:** `{finding.get('control_id', 'N/A')}`"
            )
            st.markdown(
                f"**Description:** "
                f"{finding.get('description', 'N/A')}"
            )
            st.markdown(
                f"**Status:** "
                f"{str(finding.get('status', 'unknown')).upper()}"
            )
            st.markdown(f"**Severity:** {severity.upper()}")

            st.markdown("### Remediation")
            st.markdown(
                f"**Title:** {remediation.get('title', 'N/A')}"
            )
            st.markdown(
                f"**Description:** "
                f"{remediation.get('description', 'N/A')}"
            )
            st.markdown(
                f"**Owner:** {remediation.get('owner_role', 'N/A')}"
            )
            st.markdown(
                f"**Priority:** "
                f"{str(remediation.get('priority', 'N/A')).upper()}"
            )
            st.markdown(
                f"**Target:** "
                f"{remediation.get('target_days', 'N/A')} days"
            )
            st.markdown(
                f"**Remediation ID:** "
                f"`{remediation.get('remediation_id', 'N/A')}`"
            )

            st.markdown("### Supporting Evidence")
            evidence_items = finding.get("evidence", [])
            if isinstance(evidence_items, list):
                display_evidence_references(evidence_items)
            else:
                st.json(evidence_items)

            finding_evidence_id = None

            for candidate in report.get("finding_evidence", []):
                record = load_evidence(candidate)
                content = record.get("content", {}) if record else {}

                if content.get("finding_id") == finding_id:
                    finding_evidence_id = candidate
                    break

            if finding_evidence_id:
                st.markdown(
                    f"**Finding Evidence Record:** "
                    f"`{finding_evidence_id}`"
                )
            else:
                st.caption("Separate finding evidence record not found.")

else:
    st.info("No findings are recorded in this assessment.")


# ---------------------------------------------------------
# Evidence inventory
# ---------------------------------------------------------

st.divider()
st.header("4. Evidence Inventory")

evidence_groups = {
    "Control Evidence": report.get("control_evidence", []),
    "Finding Evidence": report.get("finding_evidence", []),
    "Assessment Snapshot": [
        report.get("snapshot_evidence")
    ] if report.get("snapshot_evidence") else [],
}

for group_name, evidence_ids in evidence_groups.items():
    with st.expander(f"{group_name} ({len(evidence_ids)})"):
        for evidence_id in evidence_ids:
            record = load_evidence(evidence_id)

            if record is None:
                st.warning(f"Missing evidence record: {evidence_id}")
                continue

            st.markdown(
                f"**{evidence_id}** — "
                f"{record.get('evidence_type', 'unknown')}"
            )
            st.caption(
                f"Created: {record.get('created_at', 'N/A')}"
            )


# ---------------------------------------------------------
# Footer
# ---------------------------------------------------------

st.divider()
st.caption(
    "HITL Architecture Assessment | Read-only dashboard | "
    "Assessment data is loaded from local JSON reports and evidence."
)
